"""Run the coverage cases of the architecture trade and write data/coverage_cases.json.

Usage: python run_coverage.py [--procs 4]
About 25 s per spacecraft-year on one core.
"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

from coverage_n import coverage, summarize

OUT = Path(__file__).resolve().parent / 'data'
OUT.mkdir(exist_ok=True)

# (id, label, alt_km, focal_mm, cols, rows, sats[(raan_deg, u0_deg)])
CASES = [
    ('W1x15', '1 watcher, fifteen 25 mm heads (3 x 5)', 3000, 25, 3, 5, [(0, 0)]),
    ('W1x28', '1 watcher, twenty-eight 35 mm heads (4 x 7), head-count question', 3000, 35, 4, 7, [(0, 0)]),
    ('W1x60', '1 watcher, sixty 50 mm heads (6 x 10), head-count question', 3000, 50, 6, 10, [(0, 0)]),
    ('V625', 'validation: 625 km, 4x4 25 mm (S1 reference 21.4 h/yr median)', 625, 25, 4, 4, [(0, 0)]),
    ('W1x6', '1 watcher, 6 heads', 3000, 16, 2, 3, [(0, 0)]),
    ('W1x4', '1 watcher, 4 heads', 3000, 16, 2, 2, [(0, 0)]),
    ('W1x2', '1 watcher, 2 heads', 3000, 16, 1, 2, [(0, 0)]),
    ('W2x6p', '2 watchers, 6 heads, planes 90 deg apart', 3000, 16, 2, 3, [(0, 0), (90, 0)]),
    ('W2x6s', '2 watchers, 6 heads, same plane, 180 deg phased', 3000, 16, 2, 3, [(0, 0), (0, 180)]),
    ('W2x6q', '2 watchers, 6 heads, planes 90 deg apart, staggered 90 deg in phase', 3000, 16, 2, 3, [(0, 0), (90, 90)]),
    ('W3x6s', '3 watchers, 6 heads, same plane, 120 deg phased', 3000, 16, 2, 3, [(0, 0), (0, 120), (0, 240)]),
    ('W4x6s', '4 watchers, 6 heads, same plane, 90 deg phased', 3000, 16, 2, 3, [(0, 0), (0, 90), (0, 180), (0, 270)]),
    ('W2x4s', '2 watchers, 4 heads, same plane, 180 deg phased', 3000, 16, 2, 2, [(0, 0), (0, 180)]),
    ('W3x4s', '3 watchers, 4 heads, same plane, 120 deg phased', 3000, 16, 2, 2, [(0, 0), (0, 120), (0, 240)]),
    ('W3x2s', '3 watchers, 2 heads, same plane, 120 deg phased', 3000, 16, 1, 2, [(0, 0), (0, 120), (0, 240)]),
    ('W4x2s', '4 watchers, 2 heads, same plane, 90 deg phased', 3000, 16, 1, 2, [(0, 0), (0, 90), (0, 180), (0, 270)]),
    ('W3x6p', '3 watchers, 6 heads, planes 60 deg apart', 3000, 16, 2, 3, [(0, 0), (60, 0), (120, 0)]),
    ('W4x6p', '4 watchers, 6 heads, planes 45 deg apart', 3000, 16, 2, 3, [(0, 0), (45, 0), (90, 0), (135, 0)]),
    ('W2x4p', '2 watchers, 4 heads, planes 90 deg apart', 3000, 16, 2, 2, [(0, 0), (90, 0)]),
    ('W3x4p', '3 watchers, 4 heads, planes 60 deg apart', 3000, 16, 2, 2, [(0, 0), (60, 0), (120, 0)]),
    ('W3x2p', '3 watchers, 2 heads, planes 60 deg apart', 3000, 16, 1, 2, [(0, 0), (60, 0), (120, 0)]),
    ('W4x2p', '4 watchers, 2 heads, planes 45 deg apart', 3000, 16, 1, 2, [(0, 0), (45, 0), (90, 0), (135, 0)]),
]


def run(case):
    cid, label, alt, f, c, r, sats = case
    p, nea, h, dt = coverage(alt, f, c, r, sats)
    s = summarize(p, nea, h, dict(id=cid, label=label, alt_km=alt, focal_mm=f, heads_per_sc=c * r,
                                  n_sc=len(sats), sats=sats, dt_s=dt))
    print(cid, round(s['phi_geometric'], 4), round(s['min_h_per_yr']), flush=True)
    return s


if __name__ == '__main__':
    procs = int(sys.argv[sys.argv.index('--procs') + 1]) if '--procs' in sys.argv else 4
    only = [a for a in sys.argv[1:] if not a.startswith('--') and not a.isdigit()]
    cases = [c for c in CASES if not only or c[0] in only]
    with Pool(procs) as pool:
        res = pool.map(run, sorted(cases, key=lambda c: -len(c[6]) * (5 if c[2] < 1000 else 1)))
    path = OUT / 'coverage_cases.json'
    old = json.loads(path.read_text()) if path.exists() else {}
    old.update({r['id']: r for r in res})
    path.write_text(json.dumps(old, indent=1))
