"""Deterministic worker lifecycle races, with real pipes and temporary SQLite."""
import multiprocessing as mp
from multiprocessing.connection import Connection
import os
import sqlite3
import threading
import time

import pytest

from backend import jobs
from backend.jobs import BusyError, JobManager
from backend.store import Store


class ControlledProcess:
    """Hold the OS wait boundary open so competing requests can be exercised."""
    def __init__(self, *, target, args, daemon):
        self.join_entered = threading.Event()
        self.release_join = threading.Event()
        self.alive = False
        self.killed = False
        self.block_at = 'join'
        self.pid = None
        self.send = args[0]
        self.sender = None
        self.closed = False

    def start(self):
        self.sender = Connection(os.dup(self.send.fileno()), readable=False)
        self.pid = 1
        self.alive = True

    def is_alive(self):
        return self.alive

    def terminate(self):
        pass  # Force escalation to kill after the first join.

    def join(self, timeout):
        assert self.pid is not None, 'cannot join a process before it is started'
        if not self.killed and self.block_at == 'join':
            self.join_entered.set()
            assert self.release_join.wait(5), 'test did not release the controlled process'

    def kill(self):
        if self.block_at == 'kill':
            self.join_entered.set()
            assert self.release_join.wait(5), 'test did not release controlled kill'
        self.killed = True
        self.alive = False
        self.sender.close()

    def close(self):
        assert not self.alive
        self.closed = True


@pytest.fixture
def controlled_manager(tmp_path, monkeypatch):
    context = mp.get_context('spawn')
    monkeypatch.setattr(context, 'Process', ControlledProcess)
    # Memory observations are covered with actual spawned workers in test_api.py.
    monkeypatch.setattr(jobs.psutil, 'Process', lambda pid: type('Memory', (), {
        'memory_info': lambda self: type('RSS', (), {'rss': 0})()
    })())
    manager = JobManager(Store(tmp_path / 'jobs.sqlite3'), timeout_s=.01)
    yield manager
    if manager.active and manager.active['process']:
        manager.active['process'].release_join.set()
    manager.close()


@pytest.mark.parametrize('block_at', ['join', 'kill'])
def test_cancel_during_watchdog_termination_does_not_block_or_release_slot(controlled_manager, block_at):
    manager = controlled_manager
    with manager.lock:
        first = manager.start('circuit', {})
        old_job = manager.active
        process = old_job['process']
        process.block_at = block_at
    assert process.join_entered.wait(2)
    done = threading.Event()
    outcomes = {}

    def competing_requests():
        outcomes['cancel'] = manager.cancel(first['id'])
        try:
            manager.start('circuit', {})
        except BusyError:
            outcomes['busy'] = True
        done.set()

    contender = threading.Thread(target=competing_requests, daemon=True)
    contender.start()
    try:
        assert done.wait(1), 'cancel/start blocked behind worker join'
        assert outcomes['cancel']['status'] == 'running'
        assert outcomes['busy'] is True
        assert manager.store.get(first['id'])['finished_at'] is None
    finally:
        process.release_join.set()
        contender.join(2)
    deadline = time.monotonic() + 2
    while manager.store.get(first['id'])['status'] == 'running' and time.monotonic() < deadline:
        time.sleep(.01)
    persisted = manager.store.get(first['id'])
    assert persisted['status'] == 'timed_out'
    assert persisted['finished_at']
    assert process.killed
    # Cancellation cannot overwrite a terminal result or dispose of the next job.
    manager.timeout_s = 100
    second = manager.start('circuit', {})
    manager.finish('failed', job=old_job, error='stale monitor decision')
    assert manager.cancel(first['id']) == persisted
    assert manager.active['id'] == second['id']
    manager.active['process'].release_join.set()
    assert manager.cancel(second['id'])['status'] == 'cancelled'


def test_closed_manager_rejects_start_without_persisting_or_spawning(controlled_manager):
    manager = controlled_manager
    manager.close()
    manager.close()
    with pytest.raises(BusyError, match='closed'):
        manager.start('circuit', {})
    assert manager.store.history() == []


def wait_for_status(manager, job_id, status):
    deadline = time.monotonic() + 2
    while time.monotonic() < deadline:
        document = manager.store.get(job_id)
        if document['status'] == status:
            return document
        time.sleep(.01)
    assert manager.store.get(job_id)['status'] == status


def test_transient_terminal_persistence_failure_retries_original_result(controlled_manager, monkeypatch):
    import sqlite3

    manager = controlled_manager
    manager.timeout_s = 100
    job = manager.start('circuit', {})
    manager.active['process'].release_join.set()
    update = manager.store.update
    failed = threading.Event()

    def fail_once(run_id, **changes):
        if not failed.is_set():
            failed.set()
            raise sqlite3.OperationalError('temporary database lock')
        return update(run_id, **changes)

    monkeypatch.setattr(manager.store, 'update', fail_once)
    manager.finish('completed', result={'kind': 'circuit', 'answer': 42})
    assert failed.is_set()
    result = wait_for_status(manager, job['id'], 'completed')
    assert result['result'] == {'kind': 'circuit', 'answer': 42}
    with manager.lock:
        assert manager.active is None
    assert manager.thread.is_alive()


