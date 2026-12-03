"""Crater-camera imaging capacity, derived per design (replaces the SRR SYS-003 [TBR] value of 880 sites per 6 months).

Capacity = min(data limit, agility limit) over the imaging phase.

Data limit: each site costs one cropped image (or a full frame), at the detector bit depth after lossless
compression, and the downlink returns rate x contact hours per day.
    pixels/site = min(nx*ny, (crop_side / GSD)^2), crop_side = 2 x edge localisation x crop margin
    bits/site   = pixels/site x bits/px / compression x images/site
    N_data      = imaging days x downlink bits/day / bits/site
Agility limit: the camera can only point at one target at a time; each target takes a slew (mean angle equal
to the steering allowance) plus settle plus exposure, and only the sunlit part of each orbit is usable.
    t_target = off_nadir / slew_rate + settle + t_exp
    N_agility = imaging days x orbits/day x sunlit share x duty / t_target x T_orbit
Not modelled (stated in the UI): onboard storage backlog (assumes the store buffers the whole phase),
power duty cycle beyond the duty assumption, and targets clustered in one pass (covered by the scheduling factor
and the access simulation, which already decides whether each site is reachable at all).
"""
import math

from . import geometry as G

DAY_S = 86400.0
YEAR_D = 365.25


def derive(h2_km, img, loc_edge_km, Ti_years, a):
    days = Ti_years * YEAR_D
    gsd = img['gsd_m']
    full_px = img['nx'] * img['ny']
    crop = a['imaging_crop'].startswith('crop')
    side_m = 2.0 * loc_edge_km * 1000.0 * a['crop_margin']
    px = min(full_px, (side_m / gsd) ** 2) if crop else full_px
    bits_site = px * a['image_bits'] / a['compression_ratio'] * a['images_per_site']
    bits_day = a['downlink_mbps'] * 1e6 * a['contact_h_per_day'] * 3600.0 * a['link_efficiency']
    n_data = days * bits_day / bits_site

    T = G.orbit(h2_km)['T']
    t_target = a['off_nadir_deg'] / a['slew_deg_s'] + a['settle_s'] + img['t_exp_s']
    usable_s_day = DAY_S * 0.5 * a['imaging_duty']          # half of each low orbit is sunlit
    n_agility = days * usable_s_day / t_target

    cap = min(n_data, n_agility)
    return dict(capacity=cap, limit='data volume' if n_data <= n_agility else 'pointing agility',
                n_data=n_data, n_agility=n_agility, mpx_per_site=px / 1e6, mbit_per_site=bits_site / 1e6,
                gbit_per_day=bits_day / 1e9, sites_per_day_data=bits_day / bits_site,
                t_target_s=t_target, orbit_h=T / 3600.0, cropped=crop)


def capacity(h2_km, img, loc_edge_km, Ti_years, a):
    """Returns (capacity in sites over the imaging phase, details dict)."""
    d = derive(h2_km, img, loc_edge_km, Ti_years, a)
    return d['capacity'], d
