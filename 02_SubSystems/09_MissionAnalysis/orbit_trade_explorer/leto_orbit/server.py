"""Local web app: serves orbit_trade_explorer.html and a small JSON API that runs the optimizer live.

  GET  /                      the UI
  GET  /api/config            assumptions, variables, gates, architectures, defaults, sources
  POST /api/run               {config, fidelity} -> {job_id, cached}
  GET  /api/job/<id>?since=n  live log events, progress and (when done) the result
  POST /api/evaluate          {config, arch, design, fidelity} -> one evaluated design (what-if)
  GET  /api/runs              stored runs;  GET /api/runs/<run_key>  one stored run
Only listens on localhost.
"""
import json
import math
import threading
import time
import traceback
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import numpy as np

from . import assumptions as AS
from . import optimizer as OPT
from .architectures import ARCHITECTURES
from .evaluate import evaluate
from .models.hardware import DETECTORS, STAR_TRACKERS
from .paths import UI
from .sources import SOURCES

JOBS = {}


def _clean(o):
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        f = float(o)
        return f if math.isfinite(f) else None
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.ndarray):
        return _clean(o.tolist())
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def config_payload():
    return dict(assumptions=AS.ASSUMPTIONS, variables=AS.VARIABLES, gates=AS.GATES, not_applied=AS.NOT_APPLIED,
                architectures=ARCHITECTURES, defaults=AS.defaults(), sources=SOURCES, detectors=DETECTORS,
                star_trackers=STAR_TRACKERS)


class Job:
    def __init__(self, cfg, fidelity):
        self.id = uuid.uuid4().hex[:12]
        self.events, self.state, self.result, self.error = [], 'running', None, None
        self.progress = {}
        self.t0 = time.time()
        self.lock = threading.Lock()
        self.cfg, self.fidelity = cfg, fidelity

    def emit(self, kind, arch, text, data=None):
        with self.lock:
            self.events.append(dict(i=len(self.events), t=round(time.time() - self.t0, 1), arch=arch, kind=kind,
                                    text=text, data=_clean(data) if data else None))
            if arch:
                p = self.progress.setdefault(arch, dict(phase='', evals=0, best_cost=None, best_feasible=False))
                if kind == 'phase':
                    p['phase'] = text
                if kind == 'eval' and data:
                    p['evals'] = data.get('n', p['evals'])
                    if data.get('best_cost') is not None:
                        p['best_cost'], p['best_feasible'] = data['best_cost'], True

    def run(self):
        try:
            opt = OPT.Optimizer(self.cfg, self.fidelity, emit=self.emit)
            self.result = _clean(opt.run())
            self.state = 'done'
        except Exception as e:  # noqa: BLE001
            self.error = f'{type(e).__name__}: {e}'
            self.emit('note', None, 'ERROR ' + self.error + '\n' + traceback.format_exc())
            self.state = 'error'


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype='application/json'):
        data = body if isinstance(body, bytes) else json.dumps(_clean(body)).encode()
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(data)

    def _body(self):
        n = int(self.headers.get('Content-Length') or 0)
        return json.loads(self.rfile.read(n) or b'{}')

    def do_GET(self):
        u = urlparse(self.path)
        try:
            if u.path in ('/', '/index.html', '/orbit_trade_explorer.html'):
                return self._send(200, UI.read_bytes(), 'text/html; charset=utf-8')
            if u.path == '/api/config':
                return self._send(200, config_payload())
            if u.path.startswith('/api/job/'):
                j = JOBS.get(u.path.rsplit('/', 1)[1])
                if not j:
                    return self._send(404, dict(error='unknown job'))
                since = int(parse_qs(u.query).get('since', ['0'])[0])
                with j.lock:
                    ev = j.events[since:]
                    prog = json.loads(json.dumps(j.progress))
                out = dict(state=j.state, error=j.error, events=ev, progress=prog)
                if j.state == 'done':
                    out['result'] = j.result
                return self._send(200, out)
            if u.path == '/api/runs':
                return self._send(200, OPT.list_runs())
            if u.path.startswith('/api/runs/'):
                r = OPT.load_run(u.path.rsplit('/', 1)[1])
                return self._send(200, r) if r else self._send(404, dict(error='unknown run'))
            return self._send(404, dict(error='not found'))
        except Exception as e:  # noqa: BLE001
            return self._send(500, dict(error=f'{type(e).__name__}: {e}'))

    def do_POST(self):
        u = urlparse(self.path)
        try:
            b = self._body()
            if u.path == '/api/run':
                cfg = AS.merged(b.get('config'))
                fid = b.get('fidelity', 'screen')
                cached = OPT.load_run(OPT.Optimizer(cfg, fid).key()) is not None
                j = Job(cfg, fid)
                JOBS[j.id] = j
                threading.Thread(target=j.run, daemon=True).start()
                return self._send(200, dict(job_id=j.id, cached=cached))
            if u.path == '/api/evaluate':
                cfg = AS.merged(b.get('config'))
                r = evaluate(b['design'], b['arch'], cfg, fidelity=b.get('fidelity', 'screen'))
                return self._send(200, r)
            return self._send(404, dict(error='not found'))
        except Exception as e:  # noqa: BLE001
            return self._send(500, dict(error=f'{type(e).__name__}: {e}'))


def serve(port=8765):
    srv = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    print(f'LETO orbit trade optimizer: open http://localhost:{port}  (Ctrl+C to stop)', flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
