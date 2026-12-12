"""Find, for each architecture, the cheapest design that passes every active gate (a local optimum).

Method, in the order the log reports it:
  1. Free variables. Each architecture uses its own subset of the design variables (architectures.py); variables
     pinned in the configuration are held at their value. Continuous variables are searched on their 'step' grid
     (e.g. 50 km in watch altitude), so every evaluated design is reproducible and cacheable.
  2. Screening sample. A scrambled Halton sequence spreads 16 + 4 x (free variables) designs over the bounds, plus
     the reference design (the trade's 1xA6 values), plus up to 5 optima of earlier stored runs as warm starts (assumption 'warm_starts'); the sample seed is the assumption 'sample_seed'. All are evaluated with the screening coverage step.
  3. Ranking. A design that passes every gate beats one that fails any. Passing designs are ranked by cost;
     failing designs by their summed relative gate violation (each gate capped at 10).
  4. Local search. From the best three distinct screening designs, a compass (pattern) search moves one variable
     at a time by +/- one step size (integers by +/- 1, choices to every other option), keeps the best improving
     move, and halves the continuous step sizes when no move improves, down to the variable's grid step.
  5. Local-optimum check. At the end every one-step move from the optimum has been evaluated; the result lists
     what each move would cost or which gate it would break. That table is the evidence that the design is a
     local optimum on the search grid. It is not a proof of a global optimum.
  6. Confirmation (--full). The optimum, the best 5 screening results and every neighbour of the optimum that passes
     or misses by less than 5 % are re-evaluated at full resolution; the cheapest that passes there is reported.
Results are stored per configuration (cache/runs/), so the same question is answered instantly the next time.
"""
import hashlib
import json
import math
import os
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from . import assumptions as AS
from . import cache
from .architectures import ARCHITECTURES
from .evaluate import evaluate
from .paths import CACHE

VERSION = 'opt-5'
VSPEC = {v['key']: v for v in AS.VARIABLES}
PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43]
MAX_EVALS = 1200
SHORTLIST = 5          # screening results re-checked at full resolution
NEAR_MISS = 0.05       # neighbours within this summed relative gate violation are re-checked too


# ---------------------------------------------------------------- variable encoding
def free_vars(arch_id, cfg):
    out = []
    for k in ARCHITECTURES[arch_id]['variables']:
        if k in VSPEC and cfg['variables'][k]['free'] and k not in out:
            out.append(k)
    return out


def bounds(k, cfg):
    v = cfg['variables'][k]
    return float(v['min']), float(v['max'])


def snap(k, x, cfg):
    s = VSPEC[k]
    if s['type'] == 'choice':
        return x
    lo, hi = bounds(k, cfg)
    x = min(max(x, lo), hi)
    if s['type'] == 'int':
        return int(round(x))
    st = s['step']
    if hi - lo <= st:
        return lo
    return min(round(round((x - lo) / st) * st + lo, 6), hi)     # never round past the upper bound (finding 5)


def base_design(arch_id, cfg):
    d = {}
    for k in VSPEC:
        v = cfg['variables'][k]
        d[k] = v['value']
        if VSPEC[k]['type'] != 'choice':
            d[k] = snap(k, float(v['value']), cfg)
    return d


def from_unit(k, u, cfg):
    s = VSPEC[k]
    if s['type'] == 'choice':
        opts = s['options']
        return opts[min(int(u * len(opts)), len(opts) - 1)]
    lo, hi = bounds(k, cfg)
    return snap(k, lo + u * (hi - lo), cfg)


def radical_inverse(i, b):
    f, r = 1.0, 0.0
    while i > 0:
        f /= b
        r += f * (i % b)
        i //= b
    return r


def dkey(design, keys):
    return json.dumps([design[k] for k in keys])


def rank(r):
    if r is None or r.get('error'):
        return (2, math.inf)
    if r['feasible']:
        return (0, r['cost']['total'])
    return (1, r['violation'])


# ---------------------------------------------------------------- parallel evaluation
def _worker(args):
    design, arch_id, cfg, fidelity = args
    try:
        return evaluate(design, arch_id, cfg, fidelity=fidelity, early_exit=True)
    except Exception as e:  # noqa: BLE001  (reported in the log, never silently)
        return dict(error=f'{type(e).__name__}: {e}', design=design, arch=arch_id)


