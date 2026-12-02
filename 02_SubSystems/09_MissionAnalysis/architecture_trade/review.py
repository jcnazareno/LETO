"""Trade re-run for the external review (2 Dec 2026), with the revised MO-001 and the fitted-rate MO-002.

What this adds to yields.py / objectives.py (same S14 joint model, same masses and cost model):
  * Sensor cases: rev-5 nominal and pessimistic (as before) plus the measured IMX636 case (m636 / m636_25mm,
    sensor trade of 3 Nov 2026).
  * MO-001 (revised): P(>= 40 pairs) and P(>= 100 pairs); slope precision at the median sample (S14 curve).
  * MO-002 (fitted rate model, ratemodel.py): sigma of ln(pole/equator) and ln(apex/antapex) for the expected
    number of detected flashes. Per-flash sigmas from data/rate_model.json.
  * Review 1: availability. The yield model already applies 60-80 % availability; 'avail_floor' scales the
    rate to the SRR floor of 35 % (x 0.35/0.70).
  * Review 2: imaging schedule. 'ref' is the earlier model (dedicated imager images each site 0.25 yr after the
    flash, no end date). 'end3' ends all operations 3.0 yr into the observation phase (2.5 yr watching + 0.5 yr
    imaging, the combined spacecraft's timeline), so a dedicated imager cannot image flashes from the last
    0.25 yr. 'end3_lag0.5' uses a 0.5-yr lag (one full S4 six-month access window).
    'stagger' (2xA6, 2xA15): watcher 1 lowers at 2.0 yr and images for 1.0 yr; watcher 2 lowers at 2.5 yr.
  * Review 3: single-point failures (SYS-012), with no random losses: a watcher lost at the start of science
    operations; the imaging spacecraft lost at the start; the imaging spacecraft lost halfway through its
    imaging work.
  * Review 4: mission-wide false-trigger sum (MR-005, < 1 per hour over all heads) from the sensor trade
    (texture edge in 1 % of trigger groups, the binding case).
  * Review 5: cost with a common bus for the imager (25 % of a new bus NR for delta qualification) and with a
    lunar launch priced at 3x and 5x the SSO rideshare rate.

Run: python review.py   (needs data/coverage_cases.json, data/trade_results.json, data/rate_model.json)
Writes data/review.json and data/review_tables.md.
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
RNGR = np.random.default_rng(20261205)
N_MIN, N_FULL = 40, 100
EPS_MIN, EPS_FULL = 0.17, 0.10
RATE = json.loads((HERE / 'data' / 'rate_model.json').read_text())
SENS = {'nominal': ('nominal', 'nominal_25mm'), 'pessimistic': ('pessimistic', 'pessimistic_25mm'),
        'measured': ('m636', 'm636_25mm')}
# false triggers per hour per spacecraft, texture edge in 1 % of groups (sensor trade Table 4)
FT = {'nominal': {6: 0.39, 15: None}, 'measured': {6: 0.18, 15: 0.26}}
SCEN = {'ref': dict(end=None, lag=0.25), 'end3': dict(end=3.0, lag=0.25), 'end3_lag0.5': dict(end=3.0, lag=0.5)}


def sigmas(a, n_flash):
    m = RATE['15x25mm' if a['heads'] == 15 else '6x16mm']
    n = max(n_flash, 1e-9)
    return dict(pole_equator=m['smooth_p4']['pole_equator'] / math.sqrt(n),
                apex_antapex=m['smooth']['apex_antapex'] / math.sqrt(n))


def sim(a, Y1, R, cap, end=None, lag=0.25, avail=1.0, stagger=False, kill=None, rng=RNGR):
    """Total pairs per draw. kill = ('watcher' | 'imaging', time): a deterministic single failure."""
    nw = a['n_watch']
    lam = -math.log(R) / Y.LIFE if R < 1 else 0.0
    T = rng.exponential(1 / lam, (Y.NDRAW, nw + 1)) if lam > 0 else np.full((Y.NDRAW, nw + 1), np.inf)
    if kill:
        what, t = kill
        if what == 'watcher':
            # a camera-less watcher if there is one, else watcher 0 (which then also loses its camera)
            idx = nw - 1 if (a['imaging'] == 'own' and a['cameras'] < nw) else 0
            if a['imaging'] == 'own' and a['cameras'] < nw:
                idx = nw - 1
            T[:, idx] = np.minimum(T[:, idx], t)
        elif what == 'imaging':
            idx = nw if a['imaging'] == 'dedicated' else 0
            T[:, idx] = np.minimum(T[:, idx], t)
    phi1 = a['phi'] / nw
    W = np.full(nw, a['watch'])
    if a['imaging'] == 'own':
        start = np.full(a['cameras'], a['watch'])
        if stagger:
            W[0] = 2.0; start[0] = 2.0
        stop = a['watch'] + 0.5
        tw = np.minimum(T[:, :nw], W[None, :])
        img = np.clip((np.minimum(T[:, :a['cameras']], stop) - start[None, :]) / (stop - start[None, :]), 0, 1).max(1)
        expo = phi1 * tw.sum(1) * img
    else:
        tw = np.minimum(T[:, :nw], W[None, :])
        last = np.minimum(T[:, nw], end if end is not None else np.inf)
        cut = np.clip(last - lag, 0, None)
        expo = phi1 * np.minimum(tw, cut[:, None]).sum(1)
    return rng.poisson(Y1 * avail * expo * cap)


def pstats(tot):
    p50 = float(np.median(tot))
    return dict(p10=float(np.percentile(tot, 10)), p50=p50, P40=float((tot >= N_MIN).mean()),
                P100=float((tot >= N_FULL).mean()), sigma_slope_p50=float(O.sigma_alpha(max(p50, 3))))


def main():
    import joint_model as jm
    from common import load_json
    cov = json.loads((HERE / 'data' / 'coverage_cases.json').read_text())
    er = load_json('event_response.json')
    pop = jm.population(400_000, jm.ALPHA * jm.S_NOM)
    Yr, FL, SITES = {}, {}, {}
    for case, names in SENS.items():
        for sname in names:
            pf = jm.p_flash(pop, jm.DetTable(er, sname), sname)
            Yr[sname] = Y.rate_samples(pop, pf, external=False)
            t = jm.yield_terms(pop, pf, phi=1.0)
            FL[sname], SITES[sname] = t['flashes'], t['sites_imaged']
    archs = [a for a in Y.arch_list(cov) if a['imaging'] != 'external']
    base = {b['id']: b for b in Dd.A}
    res = {}
    for a in archs:
        m = base[a['id']]['mass']
        r = dict(id=a['id'], n_sc=m['n_sc'], mass=m['wet_total'], heads=a['heads'], n_watch=a['n_watch'],
                 imaging=a['imaging'], watch=a['watch'])
        r['cost'] = {k: DC.cost(a, m, **kw)['total'] for k, kw in (
            ('ref', {}), ('common_bus', dict(imager_bus_nr=0.25)), ('launch_x3', dict(k_launch=3.0)),
            ('launch_x5', dict(k_launch=5.0)), ('common_bus_launch_x5', dict(imager_bus_nr=0.25, k_launch=5.0)))}
        for case, names in SENS.items():
            sname = names[1] if a['heads'] == 15 else names[0]
            cf, _ = Y.capacity_factor(a, SITES[sname])
            c = r.setdefault(case, {})
            nfl = FL[sname] * a['phi'] * a['watch']
            c['flashes'] = nfl
            c['mo002'] = sigmas(a, nfl)
            c['mo002_avail_floor'] = sigmas(a, nfl * 0.5)
            if case in FT:
                v = FT[case].get(a['heads'])
                c['false_triggers_per_h'] = None if v is None else v * a['n_watch']
            for R in (0.96, 0.90, 0.80):
                for sc, kw in SCEN.items():
                    if a['imaging'] == 'own' and sc != 'ref':
                        continue
                    c[f'R{R}_{sc}'] = pstats(sim(a, Yr[sname], R, cf, **kw))
                c[f'R{R}_avail_floor'] = pstats(sim(a, Yr[sname], R, cf, avail=0.5, **SCEN['end3']))
                if a['imaging'] == 'own' and a['n_watch'] == 2 and a['cameras'] == 2:
                    c[f'R{R}_stagger'] = pstats(sim(a, Yr[sname], R, cf, stagger=True))
            # single-point failures, no random losses, consistent end of operations
            kw = SCEN['end3']
            spf = {}
            spf['none'] = pstats(sim(a, Yr[sname], 1.0, cf, **kw))
            spf['watcher_at_start'] = pstats(sim(a, Yr[sname], 1.0, cf, kill=('watcher', 0.0), **kw))
            spf['imaging_at_start'] = pstats(sim(a, Yr[sname], 1.0, cf, kill=('imaging', 0.0), **kw))
            t_mid = a['watch'] + 0.25 if a['imaging'] == 'own' else 1.5
            spf['imaging_midway'] = pstats(sim(a, Yr[sname], 1.0, cf, kill=('imaging', t_mid), **kw))
            # flashes after losing a watcher at the start (MO-002)
            lost = 1.0 / a['n_watch']
            spf['mo002_watcher_at_start'] = sigmas(a, nfl * (1 - lost))
            c['spf'] = spf
        res[a['id']] = r
        print(a['id'], round(r['mass']), round(r['cost']['ref']), {k: round(r['nominal'][f'R0.96_{k}']['P100'], 3)
              for k in SCEN if f'R0.96_{k}' in r['nominal']}, flush=True)
    out = dict(N_MIN=N_MIN, N_FULL=N_FULL, EPS_MIN=EPS_MIN, EPS_FULL=EPS_FULL, flashes_per_phi_yr=FL,
               rate_model=RATE, archs=res)
    (HERE / 'data' / 'review.json').write_text(json.dumps(out, indent=1))
    tables(out)


# ---------------- gates and tables ----------------

def key(r, R, sc):
    k = f'R{R}_{sc}'
    return k if k in r['nominal'] else f'R{R}_ref'


def g_mo1(r, R, sc='end3', cases=('nominal', 'pessimistic'), pfull=0.90):
    return all(r[c][key(r, R, sc)]['P40'] >= 0.95 and r[c][key(r, R, sc)]['P100'] >= pfull for c in cases)


def g_mo2(r, eps, case='nominal', floor=False):
    s = r[case]['mo002_avail_floor' if floor else 'mo002']
    return s['pole_equator'] <= eps and s['apex_antapex'] <= eps


def g_spf(r, case='nominal'):
    s = r[case]['spf']
    return min(s[k]['P40'] for k in ('watcher_at_start', 'imaging_at_start', 'imaging_midway')) >= 0.95


def g_ft(r):
    v = r['measured'].get('false_triggers_per_h')
    return v is None or v < 1.0


def pick(out, test, crit='ref'):
    ok = {k: r for k, r in out['archs'].items() if test(r)}
    if not ok:
        return 'none', 'none'
    bc = min(ok, key=lambda k: ok[k]['cost'][crit]); bm = min(ok, key=lambda k: ok[k]['mass'])
    return f"{bc} (${ok[bc]['cost'][crit]:.0f}M)", f"{bm} ({ok[bm]['mass']:.0f} kg)"


def tables(out):
    A = out['archs']
    L = ['## MO-002 as a fitted rate model: detected flashes and fit precision (no spacecraft losses)\n',
         f"Per-flash sigma (6 × 16 mm map): ln(pole/equator) {out['rate_model']['6x16mm']['smooth_p4']['pole_equator']:.2f} "
         f"(with a P4 term), ln(apex/antapex) {out['rate_model']['6x16mm']['smooth']['apex_antapex']:.2f}. "
         f"Thresholds: minimum ≤ {EPS_MIN}, full ≤ {EPS_FULL}.\n",
         '| Option | Spacecraft | Wet [kg] | Cost [$M] | Flashes nom / pes / meas | σ ln(pole/eq) nom / pes / meas | σ ln(apex/antapex) nom / pes / meas | False triggers/h (meas) |',
         '|---|---|---|---|---|---|---|---|']
    for k, r in sorted(A.items(), key=lambda kv: kv[1]['cost']['ref']):
        f = [r[c]['flashes'] for c in SENS]; pe = [r[c]['mo002']['pole_equator'] for c in SENS]
        aa = [r[c]['mo002']['apex_antapex'] for c in SENS]
        ft = r['measured'].get('false_triggers_per_h')
        L.append(f"| {k} | {r['n_sc']} | {r['mass']:.0f} | {r['cost']['ref']:.0f} | {f[0]:.0f} / {f[1]:.0f} / {f[2]:.0f} | "
                 f"{pe[0]:.3f} / {pe[1]:.3f} / {pe[2]:.3f} | {aa[0]:.3f} / {aa[1]:.3f} / {aa[2]:.3f} | "
                 f"{'n/a' if ft is None else f'{ft:.2f}'} |")
    for R in ('0.96', '0.9'):
        L += [f'\n## MO-001 (revised) at R = {R}: P(≥{N_MIN}) / P(≥{N_FULL}), consistent end of operations (3.0 yr)\n',
              '| Option | Median pairs nom / pes / meas | P(≥40) nom / pes / meas | P(≥100) nom / pes / meas | '
              'P(≥100) pes, earlier imager model | P(≥100) pes, 0.5-yr imaging lag | P(≥100) pes, 35 % availability | σ slope at median (nom) |',
              '|---|---|---|---|---|---|---|---|']
        for k, r in sorted(A.items(), key=lambda kv: kv[1]['cost']['ref']):
            kk = key(r, R, 'end3')
            q = [r[c][kk] for c in SENS]
            ref = r['pessimistic'][key(r, R, 'ref')]['P100']; l5 = r['pessimistic'][key(r, R, 'end3_lag0.5')]['P100']
            fl = r['pessimistic'][f'R{R}_avail_floor']['P100']
            L.append(f"| {k} | {q[0]['p50']:.0f} / {q[1]['p50']:.0f} / {q[2]['p50']:.0f} | "
                     f"{q[0]['P40']:.2f} / {q[1]['P40']:.2f} / {q[2]['P40']:.2f} | {q[0]['P100']:.2f} / {q[1]['P100']:.2f} / {q[2]['P100']:.2f} | "
                     f"{ref:.2f} | {l5:.2f} | {fl:.2f} | {q[0]['sigma_slope_p50']:.3f} |")
    L += ['\n## Staggered descents (2xA6, 2xA15): P(≥100) pessimistic, simultaneous vs staggered\n',
          '| Option | R | Simultaneous (both lower at 2.5 yr) | Staggered (one lowers at 2.0 yr) | Median pairs nom, simultaneous / staggered |',
          '|---|---|---|---|---|']
    for k in ('2xA6', '2xA15'):
        r = A[k]
        for R in ('0.96', '0.9', '0.8'):
            L.append(f"| {k} | {R} | {r['pessimistic'][f'R{R}_ref']['P100']:.2f} | {r['pessimistic'][f'R{R}_stagger']['P100']:.2f} | "
                     f"{r['nominal'][f'R{R}_ref']['p50']:.0f} / {r['nominal'][f'R{R}_stagger']['p50']:.0f} |")
    L += ['\n## Single-point failures (SYS-012), no other losses: median pairs and P(≥40), nominal / pessimistic sensor\n',
          '| Option | No failure | Watcher lost at start | Imaging spacecraft lost at start | Imaging spacecraft lost midway | MO-002 σ apex/antapex after watcher loss (nom) |',
          '|---|---|---|---|---|---|']
    for k, r in sorted(A.items(), key=lambda kv: kv[1]['cost']['ref']):
        cells = []
        for s in ('none', 'watcher_at_start', 'imaging_at_start', 'imaging_midway'):
            n, p = r['nominal']['spf'][s], r['pessimistic']['spf'][s]
            cells.append(f"{n['p50']:.0f} / {p['p50']:.0f} ({n['P40']:.2f} / {p['P40']:.2f})")
        v = r['nominal']['spf']['mo002_watcher_at_start']['apex_antapex']
        L.append(f"| {k} | " + ' | '.join(cells) + f" | {'no flashes' if v > 10 else f'{v:.3f}'} |")
    L += ['\n## Cost sensitivity [$M]\n', '| Option | Reference | Common bus for imager | Launch ×3 | Launch ×5 | Common bus + launch ×5 |',
          '|---|---|---|---|---|---|']
    for k, r in sorted(A.items(), key=lambda kv: kv[1]['cost']['ref']):
        c = r['cost']
        L.append(f"| {k} | {c['ref']:.0f} | {c['common_bus']:.0f} | {c['launch_x3']:.0f} | {c['launch_x5']:.0f} | {c['common_bus_launch_x5']:.0f} |")
    # winners
    L += ['\n## Winners (lowest cost / lowest mass) under the revised objectives\n',
          'MO-001 gate: P(≥40) ≥ 0.95 and P(≥100) ≥ 0.90, nominal and pessimistic sensor, at R. '
          'MO-002 gate: σ of both contrasts ≤ threshold with the nominal sensor. SPF: P(≥40) ≥ 0.95 after the worst single failure (nominal sensor). '
          'FT: mission-wide false triggers < 1/h with the measured sensor.\n',
          '| Case | Lowest cost | Lowest mass |', '|---|---|---|']
    cases = []
    for R in ('0.96', '0.9', '0.8'):
        cases.append((f'R = {R}, MO-001 + MO-002 minimum, earlier imager model', lambda r, R=R: g_mo1(r, R, 'ref') and g_mo2(r, EPS_MIN)))
        cases.append((f'R = {R}, MO-001 + MO-002 minimum, end of operations at 3.0 yr', lambda r, R=R: g_mo1(r, R) and g_mo2(r, EPS_MIN)))
        cases.append((f'R = {R}, same + MO-002 full', lambda r, R=R: g_mo1(r, R) and g_mo2(r, EPS_FULL)))
        cases.append((f'R = {R}, same as minimum + 0.5-yr imaging lag', lambda r, R=R: g_mo1(r, R, 'end3_lag0.5') and g_mo2(r, EPS_MIN)))
        cases.append((f'R = {R}, minimum at 35 % availability', lambda r, R=R: g_mo1(r, R, 'avail_floor') and g_mo2(r, EPS_MIN, floor=True)))
        cases.append((f'R = {R}, minimum at 35 % availability, measured sensor instead of pessimistic',
                      lambda r, R=R: g_mo1(r, R, 'avail_floor', cases=('nominal', 'measured')) and g_mo2(r, EPS_MIN, floor=True)))
        cases.append((f'R = {R}, minimum, measured sensor instead of pessimistic', lambda r, R=R: g_mo1(r, R, cases=('nominal', 'measured')) and g_mo2(r, EPS_MIN)))
        cases.append((f'R = {R}, minimum + SPF + false triggers', lambda r, R=R: g_mo1(r, R) and g_mo2(r, EPS_MIN) and g_spf(r) and g_ft(r)))
    for lab, t in cases:
        c, m = pick(out, t)
        L.append(f'| {lab} | {c} | {m} |')
    L += ['\n## Cost winner under cost variants (R = 0.96 and 0.9, MO-001 + MO-002 minimum, end at 3.0 yr)\n',
          '| Cost variant | R = 0.96 | R = 0.9 |', '|---|---|---|']
    for crit in ('ref', 'common_bus', 'launch_x3', 'launch_x5', 'common_bus_launch_x5'):
        w = [pick(out, lambda r, R=R: g_mo1(r, R) and g_mo2(r, EPS_MIN), crit)[0] for R in ('0.96', '0.9')]
        L.append(f'| {crit} | {w[0]} | {w[1]} |')
    (HERE / 'data' / 'review_tables.md').write_text('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
