"""Reference store of every simulation result, so no calculation is ever repeated.

Each model stage (coverage, detection thresholds, imaging access, yield, ...) writes its results to its own
append-only JSON-lines file in cache/<stage>.jsonl. A record is keyed by a hash of the stage name, the stage's
model version and its exact inputs. The files are committed to the repository, so a teammate's run reuses all
earlier runs. Changing a model means bumping its version string: old records then stay in the file but are no
longer matched.
"""
import hashlib
import json
import threading
import time

from .paths import CACHE

_LOCK = threading.Lock()
_MEM = {}
STATS = {}            # stage -> dict(hits, misses, seconds)


def _canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), default=float)


def key_of(stage, version, inputs):
    return hashlib.sha256(_canon([stage, version, inputs]).encode()).hexdigest()[:24]


_POS = {}


def _load(stage, refresh=False):
    """Load (or, with refresh, read the records other processes appended since) the stage file."""
    if stage in _MEM and not refresh:
        return _MEM[stage]
    d = _MEM.setdefault(stage, {})
    p = CACHE / f'{stage}.jsonl'
    if p.exists():
        pos = _POS.get(stage, 0)
        if p.stat().st_size > pos:
            # binary, so the byte positions are exact with Windows line ends; a blank or damaged line (two
            # processes appending at once) is skipped, and only an unfinished last line stops the read
            with open(p, 'rb') as f:
                f.seek(pos)
                for line in f:
                    if not line.endswith(b'\n'):
                        break
                    pos += len(line)
                    if line.strip():
                        try:
                            r = json.loads(line)
                            d[r['key']] = r
                        except (ValueError, KeyError):
                            pass
            _POS[stage] = pos
    return d


def get(stage, version, inputs):
    k = key_of(stage, version, inputs)
    with _LOCK:
        r = _load(stage).get(k)
        if r is None:
            r = _load(stage, refresh=True).get(k)
    return None if r is None else r['out']


def put(stage, version, inputs, out, seconds=0.0):
    k = key_of(stage, version, inputs)
    rec = dict(key=k, stage=stage, version=version, inputs=inputs, out=out, seconds=round(seconds, 3),
               created=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
    with _LOCK:
        d = _load(stage)
        if k in d:
            return
        d[k] = rec
        CACHE.mkdir(parents=True, exist_ok=True)
        with open(CACHE / f'{stage}.jsonl', 'a') as f:
            f.write(_canon(rec) + '\n')
            f.flush()


def cached(stage, version, inputs, fn):
    """Return (result, hit). fn() computes the result on a miss."""
    st = STATS.setdefault(stage, dict(hits=0, misses=0, seconds=0.0))
    out = get(stage, version, inputs)
    if out is not None:
        st['hits'] += 1
        return out, True
    t = time.time()
    out = fn()
    dt = time.time() - t
    st['misses'] += 1
    st['seconds'] += dt
    put(stage, version, inputs, out, dt)
    return out, False


def summary():
    return {s: dict(records=len(_load(s)), **STATS.get(s, {})) for s in sorted({p.stem for p in CACHE.glob('*.jsonl')} | set(STATS))}
