"""S15 and workbook mass models, and Arney & Wilhite and QuickCost cost models.

Generalised from the trade: capture and lowering delta-v follow the watch and imaging altitudes (OTE §7, two-body,
impulsive), orbit keeping scales with the phase lengths, and the event-camera head mass grows with aperture above
25 mm (OTE §7.4). Operations cost is added as a share of development + production cost per year of
operations (the trade had none, see assumptions).

Spacecraft kinds: 'A' combined (watch, lower, image), 'C' watcher only, 'I' dedicated imager (crater camera only,
captured directly into h2 on arrival). For split buses, workbook sheet 03 sizes each spacecraft using its own
payload, delta-v and bus/payload ratio before adding the masses.
"""
import math

from . import geometry as G
from . import parametric_mass as PM
from . import quickcost as QC
from .hardware import STAR_TRACKERS, smad_scale

S15_LINES = ('prop', 'adcs', 'power', 'dh', 'tel', 'thermal', 'harness', 'structure')
BUS_I = dict(prop=12, adcs=10, power=13, dh=4, tel=6, thermal=5, harness=5, structure=20)


def units(t1, n, S):
    p = math.log(S) / math.log(2)
    return t1 * sum(k**p for k in range(1, n + 1))


def s15_bus(arch, a):
    """S15 nominal bus (Option A or C), from the editable line items (architecture trade defaults)."""
    return sum(a[f's15_bus_{arch}_{k}'] for k in S15_LINES)


def cer(a, kind, m):
    """Arney & Wilhite CERs, editable: (development, first unit) in $M 2023."""
    return (a[f'cer_{kind}_nr_a'] * m ** a[f'cer_{kind}_nr_b'], a[f'cer_{kind}_t1_a'] * m ** a[f'cer_{kind}_t1_b'])


def launch(wet_kg, a):
    """Rideshare launch floor [$M 2023], editable."""
    return a['launch_factor'] * (a['launch_base_musd'] + a['launch_per_kg_musd'] * max(0.0, wet_kg - a['launch_base_kg']))


def head_mass(aperture_mm, a):
    """Fixed sensor/electronics part + lens scaled with SMAD from the reference aperture."""
    return a['head_fixed_kg'] + smad_scale(aperture_mm, a['head_ref_aperture_mm'], a['head_optics_kg'])


def imager_mass(aperture_mm, a):
    return smad_scale(aperture_mm, a['imager_ref_aperture_mm'], a['imager_ref_kg'])


def keep_low(h2, a):
    """Orbit keeping in the imaging orbit [m/s per yr]: power law through the LRO value (no floor)."""
    return a['keep_low_ref_ms'] * (a['keep_low_ref_km'] / h2) ** a['keep_low_exp']


def adcs_delta(dz, a):
    """Mass and power change from the chosen star tracker (two units) against the reference in the S15 ADCS."""
    st = dz.get('star_tracker', 'allocation')
    if st == 'allocation':
        return 0.0, 0.0
    u, ref = STAR_TRACKERS[st], STAR_TRACKERS[a['tracker_ref']]
    return 2 * (u['mass_kg'] - ref['mass_kg']), 2 * (u['power_w'] - ref['power_w'])


