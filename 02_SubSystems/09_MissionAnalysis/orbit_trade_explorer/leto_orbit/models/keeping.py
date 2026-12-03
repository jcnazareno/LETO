"""Watch-orbit station keeping [m/s per year] vs watch altitude h1 for a circular polar lunar orbit.

Reads the table made by validation/keeping_study.py (validation/data/keeping.json): numerical propagation with
lunar point mass + J2, J3, C22 (synchronous rotation), Earth third body (circular orbit, 6.68 deg to the lunar
equator) and Sun tide, 1 yr (< 750 km), 2 yr (750-1000 km) or 5 yr (>= 1500 km), four
initial node orientations. Policy: once per orbit, if the orbit-mean
eccentricity exceeds e_trig = min(e_max, 0.5 h1/(R+h1)), remove it and restore the semi-major axis;
dv = v/2 |e| + v/2 |da|/a per correction. Plane not controlled.

keep_watch_ms_per_year(h1, a) =
    keep_margin * max( table(h1, keep_e_max, keep_case),
                       keep_low_ref_ms * (keep_low_ref_km / h1) ** keep_low_exp )
The second term is the existing low-orbit (LRO/mascon) power law without its 30 m/s/yr floor; it stands in for
the degree >= 3 tesserals and mascons that the propagation does not model. Taking the max (not the sum) avoids
counting the J2/J3 part twice where LRO's figure already includes it.
The table is interpolated linearly in dv vs ln(h1) and linearly in e_max between the computed thresholds
(0.02, 0.05, 0.1); h1 and e_max are clamped to the computed range (100-30000 km).

Dependency-light: numpy, json, pathlib. Nothing here runs the study.
"""
import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np

TABLE = Path(__file__).resolve().parents[2] / 'validation' / 'data' / 'keeping.json'
CASES = {'mean over node orientations': 'dv_mean_ms_per_year', 'worst node orientation': 'dv_max_ms_per_year'}
DEFAULTS = dict(keep_e_max=0.05, keep_case='mean over node orientations', keep_margin=1.0,
                keep_low_ref_ms=130.0, keep_low_ref_km=50.0, keep_low_exp=0.82)


@lru_cache(maxsize=1)
def _table():
    d = json.loads(TABLE.read_text())
    lh = np.log(np.asarray(d['altitudes_km'], float))
    em = np.asarray(d['e_max_values'], float)
    tabs = {c: np.array([d[k][f'{e:g}'] for e in em], float) for c, k in CASES.items()}   # (n_emax, n_alt)
    durs = np.asarray(d['durations_years'], float)
    by_dur = {c: np.array([[d['dv_by_mission_years'][f'{T:g}'][f'{e:g}'][k] for e in em] for T in durs], float)
              for c, k in (('mean over node orientations', 'mean'), ('worst node orientation', 'max'))}
    return lh, em, tabs, d, durs, by_dur


def _get(a, k):
    return a.get(k, DEFAULTS[k]) if a is not None else DEFAULTS[k]


def _interp_he(tab, lh, em, h1_km, e_max):
    x = math.log(min(max(float(h1_km), math.exp(lh[0])), math.exp(lh[-1])))
    per_e = np.array([np.interp(x, lh, row) for row in tab])
    return float(np.interp(min(max(float(e_max), em[0]), em[-1]), em, per_e))


def keep_table_ms_per_year(h1_km, e_max=0.05, case='mean over node orientations', years=None):
    """Propagated value only (no low-orbit term, no margin). years=None: the full-run average (5 yr for
    h1 >= 1500 km, the most conservative); otherwise the mission-average rate dv(years)/years, interpolated
    between the computed durations (0.5-5 yr, clamped)."""
    lh, em, tabs, _, durs, by_dur = _table()
    case = case if case in tabs else 'mean over node orientations'
    if years is None:
        return _interp_he(tabs[case], lh, em, h1_km, e_max)
    vals = [_interp_he(t, lh, em, h1_km, e_max) for t in by_dur[case]]
    return float(np.interp(min(max(float(years), durs[0]), durs[-1]), durs, vals))


def keep_low_term(h1_km, a=None):
    """Low-orbit (mascon, LRO-anchored) power law without floor [m/s per yr]."""
    return _get(a, 'keep_low_ref_ms') * (_get(a, 'keep_low_ref_km') / max(float(h1_km), 1.0)) ** _get(a, 'keep_low_exp')


def keep_watch_ms_per_year(h1_km, a=None, years=None):
    """Watch-orbit keeping [m/s per year] for a circular polar orbit at h1_km. Reads keep_e_max, keep_case,
    keep_margin (and keep_low_ref_ms/_km/_exp for the low-orbit term) from the assumptions dict a.
    years (optional): watch duration; gives the mission-average rate (Kozai growth is slow at first, so short
    watches cost less per year). Default None = 5-yr average where computed (conservative)."""
    prop = keep_table_ms_per_year(h1_km, _get(a, 'keep_e_max'), _get(a, 'keep_case'), years)
    return _get(a, 'keep_margin') * max(prop, keep_low_term(h1_km, a))


def describe(a=None):
    _, em, _, d, _, _ = _table()
    return (f"Watch-orbit keeping from a propagation study (validation/keeping_study.py, "
            f"{d['altitudes_km'][0]}-{d['altitudes_km'][-1]} km, circular polar): Moon J2/J3/C22 + Earth + Sun, "
            f"e-reset policy at mean e > {_get(a, 'keep_e_max'):g} (table at e_max {', '.join(f'{e:g}' for e in em)}), "
            f"{_get(a, 'keep_case')}, x{_get(a, 'keep_margin'):g} margin; max with the low-orbit law "
            f"{_get(a, 'keep_low_ref_ms'):g} ({_get(a, 'keep_low_ref_km'):g}/h)^{_get(a, 'keep_low_exp'):g} for "
            f"mascons. Above ~15000 km the uncontrolled orbit impacts within months and the Earth tide reaches "
            f"1-5 % of lunar gravity (30000 km = half the Hill radius); values there are indicative only.")
