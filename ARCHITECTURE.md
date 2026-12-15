# Quantum Forge architecture

The local launcher starts one Uvicorn process on loopback port 8777. FastAPI serves frontend/dist and /api. During development Vite on 5178 proxies API calls to the same backend.

1. React App.tsx owns navigation, editable configurations, active jobs and history. Lab components submit a kind and configuration through api.ts.
2. backend/app.py enforces local host and origin rules. http_limits.py bounds request bodies. Pydantic validates each kind before POST /api/jobs starts work.
3. jobs.py spawns one CPU worker and monitors time and memory. The parent owns SQLite writes through store.py. A second simultaneous request receives HTTP 409. DELETE /api/jobs/{id} cancels a run.
4. The UI polls GET /api/jobs/{id}. History restores the executed configuration and result. GET /api/history/{id}/export generates JSON or CSV. Preserve old records when evolving schemas.

## Scientific boundaries

- quantum.py and science.py handle gates, sampling and optimization. machine.py executes programs and experiments.py implements named algorithms. Display order is q0 first.
- qubo.py maps binary objectives to Ising and compares five solvers. See [QUBO conventions](docs/qubo-model.md).
- physics.py models driven density matrices. See [Rabi model](docs/rabi-model.md).
- photonics.py models classical complex amplitudes and noisy power meters. See [MZI model](docs/mzi-model.md).
- photons.py handles the photons job kind, with single and hom scans. PhotonLab.tsx uses the shared Scope and Evidence components. The time-series exporter records one row per setting. See [photon counting](docs/photon-counting.md).

The local database is data/experiments.sqlite3. Keep each checkout's data independent. The isolated browser runner and Python suite use temporary stores. Direct Playwright runs operate on their configured service and create real saved records.

## Research data flow

- `GET /api/labs` exposes eleven modules in the explicit `backend/workbench.py` registry. The shared Workbench component renders each preset, including optical, link, schedule and pulse editors from `LabInputs.tsx`. Inputs are revalidated by the module in the worker. No user-supplied module or Python code is loaded. A lab result contains metrics, tables, model limits, software versions and optional plots, connectivity or a complex density matrix.
- `POST /api/studies/validate` checks a proposed design without scheduling work. The `study` job expands axes, seeds and repeats, executes an existing engine per trial and sends a row to the parent after each trial. SQLite holds the design, per-trial SHA-256 input digests, versions, measurements and progress in the original experiment document. `POST /api/studies/{id}/resume` creates a linked record and checks the saved prefix against the requested trials. A stopped job stays available for inspection. Study exports add Markdown and HTML. Projects are names on records.
- `GET /api/academy` reads distinct passed lessons from completed records across the store. New result kinds share the original JSON document schema. No destructive migration or separate user profile is required.
- `POST /api/advisor` reads local evidence and returns a proposed design for review. Its optional language-model call is restricted to a loopback Ollama endpoint. `POST /api/provider` has separate same-origin, header, server configuration and paid-submission checks. Synchronous provider operations are separate from the local CPU job queue. Task state stays with the provider and its identifier stays out of local lab history.
- The [research guide](docs/research-guide.md) covers navigation and replay. The [platform audit](docs/platform-audit.md) records limits, checkpoints and tests.

## 1. Research Experiment Center

backend/studies.py, backend/jobs.py, backend/app.py, frontend/src/StudyCenter.tsx, tests/test_studies.py, frontend/tests/studies.spec.ts — Research Center groups studies by project and runs eight existing engines with per-trial recovery, descriptive comparisons and four export formats.

## 2. Advanced Quantum Optimization

backend/symbolic.py, frontend/src/Workbench.tsx, tests/test_symbolic.py, frontend/tests/workbench.spec.ts — Advanced Labs adds named polynomial models, automatic integer penalties, four templates and multi-seed cost comparisons.

## 3. Quantum AI and Machine Learning

backend/learning.py, frontend/src/Workbench.tsx, tests/test_learning.py, frontend/tests/workbench.spec.ts — Train fidelity kernels, variational and hybrid classifiers with classical controls.

## 4. Quantum Error Correction

backend/correction.py, frontend/src/Workbench.tsx, tests/test_correction.py, frontend/tests/workbench.spec.ts — Compare stabilizer codes and mitigate readout and scaled noise.

## 5. Advanced Quantum Computing

backend/dynamic.py, frontend/src/Workbench.tsx, tests/test_dynamic.py, frontend/tests/workbench.spec.ts — Extend assembly and circuit gates with CY and CRY and add dynamic density simulation.

## 6. Programmable Quantum Photonics

backend/fock.py, frontend/src/Workbench.tsx, tests/test_fock.py, frontend/tests/workbench.spec.ts — Propagate Fock states through user-programmed passive optical networks.

## 7. Quantum Hardware Engineering

backend/hardware.py and connected, thermal and instruments engines ported from a44feee, frontend/src/Workbench.tsx, tests/test_hardware.py and corresponding instrument tests, frontend/tests/workbench.spec.ts — Connect simulated spectroscopy and calibrations with qutrit pulses and native GHZ comparisons.

## 8. Quantum Business and Supply Chain Technology

backend/business.py, frontend/src/Workbench.tsx, tests/test_business.py, frontend/tests/workbench.spec.ts — Model seven business decisions with imported costs and verified solutions.

## 9. Quantum Networks and Communication

backend/network.py, frontend/src/Workbench.tsx, tests/test_network.py, frontend/tests/workbench.spec.ts — Simulate lossy entanglement distribution and communication on editable links.

## 10. External Quantum Hardware

backend/provider.py, frontend/src/Provider.tsx, tests/test_provider.py, frontend/tests/provider.spec.ts — Add opt-in Amazon Braket discovery, inspection, approved Bell submissions, tracking and local comparison.

## 11. Quantum Chemistry and Materials

backend/molecules.py, frontend/src/Workbench.tsx, tests/test_molecules.py, frontend/tests/workbench.spec.ts — Compute minimal-basis diatomic Hamiltonians and molecular VQE bond scans.

## 12. AI Research Assistant

backend/advisor.py, frontend/src/Advisor.tsx, tests/test_advisor.py, frontend/tests/advisor.spec.ts — Research Center now retrieves reference notes, analyzes saved evidence, and proposes validated study designs.

## 13. Quantum Academy

backend/academy.py, backend/store.py, frontend/src/Workbench.tsx, tests/test_academy.py, frontend/tests/academy.spec.ts — Quantum Academy offers eight lessons with numeric predictions, assembly challenges and saved progress.

## 14. Space Technology Applications

backend/space.py, backend/symbolic.py, backend/business.py, frontend/src/Workbench.tsx, tests/test_space.py, frontend/tests/workbench.spec.ts — Space planning compares contact schedules, mission budgets, payload choices and relay paths across constrained solvers.
