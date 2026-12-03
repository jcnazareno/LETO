"""Watched share, exposure map and range distribution for one watcher.

The geometry is the S1 re-implementation of the architecture trade (architecture_trade/coverage_n.py): same
orbit, Sun, mosaic, emission-angle limit, night condition and Sun exclusion; its helper functions and constants
are imported. One thing is added in the time loop: for every watched point and time step the range from the
spacecraft is recorded, so that
  * the yield model gets this design's distribution of flash ranges (instead of the 3000 km sample of S14), and
  * the MO-002 rate-model precision is computed from this design's own exposure map (ratemodel.py's Fisher
    information, per_flash_sigmas(), imported unchanged).
The surface grid is bands.py's area-weighted band grid (6 x 48 points per 10 deg band, 5184 points), which is the
grid ratemodel.py uses. Two fidelities: 'screen' (time step 3600 s) and 'full' (coverage_n's own step).
The watched share is scaled to the S1 value of the baseline exactly as the trade does (phi x 0.0639 / phi_base).
"""
import math

import numpy as np

from .. import cache, paths  # noqa: F401  (paths puts the trade folders on sys.path)

import coverage_n as C          # noqa: E402  architecture_trade/coverage_n.py
import bands as B               # noqa: E402
import ratemodel as RM          # noqa: E402

VERSION = 'coverage_n+ranges-2'
DT = {'screen': 3600.0, 'full': None}
PHI_S1 = 0.0639
BASE = dict(h1=3000.0, focal=16.0, cols=2, rows=3, orient='along-track')
RBINS = 48


def run_coverage(alt_km, focal_mm, cols, rows, rot90=False, dt=None, days=365.25, chunk=400):
    a = C.R + alt_km
    n = math.sqrt(C.MU / a**3)
    period = 2 * math.pi / n
    dt = dt or min(600.0, period / 60)
    nt = int(round(days * 86400 / dt))
    pts, _ = B.band_grid()
    lat_e = np.floor(np.clip(np.degrees(pts[:, 0]), -89.999, 89.999) / 10) * 10
    area = (np.sin(np.radians(lat_e + 10)) - np.sin(np.radians(lat_e))) / 288.0
    area = area / area.sum()
    P0 = C.unit(pts[:, 0], pts[:, 1]) * C.R
    fx, fy = C.head_fov(focal_mm)
    if rot90:
        fx, fy, cols, rows = fy, fx, rows, cols
    heads = C.head_axes(cols, rows, fx, fy)
    tx, ty = math.tan(fx / 2), math.tan(fy / 2)
    hours = np.zeros(len(pts))
    rmax = math.sqrt(a**2 - C.R**2)
    redges = np.linspace(alt_km, rmax, RBINS + 1)
    rhist = np.zeros(RBINS)
    Nv = np.array([1.0, 0.0, 0.0]); Zv = np.array([0.0, 0.0, 1.0])
    for t0 in range(0, nt, chunk):
        t = (np.arange(t0, min(nt, t0 + chunk)) * dt)[:, None]
        th = (2 * np.pi * t / C.SID)[:, 0]
        c, s = np.cos(th), np.sin(th)
        Px = c[:, None] * P0[None, :, 0] - s[:, None] * P0[None, :, 1]
        Py = s[:, None] * P0[None, :, 0] + c[:, None] * P0[None, :, 1]
        Pz = np.broadcast_to(P0[None, :, 2], Px.shape)
        P = np.stack([Px, Py, Pz], -1)
        rhat = P / C.R
        lam = 2 * np.pi * t[:, 0] / C.YEAR
        dec = C.SUN_LAT * np.sin(lam)
        sun = np.stack([np.cos(dec) * np.cos(lam), np.cos(dec) * np.sin(lam), np.sin(dec)], -1)
        night = (rhat * sun[:, None, :]).sum(-1) < 0
        u = n * t[:, 0]
        r_hat = np.cos(u)[:, None] * Nv + np.sin(u)[:, None] * Zv
        v_hat = -np.sin(u)[:, None] * Nv + np.cos(u)[:, None] * Zv
        S = a * r_hat
        zb, xb = -r_hat, v_hat
        yb = np.cross(zb, xb)
        V = P - S[:, None, :]
        dist = np.linalg.norm(V, axis=-1)
        d = V / dist[..., None]
        cos_e = -(rhat * d).sum(-1)
        ok = night & (cos_e >= math.cos(C.EMIS_MAX))
        ss = (S * sun).sum(-1)
        perp = np.linalg.norm(S - ss[:, None] * sun, axis=-1)
        hidden = (ss < 0) & (perp < C.R)
        ti, pi = np.nonzero(ok)                    # only night points inside the emission limit can be watched
        if len(ti) == 0:
            continue
        dd = d[ti, pi]
        dx = (dd * xb[ti]).sum(-1); dy = (dd * yb[ti]).sum(-1); dz = (dd * zb[ti]).sum(-1)
        sx, sy, sz = (sun * xb).sum(-1), (sun * yb).sum(-1), (sun * zb).sum(-1)
        inf = np.zeros(len(ti), bool)
        for ax, ay in heads:
            ca, sa, cb, sb = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay)
            bx = np.array([sa * cb, sb, ca * cb])
            hx = np.array([ca, 0.0, -sa])
            hy = np.cross(bx, hx)
            db = dx * bx[0] + dy * bx[1] + dz * bx[2]
            dhx = dx * hx[0] + dy * hx[1] + dz * hx[2]
            dhy = dx * hy[0] + dy * hy[1] + dz * hy[2]
            fov = (db > 0) & (np.abs(dhx) <= tx * db) & (np.abs(dhy) <= ty * db)
            cs = sx * bx[0] + sy * bx[1] + sz * bx[2]
            sun_ok = (cs < math.cos(C.SUN_EXCL)) | hidden
            inf |= fov & sun_ok[ti]
        tw, pw = ti[inf], pi[inf]
        np.add.at(hours, pw, dt / 3600.0)
        rhist += np.histogram(dist[tw, pw], bins=redges, weights=area[pw])[0]
    hours *= 365.25 / days
    return pts, area, hours, redges, rhist, dt


