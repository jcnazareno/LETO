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

    def terms(pop, pf, w, acc, r95, gsd, C, e_img, **kw):
        cut = orig(pop, pf, w, acc, r95, gsd, C, e_img=e_img, **kw)
        return dict(cut, pairs=orig(pop, pf, w, acc, r95, gsd, C, e_img=1e-300, **kw)['pairs'])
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
    lo = evaluate(dict(REF, img_cut=0.5), 'A', cfg)['science']['nominal']
    hi = evaluate(dict(REF, img_cut=2.0), 'A', cfg)['science']['nominal']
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


def test_trade_1xC6_I_reproduced(monkeypatch):
    """Trade T1 1xC6+I (watch 3.0 yr, imager in 300 km from arrival, 0.25 yr lag) at R = 0.96:
    median pairs 223 nominal / 80 pessimistic, 1439 flashes. Each spacecraft is sized on its own.
    Reproduced with the trade's own rules (S14 pair rule, nadir pixel scale), as for 1xA6."""
    _s14_pair_rule(monkeypatch)
    cfg = AS.merged({'assumptions': {'pair_gates_failures': 'inside pair gates (trade)', 'mass_model': 'S15 bottom-up (trade)',
                                     'survival_per_year': 0.96 ** (1 / 3.5)}})
    r = evaluate(dict(REF, watch_years=3.0), 'C+I', cfg)
    n, p = r['science']['nominal'], r['science']['pessimistic']
    assert abs(n['p50'] - 223) <= 4 and abs(p['p50'] - 80) <= 3
    assert abs(n['flashes'] - 1439) / 1439 < 0.01
    w, i = r['spacecraft_list']
    assert w['kind'] == 'C' and i['kind'] == 'I'
    assert 'lowering' not in w['dv_lines'] and abs(w['dv_lines']['capture'] - 628.85) < 0.1       # no orbit lowering
    assert abs(i['dv_lines']['capture'] - 783.9) < 0.1 and i['event_payload_kg'] == 0              # direct capture at 300 km
    assert abs(i['payload_kg'] - 12.1) < 1e-6
    assert math.isclose(r['spacecraft']['wet_kg'], w['wet_kg'] + i['wet_kg'])
    assert r['timeline']['mission_years'] == 3.0


def test_split_uses_workbook_per_spacecraft():
    """Workbook sheet 03 Note 2: one run per distinct spacecraft, wet masses summed; auto ratio per payload."""
    r = evaluate(dict(REF, watch_years=3.0), 'C+I', AS.merged({}))
    w, i = r['spacecraft_list']
    assert w['parametric']['model'] == 'interpolated' and i['parametric']['model'] == 'interpolated'
    assert math.isclose(r['spacecraft']['wet_kg'], w['wet_kg'] + i['wet_kg'])
    assert r['p_survive'] == r['p_survive_each'] and r['p_survive_all'] < r['p_survive_each']


def test_imaging_capacity():
    from leto_orbit import assumptions as AS
    from leto_orbit.models import capacity as CAP
    a = dict(AS.defaults()['assumptions'])
    img = dict(gsd_m=0.9, nx=9344, ny=7000, t_exp_s=0.0003)
    cap, d = CAP.capacity(img, 1.282, 0.5, a)
    # 2 x 1.282 km x 1.2 / 0.9 m = 3419 px side -> 11.7 Mpx x 12 bit / 2 = 70.1 Mbit per site
    assert abs(d['mbit_per_site'] - 70.1) < 0.5
    assert cap == min(d['n_data'], d['n_agility'])


def test_worker_evaluates_legacy_imaging_and_link_inputs():
    from leto_orbit.optimizer import _worker

    cfg = AS.defaults()
    for key in ('image_bits_per_site_pixel', 'downlink_gbit_day', 'imaging_sites_per_day', 'false_triggers_per_hour'):
        del cfg['assumptions'][key]
    cfg['assumptions'].update(image_bits=12, images_per_site=2, compression_ratio=3,
                              downlink_mbps=5, contact_h_per_day=1, link_efficiency=0.5)
    result = _worker((REF, 'A', cfg, 'screen'))
    assert 'error' not in result, result.get('error')
    assert math.isclose(result['watch_data']['downlink_gbit_per_day'], 9)
    assert math.isclose(result['science']['nominal']['capacity_detail']['mbit_per_site'],
                        (2400 * result['localisation']['edge_km'] / result['imager']['gsd_m']) ** 2 * 8 / 1e6)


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


