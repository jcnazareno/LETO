"""S1 coverage geometry and MO-002 Fisher information from the architecture trade."""
import math

import numpy as np

R = 1737.4                       # km
MU = 4902.800                    # km3/s2
SID = 27.321661 * 86400.0        # s
YEAR = 365.25 * 86400.0          # s
YEAR_H = 8766.0
PIX, NX, NY = 4.86e-6, 1280, 720  # IMX636
EMIS_MAX = math.radians(65.0)
SUN_EXCL = math.radians(40.0)
SUN_LAT = math.radians(1.54)
OVERLAP = 0.05
APEX_LON = 270.0


def unit(lat, lon):
    return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], -1)


def head_fov(focal_mm):
    f = focal_mm * 1e-3
    return 2 * math.atan(NX * PIX / (2 * f)), 2 * math.atan(NY * PIX / (2 * f))


def head_axes(cols, rows, fx, fy):
    """Boresight offsets (angle about the cross-track axis, angle about the along-track axis)."""
    out = []
    for i in range(cols):
        for j in range(rows):
            ax = (i - (cols - 1) / 2) * fx * (1 - OVERLAP)
            ay = (j - (rows - 1) / 2) * fy * (1 - OVERLAP)
            out.append((ax, ay))
    return out


def band_grid():
    pts = []
    for lo in range(-90, 90, 10):
        s0, s1 = np.sin(np.radians(lo)), np.sin(np.radians(lo + 10))
        s = s0 + (np.arange(6) + 0.5) * (s1 - s0) / 6
        for la in np.arcsin(s):
            for k in range(48):
                pts.append((la, (k + 0.5) * 2 * np.pi / 48))
    pts = np.array(pts)
    return pts, len(pts)


def design(lat, lon, p4=False):
    x = np.sin(lat)
    cg = np.cos(lat) * np.cos(lon - np.radians(APEX_LON))
    cols = [np.ones_like(x), x, 0.5 * (3 * x**2 - 1), cg]
    if p4:
        cols.append((35 * x**4 - 30 * x**2 + 3) / 8)
    return np.stack(cols, 1)


def per_flash_sigmas(lat, lon, s, p4=False):
    """sigma of each contrast for ONE detected flash; divide by sqrt(N_det)."""
    G = design(lat, lon, p4)
    F = (G * s[:, None]).T @ G
    cov = np.linalg.inv(F)
    sd = np.sqrt(np.diag(cov))
    out = dict(pole_equator=1.5 * sd[2], apex_antapex=2 * sd[3], north_south=2 * sd[1], mean_rate=sd[0])
    if p4:
        # pole/equator with P4: P2(1)-P2(0) = 1.5, P4(1)-P4(0) = 1 - 3/8 = 0.625
        v = np.array([0, 0, 1.5, 0, 0.625])
        out['pole_equator'] = float(np.sqrt(v @ cov @ v))
    return {k: float(v) for k, v in out.items()}