def _worker_full(args):
    design, arch_id, cfg, fidelity = args
    try:
        return evaluate(design, arch_id, cfg, fidelity=fidelity)
    except Exception as e:  # noqa: BLE001
        return dict(error=f'{type(e).__name__}: {e}', design=design, arch=arch_id)


def short(r, keys):
    if r.get('error'):
        return 'error: ' + r['error']
    d = r['design']
    parts = []
    for k in keys:
        v = d[k]
        parts.append(f"{k}={v:g}" if isinstance(v, (int, float)) else f"{k}={v}")
    if r.get('screened_out'):
        return f"skipped simulations: fails {','.join(r['failed'])} | " + ' '.join(parts)
    status = 'PASS' if r['feasible'] else ('fails ' + ','.join(r['failed']))
    return f"${r['cost']['total']:.1f}M, {r['spacecraft']['wet_kg']:.0f} kg, {status} | " + ' '.join(parts)


class Optimizer:
    def __init__(self, cfg, fidelity='screen', emit=None, workers=None, max_evals=MAX_EVALS):
        self.cfg = AS.merged(cfg)
        self.fidelity = fidelity
        self.emit = emit or (lambda **e: None)
        self.workers = workers or max(1, min(4, os.cpu_count() or 1))
        self.max_evals = max_evals
        self.pool = None
        self.warm = {}

    # one batch of designs -> results (memoised per architecture)
    def batch(self, arch_id, designs, memo, phase, keys):
        todo, seen = [], set()
        for d in designs:
            k = dkey(d, keys)
            if k not in memo and k not in seen:
                seen.add(k)
                todo.append(d)
        if todo:
            args = [(d, arch_id, self.cfg, 'screen') for d in todo]
            res = self.pool.map(_worker, args) if self.pool else (_worker(a) for a in args)
            for d, r in zip(todo, res):         # results stream in order as they finish, so the log stays live
                memo[dkey(d, keys)] = r
                self.n += 1
                hit = bool(r.get('hits')) and all(r['hits'].values())
                rk = rank(r)
                if rk < self.best_rank:
                    self.best_rank = rk
                self.history.append(dict(n=self.n, cost=None if r.get('error') else r['cost']['total'],
                                         feasible=bool(r.get('feasible')), violation=r.get('violation'), phase=phase,
                                         best_cost=self.best_rank[1] if self.best_rank[0] == 0 else None,
                                         best_violation=self.best_rank[1] if self.best_rank[0] == 1 else None))
                self.emit(kind='eval', arch=arch_id, text=f"#{self.n} {short(r, keys)}" + (' [cache]' if hit else ''),
                          data=dict(self.history[-1], cache_hit=hit))
        return [memo[dkey(d, keys)] for d in designs]

    def shortlist(self, memo, cur, cur_r, nb, rs, keys):
        """Designs re-checked at full resolution: the best SHORTLIST simulated screening results (passing first, then
        near misses) and every neighbour of the optimum that passes or misses by less than NEAR_MISS."""
        sim = [r for r in memo.values() if not r.get('error') and not r.get('screened_out')]
        sim.sort(key=rank)
        picks = [cur] + [r['design'] for r in sim[:SHORTLIST]]
        picks += [x[2] for x, r in zip(nb, rs) if not r.get('error') and (r['feasible'] or r['violation'] < NEAR_MISS)]
        out, seen = [], set()
        for d in picks:
            k = dkey(d, keys)
            if k not in seen:
                seen.add(k)
                out.append(d)
        return out

    def neighbours(self, d, keys, steps):
        out = []
        for k in keys:
            s = VSPEC[k]
            if s['type'] == 'choice':
                for o in s['options']:
                    if o != d[k]:
                        out.append((k, o, dict(d, **{k: o})))
            elif s['type'] == 'int':
                for sg in (-1, 1):
                    v = snap(k, d[k] + sg, self.cfg)
                    if v != d[k]:
                        out.append((k, '-' if sg < 0 else '+', dict(d, **{k: v})))
            else:
                lo, hi = bounds(k, self.cfg)
                for sg in (-1, 1):
                    v = snap(k, d[k] + sg * steps[k] * (hi - lo), self.cfg)
                    if v != d[k]:
                        out.append((k, '-' if sg < 0 else '+', dict(d, **{k: v})))
        return out

    def optimise(self, arch_id):
        cfg = self.cfg
        keys = free_vars(arch_id, cfg)
        arch = ARCHITECTURES[arch_id]
        self.n, self.history, self.best_rank = 0, [], (3, math.inf)
        memo = {}
        t0 = time.time()
        base = base_design(arch_id, cfg)
        self.emit(kind='phase', arch=arch_id, text=f"{arch['label']}: {len(keys)} free variables ({', '.join(keys)}). "
                  f"Pinned: {', '.join(k for k in arch['variables'] if k not in keys) or 'none'}.")
        # 2. screening sample
        n0 = 16 + 4 * len(keys)
        rng = np.random.default_rng(int(cfg['assumptions']['sample_seed']))
        shift = rng.random(len(keys))
        designs = [base]
        for i in range(1, n0 + 1):
            d = dict(base)
            for j, k in enumerate(keys):
                d[k] = from_unit(k, (radical_inverse(i, PRIMES[j % len(PRIMES)]) + shift[j]) % 1.0, cfg)
            designs.append(d)
        warm = self.warm.get(arch_id, [])
        designs[1:1] = warm
        self.emit(kind='phase', arch=arch_id, text=f"Screening: {n0} designs spread over the bounds "
                  f"(scrambled Halton sequence), the reference design and {len(warm)} optima of earlier stored runs "
                  f"(re-evaluated under the current assumptions).")
        res = self.batch(arch_id, designs, memo, 'screen', keys)
        order = sorted(range(len(res)), key=lambda i: rank(res[i]))
        nfeas = sum(1 for r in res if r.get('feasible'))
        self.emit(kind='note', arch=arch_id, text=f"Screening done: {nfeas} of {len(res)} designs pass every gate.")
        starts, seen = [], set()
        simulated = [i for i in order if not res[i].get('screened_out')]
        order = simulated + [i for i in order if res[i].get('screened_out')]   # prefer fully simulated starts
        for i in order:
            k = dkey(designs[i], keys)
            if k not in seen:
                seen.add(k)
                starts.append(designs[i])
            if len(starts) == 3:
                break
        # 4. local search from each start
        best = None
        for si, start in enumerate(starts):
            cur = start
            cur_r = memo[dkey(cur, keys)]
            steps = {k: 0.25 for k in keys if VSPEC[k]['type'] == 'float'}
            self.emit(kind='phase', arch=arch_id, text=f"Local search {si + 1}/{len(starts)} from {short(cur_r, keys)}")
            while self.n < self.max_evals:
                nb = self.neighbours(cur, keys, steps)
                rs = self.batch(arch_id, [x[2] for x in nb], memo, f'local{si + 1}', keys)
                j = min(range(len(rs)), key=lambda i: rank(rs[i])) if rs else None
                if j is not None and rank(rs[j]) < rank(cur_r):
                    k, dirn, _ = nb[j]
                    self.emit(kind='step', arch=arch_id, text=f"move {k} {dirn} -> {short(rs[j], keys)}")
                    cur, cur_r = nb[j][2], rs[j]
                    continue
                shrink = [k for k in steps if steps[k] * (bounds(k, cfg)[1] - bounds(k, cfg)[0]) > VSPEC[k]['step'] * 1.01]
                if not shrink:
                    break
                for k in shrink:
                    steps[k] /= 2
                self.emit(kind='step', arch=arch_id, text='no one-step move improves: halving the step sizes of '
                          + ', '.join(shrink))
            if best is None or rank(cur_r) < rank(best[1]):
                best = (cur, cur_r, steps)
            if self.n >= self.max_evals:
                self.emit(kind='note', arch=arch_id, text=f"evaluation budget ({self.max_evals}) reached")
                break
        cur, cur_r, steps = best
        # 5. neighbour table at the optimum (on the finest steps)
        fine = {k: VSPEC[k]['step'] / (bounds(k, cfg)[1] - bounds(k, cfg)[0]) for k in steps}
        nb = self.neighbours(cur, keys, fine)
        rs = self.batch(arch_id, [x[2] for x in nb], memo, 'check', keys)
        neigh = []
        for (k, dirn, d), r in zip(nb, rs):
            neigh.append(dict(var=k, label=VSPEC[k]['label'], direction=dirn, value=d[k],
                              cost=None if r.get('error') else r['cost']['total'], feasible=bool(r.get('feasible')),
                              failed=r.get('failed', []),
                              delta_cost=None if r.get('error') else r['cost']['total'] - cur_r['cost']['total']))
        # 6. confirmation at full fidelity: a shortlist, not only the cheapest (review finding 2)
        full, confirmed = cur_r, []
        if self.fidelity == 'full':
            short_list = self.shortlist(memo, cur, cur_r, nb, rs, keys)
            self.emit(kind='phase', arch=arch_id, text=f"Confirming {len(short_list)} shortlisted designs (best "
                      f"{SHORTLIST} screening results plus the optimum's neighbours within {NEAR_MISS:.0%} of passing) "
                      f"with the full-resolution coverage step.")
            args = [(d, arch_id, cfg, 'full') for d in short_list]
            res = list(self.pool.map(_worker_full, args) if self.pool else map(_worker_full, args))
            for d, r in zip(short_list, res):
                self.emit(kind='note', arch=arch_id, text=f"full fidelity: {short(r, keys)}")
                confirmed.append(r)
            ok = [r for r in confirmed if not r.get('error') and r['feasible']]
            if ok:
                full = min(ok, key=lambda r: r['cost']['total'])
            else:
                full = min(confirmed, key=rank)
                self.emit(kind='note', arch=arch_id, text='No shortlisted design passes at full resolution.')
        out = dict(best=full, screen_best=cur_r, confirmed=[dict(design=r.get('design'), feasible=bool(r.get('feasible')),
                   cost=None if r.get('error') else r['cost']['total'], failed=r.get('failed', [])) for r in confirmed], history=self.history, neighbours=neigh,
                   explanation=explain(cur, cur_r, neigh, keys, cfg), at_bounds=at_bounds(cur, keys, cfg),
                   free=keys, evals=self.n, seconds=time.time() - t0)
        self.emit(kind='phase', arch=arch_id, text=f"Done after {self.n} evaluations in {time.time() - t0:.0f} s: "
                  f"{short(full, keys)}")
        return out

    def key(self, arch_ids=None):
        """Run key for these architectures; also fixes the warm-start designs used by the run."""
        arch_ids = list(arch_ids or self.cfg['architectures'])
        self.warm = {a: (warm_starts(a, free_vars(a, self.cfg), self.cfg)
                         if self.cfg['assumptions']['warm_starts'] == 'on' else []) for a in arch_ids}
        return run_key(self.cfg, self.fidelity, arch_ids, self.max_evals, self.warm)

    def run(self, arch_ids=None):
        arch_ids = list(arch_ids or self.cfg['architectures'])
        key = self.key(arch_ids)
        old = load_run(key)
        if old:
            self.emit(kind='phase', arch=None, text='This exact configuration was optimised before: loading the stored '
                      f'result ({old.get("created")}). Change any input to recompute.')
            return old
        t0 = time.time()
        self.emit(kind='phase', arch=None, text=f"Optimising {', '.join(arch_ids)} with {self.workers} parallel workers.")
        res = {}
        with ProcessPoolExecutor(self.workers) as pool:
            self.pool = pool
            for a in arch_ids:
                res[a] = self.optimise(a)
        self.pool = None
        feas = {a: r for a, r in res.items() if r['best'].get('feasible')}
        winner = min(feas, key=lambda a: feas[a]['best']['cost']['total']) if feas else None
        sens = mass_sensitivity(res, self.cfg, self.fidelity)
        cons = constellations(res)
        for a, row in sens.items():
            self.emit(kind='note', arch=a, text='Same optimum under the other mass models: ' + '; '.join(
                f"{m}: ${v['cost']:.1f}M, {v['wet_kg']:.0f} kg" for m, v in row.items()))
        out = dict(run_key=key, version=VERSION, created=time.strftime('%Y-%m-%d %H:%M:%S'), config=self.cfg,
                   fidelity=self.fidelity, elapsed_s=time.time() - t0, winner=winner, architectures=res,
                   mass_sensitivity=sens, constellations=cons,
                   cache=cache.summary())
        save_run(out)
        for line in cons['lines']:
            self.emit(kind='note', arch=None, text=line)
        self.emit(kind='phase', arch=None, text=('Winner: ' + winner + f" at ${feas[winner]['best']['cost']['total']:.1f}M")
                  if winner else 'No architecture passes every gate under these assumptions.')
        return out