def spacecraft(kind, dz, a):
    """kind 'A' | 'C' | 'I'. dz: design quantities; 'watch_years' / 'imaging_years' are the phase lengths of
    this spacecraft ('I' uses 'mission_years', its time in the imaging orbit)."""
    heads = dz['n_heads'] if kind != 'I' else 0
    m_head = head_mass(dz['aperture_mm'], a)
    if kind == 'I':
        # dedicated imager: captured directly into h2, low-orbit keeping for the whole mission (no watch orbit)
        cap = G.capture_dv(dz['h2_km'], a['v_inf_kms'])
        lines = dict(capture=cap, keep_low=keep_low(dz['h2_km'], a) * dz['mission_years'],
                     corrections_disposal=a['dv_corrections_ms'])
    else:
        h1 = dz['h1_km']
        # Low-orbit mascons and a steep high-altitude allowance for Earth perturbations.
        keep = a['keep_margin'] * max(keep_low(h1, a), 30.0 * (h1 / 10000.0) ** 2.3)
        cap = G.capture_dv(dz['h1_km'], a['v_inf_kms'])
        lines = dict(capture=cap, keep_watch=keep * dz['watch_years'], corrections_disposal=a['dv_corrections_ms'])
    if kind == 'I':
        cam = imager_mass(dz['imager_aperture_mm'], a)
        pl = cam
        bus = sum(BUS_I.values())
    elif kind == 'A':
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
    # (the imager keeps the allocated star trackers and has no event-camera heads)
    d_adcs_kg, d_adcs_w = adcs_delta(dz, a) if kind != 'I' else (0.0, 0.0)
    d_power_w = a['head_power_w'] * (heads - a['heads_baseline']) + d_adcs_w if kind != 'I' else 0.0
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
    # minimum spacecraft size (no lunar orbiter under ~25 kg wet has flown): the shortfall is unallocated bus mass,
    # and the propellant grows with the dry mass at the same mass ratio
    floor = a.get('min_dry_kg', 0.0)
    if floor and dry < floor:
        ratio = wet / dry
        add = floor - dry
        mass_lines['Minimum-size allowance'] = add
        mass_lines[[k for k in mass_lines if k.startswith('Propellant')][0]] = floor * (ratio - 1)
        bus, dry, wet = bus + add, floor, floor * ratio
        used += f', dry mass raised to the {floor:g} kg minimum'
    return dict(kind=kind, head_kg=m_head, camera_kg=cam, payload_kg=pl,
                event_payload_kg=(heads * m_head + a['proc_kg']) if kind != 'I' else 0.0, bus_kg=bus,
                dry_kg=dry, wet_kg=wet, power_delta_w=d_power_w, power_delta_kg=d_power_kg, adcs_delta_kg=d_adcs_kg,
                propellant_kg=wet - dry, dv_ms=dv, dv_lines=lines, mass_model=used, mass_lines=mass_lines, parametric=pm)


def cost(sc, dz, a):
    """$M (2023) with the cost model chosen in the assumptions (cost_model)."""
    if a.get('cost_model', '').startswith('NASA QuickCost'):
        return cost_quickcost(sc if isinstance(sc, list) else [sc], dz, a)
    return cost_arney(sc, dz, a)


def cost_quickcost(scs, dz, a):
    """NASA QuickCost 5.0 (models/quickcost.py): satellite CER per distinct spacecraft (bus + instruments,
    DDT&E + one unit, incl. PM/SE/S&MA), ground systems 6 % and MO&DA 5 %/yr of that, launch floor as the
    baseline. Escalated from 2004 $ to 2023 $. Identical spacecraft (constellations): the CER is paid once; each
    further unit k = 2..n costs qc_unit_fraction x CER x k**p (learning curve, p = ln S / ln 2)."""
    k = a['qc_escalation']
    life = 12.0 * dz['mission_years']
    names = {'A': 'Spacecraft', 'C': 'Watcher', 'I': 'Imager'}
    p = math.log(a['learning_curve']) / math.log(2)
    by_kind = {}
    for s in scs:
        by_kind.setdefault(s['kind'], []).append(s)
    lines, inputs = {}, {}
    for kind, group in by_kind.items():
        s, n = group[0], len(group)
        c04, inp = QC.satellite(s['dry_kg'], life, a)
        who = names[kind] if len(scs) > 1 else 'Spacecraft'
        lines[who + ' incl. instruments, PM/SE/S&MA (QuickCost CER)'] = k * c04
        if n > 1:
            lines[who + f' units 2-{n} ({a["qc_unit_fraction"]:.0%} of CER, learning curve)'] =                 k * c04 * a['qc_unit_fraction'] * sum(j ** p for j in range(2, n + 1))
        inputs[kind] = inp
    sat = sum(lines.values())
    lines['Ground systems (6 %)'] = 0.06 * sat
    for kind, group in by_kind.items():
        key = (names[kind] + ' launch (rideshare floor)') if len(scs) > 1 else 'Launch (rideshare floor)'
        if len(group) > 1:
            key += f' (x{len(group)})'
        lines[key] = sum(launch(s['wet_kg'], a) for s in group)
    lines['MO&DA (5 % per year)'] = 0.05 * sat * dz['mission_years']
    return dict(total=sum(lines.values()), lines=lines, model='NASA QuickCost 5.0 (2004 $ x %.3f)' % k, inputs=inputs)


