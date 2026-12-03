"""Evaluate one design of one architecture: every model stage, every gate, the cost, and a step log.

Order of the stages (each is cached on its own inputs, see cache.py):
  1. derived geometry      orbit, localisation, crater-camera checks             (instant)
  2. coverage              watched share of the dark surface (coverage_n.py)    (5 s screen / 35 s full, cached)
  3. imaging access        share of sites imageable during the imaging window   (2 s, cached; A and C+I)
  4. yield per sensor case S14 joint model with this design's inputs         (2 s per case, cached)
  5. failure Monte Carlo   20 000 draws, constant failure rate                 (instant)
  6. mass and cost         per spacecraft, summed for C+I; CERs, launch, ops    (instant)
  7. false triggers        response-model thresholds and moving texture         (6 s, cached; only when needed)
"""
import math
import time

import numpy as np

from . import assumptions as AS
from .architectures import ARCHITECTURES
from .models import capacity as CAP
from .models import coverage as COV
from .models import detection as DET
from .models import geometry as G
from .models import mass_cost as MC
from .models import science as SCI
from .models.hardware import ARCSEC, DETECTORS, STAR_TRACKERS

def attitude_urad(design, a):
    st = design.get('star_tracker', 'allocation')
    if st == 'allocation':
        return a['attitude_urad'], 'allocation'
    return math.hypot(STAR_TRACKERS[st]['cross_arcsec'] * ARCSEC, a['alignment_urad']), st


def sensor_cases(a):
    return {'nominal+pessimistic': ['nominal', 'pessimistic'], 'nominal': ['nominal'], 'measured': ['measured'],
            'nominal+measured': ['nominal', 'measured']}[a['gate_sensor_cases']]


def repair(design, arch, a, var_cfg=None):
    """Keep the coupled f-numbers physical by moving only FREE variables, and only inside their bounds.
    A pinned value is never changed (review finding 5). If no free variable can fix it, the design is left as it is
    and the design-only gate FNUM fails. Returns (design, list of notes)."""
    d = dict(design)
    notes = []
    vc = var_cfg or {}
    free = lambda k: k in arch['variables'] and vc.get(k, {}).get('free', False)
    bnd = lambda k: (float(vc[k]['min']), float(vc[k]['max']))

    def clamp(k, lo, hi):
        blo, bhi = bnd(k)
        lo, hi = max(lo, blo), min(hi, bhi)
        if lo > hi + 1e-9:
            return False
        new = min(max(d[k], lo), hi)
        if abs(new - d[k]) > 1e-9:
            notes.append(f"{k} {d[k]:.2f} moved to {new:.2f} to keep the f-number within its limits")
            d[k] = new
        return True

    fmin, fmax = a['event_fnum_min'], a['event_fnum_max']
    if not d['focal_mm'] / fmax - 1e-9 <= d['aperture_mm'] <= d['focal_mm'] / fmin + 1e-9:
        if not (free('aperture_mm') and clamp('aperture_mm', d['focal_mm'] / fmax, d['focal_mm'] / fmin)):
            if free('focal_mm'):
                clamp('focal_mm', d['aperture_mm'] * fmin, d['aperture_mm'] * fmax)
    if arch['route'] in ('own', 'dedicated'):
        f2 = a['imager_fnum_min']
        if d['imager_aperture_mm'] > d['imager_focal_mm'] / f2 + 1e-9:
            if not (free('imager_aperture_mm') and clamp('imager_aperture_mm', 0.0, d['imager_focal_mm'] / f2)):
                if free('imager_focal_mm'):
                    clamp('imager_focal_mm', d['imager_aperture_mm'] * f2, math.inf)
    return d, notes


