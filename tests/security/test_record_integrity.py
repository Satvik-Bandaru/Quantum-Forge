"""Exercise persisted record integrity with disposable SQLite databases."""
import json
import sqlite3

import pytest

from backend.record_validation import CorruptRecordError
from backend.store import Store


@pytest.fixture
def store(tmp_path):
    return Store(tmp_path / 'history.sqlite3')


def add_raw(store, record_id, document, summary=None):
    with store.connect() as db:
        db.execute('INSERT INTO experiments (id, document, summary) VALUES (?, ?, ?)',
                   (record_id, document, summary))


def raw_rows(store):
    with store.connect() as db:
        return db.execute('SELECT id, document, summary FROM experiments ORDER BY rowid').fetchall()


def assert_corrupt(error, record_id, field='document'):
    assert error.record_id == record_id
    assert error.field == field
    assert isinstance(error.reason, str) and error.reason


@pytest.mark.parametrize('raw', [
    '{private broken JSON',
    'null',
    '42',
    '[]',
    '{"status":"queued"}',
    '{"id":42,"status":"queued"}',
    '{"id":"","status":"queued"}',
    '{"id":"different","status":"queued"}',
    '{"id":"experiment"}',
    '{"id":"experiment","status":false}',
    '{"id":"experiment","status":""}',
    '{"id":"experiment","status":"completed","config":null}',
    '{"id":"experiment","status":"completed","config":[]}',
    '{"id":"experiment","status":"completed","result":true}',
    '{"id":"experiment","status":"completed","summary":[]}',
    '{"id":"experiment","status":"completed","extension":{"nested":[NaN]}}',
    '{"id":"experiment","status":"completed","extension":{"nested":[-Infinity]}}',
    '{"id":"experiment","status":"completed","extension":{"nested":[1e999]}}',
])
@pytest.mark.parametrize('read', [lambda s: s.get('experiment'), lambda s: s.history(full=True)],
                         ids=['detail', 'full-history'])
def test_document_reads_report_corruption_without_editing_rows(store, raw, read):
    add_raw(store, 'experiment', raw)

    with pytest.raises(CorruptRecordError) as exc:
        read(store)

    assert_corrupt(exc.value, 'experiment')
    assert 'private broken JSON' not in str(exc.value)
    assert raw_rows(store) == [('experiment', raw, None)]


@pytest.mark.parametrize('summary', [
    'private broken cache',
    'null',
    '[]',
    '{"id":"another","status":"completed"}',
    '{"id":"experiment","status":null}',
    '{"id":"experiment","status":"completed","summary":9}',
    '{"id":"experiment","status":"completed","extension":[Infinity]}',
])
def test_history_reports_corrupt_nonnull_cache_without_falling_back(store, summary):
    document = '{"id":"experiment","status":"completed"}'
    add_raw(store, 'experiment', document, summary)

    with pytest.raises(CorruptRecordError) as exc:
        store.history()

    assert_corrupt(exc.value, 'experiment', 'summary')
    assert 'private broken cache' not in str(exc.value)
    assert raw_rows(store) == [('experiment', document, summary)]


@pytest.mark.parametrize('values', [
    {'progress': {'stage': 'private'}},
    {'error': ['private']},
    {'extension': {'nested': ['\ud800']}},
    {'extension': {'\udfff': True}},
], ids=['progress-object', 'error-array', 'surrogate-value', 'surrogate-key'])
@pytest.mark.parametrize('field', ['document', 'summary'])
def test_reads_report_invalid_saved_text_and_preserve_rows(store, values, field):
    base = {'id': 'experiment', 'status': 'completed'}
    raw = json.dumps({**base, **values})
    if field == 'document':
        document, summary = raw, None
    else:
        document, summary = json.dumps(base), raw
    add_raw(store, 'experiment', document, summary)

    with pytest.raises(CorruptRecordError) as exc:
        if field == 'document':
            store.get('experiment')
        else:
            store.history()

    assert_corrupt(exc.value, 'experiment', field)
    assert 'private' not in str(exc.value)
    assert raw_rows(store) == [('experiment', document, summary)]


def test_preserves_nullable_and_unicode_text(store):
    document = {'id': 'legacy', 'status': 'completed', 'progress': None, 'error': 'Déjà vu',
                'extension': {'🧪': '光'}}
    summary = {**document, 'progress': 'Étape 🧪', 'error': None}
    add_raw(store, 'legacy', json.dumps(document), json.dumps(summary))

    assert store.get('legacy') == document
    assert store.history() == [summary]


