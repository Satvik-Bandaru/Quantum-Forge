# Project status

## Research edition on local codex/dev

All fourteen expansion checkpoints are implemented within the [documented limits](KNOWN_LIMITATIONS.md). The [platform audit](docs/platform-audit.md) lists the commits and the [master checklist](MASTER_COMPLETION_TRACKER.md) maps features to code and tests. The Linux run passed 441 Python tests, 38 Chromium workflows, the production build, dependency checks and the numerical reference grids. Twenty-one additional local example jobs completed in a fresh temporary store.

Next verify the native Windows and macOS runners and review the research commits. Keep public publishing and any chargeable task subject to separate approval. Live Braket and local Ollama access remain unverified. See [installation and sync](README.md) and the [research guide](docs/research-guide.md).

## Earlier baseline

The shared development baseline is v0.4 from main at d431825. Codex and Claude start from the same setup on codex/dev and claude/dev. Existing milestone branches have separate work. Review their differences before integration.

The lab supports circuit and assembly simulation, eleven experiments, QUBO/Ising, optimization, driven two-level dynamics, classical MZI optics, SQLite history and exports. The Linux cloud baseline passed 215 Python tests, the production build and a browser Bell circuit save/restore check. Windows x64 Python 3.12 wheel resolution passed a dry run. Native Windows and Mac checks remain to be run on this revision.

## Quantum Optics on codex/dev

The single-photon Mach–Zehnder and two-photon Hong–Ou–Mandel experiments are available from Quantum Optics. Both save 81 settings, seeded counts and exact probabilities. History, CSV, JSON and SVG are supported. See [photon counting](docs/photon-counting.md) for assumptions.

Cloud validation passed 239 Python tests, all 21 Chromium workflows and the production TypeScript/Vite build. A cross-check against the existing lossless MZI at 21 splitter settings and 81 phases agreed within 8 × 10⁻¹⁶. HOM tests cover independently computed two-particle amplitudes, partial distinguishability, unbalanced splitters and number conservation.

The following entries summarize each local milestone at the time it was tested. The focused counts overlap.

## 1. Research Experiment Center

Research Center groups studies by project and runs eight existing engines with per-trial recovery, descriptive comparisons and four export formats. 253 pytest tests and one study browser workflow passed on Linux. Production build passed.

## 2. Advanced Quantum Optimization

Advanced Labs adds named polynomial models, automatic integer penalties, four templates and multi-seed cost comparisons. 20 symbolic and study tests, production build and one browser execution, restore and mobile check passed.

## 3. Quantum AI and Machine Learning

Train fidelity kernels, variational and hybrid classifiers with classical controls. 26 focused and photon regression tests and one Chromium execution, restore and mobile check passed.

## 4. Quantum Error Correction

Compare stabilizer codes and mitigate readout and scaled noise. 30 focused and photon regression tests and one Chromium execution, restore and mobile check passed.

## 5. Advanced Quantum Computing

Extend assembly and circuit gates with CY and CRY and add dynamic density simulation. 28 focused and photon regression tests and one Chromium execution, restore and mobile check passed.

## 6. Programmable Quantum Photonics

Propagate Fock states through user-programmed passive optical networks. 37 focused and photon regression tests and one Chromium execution, restore and mobile check passed.

## 7. Quantum Hardware Engineering

Connect simulated spectroscopy and calibrations with qutrit pulses and native GHZ comparisons. 139 focused and photon regression tests and one Chromium execution, restore and mobile check passed.

## 8. Quantum Business and Supply Chain Technology

Model seven business decisions with imported costs and verified solutions. 32 focused and photon regression tests and one Chromium execution, restore and mobile check passed.

## 9. Quantum Networks and Communication

Simulate lossy entanglement distribution and communication on editable links. 27 focused and photon regression tests and one Chromium execution, restore and mobile check passed.

## 10. External Quantum Hardware

Add opt-in Amazon Braket discovery, inspection, approved Bell submissions, tracking and local comparison. 26 provider and photon tests, production build and one offline Chromium confirmation test passed.

## 11. Quantum Chemistry and Materials

Compute minimal-basis diatomic Hamiltonians and molecular VQE bond scans. 34 focused and photon regression tests and one Chromium execution, restore and mobile check passed.

## 12. AI Research Assistant

Research Center now retrieves reference notes, analyzes saved evidence, and proposes validated study designs. 16 advisor and study tests, a production build and Chromium design loading passed.

## 13. Quantum Academy

Quantum Academy offers eight lessons with numeric predictions, assembly challenges and saved progress. 33 Python tests, production build and two Chromium workflows including progress after reload passed.

## 14. Space Technology Applications

Space planning compares contact schedules, mission budgets, payload choices and relay paths across constrained solvers. 20 Python checks and a Chromium execution, restore and mobile check passed.
