"""Malformed saved-history fixtures never use or repair the owner's database."""
import json

import pytest
from fastapi.testclient import TestClient

from backend.app import create_app


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path / 'history.sqlite3', testing=True),
                    raise_server_exceptions=False) as client:
        yield client


def insert_raw(client, document, summary=None, record_id='probe'):
    with client.app.state.store.connect() as db:
        db.execute('INSERT INTO experiments (id,document,summary) VALUES (?,?,?)',
                   (record_id, document, summary))


def raw_rows(client):
    with client.app.state.store.connect() as db:
        return db.execute('SELECT id,document,summary FROM experiments ORDER BY rowid').fetchall()


def assert_corrupt(response, field='document'):
    assert response.status_code == 500
    assert response.headers['content-type'].startswith('application/json')
    body = response.json()
    assert body['error_code'] == 'corrupt_record'
    assert body['record_id'] == 'probe'
    assert body['field'] == field
    assert isinstance(body['detail'], str) and body['detail']
    assert 'PRIVATE_PAYLOAD' not in response.text


@pytest.mark.parametrize('raw', [
    'PRIVATE_PAYLOAD: not json', '[]', 'null', '{}',
    '{"id":"probe"}', '{"id":"other","status":"completed"}',
    '{"id":"probe","status":1}',
    '{"id":"probe","status":"completed","config":[]}',
    '{"id":"probe","status":"completed","result":[]}',
    '{"id":"probe","status":"completed","extra":NaN}',
    '{"id":"probe","status":"completed","extra":1e999}',
])
def test_bad_document_all_read_paths_are_controlled_and_preserved(client, raw):
    insert_raw(client, raw)
    before = raw_rows(client)
    for path in ('/api/history', '/api/history/probe', '/api/jobs/probe',
                 '/api/history/probe/export?format=json', '/api/history/probe/export?format=csv'):
        assert_corrupt(client.get(path))
        assert raw_rows(client) == before
    assert client.get('/api/health').status_code == 200


@pytest.mark.parametrize('summary', ['PRIVATE_PAYLOAD', '[]', '"string"', 'null',
    '{"id":"other","status":"completed"}',
    '{"id":"probe","status":"completed","summary":{"runtime_s":"bad"}}'])
def test_bad_cached_summary_is_not_ignored_or_rebuilt(client, summary):
    document = {'id': 'probe', 'status': 'completed', 'result': None}
    insert_raw(client, json.dumps(document), summary)
    before = raw_rows(client)
    assert_corrupt(client.get('/api/history'), 'summary')
    assert client.get('/api/history/probe').json() == document
    assert raw_rows(client) == before


def test_valid_cache_remains_independent_of_unreadable_document(client):
    summary = {'id': 'probe', 'status': 'completed', 'summary': None, 'legacy_extra': 17}
    insert_raw(client, 'PRIVATE_PAYLOAD', json.dumps(summary))
    before = raw_rows(client)
    assert client.get('/api/history').json() == [summary]
    assert_corrupt(client.get('/api/history/probe'))
    assert raw_rows(client) == before


@pytest.mark.parametrize('kind', ['circuit', 'machine', 'experiment', 'qubo',
                                  'optimization', 'physics', 'photonics', 'connected', 'research'])
def test_incomplete_known_result_has_controlled_detail_and_csv_error(client, kind):
    document = {'id': 'probe', 'status': 'completed', 'kind': kind,
                'config': {'seed': 42}, 'result': {'kind': kind}}
    insert_raw(client, json.dumps(document))
    before = raw_rows(client)
    assert_corrupt(client.get('/api/history/probe'))
    assert_corrupt(client.get('/api/jobs/probe'))
    assert_corrupt(client.get('/api/history/probe/export?format=csv'))
    # Valid envelopes can still be downloaded as JSON evidence, without repair.
    assert client.get('/api/history/probe/export?format=json').json() == document
    assert raw_rows(client) == before


@pytest.mark.parametrize('status', ['running', 'queued', 'failed', 'cancelled', 'legacy_unknown'])
def test_no_result_and_legacy_extensions_remain_readable(client, status):
    document = {'id': 'probe', 'status': status, 'result': None, 'legacy_extra': {'x': 17}}
    insert_raw(client, json.dumps(document))
    before = raw_rows(client)
    assert client.get('/api/history/probe').json() == document
    assert client.get('/api/history/probe/export?format=json').json() == document
    assert client.get('/api/history').json()[0]['legacy_extra'] == {'x': 17}
    assert raw_rows(client) == before


