"""Watch-orbit station keeping vs altitude for a circular polar lunar orbit (numerical propagation study).

Replaces the flat "30 m/s per year" watch-orbit keeping allocation with a value per watch altitude h1.

Force model (Moon-centred, lunar-equatorial inertial frame Q: z = lunar spin axis, x = node line of the
Earth-Moon orbit plane on the lunar equator):
  * lunar point mass, GM 4902.800 km3/s2, R 1737.4 km;
  * lunar zonals J2 = 2.0330e-4 and J3 = 8.476e-6 (unnormalised, LP165P / GRAIL low degree);
  * lunar sectoral C22 = 2.24e-5 (unnormalised) in a body frame that rotates synchronously (sidereal month)
    with its long axis pointing at the mean Earth direction;
  * Earth third body, GM 398600.4418, full (non-expanded) direct + indirect term, on a circular orbit of radius
    384400 km with n = sqrt((GM_E + GM_M)/D^3) (27.28 d); the Earth-Moon orbit plane is inclined 6.68 deg to the
    lunar equator (lunar pole fixed in inertial space over the run: the 18.6-yr nodal precession, ~20-40 deg over
    1-2 yr, is neglected);
  * Sun third body as a quadrupole tidal term, GM 1.32712440018e11, 1 AU, circular, 365.25 d, in the ecliptic
    inclined 1.54 deg to the lunar equator (Cassini state). Its tidal strength is (n_sun/n_earth)^2 ~ 0.56 % of
    the Earth's, so it is included for completeness only.
  Not modelled: degree >= 3 tesserals (C31 is large), degree >= 4 and mascons (they dominate below ~300 km and
  are covered by the existing low-orbit law), the Earth's orbital eccentricity (0.055) and the Moon's physical
  librations, solar radiation pressure (~1e-10 km/s2 for 100 kg/m2 class spacecraft, negligible here).

Policy ("e-reset deadband"): every orbital period the orbit-averaged (mean) eccentricity vector and semi-major
axis are computed from 24 osculating samples. If |e_mean| exceeds e_trig = min(e_max, 0.5 h1/a0) (the second term
keeps the mean periapsis above h1/2 at low altitude), a correction removes the mean e vector and restores the mean
semi-major axis to a0. Cost per correction dv = v0/2 * |e_mean| + v0/2 * |a_mean - a0|/a0 (two tangential burns
half an orbit apart; the a term is added linearly, which is conservative). The orbit plane is not controlled
(polar inclination is left free; its drift is reported).
The uncontrolled orbit is propagated separately to report impact (r < R) or escape (r > 60 000 km).

Run: python validation/keeping_study.py [--quick | --plot]   -> validation/data/keeping.json, validation/keeping.png
Controlled runs last 1 yr (h < 750 km), 2 yr (750-1000 km) or 5 yr (>= 1500 km); uncontrolled runs the same.
Runtime about 15-20 min wall on 4 workers (about 1 h CPU).
"""
import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
OUT = HERE / 'data' / 'keeping.json'
FIG = HERE / 'keeping.png'

MU = 4902.800
R = 1737.4
J2, J3 = 2.0330e-4, 8.476e-6
C22 = 2.24e-5
MU_E = 398600.4418
D_E = 384400.0
N_E = math.sqrt((MU_E + MU) / D_E**3)
EPS_E = math.radians(6.68)
MU_S = 1.32712440018e11
AU = 1.495978707e8
N_S = 2 * math.pi / (365.25 * 86400)
EPS_S = math.radians(1.54)
YEAR = 365.25 * 86400
R_ESC = 60000.0

ALTS = [100, 200, 300, 500, 750, 1000, 1500, 2000, 3000, 4000, 5000, 7000, 10000, 15000, 20000, 25000, 30000]
NODES = [0.0, 45.0, 90.0, 135.0]       # initial RAAN in Q, from the Earth-orbit node line (polar: mod 180)
EMAX = [0.02, 0.05, 0.1]
DURS = [0.5, 1.0, 2.0, 3.0, 4.0, 5.0]   # mission-average rates are also reported for these durations
N_SAMP = 24


