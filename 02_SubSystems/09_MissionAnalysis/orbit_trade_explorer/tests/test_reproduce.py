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


def _s14_pair_rule(monkeypatch):
    """Restore the S14 rule (true pairs not limited to imaged sites) on a separate cache key, for reproduction only."""
    from leto_orbit.models import science as SCI
    orig = SCI.terms

    def terms(pop, pf, w, acc, r95, gsd, e_img=SCI.jm.E_IMG, **kw):
        return orig(pop, pf, w, acc, r95, gsd, e_img=0.0 + 1e-300, **kw) | {
            k: v for k, v in orig(pop, pf, w, acc, r95, gsd, e_img=e_img, **kw).items() if k != 'pairs'}
    monkeypatch.setattr(SCI, 'terms', terms)
    monkeypatch.setattr(SCI, 'VERSION', SCI.VERSION + '-s14-pair-rule-test')
    monkeypatch.setattr(G, 'steered_gsd', lambda h2, ifov, off: (ifov * h2 * 1000.0,) * 2)   # nadir pixel scale


def test_trade_1xA6_reproduced(monkeypatch):
    """Trade heads.json 1xA6 at R = 0.90: nominal p50 199, P40 0.924, P100 0.873; pessimistic p50 72, P40 0.868.
    Reproduced with the trade's own rules: pairs counted at all located sites (S14), nadir pixel scale (no steering
    penalty). The false-pair subtraction (0.5 % here) stays on and is inside the tolerance."""
    _s14_pair_rule(monkeypatch)
    r = evaluate(REF, 'A', AS.merged({'assumptions': {'pair_gates_failures': 'inside pair gates (trade)',
                                                      'mass_model': 'S15 bottom-up (trade)'}}))
    n, p = r['science']['nominal'], r['science']['pessimistic']
    assert abs(n['p50'] - 199) <= 4 and abs(n['P40'] - 0.924) < 0.01 and abs(n['P100'] - 0.873) < 0.015
    assert abs(p['p50'] - 72) <= 3 and abs(p['P40'] - 0.868) < 0.015
    assert abs(n['flashes'] - 1199) / 1199 < 0.01
    assert math.isclose(r['localisation']['edge_km'], 1.2822, abs_tol=1e-3)


def test_pairs_follow_the_imaging_cut():
    """Review finding 1: pairs, sites and false pairs use one selection rule, so a higher cut never adds pairs."""
    cfg = AS.merged({})
    lo = evaluate(dict(REF, img_cut=0.5), 'A', cfg, need_ft=lambda p: False)['science']['nominal']
    hi = evaluate(dict(REF, img_cut=2.0), 'A', cfg, need_ft=lambda p: False)['science']['nominal']
    assert hi['sites'] < lo['sites'] and hi['pairs_no_failure'] < lo['pairs_no_failure']


def test_steered_gsd():
    """Review finding 4: radial pixel scale at 20 deg steering from 300 km is 1.054 m for a 0.897 m nadir GSD."""
    g_r, g_c = G.steered_gsd(300, 2.99e-6, 20)
    assert abs(g_r - 1.054) < 0.002 and g_c < g_r


def test_pins_and_bounds_respected():
    """Review finding 5: a pinned aperture is never moved, and grid rounding never leaves the bounds."""
    from leto_orbit import optimizer as OPT
    cfg = AS.merged({'variables': {'aperture_mm': {'free': False, 'value': 30.0}, 'focal_mm': {'free': False, 'value': 16.0}}})
    r = evaluate(dict(REF, aperture_mm=30.0, focal_mm=16.0), 'A', cfg, early_exit=True)
    assert r['design']['aperture_mm'] == 30.0 and 'FNUM' in r['failed']
    cfg = AS.merged({'variables': {'focal_mm': {'min': 8.0, 'max': 9.3}}})
    assert OPT.snap('focal_mm', 9.3, cfg) <= 9.3
    a = OPT.Optimizer(AS.merged({}), max_evals=10)
    assert a.key(['C+ext']) != a.key(['A', 'C+ext'])


def test_workbook_mass_model():
    """Sheet 03 for 20 kg payload, 1400 m/s, 300 s with the Trailblazer ratio: 3.93 and 132.5 kg dry."""
    from leto_orbit.models import parametric_mass as PM
    r = PM.estimate(20, 1400, 300, 'Trailblazer')
    assert abs(r['ratio'] - 3.93) < 0.01 and abs(r['dry_kg'] - 132.5) < 0.5
    assert abs(PM.RATIOS['Ekpo'] - 7.47) < 0.01 and abs(PM.RATIOS['LADEE'] - 2.59) < 0.01
    assert PM.choose('auto', 10) == 'Ekpo' and PM.choose('auto', 20) == 'Trailblazer' and PM.choose('auto', 40) == 'LADEE'


def test_imaging_capacity():
    from leto_orbit import assumptions as AS
    from leto_orbit.models import capacity as CAP
    a = dict(AS.defaults()['assumptions'])
    img = dict(gsd_m=0.9, nx=9344, ny=7000, t_exp_s=0.0003)
    cap, d = CAP.capacity(300.0, img, 1.282, 0.5, a)
    # 2 x 1.282 km x 1.2 / 0.9 m = 3419 px side -> 11.7 Mpx x 12 bit / 2 = 70.1 Mbit per site
    assert abs(d['mbit_per_site'] - 70.1) < 0.5
    assert cap == min(d['n_data'], d['n_agility'])


def test_interpolated_bus_is_continuous():
    """Default mass model: bus mass through the three reference missions, no jump at 15 / 30 kg, increasing."""
    from leto_orbit.models import parametric_mass as PM
    for x, y in PM.anchors():
        assert abs(PM.bus_interp(x) - y) < 1e-9
    xs = [1 + 0.1 * i for i in range(800)]
    ys = [PM.bus_interp(x) for x in xs]
    assert all(b > a for a, b in zip(ys, ys[1:]))
    assert abs(PM.bus_interp(15.01) - PM.bus_interp(14.99)) < 0.05
    assert abs(PM.estimate(20, 1400, 300, 'interp')['dry_kg'] - PM.estimate(20, 1400, 300, 'Trailblazer')['dry_kg']) < 1e-6