def test_missing_record_only_is_404(client):
    for path in ('/api/history/absent', '/api/jobs/absent',
                 '/api/history/absent/export?format=json', '/api/history/absent/export?format=csv'):
        assert client.get(path).status_code == 404


def circuit_record():
    return {'id': 'probe', 'kind': 'circuit', 'status': 'completed', 'config': {'seed': 42},
            'result': {'kind': 'circuit', 'probabilities': [.5, .5], 'amplitudes': [[.707, 0], [.707, 0]],
                       'qubits': 1, 'depth': 1, 'shots': 128, 'seed': 42, 'counts': {'0': 64, '1': 64},
                       'bloch': [[1, 0, 0]],
                       'versions': {'qiskit-aer': 'legacy-version'}, 'backend': 'saved simulator',
                       'runtime_s': .01, 'limitations': []}}


@pytest.mark.parametrize('field,value', [('amplitudes', [[1, 0]]), ('amplitudes', [[1], [0]]),
    ('probabilities', 'bad'), ('qubits', True), ('counts', []), ('versions', {}), ('runtime_s', 'bad')])
def test_partial_circuit_arrays_and_scalar_types_fail_before_csv_serialization(client, field, value):
    document = circuit_record()
    document['result'][field] = value
    insert_raw(client, json.dumps(document))
    before = raw_rows(client)
    assert_corrupt(client.get('/api/history/probe/export?format=csv'))
    assert raw_rows(client) == before


def test_complete_saved_circuit_preserves_json_and_csv(client):
    document = circuit_record()
    document['config']['old_extension'] = {'do_not_default': None}
    insert_raw(client, json.dumps(document))
    before = raw_rows(client)
    assert client.get('/api/history/probe').json() == document
    assert client.get('/api/history/probe/export?format=json').json() == document
    response = client.get('/api/history/probe/export?format=csv')
    assert response.status_code == 200 and 'amplitude_real' in response.text
    assert 'old_extension' in response.text
    assert raw_rows(client) == before


@pytest.mark.parametrize('kind,result', [
    ('research', {'kind': 'research', 'probabilities': {'0': 1}, 'counts': {}}),
    ('connected', {'kind': 'connected', 'series': []}),
    ('qubo', {'kind': 'qubo', 'solvers': [None]}),
    ('optimization', {'kind': 'optimization', 'solvers': ['bad']}),
])
def test_partial_non_circuit_exports_are_controlled(client, kind, result):
    insert_raw(client, json.dumps({'id': 'probe', 'status': 'completed', 'kind': kind,
                                  'config': {'seed': 42}, 'result': result}))
    before = raw_rows(client)
    assert_corrupt(client.get('/api/history/probe/export?format=csv'))
    assert raw_rows(client) == before


@pytest.mark.parametrize('record_id', [None, b'PRIVATE_PAYLOAD'])
def test_invalid_sqlite_identifier_still_has_a_safe_json_error(client, record_id):
    insert_raw(client, '{"id":"probe","status":"completed"}', record_id=record_id)
    before = raw_rows(client)
    response = client.get('/api/history')
    assert response.status_code == 500
    assert response.json()['error_code'] == 'corrupt_record'
    assert response.json()['record_id'] is None
    assert 'PRIVATE_PAYLOAD' not in response.text
    assert raw_rows(client) == before


@pytest.mark.parametrize('kind,result', [
    ('research', {'kind': 'research', 'experiment': 'single_photon_mzi', 'shots': 128, 'seed': 42,
                  'probabilities': {'0': 1}, 'counts': {}}),
    ('connected', {'kind': 'connected', 'backend': 'legacy', 'shots': 128, 'metrics': [],
                   'series': [{'x': 0, 'probability': .5}, {'x': 1, 'unexpected': .5}]}),
    ('qubo', {'kind': 'qubo', 'qubits': 2, 'exact_energy': 0, 'solvers':
              [{'algorithm': 'QAOA', 'runtime_s': .1, 'energy': 0, 'gap': 0, 'solution': None}]}),
    ('optimization', {'kind': 'optimization', 'problem': 'maxcut', 'exact_optimum': 1,
                      'solvers': [{'algorithm': 'QAOA', 'runtime_s': 'bad'}]}),
])
def test_inconsistent_structures_with_valid_common_metadata_are_controlled(client, kind, result):
    result.update(runtime_s=.1, versions={'legacy': '1'}, limitations=[])
    insert_raw(client, json.dumps({'id': 'probe', 'status': 'completed', 'kind': kind,
                                  'config': {'seed': 42}, 'result': result}))
    before = raw_rows(client)
    assert_corrupt(client.get('/api/history/probe'))
    assert_corrupt(client.get('/api/history/probe/export?format=csv'))
    assert raw_rows(client) == before


