"""Exposure share of each 10-degree latitude band (both hemispheres separately), for the MO-002 review.

Uses coverage_n.coverage with a band-resolved equal-area grid: 6 latitude rows per 10-degree band (equal area
within the band) x 48 longitudes, so the polar caps are sampled as densely (per area) as the equator.
Writes data/band_exposure.json: for each mosaic, the share of total (area x watched time) in each band, and
the share in the leading and trailing hemispheres (centred on 90 W and 90 E selenographic longitude).
"""
import json
from pathlib import Path

import numpy as np

import coverage_n as C

HERE = Path(__file__).resolve().parent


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


def run(alt, f, c, r):
    C.grid = band_grid
    p, nea, h, dt = C.coverage(alt, f, c, r, [(0.0, 0.0)])
    lat = np.degrees(p[:, 0]); lon = np.degrees(p[:, 1]) % 360
    # every band has the same number of points, so weight each point by its band's area
    lo_edge = np.floor(np.clip(lat, -89.999, 89.999) / 10) * 10
    w = (np.sin(np.radians(lo_edge + 10)) - np.sin(np.radians(lo_edge))) / 288.0
    h = h * w
    tot = h.sum()
    bands = {}
    for lo in range(-90, 90, 10):
        m = (lat >= lo) & (lat < lo + 10)
        bands[f'{lo}..{lo + 10}'] = float(h[m].sum() / tot)
    # leading hemisphere is centred on the apex of motion at 90 W (270 E); trailing on 90 E
    lead = ((lon > 180) & (lon <= 360))
    return dict(bands=bands, leading=float(h[lead].sum() / tot), trailing=float(h[~lead].sum() / tot))


if __name__ == '__main__':
    out = {'6x16mm': run(3000, 16, 2, 3), '15x25mm': run(3000, 25, 3, 5)}
    (HERE / 'data' / 'band_exposure.json').write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        print(k, {b: round(x, 4) for b, x in v['bands'].items()}, round(v['leading'], 3), round(v['trailing'], 3))