def accel(t, r):
    """r: (N,3) km in frame Q -> (N,3) km/s2."""
    x, y, z = r[:, 0], r[:, 1], r[:, 2]
    rn2 = x * x + y * y + z * z
    rn = np.sqrt(rn2)
    rhat = r / rn[:, None]
    u = z / rn
    a = -MU * r / (rn2 * rn)[:, None]
    # zonals: grad of -mu J_n R^n r^-(n+1) P_n(u)
    for Jn, n, P, dP in ((J2, 2, 0.5 * (3 * u * u - 1), 3 * u),
                         (J3, 3, 0.5 * (5 * u**3 - 3 * u), 0.5 * (15 * u * u - 3))):
        k = -MU * Jn * R**n / rn**(n + 2)
        a += k[:, None] * ((-(n + 1) * P - u * dP)[:, None] * rhat)
        a[:, 2] += k * dP
    # C22 in the synchronously rotating body frame (x_b toward mean Earth)
    th = N_E * t
    c, s = math.cos(th), math.sin(th)
    xb, yb = c * x + s * y, -s * x + c * y
    q = xb * xb - yb * yb
    k = 3 * MU * R * R * C22
    r5, r7 = rn2 * rn2 * rn, rn2 * rn2 * rn2 * rn
    gx = k * (2 * xb / r5 - 5 * xb * q / r7)
    gy = k * (-2 * yb / r5 - 5 * yb * q / r7)
    gz = k * (-5 * z * q / r7)
    a[:, 0] += c * gx - s * gy
    a[:, 1] += s * gx + c * gy
    a[:, 2] += gz
    # Earth, exact third-body term
    lam = N_E * t
    rE = D_E * np.array([math.cos(lam), math.sin(lam) * math.cos(EPS_E), math.sin(lam) * math.sin(EPS_E)])
    d = rE[None, :] - r
    dn = np.sqrt((d * d).sum(1))
    a += MU_E * (d / (dn**3)[:, None] - rE[None, :] / D_E**3)
    # Sun, quadrupole tide
    ls = N_S * t
    sh = np.array([math.cos(ls), math.sin(ls) * math.cos(EPS_S), math.sin(ls) * math.sin(EPS_S)])
    a += (MU_S / AU**3) * (3 * (r @ sh)[:, None] * sh[None, :] - r)
    return a


def rhs(t, y):
    X = y.reshape(-1, 6)
    return np.hstack([X[:, 3:], accel(t, X[:, :3])]).ravel()


def elements(r, v):
    """Osculating (Moon two-body) a, e vector, h vector for (...,3) arrays."""
    rn = np.linalg.norm(r, axis=-1)
    v2 = (v * v).sum(-1)
    h = np.cross(r, v)
    e = np.cross(v, h) / MU - r / rn[..., None]
    a = 1.0 / (2.0 / rn - v2 / MU)
    return a, e, h


def state_from(a, evec, hhat, rdir):
    """Keplerian state with semi-major axis a, e vector evec, plane normal hhat, at the position direction rdir."""
    e = np.linalg.norm(evec)
    P = evec / e if e > 1e-12 else rdir
    Q = np.cross(hhat, P)
    nu = math.atan2(rdir @ Q, rdir @ P)
    p = a * (1 - e * e)
    rr = p / (1 + e * math.cos(nu))
    pos = rr * (math.cos(nu) * P + math.sin(nu) * Q)
    vel = math.sqrt(MU / p) * (-math.sin(nu) * P + (e + math.cos(nu)) * Q)
    return pos, vel


def initial(h, node_deg, u0=0.0):
    a0 = R + h
    Om = math.radians(node_deg)
    nodev = np.array([math.cos(Om), math.sin(Om), 0.0])
    zhat = np.array([0.0, 0.0, 1.0])                     # i = 90 deg: in-plane perpendicular to node is the pole
    pos = a0 * (math.cos(u0) * nodev + math.sin(u0) * zhat)
    vel = math.sqrt(MU / a0) * (-math.sin(u0) * nodev + math.cos(u0) * zhat)
    return np.hstack([pos, vel])


def ev_impact(t, y):
    X = y.reshape(-1, 6)
    return np.sqrt((X[:, :3]**2).sum(1)).min() - R
ev_impact.terminal = True


def ev_escape(t, y):
    X = y.reshape(-1, 6)
    return R_ESC - np.sqrt((X[:, :3]**2).sum(1)).max()
ev_escape.terminal = True


