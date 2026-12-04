"""Pair and flash yield (S14 joint model) and the failure Monte Carlo of the architecture trade.

What is reused unchanged from joint_model.py: the impact population (400 000 draws, same seed), the crater
relation, the analytic D >= 10 m normalisation, the confirmation curve, the unrelated-crater rate, the factor
ranges of the Monte Carlo (SCEN) and the triangular sampling. What is generalised (each was a constant for the
3000 km / 300 km / 16 mm design in S14):
  * range to each flash        -> this design's exposure-weighted range distribution from the coverage run,
                                  assigned by quantile so the joint range/earthshine/latitude sample keeps its order;
  * detection table            -> detection.p_detect (aperture, f-number, head count);
  * 95 % error radius r95(d)   -> geometry.r95_of_range (focal length, attitude, orbit knowledge) with a per-flash
                                  centroid error scaled as 1/sqrt(signal) from the value at the median detected flash;
  * confirmation pixel scale   -> max(new-image nadir GSD at h2, archive GSD) (OTE §4.3);
  * imaging access by latitude -> geometry.access_profile (h2, steering, Sun window, imaging-phase length);
  * sites selected for imaging -> energy cut scaled with the confirmation pixel scale and the design variable
                                  img_cut; the cut now also applies to the true pairs (S14 applied it to sites
                                  and false pairs only, which counted pairs at sites that are never imaged).
The yield per unit watched share and year is computed on the S14 grid of crater index s and confirmation factor
k (5 x 5) and interpolated for each Monte Carlo draw, exactly as yields.rate_samples() does.
"""
import math

import numpy as np
from scipy.integrate import quad
from scipy.interpolate import RegularGridInterpolator
from scipy.stats import norm

from .. import cache
from . import detection as D
from . import geometry as G

import joint_model as jm            # noqa: E402

VERSION = 'S14-generalised-5'
NDRAW = 20000
_POP = {}
SCEN_KEYS = ('avail', 'p_loc', 'p_sched', 'f_before', 'cmax', 'k', 's')


def constants(a):
    """S14 model constants from the assumptions (all editable; defaults equal joint_model.py)."""
    return dict(alpha=a['s14_alpha'], d_ref=a['s14_d_ref_m'], e_ref=a['s14_e_ref_j'], sig_phys=a['s14_sig_phys'],
                n10=a['s14_n10'], n10_sig=a['s14_n10_sig'], kw=a['s14_kw'], archive_yr=a['s14_archive_yr'],
                e_img=a['s14_e_img_j'], a_moon=jm.A_MOON, pop_n=int(a['s14_population']),
                scen={k: (a[f'scen_{k}_nom'], a[f'scen_{k}_pes'], a[f'scen_{k}_opt']) for k in SCEN_KEYS})


def axes(C):
    lo = lambda k: min(C['scen'][k]); hi = lambda k: max(C['scen'][k])
    return np.linspace(lo('s'), hi('s'), 5), np.linspace(lo('k'), hi('k'), 5)


def a0(C):
    return math.log(C['d_ref']) - C['alpha'] * math.log(C['e_ref'])


def population(C):
    """jm.population with editable constants; same seed and draw order, so the defaults give the S14 sample."""
    key = (C['alpha'], C['d_ref'], C['e_ref'], C['sig_phys'], C['scen']['s'][0], C['pop_n'])
    if key not in _POP:
        rng = np.random.default_rng(20261113)
        n, b0 = C['pop_n'], C['alpha'] * C['scen']['s'][0]
        obs = np.load(jm.DATA / 'observed_background_samples.npz')
        j = rng.integers(0, len(obs['range_km']), n)
        x = jm.X_LOW + rng.exponential(1 / b0, n)
        y = a0(C) + C['alpha'] * x + rng.normal(0, C['sig_phys'], n)
        lntau = rng.uniform(math.log(0.03), math.log(1.0), n)
        _POP.clear()
        _POP[key] = dict(x=x, y=y, lntau=lntau, d=obs['range_km'][j].astype(float),
                         es=obs['es_rel'][j].astype(float) * jm.ES_FULL, lat=obs['lat'][j].astype(float),
                         near=obs['near'][j].astype(int), b0=b0)
    return _POP[key]


def weights(pop, s, C):
    b = C['alpha'] * s
    return (b / pop['b0']) * np.exp(-(b - pop['b0']) * (pop['x'] - jm.X_LOW))


_NORM = {}


def norm10(s, C):
    """Analytic P(D >= 10 m) per impact above X_LOW (jm.norm10 with editable constants)."""
    key = (s, C['alpha'], C['d_ref'], C['e_ref'], C['sig_phys'])
    if key not in _NORM:
        b = C['alpha'] * s
        f = lambda x: b * math.exp(-b * (x - jm.X_LOW)) * norm.sf((math.log(10.0) - a0(C) - C['alpha'] * x) / C['sig_phys'])
        _NORM[key] = quad(f, jm.X_LOW, jm.X_LOW + 100, limit=500, points=[math.log(C['e_ref'])])[0]
    return _NORM[key]


