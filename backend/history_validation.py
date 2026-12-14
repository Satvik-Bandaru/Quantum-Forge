"""Structural checks for the saved data consumed by a result view or CSV writer."""
import math

from .record_validation import CorruptRecordError


def _number(value):
    return type(value) is int or (type(value) is float and math.isfinite(value))


def _text(value):
    return isinstance(value, str)


def _object(value):
    return isinstance(value, dict)


def _array(value):
    return isinstance(value, list)


def _nullable(predicate):
    return lambda value: value is None or predicate(value)


def _items(predicate, *, length=None):
    return lambda value: (_array(value) and (length is None or len(value) == length)
                          and all(predicate(item) for item in value))


def _shape(**fields):
    return lambda value: (_object(value) and all(key in value and test(value[key])
                                                 for key, test in fields.items()))


def _check(condition, record):
    if not condition:
        raise CorruptRecordError(record['id'], reason='incomplete_result')


def _optional(record, value, **fields):
    for key, test in fields.items():
        if value.get(key) is not None:
            _check(test(value[key]), record)


_numbers = _items(_number)
_strings = _items(_text)
_complex_pair = _items(_number, length=2)
_vector = _items(_number, length=3)
_register = _shape(qubit=_number, p1=_number, purity=_number, entropy=_number, bloch=_vector)
_worker_resources = _shape(worker_wall_s=_number, peak_rss_bytes=_number)
_trace = _items(_shape(evaluation=_number, best_energy=_number))


def _numeric_or_text(value):
    return _number(value) or _text(value)


def _counts(value):
    return _object(value) and all(type(count) is int and count >= 0 for count in value.values())


def _check_state(record, state, qubits):
    _check(_shape(probabilities=_numbers, amplitudes=_items(_complex_pair))(state), record)
    size = len(state['probabilities'])
    _check(size > 0 and size & (size - 1) == 0 and size.bit_length() - 1 == qubits
           and len(state['amplitudes']) == size, record)


def _circuit(record, result, presentation):
    _check(_shape(qubits=lambda value: type(value) is int and value > 0, counts=_counts,
                  depth=_number, shots=_number, seed=_number, backend=_text)(result), record)
    qubits = result['qubits']
    _check_state(record, result, qubits)
    if not presentation:
        _check(_text(result['versions'].get('qiskit-aer')), record)
        return
    kind = result['kind']
    vectors = _items(_vector, length=qubits)
    registers = _items(_register, length=qubits)
    if kind == 'circuit':
        _check(vectors(result.get('bloch')), record)
    _optional(record, result, registers=registers, bloch=vectors, circuit_text=_text)
    if kind == 'machine':
        # The debugger's export and Open in Circuit Builder actions are available
        # for every stored machine result, even when no trace was recorded.
        _check(_shape(qasm=_text, statevector_bytes=_number, compiled_config=_object)(result), record)
        compiled = result['compiled_config']
        _check(_shape(qubits=lambda n: type(n) is int and n == qubits, shots=_number, seed=_number,
                      gates=_items(_shape(name=_text, target=_number)))(compiled), record)
        for gate in compiled['gates']:
            _optional(record, gate, control=_number, control2=_number)
            _check('angle' not in gate or _number(gate['angle']), record)
        frames = result.get('snapshots')
        if frames is not None:
            _check(_items(_shape(norm=_number, instruction=_text, registers=registers))(frames), record)
            for frame in frames:
                _check_state(record, frame, qubits)
                _optional(record, frame, bloch=vectors)
    if kind == 'experiment':
        _optional(record, result, algorithm=_text, machine_program=_text, qasm=_text,
                  trace=_trace, correlations=_items(_shape(setting=_text, ideal=_number,
                                                            sampled=_number, counts=_counts)))
        if result.get('metrics') is not None:
            metrics = result['metrics']
            _check(_object(metrics) and all(_numeric_or_text(value) for key, value in metrics.items()
                                           if key != 'optimizer_status'), record)


def _series(record, result, presentation):
    rows = result.get('series')
    _check(_items(_object)(rows) and bool(rows) and bool(rows[0]), record)
    columns = set(rows[0])
    _check(all(set(row) == columns for row in rows), record)
    if not presentation:
        return  # CSV derives its columns from the saved series, including legacy layouts.
    # The plots access named coordinates and measurements.
    required = {
        'physics': ('time_us', 'ideal_p1', 'noisy_p1', 'sampled_p1', 'stderr'),
        'photonics': ('phase_rad', 'phase_pi', 'port0_mw', 'port1_mw'),
        'connected': ('x', 'probability', 'observed_probability', 'measured_probability', 'count_1', 'shots'),
    }[result['kind']]
    _check(all(all(_number(row.get(key)) for key in required) for row in rows), record)


def _check_worker_resources(record, resources):
    _check(_worker_resources(resources), record)
    _optional(record, resources, scope=_text)