@pytest.mark.parametrize('field', ['document', 'summary'])
def test_corrupt_terminal_record_releases_slot_after_cleanup(controlled_manager, caplog, field):
    manager = controlled_manager
    manager.timeout_s = 100
    run = manager.start('circuit', {})
    run_id = run['id']
    job = manager.active
    process = job['process']
    process.release_join.set()
    private_text = 'private corrupted row'
    select = 'SELECT document, summary FROM experiments WHERE id=?'
    update = 'UPDATE experiments SET document=?, summary=? WHERE id=?'
    with manager.store.connect() as db:
        original = db.execute(select, (run_id,)).fetchone()
        if field == 'document':
            corrupt = private_text, original[1]
        else:
            corrupt = original[0], private_text
        db.execute(update, (*corrupt, run_id))

    try:
        manager.finish('completed', result={'kind': 'circuit', 'answer': 42})

        assert process.closed
        assert job['pipe'].closed and job['sender'].closed
        with manager.store.connect() as db:
            assert db.execute(select, (run_id,)).fetchone() == corrupt
        with manager.lock:
            assert manager.active is None
        assert run_id in caplog.text and 'corrupt' in caplog.text
        assert private_text not in caplog.text
        assert 'will retry' not in caplog.text
        assert manager.thread.is_alive()
        complete_next_job(manager)
    finally:
        # A failing regression run must let the fixture shut down its monitor.
        if manager.active is job:
            with manager.store.connect() as db:
                db.execute(update, (*original, run_id))


@pytest.mark.parametrize('method', ['terminate', 'join', 'kill'])
def test_cleanup_error_retries_without_releasing_live_worker(controlled_manager, monkeypatch, method):
    manager = controlled_manager
    manager.timeout_s = 100
    job = manager.start('circuit', {})
    process = manager.active['process']
    process.release_join.set()
    original = getattr(process, method)
    recovered = threading.Event()

    def unavailable(*args, **kwargs):
        if not recovered.is_set():
            raise OSError('temporary process cleanup failure')
        return original(*args, **kwargs)

    monkeypatch.setattr(process, method, unavailable)
    assert manager.cancel(job['id'])['status'] == 'running'
    assert process.is_alive()
    with pytest.raises(BusyError):
        manager.start('circuit', {})
    recovered.set()
    assert wait_for_status(manager, job['id'], 'cancelled')['finished_at']
    assert not process.is_alive()
    assert manager.thread.is_alive()


def test_kill_without_confirmed_exit_keeps_slot_until_retry(controlled_manager, monkeypatch):
    manager = controlled_manager
    manager.timeout_s = 100
    job = manager.start('circuit', {})
    process = manager.active['process']
    process.release_join.set()
    kill = process.kill
    may_exit = threading.Event()
    monkeypatch.setattr(process, 'kill', lambda: kill() if may_exit.is_set() else None)
    assert manager.cancel(job['id'])['status'] == 'running'
    with pytest.raises(BusyError):
        manager.start('circuit', {})
    may_exit.set()
    wait_for_status(manager, job['id'], 'cancelled')
    assert not process.is_alive()


def test_close_retries_transient_persistence_failure_before_monitor_exits(controlled_manager, monkeypatch):
    import sqlite3

    manager = controlled_manager
    manager.timeout_s = 100
    job = manager.start('circuit', {})
    manager.active['process'].release_join.set()
    update = manager.store.update
    failed = threading.Event()

    def fail_once(run_id, **changes):
        if not failed.is_set():
            failed.set()
            raise sqlite3.OperationalError('temporary database lock')
        return update(run_id, **changes)

    monkeypatch.setattr(manager.store, 'update', fail_once)
    manager.close()
    manager.close()
    assert manager.store.get(job['id'])['status'] == 'interrupted'
    assert manager.active is None
    assert not manager.thread.is_alive()


def wait_for_exit(process, timeout=1):
    deadline = time.monotonic() + timeout
    while process.is_alive() and time.monotonic() < deadline:
        time.sleep(.01)
    assert not process.is_alive(), 'progress persistence blocked worker supervision'


def complete_next_job(manager):
    manager.timeout_s = 100
    job = manager.start('circuit', {})
    process = manager.active['process']
    process.release_join.set()
    process.sender.send(('result', {'kind': 'circuit', 'answer': 43}))
    assert wait_for_status(manager, job['id'], 'completed')['result']['answer'] == 43


