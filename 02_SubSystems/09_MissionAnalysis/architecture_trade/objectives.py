"""Science-derived thresholds for MO-001 and MO-002, and the architecture trade re-run with them (2 Dec 2026).

MO-001: pairs needed so that the fitted crater-scaling slope alpha separates two candidate values that differ
by d_alpha. The slope precision sigma(N) is interpolated (log-log) through the S14 fit ensembles
(nominal: 30 -> 0.054, 80 -> 0.029, 240 -> 0.015; simulation.md section 9.3) and extrapolated with the
80-240 exponent. Minimum success: separation at 2 sigma; full success: 3 sigma.
MO-002: flashes needed per 10-degree latitude band (each hemisphere) for a counting uncertainty eps:
N = 1/eps^2. Expected detected flashes per band = S14 detected-flash rate x watched share x observation time x
the band's share of (area x watched time) from bands.py (no failures; nominal and pessimistic sensor).

Run: python objectives.py  (needs data/trade_results.json, data/coverage_cases.json, data/band_exposure.json)
Writes data/objectives.json and data/objectives_tables.md.
"""
import json
import math
from pathlib import Path

import numpy as np

import yields as Y
import decide as Dd
import duration_cost as DC

HERE = Path(__file__).resolve().parent
RNGO = np.random.default_rng(20261204)
S14_N = np.array([30.0, 80.0, 240.0])
S14_SIG = np.array([0.054, 0.029, 0.015])        # slope spread
S14_SDA = np.array([0.100, 0.065, 0.042])        # sd of fitted mean ln D at 30 kJ (incl. common offset)
ALPHA = 0.30
SIGMA_RULE_MIN = 0.30                            # smallest assumed crater-rule uncertainty in ln eta (S7)
ADVERSE_FACTOR = 0.032 / 0.0303          # adverse ensemble at 75 pairs vs nominal curve at 75


def interp(n, ys):
    ln, ls = np.log(S14_N), np.log(ys)
    x = math.log(n)
    if x <= ln[1]:
        k = (ls[1] - ls[0]) / (ln[1] - ln[0]); return math.exp(ls[0] + k * (x - ln[0]))
    k = (ls[2] - ls[1]) / (ln[2] - ln[1]); return math.exp(ls[1] + k * (x - ln[1]))


def sigma_alpha(n):
    return interp(n, S14_SIG)


def sd_a(n):
    return interp(n, S14_SDA)


def n_for_sigma(s, f=None):
    f = f or sigma_alpha
    lo, hi = 2.0, 1e5
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        if f(mid) > s:
            lo = mid
        else:
            hi = mid
    return hi


