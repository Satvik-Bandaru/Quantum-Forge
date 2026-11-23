"""Disposable M-P0 observations; run from the repository root, never data/.

This is evidence, not an acceptance test that blesses current failure behavior.
"""
import json
import sqlite3
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from fastapi.testclient import TestClient
from backend.app import create_app
from backend.store import Store


def report(name, **observed):
    print(json.dumps({'probe': name, **observed}, sort_keys=True))


def insert_raw(store, run_id, document, summary=None):
    with store.connect() as db:
        db.execute('INSERT INTO experiments (id,document,summary) VALUES (?,?,?)',
                   (run_id, document, summary))


def raw_rows(store):
    with store.connect() as db:
        return db.execute('SELECT id,document,summary FROM experiments ORDER BY rowid').fetchall()


with tempfile.TemporaryDirectory(prefix='qf-mp0-adversarial-') as scratch:
    root = Path(scratch)
    cases = {
        'malformed_document': ('not JSON', None),
        'nonobject_document': ('[]', None),
        'missing_status': ('{"id":"probe"}', None),
        'incomplete_result': (json.dumps({'id': 'probe', 'status': 'completed',
                                         'kind': 'circuit', 'config': {'seed': 42},
                                         'result': {'kind': 'circuit'}}), None),
        'corrupt_summary': (json.dumps({'id': 'probe', 'status': 'completed',
                                       'kind': 'circuit', 'config': {'seed': 42},
                                       'result': None}), 'not JSON'),
    }
    for name, (document, summary) in cases.items():
        app = create_app(root / f'{name}.sqlite3', testing=True)
        with TestClient(app, raise_server_exceptions=False) as client:
            store = app.state.store
            insert_raw(store, 'probe', document, summary)
            before = raw_rows(store)
            responses = {}
            for endpoint in ('/api/history', '/api/history/probe',
                             '/api/history/probe/export?format=json',
                             '/api/history/probe/export?format=csv'):
                response = client.get(endpoint)
                responses[endpoint] = {'status': response.status_code,
                                       'body': response.text[:160]}
            report(name, responses=responses, rows_unchanged=raw_rows(store) == before,
                   health_status=client.get('/api/health').status_code)
        try:
            Store(store.path)
        except Exception as exc:
            report(name + '_restart', exception=type(exc).__name__, message=str(exc),
                   rows_unchanged=raw_rows(store) == before)
        else:
            report(name + '_restart', exception=None, rows_unchanged=raw_rows(store) == before)

    app = create_app(root / 'identifiers.sqlite3', testing=True)
    with TestClient(app) as client:
        store = app.state.store
        store.insert({'id': 'kept', 'status': 'completed', 'config': {'seed': 42}, 'result': None})
        before = raw_rows(store)
        for run_id in ('missing', "' OR 1=1 --", 'x' * 4096, '\x00'):
            identifier = quote(run_id, safe='')
            codes = [client.get(f'/api/history/{identifier}').status_code,
                     client.delete(f'/api/jobs/{identifier}').status_code,
                     client.get(f'/api/history/{identifier}/export').status_code]
            report('invalid_identifier', identifier_repr=repr(run_id[:50]),
                   statuses=codes, rows_unchanged=raw_rows(store) == before)

        operations = {
            'duplicate_insert': lambda: store.insert({'id': 'kept', 'status': 'running'}),
            'missing_update': lambda: store.update('absent', status='failed'),
            'nonfinite_insert': lambda: store.insert({'id': 'nan', 'status': 'completed', 'result': {'x': float('nan')}}),
            'nonfinite_update': lambda: store.update('kept', result={'x': float('inf')}),
        }
        for name, operation in operations.items():
            try:
                operation()
            except Exception as exc:
                report(name, exception=type(exc).__name__, rows_unchanged=raw_rows(store) == before)
            else:
                report(name, exception=None, rows_unchanged=raw_rows(store) == before)

    store = Store(root / 'old_interruption.sqlite3')
    store.insert({'id': 'old-running', 'status': 'running', 'result': None})
    for i in range(200):
        store.insert({'id': f'completed-{i}', 'status': 'completed', 'result': None})
    restarted = Store(store.path)
    report('interruption_beyond_history_limit', oldest_status=restarted.get('old-running')['status'],
           history_length=len(restarted.history()))

    app = create_app(root / 'broken_table.sqlite3', testing=True)
    with TestClient(app, raise_server_exceptions=False) as client:
        store = app.state.store
        with store.connect() as db:
            db.execute('ALTER TABLE experiments RENAME TO experiments_controlled_unavailable')
        response = client.post('/api/jobs', json={'kind': 'circuit', 'config': {}})
        report('unavailable_experiment_table', status=response.status_code, body=response.text,
               active_worker=app.state.jobs.active is not None,
               monitor_alive=app.state.jobs.thread.is_alive())
        with store.connect() as db:
            db.execute('ALTER TABLE experiments_controlled_unavailable RENAME TO experiments')
        response = client.get('/api/history')
        report('restored_table', status=response.status_code, rows=response.json())