def _connected_presentation(record, result):
    _check(_shape(
        sequence=_text, model=_object, axes=_shape(x_label=_text, x_unit=_text, y_label=_text),
        runtime=_object, metrics=_items(_shape(label=_text, value=_nullable(_numeric_or_text))),
        checks=_items(_shape(name=_text, passed=lambda v: type(v) is bool,
                            value=_number, tolerance=_number)),
    )(result), record)
    for metric in result['metrics']:
        _optional(record, metric, unit=_text)
    _optional(record, result['runtime'], wall_seconds=_number, process_rss_bytes=_number, solver=_text,
              points=_number, shots_per_point=_number, matrix_dimension=_number, memory_measurement=_text)
    _optional(record, result['model'], sources=_items(_shape(title=_text, url=_text)), sampling=_object)
    if result['model'].get('sampling') is not None:
        _optional(record, result['model']['sampling'], warning=_text)
    _optional(record, result,
              reference=_shape(label=_text, assumptions=_strings, max_absolute_error=_number,
                               series=_items(_shape(x=_number, probability=_number))),
              amplitude_calibration=_shape(status=_text, method=_text, assumptions=_strings, warnings=_strings),
              calibration=_object)
    if result.get('resources') is not None:
        _check_worker_resources(record, result['resources'])
    if result.get('amplitude_calibration') is not None:
        _optional(record, result['amplitude_calibration'], confidence_interval_95=_items(_number, length=2))
    if result.get('calibration') is not None:
        interval = _items(_number, length=2)
        _optional(record, result['calibration'], confidence_interval_error_0_to_1=interval,
                  confidence_interval_error_1_to_0=interval, preparation_assumption=_text)


def _lab_series(record, result, presentation):
    _series(record, result, presentation)
    _check(_shape(backend=_text, shots=_number,
                  metrics=_array if result['kind'] == 'connected' else _object)(result), record)
    if not presentation:
        return
    if result['kind'] == 'connected':
        _connected_presentation(record, result)
    elif result['kind'] == 'physics':
        _optional(record, result, final_density_matrix=_items(_items(_complex_pair, length=2), length=2))
    else:
        _check(_shape(meter0_mean_mw=_number, meter1_mean_mw=_number, meter0_stderr_mw=_number,
                      meter1_stderr_mw=_number, power_balance_error_mw=_number)(result['metrics']), record)
        _optional(record, result, output_fields=_items(_complex_pair, length=2))


def _research(record, result, presentation):
    _check(_shape(experiment=_text, shots=_number, seed=_number,
                  probabilities=_object, counts=_counts)(result), record)
    probabilities = result['probabilities']
    _check(bool(probabilities) and all(_number(p) for p in probabilities.values())
           and probabilities.keys() == result['counts'].keys(), record)
    if presentation:
        size = 3 if result['experiment'] == 'single_photon_mzi' else 2
        _check(_shape(metrics=_object, final_density_matrix=_items(_items(_complex_pair, length=size),
                                                                  length=size))(result), record)
        _check(all(_nullable(_number)(v) for v in result['metrics'].values()), record)
        _check_worker_resources(record, result.get('resources'))


def _solver_results(record, result, presentation):
    solvers = result.get('solvers')
    _check(_items(_shape(algorithm=_text, runtime_s=_number))(solvers) and bool(solvers), record)
    if result['kind'] == 'qubo':
        _check(_shape(qubits=lambda v: type(v) is int, exact_energy=_number)(result), record)
        for solver in solvers:
            _check(_shape(solution=_numbers, energy=_number, gap=_number)(solver), record)
            if presentation:
                _optional(record, solver, family=_text, bitstring=_text, counts=_counts,
                          initialization_s=_number, shots=_number, evaluations=_number,
                          logical_depth=_number, depth=_number)
                if solver.get('key') == 'qaoa':
                    _check(_trace(solver.get('trace')), record)
        if presentation:
            _check(_shape(exact_solutions=_array, energy_table=_array)(result), record)
    else:
        _check(_shape(problem=_text, exact_optimum=_number)(result), record)
        for solver in solvers:
            _check(_shape(quality=_nullable(_number), objective=_nullable(_number),
                          feasible=lambda v: type(v) is bool, solution=_nullable(_numbers))(solver), record)
            if presentation:
                _optional(record, solver, trace=_trace, counts=_counts, repetition=_number,
                          evaluations=_number, depth=_number, qubits=_number, shots=_number)
                if solver.get('probabilities') is not None:
                    _check(_shape(probabilities=_numbers, qubits=_number, shots=_number)(solver), record)
        if presentation:
            _optional(record, result, slack_weights=_numbers, penalty=_number)


def validate_saved_result(record, presentation=True):
    """Check the structures read by the detail views or shared with CSV export."""
    result = record.get('result')
    if result is None:
        return
    _check(_shape(kind=_text, versions=_object, runtime_s=_number, limitations=_strings)(result), record)
    kind = result['kind']
    _check('kind' not in record or record['kind'] == kind, record)
    if kind in ('circuit', 'experiment', 'machine'):
        _circuit(record, result, presentation)
    elif kind in ('physics', 'photonics', 'connected'):
        _lab_series(record, result, presentation)
    elif kind == 'research':
        _research(record, result, presentation)
    elif kind in ('optimization', 'qubo', 'business'):
        _solver_results(record, result, presentation)
    else:
        _check(False, record)


def validate_csv_record(record):
    """Check export metadata in addition to the columns emitted for each family."""
    validate_saved_result(record, presentation=False)
    _check(_shape(seed=_number)(record.get('config')), record)
    if (record.get('result') or {}).get('kind') == 'qubo':
        _check(_shape(created_at=_text, finished_at=_nullable(_text))(record), record)