def run(task):
    """task = (h, kind, years). kind 'ctrl': nodes x e_max members; 'free': nodes, no control."""
    h, kind, years = task
    t0w = time.time()
    a0 = R + h
    v0 = math.sqrt(MU / a0)
    T0 = 2 * math.pi * math.sqrt(a0**3 / MU)
    if kind == 'ctrl':
        members = [(n, em) for n in NODES for em in EMAX]
    else:
        members = [(n, None) for n in NODES]
    M = len(members)
    alive = list(range(M))
    Y = np.array([initial(h, m[0]) for m in members])
    dv = np.zeros(M); ncorr = np.zeros(M, int); fate = [None] * M
    di_max = np.zeros(M); emax_seen = np.zeros(M); hist = [[] for _ in range(M)]; burns = [[] for _ in range(M)]
    h0hat = np.array([np.cross(Y[k, :3], Y[k, 3:]) / np.linalg.norm(np.cross(Y[k, :3], Y[k, 3:])) for k in range(M)])
    t, tend = 0.0, years * YEAR
    tol = dict(rtol=1e-8, atol=1e-6)
    while t < tend - 1 and alive:
        t1 = min(t + T0, tend)
        teval = np.linspace(t, t1, N_SAMP + 1)[1:]
        while True:
            sol = solve_ivp(rhs, (t, t1), Y[alive].ravel(), method='DOP853', t_eval=teval,
                            events=(ev_impact, ev_escape), **tol)
            if sol.status == 1:                        # someone impacted or escaped: drop and redo the segment
                yev = (sol.y_events[0] if len(sol.t_events[0]) else sol.y_events[1])[0].reshape(-1, 6)
                tev = sol.t_events[0][0] if len(sol.t_events[0]) else sol.t_events[1][0]
                rr = np.linalg.norm(yev[:, :3], axis=1)
                bad = [alive[j] for j in range(len(alive)) if rr[j] < R + 1e-3 or rr[j] > R_ESC - 1e-3]
                for k in bad:
                    fate[k] = ('impact' if np.linalg.norm(yev[alive.index(k), :3]) < R + 1 else 'escape', tev / YEAR)
                alive = [k for k in alive if k not in bad]
                if not alive:
                    break
                continue
            break
        if not alive:
            break
        S = sol.y.reshape(len(alive), 6, -1).transpose(0, 2, 1)        # (n, samples, 6)
        a_s, e_s, h_s = elements(S[..., :3], S[..., 3:])
        am, em = a_s.mean(1), e_s.mean(1)
        Yend = S[:, -1, :].copy()
        for j, k in enumerate(alive):
            hh = h_s[j, -1] / np.linalg.norm(h_s[j, -1])
            di_max[k] = max(di_max[k], math.degrees(math.acos(np.clip(hh @ h0hat[k], -1, 1))))
            emn = np.linalg.norm(em[j])
            emax_seen[k] = max(emax_seen[k], emn)
            if members[k][1] is not None:
                etrig = min(members[k][1], 0.5 * h / a0)
                if emn > etrig:
                    a_e, e_e, h_e = elements(Yend[j, :3], Yend[j, 3:])
                    pos, vel = state_from(a_e - (am[j] - a0), e_e - em[j], h_e / np.linalg.norm(h_e),
                                          Yend[j, :3] / np.linalg.norm(Yend[j, :3]))
                    Yend[j] = np.hstack([pos, vel])
                    ddv = 0.5 * v0 * emn + 0.5 * v0 * abs(am[j] - a0) / a0
                    dv[k] += ddv
                    burns[k].append((t1 / YEAR, 1000 * ddv))
                    ncorr[k] += 1
            hist[k].append((t1 / YEAR, float(emn), float(am[j] - a0)))
        Y[alive] = Yend
        t = t1
    out = []
    for k, (node, emx) in enumerate(members):
        hk = hist[k]
        step = max(1, len(hk) // 400)
        out.append(dict(h_km=h, kind=kind, node_deg=node, e_max=emx, years=years,
                        dv_ms_per_year=1000 * dv[k] / years if fate[k] is None else None,
                        n_corrections=int(ncorr[k]), fate=fate[k][0] if fate[k] else 'survived',
                        lifetime_years=fate[k][1] if fate[k] else None,
                        dv_by_years={T: (sum(b for tb, b in burns[k] if tb <= T + 1e-9) / T
                                         if fate[k] is None and T <= years + 1e-9 else None) for T in DURS},
                        burns=burns[k], max_mean_e=float(emax_seen[k]), max_plane_change_deg=float(di_max[k]),
                        hist=hk[::step]))
    return dict(h=h, kind=kind, cpu_s=time.time() - t0w, members=out)


def years_for(h, kind):
    if h >= 1500:
        return 5.0
    return 2.0 if h >= 750 else 1.0


def main(quick=False):
    t0 = time.time()
    alts = [100, 1000, 3000, 30000] if quick else ALTS
    tasks = [(h, k, (0.1 if quick else years_for(h, k))) for h in alts for k in ('ctrl', 'free')]
    tasks.sort(key=lambda x: x[2] * (R + x[0])**-1.5, reverse=True)   # longest (most orbits) first
    with Pool(4) as pool:
        res = []
        for r in pool.imap_unordered(run, tasks):
            print(f"h={r['h']:6d} {r['kind']:4s} cpu {r['cpu_s']:7.1f} s", flush=True)
            res.append(r)
    runtime = time.time() - t0
    alts = sorted(alts)
    by = {(r['h'], r['kind']): r for r in res}
    dv = {}; dv_mean = {}; dv_max = {}; ncor = {}; dimax = {}
    for em in EMAX:
        key = f'{em:g}'
        tab = []
        for h in alts:
            row = []
            for n in NODES:
                m = next(x for x in by[(h, 'ctrl')]['members'] if x['node_deg'] == n and x['e_max'] == em)
                row.append(m['dv_ms_per_year'] if m['dv_ms_per_year'] is not None else float('nan'))
            tab.append(row)
        tab = np.array(tab)
        dv[key] = tab.round(3).tolist()
        dv_mean[key] = np.nanmean(tab, 1).round(3).tolist()
        dv_max[key] = np.nanmax(tab, 1).round(3).tolist()
        ncor[key] = [[next(x for x in by[(h, 'ctrl')]['members'] if x['node_deg'] == n and x['e_max'] == em)
                      ['n_corrections'] for n in NODES] for h in alts]
        dimax[key] = [[round(next(x for x in by[(h, 'ctrl')]['members'] if x['node_deg'] == n and x['e_max'] == em)
                       ['max_plane_change_deg'], 2) for n in NODES] for h in alts]
    # mission-average rate dv(T)/T for T in DURS; where T exceeds the run (low orbits, periodic regime) the
    # full-run rate is used
    dv_dur = {}
    for T in DURS:
        dv_dur[f'{T:g}'] = {}
        for em in EMAX:
            tab = []
            for h in alts:
                row = []
                for n in NODES:
                    m = next(x for x in by[(h, 'ctrl')]['members'] if x['node_deg'] == n and x['e_max'] == em)
                    v = m['dv_by_years'][T] if m['dv_by_years'][T] is not None else m['dv_ms_per_year']
                    row.append(v if v is not None else float('nan'))
                tab.append(row)
            tab = np.array(tab)
            dv_dur[f'{T:g}'][f'{em:g}'] = dict(mean=np.nanmean(tab, 1).round(3).tolist(),
                                               max=np.nanmax(tab, 1).round(3).tolist())
    burns = {f'{em:g}': [[next(x for x in by[(h, 'ctrl')]['members'] if x['node_deg'] == n and x['e_max'] == em)
                          ['burns'] for n in NODES] for h in alts] for em in EMAX}
    free = {h: by[(h, 'free')]['members'] for h in alts}
    a0 = np.array(alts) + R
    data = dict(
        description='Watch-orbit station keeping delta-v for a circular polar lunar orbit vs altitude, '
                    'from validation/keeping_study.py',
        altitudes_km=alts, node_deg=NODES, e_max_values=EMAX,
        dv_ms_per_year=dv, dv_mean_ms_per_year=dv_mean, dv_max_ms_per_year=dv_max,
        dv_by_mission_years=dv_dur, durations_years=DURS, corrections_t_yr_dv_ms=burns,
        n_corrections=ncor, ctrl_years=[years_for(h, 'ctrl') for h in alts] if not quick else 0.1,
        max_plane_change_deg_controlled=dimax,
        uncontrolled=dict(
            years=[free[h][0]['years'] for h in alts],
            fate=[[m['fate'] for m in free[h]] for h in alts],
            lifetime_years=[[m['lifetime_years'] for m in free[h]] for h in alts],
            max_mean_e=[[round(m['max_mean_e'], 4) for m in free[h]] for h in alts],
            max_plane_change_deg=[[round(m['max_plane_change_deg'], 2) for m in free[h]] for h in alts]),
        e_impact=(1 - R / a0).round(4).tolist(),
        hill_fraction=(a0 / (D_E * (MU / (3 * MU_E))**(1 / 3))).round(3).tolist(),
        earth_tide_over_central=((MU_E / D_E**3) * a0**3 / MU).round(5).tolist(),
        force_model=__doc__.split('Policy')[0].strip(),
        policy='Policy' + __doc__.split('Policy')[1].split('Run:')[0].rstrip(),
        runtime_s=round(runtime, 1), cpu_s=round(sum(r['cpu_s'] for r in res), 1), quick=quick,
        hist_sample=dict(
            ctrl={str(h): [m['hist'] for m in by[(h, 'ctrl')]['members'] if m['e_max'] == 0.05 and m['node_deg'] == 0][0]
                  for h in alts},
            free={str(h): free[h][0]['hist'] for h in alts}),
    )
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1))
    print(f'runtime {runtime:.0f} s, cpu {data["cpu_s"]:.0f} s -> {OUT}')
    print('h_km  ' + '  '.join(f'mean{e:g} max{e:g}' for e in EMAX) + '  uncontrolled')
    for i, h in enumerate(alts):
        print(f'{h:6d} ' + '  '.join(f'{dv_mean[f"{e:g}"][i]:7.2f} {dv_max[f"{e:g}"][i]:7.2f}' for e in EMAX),
              data['uncontrolled']['fate'][i], data['uncontrolled']['lifetime_years'][i])
    try:
        plot(data)
    except Exception as exc:          # figure is optional
        print('no figure:', exc)