def test_quickcost_cer():
    """QuickCost 5.0 satellite CER (QC5) evaluated by hand for 150 kg, planetary, ATP 2027, 36 months, 300 W,
    complexity 0.5, bus 0.6, instrument 0.8; and the cost-model switch."""
    from leto_orbit.models import quickcost as QC
    a = dict(AS.defaults()['assumptions'], qc_power_w=300.0)
    ln = (-1.17 + 0.135 - 0.0179 * 67 + 0.170 * math.log(36) + 1.09 * 0.5 + 0.682 * math.log(150)
          + 0.118 * math.log(300) + 0.926 * 0.6 + 0.462 * 0.8)
    c, inp = QC.satellite(150.0, 36.0, a)
    assert math.isclose(c, math.exp(ln), rel_tol=1e-12) and inp['atp'] == 67
    assert abs(QC.power_cer(150.0, 1.0) - math.exp(1.03 + 0.818 * math.log(150) + 0.639)) < 1e-9
    base = evaluate(REF, 'A', AS.merged({}))
    qc = evaluate(REF, 'A', AS.merged({'assumptions': {'cost_model': 'NASA QuickCost 5.0'}}))
    assert base['cost']['model'].startswith('Arney') and qc['cost']['model'].startswith('NASA QuickCost 5.0')
    sat = sum(v for k, v in qc['cost']['lines'].items() if 'QuickCost CER' in k)
    assert math.isclose(qc['cost']['lines']['Ground systems (6 %)'], 0.06 * sat)


def test_split_follows_review_rules():
    """C+I uses the imaging cut on the imager's site list, the steered pixel scale and the crater-camera FNUM check."""
    cfg = AS.merged({})
    lo = evaluate(dict(REF, watch_years=3.0, img_cut=0.5), 'C+I', cfg)
    hi = evaluate(dict(REF, watch_years=3.0, img_cut=2.0), 'C+I', cfg)
    assert hi['science']['nominal']['sites'] < lo['science']['nominal']['sites']
    assert lo['imager']['gsd_steer_radial_m'] > lo['imager']['gsd_m']
    pinned = AS.merged({'variables': {'imager_aperture_mm': {'free': False, 'value': 400.0},
                                      'imager_focal_mm': {'free': False, 'value': 300.0}}})
    r = evaluate(dict(REF, watch_years=3.0, imager_aperture_mm=400.0, imager_focal_mm=300.0), 'C+I', pinned,
                 early_exit=True)
    assert r['design']['imager_aperture_mm'] == 400.0 and 'FNUM' in r['failed']


def test_constellation_learning_curve_and_one_development():
    """nxA: one development per design, n flight units on the learning curve, one launch per spacecraft."""
    from leto_orbit.evaluate import evaluate
    cfg = AS.merged({})
    one = evaluate(REF, 'A', cfg, early_exit=True)['cost']['lines']
    two = evaluate(REF, '2xA', cfg, early_exit=True)['cost']['lines']
    S = cfg['assumptions']['learning_curve']
    assert math.isclose(two['Combined spacecraft bus development (NR)'], one['Bus development (NR)'])
    assert math.isclose(two['Combined spacecraft bus flight units (x2)'],
                        one['Bus flight unit'] * (1 + 2 ** (math.log(S) / math.log(2))))
    assert math.isclose(two['Combined spacecraft launch (rideshare floor) (x2)'], 2 * one['Launch (rideshare floor)'])


def test_constellation_failure_mc_reduces_to_one_watcher():
    """n_watch = 1 gives the earlier draws exactly; without failures n watchers give the same total exposure."""
    import numpy as np
    from leto_orbit.models import science as SCI
    Y1 = np.full(SCI.NDRAW, 100.0)
    for route in ('own', 'dedicated', 'ext'):
        a = SCI.failure_mc(Y1, 0.1, 2.5, 0.5, 0.03, 1.0, route)
        b = SCI.failure_mc(Y1, 0.1, 2.5, 0.5, 0.03, 1.0, route, n_watch=1)
        assert (a == b).all()
        c = SCI.failure_mc(Y1, 0.2, 2.5, 0.5, 0.0, 1.0, route, n_watch=2)
        d = SCI.failure_mc(Y1, 0.2, 2.5, 0.5, 0.0, 1.0, route, n_watch=1)
        assert (c == d).all()


