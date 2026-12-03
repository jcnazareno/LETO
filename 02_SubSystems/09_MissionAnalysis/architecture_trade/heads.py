"""Head-count question (2 Dec 2026): does anything change above fifteen heads?

At 3000 km the night-side cap visible from the watcher (38.8 deg across) is already filled by fifteen 25 mm heads,
so more heads add sensitivity only with longer f/1 lenses (larger apertures), not coverage. Cases:
  A28: 28 heads, 35 mm f/1 (4 x 7 mosaic);  A60: 60 heads, 50 mm f/1 (6 x 10 mosaic).
Inputs: data/event_response_heads_*.json (heads_detect.py), data/coverage_cases.json (W1x28, W1x60 from
run_coverage.py), data/rate_model.json. Head mass 0.9 kg up to 25 mm aperture and 0.9 (A/25)^2 above (the rule of
the orbit-trade explorer, rough); bus +0.5 kg per added head (as in yields.py). Power is NOT re-budgeted.
Everything else (timeline, losses, imaging capacity, gates, cost model) is as in trade.py.

Run: python heads.py  -> data/heads.json, data/heads_tables.md
"""
import json
import math
from pathlib import Path

import numpy as np

import heads_detect as HD          # registers the new sensor cases with event_response.SENSORS
import yields as Y
import duration_cost as DC
import trade as T

HERE = Path(__file__).resolve().parent
FOCAL = {6: 16, 15: 25, 28: 35, 60: 50}
HEAD_KG = {h: 0.9 * max(1.0, (f / 25.0) ** 2) for h, f in FOCAL.items()}
_pw = Y.payload_watch
Y.payload_watch = lambda heads: heads * HEAD_KG.get(heads, 0.9) + 3.0      # used by sc_mass and DC.cost
SUFFIX = {6: '', 15: '_25mm', 28: '_35mm', 60: '_50mm'}
BASES = {'nominal': 'nominal', 'pessimistic': 'pessimistic', 'measured': 'm636'}


def load_er():
    from common import load_json
    er = load_json('event_response.json')
    for p in sorted((HERE / 'data').glob('event_response_heads_*.json')):
        d = json.loads(p.read_text())
        er['cases'] += d['cases']
        er['texture_check'].update(d['texture_check'])
        er['particle_check'].update(d['particle_check'])
    return er


def main():
    import joint_model as jm
    cov = json.loads((HERE / 'data' / 'coverage_cases.json').read_text())
    er = load_er()
    pop = jm.population(400_000, jm.ALPHA * jm.S_NOM)

    def phi_of(heads):
        cid = {6: 'W1x6', 15: 'W1x15', 28: 'W1x28', 60: 'W1x60'}[heads]
        if heads == 15:
            return jm.PHI_25MM
        return cov[cid]['phi_geometric'] / cov['W1x6']['phi_geometric'] * Y.PHI_S1

    Yr, FL, SITES, FT = {}, {}, {}, {}
    for heads, suf in SUFFIX.items():
        for case, b in BASES.items():
            s = b + suf
            pf = jm.p_flash(pop, jm.DetTable(er, s), s)
            Yr[s] = Y.rate_samples(pop, pf, external=False)
            t = jm.yield_terms(pop, pf, phi=1.0)
            FL[s], SITES[s] = t['flashes'], t['sites_imaged']
            tc = er['texture_check'].get(f'{s}_13000') or er['texture_check'].get(f'{s}_40000')
            FT[s] = tc['ratio2_1pct'] if tc else None
            print(s, 'flashes/phi-yr', round(FL[s]), 'pairs median/phi-yr', round(float(np.median(Yr[s]))), 'FT', FT[s], flush=True)
    res = {}
    for n in (1, 2):
        for heads in (6, 15, 28, 60):
            a = dict(id=f'{n}xA{heads}', n_watch=n, heads=heads, cameras=n, imaging='own', watch=2.5, phi=n * phi_of(heads))
            sc = [Y.sc_mass('A', heads, 2.5)] * n
            m = dict(n_sc=n, wet_total=sum(x['wet_kg'] for x in sc), dry_total=sum(x['dry_kg'] for x in sc), sc=sc)
            r = dict(id=a['id'], heads=heads, focal_mm=FOCAL[heads], head_kg=HEAD_KG[heads], payload_kg=Y.payload_watch(heads),
                     n_sc=n, mass=m['wet_total'], dry=m['dry_total'], cost=DC.cost(a, m)['total'], phi=a['phi'])
            for case, b in BASES.items():
                s = b + SUFFIX[heads]
                cf, sites = Y.capacity_factor(a, SITES[s])
                nfl = FL[s] * a['phi'] * 2.5
                c = dict(flashes=nfl, mo002=T.sigmas(15 if heads >= 15 else heads, nfl), sites=sites, capacity_factor=cf,
                         ft_per_h=(FT[s] * n if FT[s] is not None else None))
                for R in (0.96, 0.90):
                    c[f'R{R}'] = T.pstats(T.sim(a, Yr[s], R, cf))
                    c[f'R{R}_avail60'] = T.pstats(T.sim(a, Yr[s], R, cf, avail=T.AV60))
                r[case] = c
            res[a['id']] = r
    (HERE / 'data' / 'heads.json').write_text(json.dumps(res, indent=1))
    L = ['## More heads with longer lenses (combined spacecraft, R = 0.96 unless stated)\n',
         '| Option | Lens | Heads [kg each] | Payload [kg] | Wet [kg] | Cost [$M] | Φ | Median pairs nom / pes / meas | '
         'P(≥40) pes | P(≥100) pes, R 0.96 / 0.90 | P(≥100) pes, 60 % avail. | Sites to image (nom) / capacity factor | False triggers/h nom / pes / meas |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for k, r in res.items():
        q = [r[c]['R0.96'] for c in BASES]
        ft = ' / '.join('–' if r[c]['ft_per_h'] is None else f"{r[c]['ft_per_h']:.2f}" for c in BASES)
        L.append(f"| {k} | {r['focal_mm']} mm f/1 | {r['heads']} × {r['head_kg']:.2f} | {r['payload_kg']:.0f} | {r['mass']:.0f} | {r['cost']:.0f} | "
                 f"{r['phi']:.4f} | {q[0]['p50']:.0f} / {q[1]['p50']:.0f} / {q[2]['p50']:.0f} | {q[1]['P40']:.2f} | "
                 f"{q[1]['P100']:.2f} / {r['pessimistic']['R0.9']['P100']:.2f} | {r['pessimistic']['R0.96_avail60']['P100']:.2f} | "
                 f"{r['nominal']['sites']:.0f} / {r['nominal']['capacity_factor']:.2f} | {ft} |")
    (HERE / 'data' / 'heads_tables.md').write_text('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
