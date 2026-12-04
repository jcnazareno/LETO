"""Cost as a second criterion, and shorter observation phases (2 Dec 2026).

Cost model (2023 US$, see report section 3.1):
  * Spacecraft bus, per design:   non-recurring  NR = 6.145 * m^0.55  [$M], first unit  T1 = 0.6977 * m^0.662 [$M]
    (Arney & Wilhite CER, 'uncrewed Earth orbital', m = inert (dry) mass in kg) [C1, slide 13].
  * Instrument, per design:       NR = 3.284 * m^0.5,  T1 = 0.4651 * m^0.7  ('scientific instrument') [C1, slide 13].
  * Learning curve:               cost of unit n = T1 * n^p, p = ln(S)/ln 2, S = 0.85 reference [C1, slides 18-20].
  * Launch:                       SpaceX rideshare SSO price, $350k up to 50 kg + $7,000/kg above, per spacecraft [C2];
                                  used as a floor because no lunar/TLI price is published; x2 sensitivity.
  * Operations and ground segment are NOT costed (no CER in the sources); the number of spacecraft is reported.
Masses include the S15 maturity margins (20 % payload, 10 % bus). Each distinct spacecraft design pays its bus
NR once; each distinct instrument design pays its NR once per architecture.

Shorter missions: the observation phase W is set to 1.0, 1.5, 2.0 or 2.5 yr. Combined spacecraft then image for
0.5 yr; camera-less watchers watch W + 0.5 yr (same total operations time, as in the main trade) and, as a
sensitivity, only W. Spacecraft failures keep the constant hazard implied by R over 3.5 yr, so a shorter mission is
also less exposed to failures. Mass and delta-v are recomputed for the shorter keeping time.

Run: python duration_cost.py   (needs data/trade_results.json and data/coverage_cases.json; about 1 min)
Writes data/duration_cost.json and data/duration_cost_tables.md.
"""
import copy
import json
import math
from pathlib import Path

import numpy as np

import yields as Y
import decide as Dd

HERE = Path(__file__).resolve().parent
RNGD = np.random.default_rng(20261203)

LEARN = 0.85
LAUNCH_BASE, LAUNCH_BASE_KG, LAUNCH_PER_KG = 0.35, 50.0, 0.007      # $M


def bus_cost(m):
    return 6.145 * m**0.55, 0.6977 * m**0.662


def instr_cost(m):
    return 3.284 * m**0.5, 0.4651 * m**0.7


def units(t1, n, S=LEARN):
    p = math.log(S) / math.log(2)
    return t1 * sum(k**p for k in range(1, n + 1))


def launch(wet, k=1.0):
    return k * (LAUNCH_BASE + LAUNCH_PER_KG * max(0.0, wet - LAUNCH_BASE_KG))


def cost(a, mass, S=LEARN, k_launch=1.0, imager_bus_nr=1.0):
    """Returns dict of cost elements in $M (2023)."""
    designs = {}
    for s in mass['sc']:
        designs.setdefault(s['kind'], []).append(s)
    nr = rec = 0.0
    lines = {}
    heads_pl = Y.payload_watch(a['heads']) * 1.2
    for kind, scs in designs.items():
        pl = 1.2 * scs[0]['payload_kg']
        bus_m = scs[0]['dry_kg'] - pl
        b_nr, b_t1 = bus_cost(bus_m)
        if kind == 'I':
            b_nr *= imager_bus_nr
        lines[f'bus {kind} NR'] = b_nr
        lines[f'bus {kind} units'] = units(b_t1, len(scs), S)
    n_watch_instr = sum(1 for s in mass['sc'] if s['kind'] in ('A', 'C'))
    n_cam = sum(1 for s in mass['sc'] if s['kind'] in ('A', 'I'))
    w_nr, w_t1 = instr_cost(heads_pl)
    lines['event-camera payload NR'] = w_nr
    lines['event-camera payload units'] = units(w_t1, n_watch_instr, S)
    if n_cam:
        c_nr, c_t1 = instr_cost(12.1 * 1.2)
        lines['crater camera NR'] = c_nr
        lines['crater camera units'] = units(c_t1, n_cam, S)
    lines['launch'] = sum(launch(s['wet_kg'], k_launch) for s in mass['sc'])
    total = sum(lines.values())
    nr = sum(v for k, v in lines.items() if 'NR' in k)
    return dict(total=total, nr=nr, launch=lines['launch'], lines=lines)