@pytest.mark.parametrize('metadata', [
    {'runtime_s': 'bad'},
    {'qubits': [2]},
    {'depth': False},
    {'exact_optimum': {}},
    {'best_quality': '1'},
    {'bell': 1},
    {'bell': None},
])
def test_history_reports_wrong_known_summary_metadata_shapes(store, metadata):
    document = '{"id":"experiment","status":"completed"}'
    summary = json.dumps({'id': 'experiment', 'status': 'completed', 'summary': metadata})
    add_raw(store, 'experiment', document, summary)

    with pytest.raises(CorruptRecordError) as exc:
        store.history()

    assert_corrupt(exc.value, 'experiment', 'summary')
    assert raw_rows(store) == [('experiment', document, summary)]


def test_history_retains_nullable_metadata_and_unknown_summary_extensions(store):
    document = 'broken document'
    summary = {'id': 'legacy', 'status': 'completed', 'summary': {
        'runtime_s': None, 'qubits': 2, 'depth': None, 'exact_optimum': 0, 'best_quality': None,
        'bell': False, 'extension': ['future'],
    }}
    add_raw(store, 'legacy', document, json.dumps(summary))

    assert store.history() == [summary]


def test_excessively_nested_json_has_a_typed_failure(store):
    document = '{"id":"experiment","status":"completed","extension":' + '[' * 2000 + '0' + ']' * 2000 + '}'
    add_raw(store, 'experiment', document)

    with pytest.raises(CorruptRecordError) as exc:
        store.get('experiment')

    assert_corrupt(exc.value, 'experiment')
    assert raw_rows(store) == [('experiment', document, None)]


def test_cached_history_is_independent_of_an_invalid_document(store):
    document = 'broken document'
    summary = '{ "id": "experiment", "status": "future_status", "extension": [] }'
    add_raw(store, 'experiment', document, summary)

    assert store.history() == [{'id': 'experiment', 'status': 'future_status', 'extension': []}]
    assert raw_rows(store) == [('experiment', document, summary)]


def test_null_cache_projection_preserves_legacy_fields_without_backfilling(store):
    document = '{ "id": "legacy", "status": "future_status", "extension": {"enabled": true} }'
    add_raw(store, 'legacy', document)

    assert store.history() == [
        {'id': 'legacy', 'status': 'future_status', 'extension': {'enabled': True}, 'summary': None},
    ]
    assert store.get('legacy') == json.loads(document)
    assert raw_rows(store) == [('legacy', document, None)]


@pytest.mark.parametrize('result', [
    {'runtime_s': 'bad'},
    {'solvers': [{'quality': 1}]},
    {'solvers': None},
    {'solvers': [{'algorithm': 'QAOA', 'quality': 1}, {'algorithm': 'QAOA', 'quality': 'bad'}]},
    {'kind': 'circuit', 'qubits': 2, 'probabilities': [.5, 0, 0, .5],
     'amplitudes': [[.707], [0], [0], [.707]]},
])
def test_null_cache_summary_projection_reports_unusable_result_as_document_error(store, result):
    document = json.dumps({'id': 'experiment', 'status': 'completed', 'result': result})
    add_raw(store, 'experiment', document)

    with pytest.raises(CorruptRecordError) as exc:
        store.history()

    assert_corrupt(exc.value, 'experiment')
    assert raw_rows(store) == [('experiment', document, None)]


@pytest.mark.parametrize('document', [
    {'id': '', 'status': 'queued'},
    {'id': 42, 'status': 'queued'},
    {'id': 'experiment', 'status': 42},
    {'id': 'experiment', 'extension': []},
    {'id': 'experiment', 'status': 'queued', 'extension': [float('nan')]},
])
def test_insert_rejects_invalid_document_before_writing(store, document):
    with pytest.raises(CorruptRecordError) as exc:
        store.insert(document)

    assert_corrupt(exc.value, document['id'])
    assert raw_rows(store) == []


@pytest.mark.parametrize('changes', [{'id': 'different'}, {'status': []}, {'summary': 1}])
def test_update_does_not_write_an_invalid_document(store, changes):
    store.insert({'id': 'experiment', 'status': 'queued'})
    store.insert({'id': 'different', 'status': 'completed'})
    before = raw_rows(store)

    with pytest.raises(CorruptRecordError) as exc:
        store.update('experiment', **changes)

    assert_corrupt(exc.value, 'experiment')
    assert raw_rows(store) == before


def test_update_does_not_repair_a_mismatched_identity(store):
    add_raw(store, 'experiment', '{"id":"different","status":"queued"}')
    before = raw_rows(store)

    with pytest.raises(CorruptRecordError) as exc:
        store.update('experiment', id='experiment')

    assert_corrupt(exc.value, 'experiment')
    assert raw_rows(store) == before


