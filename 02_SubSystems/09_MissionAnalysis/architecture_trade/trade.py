"""Final architecture trade (2 Dec 2026): one consistent model behind every number in architecture_trade.md.

Inputs (from earlier steps in this folder):
  data/coverage_cases.json  (run_coverage.py)  watched share per layout, worst-band hours
  data/trade_results.json   (yields.py)        masses per option (S15 method)
  data/rate_model.json      (ratemodel.py)     per-flash precision of the MO-002 rate-model fit
Model pieces reused unchanged: the S14 joint model (pair and flash rates per unit watched share), the masses
(yields.py), the cost model (duration_cost.py) and the MO-001 slope curve (objectives.py).

Timeline (one rule for every option): the observation phase lasts W = 2.5 yr; all operations end at W + 0.5 yr.
  * combined spacecraft (A) watch until W, lower, and image their shared target list from W to W + 0.5;
  * a dedicated imager (I) sits in 300 km from arrival and images each site `lag` yr after its flash
    (0.25 yr reference, 0.5 yr sensitivity); camera-less watchers (C) watch until W + 0.5, but flashes later
    than W + 0.5 - lag can no longer be imaged.
Spacecraft fail at exponential random times with survival probability R over 3.5 yr (SYS-001).

Sensor cases: rev-5 nominal and pessimistic (event_response.py v3) and the measured IMX636 (m636, sensor trade
of 3 Nov 2026). Gates are defined in gates_* below and in the report, section 3.

Run: python trade.py   (about 1 min) -> data/trade_final.json, data/trade_final_tables.md
"""
import json
import math
from pathlib import Path

import numpy as np

import yields as Y
import decide as Dd
import duration_cost as DC
import objectives as O

HERE = Path(__file__).resolve().parent
RNG = np.random.default_rng(20261206)
N_MIN, N_FULL = 40, 100                 # revised MSC-001
EPS_MIN, EPS_FULL = 0.17, 0.10          # revised MSC-002
RATE = json.loads((HERE / 'data' / 'rate_model.json').read_text())
SENS = {'nominal': ('nominal', 'nominal_25mm'), 'pessimistic': ('pessimistic', 'pessimistic_25mm'),
        'measured': ('m636', 'm636_25mm')}
FT_MEAS = {6: 0.18, 15: 0.26}           # false triggers per hour per spacecraft, measured sensor (sensor trade Table 4)
FT_NOM6 = 0.39                          # rev-5 nominal, six heads
R_LIST = (1.0, 0.96, 0.95, 0.90, 0.85, 0.80)
AV60, AV35 = 0.60 / 0.70, 0.35 / 0.70   # availability fixed at 60 % / 35 % instead of the sampled 60-80 % (nominal 70 %)
SCEN = {'base': dict(), 'lag0.5': dict(lag=0.5), 'avail60': dict(avail=AV60), 'avail35': dict(avail=AV35),
        'no_end': dict(end=None)}        # no_end: the first-draft imager model (no end date for imaging)


def sigmas(heads, n_flash):
    m = RATE['15x25mm' if heads == 15 else '6x16mm']
    n = max(n_flash, 1e-9)
    return dict(pole_equator=m['smooth_p4']['pole_equator'] / math.sqrt(n),
                apex_antapex=m['smooth']['apex_antapex'] / math.sqrt(n))


def timeline(a, W):
    aw = dict(a)
    aw['watch'] = W if a['imaging'] == 'own' else W + 0.5
    return aw


def sim(a, Y1, R, cap, W=2.5, end='auto', lag=0.25, avail=1.0, stagger=False, kill=None):
    """Total pairs per draw for option a with observation phase W."""
    nw = a['n_watch']
    lam = -math.log(R) / Y.LIFE if R < 1 else 0.0
    T = RNG.exponential(1 / lam, (Y.NDRAW, nw + 1)) if lam > 0 else np.full((Y.NDRAW, nw + 1), np.inf)
    if kill:
        what, t = kill
        if what == 'watcher':        # a camera-less watcher if there is one, else watcher 0
            idx = nw - 1 if (a['imaging'] == 'dedicated' or a['cameras'] < nw) else 0
        else:                        # the imaging spacecraft (dedicated imager or camera carrier 0)
            idx = nw if a['imaging'] == 'dedicated' else 0
        T[:, idx] = np.minimum(T[:, idx], t)
    phi1 = a['phi'] / nw
    if a['imaging'] == 'own':
        Ww = np.full(nw, W); start = np.full(a['cameras'], W)
        if stagger:
            Ww[0] = W - 0.5; start[0] = W - 0.5
        stop = W + 0.5
        tw = np.minimum(T[:, :nw], Ww[None, :])
        img = np.clip((np.minimum(T[:, :a['cameras']], stop) - start[None, :]) / (stop - start[None, :]), 0, 1).max(1)
        expo = phi1 * tw.sum(1) * img
    else:
        tw = np.minimum(T[:, :nw], W + 0.5)
        e = W + 0.5 if end == 'auto' else (np.inf if end is None else end)
        cut = np.clip(np.minimum(T[:, nw], e) - lag, 0, None)
        expo = phi1 * np.minimum(tw, cut[:, None]).sum(1)
    return RNG.poisson(Y1 * avail * expo * cap)