def main():
    out = {}
    # ---- MO-001 thresholds as a function of the slope difference to be resolved ----
    t = []
    for da in (0.03, 0.04, 0.06):
        t.append(dict(d_alpha=da, N_min_2sigma=n_for_sigma(da / 2), N_full_3sigma=n_for_sigma(da / 3),
                      N_min_2sigma_adverse=n_for_sigma(da / 2 / ADVERSE_FACTOR),
                      N_full_3sigma_adverse=n_for_sigma(da / 3 / ADVERSE_FACTOR)))
    out['mo001_slope_extended'] = t
    # primary: statistical contribution to ln(eta) = sd(a)/alpha, compared with the crater-rule floor
    eta = []
    for frac in (1.0, 0.667, 0.5):
        target = frac * SIGMA_RULE_MIN
        eta.append(dict(stat_over_rule=frac, sigma_ln_eta_stat=target, sd_a=target * ALPHA,
                        N=n_for_sigma(target * ALPHA, sd_a), N_adverse=n_for_sigma(target * ALPHA / (0.082 / sd_a(75)), sd_a),
                        total_growth=math.sqrt(1 + frac**2) - 1))
    out['mo001_eta'] = eta
    N_MIN = int(math.ceil(eta[0]['N'] / 10.0) * 10)
    N_FULL = int(math.ceil(eta[1]['N'] / 10.0) * 10)
    N_EXT = int(math.ceil([r for r in t if r['d_alpha'] == 0.04][0]['N_min_2sigma'] / 10.0) * 10)
    out['N_EXT'] = N_EXT
    out['N_MIN'], out['N_FULL'] = N_MIN, N_FULL

    # ---- yields and flash counts ----
    import joint_model as jm
    from common import load_json
    cov = json.loads((HERE / 'data' / 'coverage_cases.json').read_text())
    bands = json.loads((HERE / 'data' / 'band_exposure.json').read_text())
    er = load_json('event_response.json')
    pop = jm.population(400_000, jm.ALPHA * jm.S_NOM)
    Yr, FL = {}, {}
    for sname in ('nominal', 'pessimistic', 'nominal_25mm', 'pessimistic_25mm'):
        pf = jm.p_flash(pop, jm.DetTable(er, sname), sname)
        Yr[sname] = Y.rate_samples(pop, pf, external=False)
        FL[sname] = jm.yield_terms(pop, pf, phi=1.0)['flashes']        # detected flashes per year at phi = 1
        if sname == 'nominal':
            SITES = jm.yield_terms(pop, pf, phi=1.0)['sites_imaged']
    out['check_flashes_1xA6_2p5yr_nominal'] = FL['nominal'] * jm.PHI_3000 * 2.5
    archs = [a for a in Y.arch_list(cov) if a['imaging'] != 'external']
    cost = {a['id']: DC.cost(a, b['mass'])['total'] for a in archs for b in Dd.A if b['id'] == a['id']}
    mass = {a['id']: b['mass']['wet_total'] for a in archs for b in Dd.A if b['id'] == a['id']}
    band_h = {a['id']: b['min_band_h_scaled'] for a in archs for b in Dd.A if b['id'] == a['id']}
    res = {}
    for a in archs:
        suf = a.get('sensor_suffix', '')
        mos = '15x25mm' if a['heads'] == 15 else '6x16mm'      # 2- and 4-head mosaics use the 6-head band shape
        r = dict(mass=mass[a['id']], cost=cost[a['id']], n_sc=Y.masses(a)['n_sc'])
        for sname in ('nominal', 'pessimistic'):
            tot_fl = FL[sname + suf] * a['phi'] * a['watch']
            per_band = {b: tot_fl * f for b, f in bands[mos]['bands'].items()}
            r[f'flashes_{sname}'] = tot_fl
            r[f'min_band_flashes_{sname}'] = min(per_band.values())
            r[f'min_band_{sname}'] = min(per_band, key=per_band.get)
            r[f'lead_trail_min_{sname}'] = tot_fl * min(bands[mos]['leading'], bands[mos]['trailing'])
        cf, _ = Y.capacity_factor(a, SITES)
        for R in (0.96, 0.90, 0.80):
            for sname in ('nominal', 'pessimistic'):
                tot = Y.simulate(a, Yr[sname + suf], R, cap=cf, rng=RNGO)
                r[f'R{R}_{sname}'] = dict(p50=float(np.median(tot)), Pmin=float((tot >= N_MIN).mean()),
                                         Pfull=float((tot >= N_FULL).mean()), Pext=float((tot >= N_EXT).mean()))
        res[a['id']] = r
    out['archs'] = res
    (HERE / 'data' / 'objectives.json').write_text(json.dumps(out, indent=1))
    tables(out, band_h)


