"""Mass (S15 method, as in architecture_trade/yields.py) and cost (CERs of architecture_trade/duration_cost.py).

Generalised from the trade: capture and lowering delta-v follow the watch and imaging altitudes (OTE §7, two-body,
impulsive), orbit keeping scales with the phase lengths, and the event-camera head mass grows with aperture above
25 mm (OTE §7.4). Operations cost is added as a share of development + production cost per year of
operations (the trade had none, see assumptions).
"""
import math

from .. import paths  # noqa: F401
from . import geometry as G
from .hardware import STAR_TRACKERS, smad_scale
from . import parametric_mass as PM

import yields as Y                 # noqa: E402  architecture_trade/yields.py (bus tables)
import duration_cost as DC         # noqa: E402  architecture_trade/duration_cost.py (CERs)

PROC_KG = 3.0                      # event-camera processing and bias source (S15)


def head_mass(aperture_mm, a):
    """Fixed sensor/electronics part + lens scaled with SMAD from the reference aperture."""
    return a['head_fixed_kg'] + smad_scale(aperture_mm, a['head_ref_aperture_mm'], a['head_optics_kg'])


def imager_mass(aperture_mm, a):
    return smad_scale(aperture_mm, a['imager_ref_aperture_mm'], a['imager_ref_kg'])


def keep_low(h2, a):
    """Orbit keeping in the imaging orbit [m/s per yr]: power law through the LRO value, floored by the watch value."""
    return max(a['keep_ms_per_year'], a['keep_low_ref_ms'] * (a['keep_low_ref_km'] / h2) ** a['keep_low_exp'])


def adcs_delta(dz, a):
    """Mass and power change from the chosen star tracker (two units) against the reference in the S15 ADCS."""
    st = dz.get('star_tracker', 'allocation')
    if st == 'allocation':
        return 0.0, 0.0
    u, ref = STAR_TRACKERS[st], STAR_TRACKERS[a['tracker_ref']]
    return 2 * (u['mass_kg'] - ref['mass_kg']), 2 * (u['power_w'] - ref['power_w'])


def spacecraft(kind, dz, a):
    heads = dz['n_heads']
    m_head = head_mass(dz['aperture_mm'], a)
    keep = a['keep_ms_per_year']
    cap = G.capture_dv(dz['h1_km'], a['v_inf_kms'])
    lines = dict(capture=cap, keep_watch=keep * dz['watch_years'], corrections_disposal=40.0)
    if kind == 'A':
        cam = imager_mass(dz['imager_aperture_mm'], a)
        pl = heads * m_head + PROC_KG + cam
        bus = sum(Y.BUS_A.values()) - 0.5 * (6 - heads)
        lines['lowering'] = G.hohmann_dv(dz['h1_km'], dz['h2_km'])
        lines['keep_low'] = keep_low(dz['h2_km'], a) * dz['imaging_years']
    else:
        cam = 0.0
        pl = heads * m_head + PROC_KG
        bus = sum(Y.BUS_C.values()) - 0.5 * (6 - heads)
    # payload power above the 6-head baseline and star-tracker differences cost power-subsystem mass
    d_adcs_kg, d_adcs_w = adcs_delta(dz, a)
    d_power_w = a['head_power_w'] * (heads - 6) + d_adcs_w
    d_power_kg = a['power_kg_per_w'] * d_power_w
    dv = 1.10 * sum(lines.values())
    lines['margin_10pct'] = dv - sum(lines.values())
    model = a.get('mass_model', 'S15 bottom-up (trade)')
    pm = None
    if model.startswith('S15'):
        bus += d_adcs_kg + d_power_kg
        dry = 1.2 * pl + 1.1 * bus
        wet = dry * math.exp(dv / (G.G0 * a['isp_s']))
        used = 'S15 bottom-up'
        mass_lines = {'Payload (+20 %)': 1.2 * pl, 'Bus (+10 %)': 1.1 * bus, 'Propellant': wet - dry}
    else:
        pm = PM.estimate(pl, dv, a['isp_s'], model=('interp' if model.startswith('auto, interp') else
                                                    'auto' if model.startswith('auto') else model.split()[0]),
                         extra_bus_kg=d_adcs_kg + d_power_kg)
        bus, dry, wet = pm['bus_nominal_kg'], pm['dry_kg'], pm['wet_kg']
        used = f"workbook, {pm['model']} ratio {pm['ratio']:.2f}"
        mass_lines = {'Payload (+20 %)': pm['payload_margined_kg'], 'Bus (+10 %)': pm['bus_margined_kg'],
                      'ESA system margin (+20 %)': pm['system_margin_kg'], 'Propellant (+2 % residuals)': pm['propellant_kg']}
    return dict(kind=kind, head_kg=m_head, camera_kg=cam, payload_kg=pl, event_payload_kg=heads * m_head + PROC_KG, bus_kg=bus,
                dry_kg=dry, wet_kg=wet, power_delta_w=d_power_w, power_delta_kg=d_power_kg, adcs_delta_kg=d_adcs_kg,
                propellant_kg=wet - dry, dv_ms=dv, dv_lines=lines, mass_model=used, mass_lines=mass_lines, parametric=pm)


def cost(sc, dz, a):
    """$M (2023). One spacecraft design, one unit (multi-unit learning returns with the constellation follow-up)."""
    lines = {}
    bus_m = sc['dry_kg'] - 1.2 * sc['payload_kg']
    nr, t1 = DC.bus_cost(bus_m)
    lines['Bus development (NR)'] = nr
    lines['Bus flight unit'] = DC.units(t1, 1, a['learning_curve'])
    nr, t1 = DC.instr_cost(1.2 * sc['event_payload_kg'])
    lines['Event-camera payload development (NR)'] = nr
    lines['Event-camera payload flight unit'] = DC.units(t1, 1, a['learning_curve'])
    if sc['kind'] == 'A':
        nr, t1 = DC.instr_cost(1.2 * sc['camera_kg'])
        lines['Crater camera development (NR)'] = nr
        lines['Crater camera flight unit'] = DC.units(t1, 1, a['learning_curve'])
    lines['Launch (rideshare floor)'] = DC.launch(sc['wet_kg'], a['launch_factor'])
    hw = sum(v for k, v in lines.items() if not k.startswith('Launch'))
    lines['Operations'] = a['ops_fraction_per_year'] * hw * dz['mission_years']
    return dict(total=sum(lines.values()), lines=lines)
