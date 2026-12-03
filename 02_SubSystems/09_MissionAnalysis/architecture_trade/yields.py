"""Pair yield, reliability and mass for the architecture options (Dec 2026).

Reuses the S14 joint model (supporting_studies/analysis/flash_crater_models/joint_model.py) unchanged:
the same population, detection tables (nominal and pessimistic sensor), confirmation curve, association
rule and Monte Carlo factor ranges. Only three things change between architectures:
  * the watched share phi (from coverage_n.py, scaled to the S1 value so that the baseline is identical),
  * the watching time and the imaging route (own combined camera, dedicated imager, or external access),
  * spacecraft losses (exponential failure times with a 3.5-year survival probability R, a parameter).
Mass follows the S15 bottom-up allocation (20 % margin on payload, 10 % on bus) and the rocket equation.

Run: python yields.py   (needs data/coverage_cases.json from run_coverage.py; about 2 min)
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
JM = HERE.parent / 'supporting_studies' / 'analysis' / 'flash_crater_models'
sys.path.insert(0, str(JM))
import joint_model as jm  # noqa: E402
from common import load_json  # noqa: E402

RNG = np.random.default_rng(20261201)
RNG96 = np.random.default_rng(20261202)
NDRAW = 20000
G0 = 9.80665
ISP = 300.0                      # s, the S15 reference case
LIFE = 3.5                       # yr, SYS-001 [TBR]
PHI_S1 = jm.PHI_3000             # 0.0639, S1 value for one watcher with six 16 mm heads

# ---------------- rate per unit watched share, per year ----------------

def rate_samples(pop, pf, external):
    """Draws of the pair rate per year for phi = 1 (same factor ranges as joint_model.mc)."""
    U = {k: RNG.random(NDRAW) for k in jm.SCEN}
    g = {kk: jm.tri(nom, pes, opt, U[kk]) for kk, (nom, pes, opt) in jm.SCEN.items()}
    n10 = np.clip(jm.N10 + jm.N10_SIG * norm.ppf(np.clip(RNG.random(NDRAW), 1e-6, 1 - 1e-6)), 50, None)
    sg = np.linspace(2.8, 3.6, 5); kg = np.linspace(3.0, 5.0, 5)
    base = np.array([[jm.yield_terms(pop, pf, s=s_, n10=jm.N10, k=k_, cmax=1.0, phi=1.0, avail=1.0, p_loc=1.0,
                                     p_sched=1.0, f_before=1.0, external=(1.0 if external else None))['pairs'] / jm.N10
                      for k_ in kg] for s_ in sg])
    f = RegularGridInterpolator((sg, kg), np.log(np.maximum(base, 1e-30)))
    y1 = np.exp(f(np.stack([g['s'], g['k']], 1)))
    acc = np.ones(NDRAW) if external else g['p_sched']
    return n10 * g['avail'] * g['p_loc'] * acc * g['f_before'] * g['cmax'] * y1


# ---------------- mass (S15 method) ----------------
BUS_C = dict(prop=9, adcs=8, power=10, dh=4, tel=6, thermal=4, harness=4, structure=16)      # S15 Option C
BUS_A = dict(prop=15, adcs=10, power=13, dh=4, tel=6, thermal=5, harness=6, structure=26)    # S15 Option A
# dedicated imager: Option A bus with the watcher-specific items removed and propulsion between C and A [assumption]
BUS_I = dict(prop=12, adcs=10, power=13, dh=4, tel=6, thermal=5, harness=5, structure=20)


def payload_watch(heads):
    return heads * 0.9 + 3.0          # kg: 0.9 kg per head + 3 kg processing and bias source (S15)


def dv(capture, keep_rate, years, lowering=0.0, keep_low=0.0):
    return 1.10 * (capture + keep_rate * years + lowering + keep_low + 40.0)   # m/s, S15 structure, 10 % margin


CAP_3000, CAP_300 = 629.0, 784.0      # m/s, capture from v_inf = 0.8 km/s into circular 3000 km / 300 km orbits


def sc_mass(kind, heads=6, watch_years=2.5, imager_years=3.25):
    if kind == 'A':                    # watcher + crater camera + lowering (S15 Option A)
        pl = payload_watch(heads) + 12.1; bus = sum(BUS_A.values()) - 0.5 * (6 - heads)
        d = dv(CAP_3000, 30.0, watch_years, lowering=512.0, keep_low=15.0)
    elif kind == 'C':                  # watcher only (S15 Option C)
        pl = payload_watch(heads); bus = sum(BUS_C.values()) - 0.5 * (6 - heads)
        d = dv(CAP_3000, 30.0, watch_years)
    elif kind == 'I':                  # dedicated imager in 300 km from arrival
        pl = 12.1; bus = sum(BUS_I.values())
        d = dv(CAP_300, 30.0, imager_years)
    dry = 1.2 * pl + 1.1 * bus
    wet = dry * math.exp(d / (G0 * ISP))
    return dict(kind=kind, payload_kg=pl, dry_kg=dry, wet_kg=wet, dv_ms=d)


# ---------------- architectures ----------------

def arch_list(cov):
    def phi(cid):
        return cov[cid]['phi_geometric'] / cov['W1x6']['phi_geometric'] * PHI_S1   # anchored to S1
    L = []
    for n, cid in ((1, 'W1x6'), (2, 'W2x6s'), (3, 'W3x6s'), (4, 'W4x6s')):
        L.append(dict(id=f'{n}xA6', group='combined', n_watch=n, heads=6, cov=cid, phi=phi(cid), imaging='own',
                      cameras=n, watch=2.5, desc=f'{n} identical watcher(s), each with crater camera; all lower after 2.5 yr'))
    L.append(dict(id='1xA15', group='larger optics', n_watch=1, heads=15, cov='W1x15', phi=jm.PHI_25MM,
                  imaging='own', cameras=1, watch=2.5, sensor_suffix='_25mm',
                  desc='1 watcher with fifteen 25 mm heads (S1/S14 values), with crater camera'))
    L.append(dict(id='2xA15', group='larger optics', n_watch=2, heads=15, cov=None, phi=2 * jm.PHI_25MM,
                  imaging='own', cameras=2, watch=2.5, sensor_suffix='_25mm',
                  desc='2 watchers with fifteen 25 mm heads, same plane 180 deg apart (2.00x phi, as W2x6s), each with camera'))
    L.append(dict(id='1xC15+I', group='dedicated imager', n_watch=1, heads=15, cov='W1x15', phi=jm.PHI_25MM,
                  imaging='dedicated', cameras=1, watch=3.0, sensor_suffix='_25mm',
                  desc='1 watcher with fifteen 25 mm heads for 3.0 yr + 1 dedicated imager'))
    L.append(dict(id='2xC15+I', group='dedicated imager', n_watch=2, heads=15, cov=None, phi=2 * jm.PHI_25MM,
                  imaging='dedicated', cameras=1, watch=3.0, sensor_suffix='_25mm',
                  desc='2 watchers with fifteen 25 mm heads for 3.0 yr, same plane 180 deg apart, + 1 dedicated imager'))
    for n, cid in ((2, 'W2x6s'), (3, 'W3x6s')):
        L.append(dict(id=f'1A6+{n - 1}C6', group='combined', n_watch=n, heads=6, cov=cid, phi=phi(cid), imaging='own',
                      cameras=1, watch=2.5, desc=f'{n} watchers, only one carries the camera and lowers'))
    for n, cid, h in ((2, 'W2x4s', 4), (3, 'W3x4s', 4), (3, 'W3x2s', 2), (4, 'W4x2s', 2)):
        L.append(dict(id=f'{n}xA{h}', group='smaller', n_watch=n, heads=h, cov=cid, phi=phi(cid), imaging='own',
                      cameras=n, watch=2.5, desc=f'{n} smaller watchers with {h} heads each, each with camera'))
    for n, cid in ((1, 'W1x6'), (2, 'W2x6s'), (3, 'W3x6s')):
        L.append(dict(id=f'{n}xC6+I', group='dedicated imager', n_watch=n, heads=6, cov=cid, phi=phi(cid),
                      imaging='dedicated', cameras=1, watch=3.0,
                      desc=f'{n} watcher(s) without camera for 3.0 yr + 1 dedicated imager in 300 km orbit'))
        L.append(dict(id=f'{n}xC6+ext', group='external imaging', n_watch=n, heads=6, cov=cid, phi=phi(cid),
                      imaging='external', cameras=0, watch=3.0,
                      desc=f'{n} watcher(s) without camera for 3.0 yr; craters imaged by an external orbiter'))
    return L


def masses(a):
    if a['imaging'] == 'own':
        sc = [sc_mass('A', a['heads'], a['watch'])] * a['cameras'] + [sc_mass('C', a['heads'], a['watch'])] * (a['n_watch'] - a['cameras'])
    elif a['imaging'] == 'dedicated':
        sc = [sc_mass('C', a['heads'], a['watch'])] * a['n_watch'] + [sc_mass('I')]
    else:
        sc = [sc_mass('C', a['heads'], a['watch'])] * a['n_watch']
    return dict(n_sc=len(sc), dry_total=sum(s['dry_kg'] for s in sc), wet_total=sum(s['wet_kg'] for s in sc),
                wet_max=max(s['wet_kg'] for s in sc), dv_max=max(s['dv_ms'] for s in sc), sc=sc)


SYS003_SITES = 880.0                 # sites per camera per 6 months, SYS-003 [TBR]


def capacity_factor(a, sites_per_phi_yr, watch=None):
    W = watch if watch is not None else a['watch']
    sites = sites_per_phi_yr * a['phi'] * W
    if a['imaging'] == 'own':
        cap = SYS003_SITES * a['cameras']
    elif a['imaging'] == 'dedicated':
        cap = SYS003_SITES * (W + 0.25) / 0.5
    else:
        return 1.0, sites
    return min(1.0, cap / sites), sites


def simulate(a, Y1, Rsurv, ext_access=None, watch=None, fail=True, cap=1.0, rng=None):
    rng = rng or RNG
    """Total pairs per draw. Y1: rate per year at phi = 1 for this imaging route."""
    lam = -math.log(Rsurv) / LIFE if (fail and Rsurv < 1) else 0.0
    W = watch if watch is not None else a['watch']
    nw = a['n_watch']
    T = rng.exponential(1 / lam, (NDRAW, nw + 1)) if lam > 0 else np.full((NDRAW, nw + 1), np.inf)
    tw = np.minimum(T[:, :nw], W)                        # watching time of each watcher
    phi1 = a['phi'] / nw                                 # share per watcher (overlap below 1 %, see coverage)
    if a['imaging'] == 'own':
        # imaging 2.5-3.0 yr by any surviving camera carrier; partial if it fails during the phase
        cams = T[:, :a['cameras']]
        img = np.clip((cams.max(1) - W) / 0.5, 0, 1)
        expo = phi1 * tw.sum(1) * img
        rate = Y1
    elif a['imaging'] == 'dedicated':
        # imager images sites with ~0.25 yr lag; flash at time t is imaged if imager alive at t + 0.25
        ti = T[:, nw]
        # integral over each watcher's flashes of 1{t + 0.25 < ti}
        cut = np.clip(ti - 0.25, 0, None)
        expo = phi1 * np.minimum(tw, cut[:, None]).sum(1)
        rate = Y1
    else:
        expo = phi1 * tw.sum(1)
        rate = Y1 * (ext_access if ext_access is not None else 1.0)
    mean = rate * expo * cap
    return rng.poisson(mean)


def stats(tot):
    return dict(p10=float(np.percentile(tot, 10)), p50=float(np.median(tot)), P30=float((tot >= 30).mean()),
                P80=float((tot >= 80).mean()), P150=float((tot >= 150).mean()), Pge50=float((tot >= 50).mean()))


def main():
    cov = json.loads((HERE / 'data' / 'coverage_cases.json').read_text())
    er = load_json('event_response.json')
    pop = jm.population(400_000, jm.ALPHA * jm.S_NOM)
    Y = {}
    for sname in ('nominal', 'pessimistic', 'nominal_25mm', 'pessimistic_25mm'):
        tab = jm.DetTable(er, sname)
        pf = jm.p_flash(pop, tab, sname)
        Y[(sname, 'own')] = rate_samples(pop, pf, external=False)
        Y[(sname, 'ext')] = rate_samples(pop, pf, external=True)
        if sname == 'nominal':
            SITES = jm.yield_terms(pop, pf, phi=1.0)['sites_imaged']
        print(sname, 'check single watcher median pairs, no failures:',
              float(np.median(RNG.poisson(Y[(sname, 'own')] * (jm.PHI_25MM if '25mm' in sname else PHI_S1) * 2.5))), flush=True)
    out = dict(coverage={k: {kk: v[kk] for kk in ('label', 'n_sc', 'heads_per_sc', 'phi_geometric', 'min_h_per_yr',
                                                     'worst_10deg_band_h_per_yr', 'polar_probe_min_h_per_yr',
                                                     'median_h_per_yr')} for k, v in cov.items()},
               archs=[])
    for a in arch_list(cov):
        r = dict(a)
        r['mass'] = masses(a)
        if a['cov']:
            r['min_band_h_scaled'] = cov[a['cov']]['min_h_per_yr'] * 306.1 / cov['W1x6']['min_h_per_yr']
        else:   # two 15-head watchers in one plane: exactly 2x one watcher (shown by W2x6s vs W1x6)
            r['min_band_h_scaled'] = 2 * cov['W1x15']['min_h_per_yr'] * 306.1 / cov['W1x6']['min_h_per_yr']
        suf = a.get('sensor_suffix', '')
        key = 'ext' if a['imaging'] == 'external' else 'own'
        res = {}
        cf, sites = capacity_factor(a, SITES)
        cf25 = capacity_factor(a, SITES, watch=2.5)[0]
        r['sites_to_image'] = sites; r['imaging_capacity_factor'] = cf
        for sname in ('nominal', 'pessimistic'):
            for R in (1.0, 0.95, 0.90, 0.80):
                if a['imaging'] == 'external':
                    for e in (0.2, 0.5, 0.8):
                        res[f'{sname}_R{R}_ext{e}'] = stats(simulate(a, Y[(sname + suf, key)], R, ext_access=e, cap=cf))
                else:
                    res[f'{sname}_R{R}'] = stats(simulate(a, Y[(sname + suf, key)], R, cap=cf))
            if a['imaging'] != 'own':     # equal-duration sensitivity: watch only 2.5 yr
                res[f'{sname}_R0.9_watch2.5' + ('_ext0.5' if a['imaging'] == 'external' else '')] = stats(
                    simulate(a, Y[(sname + suf, key)], 0.9, ext_access=0.5 if a['imaging'] == 'external' else None, watch=2.5, cap=cf25))
            # R = 0.96 case (added 1 Dec 2026 on request), separate random stream so earlier results are unchanged
            for w, tag in ((None, ''), (2.5, '_watch2.5')):
                if w and a['imaging'] == 'own':
                    continue
                c = cf25 if w else cf
                if a['imaging'] == 'external':
                    for e in (0.2, 0.5, 0.8):
                        res[f'{sname}_R0.96{tag}_ext{e}'] = stats(simulate(a, Y[(sname + suf, key)], 0.96, ext_access=e,
                                                                         watch=w, cap=c, rng=RNG96))
                else:
                    res[f'{sname}_R0.96{tag}'] = stats(simulate(a, Y[(sname + suf, key)], 0.96, watch=w, cap=c, rng=RNG96))
        # time to reach 30 and 80 pairs (nominal sensor, no failures, median rate)
        rate_med = float(np.median(Y[('nominal' + suf, key)])) * a['phi'] * (0.5 if a['imaging'] == 'external' else 1)
        r['years_to_30_pairs_watching'] = 30 / rate_med
        r['years_to_80_pairs_watching'] = 80 / rate_med
        r['yield'] = res
        out['archs'].append(r)
        print(a['id'], round(a['phi'], 4), round(r['mass']['wet_total']), res.get('nominal_R0.9', res.get('nominal_R0.9_ext0.5')), flush=True)
    (HERE / 'data' / 'trade_results.json').write_text(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