def plot(d):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    h = np.array(d['altitudes_km'])
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    cols = {'0.02': '#4c72b0', '0.05': '#dd8452', '0.1': '#55a868'}
    for k, c in cols.items():
        ax[0].plot(h, d['dv_mean_ms_per_year'][k], '-o', ms=3, color=c, label=f'mean over nodes, e_max {k}')
        ax[0].plot(h, d['dv_max_ms_per_year'][k], '--', color=c, lw=1, label=f'worst node, e_max {k}')
    hl = np.geomspace(50, 3000, 50)
    ax[0].plot(hl, 130 * (50 / hl)**0.82, ':', color='k', label='low-orbit law 130 (50/h)^0.82')
    ax[0].axhline(30, color='grey', lw=0.8, ls='-.', label='old flat 30 m/s/yr')
    comb = np.maximum(d['dv_mean_ms_per_year']['0.05'], 130 * (50 / h)**0.82)
    ax[0].plot(h, comb, '-', color='k', lw=2.2, alpha=0.35, label='keeping.py default: max(mean e_max 0.05, law)')
    ax[0].set_xscale('log'); ax[0].set_yscale('symlog', linthresh=1); ax[0].set_ylim(0, 1200)
    ax[0].set_xlabel('watch altitude h1 [km]'); ax[0].set_ylabel('station keeping [m/s per year]')
    ax[0].legend(fontsize=7); ax[0].grid(alpha=0.3)
    for hh, c in ((1000, '#4c72b0'), (3000, '#dd8452'), (10000, '#55a868'), (30000, '#c44e52')):
        fr = np.array(d['hist_sample']['free'][str(hh)])
        if len(fr):
            ax[1].plot(fr[:, 0], fr[:, 1], color=c, label=f'{hh} km uncontrolled, node 0')
    ax[1].set_xlabel('time [yr]'); ax[1].set_ylabel('orbit-mean eccentricity'); ax[1].legend(fontsize=7)
    ax[1].grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(FIG, dpi=130)
    print('->', FIG)


if __name__ == '__main__':
    if '--plot' in sys.argv:              # redraw the figure from the saved table
        plot(json.loads(OUT.read_text()))
    else:
        main(quick='--quick' in sys.argv)
