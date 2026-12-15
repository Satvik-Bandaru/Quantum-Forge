# Master completion tracker

Each section applies its source, test evidence, validation, limitations and remaining work to its feature checklist. Unchecked items await implementation or verification.

## Platform checks

The [audit report](docs/platform-audit.md) lists the fourteen Git checkpoints and final Linux regression results. The feature checks below apply to the bounded models described in each section. Focused test totals overlap.

- [x] Preserve the original laboratories, saved records and export paths. See `backend/store.py`, `tests/test_api.py` and `frontend/tests`.
- [x] Retain one bounded worker, time and RSS limits, history and checkpoint recovery. See `backend/jobs.py` and `tests/test_studies.py`.
- [x] Support portable study designs, JSON and numeric CSV lab inputs, labeled controls and keyboard-accessible result tables. See `frontend/src/LabInputs.tsx`, `frontend/src/StudyCenter.tsx` and `frontend/tests/audit.spec.ts`.
- [x] Validate physics and chemistry grids with `scripts/check_references.py`. See [scientific evidence](SCIENTIFIC_VALIDATION.md).
- [x] Configure Linux, Windows and macOS automation in `.github/workflows/platform.yml` and run Linux production, API, worker and Chromium checks locally.
- [x] Serve the existing interface in Cloud Desktop. Keep test data, credentials, dependencies and local history outside source distribution.
- [ ] Run the native Windows and macOS matrix on those platforms.
- [ ] Verify optional generation with an installed offline Ollama model.

## 1. Research Experiment Center

Research Center groups studies by project and runs eight existing engines with per-trial recovery, descriptive comparisons and four export formats. An independent HOM formula checks factorial trials. Analytic SD and SEM checks, API resume, design validation, reports and all engine paths passed. 253 pytest tests and one study browser workflow passed on Linux. Production build passed. backend/studies.py, backend/jobs.py, backend/app.py, frontend/src/StudyCenter.tsx, tests/test_studies.py, frontend/tests/studies.spec.ts Up to four numeric axes, 96 trials and the latest 200 records in the notebook. Recovery uses the last SQLite checkpoint. Repeats increment disjoint seeds. Native macOS and Windows verification awaits CI.

- [x] Named research projects.
- [x] Experiment designer.
- [x] Multidimensional parameter sweeps.
- [x] Multiple random seeds and repeated experiments.
- [x] Statistical analysis and uncertainty.
- [x] Experiment comparisons.
- [x] Background job progress, cancellation and recovery.
- [x] Reproducible scientific reports.
- [x] Research methodology and provenance tracking.
- [x] CSV, JSON, Markdown and HTML exports.

## 2. Advanced Quantum Optimization

Advanced Labs adds named polynomial models, automatic integer penalties, four templates and multi-seed cost comparisons. Exhaustive slack and objective checks on all four presets, a 20-variable classical reference and end-to-end assignment optimum of 3 passed. 20 symbolic and study tests, production build and one browser execution, restore and mobile check passed. backend/symbolic.py, frontend/src/Workbench.tsx, tests/test_symbolic.py, frontend/tests/workbench.spec.ts 32 decisions and 64 encoded bits maximum. Enumeration through 14 decisions and simulated QAOA through 10 encoded bits within configured limits. No hardware claims.

- [x] Expand existing QUBO and Ising capabilities.
- [x] Symbolic objective and constraint modeling.
- [x] Automatic penalty construction with documented assumptions.
- [x] Independent constraint verification.
- [x] Larger optimization instances within resource limits.
- [x] Scheduling, assignment, knapsack and routing templates.
- [x] QAOA, simulated annealing, CP-SAT and classical optimization comparisons.
- [x] Runtime, solution quality, feasibility and optimality-gap benchmarking.
- [x] Multi-seed statistical analysis.
- [x] Clearly distinguish quantum simulation from quantum hardware execution.

## 3. Quantum AI and Machine Learning

Train fidelity kernels, variational and hybrid classifiers with classical controls. Closed-form overlap and parameter-shift derivatives agree. Imported data split and training replay deterministically. 26 focused and photon regression tests and one Chromium execution, restore and mobile check passed. backend/learning.py, frontend/src/Workbench.tsx, tests/test_learning.py, frontend/tests/workbench.spec.ts Binary labels, up to 240 rows and six qubits. One split. Depolarization at inference only. No advantage inferred.

- [x] Quantum kernel methods.
- [x] Variational quantum classifiers.
- [x] Hybrid quantum-classical neural networks.
- [x] Quantum feature maps.
- [x] Parameterized quantum circuits.
- [x] Gradient-based training.
- [x] Training and validation dashboards.
- [x] Dataset importing.
- [x] Reproducible train, validation and test splits.
- [x] Classical machine learning baselines.
- [x] Accuracy, precision, recall, loss and runtime comparisons.
- [x] Noise sensitivity and scalability experiments.

## 4. Quantum Error Correction

