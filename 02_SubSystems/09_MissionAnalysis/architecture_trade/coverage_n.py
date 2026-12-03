"""Dark-surface coverage for one or several watcher spacecraft (architecture trade, Dec 2026).

Re-implementation of the S1 coverage model (Payload simulation_explorer/simulation.md, section 2)
extended to N spacecraft. The original coverage.py is not in the repository, so the model is
rebuilt from the documented method and validated against data/flash_crater_models/coverage.json.

Model (as S1):
  * circular polar orbits, fixed in inertial space; the Moon rotates once per sidereal day;
  * Sun circles the Moon once per year with latitude +-1.54 deg;
  * surface grid: 24 x 48 equal-area points (averages) + probe rings at +-72..89.9 deg and both poles;
  * rectangular mosaic of nadir-pointed identical heads, 5 % overlap;
  * a point is watched when it is inside a head field, emission angle <= 65 deg, the Sun is below its
    horizon, and the Sun is > 40 deg from that head's boresight or hidden behind the Moon;
  * time step min(600 s, period/60) over 365.25 days.
Extension: several spacecraft; a point counts once per time step if ANY spacecraft watches it
(union, no double counting). Spacecraft are placed by RAAN and argument-of-latitude offsets.
"""
import json
import math
import sys
from pathlib import Path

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


def grid():
    nlat, nlon = 24, 48
    s = -1 + (np.arange(nlat) + 0.5) * 2 / nlat
    lat = np.arcsin(s)
    lon = (np.arange(nlon) + 0.5) * 2 * np.pi / nlon
    LA, LO = np.meshgrid(lat, lon, indexing='ij')
    ea = np.c_[LA.ravel(), LO.ravel()]
    rings = []
    for la in (72, 75, 80, 85, 88, 89.9):
        for sg in (1, -1):
            for k in range(12):
                rings.append((sg * math.radians(la), k * 2 * np.pi / 12))
    rings += [(np.pi / 2, 0.0), (-np.pi / 2, 0.0)]
    pts = np.vstack([ea, np.array(rings)])
    return pts, len(ea)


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