# ---------------------------------------------------------------- constellations
def constellations(res):
    """Do the multi-watcher architectures beat the best single-watcher one on cost, and how does each family's
    optimum change from 1x to 2x and 3x? Only feasible optima are compared."""
    def best(a):
        b = res[a]['best']
        return b if b.get('feasible') else None
    n_of = lambda a: ARCHITECTURES[a]['n_watch']
    singles = {a: best(a) for a in res if n_of(a) == 1 and best(a)}
    multis = {a: best(a) for a in res if n_of(a) > 1 and best(a)}
    cost = lambda b: b['cost']['total']
    s_best = min(singles, key=lambda a: cost(singles[a])) if singles else None
    m_best = min(multis, key=lambda a: cost(multis[a])) if multis else None
    L = []
    if not [a for a in res if n_of(a) > 1]:
        return dict(single=s_best, multi=None, beats=None, families={}, lines=[])
    if s_best is None or m_best is None:
        L.append('Constellations: no comparison, because ' + ('no single-watcher' if s_best is None else 'no multi-watcher')
                 + ' architecture passes every gate.')
        beats = None if s_best is None and m_best is None else (m_best is not None)
    else:
        d = cost(multis[m_best]) - cost(singles[s_best])
        beats = d < 0
        L.append(f"Constellations: best multi-watcher {m_best} ${cost(multis[m_best]):.1f}M vs best single-watcher "
                 f"{s_best} ${cost(singles[s_best]):.1f}M: {'cheaper' if beats else 'not cheaper'} "
                 f"by ${abs(d):.1f}M ({d / cost(singles[s_best]):+.1%}).")
    fam = {}
    for base in ('A', 'C+I'):
        ids = [a for a in (base, f'2x{base}', f'3x{base}') if a in res]
        if len(ids) < 2:
            continue
        fam[base] = {a: (dict(cost=cost(best(a)), wet_kg=best(a)['spacecraft']['wet_kg'], design=best(a)['design'],
                              binding=best(a).get('binding', [])) if best(a) else None) for a in ids}
        ref = fam[base].get(base)
        for a in ids[1:]:
            r = fam[base][a]
            if r is None:
                L.append(f'  {a}: no design passes every gate.')
                continue
            head = f"  {a}: ${r['cost']:.1f}M, {r['wet_kg']:.0f} kg"
            if ref is None:
                L.append(head + f' ({base} has no passing design).')
                continue
            keys = [k for k in ARCHITECTURES[a]['variables'] if r['design'].get(k) != ref['design'].get(k)]
            ch = ', '.join(f"{k} {ref['design'][k]} -> {r['design'][k]}" for k in keys) or 'same design'
            L.append(head + f" ({r['cost'] - ref['cost']:+.1f}M vs {base}); changes from {base}: {ch}.")
    return dict(single=s_best, multi=m_best, beats=beats, families=fam, lines=L)


