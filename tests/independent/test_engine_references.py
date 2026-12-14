"""Fresh numerical checks of engines that already have their own tests.

These cases use different inputs from tests/test_science.py, test_physics.py,
test_photonics.py, test_qubo.py and test_research.py. Each expected value is
derived in this file.
"""
import math

import numpy as np
import pytest

from backend.photonics import PhotonicsRequest, run_photonics
from backend.physics import PhysicsRequest, run_physics
from backend.quantum import execute_circuit, circuit_from_config
from backend.qubo import QuboRequest, build_qubo, qubo_to_ising
from backend.research import ResearchRequest, run_research
from backend.models import CircuitRequest


def test_cnot_from_q1_flips_q0_in_q0_first_order():
    # |00> --X on q1--> |01> --CX(q1, q0)--> |11>. Index 3 is q0=q1=1.
    config = CircuitRequest(qubits=2, gates=[
        {'name': 'X', 'target': 1},
        {'name': 'CNOT', 'control': 1, 'target': 0},
    ], shots=128, seed=7)
    result = execute_circuit(circuit_from_config(config), config.shots, config.seed, 0, 0)
    assert result['probabilities'] == pytest.approx([0, 0, 0, 1])
    assert result['counts'] == {'11': 128}
    assert result['qubits'] == 2


def test_new_qubo_matches_hand_expansion_and_spin_mapping():
    # E = 2 + 5 x0 + 4 x1 - 6 x0 x1.
    matrix = [[5, -6], [0, 4]]
    offset = 2
    expected = []
    for x0 in (0, 1):
        for x1 in (0, 1):
            expected.append(offset + 5 * x0 + 4 * x1 - 6 * x0 * x1)
    # q0 is the most significant bit, so the state order is 00, 01, 10, 11
    # only if x1 is the least significant bit. build_qubo uses that order.
    problem = build_qubo(QuboRequest(matrix=matrix, offset=offset, iterations=4, shots=128))
    hand = [offset + 5 * bits[0] + 4 * bits[1] - 6 * bits[0] * bits[1] for bits in problem['states']]
    assert hand == [2, 6, 7, 5]
    assert problem['energy'].tolist() == hand
    assert min(hand) == 2
    mapped = qubo_to_ising(matrix, offset)
    # x=(1-z)/2. Check every spin against the binary polynomial.
    for z0 in (1, -1):
        for z1 in (1, -1):
            bits = ((1 - z0) / 2, (1 - z1) / 2)
            binary = offset + 5 * bits[0] + 4 * bits[1] - 6 * bits[0] * bits[1]
            ising = mapped['offset'] + mapped['h'][0] * z0 + mapped['h'][1] * z1 + mapped['J'][0][1] * z0 * z1
            assert ising == pytest.approx(binary)


def test_lossy_mzi_fields_match_an_independent_transfer_matrix():
    power, t1, t2, upper, lower, phase = 2.0, 0.3, 0.8, 0.4, 0.7, 1.2
    # B(T) = [[sqrt(T), i sqrt(1-T)], [i sqrt(1-T), sqrt(T)]].
    def splitter(transmission):
        reflect = math.sqrt(1 - transmission)
        root = math.sqrt(transmission)
        return np.array([[root, 1j * reflect], [1j * reflect, root]], dtype=np.complex128)
    arms = np.diag([math.sqrt(upper) * np.exp(1j * phase), math.sqrt(lower)])
    fields = splitter(t2) @ arms @ splitter(t1) @ np.array([math.sqrt(power), 0])
    result = run_photonics(PhotonicsRequest(
        power_mw=power, splitter1=t1, splitter2=t2, upper_transmission=upper,
        lower_transmission=lower, phase_rad=phase, path_difference_um=0, shots=16, points=51,
    ))
    assert result['metrics']['port0_mw'] == pytest.approx(abs(fields[0]) ** 2)
    assert result['metrics']['port1_mw'] == pytest.approx(abs(fields[1]) ** 2)
    transmitted = power * (t1 * upper + (1 - t1) * lower)
    assert result['metrics']['total_output_mw'] + result['metrics']['loss_mw'] == pytest.approx(power)
    assert result['metrics']['total_output_mw'] == pytest.approx(transmitted)
    assert 'classical' in result['backend'].lower()


def test_repetition_channel_matches_an_independent_eight_branch_sum():
    theta, phase, probability = 0.7, 1.3, 0.2
    ket = np.array([math.cos(theta / 2), np.exp(1j * phase) * math.sin(theta / 2)], dtype=np.complex128)
    logical_x = np.array([[0, 1], [1, 0]], dtype=np.complex128)
    p_l = 3 * probability ** 2 - 2 * probability ** 3
    reference = (1 - p_l) * np.outer(ket, ket.conj()) + p_l * (logical_x @ np.outer(ket, ket.conj()) @ logical_x)
    # Majority failure: two or three bit flips. Weight the eight patterns explicitly.
    pattern_mass = sum(
        probability ** bin(mask).count('1') * (1 - probability) ** (3 - bin(mask).count('1'))
        for mask in range(8) if bin(mask).count('1') >= 2
    )
    assert pattern_mass == pytest.approx(p_l)
    result = run_research(ResearchRequest(
        experiment='repetition_code', bit_flip_probability=probability,
        theta_rad=theta, relative_phase_rad=phase, shots=128, seed=9,
    ))
    logical = np.array([[complex(*entry) for entry in row] for row in result['final_density_matrix']])
    assert logical == pytest.approx(reference)
    assert result['metrics']['analytic_logical_error_probability'] == pytest.approx(p_l)
    assert result['checks']['passed'] is True


def test_detuned_rabi_uses_a_different_frequency_triangle():
    # Omega=0.5, Delta=1.5, generalized frequency sqrt(2.5). Ground state, no noise.
    drive, detuning, duration = 0.5, 1.5, 2.0
    result = run_physics(PhysicsRequest(
        drive_mhz=drive, detuning_mhz=detuning, duration_us=duration,
        points=121, t1_us=None, tphi_us=None, shots=128,
    ))
    frequency = math.hypot(drive, detuning)
    contrast = drive ** 2 / (drive ** 2 + detuning ** 2)
    for row in result['series']:
        expected = contrast * math.sin(math.pi * frequency * row['time_us']) ** 2
        assert row['ideal_p1'] == pytest.approx(expected, abs=2e-12)
        assert row['noisy_p1'] == pytest.approx(expected, abs=2e-12)
    assert result['metrics']['rabi_frequency_mhz'] == pytest.approx(frequency)
    assert result['metrics']['t2_us'] is None