Compare stabilizer codes and mitigate readout and scaled noise. Syndrome propagation tracks anticommutation and logical cosets. Check commutation, first-order suppression and compare the repetition channel with the imported a44feee density engine. 30 focused and photon regression tests and one Chromium execution, restore and mobile check passed. backend/correction.py, frontend/src/Workbench.tsx, tests/test_correction.py, frontend/tests/workbench.spec.ts One ideal extraction round. Noise is independent Pauli error. Mitigation uses known symmetric readout error and two-point extrapolation.

- [x] Bit-flip and phase-flip codes.
- [x] Three-qubit repetition codes.
- [x] Five-qubit and seven-qubit code demonstrations.
- [x] Small surface-code experiments where scientifically supportable.
- [x] Syndrome extraction.
- [x] Logical versus physical error rates.
- [x] Noise model comparisons.
- [x] Readout error mitigation.
- [x] Zero-noise extrapolation experiments.
- [x] Independent validation of error behavior.

## 5. Advanced Quantum Computing

Extend assembly and circuit gates with CY and CRY and add dynamic density simulation. Bell negativity, reset after feedback, Bernstein–Vazirani, compiled density equivalence and controlled gates passed. 28 focused and photon regression tests and one Chromium execution, restore and mobile check passed. backend/dynamic.py, frontend/src/Workbench.tsx, tests/test_dynamic.py, frontend/tests/workbench.spec.ts Four-qubit density cap and one classical bit. Native optimization covers unconditional blocks. The step debugger remains unitary.

- [x] Advanced controlled gates.
- [x] Reset operations.
- [x] Mid-circuit measurements and classical feedback where supported.
- [x] Density-matrix visualization.
- [x] Entanglement and purity analysis.
- [x] Circuit depth and gate-count analysis.
- [x] Circuit compilation and optimization.
- [x] Bernstein–Vazirani and additional quantum algorithms.
- [x] Hardware connectivity visualization.
- [x] Circuit execution comparisons.

## 6. Programmable Quantum Photonics

Propagate Fock states through user-programmed passive optical networks. Nine HOM comparisons against the original simulator, no-click probabilities, entropy and count conservation passed. 37 focused and photon regression tests and one Chromium execution, restore and mobile check passed. backend/fock.py, frontend/src/Workbench.tsx, tests/test_fock.py, frontend/tests/workbench.spec.ts Up to six modes and four photons. Uniform output loss and a whole-trial distinguishability mixture. Entropy applies only to the pure ideal output.

- [x] Programmable optical circuit builder.
- [x] Beam splitters and phase shifters.
- [x] Multiple optical modes.
- [x] Bounded Fock-state simulation.
- [x] Single-photon and multiphoton interference.
- [x] Photonic entanglement.
- [x] Photon loss and distinguishability.
- [x] Detector models.
- [x] Hong–Ou–Mandel experiment extensions.
- [x] Small linear-optical quantum computing demonstrations.

## 7. Quantum Hardware Engineering

Connect simulated spectroscopy and calibrations with qutrit pulses and native GHZ comparisons. All eight presets, independent ODE and resonant analytic references, thermal checks, dark qutrit and noiseless compiled GHZ passed. 139 focused and photon regression tests and one Chromium execution, restore and mobile check passed. backend/hardware.py and connected, thermal and instruments engines ported from a44feee, frontend/src/Workbench.tsx, tests/test_hardware.py and corresponding instrument tests, frontend/tests/workbench.spec.ts Synthetic calibration only. The qutrit, two-level apparatus and profile benchmark are independent experiments.

- [x] Ramsey experiments.
- [x] Spin-echo experiments.
- [x] Pulse sequence editor.
- [x] Rabi oscillation extensions.
- [x] Relaxation and dephasing measurements.
- [x] Simulated calibration workflows.
- [x] Multilevel quantum systems.
- [x] Device connectivity and noise profiles.
- [x] Native-gate compilation.
- [x] Hardware performance comparisons.

## 8. Quantum Business and Supply Chain Technology

Model seven business decisions with imported costs and verified solutions. Hand-calculated optimum costs match CP-SAT for all seven example models. See docs/operations.md for JSON integration. 32 focused and photon regression tests and one Chromium execution, restore and mobile check passed. backend/business.py, frontend/src/Workbench.tsx, tests/test_business.py, frontend/tests/workbench.spec.ts Unit lots, discrete scheduling and a single vehicle. Customer identifiers should be removed before local import.

- [x] Inventory optimization.
- [x] Transportation optimization.
- [x] Vehicle routing.
- [x] Warehouse scheduling.
- [x] Production scheduling.
- [x] Resource allocation.
- [x] Network optimization.
- [x] Cost minimization.
- [x] Classical versus quantum optimization benchmarks.
- [x] Real dataset importing.

## 9. Quantum Networks and Communication

