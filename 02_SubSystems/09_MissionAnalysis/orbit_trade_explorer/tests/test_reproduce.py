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
    r = evaluate(REF, 'A', AS.merged({'assumptions': {'pair_gates_failures': 'inside pair gates (trade)', 'mass_model': 'S15 bottom-up (trade)'}}))
    n, p = r['science']['nominal'], r['science']['pessimistic']
    assert abs(n['p50'] - 199) <= 4 and abs(n['P40'] - 0.924) < 0.01 and abs(n['P100'] - 0.873) < 0.01
    assert abs(p['p50'] - 72) <= 3 and abs(p['P40'] - 0.868) < 0.015
    assert abs(n['flashes'] - 1199) / 1199 < 0.01
    assert math.isclose(r['localisation']['edge_km'], 1.2822, abs_tol=1e-3)


def test_workbook_mass_model():
    """Sheet 03 for 20 kg payload, 1400 m/s, 300 s with the Trailblazer ratio: 3.93 and 132.5 kg dry."""
    from leto_orbit.models import parametric_mass as PM
    r = PM.estimate(20, 1400, 300, 'Trailblazer')
    assert abs(r['ratio'] - 3.93) < 0.01 and abs(r['dry_kg'] - 132.5) < 0.5
    assert abs(PM.RATIOS['Ekpo'] - 7.47) < 0.01 and abs(PM.RATIOS['LADEE'] - 2.59) < 0.01
    assert PM.choose('auto', 10) == 'Ekpo' and PM.choose('auto', 20) == 'Trailblazer' and PM.choose('auto', 40) == 'LADEE'


def test_trade_1xC6_I_reproduced():
    """Trade T1 1xC6+I (watch 3.0 yr, imager in 300 km from arrival, 0.25 yr lag) at R = 0.96:
    median pairs 223 nominal / 80 pessimistic, 1439 flashes. Each spacecraft is sized on its own."""
    cfg = AS.merged({'assumptions': {'pair_gates_failures': 'inside pair gates (trade)', 'mass_model': 'S15 bottom-up (trade)',
                                     'survival_per_year': 0.96 ** (1 / 3.5)}})
    r = evaluate(dict(REF, watch_years=3.0), 'C+I', cfg, need_ft=lambda p: False)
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
    r = evaluate(dict(REF, watch_years=3.0), 'C+I', AS.merged({}), need_ft=lambda p: False)
    w, i = r['spacecraft_list']
    assert w['parametric']['model'] == 'interpolated' and i['parametric']['model'] == 'interpolated'
    assert math.isclose(r['spacecraft']['wet_kg'], w['wet_kg'] + i['wet_kg'])
    assert r['p_survive'] == r['p_survive_each'] and r['p_survive_all'] < r['p_survive_each']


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
    base = evaluate(REF, 'A', AS.merged({}), need_ft=lambda p: False)
    qc = evaluate(REF, 'A', AS.merged({'assumptions': {'cost_model': 'NASA QuickCost 5.0'}}), need_ft=lambda p: False)
    assert base['cost']['model'].startswith('Arney') and qc['cost']['model'].startswith('NASA QuickCost 5.0')
    sat = sum(v for k, v in qc['cost']['lines'].items() if 'QuickCost CER' in k)
    assert math.isclose(qc['cost']['lines']['Ground systems (6 %)'], 0.06 * sat)
