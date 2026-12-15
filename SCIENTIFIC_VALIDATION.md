# Scientific validation

## Checks across models

The [platform audit](docs/platform-audit.md) distinguishes numerical invariants, independent calculations and recorded examples from external verification. The focused test counts below overlap. Timings vary with system load.

| Cross-check | Observed in a fresh local store | Independent expectation |
| --- | --- | --- |
| Bell density, q0 versus q1 | Purity 1, negativity 0.5, maximum compiled matrix difference 7.85 × 10⁻¹⁷ | A pure maximally entangled pair has reduced eigenvalues ½ and ½. The partial transpose has one eigenvalue −½. |
| Three-site bit repetition at p = 0.04 | Both syndrome and density propagation returned 0.004672 logical failure | Two or more faults give 3p²(1−p) + p³. |
| Balanced HOM pair | Ideal single-mode entropy 1 bit | P(2,0) = P(0,2) = ½ and P(1,1) = 0. |
| Two links with visibility 0.97 each | Pair fidelity 0.955675 and teleportation fidelity 0.97045 | For V = 0.97², the Werner and teleportation fidelities are (1+3V)/4 and (1+V)/2. |
| Assignment, transport and contact planning | Optima 3, 6 and −14 in the respective cost conventions | Direct constraints are checked on the selected bits. Mission value 14 enters the minimization as −14. |
| Academy Born rule | 0.24999999999999994 | sin²(π/6) = ¼. |

For the perfect five-qubit code under independent depolarizing errors at p = 0.1, the independent weight enumerator in `tests/test_correction.py` gives success probability a⁵ + 15ba⁴ + 60b³a² + 135b⁴a + 45b⁵, with a = 1−p and b = p/3. The syndrome calculation agrees within 10⁻¹². This check assumes ideal extraction and the tested decoder.

## Reproduce the optical and molecular grids

Run `python -m scripts.check_references` with the project interpreter to print JSON with package versions and within-basis molecular energies. This calculation creates no history records. It compares ideal probabilities with analytical values. Shot counts require their own sampling uncertainty.

- For transmission T = 0 to 1 in steps of 0.05 and overlap O = 0 to 1 in steps of 0.1, the zero-delay coincidence probability is 1 − 2T(1−T)(1+O). Across 231 settings, the largest absolute error was 4.45 × 10⁻¹⁶ or less for Fock propagation and 2.78 × 10⁻¹⁶ or less for the original scan. The implementation check allows errors below 10⁻¹⁴.
- At 0.35, 0.74 and 2.4 Å for each of H₂, H₂⁺ and HeH⁺, the maximum absolute VQE error against diagonalization was 4.89 × 10⁻¹⁵ Hartree or less in this run. The check allows less than 10⁻⁷ Hartree. The two solvers use the same Hamiltonian, so agreement checks the optimizer. Hydrogen reference energies in `tests/test_molecules.py` separately exercise the Hamiltonian construction. No independent HeH⁺ basis benchmark was run.

## 1. Research Experiment Center

An independent HOM formula checks factorial trials. Analytic SD and SEM checks, API resume, design validation, reports and all engine paths passed. 253 pytest tests and one study browser workflow passed on Linux. Production build passed.

## 2. Advanced Quantum Optimization

Exhaustive slack and objective checks on all four presets, a 20-variable classical reference and end-to-end assignment optimum of 3 passed. 20 symbolic and study tests, production build and one browser execution, restore and mobile check passed.

## 3. Quantum AI and Machine Learning

Closed-form overlap and parameter-shift derivatives agree. Imported data split and training replay deterministically. 26 focused and photon regression tests and one Chromium execution, restore and mobile check passed.

## 4. Quantum Error Correction

Syndrome propagation tracks anticommutation and logical cosets. Tests verify commutation, first-order suppression and agreement with the repetition density engine from a44feee. 30 focused and photon regression tests and one Chromium execution, restore and mobile check passed.

## 5. Advanced Quantum Computing

Bell negativity, reset after feedback, Bernstein–Vazirani, compiled density equivalence and controlled gates passed. 28 focused and photon regression tests and one Chromium execution, restore and mobile check passed.

## 6. Programmable Quantum Photonics

Nine HOM comparisons against the original simulator, no-click probabilities, entropy and count conservation passed. 37 focused and photon regression tests and one Chromium execution, restore and mobile check passed.

## 7. Quantum Hardware Engineering

All eight presets, independent ODE and resonant analytic references, thermal checks, dark qutrit and noiseless compiled GHZ passed. 139 focused and photon regression tests and one Chromium execution, restore and mobile check passed.

## 8. Quantum Business and Supply Chain Technology

Hand-calculated optimum costs match CP-SAT for all seven example models. See docs/operations.md for JSON integration. 32 focused and photon regression tests and one Chromium execution, restore and mobile check passed.

## 9. Quantum Networks and Communication

Geometric maximum waiting times match analytic cases. Ideal transport and fully depolarized fidelities, deterministic dense decoding and error-free sifting passed. 27 focused and photon regression tests and one Chromium execution, restore and mobile check passed.

## 10. External Quantum Hardware

Mock SDK tests covered the off switch, approval rejection, status, retrieval and total variation from an ideal local Bell simulation. 26 provider and photon tests, production build and one offline Chromium confirmation test passed.

## 11. Quantum Chemistry and Materials

Contracted STO-3G Gaussian integrals yield −1.137270175 Hartree for H₂ at 0.7414 Å and −0.582695368 for H₂⁺ at two bohr. Nine VQE checks across H₂, H₂⁺ and HeH⁺ agree with diagonalization within 1e−7 Hartree. 34 focused and photon regression tests and one Chromium execution, restore and mobile check passed.

## 12. AI Research Assistant

Record-linked HOM visibility and study replay passed. Generative calls tested with a stand-in. 16 advisor and study tests, a production build and Chromium design loading passed.

## 13. Quantum Academy

Correct and incorrect answers were tested against computed Born probabilities, reduced purity, phase oracles, feature-state overlaps, optimal knapsack value, HOM probabilities and state fidelity. 33 Python tests, production build and two Chromium workflows including progress after reload passed.

## 14. Space Technology Applications

Independent optima for four presets, simultaneous station and satellite conflicts, half-open boundaries, seeded replay and direct Trotter action differences passed. 20 Python checks and a Chromium execution, restore and mobile check passed.
