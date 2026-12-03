"""Checks that the generalised models reproduce the architecture trade at its own design point.

Run: python -m pytest tests  (from orbit_trade_explorer/; uses the cache, about 30 s on a cold cache)
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from leto_orbit import assumptions as AS          # noqa: E402
from leto_orbit.evaluate import evaluate           # noqa: E402
from leto_orbit.models import coverage as COV      # noqa: E402
from leto_orbit.models import geometry as G        # noqa: E402

REF = {v['key']: v['value'] for v in AS.VARIABLES}


def test_localisation_matches_explorer():
    loc = G.localisation(3000, 16, 0.1, 48, 150)
    assert abs(loc['edge_km'] - 1.2822) < 1e-3 and abs(loc['nadir_km'] - 0.5558) < 1e-3


def test_delta_v_matches_s15():
    assert abs(G.capture_dv(3000, 0.8) - 628.85) < 0.1
    assert abs(G.hohmann_dv(3000, 300) - 511.60) < 0.1


def test_mo002_precision_matches_ratemodel():
    out, _ = COV.raw(3000, 16, 2, 3, 'along-track', 'screen')
    assert abs(out['sigma_pole_equator'] - 3.2424) < 0.01
    assert abs(out['sigma_apex_antapex'] - 3.8073) < 0.01


def test_trade_1xA6_reproduced():
    """Trade heads.json 1xA6 at R = 0.90: nominal p50 199, P40 0.924, P100 0.873; pessimistic p50 72, P40 0.868."""
    r = evaluate(REF, 'A', AS.merged({'assumptions': {'pair_gates_failures': 'inside pair gates (trade)'}}))
    n, p = r['science']['nominal'], r['science']['pessimistic']
    assert abs(n['p50'] - 199) <= 4 and abs(n['P40'] - 0.924) < 0.01 and abs(n['P100'] - 0.873) < 0.01
    assert abs(p['p50'] - 72) <= 3 and abs(p['P40'] - 0.868) < 0.015
    assert abs(n['flashes'] - 1199) / 1199 < 0.01
    assert math.isclose(r['localisation']['edge_km'], 1.2822, abs_tol=1e-3)
