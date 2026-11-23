"""Read-only review probes: temporary SQLite only, no scientific workers/server.

Run from the repository with:
  .venv/bin/python docs/verification/v07-a-2026-11-22/persistence-review/probes.py
  .venv/bin/python -O docs/verification/v07-a-2026-11-22/persistence-review/probes.py --optimized-guard

The progress probe holds a real SQLite writer lock for the production ten-second
busy timeout. The pipe-creation probe injects the OS resource-exhaustion error.
"""
import multiprocessing as mp
from pathlib import Path
import sqlite3
import sys
import tempfile
import threading
import time
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from backend.jobs import BusyError, JobManager
from backend.store import Store


class ControlledProcess:
    """No process is spawned; only lifecycle state is represented."""
    pid = 1

    def __init__(self):
        self.alive = True

    def is_alive(self):
        return self.alive

    def terminate(self):
        self.alive = False

    def join(self, timeout):
        pass

    def kill(self):
        self.alive = False


def progress_write_lock():
    with tempfile.TemporaryDirectory(prefix='qf-review-') as directory:
        path = Path(directory) / 'fixture.sqlite3'
        store = Store(path)
        store.insert({'id': 'progress-failure', 'status': 'running', 'result': None})
        crashed = []
        with patch('threading.excepthook', lambda args: crashed.append(
                (args.exc_type.__name__, str(args.exc_value)))):
            manager = JobManager(store, timeout_s=100)
            receiver, sender = mp.get_context('spawn').Pipe(duplex=False)
            process = ControlledProcess()
            locker = sqlite3.connect(path)
            try:
                locker.execute('BEGIN IMMEDIATE')
                with manager.lock:
                    manager.active = {'id': 'progress-failure', 'process': process,
                                      'pipe': receiver, 'started': time.monotonic()}
                    sender.send(('progress', 'Loading scientific simulator'))
                manager.thread.join(timeout=12)
                print('real SQLite progress-write failure:', {
                    'monitor_alive': manager.thread.is_alive(),
                    'thread_exception': crashed,
                    'worker_alive': process.alive,
                    'persisted_status': store.get('progress-failure')['status'],
                })
                if manager.thread.is_alive() or crashed != [('OperationalError', 'database is locked')]:
                    raise RuntimeError('Expected progress-path monitor death was not reproduced')
                try:
                    manager.start('circuit', {})
                except BusyError as exc:
                    print('subsequent start:', str(exc))
                else:
                    raise RuntimeError('Expected active slot to remain occupied')
            finally:
                locker.rollback()
                locker.close()
                manager.close()
                sender.close()


def pipe_creation_failure():
    with tempfile.TemporaryDirectory(prefix='qf-review-') as directory:
        manager = JobManager(Store(Path(directory) / 'fixture.sqlite3'))
        try:
            with patch.object(mp.get_context('spawn'), 'Pipe',
                              side_effect=OSError('Too many open files')):
                try:
                    manager.start('circuit', {})
                except OSError as exc:
                    print('injected pipe creation error:', str(exc))
            statuses = [row['status'] for row in manager.store.history()]
            print('after pipe creation error:', {
                'active': manager.active, 'persisted_statuses': statuses,
                'monitor_alive': manager.thread.is_alive(),
            })
            if manager.active is not None or statuses != ['running']:
                raise RuntimeError('Expected unowned running record was not reproduced')
        finally:
            manager.close()


def optimized_table_guard():
    if __debug__:
        raise RuntimeError('Use python -O for the optimized-guard probe')
    with tempfile.TemporaryDirectory(prefix='qf-review-') as directory:
        store = Store(Path(directory) / 'fixture.sqlite3')
        store.insert({'id': 'unknown-table-probe'},
                     table='untrusted; DROP TABLE experiments;--')
        with store.connect() as db:
            exists = bool(db.execute(
                "SELECT name FROM sqlite_master WHERE name='experiments'").fetchone())
        circuits = store.circuits()
        print('optimized table guard:', {
            'saved_circuits': circuits, 'experiments_table_exists': exists,
        })
        if circuits != [{'id': 'unknown-table-probe'}] or not exists:
            raise RuntimeError('Unexpected optimized table-guard behavior')


if __name__ == '__main__':
    if sys.argv[1:] == ['--optimized-guard']:
        optimized_table_guard()
    elif not sys.argv[1:]:
        progress_write_lock()
        pipe_creation_failure()
    else:
        raise SystemExit('Unknown arguments')