def pstats(tot):
    p50 = float(np.median(tot))
    return dict(p10=float(np.percentile(tot, 10)), p50=p50, P30=float((tot >= 30).mean()), P80=float((tot >= 80).mean()),
                P40=float((tot >= N_MIN).mean()), P100=float((tot >= N_FULL).mean()), P150=float((tot >= 150).mean()),
                sigma_slope_p50=float(O.sigma_alpha(max(p50, 3))))


def main():
    import joint_model as jm
    from common import load_json
    cov = json.loads((HERE / 'data' / 'coverage_cases.json').read_text())
    er = load_json('event_response.json')
    pop = jm.population(400_000, jm.ALPHA * jm.S_NOM)
    Yr, FL, SITES = {}, {}, {}
    for names in SENS.values():
        for sname in names:
            pf = jm.p_flash(pop, jm.DetTable(er, sname), sname)
            Yr[sname] = Y.rate_samples(pop, pf, external=False)
            t = jm.yield_terms(pop, pf, phi=1.0)
            FL[sname], SITES[sname] = t['flashes'], t['sites_imaged']
    base = {b['id']: b for b in Dd.A}
    res = {}
    for a in [a for a in Y.arch_list(cov) if a['imaging'] != 'external']:
        b = base[a['id']]
        m = b['mass']
        r = dict(id=a['id'], n_sc=m['n_sc'], designs=Dd.designs(b), mass=m['wet_total'], dry=m['dry_total'], dv_max=m['dv_max'],
                 heads=a['heads'], n_watch=a['n_watch'], cameras=a['cameras'], imaging=a['imaging'],
                 band_h=b['min_band_h_scaled'], phi=a['phi'])
        r['cost'] = {k: DC.cost(a, m, **kw)['total'] for k, kw in (
            ('ref', {}), ('learn95', dict(S=0.95)), ('common_bus', dict(imager_bus_nr=0.25)),
            ('launch_x3', dict(k_launch=3.0)), ('launch_x5', dict(k_launch=5.0)),
            ('common_bus_launch_x5', dict(imager_bus_nr=0.25, k_launch=5.0)))}
        # false triggers scale with the number of trigger tests, i.e. with the number of 16 mm heads
        ft_sc = FT_MEAS[15] if a['heads'] == 15 else FT_MEAS[6] * a['heads'] / 6
        r['ft_measured'] = ft_sc * a['n_watch']
        r['ft_rev5_nominal'] = FT_NOM6 * a['heads'] / 6 * a['n_watch'] if a['heads'] != 15 else None
        for case, names in SENS.items():
            sname = names[1] if a['heads'] == 15 else names[0]
            c = r.setdefault(case, {})
            nfl = FL[sname] * a['phi'] * timeline(a, 2.5)['watch']
            c['flashes'] = nfl
            c['mo002'] = sigmas(a['heads'], nfl)
            for R in R_LIST:
                for sc, kw in SCEN.items():
                    cf, _ = Y.capacity_factor(timeline(a, 2.5), SITES[sname])
                    c[f'R{R}_{sc}'] = pstats(sim(a, Yr[sname], R, cf, **kw))
                if a['imaging'] == 'own' and a['n_watch'] == 2 and a['cameras'] == 2:
                    c[f'R{R}_stagger'] = pstats(sim(a, Yr[sname], R, cf, stagger=True))
            # single-point failures (SYS-012), no random losses
            spf = {'none': pstats(sim(a, Yr[sname], 1.0, cf)),
                   'watcher_at_start': pstats(sim(a, Yr[sname], 1.0, cf, kill=('watcher', 0.0))),
                   'imaging_at_start': pstats(sim(a, Yr[sname], 1.0, cf, kill=('imaging', 0.0))),
                   'imaging_midway': pstats(sim(a, Yr[sname], 1.0, cf, kill=('imaging', 2.75 if a['imaging'] == 'own' else 1.5)))}
            spf['mo002_watcher_at_start'] = sigmas(a['heads'], nfl * (1 - 1 / a['n_watch']))
            c['spf'] = spf
            # shorter observation phases
            for W in (2.0, 1.5, 1.0):
                aw = timeline(a, W)
                cfw, _ = Y.capacity_factor(aw, SITES[sname])
                c[f'W{W}_flashes'] = FL[sname] * a['phi'] * aw['watch']
                for R in (0.96, 0.90, 0.80):
                    c[f'W{W}_R{R}'] = pstats(sim(a, Yr[sname], R, cfw, W=W))
        for W in (2.0, 1.5, 1.0):
            mw = DC.masses_W(a, W)
            r[f'W{W}_mass'], r[f'W{W}_cost'] = mw['wet_total'], DC.cost(a, mw)['total']
        res[a['id']] = r
        print(a['id'], round(r['mass']), round(r['cost']['ref']), round(r['pessimistic']['R0.96_base']['P100'], 3), flush=True)
    out = dict(N_MIN=N_MIN, N_FULL=N_FULL, EPS_MIN=EPS_MIN, EPS_FULL=EPS_FULL, flashes_per_phi_yr=FL,
               sites_per_phi_yr=SITES, rate_model=RATE, archs=res)
    (HERE / 'data' / 'trade_final.json').write_text(json.dumps(out, indent=1))
    tables(out)


