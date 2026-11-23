"""Read-only HTTP review reproductions; no app lifespan, DB, worker, or socket.

Run from the repository root with its existing virtual environment:
  PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/verification/v07-a-2026-11-22/http-review/repro.py
  PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/verification/v07-a-2026-11-22/http-review/repro.py --baseline
  PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/verification/v07-a-2026-11-22/http-review/repro.py --lowered-cap
  PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/verification/v07-a-2026-11-22/http-review/repro.py --baseline --lowered-cap

--baseline loads only 4e893a1's app.py into memory. Models/experiments are
unchanged between that revision and e420d4c. Dependencies remain the installed
environment, so this establishes source lineage, not historical dependency behavior.
"""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import types

parser = argparse.ArgumentParser()
parser.add_argument('--baseline', action='store_true')
parser.add_argument('--lowered-cap', action='store_true')
args = parser.parse_args()
root = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(root))
os.environ.pop('QF_ALLOW_ORIGINLESS', None)
os.environ['QF_MAX_QUBITS'] = '2' if args.lowered_cap else '12'
os.environ['QF_MAX_SHOTS'] = '8192'

from fastapi.testclient import TestClient
from pydantic import ValidationError

if args.baseline:
    source = subprocess.check_output(
        ['git', 'show', '4e893a1:backend/app.py'], cwd=root, text=True,
    )
    module = types.ModuleType('backend._review_baseline_app')
    module.__package__ = 'backend'
    module.__file__ = str(root / 'backend' / 'app.py')
    sys.modules[module.__name__] = module
    exec(compile(source, '4e893a1:backend/app.py', 'exec'), module.__dict__)
    create_app = module.create_app
else:
    from backend.app import create_app

# TestClient intentionally never enters a context manager: no lifespan startup.
# The explicit path below is never opened or created.
app = create_app(db_path='/private/tmp/quantum-forge-http-review-unused.sqlite3')
headers = {'origin': 'http://localhost:8777', 'content-type': 'application/json'}
print('source:', '4e893a1 app.py with unchanged current request models' if args.baseline else 'e420d4c working-tree source')
print('case:', 'lowered-cap' if args.lowered_cap else 'nonfinite-validation')

if args.lowered_cap:
    from backend.models import MAX_QUBITS, OptimizationRequest
    from backend.experiments import ExperimentRequest

    class StubJobs:
        def start(self, kind, config):
            # Observe acceptance without starting/persisting a real job.
            return {'kind': kind, 'config': config}

    app.state.jobs = StubJobs()
    client = TestClient(app, base_url='http://localhost:8777', raise_server_exceptions=False)
    for kind, field, schema in (
        ('optimization', 'nodes', OptimizationRequest),
        ('experiment', 'qubits', ExperimentRequest),
    ):
        response = client.post('/api/jobs', headers=headers, json={'kind': kind, 'config': {}})
        payload = response.json()['config']
        print(f'{kind}: status={response.status_code}, configured_cap={MAX_QUBITS}, accepted_{field}={payload[field]}')
        assert response.status_code == 202 and payload[field] > MAX_QUBITS
        try:
            schema(**payload)  # Same reconstruction as jobs.compute; no compute.
        except ValidationError as exc:
            error = exc.errors()[0]
            print(f'worker reconstruction: ValidationError, location={error["loc"]}, message={error["msg"]}')
        else:
            raise AssertionError('Expected worker reconstruction to reject the cap violation')
else:
    cases = [
        ('/api/apparatus/inspect', b'{"cryostat":{"elapsed_s":1e999}}', 500),
        ('/api/apparatus/inspect', b'{"cryostat":{"elapsed_s":NaN}}', 500),
        ('/api/circuits', b'{"name":"review","config":{"readout_error":1e999}}', 500),
        ('/api/jobs', b'{"kind":NaN,"config":{}}', 500),
        ('/api/jobs', b'{"kind":"circuit","config":{"readout_error":1e999}}', 422),
        ('/api/apparatus/inspect', b'{"cryostat":{"elapsed_s":"NaN"}}', 422),
    ]
    client = TestClient(app, base_url='http://localhost:8777', raise_server_exceptions=False)
    for path, body, expected in cases:
        response = client.post(path, content=body, headers=headers)
        print(f'POST {path} body={body.decode()} status={response.status_code} response={response.text}')
        assert response.status_code == expected
    raising_client = TestClient(app, base_url='http://localhost:8777', raise_server_exceptions=True)
    try:
        raising_client.post(cases[0][0], content=cases[0][1], headers=headers)
    except ValueError as exc:
        print(f'raise_server_exceptions=True: {type(exc).__name__}: {exc}')
    else:
        raise AssertionError('Expected nonfinite validation response serialization to raise')

print('lifespan/store started:', hasattr(app.state, 'store'))
assert not hasattr(app.state, 'store')
