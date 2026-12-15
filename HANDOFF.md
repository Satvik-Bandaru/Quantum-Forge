# Development handoff

## Resume here

Local `codex/dev` contains the fourteen research checkpoints from `1ca879a` through `84e3450` and a final integration audit. Run `git status -sb` and `git log -16 --oneline` to confirm the exact checkout. The last published baseline inspected was `438b6db`. No research commit was pushed or merged. Keep the pre-existing branches independent.

The production build, pip check, 441 Python tests, numerical reference grids and 38 Chromium workflows passed in Linux Cloud. See [audit](docs/platform-audit.md) for evidence and [guide](docs/research-guide.md) for navigation. The app runs on loopback port 8777. Check health before starting another instance. Test with `python -m scripts.browser_test` using the project interpreter and a built frontend. The runner uses a disposable store.

Next review the changes and verify the native Windows and macOS matrix on authorized hosts. Live Braket, any paid task and publication require separate authorization. Ollama needs an installed offline model for live testing. The steps marked “Next” below are historical records.

## 1. Research Experiment Center

253 pytest tests and one study browser workflow passed on Linux. Production build passed. Up to four numeric axes, 96 trials and the latest 200 records in the notebook. Recovery uses the last SQLite checkpoint. Repeats increment disjoint seeds. Native macOS and Windows verification awaits CI. See Git log for checkpoint. Next implement Advanced Quantum Optimization.

## 2. Advanced Quantum Optimization

20 symbolic and study tests, production build and one browser execution, restore and mobile check passed. 32 decisions and 64 encoded bits maximum. Enumeration through 14 decisions and simulated QAOA through 10 encoded bits within configured limits. No hardware claims. See Git log for checkpoint. Next implement Quantum AI and Machine Learning.

## 3. Quantum AI and Machine Learning

26 focused and photon regression tests and one Chromium execution, restore and mobile check passed. Binary labels, up to 240 rows and six qubits. One split. Depolarization at inference only. No advantage inferred. See Git log for checkpoint. Next implement Quantum Error Correction.

## 4. Quantum Error Correction

30 focused and photon regression tests and one Chromium execution, restore and mobile check passed. One ideal extraction round. Noise is independent Pauli error. Mitigation uses known symmetric readout error and two-point extrapolation. See Git log for checkpoint. Next implement Advanced Quantum Computing.

## 5. Advanced Quantum Computing

28 focused and photon regression tests and one Chromium execution, restore and mobile check passed. Four-qubit density cap and one classical bit. Native optimization covers unconditional blocks. The step debugger remains unitary. See Git log for checkpoint. Next implement Programmable Quantum Photonics.

## 6. Programmable Quantum Photonics

37 focused and photon regression tests and one Chromium execution, restore and mobile check passed. Up to six modes and four photons. Uniform output loss and a whole-trial distinguishability mixture. Entropy applies only to the pure ideal output. See Git log for checkpoint. Next implement Quantum Hardware Engineering.

## 7. Quantum Hardware Engineering

139 focused and photon regression tests and one Chromium execution, restore and mobile check passed. Synthetic calibration only. The qutrit, two-level apparatus and profile benchmark are independent experiments. See Git log for checkpoint. Next implement Quantum Business and Supply Chain Technology.

## 8. Quantum Business and Supply Chain Technology

32 focused and photon regression tests and one Chromium execution, restore and mobile check passed. Unit lots, discrete scheduling and a single vehicle. Customer identifiers should be removed before local import. See Git log for checkpoint. Next implement Quantum Networks and Communication.

## 9. Quantum Networks and Communication

27 focused and photon regression tests and one Chromium execution, restore and mobile check passed. Independent Werner links and ideal memories. Key sifting demonstrates statistics only. No secure key generation. See Git log for checkpoint. Next implement External Quantum Hardware.

## 10. External Quantum Hardware

26 provider and photon tests, production build and one offline Chromium confirmation test passed. Live verification pending. No credentials, cloud execution or payments used. See docs/provider.md. See Git log for checkpoint. Next implement Quantum Chemistry and Materials.

## 11. Quantum Chemistry and Materials

34 focused and photon regression tests and one Chromium execution, restore and mobile check passed. Fixed nuclei and minimal 1s basis. Errors are within-basis variational errors. No bulk materials or chemical accuracy claims. See Git log for checkpoint. Next implement AI Research Assistant.

## 12. AI Research Assistant

16 advisor and study tests, a production build and Chromium design loading passed. Offline retrieval uses text relevance. Optional local Ollama generation requires an installed offline model and was not verified live. No autonomous tool execution. See Git log for checkpoint. Next implement Quantum Academy.

## 13. Quantum Academy

33 Python tests, production build and two Chromium workflows including progress after reload passed. Short courses use ideal circuit outcomes and a one-millionth numeric tolerance. Next implement planning for space applications.

## 14. Space Technology Applications

20 Python checks and a Chromium execution, restore and mobile check passed. Planning only on supplied windows. Path-integral annealing is a classical heuristic with six Trotter slices. No trajectory validation or spacecraft control. Next run and document the platform-wide audit.
