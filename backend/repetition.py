"""Bounded density-matrix research: ideal bit-flip QEC from a44feee.

These are local CPU models with explicit state spaces, not hardware controls.
All probabilities/transmissions are dimensionless; phase angles are radians.
"""
import math
from time import perf_counter
from typing import Literal

import numpy as np
from pydantic import Field

from .models import StrictModel


class ResearchRequest(StrictModel):
    experiment: Literal['repetition_code'] = 'repetition_code'
    shots: int = Field(default=1024, ge=128, le=8192)
    seed: int = Field(default=42, ge=0, le=2**31-1)
    bit_flip_probability: float = Field(default=.1, ge=0, le=1)
    theta_rad: float = Field(default=0, ge=0, le=math.pi)
    relative_phase_rad: float = Field(default=0, ge=-2*math.pi, le=2*math.pi)


def _pack(matrix):
    return [[[float(value.real), float(value.imag)] for value in row] for row in matrix]


def _physical_checks(*states):
    tolerance = 1e-10
    trace_error = max(float(abs(np.trace(rho)-1)) for rho in states)
    hermiticity_error = max(float(np.max(np.abs(rho-rho.conj().T))) for rho in states)
    minimum_eigenvalue = min(float(np.linalg.eigvalsh((rho+rho.conj().T)/2).min()) for rho in states)
    finite = all(bool(np.isfinite(rho).all()) for rho in states)
    checks = {
        'finite': finite,
        'trace_preserved': trace_error <= tolerance,
        'hermitian': hermiticity_error <= tolerance,
        'positive_semidefinite': minimum_eigenvalue >= -tolerance,
        'tolerance': tolerance,
        'max_trace_error': trace_error,
        'max_hermiticity_error': hermiticity_error,
        'min_eigenvalue': minimum_eigenvalue,
    }
    checks['passed'] = all(checks[key] for key in ['finite', 'trace_preserved', 'hermitian', 'positive_semidefinite'])
    return checks


def _syndrome(index):
    q0, q1, q2 = (index >> 2) & 1, (index >> 1) & 1, index & 1
    return f'{q0 ^ q1}{q1 ^ q2}'


def _flip_density(rho, mask):
    indices = np.arange(8) ^ mask
    return rho[np.ix_(indices, indices)]