def test_phased_watchers_add_coverage():
    """Trade section 5.1 (W2x6s, W3x6s): watchers phased in one plane multiply the watched share by 2.00 and 3.00
    and leave the per-flash MO-002 precision unchanged."""
    one, _ = COV.raw(3000, 16, 2, 3, 'along-track', 'screen')
    for n in (2, 3):
        out, _ = COV.raw(3000, 16, 2, 3, 'along-track', 'screen', n_watch=n)
        assert abs(out['phi_geometric'] / one['phi_geometric'] - n) < 0.01 * n
        assert abs(out['sigma_apex_antapex'] - one['sigma_apex_antapex']) < 0.01


def test_constellation_redundancy_and_quickcost_units():
    """Watchers are 1-out-of-n redundant in REL; QuickCost prices units 2..n at qc_unit_fraction of the CER."""
    cfg = AS.merged({})
    p = evaluate(REF, 'A', cfg)['p_survive_each']
    r2 = evaluate(REF, '2xA', cfg)
    assert math.isclose(r2['p_survive'], 1 - (1 - p) ** 2)
    ci = evaluate(REF, '2xC+I', cfg)
    assert math.isclose(ci['p_survive'], ci['p_survive_each'])        # the single imager limits 'each spacecraft'
    cfg['assumptions']['cost_model'] = 'NASA QuickCost 5.0'
    one = evaluate(REF, 'A', cfg, early_exit=True)['cost']['lines']
    three = evaluate(REF, '3xA', cfg, early_exit=True)['cost']['lines']
    cer = one['Spacecraft incl. instruments, PM/SE/S&MA (QuickCost CER)']
    q = math.log(cfg['assumptions']['learning_curve']) / math.log(2)
    extra = next(v for k, v in three.items() if k.startswith('Spacecraft units 2-3'))
    assert math.isclose(extra, 0.40 * cer * (2 ** q + 3 ** q))


def test_constellation_coverage_is_one_watcher_times_n():
    one, _ = COV.watched_share(3000, 16, 2, 3, 'along-track', 'screen')
    three, _ = COV.watched_share(3000, 16, 2, 3, 'along-track', 'screen', n_watch=3)
    assert math.isclose(three['phi'], 3 * one['phi']) and three['range_weights'] == one['range_weights']
    assert three['sigma_apex_antapex'] == one['sigma_apex_antapex']


def test_cache_reads_past_blank_and_damaged_lines(tmp_path, monkeypatch):
    """A blank or damaged line (two processes appending at once) must not hide the records after it."""
    from leto_orbit import cache
    monkeypatch.setattr(cache, 'CACHE', tmp_path)
    monkeypatch.setattr(cache, '_MEM', {})
    monkeypatch.setattr(cache, '_POS', {})
    cache.put('t', 'v', {'x': 1}, 1)
    with open(tmp_path / 't.jsonl', 'a') as f:
        f.write('\n{"key": broken\n')
    cache.put('t', 'v', {'x': 2}, 2)
    monkeypatch.setattr(cache, '_MEM', {})
    monkeypatch.setattr(cache, '_POS', {})
    assert cache.get('t', 'v', {'x': 1}) == 1 and cache.get('t', 'v', {'x': 2}) == 2


def test_minimum_dry_mass_floor():
    """A small dedicated imager is raised to the 16 kg dry minimum at the same mass ratio; 0 turns the floor off;
    spacecraft above the floor are unchanged."""
    d = dict(REF, watch_years=3.0, imager_aperture_mm=50.0)
    off = evaluate(d, 'C+I', AS.merged({'assumptions': {'min_dry_kg': 0.0}}))
    on = evaluate(d, 'C+I', AS.merged({}))
    (w0, i0), (w1, i1) = off['spacecraft_list'], on['spacecraft_list']
    assert i0['dry_kg'] < 16.0 and i1['dry_kg'] == 16.0
    assert math.isclose(i1['wet_kg'] / i1['dry_kg'], i0['wet_kg'] / i0['dry_kg'])
    assert math.isclose(i1['propellant_kg'], i1['wet_kg'] - i1['dry_kg'])
    assert w1['wet_kg'] == w0['wet_kg']
    assert on['cost']['total'] > off['cost']['total']
