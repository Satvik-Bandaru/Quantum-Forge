"""Table guards must reject misuse before writes, including under python -O."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

from backend.store import Store


@pytest.mark.parametrize('table', ['workspaces', 'EXPERIMENTS', 'circuits ',
                                  'experiments; DROP TABLE circuits; --', '', None])
def test_invalid_table_is_value_error_without_mutation(tmp_path, table):
    store = Store(tmp_path / 'tables.sqlite3')
    store.insert({'id': 'existing', 'status': 'completed', 'result': None})
    store.insert({'id': 'saved'}, table='circuits')
    before_runs = store.history(full=True)
    before_circuits = store.circuits()
    with pytest.raises(ValueError, match='table'):
        store.insert({'id': 'invalid', 'status': 'running'}, table=table)
    assert store.history(full=True) == before_runs
    assert store.circuits() == before_circuits


def test_optimized_python_preserves_table_guard_and_valid_inserts(tmp_path):
    # The child uses explicit conditionals: Python -O removes assert statements.
    script = '''
import json
import sys
from backend.store import Store
store = Store(sys.argv[1])
store.insert({'id': 'run', 'status': 'completed', 'result': None})
store.insert({'id': 'circuit'}, table='circuits')
errors = []
for table in ('workspaces', 'experiments; DROP TABLE circuits; --'):
    try:
        store.insert({'id': 'invalid-' + table, 'status': 'running'}, table=table)
    except ValueError as exc:
        errors.append(str(exc))
print(json.dumps({'optimized': sys.flags.optimize, 'errors': errors,
                  'runs': store.history(full=True), 'circuits': store.circuits()}))
'''
    result = subprocess.run([sys.executable, '-O', '-c', script, str(tmp_path / 'optimized.sqlite3')],
                            cwd=Path(__file__).resolve().parents[2], capture_output=True,
                            text=True, timeout=15)
    assert result.returncode == 0, result.stdout + result.stderr
    observed = json.loads(result.stdout)
    assert observed['optimized'] == 1
    assert len(observed['errors']) == 2
    assert all('table' in message for message in observed['errors'])
    assert observed['runs'] == [{'id': 'run', 'status': 'completed', 'result': None}]
    assert observed['circuits'] == [{'id': 'circuit'}]