def test_real_progress_write_error_preserves_monitor_and_queued_result(controlled_manager, monkeypatch):
    manager = controlled_manager
    manager.timeout_s = 100
    busy_error = threading.Event()
    thread_errors = []

    class ObservedConnection(sqlite3.Connection):
        def execute(self, *args, **kwargs):
            try:
                return super().execute(*args, **kwargs)
            except sqlite3.OperationalError:
                busy_error.set()
                raise

    # Preserve the production busy timeout, observing a real SQLite failure.
    monkeypatch.setattr(manager.store, 'connect', lambda *, timeout=10: sqlite3.connect(
        manager.store.path, timeout=timeout, factory=ObservedConnection))
    monkeypatch.setattr(threading, 'excepthook', lambda args: thread_errors.append(str(args.exc_value)))
    locker = sqlite3.connect(manager.store.path)
    try:
        with manager.lock:
            job = manager.start('circuit', {})
            process = manager.active['process']
            process.release_join.set()
            locker.execute('BEGIN IMMEDIATE')
            process.sender.send(('progress', 'A transient progress update'))
            process.sender.send(('result', {'kind': 'circuit', 'answer': 42}))
        assert busy_error.wait(12), 'the test did not exercise SQLite contention'
        wait_for_exit(process)
        assert manager.thread.is_alive(), thread_errors
    finally:
        locker.rollback()
        locker.close()
    persisted = wait_for_status(manager, job['id'], 'completed')
    assert persisted['result'] == {'kind': 'circuit', 'answer': 42}
    assert persisted['progress'] == 'Complete'
    assert thread_errors == []
    complete_next_job(manager)


@pytest.mark.parametrize('limit', ['timeout', 'memory'])
def test_progress_contention_does_not_delay_resource_limits(controlled_manager, monkeypatch, limit):
    manager = controlled_manager
    manager.timeout_s = .15 if limit == 'timeout' else 100
    locker = sqlite3.connect(manager.store.path)
    try:
        with manager.lock:
            job = manager.start('circuit', {})
            process = manager.active['process']
            process.release_join.set()
            locker.execute('BEGIN IMMEDIATE')
            for _ in range(30):
                process.sender.send(('progress', 'Queued metadata'))
            if limit == 'memory':
                monkeypatch.setattr(jobs.psutil, 'Process', lambda pid: type('Memory', (), {
                    'memory_info': lambda self: type('RSS', (), {'rss': 1025 * 1024**2})()
                })())
        # Shorter than both SQLite's normal 10s wait and draining 30 messages.
        wait_for_exit(process, timeout=.75)
        assert manager.thread.is_alive()
    finally:
        locker.rollback()
        locker.close()
    status = 'timed_out' if limit == 'timeout' else 'memory_limited'
    assert wait_for_status(manager, job['id'], status)['finished_at']
    monkeypatch.setattr(jobs.psutil, 'Process', lambda pid: type('Memory', (), {
        'memory_info': lambda self: type('RSS', (), {'rss': 0})()
    })())
    complete_next_job(manager)


@pytest.mark.parametrize('stage', ['pipe', 'construction', 'start', 'started'])
def test_partial_setup_failure_retries_persistence_and_closes_resources(controlled_manager, monkeypatch, stage):
    manager = controlled_manager
    manager.timeout_s = 100
    context = mp.get_context('spawn')
    real_pipe = context.Pipe
    pipes = []
    processes = []
    persistence_ready = threading.Event()
    update = manager.store.update

    def fail():
        raise OSError('injected setup failure')

    def pipe(*args, **kwargs):
        if stage == 'pipe':
            fail()
        pair = real_pipe(*args, **kwargs)
        pipes.extend(pair)
        return pair

    def construct(**kwargs):
        if stage == 'construction':
            fail()
        if stage == 'start':
            # No child is spawned, but exercise real Process.close semantics:
            # further pid/is_alive queries raise after terminal persistence fails.
            process = mp.context.SpawnProcess(**kwargs)
            processes.append(process)
            process.start = fail
            return process
        process = ControlledProcess(**kwargs)
        process.release_join.set()
        processes.append(process)
        start = process.start

        def start_then_fail():
            if stage == 'started':
                start()
            fail()

        process.start = start_then_fail
        return process

    def unavailable(run_id, **changes):
        if not persistence_ready.is_set():
            raise sqlite3.OperationalError('temporary terminal write failure')
        return update(run_id, **changes)

    monkeypatch.setattr(context, 'Pipe', pipe)
    monkeypatch.setattr(context, 'Process', construct)
    monkeypatch.setattr(manager.store, 'update', unavailable)
    try:
        with pytest.raises(OSError, match='injected setup failure'):
            manager.start('circuit', {})
        persisted = manager.store.history(full=True)
        assert len(persisted) == 1
        job_id = persisted[0]['id']
        assert persisted[0]['status'] == 'running'
        assert all(connection.closed for connection in pipes)
        if stage == 'start':
            with pytest.raises(ValueError, match='closed'):
                processes[0].is_alive()
        else:
            assert all(not process.is_alive() and process.closed for process in processes)
        with pytest.raises(BusyError):
            manager.start('circuit', {})
        assert manager.thread.is_alive()
    finally:
        persistence_ready.set()
        # Restore normal setup so recovery is followed by another successful job.
        monkeypatch.setattr(context, 'Pipe', real_pipe)
        monkeypatch.setattr(context, 'Process', ControlledProcess)
    failed = wait_for_status(manager, job_id, 'failed')
    assert failed['error'] == 'injected setup failure'
    assert failed['finished_at']
    complete_next_job(manager)