def masses_W(a, W, bonus=True):
    """Masses for an observation phase of W years (keeping and imager life scaled)."""
    wc = W if (a['imaging'] == 'own' or not bonus) else W + 0.5
    if a['imaging'] == 'own':
        sc = [Y.sc_mass('A', a['heads'], wc)] * a['cameras'] + [Y.sc_mass('C', a['heads'], wc)] * (a['n_watch'] - a['cameras'])
    elif a['imaging'] == 'dedicated':
        sc = [Y.sc_mass('C', a['heads'], wc)] * a['n_watch'] + [Y.sc_mass('I', imager_years=wc + 0.25)]
    else:
        sc = [Y.sc_mass('C', a['heads'], wc)] * a['n_watch']
    return dict(n_sc=len(sc), dry_total=sum(s['dry_kg'] for s in sc), wet_total=sum(s['wet_kg'] for s in sc), sc=sc)


def main():
    import joint_model as jm
    from common import load_json
    cov = json.loads((HERE / 'data' / 'coverage_cases.json').read_text())
    er = load_json('event_response.json')
    pop = jm.population(400_000, jm.ALPHA * jm.S_NOM)
    Yr = {}
    for sname in ('nominal', 'pessimistic', 'nominal_25mm', 'pessimistic_25mm'):
        pf = jm.p_flash(pop, jm.DetTable(er, sname), sname)
        Yr[(sname, 'own')] = Y.rate_samples(pop, pf, external=False)
        Yr[(sname, 'ext')] = Y.rate_samples(pop, pf, external=True)
        if sname == 'nominal':
            SITES = jm.yield_terms(pop, pf, phi=1.0)['sites_imaged']
    archs = Y.arch_list(cov)
    base = {a['id']: a for a in Dd.A}
    out = dict(cost={}, duration={})

    # ---- cost at the reference timeline ----
    for a in archs:
        m = base[a['id']]['mass']
        out['cost'][a['id']] = dict(
            ref=cost(a, m), learn95=cost(a, m, S=0.95), launch_x2=cost(a, m, k_launch=2.0),
            imager_bus_half_nr=cost(a, m, imager_bus_nr=0.5))

    # ---- shorter observation phases ----
    for W in (1.0, 1.5, 2.0, 2.5):
        for R in (0.80, 0.85, 0.90, 0.95):
            for same_time in (False, True):
                key = f'W{W}_R{R}' + ('_equal' if same_time else '')
                res = {}
                for a in archs:
                    if a['imaging'] == 'external':
                        continue
                    aw = dict(a)
                    aw['watch'] = W if (a['imaging'] == 'own' or same_time) else W + 0.5
                    suf = a.get('sensor_suffix', '')
                    cf, _ = Y.capacity_factor(aw, SITES)
                    st = {}
                    for sname in ('nominal', 'pessimistic'):
                        tot = Y.simulate(aw, Yr[(sname + suf, 'own')], R, cap=cf, rng=RNGD)
                        st[sname] = Y.stats(tot)
                    m = masses_W(a, W, bonus=not same_time)
                    c = cost(a, m)
                    res[a['id']] = dict(wet=m['wet_total'], cost=c['total'], n_sc=m['n_sc'], **st)
                out['duration'][key] = res
                print(key, flush=True)
    (HERE / 'data' / 'duration_cost.json').write_text(json.dumps(out, indent=1))
    tables(out)


def passes(r, min_band, p30=0.95, p80=0.90):
    return (min_band >= 305.5 and r['nominal']['P30'] >= p30 and r['pessimistic']['P30'] >= p30
            and r['nominal']['P80'] >= p80 and r['pessimistic']['P80'] >= p80)


