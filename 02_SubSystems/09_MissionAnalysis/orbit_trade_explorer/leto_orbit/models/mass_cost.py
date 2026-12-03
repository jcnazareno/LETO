"""Mass (S15 method, as in architecture_trade/yields.py) and cost (CERs of architecture_trade/duration_cost.py).

Generalised from the trade: capture and lowering delta-v follow the watch and imaging altitudes (OTE §7, two-body,
impulsive), orbit keeping scales with the phase lengths, and the event-camera head mass grows with aperture above
25 mm (OTE §7.4). Operations cost is added as a share of development + production cost per year of
operations (the trade had none, see assumptions).
"""
import math

from . import keeping as KEEP

from .. import paths  # noqa: F401
from . import geometry as G
from .hardware import STAR_TRACKERS, smad_scale
from . import parametric_mass as PM

import yields as Y                 # noqa: E402  architecture_trade/yields.py (bus tables)
import duration_cost as DC         # noqa: E402  architecture_trade/duration_cost.py (CERs)

S15_LINES = ('prop', 'adcs', 'power', 'dh', 'tel', 'thermal', 'harness', 'structure')


def s15_bus(arch, a):
    """S15 nominal bus (Option A or C), from the editable line items (defaults = yields.BUS_A / BUS_C)."""
    return sum(a[f's15_bus_{arch}_{k}'] for k in S15_LINES)


def cer(a, kind, m):
    """Arney & Wilhite CERs (duration_cost.py), editable: (development, first unit) in $M 2023."""
    return (a[f'cer_{kind}_nr_a'] * m ** a[f'cer_{kind}_nr_b'], a[f'cer_{kind}_t1_a'] * m ** a[f'cer_{kind}_t1_b'])


def head_mass(aperture_mm, a):
    """Fixed sensor/electronics part + lens scaled with SMAD from the reference aperture."""
    return a['head_fixed_kg'] + smad_scale(aperture_mm, a['head_ref_aperture_mm'], a['head_optics_kg'])


def imager_mass(aperture_mm, a):
    return smad_scale(aperture_mm, a['imager_ref_aperture_mm'], a['imager_ref_kg'])


def keep_low(h2, a):
    """Orbit keeping in the imaging orbit [m/s per yr]: power law through the LRO value, floored by the watch value."""
    return a['keep_low_ref_ms'] * (a['keep_low_ref_km'] / h2) ** a['keep_low_exp']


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
    keep = KEEP.keep_watch_ms_per_year(dz['h1_km'], a, years=dz['watch_years'])     # derived per altitude (KEEP2)
    cap = G.capture_dv(dz['h1_km'], a['v_inf_kms'])
    lines = dict(capture=cap, keep_watch=keep * dz['watch_years'], corrections_disposal=a['dv_corrections_ms'])
    if kind == 'A':
        cam = imager_mass(dz['imager_aperture_mm'], a)
        pl = heads * m_head + a['proc_kg'] + cam
        bus = s15_bus('a', a) - a['bus_kg_per_head'] * (a['heads_baseline'] - heads)
        lines['lowering'] = G.hohmann_dv(dz['h1_km'], dz['h2_km'])
        lines['keep_low'] = keep_low(dz['h2_km'], a) * dz['imaging_years']
    else:
        cam = 0.0
        pl = heads * m_head + a['proc_kg']
        bus = s15_bus('c', a) - a['bus_kg_per_head'] * (a['heads_baseline'] - heads)
    # payload power above the 6-head baseline and star-tracker differences cost power-subsystem mass
    d_adcs_kg, d_adcs_w = adcs_delta(dz, a)
    d_power_w = a['head_power_w'] * (heads - a['heads_baseline']) + d_adcs_w
    d_power_kg = a['power_kg_per_w'] * d_power_w
    dv = (1 + a['dv_margin']) * sum(lines.values())
    lines['margin'] = dv - sum(lines.values())
    model = a.get('mass_model', 'S15 bottom-up (trade)')
    pm = None
    if model.startswith('S15'):
        bus += d_adcs_kg + d_power_kg
        dry = (1 + a['margin_payload']) * pl + (1 + a['margin_bus']) * bus
        wet = dry * math.exp(dv / (G.G0 * a['isp_s']))
        used = 'S15 bottom-up'
        mass_lines = {'Payload (margined)': (1 + a['margin_payload']) * pl, 'Bus (margined)': (1 + a['margin_bus']) * bus,
                      'Propellant': wet - dry}
    else:
        pm = PM.estimate(pl, dv, a['isp_s'], model=('interp' if model.startswith('auto, interp') else
                                                    'auto' if model.startswith('auto') else model.split()[0]),
                         extra_bus_kg=d_adcs_kg + d_power_kg, c=PM.margins(a))
        bus, dry, wet = pm['bus_nominal_kg'], pm['dry_kg'], pm['wet_kg']
        used = f"workbook, {pm['model']} ratio {pm['ratio']:.2f}"
        mass_lines = {'Payload (margined)': pm['payload_margined_kg'], 'Bus (margined)': pm['bus_margined_kg'],
                      'ESA system margin': pm['system_margin_kg'], 'Propellant (with residuals)': pm['propellant_kg']}
    return dict(kind=kind, head_kg=m_head, camera_kg=cam, payload_kg=pl, event_payload_kg=heads * m_head + a['proc_kg'], bus_kg=bus,
                dry_kg=dry, wet_kg=wet, power_delta_w=d_power_w, power_delta_kg=d_power_kg, adcs_delta_kg=d_adcs_kg,
                propellant_kg=wet - dry, dv_ms=dv, dv_lines=lines, mass_model=used, mass_lines=mass_lines, parametric=pm)


def cost(sc, dz, a):
    """$M (2023). One spacecraft design, one unit (multi-unit learning returns with the constellation follow-up)."""
    lines = {}
    mp = 1 + a['margin_payload']
    bus_m = sc['dry_kg'] - mp * sc['payload_kg']
    nr, t1 = cer(a, 'bus', bus_m)
    lines['Bus development (NR)'] = nr
    lines['Bus flight unit'] = DC.units(t1, 1, a['learning_curve'])
    nr, t1 = cer(a, 'ins', mp * sc['event_payload_kg'])
    lines['Event-camera payload development (NR)'] = nr
    lines['Event-camera payload flight unit'] = DC.units(t1, 1, a['learning_curve'])
    if sc['kind'] == 'A':
        nr, t1 = cer(a, 'ins', mp * sc['camera_kg'])
        lines['Crater camera development (NR)'] = nr
        lines['Crater camera flight unit'] = DC.units(t1, 1, a['learning_curve'])
    lines['Launch (rideshare floor)'] = a['launch_factor'] * (a['launch_base_musd'] + a['launch_per_kg_musd'] *
                                                               max(0.0, sc['wet_kg'] - a['launch_base_kg']))
    hw = sum(v for k, v in lines.items() if not k.startswith('Launch'))
    lines['Operations'] = a['ops_fraction_per_year'] * hw * dz['mission_years']
    return dict(total=sum(lines.values()), lines=lines)
