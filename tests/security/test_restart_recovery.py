"""All-history restart recovery uses disposable databases and literal states."""
import json
import sqlite3

import pytest

from backend.record_validation import CorruptRecordError
from backend.store import Store


def rows(store):
    with store.connect() as db:
        return db.execute('SELECT rowid,id,document,summary FROM experiments ORDER BY rowid').fetchall()


def seed(store, count):
    with store.connect() as db:
        db.executemany('INSERT INTO experiments(id,document,summary) VALUES(?,?,?)', [
            (str(i), json.dumps({'id': str(i), 'status': 'completed', 'extension': [i]}, indent=1),
             None if i % 2 else json.dumps({'id': str(i), 'status': 'completed', 'summary': None}, indent=2))
            for i in range(count)
        ])


@pytest.mark.parametrize('count', [201, 513, 1025])
def test_restart_recovers_old_middle_and_new_active_rows_without_touching_completed(tmp_path, count):
    store = Store(tmp_path/'recovery.sqlite3')
    seed(store, count)
    active = {str(0), str(count//2), str(count-1)}
    with store.connect() as db:
        for i, status in zip(sorted(active), ('queued', 'running', 'queued')):
            doc = {'id': i, 'status': status, 'legacy': {'unrecognized': 17}}
            db.execute('UPDATE experiments SET document=?,summary=NULL WHERE id=?', (json.dumps(doc), i))
    before = rows(store)
    recovered = Store(store.path)
    after = rows(store)
    for old, new in zip(before, after):
        if old[1] in active:
            old_doc, new_doc = json.loads(old[2]), json.loads(new[2])
            assert new_doc['status'] == 'interrupted'
            assert new_doc['error'] == 'The local service restarted before this run finished.'
            assert isinstance(new_doc['finished_at'], str)
            assert {k:v for k,v in new_doc.items() if k not in ('status','error','finished_at')} == {k:v for k,v in old_doc.items() if k != 'status'}
            assert json.loads(new[3])['status'] == 'interrupted'
        else:
            assert new == old
    assert len(recovered.history()) == len(recovered.history(full=True)) == 200
    assert [r['id'] for r in recovered.history()] == [str(i) for i in range(count-1,count-201,-1)]
    Store(store.path)
    assert rows(store) == after  # Includes timestamps and serialized cache bytes.


@pytest.mark.parametrize('bad', ['document', 'summary', 'identity'])
def test_corruption_in_an_old_page_rolls_back_all_newer_recovery(tmp_path, bad):
    store = Store(tmp_path/'recovery.sqlite3')
    seed(store, 513)
    with store.connect() as db:
        db.execute('UPDATE experiments SET document=?,summary=NULL WHERE id=?',
                   ('{"id":"512","status":"running"}', '512'))
        if bad == 'summary':
            db.execute('UPDATE experiments SET summary=? WHERE id=?', ('private broken JSON', '0'))
        else:
            value = 'private broken JSON' if bad == 'document' else '{"id":"512","status":"queued"}'
            db.execute('UPDATE experiments SET document=? WHERE id=?', (value, '0'))
    before = rows(store)
    with pytest.raises(CorruptRecordError) as exc:
        Store(store.path)
    assert exc.value.record_id == '0'
    assert exc.value.field == ('summary' if bad == 'summary' else 'document')
    assert rows(store) == before


def test_write_failure_in_an_old_page_rolls_back_newer_page_writes(tmp_path):
    store = Store(tmp_path/'recovery.sqlite3')
    seed(store, 513)
    with store.connect() as db:
        for i in ('0','512'):
            db.execute('UPDATE experiments SET document=?,summary=NULL WHERE id=?',
                       (json.dumps({'id': i, 'status': 'running'}), i))
        db.execute("""CREATE TRIGGER reject_old_recovery BEFORE UPDATE ON experiments
          WHEN OLD.id='0' AND (SELECT document FROM experiments WHERE id='512') LIKE '%interrupted%'
          BEGIN SELECT RAISE(ABORT, 'old page write rejected'); END""")
    before = rows(store)
    with pytest.raises(sqlite3.IntegrityError, match='old page write rejected'):
        Store(store.path)
    assert rows(store) == before


def test_sparse_zero_negative_and_extreme_rowids_are_recovered(tmp_path):
    store = Store(tmp_path/'recovery.sqlite3')
    keys = [-(2**63), -10**9, -1, 0, 10**9, 2**63-1]
    keys += list(range(1, 300))
    with store.connect() as db:
        db.executemany('INSERT INTO experiments(rowid,id,document) VALUES(?,?,?)', [
            (i, str(i), json.dumps({'id': str(i), 'status': 'queued'})) for i in keys])
    Store(store.path)
    assert len(rows(store)) == len(keys)
    assert all(json.loads(row[2])['status'] == 'interrupted' for row in rows(store))


def test_empty_history_startup_is_idempotent(tmp_path):
    store = Store(tmp_path/'recovery.sqlite3')
    Store(store.path)
    assert rows(store) == []