def fnum_violation(d, arch, a):
    """Largest ratio by which an f-number limit is exceeded (<= 1 means all limits hold)."""
    n = d['focal_mm'] / d['aperture_mm']
    v = max(a['event_fnum_min'] / n, n / a['event_fnum_max'])
    if arch['route'] in ('own', 'dedicated'):
        v = max(v, a['imager_fnum_min'] / (d['imager_focal_mm'] / d['imager_aperture_mm']))
    return v


def timeline(design, arch, a):
    """(W, Ti, mission years). own: watch W, then image Ti. dedicated: the watcher watches the whole mission W;
    Ti is the flash-to-imaging lag of the imager. ext: watch W."""
    W = float(design['watch_years'])
    if arch['route'] == 'own':
        Ti = float(design['imaging_years'])
        return W, Ti, W + Ti
    if arch['route'] == 'dedicated':
        return W, float(a['imager_lag_years']), W
    return W, 0.0, W


def masses(arch, dz, a):
    """Each spacecraft of the architecture sized on its own; returns (system summary, list of spacecraft)."""
    scs = [MC.spacecraft(k, dz, a) for k in arch['kinds']]
    if len(scs) == 1:
        return scs[0], scs
    return MC.system(scs), scs


def gate_row(spec, value, limit):
    if value is None or limit is None:
        return dict(key=spec['key'], label=spec['label'], value=value, limit=limit, sense=spec['sense'], unit=spec['unit'],
                    ok=None, margin=None)
    if spec['sense'] in ('>=', '>'):
        margin = (value - limit) / abs(limit) if limit else value
        ok = value >= limit if spec['sense'] == '>=' else value > limit
    else:
        margin = (limit - value) / abs(limit) if limit else -value
        ok = value <= limit if spec['sense'] == '<=' else value < limit
    return dict(key=spec['key'], label=spec['label'], value=value, limit=limit, sense=spec['sense'], unit=spec['unit'],
                ok=bool(ok), margin=float(margin))