def tables(out):
    band = {a['id']: a['min_band_h_scaled'] for a in Dd.A}
    L = ['## Cost per option (2023 $M, reference timeline)\n',
         '| Option | Spacecraft | Wet [kg] | Bus + instrument NR | Production | Launch (SSO floor) | Total | Total, 95 % learning | Total, launch ×2 | Gates (R = 0.90) |',
         '|---|---|---|---|---|---|---|---|---|---|']
    for a in sorted(Dd.A, key=lambda a: out['cost'][a['id']]['ref']['total']):
        c = out['cost'][a['id']]
        r = c['ref']
        prod = r['total'] - r['nr'] - r['launch']
        g = Dd.gates(a)
        L.append(f"| {a['id']} | {a['mass']['n_sc']} | {a['mass']['wet_total']:.0f} | {r['nr']:.0f} | {prod:.0f} | {r['launch']:.1f} | "
                 f"**{r['total']:.0f}** | {c['learn95']['total']:.0f} | {c['launch_x2']['total']:.0f} | {'pass' if g['all'] else 'fail'} |")
    # selection by cost vs mass, for the cases of the main trade
    L += ['\n## Selection: lowest mass vs lowest cost (options passing all gates)\n',
          '| Case | Lowest mass | Lowest cost (reference) | Lowest cost, 95 % learning | Lowest cost, imager bus at half NR |',
          '|---|---|---|---|---|']
    cases = [('R = 0.90', dict()), ('R = 0.96', dict(R='0.96')), ('R = 0.95', dict(R='0.95')), ('R = 0.80', dict(R='0.8')),
             ('R = 1.00', dict(R='1.0')), ('R = 0.90, camera-less watch 2.5 yr', dict(watch25=True)),
             ('R = 0.96, camera-less watch 2.5 yr', dict(R='0.96', watch25=True)), ('R = 0.90, P80 ≥ 0.95', dict(p80=0.95))]
    for lab, kw in cases:
        ok = [a for a in Dd.A if (g := Dd.gates(a, **kw)) and g['all']]
        def best(key):
            if not ok:
                return '–'
            b = min(ok, key=key)
            c = out['cost'][b['id']]
            return f"{b['id']} ({b['mass']['wet_total']:.0f} kg, ${c['ref']['total']:.0f}M)"
        L.append(f"| {lab} | {best(lambda a: a['mass']['wet_total'])} | {best(lambda a: out['cost'][a['id']]['ref']['total'])} | "
                 f"{best(lambda a: out['cost'][a['id']]['learn95']['total'])} | {best(lambda a: out['cost'][a['id']]['imager_bus_half_nr']['total'])} |")
    # duration
    for eq in (False, True):
        L += [f"\n## Shorter observation phase: winners{' (camera-less watchers get no extra 0.5 yr)' if eq else ''}\n",
              '| Observation phase | R | Lowest mass passing all gates | Lowest cost passing all gates | Single-watcher options passing |',
              '|---|---|---|---|---|']
        for W in (2.5, 2.0, 1.5, 1.0):
            for R in (0.95, 0.90, 0.85, 0.80):
                res = out['duration'][f'W{W}_R{R}' + ('_equal' if eq else '')]
                ok = {k: v for k, v in res.items() if passes(v, band[k])}
                bm = min(ok, key=lambda k: ok[k]['wet']) if ok else None
                bc = min(ok, key=lambda k: ok[k]['cost']) if ok else None
                singles = [k for k in ok if k.startswith('1x')]
                cm = f"{bm} ({ok[bm]['wet']:.0f} kg)" if bm else 'none'
                cc = f"{bc} (${ok[bc]['cost']:.0f}M)" if bc else 'none'
                L.append(f"| {W} yr | {R} | {cm} | {cc} | {', '.join(singles) or 'none'} |")
    L += ['\n## Pessimistic-sensor P(≥80) by observation phase (R = 0.90, camera-less watchers +0.5 yr)\n',
          '| Option | 2.5 yr | 2.0 yr | 1.5 yr | 1.0 yr |', '|---|---|---|---|---|']
    for k in ('1xA6', '1xA15', '1xC15+I', '2xA6', '2xC6+I', '2xC15+I', '2xA15', '3xC6+I', '3xA6', '4xA6'):
        L.append(f'| {k} | ' + ' | '.join(f"{out['duration'][f'W{W}_R0.9'][k]['pessimistic']['P80']:.2f}"
                                          for W in (2.5, 2.0, 1.5, 1.0)) + ' |')
    (HERE / 'data' / 'duration_cost_tables.md').write_text('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