def tables(out, band_h):
    L = ['## MO-001 primary: pairs needed so the statistical error in ln η stays below the crater-rule floor (σ_rule = 0.30)\n',
         '| Statistical term / floor | σ(ln η) statistical | sd(a) needed [ln D] | Pairs (nominal) | Pairs (adverse sensor) | Growth of total η error |',
         '|---|---|---|---|---|---|']
    for e in out['mo001_eta']:
        L.append(f"| {e['stat_over_rule']:.2f} | {e['sigma_ln_eta_stat']:.2f} | {e['sd_a']:.3f} | {e['N']:.0f} | {e['N_adverse']:.0f} | +{100*e['total_growth']:.0f} % |")
    L += ['\n## MO-001 extended: pairs needed to resolve a slope difference Δα\n',
         '| Δα | Minimum: 2σ (σ ≤ Δα/2) | Full: 3σ (σ ≤ Δα/3) | Minimum, adverse sensor | Full, adverse sensor |',
         '|---|---|---|---|---|']
    for t in out['mo001_slope_extended']:
        L.append(f"| {t['d_alpha']:.2f} | {t['N_min_2sigma']:.0f} | {t['N_full_3sigma']:.0f} | {t['N_min_2sigma_adverse']:.0f} | {t['N_full_3sigma_adverse']:.0f} |")
    NM, NF = out['N_MIN'], out['N_FULL']
    L += [f"\nRevised thresholds: minimum {NM} pairs, full {NF} pairs, extended goal {out['N_EXT']} pairs (Δα = 0.04 at 2σ).\n",
          f'## Options against the revised MO-001 ({NM} / {NF} pairs) and MO-002 (flashes per 10° band)\n',
          f'| Option | Spacecraft | Wet [kg] | Cost [$M] | Median pairs nom / pes (R 0.90) | P(≥{NM}) nom / pes, R 0.96 | P(≥{NF}) nom / pes, R 0.96 | '
          f'P(≥{NM}) nom / pes, R 0.90 | P(≥{NF}) nom / pes, R 0.90 | Weakest band: flashes nom / pes | Leading/trailing min nom |',
          '|---|---|---|---|---|---|---|---|---|---|---|']
    for k, r in sorted(out['archs'].items(), key=lambda kv: kv[1]['cost']):
        a96n, a96p, a90n, a90p = r['R0.96_nominal'], r['R0.96_pessimistic'], r['R0.9_nominal'], r['R0.9_pessimistic']
        L.append(f"| {k} | {r['n_sc']} | {r['mass']:.0f} | {r['cost']:.0f} | {a90n['p50']:.0f} / {a90p['p50']:.0f} | "
                 f"{a96n['Pmin']:.2f} / {a96p['Pmin']:.2f} | {a96n['Pfull']:.2f} / {a96p['Pfull']:.2f} | "
                 f"{a90n['Pmin']:.2f} / {a90p['Pmin']:.2f} | {a90n['Pfull']:.2f} / {a90p['Pfull']:.2f} | "
                 f"{r['min_band_flashes_nominal']:.0f} / {r['min_band_flashes_pessimistic']:.0f} ({r['min_band_nominal']}) | "
                 f"{r['lead_trail_min_nominal']:.0f} |")
    # winners under revised gates
    L += ['\n## Winners under the revised gates\n',
          'Gates: MR-003 band hours (unchanged G1); P(≥ minimum) ≥ 0.95 and P(≥ full) ≥ 0.90 for both sensor cases; '
          'MO-002 minimum: ≥ 35 expected flashes in every 10° band (17 %, today\'s best ground-based rate precision) with the nominal sensor; MO-002 full: ≥ 100 (10 %).\n',
          '| Case | Lowest cost | Lowest mass |', '|---|---|---|']
    cases = []
    for R in ('0.96', '0.9', '0.8'):
        for p_full in (0.90,):
            for band_n in (35, 100):
                cases.append((R, p_full, band_n))
    for R, pf, bn in cases:
        ok = {k: r for k, r in out['archs'].items()
              if band_h[k] >= 305.5 and r[f'R{R}_nominal']['Pmin'] >= 0.95 and r[f'R{R}_pessimistic']['Pmin'] >= 0.95
              and r[f'R{R}_nominal']['Pfull'] >= pf and r[f'R{R}_pessimistic']['Pfull'] >= pf
              and r['min_band_flashes_nominal'] >= bn}
        bc = min(ok, key=lambda k: ok[k]['cost']) if ok else None
        bm = min(ok, key=lambda k: ok[k]['mass']) if ok else None
        lab = f"R = {R}, P(full) ≥ {pf:.2f}, ≥ {bn} flashes/band"
        cc = f"{bc} (${ok[bc]['cost']:.0f}M)" if bc else 'none'
        cm = f"{bm} ({ok[bm]['mass']:.0f} kg)" if bm else 'none'
        L.append(f'| {lab} | {cc} | {cm} |')
    (HERE / 'data' / 'objectives_tables.md').write_text('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
