"""MO-002 as a fitted rate model (2 Dec 2026, option 2 of the band review).

Instead of counting flashes per 10-degree band, all detected flashes are fitted with one smooth model of the
impact rate over the surface:

    ln rate(lat, lon) = c0 + c1 sin(lat) + c2 P2(sin(lat)) + b cos(gamma)

  c1  north-south asymmetry (a null test: no physical reason to expect one),
  c2  pole-to-equator contrast: ln(rate at the poles / rate at the equator) = 1.5 c2,
  b   apex-antapex term, gamma = angular distance from the apex of the Moon's orbital motion (0 N, 90 W):
      ln(rate at apex / rate at antapex) = 2 b.
The robustness variant adds c4 P4(sin(lat)) (a less smooth latitude profile).

Precision follows from the Poisson Fisher information on the exposure map from coverage_n.py (the same
area-weighted grid as bands.py): F = N_det * sum_k s_k g_k g_k^T, with s_k the cell's share of all detected
flashes (exposure x area, isotropic rate) and g_k the gradient of ln rate. The detection efficiency is treated as
known and uniform (see caveats in the report). Same-plane watchers multiply the exposure map by N, so the
shape and therefore the per-flash precision is the same for 1-4 watchers; only N_det changes.

Run: python ratemodel.py   (writes data/rate_model.json; a few minutes)
"""
import json
from pathlib import Path

import numpy as np

import coverage_n as C
import bands as B

HERE = Path(__file__).resolve().parent
APEX_LON = 270.0


def exposure_map(alt, f, c, r):
    C.grid = B.band_grid
    p, nea, h, dt = C.coverage(alt, f, c, r, [(0.0, 0.0)])
    lat = p[:, 0]; lon = p[:, 1]
    lo_edge = np.floor(np.clip(np.degrees(lat), -89.999, 89.999) / 10) * 10
    w = (np.sin(np.radians(lo_edge + 10)) - np.sin(np.radians(lo_edge))) / 288.0
    s = h * w
    return lat, lon, s / s.sum(), w / w.sum()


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


def lead_trail_hemisphere(lat, lon, s):
    """Counting-only sigma of ln(leading/trailing hemisphere) for one flash (for comparison with ground data)."""
    lead = np.cos(lon - np.radians(APEX_LON)) > 0
    fl = s[lead].sum()
    return float(np.sqrt(1 / fl + 1 / (1 - fl)))


if __name__ == '__main__':
    out = {}
    for name, args in (('6x16mm', (3000, 16, 2, 3)), ('15x25mm', (3000, 25, 3, 5))):
        lat, lon, s, w = exposure_map(*args)
        out[name] = dict(smooth=per_flash_sigmas(lat, lon, s), smooth_p4=per_flash_sigmas(lat, lon, s, p4=True),
                         lead_trail_hemisphere=lead_trail_hemisphere(lat, lon, s),
                         uniform_exposure_reference=per_flash_sigmas(lat, lon, w))
        print(name, out[name], flush=True)
    (HERE / 'data' / 'rate_model.json').write_text(json.dumps(out, indent=1))
