"""Parametric spacecraft mass models from the team workbook initialMassBudgetEstimation.xlsx (3 Dec 2026),
sheet 03_LETO_Mass_Calculator, with the constants of sheet 02_Source_Numbers_&_Margins.

Five steps, one spacecraft at a time (the workbook's own procedure):
  1. nominal bus = payload x (bus / payload ratio of the chosen reference mission)
  2. wiring harness = 5 % of the nominal dry mass (payload + bus), ESA R-M1-7
  3. bus minus harness split over the subsystems with Ekpo 2019 Table VII shares
  4. maturity margins: payload +20 %, bus +10 % (R-M1-4); then +20 % ESA system margin (R-M1-1)
  5. propellant: Tsiolkovsky with 2 % residuals (R-M1-6)
Ratios (unmargined, so the ESA margins are not counted twice):
  * Ekpo 2019:       71.01 kg bus / 9.5 kg payload = 7.47   (small payloads, < 15 kg)
  * Lunar Trailblazer: 3.93, from 210 kg wet, ~1000 m/s hydrazine (Isp 225 s), 20 kg payload  (15-30 kg)
  * LADEE:           2.59, from 240.7 kg dry, 49.6 kg payload                                 (> 30 kg)
'interp' (default of the optimizer, 3 Dec 2026): instead of switching ratio at 15 / 30 kg payload, which makes the
nominal bus mass jump down when the payload grows (14.9 kg -> 111 kg bus, 15.1 kg -> 59 kg), the nominal bus mass
is interpolated linearly in payload between the three reference missions (9.5 kg -> 71.0 kg, 20 kg -> 78.6 kg,
49.6 kg -> 128.2 kg), with the Ekpo ratio below 9.5 kg and the LADEE ratio above 49.6 kg. Continuous and
increasing with payload; the workbook's steps 2-5 are unchanged.
"""
import math

G0 = 9.80665
EKPO = {'Structure & mechanisms': 22.38, 'Electrical power': 16.42, 'Propulsion (dry)': 11.27, 'ADCS': 7.81,
        'TT&C': 5.23, 'OBDH': 5.23, 'Thermal': 2.67}
EKPO_PAYLOAD = 9.5
M_OTS, M_BUS, M_PL, HARNESS, M_SYS, RESID = 0.05, 0.10, 0.20, 0.05, 0.20, 0.02


DEFAULT = dict(m_pl=M_PL, m_bus=M_BUS, m_sys=M_SYS, harness=HARNESS, resid=RESID)


def margins(a):
    """Margin and harness rules from the assumptions (defaults = the workbook values above)."""
    return dict(m_pl=a['margin_payload'], m_bus=a['margin_bus'], m_sys=a['margin_system'], harness=a['harness_share'],
                resid=a['prop_residuals'])


def ratios(c=None):
    """Reference bus/payload ratios, back-calculated from each mission with the same margin rules."""
    c = c or DEFAULT
    dry_tb = 210.0 / (1 + (math.exp(1000.0 / (225.0 * G0)) - 1) * (1 + c['resid']))
    return {'Ekpo': sum(EKPO.values()) / EKPO_PAYLOAD,
            'Trailblazer': ((dry_tb / (1 + c['m_sys'])) - 20.0 * (1 + c['m_pl'])) / (1 + c['m_bus']) / 20.0,
            'LADEE': ((240.7 / (1 + c['m_sys'])) - 49.6 * (1 + c['m_pl'])) / (1 + c['m_bus']) / 49.6}


RATIOS = ratios()


def anchors(c=None):
    R = ratios(c)
    return [(EKPO_PAYLOAD, EKPO_PAYLOAD * R['Ekpo']), (20.0, 20.0 * R['Trailblazer']), (49.6, 49.6 * R['LADEE'])]


def bus_interp(payload_kg, c=None):
    """Nominal bus mass [kg] interpolated between the reference missions (see module note)."""
    R, pts = ratios(c), anchors(c)
    if payload_kg <= pts[0][0]:
        return payload_kg * R['Ekpo']
    if payload_kg >= pts[-1][0]:
        return payload_kg * R['LADEE']
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if payload_kg <= x1:
            return y0 + (y1 - y0) * (payload_kg - x0) / (x1 - x0)


def choose(model, payload_kg):
    """'auto' picks by payload mass as the workbook's Note 3 and the team decision of 3 Dec 2026."""
    if model != 'auto':
        return model
    return 'Ekpo' if payload_kg < 15.0 else ('Trailblazer' if payload_kg <= 30.0 else 'LADEE')


def estimate(payload_kg, dv_ms, isp_s, model='auto', extra_bus_kg=0.0, c=None):
    """Returns the workbook's mass breakdown. extra_bus_kg: nominal bus additions outside the ratio
    (power for extra heads, star-tracker difference), added before the margins. c: margin rules (margins())."""
    c = c or DEFAULT
    if model == 'interp':
        m = 'interpolated'
        bus_nom = bus_interp(payload_kg, c)
        ratio = bus_nom / payload_kg
    else:
        m = choose(model, payload_kg)
        ratio = ratios(c)[m]
        bus_nom = payload_kg * ratio
    harness = (payload_kg + bus_nom) * c['harness']
    split = {k: (bus_nom - harness) * v / sum(EKPO.values()) for k, v in EKPO.items()}
    bus_nom_total = harness + sum(split.values()) + extra_bus_kg
    pl_m = payload_kg * (1 + c['m_pl'])
    bus_m = bus_nom_total * (1 + c['m_bus'])
    dry = (pl_m + bus_m) * (1 + c['m_sys'])
    prop = dry * (math.exp(dv_ms / (isp_s * G0)) - 1) * (1 + c['resid'])
    return dict(model=m, ratio=ratio, bus_nominal_kg=bus_nom_total, harness_kg=harness, subsystems_kg=split,
                payload_margined_kg=pl_m, bus_margined_kg=bus_m, system_margin_kg=dry - pl_m - bus_m,
                dry_kg=dry, propellant_kg=prop, wet_kg=dry + prop)