def _repetition(config):
    ket = np.array([math.cos(config.theta_rad/2),
                    np.exp(1j*config.relative_phase_rad)*math.sin(config.theta_rad/2)])
    initial = np.outer(ket, ket.conj())
    # CNOT(0,1), CNOT(0,2) acting on |psi> |00>, basis |q0 q1 q2>.
    encoded_ket = np.zeros(8, dtype=np.complex128)
    encoded_ket[0], encoded_ket[7] = ket
    encoded = np.outer(encoded_ket, encoded_ket.conj())
    p = config.bit_flip_probability
    pattern_probabilities = np.array([p**mask.bit_count() * (1-p)**(3-mask.bit_count()) for mask in range(8)])
    noisy = sum(weight*_flip_density(encoded, mask) for mask, weight in enumerate(pattern_probabilities))

    # Ideal projective measurement of Z0Z1 and Z1Z2. Outcomes 1 mean odd
    # parity (-1 eigenvalue), not a measurement of the encoded logical bit.
    corrections = {'00': 0, '10': 4, '11': 2, '01': 1}
    corrected = np.zeros((8, 8), dtype=np.complex128)
    syndrome_probabilities = {}
    for syndrome, mask in corrections.items():
        projector = np.diag([float(_syndrome(index) == syndrome) for index in range(8)])
        branch = projector @ noisy @ projector
        syndrome_probabilities[syndrome] = float(np.trace(branch).real)
        corrected += _flip_density(branch, mask)

    # Inverse encoding followed by the partial trace of the two work qubits.
    decode = np.array([index ^ (3 if index & 4 else 0) for index in range(8)])
    decoded = corrected[np.ix_(decode, decode)]
    logical = np.trace(decoded.reshape(2, 4, 2, 4), axis1=1, axis2=3)
    logical_error = float(sum(weight for mask, weight in enumerate(pattern_probabilities)
                              if (mask ^ corrections[_syndrome(mask)]) == 7))
    analytic_error = 3*p*p-2*p*p*p
    reference = (1-analytic_error)*initial + analytic_error*initial[::-1, ::-1]
    uncorrected = (1-p)*initial + p*initial[::-1, ::-1]
    fidelity = float(np.vdot(ket, logical @ ket).real)
    uncorrected_fidelity = float(np.vdot(ket, uncorrected @ ket).real)
    checks = _physical_checks(initial, encoded, noisy, corrected, logical)
    checks['logical_channel_matches_analytic'] = bool(np.max(np.abs(logical-reference)) < 1e-10)
    checks['syndrome_probability_conserved'] = abs(sum(syndrome_probabilities.values())-1) < 1e-10
    checks['passed'] = checks['passed'] and checks['logical_channel_matches_analytic'] and checks['syndrome_probability_conserved']

    rng = np.random.default_rng(config.seed)
    physical_errors = rng.binomial(1, p, size=(config.shots, 3))
    masks = physical_errors @ np.array([4, 2, 1])
    logical_errors = physical_errors.sum(axis=1) >= 2
    # Measurements belong to the same sampled error trial, so computational
    # basis inputs agree exactly with the logical branch counts.
    trial_p1 = np.where(logical_errors, abs(ket[0])**2, abs(ket[1])**2)
    measured = rng.random(config.shots) < trial_p1
    pattern_counts = {f'{mask:03b}': int(np.sum(masks == mask)) for mask in range(8)}
    syndrome_counts = {syndrome: sum(count for pattern, count in pattern_counts.items()
                                    if _syndrome(int(pattern, 2)) == syndrome) for syndrome in corrections}
    errors = int(logical_errors.sum())
    return {
        'backend': 'NumPy complex128 three-qubit Pauli channel, parity projections and ideal recovery / local CPU',
        'qubits': 3,
        'probabilities': {'logical_I': 1-logical_error, 'logical_X': logical_error},
        'counts': {'logical_I': config.shots-errors, 'logical_X': errors},
        'measurement_probabilities': {'0': float(logical[0, 0].real), '1': float(logical[1, 1].real)},
        'measurement_counts': {'0': config.shots-int(measured.sum()), '1': int(measured.sum())},
        'pattern_counts': pattern_counts,
        'syndrome_counts': syndrome_counts,
        'syndrome_probabilities': syndrome_probabilities,
        'trial_preview': [
            {'error_pattern': f'{int(mask):03b}', 'syndrome': _syndrome(int(mask)),
             'correction_qubit': {0: None, 4: 0, 2: 1, 1: 2}[corrections[_syndrome(int(mask))]],
             'logical_error': bool(logical_errors[index]), 'measurement': str(int(measured[index]))}
            for index, mask in enumerate(masks[:32])
        ],
        'initial_density_matrix': _pack(initial),
        'encoded_density_matrix': _pack(encoded),
        'corrected_density_matrix': _pack(corrected),
        'final_density_matrix': _pack(logical),
        'metrics': {
            'physical_error_probability': p,
            'logical_error_probability': logical_error,
            'analytic_logical_error_probability': analytic_error,
            'sampled_logical_error_probability': errors/config.shots,
            'corrected_fidelity': fidelity,
            'uncorrected_fidelity': uncorrected_fidelity,
            'fidelity_gain': fidelity-uncorrected_fidelity,
            'purity': float(np.trace(logical @ logical).real),
        },
        'series': [
            {'physical_error_probability': float(value),
             'logical_error_probability': float(3*value**2-2*value**3)}
            for value in np.linspace(0, 1, 101)
        ],
        'checks': checks,
        'model': {
            'name': 'Three-qubit repetition code under independent Pauli-X errors',
            'basis': ['|0>', '|1>'], 'physical_basis': '|q0 q1 q2>, q0 is most significant',
            'input': 'cos(theta/2)|0> + exp(i*relative_phase)*sin(theta/2)|1>',
            'encoding': 'alpha|0>+beta|1> -> alpha|000>+beta|111>',
            'noise': 'Independent (1-p)rho+p X rho X on each of three data qubits, once',
            'syndromes': 'Z0Z1, Z1Z2; 1 denotes odd parity / -1 eigenvalue',
            'recovery': '00:I, 10:X0, 11:X1, 01:X2, then inverse encoding and trace of work qubits',
            'logical_channel': '(1-pL)rho+pL X rho X; pL=3p^2-2p^3',
            'counts': 'Error-channel trajectories, logical_I or logical_X; these are not state-measurement frequencies',
            'measurement_counts': 'Final logical Z-basis measurements from the same error trials',
            'trial_preview': 'First min(shots,32) trials; all shots contribute to aggregate counts',
            'series': 'Exact analytic pL reference versus physical p; no extra shot experiments',
            'fidelity': 'Pure-state overlap <psi|rho_out|psi>, compared with one unencoded qubit under the same p',
            'units': {'angles': 'rad', 'probabilities': 'dimensionless'},
        },
        'limitations': [
            'Ideal encoding, parity measurement, correction and decoding; syndrome ancillas are eliminated by exact projectors, not counted as simulated data qubits.',
            'Protects against one X error only. Phase errors, Y errors, amplitude damping, correlated errors, leakage and imperfect gates/readout are absent.',
            'One correction round, three data qubits, no fault-tolerant circuit or repeated memory-cycle model.',
            'Two or three flips cause a logical X. For p>0.5 this fixed decoder increases logical error probability.',
            'Logical X probability is not generally state infidelity: an X eigenstate is unchanged by a logical X.',
            'Local CPU simulation and internal numerical checks do not establish performance on quantum hardware.',
        ],
    }