def test_csv_uses_result_kind_when_legacy_envelope_omits_kind(client):
    document = circuit_record()
    del document['kind']
    insert_raw(client, json.dumps(document))
    before = raw_rows(client)
    response = client.get('/api/history/probe/export?format=csv')
    assert response.status_code == 200
    assert 'Circuit simulation' in response.text
    assert raw_rows(client) == before


@pytest.mark.parametrize('status', ['failed', 'running', 'cancelled', 'completed'])
def test_no_result_csv_reports_unavailable_without_fabricating_solver_evidence(client, status):
    document = {'id': 'probe', 'kind': 'research', 'status': status,
                'config': {'seed': 42}, 'result': None}
    insert_raw(client, json.dumps(document))
    before = raw_rows(client)
    response = client.get('/api/history/probe/export?format=csv')
    assert response.status_code == 409
    assert response.json()['error_code'] == 'result_unavailable'
    assert 'Circuit simulation' not in response.text
    assert client.get('/api/history/probe/export?format=json').json() == document
    assert raw_rows(client) == before


@pytest.mark.parametrize('kind', ['connected', 'qubo', 'optimization'])
def test_csv_reserved_metadata_cannot_be_overwritten_by_result_extensions(client, kind):
    import csv
    import io
    result = {'kind': kind, 'runtime_s': .1, 'versions': {}, 'limitations': []}
    extensions = {'id': 'unrelated', 'kind': 'unrelated', 'run_status': 'unrelated',
                  'status': 'unrelated', 'problem': 'unrelated', 'created_at': 'unrelated'}
    if kind == 'connected':
        result.update(backend='saved backend', shots=128, metrics=[],
                      series=[{'time_us': 1, 'ideal_p1': .5, **extensions}])
    elif kind == 'qubo':
        result.update(qubits=1, exact_energy=0, solvers=[{'algorithm': 'saved solver',
            'runtime_s': .1, 'solution': [0], 'energy': 0, 'gap': 0, **extensions}])
    else:
        result.update(problem='maxcut', exact_optimum=1, solvers=[{'algorithm': 'saved solver',
            'runtime_s': .1, 'quality': 1, 'feasible': True, 'objective': 1,
            'solution': [0, 1], **extensions}])
    document = {'id': 'probe', 'kind': kind, 'status': 'completed', 'created_at': 'saved date',
                'finished_at': None, 'config': {'seed': 42}, 'result': result}
    insert_raw(client, json.dumps(document))
    before = raw_rows(client)
    response = client.get('/api/history/probe/export?format=csv')
    assert response.status_code == 200
    row = next(csv.DictReader(io.StringIO(response.text)))
    assert row['id'] == 'probe'
    if kind == 'qubo':
        assert row['kind'] == kind and row['status'] == 'completed'
        assert row['created_at'] == 'saved date'
    elif kind == 'optimization':
        assert row['run_status'] == 'completed' and row['problem'] == 'maxcut'
    else:
        assert row['kind'] == kind
    assert raw_rows(client) == before
    assert client.get('/api/history/probe/export?format=json').json() == document


@pytest.mark.parametrize('format', ['json', 'csv'])
def test_unicode_record_id_has_safe_download_header(client, format):
    document = circuit_record()
    document['id'] = 'older-Ω'
    insert_raw(client, json.dumps(document), record_id=document['id'])
    before = raw_rows(client)
    response = client.get(f'/api/history/{document["id"]}/export?format={format}')
    assert response.status_code == 200
    assert "filename*=UTF-8''" in response.headers['content-disposition']
    assert '%CE%A9' in response.headers['content-disposition']
    assert raw_rows(client) == before