def unrelated_rate(s, n10, k, gsd, cmax, C):
    f = lambda lnD: s * math.exp(-s * (lnD - math.log(10.0))) * cmax * norm.cdf((lnD - math.log(k * gsd)) / C['kw'])
    return n10 * quad(f, math.log(0.5), math.log(1000.0), limit=400)[0] / C['a_moon']


def terms(pop, pf, w, acc, r95, gsd, C, s, n10, k, cmax, avail, p_loc, f_before, e_img):
    """jm.yield_terms with the generalised inputs (phi = 1, per year)."""
    lam = unrelated_rate(s, n10, k, gsd, cmax, C) * math.pi * r95**2 * C['archive_yr']
    pc = cmax * norm.cdf((pop['y'] - math.log(k * gsd)) / C['kw'])
    scale = n10 * avail * p_loc * f_before / norm10(s, C) / len(pop['x'])
    # one target-selection rule for pairs, false pairs and sites (S14 applied the cut to sites and false pairs only)
    imaged = pop['x'] >= math.log(e_img)
    true_pairs = (w * pf * acc * imaged * pc * np.exp(-lam)).sum() * scale
    false_pairs = (w * pf * acc * imaged * (1 - pc) * lam * np.exp(-lam)).sum() * scale
    sites = (w * pf * imaged).sum() * scale / f_before / p_loc
    flashes = (w * pf).sum() * scale / f_before / p_loc
    return dict(pairs=float(true_pairs), false_pairs=float(false_pairs), sites_imaged=float(sites * p_loc),
                flashes=float(flashes), contamination=float(false_pairs / max(true_pairs + false_pairs, 1e-30)))


def rates(case, dz, route, a):
    """Deterministic yield terms for one sensor case. dz: design quantities (see evaluate.py).
    route: 'own' (own crater camera) or 'ext' (external orbiter, no latitude limit, constant access share)."""
    inputs = dict(case=case, route=route, h1=round(dz['h1_km'], 1),
                  ranges=[round(float(x), 6) for x in dz['range_weights']], redges=[round(float(x), 2) for x in dz['range_edges_km']], ap=round(dz['aperture_mm'], 3),
                  N=round(dz['f_number'], 3), heads=int(dz['n_heads']), focal=round(dz['focal_mm'], 2),
                  loc=[dz['centroid_px'], dz['attitude_urad'], dz['orbit_knowledge_m']],
                  cfloor=dz['centroid_floor_px'], ccap=dz['centroid_cap_px'],
                  gsd=round(dz['gsd_conf_m'], 4) if route == 'own' else 0.9,
                  access=[round(float(x), 4) for x in dz['access_share']] if route == 'own' else None,
                  cut=round(float(dz.get('img_cut', 1.0)), 4), s14=constants(a))

    def run():
        C = inputs['s14']
        C = dict(C, scen={k: tuple(v) for k, v in C['scen'].items()})
        SG, KG = axes(C)
        sc = {k: v[0] for k, v in C['scen'].items()}                 # nominal scenario
        pop = population(C)
        d = range_of(pop, inputs['redges'], inputs['ranges'])
        pf = D.p_detect(pop, case, d, inputs['ap'], inputs['N'], inputs['heads'])
        # per-flash centroid: photon-limited, sigma ~ 1/sqrt(signal); signal ~ E / d^2 (same aperture for all flashes).
        # The assumption 'centroid_px' is the value at the median detected flash (S8 allocation).
        c_med, c_floor, c_cap = inputs['loc'][0], inputs['cfloor'], inputs['ccap']
        lnS = pop['x'] - 2.0 * np.log(d)
        wd = weights(pop, sc['s'], C) * pf
        o = np.argsort(lnS)
        cw = np.cumsum(wd[o])
        lnS_med = lnS[o][np.searchsorted(cw, 0.5 * cw[-1])] if cw[-1] > 0 else np.median(lnS)
        cent = np.clip(c_med * np.exp(-(lnS - lnS_med) / 2.0), c_floor, c_cap)
        r95 = np.clip(G.r95_of_range(inputs['h1'], inputs['focal'], cent, *inputs['loc'][1:], d), 0.05, None)
        gsd = inputs['gsd']
        if route == 'own':
            acc = np.interp(np.abs(pop['lat']), dz['access_lat'], inputs['access'])
        else:
            acc = np.ones(len(pop['x']))
        e_img = inputs['cut'] * C['e_img'] * (gsd / 0.9) ** (1 / C['alpha'])
        grid = [[terms(pop, pf, weights(pop, s_, C), acc, r95, gsd, C, s=s_, n10=C['n10'], k=k_, cmax=1.0, avail=1.0,
                       p_loc=1.0, f_before=1.0, e_img=e_img)['pairs'] / C['n10'] for k_ in KG] for s_ in SG]
        nom = terms(pop, pf, weights(pop, sc['s'], C), acc, r95, gsd, C, s=sc['s'], n10=C['n10'], k=sc['k'],
                    cmax=sc['cmax'], avail=sc['avail'], p_loc=sc['p_loc'], f_before=sc['f_before'], e_img=e_img)
        p50 = _e50(pf, pop)
        return dict(grid=grid, sg=list(SG), kg=list(KG), flashes=nom['flashes'], sites=nom['sites_imaged'], pairs_nominal=nom['pairs'],
                    false_pairs=nom['false_pairs'], contamination=nom['contamination'],
                    mean_pdetect=float(pf.mean()), e50_median_J=p50, r95_median_km=float(np.median(r95)),
                    range_median_km=float(np.median(d)))
    return cache.cached('yield', VERSION, inputs, run)