# ---------------------------------------------------------------- explanation
SENS_MODELS = ['auto, interpolated', 'auto by payload mass', 'S15 bottom-up (trade)']


def mass_sensitivity(res, cfg, fidelity):
    """Cost and wet mass of each architecture's optimum re-priced under the other mass models (review finding 3).
    The designs are not re-optimised; the science is unchanged, so this shows only how much the ranking depends on
    the mass model."""
    out = {}
    for a, r in res.items():
        d = r['best'].get('design')
        if not d or r['best'].get('error'):
            continue
        row = {}
        for m in SENS_MODELS:
            c = json.loads(json.dumps(cfg))
            c['assumptions']['mass_model'] = m
            e = evaluate(d, a, c, fidelity=r['best'].get('fidelity', fidelity))
            row[m] = dict(cost=e['cost']['total'], wet_kg=e['spacecraft']['wet_kg'])
        out[a] = row
    return out


def at_bounds(d, keys, cfg):
    out = []
    for k in keys:
        if VSPEC[k]['type'] in ('float', 'int'):
            lo, hi = bounds(k, cfg)
            if abs(d[k] - lo) < 1e-9 or abs(d[k] - hi) < 1e-9:
                out.append(k)
    return out


def explain(d, r, neigh, keys, cfg):
    if r.get('error'):
        return ['The search produced no valid evaluation: ' + r['error']]
    gl = {g['key']: g for g in r['gates']}
    L = []
    if r['feasible']:
        L.append(f"The design passes every active gate and costs ${r['cost']['total']:.1f}M.")
    else:
        L.append('No design in the search passes every gate. This is the design closest to passing (smallest summed '
                 'gate violation): it fails ' + ', '.join(f"{k} ({gl[k]['label']})" for k in r['failed']) + '.')
    if r.get('binding'):
        L.append('Binding gates (within 2 % of their limit): ' + ', '.join(f"{k} ({gl[k]['label']})" for k in r['binding'])
                 + '. These are what stop the design from getting cheaper.')
    for k in keys:
        moves = [n for n in neigh if n['var'] == k]
        if not moves:
            continue
        txt = []
        for n in moves:
            if n['cost'] is None:
                continue
            if n['feasible']:
                txt.append(f"{n['direction'] if VSPEC[k]['type'] != 'choice' else 'to ' + str(n['value'])}: "
                           f"{'+' if n['delta_cost'] >= 0 else ''}{n['delta_cost']:.2f} $M")
            else:
                txt.append(f"{n['direction'] if VSPEC[k]['type'] != 'choice' else 'to ' + str(n['value'])}: fails "
                           + ', '.join(n['failed']))
        if txt:
            L.append(f"{VSPEC[k]['label']} = {d[k]}: " + '; '.join(txt) + '.')
    ab = at_bounds(d, keys, cfg)
    if ab:
        L.append('At a bound of the search range: ' + ', '.join(VSPEC[k]['label'] for k in ab)
                 + '. Widening that bound may lower the cost further.')
    return L


