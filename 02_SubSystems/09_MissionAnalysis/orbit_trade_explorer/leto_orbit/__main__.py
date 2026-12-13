"""Command line: python -m leto_orbit serve | optimize | evaluate

  serve [--port 8765]                       start the web app (live optimizer, UI)
  optimize [--arch A C+ext C+I] [--full] [--config cfg.json]   run the optimizer and print the result summary
  evaluate [--arch A] [--set key=value ...] evaluate one design (reference design plus the changes given)
"""
import argparse
import json

from . import assumptions as AS


def main():
    p = argparse.ArgumentParser(prog='leto_orbit')
    sub = p.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('serve'); s.add_argument('--port', type=int, default=8765)
    o = sub.add_parser('optimize'); o.add_argument('--arch', nargs='*'); o.add_argument('--full', action='store_true')
    o.add_argument('--config'); o.add_argument('--max-evals', type=int, default=1200)
    e = sub.add_parser('evaluate'); e.add_argument('--arch', default='A'); e.add_argument('--set', nargs='*', default=[])
    e.add_argument('--full', action='store_true')
    a = p.parse_args()
    if a.cmd == 'serve':
        from .server import serve
        serve(a.port)
    elif a.cmd == 'optimize':
        from .optimizer import Optimizer
        cfg = json.load(open(a.config)) if a.config else {}
        opt = Optimizer(cfg, 'full' if a.full else 'screen', max_evals=a.max_evals)
        r = opt.run(a.arch)
        for k, v in r['architectures'].items():
            print(f"\n== {k}")
            for line in v['explanation']:
                print('  ' + line)
        print()
        for line in (r.get('constellations') or {}).get('lines', []):
            print(line)
        print('\nwinner:', r['winner'], ' run key:', r['run_key'])
    else:
        from .evaluate import evaluate
        cfg = AS.merged({})
        d = {v['key']: v['value'] for v in AS.VARIABLES}
        for kv in a.set:
            k, v = kv.split('=', 1)
            d[k] = type(d[k])(v) if not isinstance(d[k], str) else v
        r = evaluate(d, a.arch, cfg, fidelity='full' if a.full else 'screen')
        for g in r['gates']:
            print(f"  {g['key']} {g['label']}: {g['value']} {g['sense']} {g['limit']}  ok={g['ok']}")


if __name__ == '__main__':
    main()
