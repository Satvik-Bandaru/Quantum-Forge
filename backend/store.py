import json
import os
import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4

from backend.migrations import migrate
from backend.record_validation import (
    CorruptRecordError,
    decode_record,
    validate_record,
    validate_summary_metadata,
)


def now():
    return datetime.now(timezone.utc).isoformat()

class RevisionConflict(ValueError):
    """A different browser saved this workspace after it was loaded."""

class Store:
    def __init__(self, path, *, allow_migration=False):
        self.path=Path(path)
        self.max_saved_circuits=max(100, int(os.getenv('QF_MAX_SAVED_CIRCUITS', '1000')))
        self.path.parent.mkdir(parents=True,exist_ok=True)
        migrate(self.path, allow_migration=allow_migration)
        self._recover_interrupted_runs()

    def connect(self, *, timeout=10):
        return sqlite3.connect(self.path,timeout=timeout)

    def _recover_interrupted_runs(self):
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            last_rowid = None
            while True:
                # Recovery scans all records; the History display limit is separate.
                # Finish each bounded SELECT before writing on this connection.
                query = 'SELECT rowid, id, document, summary FROM experiments '
                parameters = ()
                if last_rowid is not None:
                    query += 'WHERE rowid < ? '
                    parameters = (last_rowid,)
                cursor = db.execute(query + 'ORDER BY rowid DESC LIMIT 128', parameters)
                rows = cursor.fetchall()
                cursor.close()
                if not rows:
                    break
                updates = []
                for _, record_id, raw_document, raw_summary in rows:
                    document = decode_record(raw_document, record_id)
                    if raw_summary is not None:
                        decode_record(raw_summary, record_id, 'summary')
                    if document['status'] in ('running', 'queued'):
                        document.update(status='interrupted',
                                        error='The local service restarted before this run finished.',
                                        finished_at=now())
                        updates.append(_experiment_values(document, record_id))
                # One transaction spans every page: a late failure rolls back all.
                db.executemany('UPDATE experiments SET document=?, summary=? WHERE id=?', updates)
                last_rowid = rows[-1][0]

    def insert(self,document,table='experiments'):
        if table not in ('experiments','circuits'):
            raise ValueError('Invalid table: expected experiments or circuits.')
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            if table == 'experiments':
                record_id = document.get('id') if isinstance(document, dict) else None
                db.execute('INSERT INTO experiments (document, summary, id) VALUES (?,?,?)',
                           _experiment_values(document, record_id))
            else:
                serialized=json.dumps(document,allow_nan=False)
                db.execute('INSERT INTO circuits (id,document) VALUES (?,?)',(document['id'],serialized))
                db.execute('DELETE FROM circuits WHERE rowid IN '
                           '(SELECT rowid FROM circuits ORDER BY rowid DESC LIMIT -1 OFFSET ?)',
                           (self.max_saved_circuits,))
        return document

    def get(self,run_id):
        with self.connect() as db:
            row = db.execute('SELECT id, document FROM experiments WHERE id=?', (run_id,)).fetchone()
        if row is None:
            return None
        record_id, document = row
        return decode_record(document, record_id)

    def update(self,run_id,**changes):
        return self._update(run_id,changes,timeout=10)

    def update_progress(self,run_id,progress):
        # Progress is disposable metadata: never wait for a writer while the
        # caller is responsible for supervising a live compute process.
        return self._update(run_id,{'progress':progress},timeout=0)

    def _update(self,run_id,changes,*,timeout):
        with self.connect(timeout=timeout) as db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT id, document, summary FROM experiments WHERE id=?', (run_id,)).fetchone()
            if row is None:
                raise KeyError(run_id)
            record_id, raw_document, raw_summary = row
            document = decode_record(raw_document, record_id)
            if raw_summary is not None:
                decode_record(raw_summary, record_id, 'summary')
            document.update(changes)
            db.execute('UPDATE experiments SET document=?, summary=? WHERE id=?',
                       _experiment_values(document, record_id))
        return document

    def history(self,full=False):
        with self.connect() as db:
            if full:
                rows = db.execute('SELECT id, document FROM experiments ORDER BY rowid DESC LIMIT 200')
                return [decode_record(document, record_id) for record_id, document in rows]
            # CASE prevents transferring the potentially large result for cached rows.
            rows=db.execute('SELECT id, summary, CASE WHEN summary IS NULL THEN document END '
                            'FROM experiments ORDER BY rowid DESC LIMIT 200').fetchall()
        return [decode_record(summary, record_id, 'summary') if summary is not None
                else history_document(decode_record(document, record_id))
                for record_id, summary, document in rows]

    def save_circuit(self,circuit):
        return self.insert({'id':str(uuid4()),'created_at':now(),**circuit},'circuits')

    def circuits(self):
        with self.connect() as db:
            rows=db.execute('SELECT document FROM circuits ORDER BY rowid DESC LIMIT 100').fetchall()
        return [json.loads(row[0]) for row in rows]

    def workspace(self, workspace_id):
        with self.connect() as db:
            row = db.execute('SELECT document FROM workspaces WHERE id=?', (workspace_id,)).fetchone()
        return json.loads(row[0]) if row else None

    def save_workspace(self, workspace_id, config, revision):
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT document FROM workspaces WHERE id=?', (workspace_id,)).fetchone()
            previous = json.loads(row[0]) if row else None
            current_revision = previous['revision'] if previous else 0
            if revision != current_revision:
                raise RevisionConflict('The saved apparatus changed in another session. Reload it before saving again.')
            document = {'revision': revision + 1, 'config': config, 'updated_at': now()}
            db.execute('INSERT INTO workspaces VALUES (?,?) ON CONFLICT(id) DO UPDATE SET document=excluded.document',
                       (workspace_id, json.dumps(document, allow_nan=False)))
        return document


def _experiment_values(document, record_id):
    validate_record(document, record_id)
    summary = history_document(document)
    return json.dumps(document, allow_nan=False), json.dumps(summary, allow_nan=False), record_id


def history_document(document):
    """The list representation, retaining metadata without the full result."""
    document = dict(document)
    result = document.pop('result', None)
    document['summary'] = {k: result.get(k) for k in ('runtime_s', 'qubits', 'depth', 'exact_optimum')} if result else None
    if result:
        try:
            probabilities = result.get('probabilities', [])
            amplitudes = result.get('amplitudes', [])
            bell = bool(result.get('kind') == 'circuit' and result.get('qubits') == 2
                and len(probabilities) == 4 and len(amplitudes) == 4
                and abs(probabilities[0]-.5) < 1e-8 and abs(probabilities[3]-.5) < 1e-8
                and abs(amplitudes[0][0]-amplitudes[3][0]) < 1e-8
                and abs(amplitudes[0][1]-amplitudes[3][1]) < 1e-8)
            qualities = [s['quality'] for s in result.get('solvers', [])
                         if s['algorithm'] == 'QAOA' and s.get('quality') is not None]
            best_quality = max(qualities, default=None)
        except (IndexError, KeyError, OverflowError, TypeError) as exc:
            raise CorruptRecordError(document['id'], reason='invalid_projection') from exc
        document['summary'].update(bell=bell, best_quality=best_quality)
        validate_summary_metadata(document['summary'], document['id'])
    return document
