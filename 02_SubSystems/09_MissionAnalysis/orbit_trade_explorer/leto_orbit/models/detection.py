"""Flash detection probability and false-trigger rate for any lens, f-number, head count and altitude.

Source simulations (event_response.py v3 and heads_detect.py) were run for four heads/aperture pairs per sensor
case: 6 x 16 mm, 15 x 25 mm, 28 x 35 mm and 60 x 50 mm, all at f/1, with flash energy referred to 3750 km.
Tables for 1, 2 and 4 heads at 16 mm were added on 3 Dec 2026 (validation/heads_lowcount.py), so the
head-count range 1-60 is covered by simulation. The tables are used without re-running, through three scalings that follow from the pixel model itself:
  * flash electrons scale with aperture^2 / range^2, so a flash of energy E at range d through aperture D is
    looked up in table k at E (3750/d)^2 (D/D_k)^2 (the S14 model already does the range part);
  * background electrons per pixel scale with 1/N^2 (pixel etendue), so earthshine is divided by N^2 before
    the table's background interpolation (dark current is unchanged);
  * the trigger thresholds depend on the number of heads (false-alarm budget over all heads), so the result is
    interpolated linearly in ln(head count) between the two bracketing tables, and held flat above 60.
Validation (validation/README.md): fresh simulations at 10 heads/20 mm, 20 heads/30 mm, 4 heads/12 mm and
6 heads/16 mm at f/2 agree with this shortcut within about +-5 % in pair yield (6-60 heads), which is the
run-to-run noise of the 40-trial tables.

False triggers (watch-phase data gate DATA) are recomputed with the response model's own threshold and texture functions for the
design's head count, background and nadir pixel drift speed (measured-sensor case, as in the trade).
"""
import json
import math
import threading

import numpy as np

from .. import cache, paths
from . import geometry as G

import joint_model as jm            # noqa: E402  (S14 joint model, unchanged)
import event_response as ER         # noqa: E402
from common import load_json        # noqa: E402

def _set(case, base):
    low = [(f'{base}_{n}h', n, 16.0) for n in (1, 2, 4)]          # validation/heads_lowcount.py (3 Dec 2026)
    return low + [(base, 6, 16.0), (f'{base}_25mm', 15, 25.0), (f'{base}_35mm', 28, 35.0), (f'{base}_50mm', 60, 50.0)]


SENSOR_TABLES = {'nominal': _set('nominal', 'nominal'), 'pessimistic': _set('pessimistic', 'pessimistic'),
                 'measured': _set('measured', 'm636')}
BASE_SENSOR = {'nominal': 'nominal', 'pessimistic': 'pessimistic', 'measured': 'm636'}
_TABLES = {}
_LOCK = threading.Lock()


def _er_heads(name):
    for d in (paths.TRADE_DATA, paths.ROOT / 'validation' / 'data'):
        f = d / f'event_response_heads_{name}.json'
        if f.exists():
            return json.loads(f.read_text())
    raise FileNotFoundError(name)


def tables(case):
    with _LOCK:
        if case not in _TABLES:
            er = load_json('event_response.json')
            out = []
            for name, n, ap in SENSOR_TABLES[case]:
                src = er if name in {c['sensor'] for c in er['cases']} else _er_heads(name)
                out.append((jm.DetTable(src, name), n, ap))
            _TABLES[case] = out
    return _TABLES[case]


def p_detect(pop, case, d_km, aperture_mm, f_number, n_heads):
    """Detection probability for each population member (true energy pop['x'], decay, earthshine)."""
    sens = ER.SENSORS[BASE_SENSOR[case]]
    I0 = ER.dark_e(sens['dark_fA']) + pop['es'] / f_number**2
    lnI0 = np.log(I0)
    tabs = tables(case)
    ln_n = math.log(max(tabs[0][1], min(tabs[-1][1], n_heads)))
    ns = [math.log(t[1]) for t in tabs]
    j = int(np.clip(np.searchsorted(ns, ln_n) - 1, 0, len(ns) - 2))
    w = (ln_n - ns[j]) / (ns[j + 1] - ns[j])
    out = 0.0
    for idx, wt in ((j, 1 - w), (j + 1, w)):
        if wt <= 0:
            continue
        tab, _, ap = tabs[idx]
        lnE = pop['x'] + 2 * np.log(3750.0 / d_km) + 2 * math.log(aperture_mm / ap)
        out = out + wt * tab(lnE, pop['lntau'], lnI0)
    return out


# ---------------------------------------------------------------- false triggers (gate DATA)
FT_VERSION = 'er-v3-texture-1'
FT_LOCK = threading.Lock()
I0_MEASURED_F1 = 13000.0        # e-/s per pixel at f/1, the measured-sensor operating point of the sensor trade


def false_triggers(n_heads, f_number, v_px_s, case='measured'):
    """False triggers per hour over all heads: assumed null model + moving albedo edges (contrast 2 in 1 % of groups)."""
    base = BASE_SENSOR[case]
    sens = dict(ER.SENSORS[base], n_heads=int(n_heads))
    d = ER.dark_e(sens['dark_fA'])
    I0 = d + (I0_MEASURED_F1 - d) / f_number**2
    inputs = dict(sensor=base, n_heads=int(n_heads), I0=round(I0, -1), v=float(f'{v_px_s:.2g}'))

    def run():
        with FT_LOCK:                      # TEXTURE is a module-level setting of the response model
            old = ER.TEXTURE['v_px_s']
            ER.TEXTURE['v_px_s'] = inputs['v']
            try:
                thr = ER.thresholds(inputs['I0'], sens, rng=np.random.default_rng(20261203))
                tc = ER.texture_check(sens, inputs['I0'], thr)
            finally:
                ER.TEXTURE['v_px_s'] = old
        return dict(per_hour=float(tc['ratio2_1pct']), ratio2_10pct=float(tc['ratio2_10pct']))
    out, hit = cache.cached('false_triggers', FT_VERSION, inputs, run)
    return dict(out, inputs=inputs), hit


def range_at(h1, d_3000):
    """Map the S14 range sample (drawn for a 3000 km watcher) to altitude h1 at the same emission angle."""
    e = G.emission_from_range(3000.0, d_3000)
    return G.slant_range_np(h1, e)