def cost_arney(sc, dz, a):
    """$M (2023). One spacecraft, or a list of spacecraft. Each design (spacecraft kind, event-camera payload,
    crater camera) pays its development once; its n identical flight units cost T1 * sum k**p (learning curve),
    as duration_cost.cost() of the architecture trade does. Every spacecraft has its own launch. Operations: share
    of all development + production cost per mission year."""
    scs = sc if isinstance(sc, list) else [sc]
    names = {'A': '', 'C': '', 'I': ''} if len(scs) == 1 else {'A': 'Combined spacecraft ', 'C': 'Watcher ',
                                                               'I': 'Imager '}
    S = a['learning_curve']
    unit_label = lambda n: 'flight unit' if n == 1 else f'flight units (x{n})'
    by_kind = {}
    for s in scs:
        by_kind.setdefault(s['kind'], []).append(s)
    lines = {}
    mp = 1 + a['margin_payload']
    n_event = sum(1 for s in scs if s['kind'] != 'I')
    n_cam = sum(1 for s in scs if s['kind'] in ('A', 'I'))
    for kind, group in by_kind.items():
        s, n = group[0], len(group)
        pre = names[kind]
        bus_m = s['dry_kg'] - mp * s['payload_kg']
        nr, t1 = cer(a, 'bus', bus_m)
        lines[pre + 'bus development (NR)'] = nr
        lines[pre + 'bus ' + unit_label(n)] = units(t1, n, S)
        if kind != 'I':
            nr, t1 = cer(a, 'ins', mp * s['event_payload_kg'])
            lines['Event-camera payload development (NR)'] = nr
            lines['Event-camera payload ' + unit_label(n_event)] = units(t1, n_event, S)
        if kind in ('A', 'I'):
            nr, t1 = cer(a, 'ins', mp * s['camera_kg'])
            lines['Crater camera development (NR)'] = nr
            lines['Crater camera ' + unit_label(n_cam)] = units(t1, n_cam, S)
    for kind, group in by_kind.items():
        key = names[kind] + 'launch (rideshare floor)' if len(scs) > 1 else 'Launch (rideshare floor)'
        if len(group) > 1:
            key += f' (x{len(group)})'
        lines[key] = sum(launch(s['wet_kg'], a) for s in group)
    lines = {k[0].upper() + k[1:]: v for k, v in lines.items()}
    hw = sum(v for k, v in lines.items() if 'aunch' not in k)
    lines['Operations'] = a['ops_fraction_per_year'] * hw * dz['mission_years']
    return dict(total=sum(lines.values()), lines=lines, model='Arney & Wilhite CERs (trade)')


def system(scs):
    """Totals over the spacecraft of a multi-spacecraft architecture, in the same keys as spacecraft() so the
    optimizer and UI can treat it as one entry. Per-spacecraft details stay in 'spacecraft_list'."""
    out = dict(kind='+'.join(s['kind'] for s in scs), n_sc=len(scs), dv_ms=max(s['dv_ms'] for s in scs),
               mass_model='; '.join(f"{s['kind']}: {s['mass_model']}" for s in scs), dv_lines=None)
    for k in ('head_kg',):
        out[k] = scs[0][k]
    for k in ('camera_kg', 'payload_kg', 'event_payload_kg', 'bus_kg', 'dry_kg', 'wet_kg', 'power_delta_w',
              'power_delta_kg', 'adcs_delta_kg', 'propellant_kg'):
        out[k] = sum(s[k] for s in scs)
    ml = {}
    for s in scs:
        for k, v in s['mass_lines'].items():
            ml[k] = ml.get(k, 0.0) + v
    out['mass_lines'] = ml
    return out
