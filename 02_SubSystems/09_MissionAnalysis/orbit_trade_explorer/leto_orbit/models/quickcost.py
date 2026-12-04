"""NASA QuickCost 5.0 (J. Hamaker, ICEAA), as published: the most recent QuickCost version whose equation and
coefficients are public. QuickCost 6.0 (Hunt, ICEAA 2016) moved to separate bus and instrument CERs with PLS
regression and analogy calibration, but published only plots, not coefficients.

Satellite CER (2004 $M; bus + instruments, DDT&E + one flight unit, including project management, systems
engineering and S&MA; 131 missions, R^2 adj 86.1 %, standard error 0.365 in ln):
    ln C = -1.17 + 0.135 Dest - 0.0179 ATP + 0.170 ln LifeMonths + 1.09 InstrComp + 0.682 ln DryMass
           + 0.118 ln Power + 0.926 BusNew + 0.462 InstrNew
  Dest       0 Earth orbital, 1 planetary
  ATP        start of design, calendar year - 1960
  LifeMonths operating life [months]
  InstrComp  instrument-suite complexity percentile as a fraction (0.5 = median)
  DryMass    total spacecraft dry mass incl. instruments [kg]
  Power      total power [W], LEO-equivalent solar flux; when not given, QuickCost 5.0's own power CER
             ln P = 1.03 + 0.818 ln DryMass + 0.639 Dest
  BusNew / InstrNew  new-design factor as a fraction (0.2 off the shelf, 0.6 average, 1.0 all new, 1.3 state of the art)
The regression is in ln, so the result is the median estimate (no confidence uplift; QuickCost defaults to 70 %).
Outside the CER, QuickCost 5.0 estimates ground systems as 6 % of DDT&E + TFU and MO&DA as 5 % of it per year of
operations; both are used here. QuickCost's launch CER is not published, so the baseline rideshare floor is kept.
Multi-spacecraft missions are in its database as full DDT&E + one unit, so each distinct spacecraft of an
architecture gets its own CER estimate.
Sources: QC5; escalation FY2004 -> FY2023 with the GDP price index (INFL1).
"""
import math

PUB = dict(c0=-1.17, dest=0.135, atp=-0.0179, life=0.170, icomp=1.09, mass=0.682, power=0.118, busnew=0.926,
           instrnew=0.462)
SE_LN = 0.365


def power_cer(dry_kg, dest):
    return math.exp(1.03 + 0.818 * math.log(dry_kg) + 0.639 * dest)


def satellite(dry_kg, life_months, a):
    """Returns ($M in 2004 dollars, inputs used)."""
    dest = 1.0 if a['qc_destination'].startswith('planetary') else 0.0
    atp = a['qc_atp_year'] - 1960
    p = a['qc_power_w'] if a['qc_power_w'] > 0 else power_cer(dry_kg, dest)
    ln = (PUB['c0'] + PUB['dest'] * dest + PUB['atp'] * atp + PUB['life'] * math.log(life_months)
          + PUB['icomp'] * a['qc_instr_complexity'] + PUB['mass'] * math.log(dry_kg) + PUB['power'] * math.log(p)
          + PUB['busnew'] * a['qc_bus_new'] + PUB['instrnew'] * a['qc_instr_new'])
    return math.exp(ln), dict(dest=dest, atp=atp, power_w=p, life_months=life_months, dry_kg=dry_kg)
