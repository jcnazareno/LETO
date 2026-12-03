"""Orbit geometry, manoeuvres, localisation, imager checks and crater-imaging access.

Formulas are those of the orbit trade explorer v2 (legacy/orbit_trade_explorer_v2.html, walkthrough §§1-7),
ported from JavaScript. The access simulation (walkthrough §5) is vectorised but follows the same rules:
2 deg cells, two crossings per row per orbit, steering reach, Sun-elevation window, first visit counted.
"""
import math

import numpy as np

from .. import cache

R_MOON = 1737.4            # km
MU = 4902.8                # km3/s2
SID_D = 27.3217            # d
YEAR_D = 365.25
OBLIQ = math.radians(1.54)
G0 = 9.80665
PIX_M, NX, NY = 4.86e-6, 1280, 720            # IMX636
LOC_K95 = 2.448                               # sqrt(chi2_2(0.95))


def orbit(h):
    r = R_MOON + h
    T = 2 * math.pi * math.sqrt(r**3 / MU)
    v = math.sqrt(MU / r)
    return dict(r=r, T=T, v=v, vg=v * R_MOON / r)


def capture_dv(h, v_inf):
    r = R_MOON + h
    return (math.sqrt(v_inf**2 + 2 * MU / r) - math.sqrt(MU / r)) * 1000.0


def hohmann_dv(h_a, h_b):
    ra, rb = R_MOON + h_a, R_MOON + h_b
    a = (ra + rb) / 2
    dv1 = abs(math.sqrt(MU / ra) - math.sqrt(MU * (2 / ra - 1 / a)))
    dv2 = abs(math.sqrt(MU / rb) - math.sqrt(MU * (2 / rb - 1 / a)))
    return (dv1 + dv2) * 1000.0


def slant_range(h, emission_rad):
    """Range from altitude h to a surface point seen at emission angle e (angle from the local vertical)."""
    r = R_MOON + h
    return -R_MOON * math.cos(emission_rad) + math.sqrt(r**2 - (R_MOON * math.sin(emission_rad))**2)


def slant_range_np(h, e):
    r = R_MOON + h
    return -R_MOON * np.cos(e) + np.sqrt(r**2 - (R_MOON * np.sin(e))**2)


def emission_from_range(h, d):
    """Inverse of slant_range: emission angle of a point at range d from altitude h (law of cosines)."""
    r = R_MOON + h
    cos_e = (r**2 - R_MOON**2 - d**2) / (2 * R_MOON * d)
    return np.arccos(np.clip(cos_e, -1, 1))


def ifov_event(focal_mm):
    return PIX_M / (focal_mm * 1e-3)


def localisation(h, focal_mm, centroid_px, attitude_urad, orbit_m, emission_deg=65.0):
    """95 % error-ellipse semi-major axis [km] at nadir and at the edge (OTE §3.2, S8 allocations)."""
    sig = math.hypot(centroid_px * ifov_event(focal_mm), attitude_urad * 1e-6)
    so = orbit_m / 1000.0

    def at(e):
        rho = slant_range(h, e)
        cross = math.hypot(sig * rho, so)
        radial = math.hypot(sig * rho / math.cos(e), so)
        return LOC_K95 * max(cross, radial)
    return dict(nadir_km=at(0.0), edge_km=at(math.radians(emission_deg)), sigma_ang_urad=sig * 1e6)


def r95_of_range(h, focal_mm, centroid_px, attitude_urad, orbit_m, d):
    """95 % semi-major axis at range d (array), used for the unrelated-crater (association) term."""
    sig = np.hypot(np.asarray(centroid_px) * ifov_event(focal_mm), attitude_urad * 1e-6)   # centroid may be per flash
    e = emission_from_range(h, d)
    radial = np.hypot(sig * d / np.cos(e), orbit_m / 1000.0)
    return LOC_K95 * radial


def pixel_speed(h, focal_mm):
    """Ground-track drift in event-camera pixels per second at nadir (OTE §3.5)."""
    o = orbit(h)
    return o['vg'] / (ifov_event(focal_mm) * h)


# ---------------------------------------------------------------- crater imager
RADIOMETRY = dict(refl=0.12, tau_qe=0.4, eband=185.0, lam=550e-9, smear_px=0.5)   # OTE §4.7 (S8 radiometry)


def steered_gsd(h2, ifov, off_nadir_deg):
    """Pixel scale at the steering limit on a spherical Moon: (radial, cross) in m. Radial is the worse axis:
    slant range / cos(incidence). sin(incidence) = (R + h2)/R sin(off-nadir)."""
    th = math.radians(off_nadir_deg)
    if th <= 0:
        g = ifov * h2 * 1000.0
        return g, g
    r = R_MOON + h2
    inc = math.asin(min(1.0, r / R_MOON * math.sin(th)))
    lam = inc - th
    rho = R_MOON * math.sin(lam) / math.sin(th)                # km
    return ifov * rho * 1000.0 / math.cos(inc), ifov * rho * 1000.0


