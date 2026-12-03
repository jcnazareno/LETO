"""Detection tables for fewer than six heads (1, 2 and 4 heads at 16 mm aperture, f/1).

The validation (README) found that the head-count interpolation of leto_orbit/models/detection.py is held flat
below six heads, which keeps the six-head trigger thresholds and so underestimates detection by up to ~10 %
(pessimistic sensor). These tables close that gap. Method exactly as architecture_trade/heads_detect.py: the
rev-5 nominal / pessimistic and measured (m636) sensor parameters are reused with the new head count (false-alarm
budget over all heads), and event_response.main() runs them with its own grids (energy, decay, background) and
40 trials per point. Nothing in event_response.py is changed.

Output: validation/data/event_response_heads_<case>_<n>h.json, sensor names '<case>_<n>h'.
Run:    python heads_lowcount.py [--procs 4] [name ...]
"""
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
MA = HERE.parent.parent
sys.path.insert(0, str(MA / 'supporting_studies' / 'analysis' / 'flash_crater_models'))
import event_response as E  # noqa: E402

NEW = {}
for n in (1, 2, 4):
    for base in ('nominal', 'pessimistic', 'm636'):
        NEW[f'{base}_{n}h'] = dict(E.SENSORS[base], ap_m=0.016, n_heads=n)
E.SENSORS.update(NEW)


def save_json(name, obj):
    tag = name[len('event_response_'):-len('.json')]
    (HERE / 'data' / f'event_response_heads_{tag}.json').write_text(json.dumps(obj, indent=1, default=float))


E.save_json = save_json


def run(nm):
    t0 = time.time()
    E.main([nm], tag='_' + nm)
    return nm, time.time() - t0


if __name__ == '__main__':
    argv = sys.argv[1:]
    procs = int(argv[argv.index('--procs') + 1]) if '--procs' in argv else 4
    names = [a for a in argv if a in NEW] or list(NEW)
    (HERE / 'data').mkdir(exist_ok=True)
    t0 = time.time()
    with Pool(procs) as pool:
        for nm, sec in pool.imap_unordered(run, names):
            print('done', nm, round(sec), 's', flush=True)
    print('total', round(time.time() - t0), 's', flush=True)
