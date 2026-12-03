"""Compare fresh detection tables (detect_validation.py) with the optimizer's scaling shortcut.

For every validation case, detection probability is evaluated on the S14 population (science.population(),
ranges of a 3000 km watcher via detection.range_at) in two ways:
  direct   : joint_model.DetTable built from the fresh run for exactly this head count, aperture and background;
  shortcut : leto_orbit.models.detection.p_detect(pop, case, d, aperture, f-number, heads), i.e. the existing
             6/15/28/60-head tables with aperture^2 energy scaling, background / N^2 and ln(head-count) interpolation.
Reported: mean p_detect over all flashes, the energy at which half the flashes are detected (binned over the
population, as science._e50), and the relative difference in confirmable-crater-weighted detection, which is
proportional to the pair yield (all other yield factors are identical in the two evaluations).
Run: python compare.py   -> validation/data/compare.json and a markdown table on stdout
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from leto_orbit.models import detection as D   # noqa: E402
from leto_orbit.models import science as S     # noqa: E402
import joint_model as jm                       # noqa: E402
import event_response as ER                    # noqa: E402


def e50(pf, x):
    edges = np.linspace(x.min(), np.percentile(x, 99.9), 120)
    idx = np.digitize(x, edges)
    for i in range(1, len(edges)):
        m = idx == i
        if m.any() and pf[m].mean() >= 0.5:
            return float(math.exp(0.5 * (edges[i - 1] + edges[i])))
    return float('nan')


def main():
    pop = S.population()
    d = D.range_at(3000.0, pop['d'])
    w = jm.weights(pop, jm.S_NOM) * jm.p_crater(pop['y'], 3.5, 0.9, 1.0)
    rows = []
    for p in sorted((HERE / 'data').glob('event_response_val_*.json')):
        er = json.loads(p.read_text())
        meta = er['meta']
        name = p.stem.replace('event_response_val_', '')
        sname = f"val_{name.split('_n')[0]}"
        tab = jm.DetTable(er, sname)
        sens = ER.SENSORS[meta['base']]
        I0 = ER.dark_e(sens['dark_fA']) + pop['es'] / meta['f_number']**2
        lnE = pop['x'] + 2 * np.log(3750.0 / d)
        p_dir = tab(lnE, pop['lntau'], np.log(I0))
        p_sc = D.p_detect(pop, meta['base'], d, meta['ap_mm'], meta['f_number'], meta['n_heads'])
        y_dir, y_sc = float((w * p_dir).sum()), float((w * p_sc).sum())
        # nearest existing table, aperture-scaled only (no head interpolation), for reference
        rows.append(dict(case=name, sensor=meta['base'], heads=meta['n_heads'], aperture_mm=meta['ap_mm'],
                         f_number=meta['f_number'], I0_grid=meta['grid'], trials=er['cases'][0]['n_trials'],
                         run_s=er.get('seconds'),
                         mean_p_direct=float(p_dir.mean()), mean_p_shortcut=float(p_sc.mean()),
                         e50_direct_J=e50(p_dir, pop['x']), e50_shortcut_J=e50(p_sc, pop['x']),
                         yield_rel_diff=(y_sc - y_dir) / y_dir if y_dir > 0 else None,
                         flashes_rel_diff=float((p_sc.sum() - p_dir.sum()) / p_dir.sum())))
    (HERE / 'data' / 'compare.json').write_text(json.dumps(rows, indent=1))
    print('| Case | Sensor | Heads | Aperture [mm] | f/ | mean p_detect direct / shortcut | E50 direct / shortcut [kJ] '
          '| Detected flashes, shortcut vs direct | Pair yield, shortcut vs direct |')
    print('|---|---|---|---|---|---|---|---|---|')
    for r in rows:
        print(f"| {r['case']} | {r['sensor']} | {r['heads']} | {r['aperture_mm']:.0f} | {r['f_number']:.0f} | "
              f"{r['mean_p_direct']:.4f} / {r['mean_p_shortcut']:.4f} | {r['e50_direct_J'] / 1e3:.1f} / "
              f"{r['e50_shortcut_J'] / 1e3:.1f} | {r['flashes_rel_diff']:+.1%} | {r['yield_rel_diff']:+.1%} |")


if __name__ == '__main__':
    main()