# ---------------------------------------------------------------- stored runs
def run_key(cfg, fidelity, arch_ids=None, max_evals=None, warm=None):
    """Everything that changes the result: model version, fidelity, configuration, the architectures actually run,
    the evaluation budget and the warm-start designs (finding 5)."""
    return hashlib.sha256(json.dumps([VERSION, fidelity, cfg, sorted(arch_ids or []), max_evals, warm],
                                     sort_keys=True, default=float).encode()).hexdigest()[:16]


def _rundir():
    p = CACHE / 'runs'
    p.mkdir(parents=True, exist_ok=True)
    return p


def save_run(out):
    (_rundir() / f"{out['run_key']}.json").write_text(json.dumps(out, default=_json_default))


def _json_default(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, float) and not math.isfinite(o):
        return None
    return str(o)


def warm_starts(arch_id, keys, cfg):
    """Best designs of this architecture from earlier stored runs, snapped to the current bounds and grid.
    They are only starting points: each is re-evaluated under the current assumptions.
    A constellation (2xA, 3xC+I, ...) also starts from the stored optima of its one-watcher family."""
    base = base_design(arch_id, cfg)
    out, seen = [], {dkey(base, keys)}
    family = arch_id.split('x', 1)[1] if ARCHITECTURES[arch_id]['n_watch'] > 1 else None
    runs = sorted(_rundir().glob('*.json'), key=lambda p: p.stat().st_mtime, reverse=True)
    designs = []
    for a in [arch_id] + ([family] if family else []):
        for p in runs:
            try:
                designs.append(json.loads(p.read_text())['architectures'][a]['best']['design'])
            except (ValueError, KeyError, TypeError):
                continue
    for d in designs:
        w = dict(base)
        for k in keys:
            if k in d:
                w[k] = snap(k, d[k], cfg) if VSPEC[k]['type'] in ('float', 'int') else d[k]
        if dkey(w, keys) not in seen:
            seen.add(dkey(w, keys))
            out.append(w)
        if len(out) == 5:
            break
    return out


def load_run(key):
    p = _rundir() / f'{key}.json'
    return json.loads(p.read_text()) if p.exists() else None


def list_runs():
    out = []
    for p in sorted(_rundir().glob('*.json'), key=lambda p: p.stat().st_mtime, reverse=True):
        try:
            r = json.loads(p.read_text())
        except ValueError:
            continue
        out.append(dict(run_key=r['run_key'], created=r.get('created'), winner=r.get('winner'),
                        summary={a: dict(cost=v['best']['cost']['total'], feasible=v['best']['feasible'])
                                 for a, v in r['architectures'].items()}))
    return out