def evaluate(design, arch_id, cfg, fidelity='screen', log=None, need_ft=None, early_exit=False):
    """design: dict of variable values. cfg: merged configuration (assumptions.merged).
    need_ft: callable(partial_result) -> bool deciding whether the (slower) false-trigger stage is run;
    None runs it always. early_exit: stop before the simulations when a design-only gate (head count,
    crater-camera checks, mission length) already fails; used by the optimizer."""
    t0 = time.time()
    log = log or (lambda *_: None)
    arch = ARCHITECTURES[arch_id]
    a = cfg['assumptions']
    design, notes = repair(design, arch, a, cfg.get('variables'))
    own = arch['route'] == 'own'
    ded = arch['route'] == 'dedicated'
    cam = own or ded                         # a crater camera of the project flies
    hits = {}

    # 1. derived geometry -------------------------------------------------------
    n_heads = int(design['cols']) * int(design['rows'])
    W, Ti, M = timeline(design, arch, a)
    att, att_src = attitude_urad(design, a)
    dz = dict(design, n_heads=n_heads, f_number=design['focal_mm'] / design['aperture_mm'],
              watch_years=W, imaging_years=Ti, mission_years=M, centroid_px=a['centroid_px'], attitude_urad=att,
              centroid_floor_px=a['centroid_floor_px'], centroid_cap_px=a['centroid_cap_px'],
              orbit_knowledge_m=a['orbit_knowledge_m'])
    loc = G.localisation(design['h1_km'], design['focal_mm'], a['centroid_px'], att,
                         a['orbit_knowledge_m'], a['emission_max_deg'])
    loc.update(attitude_urad=att, attitude_source=att_src)
    v_px = G.pixel_speed(design['h1_km'], design['focal_mm'])
    img = None
    if cam:
        det = DETECTORS[design['imager_detector']]
        ifov2 = det['pitch_um'] / design['imager_focal_mm'] * 1e3       # urad
        img = G.imager_checks(design['h2_km'], ifov2, design['imager_aperture_mm'], det['nx'], det['ny'],
                              a['sun_min_deg'], loc['edge_km'], a['imager_wavelength_nm'],
                              a['off_nadir_deg'],
                              dict(refl=a['rad_refl'], tau_qe=a['rad_tau_qe'], eband=a['rad_eband_wm2'],
                                   lam=a['rad_lam_nm'] * 1e-9, smear_px=a['rad_smear_px']))
        img.update(ifov_urad=ifov2, detector=design['imager_detector'], pitch_um=det['pitch_um'], nx=det['nx'], ny=det['ny'],
                   f_number=design['imager_focal_mm'] / design['imager_aperture_mm'])
        # crater confirmation uses the worse (radial) pixel scale at the steering limit, not nadir (review finding 4)
        # diffraction blur widens the effective pixel scale relative to the optics behind k = 3.5 (replaces DIFF)
        r, r0 = img['airy_ratio'], a['optics_ref_airy_ratio']
        img['optics_factor'] = max(1.0, math.sqrt(1 + r * r) / math.sqrt(1 + r0 * r0))
        img['gsd_effective_m'] = img['gsd_steer_radial_m'] * img['optics_factor']
        dz['gsd_conf_m'] = max(img['gsd_effective_m'], a['archive_gsd_m'])
    log(f"geometry: {n_heads} heads at f/{dz['f_number']:.2f}, edge localisation {loc['edge_km']:.3f} km"
        + (f", crater-camera GSD {img['gsd_m']:.2f} m nadir / {img['gsd_steer_radial_m']:.2f} m at the steering limit, SNR {img['snr']:.1f}" if cam else ''))
    g_on = cfg['gates']
    spec = {g['key']: g for g in AS.GATES}
    rows = []

    def add(key, value, limit=None, applies=True):
        if not applies:
            return
        lim = g_on[key]['limit'] if limit is None else limit
        row = gate_row(spec[key], value, lim)
        row['on'] = bool(g_on[key]['on'])
        rows.append(row)

    # design-only gates first: they need no simulation
    add('FNUM', fnum_violation(design, arch, a))
    add('SNR', img['snr'] if cam else None, limit=a['imager_snr_min'], applies=cam)
    add('FRAME', img['frame_margin'] if cam else a['ext_frame_km'] / (2 * loc['edge_km']))
    pre = summarise(rows)
    if early_exit and pre['failed']:
        log('design-only gates fail (' + ', '.join(pre['failed']) + '): simulations skipped')
        res = dict(arch=arch_id, design=design, repairs=notes, fidelity=fidelity, n_heads=n_heads, f_number=dz['f_number'],
                   localisation=loc, pixel_speed_px_s=v_px, imager=img, gates=rows, hits={}, flags=list(arch['flags']),
                   screened_out=True)
        res.update(pre)
        res['violation'] += 10.0                 # rank below every fully simulated design
        sc, scs = masses(arch, dz, a)
        res.update(spacecraft=sc, spacecraft_list=scs if len(scs) > 1 else None, cost=MC.cost(scs, dz, a),
                   seconds=time.time() - t0)
        return res

    # 2. coverage --------------------------------------------------------------------
    cov, hit = COV.watched_share(design['h1_km'], design['focal_mm'], design['cols'], design['rows'],
                                 design['orient'], fidelity)
    hits['coverage'] = hit
    phi = cov['phi']
    dz['range_edges_km'], dz['range_weights'] = cov['range_edges_km'], cov['range_weights']
    log(f"coverage ({fidelity}, {'from cache' if hit else 'simulated'}): watched share {phi:.4f}")

    # 3. imaging access ------------------------------------------------------------
    if cam:
        # own: sites are imaged during the imaging phase Ti; dedicated: within the lag Ti after each flash
        lat, share, hit = G.access_profile(design['h2_km'], a['off_nadir_deg'], a['sun_min_deg'], a['sun_max_deg'], Ti)
        hits['access'] = hit
        dz['access_lat'], dz['access_share'] = lat, share
        acc_area = float(np.sum(share * np.cos(np.radians(lat))) / np.sum(np.cos(np.radians(lat))))
        log(f"imaging access ({'cache' if hit else 'simulated'}): {acc_area:.1%} of the surface reachable in sunlight "
            f"within {Ti:.2f} yr")
    else:
        acc_area = None

    # 4-5. yield and failures, per sensor case ------------------------------------------
    hazard_true = AS.hazard_per_year(a['survival_per_year'])
    separate = a['pair_gates_failures'].startswith('separate')
    hazard = 0.0 if separate else hazard_true
    p_one = math.exp(-hazard_true * M)                 # one spacecraft over the whole mission
    p_all = p_one ** len(arch['kinds'])
    p_survive = p_one if (len(arch['kinds']) == 1 or a['rel_two_sc'] == 'each spacecraft') else p_all
    cases = sensor_cases(a)
    need = sorted(set(cases) | {'nominal'})
    sci = {}
    route = 'own' if cam else 'ext'          # the yield terms of a dedicated imager are those of an own camera
    t_img = W - Ti if ded else W             # dedicated: flashes in the last lag before the end are not imaged
    for c in need:
        r, hit = SCI.rates(c, dz, route, a)
        hits[f'yield_{c}'] = hit
        # false pairs (unrelated fresh craters inside the error circle) are subtracted from the true pairs:
        # each one is treated as cancelling a good pair in the energy-diameter sample
        c_false = r['contamination']
        false_per_true = c_false / max(1.0 - c_false, 1e-9)
        Y1 = SCI.rate_draws(r, route, a) * max(0.0, 1.0 - false_per_true)
        sites = r['sites'] * phi * W * a['availability_scale']
        if cam:
            # own: the camera images for Ti; dedicated: the imager images for W - lag (the trade's (2.5 + 0.25) yr)
            capacity, cap_detail = CAP.capacity(design['h2_km'], img, loc['edge_km'], Ti if own else t_img, a)
            cf = min(1.0, capacity / max(sites, 1e-9))
        else:
            capacity = a['ext_sites_max']
            cap_detail = dict(capacity=capacity, limit='external orbiter allocation (assumption)')
            cf = min(1.0, capacity / max(sites * a['ext_access'], 1e-9))
        tot = SCI.failure_mc(Y1, phi, W, Ti, hazard, cf, arch['route'])
        st = SCI.pstats(tot)
        nfl = r['flashes'] * phi * W * a['availability_scale']
        sci[c] = dict(st, flashes=nfl, sites=sites, capacity=capacity, capacity_factor=cf, capacity_detail=cap_detail,
                      pairs_no_failure=float(np.median(Y1) * phi * t_img * cf),
                      contamination=r['contamination'], false_per_true=false_per_true, e50_median_J=r['e50_median_J'],
                      range_median_km=r['range_median_km'], r95_median_km=r['r95_median_km'])
        log(f"yield, {c} sensor ({'cache' if hit else 'computed'}): median {st['p50']:.0f} pairs, "
            f"P(>=40) {st['P40']:.3f}, P(>=100) {st['P100']:.3f}, {nfl:.0f} flashes"
            + f"; imaging capacity {capacity:.0f} sites ({cap_detail['limit']}) for {sites:.0f} selected, "
              f"factor {cf:.2f}")

    # MO-002 precision
    # MO-002 precision from this design's exposure map (ratemodel.py Fisher information, per flash)
    nfl = max(sci['nominal']['flashes'], 1e-9)
    mo002 = dict(pole_equator=cov['sigma_pole_equator'] / math.sqrt(nfl),
                 apex_antapex=cov['sigma_apex_antapex'] / math.sqrt(nfl))

    # 6. mass and cost --------------------------------------------------------------------
    sc, scs = masses(arch, dz, a)
    cost = MC.cost(scs, dz, a)
    for s in scs:
        log(f"mass ({s['kind']}): payload {s['payload_kg']:.1f} kg, delta-v {s['dv_ms']:.0f} m/s, wet {s['wet_kg']:.1f} kg "
            f"({s['mass_model']})")
    log(f"mass and cost: wet {sc['wet_kg']:.1f} kg" + (' in total' if len(scs) > 1 else '') + f", cost ${cost['total']:.1f}M")

    # science gates -------------------------------------------------------------------------
    add('G1', min(sci[c]['P40'] for c in cases))
    add('G2', min(sci[c]['P100'] for c in cases))
    add('G3', max(mo002.values()))
    add('REL', p_survive, applies=separate)
    if separate and len(arch['kinds']) > 1:
        rows[-1]['wip'] = next(d['wip'] for d in AS.ASSUMPTIONS if d['key'] == 'rel_two_sc')
        rows[-1]['label'] += f" ({a['rel_two_sc']})"

    cov_out = {k: v for k, v in cov.items() if k not in ('range_edges_km', 'range_weights')}
    res = dict(arch=arch_id, design=design, repairs=notes, fidelity=fidelity, n_heads=n_heads,
               f_number=dz['f_number'], phi=phi, coverage=cov_out, access_area=acc_area, localisation=loc,
               pixel_speed_px_s=v_px, imager=img, science=sci, p_survive=p_survive, p_survive_each=p_one,
               p_survive_all=p_all, timeline=dict(watch_years=W, imaging_years=Ti, mission_years=M),
               failures_in_pair_gates=not separate, mo002=mo002, spacecraft=sc,
               spacecraft_list=scs if len(scs) > 1 else None, cost=cost,
               gates=rows, hits=hits, flags=list(arch['flags']))
    res.update(summarise(rows))
    # 7. false triggers (lazy) ----------------------------------------------------------------
    run_ft = need_ft is None or need_ft(res)
    if run_ft:
        ft, hit = DET.false_triggers(n_heads, dz['f_number'], v_px)
        hits['false_triggers'] = hit
        fl_day = sci['nominal']['flashes'] / max(W * 365.25, 1e-9)
        trig_day = ft['per_hour'] * 24.0 + fl_day
        gbit_day = trig_day * a['trigger_packet_mbit'] / 1e3 + a['watch_overhead_gbit_day']
        cap_day = a['downlink_mbps'] * a['contact_h_per_day'] * 3600.0 * a['link_efficiency'] / 1e3
        data = dict(false_triggers_per_day=ft['per_hour'] * 24.0, flashes_per_day=fl_day, gbit_per_day=gbit_day,
                    downlink_gbit_per_day=cap_day, ratio=gbit_day / cap_day)
        add('DATA', data['ratio'])
        res['false_triggers'] = ft
        res['watch_data'] = data
        log(f"false triggers ({'cache' if hit else 'computed'}): {ft['per_hour']:.2f} per hour over {n_heads} heads "
            f"at {v_px:.2f} px/s; watch-phase data {gbit_day:.2f} of {cap_day:.1f} Gbit/day")
    else:
        row = gate_row(spec['DATA'], None, g_on['DATA']['limit'])
        row.update(on=bool(g_on['DATA']['on']), skipped='not computed: the design already fails another gate or costs '
                   'more than the best feasible design')
        rows.append(row)
        res['false_triggers'] = None
    res.update(summarise(rows), seconds=time.time() - t0)
    return res


def summarise(rows):
    active = [r for r in rows if r['on'] and r['ok'] is not None]
    failed = [r for r in active if not r['ok']]
    violation = sum(min(10.0, -r['margin']) for r in failed)
    unknown = [r['key'] for r in rows if r['on'] and r['ok'] is None]
    return dict(feasible=(not failed and not unknown), feasible_known=not failed, violation=violation,
                failed=[r['key'] for r in failed], unknown=unknown,
                binding=[r['key'] for r in active if r['ok'] and r['margin'] < 0.02])