# ---------------- gates ----------------
FSCALE = {'base': 1.0, 'lag0.5': 1.0, 'avail60': AV60, 'avail35': AV35, 'no_end': 1.0}


def g_srr(r, R, sc='base', cases=('nominal', 'pessimistic')):
    """SRR as written: MR-003 band hours (geometric, scaled to S1), P(>=30) >= 0.95, P(>=80) >= 0.90."""
    return r['band_h'] >= 305.5 and all(r[c][f'R{R}_{sc}']['P30'] >= 0.95 and r[c][f'R{R}_{sc}']['P80'] >= 0.90 for c in cases)


def g_rev(r, R, sc='base', cases=('nominal', 'pessimistic'), eps=EPS_MIN, W=None):
    """Proposed objectives: P(>=40) >= 0.95, P(>=100) >= 0.90 (both sensor cases); MO-002 contrasts <= eps (nominal)."""
    k = f'W{W}_R{R}' if W else f'R{R}_{sc}'
    if not all(r[c][k]['P40'] >= 0.95 and r[c][k]['P100'] >= 0.90 for c in cases):
        return False
    n = r['nominal'][f'W{W}_flashes'] if W else r['nominal']['flashes'] * FSCALE[sc]
    s = sigmas(r['heads'], n)
    return s['pole_equator'] <= eps and s['apex_antapex'] <= eps


def g_spf(r, case='nominal'):
    s = r[case]['spf']
    return min(s[k]['P40'] for k in ('watcher_at_start', 'imaging_at_start', 'imaging_midway')) >= 0.95


def g_ft(r):
    return r['ft_measured'] < 1.0


def pick(A, test, cost='ref', mass_key='mass', cost_key=None):
    ok = {k: r for k, r in A.items() if test(r)}
    if not ok:
        return 'none', 'none', ''
    cf = (lambda k: ok[k][cost_key]) if cost_key else (lambda k: ok[k]['cost'][cost])
    bc = min(ok, key=cf); bm = min(ok, key=lambda k: ok[k][mass_key])
    singles = ', '.join(sorted(k for k in ok if ok[k]['n_sc'] == 1)) or '–'
    return f"{bc} (${cf(bc):.0f}M)", f"{bm} ({ok[bm][mass_key]:.0f} kg)", singles


ORDER = ('1xA6', '1xA15', '2xA4', '2xA6', '2xA15', '3xA2', '3xA4', '3xA6', '4xA2', '4xA6',
         '1A6+1C6', '1A6+2C6', '1xC6+I', '1xC15+I', '2xC6+I', '2xC15+I', '3xC6+I')