def range_of(pop, edges, weights):
    """Quantile mapping: the k-th shortest S14 range gets the k-th quantile of this design's range distribution."""
    if 'q' not in pop:
        order = np.argsort(pop['d'], kind='stable')
        q = np.empty(len(order))
        q[order] = (np.arange(len(order)) + 0.5) / len(order)
        pop['q'] = q
    w = np.asarray(weights, float)
    cdf = np.concatenate([[0.0], np.cumsum(w)])
    if cdf[-1] <= 0:
        return np.full(len(pop['q']), float(edges[-1]))
    return np.interp(pop['q'], cdf / cdf[-1], np.asarray(edges, float))


def _e50(pf, pop):
    """Energy at which half of the flashes are detected (binned over the population), for the log."""
    x = pop['x']
    edges = np.linspace(x.min(), np.percentile(x, 99.9), 60)
    idx = np.digitize(x, edges)
    for i in range(1, len(edges)):
        m = idx == i
        if m.any() and pf[m].mean() >= 0.5:
            return float(math.exp(edges[i - 1]))
    return float('nan')


def rate_draws(r, route, a):
    """Monte Carlo draws of the pair rate per year at phi = 1 (same factor ranges as yields.rate_samples)."""
    C = constants(a)
    rng = np.random.default_rng(20261201)
    U = {k: rng.random(NDRAW) for k in SCEN_KEYS}
    g = {kk: jm.tri(*C['scen'][kk], U[kk]) for kk in SCEN_KEYS}
    n10 = np.clip(C['n10'] + C['n10_sig'] * norm.ppf(np.clip(rng.random(NDRAW), 1e-6, 1 - 1e-6)), 50, None)
    f = RegularGridInterpolator((np.array(r['sg']), np.array(r['kg'])), np.log(np.maximum(np.array(r['grid']), 1e-30)))
    y1 = np.exp(f(np.stack([g['s'], g['k']], 1)))
    if route == 'own':
        acc = g['p_sched'] * a['sched_factor'] / C['scen']['p_sched'][0]
    else:
        acc = np.full(NDRAW, a['ext_access'])
    return n10 * g['avail'] * a['availability_scale'] * g['p_loc'] * acc * g['f_before'] * g['cmax'] * y1


def failure_mc(Y1, phi, W, Ti, hazard, cap, route, seed=20261206):
    """Pairs per draw; each spacecraft fails at an exponential random time (constant hazard per year).
    own: one spacecraft watches W yr, then images the shared target list for Ti yr; failing during imaging loses
    the unimaged share. ext: watches W yr; an external orbiter images the sites. dedicated (trade.py timeline):
    a watcher watches for the whole mission W, a second spacecraft images each site Ti yr (the lag) after its flash,
    so a flash at t counts if t < watcher failure and t + Ti < min(imager failure, W)."""
    rng = np.random.default_rng(seed)
    T = rng.exponential(1 / hazard, NDRAW) if hazard > 0 else np.full(NDRAW, np.inf)
    tw = np.minimum(T, W)
    if route == 'own':
        img = np.clip((np.minimum(T, W + Ti) - W) / Ti, 0, 1)
        expo = phi * tw * img
    elif route == 'dedicated':
        T2 = rng.exponential(1 / hazard, NDRAW) if hazard > 0 else np.full(NDRAW, np.inf)
        cut = np.clip(np.minimum(T2, W) - Ti, 0, None)
        expo = phi * np.minimum(tw, cut)
    else:
        expo = phi * tw
    return rng.poisson(Y1 * expo * cap)


def pstats(tot, n_min=40, n_full=100):
    return dict(p10=float(np.percentile(tot, 10)), p50=float(np.median(tot)), p90=float(np.percentile(tot, 90)),
                P40=float((tot >= n_min).mean()), P100=float((tot >= n_full).mean()), P30=float((tot >= 30).mean()),
                P80=float((tot >= 80).mean()))