def imager_checks(h2, ifov_urad, aperture_mm, nx, ny, sun_min_deg, loc_edge_km, wavelength_nm, off_nadir_deg=0.0,
                  rad=None):
    """Nadir GSD, GSD at the steering limit, exposure limited by 0.5 px smear, SNR at the lowest Sun, Airy/GSD and
    frame fit (OTE §4)."""
    ifov = ifov_urad * 1e-6
    gsd = ifov * h2 * 1000.0                                   # m, nadir
    gsd_r, gsd_c = steered_gsd(h2, ifov, off_nadir_deg)
    vg = orbit(h2)['vg'] * 1000.0
    rad = rad or RADIOMETRY
    t_exp = rad['smear_px'] * gsd / vg
    L = rad['refl'] * rad['eband'] * max(0.0, math.sin(math.radians(sun_min_deg))) / math.pi
    A = math.pi * (aperture_mm / 2000.0)**2
    ne = L * A * ifov**2 * t_exp * rad['lam'] / (6.62607015e-34 * 2.99792458e8) * rad['tau_qe']
    airy = 1.22 * wavelength_nm * 1e-9 * h2 * 1000.0 / (aperture_mm / 1000.0)
    frame_km = min(nx, ny) * ifov * h2
    return dict(gsd_m=gsd, gsd_steer_radial_m=gsd_r, gsd_steer_cross_m=gsd_c, t_exp_s=t_exp, snr=math.sqrt(ne) if ne > 0 else 0.0, airy_ratio=airy / gsd,
                frame_km=frame_km, frame_margin=frame_km / (2 * loc_edge_km))


# ---------------------------------------------------------------- imaging access (OTE §5)
ACCESS_VERSION = 'ote-v2-port-1'


def _access(h2, off_nadir_deg, sun_min_deg, sun_max_deg, days, beta0_deg=0.0):
    r = R_MOON + h2
    Td = orbit(h2)['T'] / 86400.0
    th = math.radians(off_nadir_deg)
    s = (r / R_MOON) * math.sin(th)
    eta = th if s < 1 else math.asin(R_MOON / r)
    reach = (math.asin(min(s, 1.0)) - eta) if th > 0 else 0.0
    nlat, nlon, cell = 90, 180, math.radians(2)
    latc = -math.pi / 2 + (np.arange(nlat) + 0.5) * cell
    lonc = -math.pi + (np.arange(nlon) + 0.5) * cell
    wM, wS = 2 * math.pi / SID_D, 2 * math.pi / YEAR_D
    smin, smax = math.sin(math.radians(sun_min_deg)), math.sin(math.radians(sun_max_deg))
    nK = int(math.ceil(days / Td))
    k = np.arange(nK)[:, None]
    first = np.full((nlat, nlon), np.inf)
    if reach <= 0 or sun_max_deg <= sun_min_deg:
        return np.zeros(nlat), latc
    Om = math.radians(beta0_deg)
    for i, phi in enumerate(latc):
        hw = min(math.pi, reach / math.cos(phi)) if math.cos(phi) > 1e-9 else math.pi
        for p in (0, 1):
            u = phi if p == 0 else math.pi - phi
            if u < 0:
                u += 2 * math.pi
            t = (k + u / (2 * math.pi)) * Td                              # (nK,1)
            ok_t = t <= days
            lon_tr = (Om if p == 0 else Om + math.pi) - wM * t
            lon_s = (wS - wM) * t
            dec = OBLIQ * np.sin(wS * t)
            se = math.sin(phi) * np.sin(dec) + math.cos(phi) * np.cos(dec) * np.cos(lonc[None, :] - lon_s)
            dl = np.abs((lonc[None, :] - lon_tr + math.pi) % (2 * math.pi) - math.pi)
            hit = ok_t & (dl <= hw + 1e-12) & (se >= smin) & (se <= smax)
            tt = np.where(hit, t, np.inf).min(0)
            first[i] = np.minimum(first[i], tt)
    row = np.isfinite(first).mean(1)
    return row, latc


def access_profile(h2, off_nadir_deg, sun_min_deg, sun_max_deg, years):
    """Share of sites reachable in sunlight at least once during the imaging phase, by |latitude|.
    Returns (abs_lat_deg[45], share[45], cache_hit). The result is symmetric N/S (averaged)."""
    inputs = dict(h2=round(h2, 1), off=round(off_nadir_deg, 2), smin=round(sun_min_deg, 2), smax=round(sun_max_deg, 2),
                  days=round(years * YEAR_D, 3))

    def run():
        row, latc = _access(inputs['h2'], inputs['off'], inputs['smin'], inputs['smax'], inputs['days'])
        n = len(row) // 2
        sym = (row[n:] + row[:n][::-1]) / 2
        return dict(abs_lat_deg=[float(x) for x in np.degrees(latc[n:])], share=[float(x) for x in sym])
    out, hit = cache.cached('access', ACCESS_VERSION, inputs, run)
    return np.array(out['abs_lat_deg']), np.array(out['share']), hit