def test_update_does_not_replace_a_corrupt_cache(store):
    add_raw(store, 'experiment', '{"id":"experiment","status":"queued"}',
            '{"id":"different","status":"queued"}')
    before = raw_rows(store)

    with pytest.raises(CorruptRecordError) as exc:
        store.update('experiment', status='completed')

    assert_corrupt(exc.value, 'experiment', 'summary')
    assert raw_rows(store) == before


def test_lookup_validates_document_against_actual_sqlite_key(store):
    store.insert({'id': '123', 'status': 'queued'})

    # SQLite TEXT affinity permits numeric selectors to match the string key.
    assert store.get(123) == {'id': '123', 'status': 'queued'}
    assert store.update(123, status='completed') == {'id': '123', 'status': 'completed'}


def test_startup_recovery_cannot_overwrite_a_completed_run_named_by_a_mismatched_document(store):
    add_raw(store, 'completed', '{ "id": "completed", "status": "completed" }')
    add_raw(store, 'mismatch', '{ "id": "completed", "status": "queued" }')
    before = raw_rows(store)

    with pytest.raises(CorruptRecordError) as exc:
        Store(store.path)

    assert_corrupt(exc.value, 'mismatch')
    assert raw_rows(store) == before


@pytest.mark.parametrize(('document', 'summary', 'field'), [
    ('broken JSON', None, 'document'),
    ('{"id":"bad","status":"queued","result":{"runtime_s":"bad"}}', None, 'document'),
    ('{"id":"bad","status":"queued","result":{"solvers":[null]}}', None, 'document'),
    ('{"id":"bad","status":"running"}', '{"id":"another","status":"running"}', 'summary'),
    ('{"id":"bad","status":"completed"}', '{"id":"bad","status":false}', 'summary'),
])
def test_startup_recovery_preserves_earlier_records_when_later_validation_fails(
    store, document, summary, field
):
    add_raw(store, 'bad', document, summary)
    add_raw(store, 'ready', '{ "id": "ready", "status": "running" }')
    before = raw_rows(store)

    with pytest.raises(CorruptRecordError) as exc:
        Store(store.path)

    assert_corrupt(exc.value, 'bad', field)
    assert raw_rows(store) == before


def test_startup_recovery_rolls_back_earlier_updates_on_sql_failure(store):
    add_raw(store, 'second', '{ "id": "second", "status": "queued" }')
    add_raw(store, 'first', '{ "id": "first", "status": "running" }',
            '{ "id": "first", "status": "running", "summary": null }')
    before = raw_rows(store)
    with store.connect() as db:
        # Fail on the later write, after the earlier SQL update has taken effect.
        db.execute("""CREATE TRIGGER stop_recovery BEFORE UPDATE ON experiments
                      WHEN OLD.id = 'second' AND
                           (SELECT document FROM experiments WHERE id = 'first') LIKE '%interrupted%'
                      BEGIN SELECT RAISE(ABORT, 'injected recovery write failure'); END""")

    with pytest.raises(sqlite3.IntegrityError, match='injected recovery write failure'):
        Store(store.path)

    assert raw_rows(store) == before


def test_startup_interrupts_only_exact_active_statuses_while_history_remains_latest_200(store):
    add_raw(store, 'outside', '{ "id": "outside", "status": "running" }')
    add_raw(store, 'inside', '{ "id": "inside", "status": "queued", "extension": ["old"] }')
    with store.connect() as db:
        db.executemany('INSERT INTO experiments (id, document) VALUES (?, ?)', [
            (f'inactive-{i}', json.dumps({'id': f'inactive-{i}', 'status': 'Running'}, indent=1))
            for i in range(197)
        ])
    add_raw(store, 'completed', '{ "id": "completed", "status": "completed" }',
            '{ "id": "completed", "status": "completed", "summary": null }')
    add_raw(store, 'newest', '{ "id": "newest", "status": "running", "result": null }')
    before = raw_rows(store)

    recovered = Store(store.path)
    inside = recovered.get('inside')
    newest = recovered.get('newest')

    assert inside['status'] == newest['status'] == 'interrupted'
    assert inside['extension'] == ['old']
    assert 'config' not in inside and 'result' not in inside
    assert newest['result'] is None
    assert inside['finished_at'] and newest['finished_at']
    assert inside['error'] == 'The local service restarted before this run finished.'
    assert recovered.get('outside')['status'] == 'interrupted'
    assert raw_rows(store)[2:-1] == before[2:-1]
    history = recovered.history()
    assert len(history) == 200
    assert (history[0]['id'], history[0]['status']) == ('newest', 'interrupted')
    assert (history[-1]['id'], history[-1]['status']) == ('inside', 'interrupted')