def coverage(alt_km, focal_mm, cols, rows, sats, days=365.25, dt=None, chunk=1500, rot90=False):
    """sats: list of (raan_deg, u0_deg). Returns exposure hours per year per point."""
    a = R + alt_km
    n = math.sqrt(MU / a**3)
    period = 2 * math.pi / n
    dt = dt or min(600.0, period / 60)
    nt = int(round(days * 86400 / dt))
    pts, nea = grid()
    P0 = unit(pts[:, 0], pts[:, 1]) * R                         # body-fixed, km
    fx, fy = head_fov(focal_mm)
    if rot90:                                                    # long side of each head cross-track
        fx, fy, cols, rows = fy, fx, rows, cols
    heads = head_axes(cols, rows, fx, fy)
    tx, ty = math.tan(fx / 2), math.tan(fy / 2)
    hours = np.zeros(len(pts))
    w = SID
    for t0 in range(0, nt, chunk):
        t = (np.arange(t0, min(nt, t0 + chunk)) * dt)[:, None]  # (T,1)
        th = (2 * np.pi * t / w)[:, 0]
        c, s = np.cos(th), np.sin(th)
        # body -> inertial rotation about z
        Px = c[:, None] * P0[None, :, 0] - s[:, None] * P0[None, :, 1]
        Py = s[:, None] * P0[None, :, 0] + c[:, None] * P0[None, :, 1]
        Pz = np.broadcast_to(P0[None, :, 2], Px.shape)
        P = np.stack([Px, Py, Pz], -1)                           # (T,Np,3)
        rhat = P / R
        lam = 2 * np.pi * t[:, 0] / YEAR
        dec = SUN_LAT * np.sin(lam)
        sun = np.stack([np.cos(dec) * np.cos(lam), np.cos(dec) * np.sin(lam), np.sin(dec)], -1)  # (T,3)
        night = (rhat * sun[:, None, :]).sum(-1) < 0
        seen = np.zeros(P.shape[:2], bool)
        for raan, u0 in sats:
            O = math.radians(raan)
            u = n * t[:, 0] + math.radians(u0)
            # polar orbit: node vector N, in-plane normal-to-node vector Z
            Nv = np.array([math.cos(O), math.sin(O), 0.0])
            Zv = np.array([0.0, 0.0, 1.0])
            r_hat = np.cos(u)[:, None] * Nv + np.sin(u)[:, None] * Zv
            v_hat = -np.sin(u)[:, None] * Nv + np.cos(u)[:, None] * Zv
            S = a * r_hat                                         # (T,3)
            zb = -r_hat                                           # nadir
            xb = v_hat                                            # along-track
            yb = np.cross(zb, xb)                                 # cross-track
            V = P - S[:, None, :]
            dist = np.linalg.norm(V, axis=-1)
            d = V / dist[..., None]
            cos_e = -(rhat * d).sum(-1)
            ok = night & (cos_e >= math.cos(EMIS_MAX))
            # Sun hidden behind the Moon as seen from the spacecraft
            ss = (S * sun).sum(-1)
            perp = np.linalg.norm(S - ss[:, None] * sun, axis=-1)
            hidden = (ss < 0) & (perp < R)
            dx, dy, dz = (d * xb[:, None]).sum(-1), (d * yb[:, None]).sum(-1), (d * zb[:, None]).sum(-1)
            sx, sy, sz = (sun * xb).sum(-1), (sun * yb).sum(-1), (sun * zb).sum(-1)
            inf = np.zeros_like(ok)
            for ax, ay in heads:
                # head frame: rotate nadir by ax about yb (towards xb), then by ay about the new x axis
                ca, sa, cb, sb = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay)
                # boresight and head axes expressed in (xb,yb,zb)
                bx = np.array([sa * cb, sb, ca * cb])
                hx = np.array([ca, 0.0, -sa])
                hy = np.cross(bx, hx)
                db = dx * bx[0] + dy * bx[1] + dz * bx[2]
                dhx = dx * hx[0] + dy * hx[1] + dz * hx[2]
                dhy = dx * hy[0] + dy * hy[1] + dz * hy[2]
                fov = (db > 0) & (np.abs(dhx) <= tx * db) & (np.abs(dhy) <= ty * db)
                cs = sx * bx[0] + sy * bx[1] + sz * bx[2]
                sun_ok = (cs < math.cos(SUN_EXCL)) | hidden
                inf |= fov & sun_ok[:, None]
            seen |= ok & inf
        hours += seen.sum(0) * dt / 3600.0
    hours *= 365.25 / days
    return pts, nea, hours, dt


def summarize(pts, nea, hours, extra=None):
    lat = np.degrees(pts[:, 0])
    ea = hours[:nea]
    bands = {}
    for lo in range(-90, 90, 30):
        m = (lat[:nea] >= lo) & (lat[:nea] < lo + 30)
        bands[f'{lo}..{lo + 30}'] = float(ea[m].min())
    bands10 = {}
    for lo in range(-90, 90, 10):
        m = (lat >= lo) & (lat <= lo + 10) if lo + 10 == 90 else (lat >= lo) & (lat < lo + 10)
        bands10[f'{lo}..{lo + 10}'] = float(hours[m].min())
    out = dict(phi_geometric=float(ea.mean() / YEAR_H), median_h_per_yr=float(np.median(ea)),
               min_h_per_yr=float(ea.min()), mean_h_per_yr=float(ea.mean()),
               polar_probe_min_h_per_yr=float(hours[nea:].min()), lat_band_min_h_per_yr=bands,
               band10_min_h_per_yr=bands10, worst_10deg_band_h_per_yr=float(min(bands10.values())))
    if extra:
        out.update(extra)
    return out


if __name__ == '__main__':
    # quick check: python coverage_n.py 3000 16 2 3
    alt, f, c, r = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    days = float(sys.argv[5]) if len(sys.argv) > 5 else 365.25
    p, nea, h, dt = coverage(alt, f, c, r, [(0.0, 0.0)], days=days)
    print(json.dumps(summarize(p, nea, h), indent=1))
