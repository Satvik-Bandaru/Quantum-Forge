"""Validation rejects bad requests before persistence or worker startup."""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest
from fastapi.testclient import TestClient

from backend.app import create_app


ORIGIN = 'http://localhost:8777'
HEADERS = {'origin': ORIGIN, 'content-type': 'application/json'}


@pytest.fixture
def client(tmp_path):
    app = create_app(tmp_path / 'unused.sqlite3')
    # No context manager: invalid requests need no lifespan, database or worker.
    client = TestClient(app, base_url=ORIGIN, raise_server_exceptions=False)
    yield client
    client.close()
    assert not hasattr(app.state, 'store')
    assert not hasattr(app.state, 'jobs')
    assert not (tmp_path / 'unused.sqlite3').exists()


@pytest.mark.parametrize('number', ['1e999', '-1e999', 'NaN', 'Infinity', '-Infinity'])
@pytest.mark.parametrize('path,template,location,error_type', [
    ('/api/apparatus/inspect', '{"cryostat":{"elapsed_s":NUMBER}}',
     ['body', 'cryostat', 'elapsed_s'], 'finite_number'),
    ('/api/circuits', '{"name":"Invalid","config":{"readout_error":NUMBER}}',
     ['body', 'config', 'readout_error'], 'finite_number'),
    ('/api/jobs', '{"kind":NUMBER,"config":{}}', ['body', 'kind'], 'literal_error'),
    ('/api/jobs', '{"kind":"circuit","config":{"readout_error":NUMBER}}',
     ['readout_error'], 'finite_number'),
])
def test_nonfinite_request_returns_json_safe_422(client, number, path, template,
                                                location, error_type):
    response = client.post(path, content=template.replace('NUMBER', number), headers=HEADERS)
    assert response.status_code == 422, response.text
    detail = response.json()['detail']
    # Strict encoding catches any nonfinite values retained in the response.
    json.dumps(detail, allow_nan=False)
    assert len(detail) == 1
    assert set(detail[0]) == {'loc', 'msg', 'type'}
    assert detail[0]['loc'] == location
    assert detail[0]['type'] == error_type
    assert detail[0]['msg']


@pytest.mark.parametrize('path,body,location,error_type', [
    ('/api/apparatus/inspect', '{"cryostat":{"elapsed_s":"NaN"}}',
     ['body', 'cryostat', 'elapsed_s'], 'finite_number'),
    ('/api/circuits', '{"name":"Invalid","config":{"qubits":1,"gates":[{"name":"X","target":1}]}}',
     ['body', 'config'], 'value_error'),
    ('/api/jobs', '{"kind":"circuit","config":{"qubits":1,"gates":[{"name":"X","target":1}]}}',
     [], 'value_error'),
    ('/api/jobs', '{"kind":"circuit","extra":"private invalid input"}',
     ['body', 'extra'], 'extra_forbidden'),
])
def test_validation_details_preserve_location_without_input_or_context(client, path, body,
                                                                     location, error_type):
    response = client.post(path, content=body, headers=HEADERS)
    assert response.status_code == 422, response.text
    error, = response.json()['detail']
    assert set(error) == {'loc', 'msg', 'type'}
    assert error['loc'] == location
    assert error['type'] == error_type
    assert error['msg']
    assert 'private invalid input' not in response.text


def test_malformed_json_keeps_useful_422(client):
    response = client.post('/api/jobs', content='{"kind":', headers=HEADERS)
    assert response.status_code == 422, response.text
    error, = response.json()['detail']
    assert set(error) == {'loc', 'msg', 'type'}
    assert error['loc'][0] == 'body'
    assert error['type'] == 'json_invalid'
    assert error['msg']


def test_invalid_body_does_not_bypass_origin_check(client):
    response = client.post('/api/jobs', content='{"kind":NaN}',
                           headers={**HEADERS, 'origin': 'http://localhost:3000'})
    assert response.status_code == 403


@pytest.mark.parametrize('kind,field,valid_config', [
    ('optimization', 'nodes', {'nodes': 2, 'edges': [[0, 1, 1]]}),
    ('experiment', 'qubits', {'qubits': 2, 'marked_state': '10'}),
])
def test_reduced_qubit_cap_rejects_omitted_default_before_enqueue(tmp_path, kind, field,
                                                                valid_config):
    # A new interpreter is necessary because configured caps bind at import time.
    # Replace only worker submission: this test checks real HTTP/model admission,
    # while lifecycle and scientific execution have their own integration tests.
    script = '''
import json
import sys
from fastapi.testclient import TestClient
from backend.app import create_app
from backend.models import MAX_QUBITS, OptimizationRequest
from backend.experiments import ExperimentRequest

kind, valid_config, db_path = json.loads(sys.argv[1])
submitted = []
class AdmissionJobs:
    def start(self, kind, config):
        document = {'id': 'admission-only', 'kind': kind, 'config': config,
                    'status': 'running', 'created_at': '2026-11-22T00:00:00Z',
                    'finished_at': None, 'progress': 'Starting isolated CPU worker',
                    'result': None, 'error': None}
        submitted.append(document)
        return document

app = create_app(db_path)
app.state.jobs = AdmissionJobs()
client = TestClient(app, base_url='http://localhost:8777')
headers = {'origin': 'http://localhost:8777'}
invalid = client.post('/api/jobs', headers=headers, json={'kind': kind, 'config': {}})
submitted_after_invalid = len(submitted)
valid = client.post('/api/jobs', headers=headers, json={'kind': kind, 'config': valid_config})
payload = valid.json()
schema = {'optimization': OptimizationRequest, 'experiment': ExperimentRequest}[kind]
schema(**payload['config'])  # Confirm the admitted payload survives worker reconstruction.
print(json.dumps({'cap': MAX_QUBITS, 'invalid_status': invalid.status_code,
                  'invalid_body': invalid.json(), 'submitted_after_invalid': submitted_after_invalid,
                  'valid_status': valid.status_code, 'valid_body': payload,
                  'submitted_count': len(submitted), 'store_started': hasattr(app.state, 'store')}))
client.close()
'''
    db_path = tmp_path / 'unused.sqlite3'
    result = subprocess.run(
        [sys.executable, '-c', script, json.dumps([kind, valid_config, str(db_path)])],
        cwd=Path(__file__).resolve().parents[2], capture_output=True, text=True, timeout=30,
        env={**os.environ, 'QF_MAX_QUBITS': '2', 'QF_MAX_SHOTS': '8192'},
    )
    assert result.returncode == 0, result.stdout + result.stderr
    observed = json.loads(result.stdout)
    assert observed['cap'] == 2
    assert observed['invalid_status'] == 422, observed
    error, = observed['invalid_body']['detail']
    assert error['loc'] == [field]
    assert error['type'] == 'less_than_equal'
    assert observed['submitted_after_invalid'] == 0
    assert observed['valid_status'] == 202
    assert observed['valid_body']['config'][field] == 2
    assert observed['submitted_count'] == 1
    assert not observed['store_started']
    assert not db_path.exists()
