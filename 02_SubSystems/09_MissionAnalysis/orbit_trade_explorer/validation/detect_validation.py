"""Fresh event-camera detection runs to validate the scaling shortcut of leto_orbit/models/detection.py.

Modelled on architecture_trade/heads_detect.py: new sensor cases are added to event_response.SENSORS (rev-5
nominal / pessimistic parameters with a new aperture and head count) and run with event_response's own
thresholds(), simulate() and detect_and_measure(). The case loop is a copy of event_response.main() so that the
background grid can be set per case (needed for case d). Nothing in event_response.py is changed.

Cases (none of them is in the existing tables, which are 6x16, 15x25, 28x35, 60x50 mm):
  a: 10 heads, 20 mm aperture
  b: 20 heads, 30 mm aperture
  c:  4 heads, 12 mm aperture
  d:  6 heads, 16 mm aperture at f/2 (focal 32 mm): earthshine per pixel / 4, i.e. the background grid
      I0 = dark + (I0_grid - dark) / 4. The response model depends on background only through I0, so this
      tests the shortcut's interpolation in I0 between the coarse grid points (and its clamp at 6500 e-/s).

Output: validation/data/event_response_val_<case>.json (same layout as event_response.json).
Run:    python detect_validation.py [--procs 4] [--per 40] [case ...]     e.g. nominal_a pessimistic_b
        (--per other than 40 writes ..._n<per>.json with an independent random stream: a repeat run)
"""
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MA = HERE.parent.parent
sys.path.insert(0, str(MA / 'supporting_studies' / 'analysis' / 'flash_crater_models'))
import event_response as E  # noqa: E402

I0_GRID = (6.5e3, 1.3e4, 2.5e4, 4e4)            # nominal sensor (dark 6242 e-/s); 2e3 and 6e4 skipped as in main()
I0_GRID_PES = (4e4, 6e4)                         # pessimistic (dark 34 650 e-/s), as in the existing tables
E_GRID = np.array((2e3, 5e3, 1e4, 2e4, 4e4, 1e5, 3e5, 1e6, 3e6))
TAU_GRID = (0.03, 0.1, 0.3, 1.0)
GEOM = {'a': (10, 0.020), 'b': (20, 0.030), 'c': (4, 0.012), 'd': (6, 0.016)}


def cases():
    out = {}
    for base in ('nominal', 'pessimistic'):
        for k, (n, ap) in GEOM.items():
            sens = dict(E.SENSORS[base], ap_m=ap, n_heads=n)
            d = E.dark_e(sens['dark_fA'])
            grid = I0_GRID if base == 'nominal' else I0_GRID_PES
            if k == 'd':
                grid = tuple(d + (g - d) / 4.0 for g in grid)
            out[f'{base}_{k}'] = dict(sens=sens, grid=grid, base=base, n_heads=n, ap_mm=ap * 1000, f_number=2.0 if k == 'd' else 1.0)
    return out


def run(args):
    name, per = args
    c = cases()[name]
    sens = c['sens']
    E.SENSORS[f'val_{name}'] = sens
    out = {'model': 'event_response v3, validation case ' + name, 'sensors': {f'val_{name}': sens}, 'meta': {k: v for k, v in c.items() if k != 'sens'},
           'thresholds': {}, 'cases': [], 'texture_check': {}}
    seed = 900 + 7919 * (sorted(cases()).index(name) + 1) + (0 if per == 40 else 50000)
    t0 = time.time()
    for I0 in c['grid']:
        thr = E.thresholds(I0, sens, rng=np.random.default_rng(seed)); seed += 1
        out['thresholds'][f'{name}_{I0:.0f}'] = {str(k): {a: b for a, b in v.items() if a != 'env'} for k, v in thr.items()}
        out['texture_check'][f'{name}_{I0:.0f}'] = {k: float(v) for k, v in E.texture_check(sens, I0, thr).items()}
        for tau_f in TAU_GRID:
            Ev = np.repeat(E_GRID, per)
            r = E.simulate(Ev, tau_f, I0, sens, trials=len(Ev), rng=np.random.default_rng(seed)); seed += 1
            m = E.detect_and_measure(r, thr)
            for j, Ej in enumerate(E_GRID):
                ok = m['det'][j * per:(j + 1) * per]
                kk = int(ok.sum())
                out['cases'].append(dict(sensor=f'val_{name}', I0=float(I0), tau_f_s=tau_f, E_L_J=float(Ej), p_detect=kk / per,
                                         k_detect=kk, n_trials=per, wilson95=E.wilson(kk, per)))
        print(name, f'I0={I0:.0f}', f'{time.time() - t0:.0f} s', flush=True)
        out['seconds'] = time.time() - t0
        (HERE / 'data' / f'event_response_val_{name}{"" if per == 40 else f"_n{per}"}.json').write_text(json.dumps(out, indent=1, default=float))
    return name, time.time() - t0


if __name__ == '__main__':
    argv = sys.argv[1:]
    procs = int(argv[argv.index('--procs') + 1]) if '--procs' in argv else 4
    per = int(argv[argv.index('--per') + 1]) if '--per' in argv else 40
    names = [a for a in argv if a in cases()] or sorted(cases())
    (HERE / 'data').mkdir(exist_ok=True)
    with Pool(procs) as pool:
        for name, sec in pool.imap_unordered(run, [(n, per) for n in names]):
            print('done', name, round(sec), 's', flush=True)