def _run(inp):
    pts, area, hours, redges, rhist, dt = run_coverage(inp['h1'], inp['focal'], inp['cols'], inp['rows'], inp['rot90'],
                                                       DT[inp['fidelity']])
    lat = pts[:, 0]
    phi = float((hours * area).sum() / C.YEAR_H)
    s = hours * area
    inf = dict(pole_equator=float('inf'), apex_antapex=float('inf'))
    sig, sig4 = inf, inf
    if s.sum() > 0:
        try:
            sig = RM.per_flash_sigmas(lat, pts[:, 1], s / s.sum())
            sig4 = RM.per_flash_sigmas(lat, pts[:, 1], s / s.sum(), p4=True)
        except np.linalg.LinAlgError:
            pass
    latd = np.degrees(lat)
    bands = {}
    for lo in range(-90, 90, 10):
        m = (latd >= lo) & ((latd < lo + 10) if lo + 10 < 90 else (latd <= 90))
        bands[f'{lo}..{lo + 10}'] = float(hours[m].min())
    return dict(phi_geometric=phi, band10_min_h_per_yr=bands, worst_band_h_per_yr=float(min(bands.values())),
                range_edges_km=[float(x) for x in redges], range_weights=[float(x) for x in rhist],
                sigma_pole_equator=float(sig4['pole_equator']), sigma_apex_antapex=float(sig['apex_antapex']),
                dt_s=float(dt))


def inputs_of(h1, focal, cols, rows, orient, fidelity):
    return dict(h1=round(float(h1), 1), focal=round(float(focal), 2), cols=int(cols), rows=int(rows),
                rot90=(orient == 'cross-track'), fidelity=fidelity)


def raw(h1, focal, cols, rows, orient='along-track', fidelity='screen'):
    inp = inputs_of(h1, focal, cols, rows, orient, fidelity)
    return cache.cached('coverage', VERSION, inp, lambda: _run(inp))


def watched_share(h1, focal, cols, rows, orient='along-track', fidelity='screen'):
    out, hit = raw(h1, focal, cols, rows, orient, fidelity)
    base, _ = raw(BASE['h1'], BASE['focal'], BASE['cols'], BASE['rows'], BASE['orient'], fidelity)
    k = PHI_S1 / base['phi_geometric']
    hk = 306.1 / base['worst_band_h_per_yr'] if base['worst_band_h_per_yr'] > 0 else 1.0
    return dict(out, phi=out['phi_geometric'] * k, s1_scale=k, band_h_scaled=out['worst_band_h_per_yr'] * hk), hit


def range_sampler(cov):
    """Quantile function of the exposure-weighted range distribution of this design."""
    e = np.array(cov['range_edges_km'])
    w = np.array(cov['range_weights'])
    cdf = np.concatenate([[0.0], np.cumsum(w)])
    if cdf[-1] <= 0:
        return None
    cdf /= cdf[-1]
    return lambda q: np.interp(q, cdf, e)
