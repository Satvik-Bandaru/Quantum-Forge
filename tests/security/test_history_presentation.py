"""Stored presentation fixtures check consumer shapes, without replaying a run."""
from copy import deepcopy

import pytest

from backend.history_validation import validate_csv_record, validate_saved_result
from backend.record_validation import CorruptRecordError


def saved(kind, **specific):
    result = dict(kind=kind, runtime_s=.1, backend='saved simulator', versions={'qiskit-aer': 'saved'},
                  limitations=[], shots=128, seed=42)
    if kind in ('circuit', 'machine', 'experiment'):
        result.update(qubits=1, depth=1, amplitudes=[[1, 0], [0, 0]],
                      probabilities=[1, 0], counts={'0': 128}, bloch=[[0, 0, 1]])
    if kind == 'machine':
        result.update(qasm='saved assembly', statevector_bytes=32,
                      compiled_config=dict(qubits=1, gates=[{'name': 'H', 'target': 0}], shots=128, seed=42))
    result.update(specific)
    return dict(id='legacy', status='completed', kind=kind, config={'seed': 42},
                created_at='saved', finished_at='saved', result=result)


research = saved('research', experiment='repetition_code', probabilities={'I': 1}, counts={'I': 128},
                 metrics={'fidelity': 1}, resources=dict(worker_wall_s=.2, peak_rss_bytes=100, scope='worker'),
                 final_density_matrix=[[[1, 0], [0, 0]], [[0, 0], [0, 0]]])
qubo = saved('qubo', qubits=1, exact_energy=0, solvers=[dict(algorithm='exact', solution=[0],
              energy=0, gap=0, runtime_s=.1)], energy_table=[{'bitstring': '0'}], exact_solutions=[[0]])
opt_solver = dict(algorithm='QAOA', runtime_s=.1, feasible=True, objective=1, quality=1, solution=[1])
optimization = saved('optimization', problem='maxcut', exact_optimum=1, solvers=[opt_solver])
physics = saved('physics', metrics={}, series=[dict(time_us=0, ideal_p1=0, noisy_p1=0, sampled_p1=0,
                                                     stderr=0, drive_mhz=1, bloch_x=0, bloch_y=0, bloch_z=1)])
photonics = saved('photonics', metrics=dict(meter0_mean_mw=1, meter1_mean_mw=0, meter0_stderr_mw=0,
                         meter1_stderr_mw=0, power_balance_error_mw=0),
                  series=[dict(phase_pi=0, phase_rad=0, port0_mw=1, port1_mw=0)])
connected = saved('connected', sequence='rabi', series=[dict(x=0, probability=0, observed_probability=0,
                  measured_probability=0, count_1=0, shots=128)], metrics=[], checks=[], model={},
                  axes=dict(x_label='Time', y_label='Probability', x_unit='us'),
                  runtime=dict(wall_seconds=.1, process_rss_bytes=100, solver='saved', matrix_dimension=4,
                               points=1, shots_per_point=128, memory_measurement='saved'))


@pytest.mark.parametrize('run', [saved('circuit'), saved('experiment'), saved('machine'), optimization,
                                  qubo, physics, photonics, connected, research], ids=lambda x: x['kind'])
def test_legacy_results_without_optional_blocks_are_readable(run):
    before = deepcopy(run)
    validate_saved_result(run)
    assert run == before


@pytest.mark.parametrize('run,patch', [
    (saved('circuit'), {'bloch': None}), (saved('circuit'), {'bloch': [[1]]}),
    (saved('machine'), {'snapshots': [{}]}), (saved('machine'), {'compiled_config': None}),
    (saved('machine'), {'compiled_config': {'qubits': 1, 'gates': [None], 'shots': 128, 'seed': 42}}),
    (saved('machine'), {'qasm': None}), (saved('machine'), {'statevector_bytes': {}}), (saved('experiment'), {'registers': [{}]}),
    (saved('experiment'), {'correlations': [{}]}), (saved('experiment'), {'metrics': {'value': {}}}),
    (qubo, {'exact_solutions': None}), (qubo, {'energy_table': None}),
    (qubo, {'solvers': [{**qubo['result']['solvers'][0], 'key': 'qaoa', 'trace': None}]}),
    (optimization, {'solvers': [{'algorithm': 'QAOA', 'runtime_s': .1}]}),
    (optimization, {'solvers': [{**opt_solver, 'probabilities': [1, 0]}]}),
    (physics, {'series': [{'time_us': 0}]}), (physics, {'final_density_matrix': [[[]]]}),
    (photonics, {'output_fields': [[]]}), (photonics, {'metrics': []}),
    (connected, {'checks': None}), (connected, {'checks': [{}]}),
    (connected, {'metrics': {}}), (connected, {'reference': {'label': 'saved'}}),
    (connected, {'amplitude_calibration': {'warnings': {}}}),
    (research, {'metrics': None}), (research, {'final_density_matrix': [[[]]]}),
    (research, {'resources': {'worker_wall_s': []}}), (research, {'resources': None}),
])
def test_unusable_saved_display_blocks_return_typed_error_without_mutating(run, patch):
    document = deepcopy(run)
    document['result'].update(deepcopy(patch))
    before = deepcopy(document)
    with pytest.raises(CorruptRecordError) as exc:
        validate_saved_result(document)
    assert (exc.value.record_id, exc.value.field) == ('legacy', 'document')
    assert document == before


def test_missing_bloch_still_permits_complete_csv_evidence():
    run = saved('circuit')
    del run['result']['bloch']
    validate_csv_record(run)
    with pytest.raises(CorruptRecordError):
        validate_saved_result(run)


def test_result_do_not_route_to_an_incompatible_saved_editor():
    run = saved('circuit')
    run['kind'] = 'research'
    with pytest.raises(CorruptRecordError):
        validate_saved_result(run)
