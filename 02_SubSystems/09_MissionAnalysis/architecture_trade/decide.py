"""Apply the requirement gates and the selection rule to data/trade_results.json.

Writes data/trade_tables.md (tables used in the report) and figures/pareto.png.
Gates (from the SRR, thresholds marked [TBR] in the report):
  G1  MR-003   worst latitude band >= 306 h/yr (scaled to S1).
  G2  MR-001 + SYS-012   P(>= 30 pairs) >= 0.95 with spacecraft losses at the reference survival R,
                         for the nominal AND the pessimistic sensor.
  G3  MSC-001 full       P(>= 80 pairs) >= 0.90 at R, for the nominal AND the pessimistic sensor.
  G4  programmatic       no dependence on an imaging asset outside the project (external options are kept
                         as references only).
Selection among options passing G1-G4: lowest total launch (wet) mass.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = json.loads((HERE / 'data' / 'trade_results.json').read_text())
A = D['archs']


def y(a, key, ext=0.5):
    e = f'_ext{ext}' if a['imaging'] == 'external' else ''
    return a['yield'].get(key + e, a['yield'].get(key))


def gates(a, R='0.9', watch25=False, p30=0.95, p80=0.90, allow_external=False):
    suf = '_watch2.5' if (watch25 and a['imaging'] != 'own') else ''
    if watch25 and a['imaging'] != 'own' and R not in ('0.9', '0.96'):
        return None          # watch-time sensitivity only run at R = 0.9
    n = y(a, f'nominal_R{R}{suf}'); p = y(a, f'pessimistic_R{R}{suf}')
    g1 = a['min_band_h_scaled'] >= 306.0 - 0.5
    g2 = n['P30'] >= p30 and p['P30'] >= p30
    g3 = n['P80'] >= p80 and p['P80'] >= p80
    g4 = allow_external or a['imaging'] != 'external'
    return dict(G1=g1, G2=g2, G3=g3, G4=g4, all=g1 and g2 and g3 and g4, n=n, p=p)


def winner(**kw):
    ok = [(a['mass']['wet_total'], a['id']) for a in A if (g := gates(a, **kw)) and g['all']]
    ok.sort()
    return ok[:3]


def designs(a):
    return {'own': 1 if a['cameras'] in (a['n_watch'], 0) else 2, 'dedicated': 2, 'external': 1}[a['imaging']]


def main():
    L = []
    L.append('## Option data (R = 0.90, nominal watch times)\n')
    L.append('| Option | Spacecraft (designs) | Total wet mass [kg] | Total dry mass [kg] | Max Δv [m/s] | Worst band [h/yr] | '
             'Median pairs nom / pes | P(≥30) nom / pes | P(≥80) nom / pes | G1 | G2 | G3 | G4 |')
    L.append('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
    for a in sorted(A, key=lambda a: a['mass']['wet_total']):
        g = gates(a)
        m = a['mass']
        mark = lambda b: 'pass' if b else 'FAIL'
        L.append(f"| {a['id']} | {m['n_sc']} ({designs(a)}) | {m['wet_total']:.0f} | {m['dry_total']:.0f} | {m['dv_max']:.0f} | "
                 f"{a['min_band_h_scaled']:.0f} | {g['n']['p50']:.0f} / {g['p']['p50']:.0f} | {g['n']['P30']:.3f} / {g['p']['P30']:.3f} | "
                 f"{g['n']['P80']:.3f} / {g['p']['P80']:.3f} | {mark(g['G1'])} | {mark(g['G2'])} | {mark(g['G3'])} | "
                 f"{'pass' if g['G4'] else 'ext.'} |")
    L.append('\n## Option data at R = 0.96\n')
    L.append('| Option | Spacecraft | Total wet mass [kg] | Median pairs nom / pes | P(≥30) nom / pes | P(≥80) nom / pes | G1 | G2 | G3 | G4 |')
    L.append('|---|---|---|---|---|---|---|---|---|---|')
    for a in sorted(A, key=lambda a: a['mass']['wet_total']):
        g = gates(a, R='0.96'); mark = lambda b: 'pass' if b else 'FAIL'
        L.append(f"| {a['id']} | {a['mass']['n_sc']} | {a['mass']['wet_total']:.0f} | {g['n']['p50']:.0f} / {g['p']['p50']:.0f} | "
                 f"{g['n']['P30']:.3f} / {g['p']['P30']:.3f} | {g['n']['P80']:.3f} / {g['p']['P80']:.3f} | {mark(g['G1'])} | "
                 f"{mark(g['G2'])} | {mark(g['G3'])} | {'pass' if g['G4'] else 'ext.'} |")
    L.append('\n## Selection and sensitivity (lowest total wet mass among options passing G1-G4)\n')
    L.append('| Case | Winner | Runner-up | Third |')
    L.append('|---|---|---|---|')
    cases = [('Reference: R = 0.90, P30 ≥ 0.95, P80 ≥ 0.90', dict()),
             ('R = 1.00 (no spacecraft losses)', dict(R='1.0')),
             ('R = 0.96', dict(R='0.96')),
             ('R = 0.96, watchers without camera watch only 2.5 yr', dict(R='0.96', watch25=True)),
             ('R = 0.96, P80 gate relaxed to 0.80', dict(R='0.96', p80=0.80)),
             ('R = 0.95', dict(R='0.95')),
             ('R = 0.80', dict(R='0.8')),
             ('Watchers without camera watch only 2.5 yr (R = 0.90)', dict(watch25=True)),
             ('P80 gate relaxed to 0.80', dict(p80=0.80)),
             ('P80 gate tightened to 0.95', dict(p80=0.95)),
             ('P30 gate relaxed to 0.90', dict(p30=0.90)),
             ('External imaging allowed (50 % access)', dict(allow_external=True))]
    by_id = {a['id']: a for a in A}
    for lab, kw in cases:
        w = winner(**kw)
        cells = [f"{i} ({m:.0f} kg)" for m, i in w] + ['–'] * (3 - len(w))
        L.append(f'| {lab} | ' + ' | '.join(cells) + ' |')
    L.append('\n## External imaging: dependence on access share (R = 0.90)\n')
    L.append('| Option | Access | Median pairs nom / pes | P(≥30) nom / pes | P(≥80) nom / pes |')
    L.append('|---|---|---|---|---|')
    for a in A:
        if a['imaging'] == 'external':
            for e in (0.2, 0.5, 0.8):
                n = y(a, 'nominal_R0.9', e); p = y(a, 'pessimistic_R0.9', e)
                L.append(f"| {a['id']} | {e:.0%} | {n['p50']:.0f} / {p['p50']:.0f} | {n['P30']:.3f} / {p['P30']:.3f} | {n['P80']:.3f} / {p['P80']:.3f} |")
    (HERE / 'data' / 'trade_tables.md').write_text('\n'.join(L) + '\n')
    print('\n'.join(L))

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    col = {'combined': '#1f77b4', 'smaller': '#9467bd', 'larger optics': '#2ca02c', 'dedicated imager': '#d62728',
           'external imaging': '#7f7f7f'}
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.8))
    for ax, sens, title in ((axs[0], 'nominal', 'Nominal sensor'), (axs[1], 'pessimistic', 'Pessimistic sensor')):
        for a in A:
            v = y(a, f'{sens}_R0.9')['P80']
            g = gates(a)
            ax.scatter(a['mass']['wet_total'], v, s=60, color=col[a['group']],
                       marker='o' if g['all'] else 'x', zorder=3)
            ax.annotate(a['id'], (a['mass']['wet_total'], v), fontsize=7, xytext=(4, 3), textcoords='offset points')
        ax.axhline(0.90, color='k', lw=0.8, ls='--')
        ax.set_xlabel('Total launch (wet) mass [kg], Isp 300 s')
        ax.set_ylabel('P(≥ 80 pairs), spacecraft survival R = 0.90')
        ax.set_title(title)
        ax.grid(alpha=0.3)
    handles = [plt.Line2D([], [], color=c, marker='o', ls='', label=k) for k, c in col.items()]
    handles.append(plt.Line2D([], [], color='k', marker='x', ls='', label='fails a gate'))
    axs[1].legend(handles=handles, fontsize=7, loc='lower right')
    fig.tight_layout()
    (HERE / 'figures').mkdir(exist_ok=True)
    fig.savefig(HERE / 'figures' / 'pareto.png', dpi=150)


if __name__ == '__main__':
    main()