def tables(out):
    A = out['archs']
    yes = lambda b: 'pass' if b else 'fail'
    L = ['## T1 Options under the proposed objectives (W = 2.5 yr, end of operations 3.0 yr)\n',
         'Pairs: median at R = 0.96 (nominal / pessimistic / measured sensor). Flashes: expected detected flashes, nominal sensor.\n',
         '| Option | Spacecraft (designs) | Wet [kg] | Cost [$M] | Median pairs | P(≥40) pes, R 0.96 | P(≥100) pes, R 0.96 / 0.90 | Flashes | σ apex/antapex | Proposed gates R 0.96 / 0.90 | SRR gates R 0.96 / 0.90 |',
         '|---|---|---|---|---|---|---|---|---|---|---|']
    for k in ORDER:
        r = A[k]
        q = [r[c]['R0.96_base'] for c in SENS]
        L.append(f"| {k} | {r['n_sc']} ({r['designs']}) | {r['mass']:.0f} | {r['cost']['ref']:.0f} | {q[0]['p50']:.0f} / {q[1]['p50']:.0f} / {q[2]['p50']:.0f} | "
                 f"{q[1]['P40']:.2f} | {q[1]['P100']:.2f} / {r['pessimistic']['R0.9_base']['P100']:.2f} | {r['nominal']['flashes']:.0f} | "
                 f"{r['nominal']['mo002']['apex_antapex']:.3f} | {yes(g_rev(r, 0.96))} / {yes(g_rev(r, 0.9))} | {yes(g_srr(r, 0.96))} / {yes(g_srr(r, 0.9))} |")
    L += ['\n## T2 Winners by survival probability R\n',
          '| R | Gates | Lowest cost | Lowest mass | Single-spacecraft options passing |', '|---|---|---|---|---|']
    for R in R_LIST:
        for lab, t in (('SRR as written', lambda r, R=R: g_srr(r, R)), ('proposed', lambda r, R=R: g_rev(r, R))):
            c, m, s = pick(A, t)
            L.append(f'| {R} | {lab} | {c} | {m} | {s} |')
    L += ['\n## T3 Robustness of the selection (proposed gates)\n',
          '| Case | R = 0.96: lowest cost | R = 0.96: lowest mass | R = 0.90: lowest cost | R = 0.90: lowest mass | Single spacecraft passing at R = 0.96 |',
          '|---|---|---|---|---|---|']
    rows = [
        ('Reference', dict()),
        ('MO-002 full (≤ 0.10)', dict(eps=EPS_FULL)),
        ('Measured IMX636 replaces the pessimistic case', dict(cases=('nominal', 'measured'))),
        ('Availability fixed at 60 %', dict(sc='avail60')),
        ('Availability fixed at 60 %, measured sensor', dict(sc='avail60', cases=('nominal', 'measured'))),
        ('Availability at the SRR floor (35 %)', dict(sc='avail35')),
        ('Availability 35 %, measured sensor', dict(sc='avail35', cases=('nominal', 'measured'))),
        ('Imaging lag 0.5 yr', dict(sc='lag0.5')),
        ('First-draft imager model (no end date)', dict(sc='no_end')),
    ]
    for lab, kw in rows:
        c96, m96, s96 = pick(A, lambda r: g_rev(r, 0.96, **kw))
        c90, m90, _ = pick(A, lambda r: g_rev(r, 0.9, **kw))
        L.append(f'| {lab} | {c96} | {m96} | {c90} | {m90} | {s96} |')
    for lab, extra in (('+ SYS-012 single-point failures', g_spf), ('+ MR-005 mission-wide false triggers', g_ft),
                       ('+ both', lambda r: g_spf(r) and g_ft(r))):
        c96, m96, s96 = pick(A, lambda r: g_rev(r, 0.96) and extra(r))
        c90, m90, _ = pick(A, lambda r: g_rev(r, 0.9) and extra(r))
        L.append(f'| {lab} | {c96} | {m96} | {c90} | {m90} | {s96} |')
    L += ['\n## T4 Cost variants: lowest-cost option passing the proposed gates\n',
          '| Cost variant | R = 0.96 | R = 0.90 | R = 0.80 |', '|---|---|---|---|']
    for crit, lab in (('ref', 'Reference'), ('learn95', '95 % learning curve'), ('common_bus', 'Imager reuses the watcher bus (25 % of a new bus NR)'),
                      ('launch_x3', 'Lunar launch at 3× the SSO rideshare rate'), ('launch_x5', 'Lunar launch at 5×'),
                      ('common_bus_launch_x5', 'Common bus and launch ×5')):
        w = [pick(A, lambda r, R=R: g_rev(r, R), cost=crit)[0] for R in (0.96, 0.9, 0.8)]
        L.append(f'| {lab} | {w[0]} | {w[1]} | {w[2]} |')
    L += ['\n## T5 Cost of each option under the variants [$M]\n',
          '| Option | Reference | 95 % learning | Common imager bus | Launch ×3 | Launch ×5 |', '|---|---|---|---|---|---|']
    for k in ORDER:
        c = A[k]['cost']
        L.append(f"| {k} | {c['ref']:.0f} | {c['learn95']:.0f} | {c['common_bus']:.0f} | {c['launch_x3']:.0f} | {c['launch_x5']:.0f} |")
    L += ['\n## T6 Single-point failures (SYS-012), no other losses: median pairs nom / pes (P(≥40) nom / pes)\n',
          '| Option | No failure | Watcher lost at start | Imaging spacecraft lost at start | Imaging spacecraft lost halfway through its imaging | σ apex/antapex after a watcher loss |',
          '|---|---|---|---|---|---|']
    for k in ORDER:
        r = A[k]
        cells = []
        for s in ('none', 'watcher_at_start', 'imaging_at_start', 'imaging_midway'):
            n, p = r['nominal']['spf'][s], r['pessimistic']['spf'][s]
            cells.append(f"{n['p50']:.0f} / {p['p50']:.0f} ({n['P40']:.2f} / {p['P40']:.2f})")
        v = r['nominal']['spf']['mo002_watcher_at_start']['apex_antapex']
        L.append(f"| {k} | " + ' | '.join(cells) + f" | {'no flashes' if v > 10 else f'{v:.3f}'} |")
    L += ['\n## T7 Imaging schedule and availability: P(≥100) with the pessimistic sensor, R = 0.96\n',
          '| Option | Reference (lag 0.25 yr, end 3.0 yr) | Lag 0.5 yr | First-draft model (no end) | Availability 60 % | Availability 35 % | Staggered descents |',
          '|---|---|---|---|---|---|---|']
    for k in ORDER:
        p = A[k]['pessimistic']
        st = f"{p['R0.96_stagger']['P100']:.2f}" if 'R0.96_stagger' in p else '–'
        L.append(f"| {k} | {p['R0.96_base']['P100']:.2f} | {p['R0.96_lag0.5']['P100']:.2f} | {p['R0.96_no_end']['P100']:.2f} | "
                 f"{p['R0.96_avail60']['P100']:.2f} | {p['R0.96_avail35']['P100']:.2f} | {st} |")
    L += ['\n## T8 Shorter observation phase (proposed gates; the SRR fixes 2.5 yr, so these are what-if cases)\n',
          '| Observation phase | R | Lowest cost | Lowest mass | Single spacecraft passing |', '|---|---|---|---|---|']
    for W in (2.5, 2.0, 1.5, 1.0):
        for R in (0.96, 0.9, 0.8):
            if W == 2.5:
                c, m, s = pick(A, lambda r, R=R: g_rev(r, R))
            else:
                c, m, s = pick(A, lambda r, R=R, W=W: g_rev(r, R, W=W), mass_key=f'W{W}_mass', cost_key=f'W{W}_cost')
            L.append(f'| {W} yr | {R} | {c} | {m} | {s} |')
    L += ['\n## T9 P(≥100) with the pessimistic sensor by observation phase, R = 0.90\n',
          '| Option | 2.5 yr | 2.0 yr | 1.5 yr | 1.0 yr |', '|---|---|---|---|---|']
    for k in ('1xA6', '1xA15', '1xC15+I', '2xA6', '2xA15', '2xC6+I', '2xC15+I', '3xA6'):
        p = A[k]['pessimistic']
        L.append(f"| {k} | {p['R0.9_base']['P100']:.2f} | {p['W2.0_R0.9']['P100']:.2f} | {p['W1.5_R0.9']['P100']:.2f} | {p['W1.0_R0.9']['P100']:.2f} |")
    L += ['\n## T10 False triggers per hour, summed over all watchers (MR-005: < 1)\n',
          '| Option | Measured IMX636 | Rev-5 nominal (16 mm heads only) |', '|---|---|---|']
    for k in ORDER:
        r = A[k]
        L.append(f"| {k} | {r['ft_measured']:.2f} | {'–' if r['ft_rev5_nominal'] is None else f'{r['ft_rev5_nominal']:.2f}'} |")
    (HERE / 'data' / 'trade_final_tables.md').write_text('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