Simulate lossy entanglement distribution and communication on editable links. Geometric maximum waiting times match analytic cases. Ideal transport and fully depolarized fidelities, deterministic dense decoding and error-free sifting passed. 27 focused and photon regression tests and one Chromium execution, restore and mobile check passed. backend/network.py, frontend/src/Workbench.tsx, tests/test_network.py, frontend/tests/workbench.spec.ts Independent Werner links and ideal memories. Key sifting demonstrates statistics only. No secure key generation.

- [x] Quantum network topology editor.
- [x] Entanglement distribution.
- [x] Quantum teleportation.
- [x] Superdense coding.
- [x] BB84 quantum key distribution.
- [x] E91 protocol experiments.
- [x] Channel noise and photon loss.
- [x] Quantum repeater demonstrations.
- [x] Fidelity and communication-rate analysis.

## 10. External Quantum Hardware

Add opt-in Amazon Braket discovery, inspection, approved Bell submissions, tracking and local comparison. Mock SDK tests covered the off switch, approval rejection, status, retrieval and total variation from an ideal local Bell simulation. 26 provider and photon tests, production build and one offline Chromium confirmation test passed. backend/provider.py, frontend/src/Provider.tsx, tests/test_provider.py, frontend/tests/provider.spec.ts Live verification pending. No credentials, cloud execution or payments used. See docs/provider.md.

- [x] Provider authentication and configuration
- [x] Discover backends and capabilities
- [x] Track executions and retrieve results
- [x] Compare simulator and provider
- [ ] Verify live access separately

## 11. Quantum Chemistry and Materials

Compute minimal-basis diatomic Hamiltonians and molecular VQE bond scans. Contracted STO-3G Gaussian integrals yield −1.137270175 Hartree for H₂ at 0.7414 Å and −0.582695368 for H₂⁺ at two bohr. Nine VQE checks across H₂, H₂⁺ and HeH⁺ agree with diagonalization within 1e−7 Hartree. 34 focused and photon regression tests and one Chromium execution, restore and mobile check passed. backend/molecules.py, frontend/src/Workbench.tsx, tests/test_molecules.py, frontend/tests/workbench.spec.ts Fixed nuclei and minimal 1s basis. Errors are within-basis variational errors. No bulk materials or chemical accuracy claims.

- [x] Molecular Hamiltonians.
- [x] H₂ and other small supported molecular systems.
- [x] Molecular VQE.
- [x] Ground-state energy estimation.
- [x] Bond-distance sweeps.
- [x] Classical reference calculations.
- [x] Basis-set and approximation documentation.
- [x] Scientific error analysis.

## 12. AI Research Assistant

Research Center now retrieves reference notes, analyzes saved evidence, and proposes validated study designs. Record-linked HOM visibility and study replay passed. Generative calls tested with a stand-in. 16 advisor and study tests, a production build and Chromium design loading passed. backend/advisor.py, frontend/src/Advisor.tsx, tests/test_advisor.py, frontend/tests/advisor.spec.ts Offline retrieval uses text relevance. Optional local Ollama generation requires an installed offline model and was not verified live. No autonomous tool execution.

- [x] Explain quantum algorithms and physical concepts.
- [x] Interpret actual experiment results.
- [x] Suggest research configurations.
- [x] Generate reproducible experiment specifications.
- [x] Analyze benchmarking results.
- [x] Identify scientific limitations.
- [x] Assist with debugging and experimental design.

## 13. Quantum Academy

Quantum Academy offers eight lessons with numeric predictions, assembly challenges and saved progress. Correct and incorrect answers were tested against computed Born probabilities, reduced purity, phase oracles, feature-state overlaps, optimal knapsack value, HOM probabilities and state fidelity. 33 Python tests, production build and two Chromium workflows including progress after reload passed. backend/academy.py, backend/store.py, frontend/src/Workbench.tsx, tests/test_academy.py, frontend/tests/academy.spec.ts Short courses use ideal circuit outcomes and a one-millionth numeric tolerance.

- [x] Structured quantum computing courses.
- [x] Quantum mathematics.
- [x] Quantum mechanics.
- [x] Quantum algorithms.
- [x] Quantum AI.
- [x] Quantum optimization.
- [x] Photonics.
- [x] Interactive laboratory exercises.
- [x] Coding challenges.
- [x] Persistent learning progress.
- [x] Assessments based on actual scientific computations.

## 14. Space Technology Applications

Space planning compares contact schedules, mission budgets, payload choices and relay paths across constrained solvers. Independent optima for four presets, simultaneous station and satellite conflicts, half-open boundaries, seeded replay and direct Trotter action differences passed. 20 Python checks and a Chromium execution, restore and mobile check passed. backend/space.py, backend/symbolic.py, backend/business.py, frontend/src/Workbench.tsx, tests/test_space.py, frontend/tests/workbench.spec.ts Planning only on supplied windows. Path-integral annealing is a classical heuristic with six Trotter slices. No trajectory validation or spacecraft control.

- [x] Satellite scheduling.
- [x] Mission resource allocation.
- [x] Ground-station scheduling.
- [x] Space logistics optimization.
- [x] Communication-network optimization.
- [x] Classical and quantum-inspired solver comparisons.
