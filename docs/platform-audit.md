# Quantum Forge research edition audit

**Local integration passed on Linux.** All fourteen milestones have local Git checkpoints on `codex/dev`. The pre-expansion baseline was `438b6db`. The final audit commit was `7497627`. The implementation keeps the original React and TypeScript shell, FastAPI service, process boundary and SQLite documents. The audit preceded publication to the development branch. It involved no merge into main, provider submission or migration of user data.

Open **Research Center** for projects and the evidence assistant. Open **Advanced Labs** for the eleven new workbenches and optional provider controls. The original laboratories remain in the sidebar. Use the [installation instructions](../README.md), [research guide](research-guide.md) and [architecture report](../ARCHITECTURE.md).

## Milestone inventory

The [master checklist](../MASTER_COMPLETION_TRACKER.md) maps individual requirements to source files, tests and limits. [Project status](../PROJECT_STATUS.md) records results from each stage. The following entries are in implementation order. Each extends the previous tree.

| # | Commit | Function | Validation and scope |
| --- | --- | --- | --- |
| 1 | `1ca879a` | Research Experiment Center | Eight engines, factorial grids, seeds, sample SD and SEM, comparisons, resume and four report formats. Up to 96 trials across four axes. |
| 2 | `df3df6a` | Constrained optimization | Named binary polynomials and integer slack, independent feasibility, CP-SAT, enumeration, Ocean and simulated QAOA. The assignment optimum is 3. |
| 3 | `8293aec` | Quantum machine learning | RY feature maps, kernel, variational and hybrid training compared with logistic regression. Closed-form gradient and overlap checks. One binary split. |
| 4 | `aafbbc8` | Error correction | Bit and phase repetition, five- and seven-qubit codes and rotated surface 9. Exact syndrome weights, readout inversion and extrapolation. One ideal round. |
| 5 | `4ff8e68` | Advanced quantum computing | CY, CRY, Bernstein–Vazirani, SWAP test, density visualization, measurement, conditional gates, reset and compilation. Dynamic simulator limited to four qubits and one bit. |
| 6 | `a2d1bd7` | Programmable photonics | Creation operators, loss, partial overlap mixture, detector statistics and dual-rail example. Cross-checked against original HOM. Up to six modes and four photons. |
| 7 | `e429652` | Hardware engineering | Simulated Ramsey, echo, Rabi, calibration, thermal and decay experiments. A separate qutrit pulse model and two GHZ compiler profiles. ODE and analytic references. |
| 8 | `562c8a5` | Supply chain | Seven cost models including assignment, lots and a single vehicle. Known optimal example costs and original-constraint checks. [Import contracts](operations.md). |
| 9 | `8285cc0` | Networks | Lossy Werner links, ideal storage, swapping, teleportation, dense coding, BB84 and E91 statistics. Checked limits and geometric waiting times. No secret key service. |
| 10 | `cb11f3b` | External hardware | [Braket adapter](provider.md) using the AWS credential chain. Mocked discovery, capability inspection, explicit approval, Bell task status, retrieval and probability comparison. **Live access pending.** |
| 11 | `dd3d923` | Chemistry | Fixed-nuclei STO-3G energies and bond scans for H₂, H₂⁺ and HeH⁺. Variational estimates compared with diagonalization. No bulk materials calculation. |
| 12 | `99521a0` | Research assistant | Local retrieval, run evidence and validated proposal generation. Optional Ollama explanation tested with a stand-in. No autonomous actions. |
| 13 | `ca8c5a7` | Quantum Academy | Eight graded lessons with assembly challenges. Tests check correct and incorrect answers and SQLite progress after reload. |
| 14 | `84e3450` | Mission planning | Contact and station conflicts, shared resource and cargo constraints, relay paths, and a six-slice path-integral heuristic. Verified optima for four presets. No orbit or control model. |

Use `git log --reverse --oneline 438b6db..codex/dev` for the complete sequence including the audit commit. The connected instruments, thermal models and repetition reference reuse compatible computation from the previously inspected `a44feee` branch. That branch and its independent UI remain separate.

## Acceptance evidence

Environment used Linux Cloud, Python 3.12.14, Node.js 24.22.3 and Chromium 156.0.8078.79. Commands below assume an activated project virtual environment at the repository root and installed dependencies. See [setup](../README.md) for Windows and macOS command paths.

| Check | Observed result |
| --- | --- |
| `python -m pip check` | No broken requirements |
| `python -m pytest -q` | 441 passed in 46.65 s, one Starlette test-client deprecation warning for httpx |
| `npm --prefix frontend run build` | TypeScript and Vite passed. Production bundle built and served on loopback. |
| `python -m scripts.browser_test` | 38 Chromium workflows passed in 3.6 minutes using a temporary database and `PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH=/usr/bin/chromium` |
| `python -m scripts.check_references` | 231 ideal HOM settings, maximum absolute probability error below 4.45 × 10⁻¹⁶. Nine molecular VQE cases, maximum within-basis error below 4.89 × 10⁻¹⁵ Hartree. |
| Additional example jobs | All 21 completed in a separate store, including an 18-trial study, eleven workbenches, both original photon scans and seven other original engine jobs. |
| Cloud view | Health endpoint ready at port 8777. Dashboard and navigation opened in Cloud Desktop. A visual tour captured 28 full-page views using example data without browser errors. |
| Original database | SQLite integrity check returned `ok`. Two existing experiment records remained. The file SHA-256 matched its pre-audit value. No test runs were added there. |
| Git and artifacts | Whitespace check passed. Tracked and proposed files were checked for secret patterns and sensitive paths. No matches. Original documentation screenshots stayed unchanged. |

These checks cover the delivered examples and bounded input classes. [Scientific validation](../SCIENTIFIC_VALIDATION.md) distinguishes analytic comparisons from results that share a model. No evidence of quantum advantage, physical calibration, experimental chemistry accuracy, secure communications or validated orbital mechanics is claimed.

## Reliability and performance

The API caps received request bodies at 256,000 bytes. Pydantic checks inputs before worker dispatch. The standard job budget is one worker, 45 seconds and 1,024 MiB resident memory. The RSS check is reactive. Tests exercise concurrent-job rejection, worker failure, cancellation, timeout, memory termination and restart. A real 48-trial study was stopped after a saved row, then resumed into a new record. The test checks all 48 results and preserves the stopped parent.

In the 21-example run, the eleven advanced jobs reported a median internal time of 0.601 seconds and a range of 0.011–5.643 seconds. Each used the first preset, except the Bell density example and the correct 0.25 Academy prediction. These are single observations during parallel test activity. They exclude process startup and rendering and do not predict maximum-size throughput. Large batches can time out. Each saved trial includes effective inputs by digest, a seed, a grid point, scalar results and software versions. The full design records defaults and methodology. For repeatability compare identical package versions, configuration and seed ranges. Timings can differ.

## Defects corrected during integration

- A repetition reference object could be mistaken for a density matrix. The renderer type-checks the field and newly saved runs use a distinct key. Legacy results were reopened.
- A late initialization step could replace a newly selected lab with the default. Selection now initializes before interaction. The full run exercised all eleven labs, including Academy and programmable photonics.
- Interrupted study summaries can lack a runtime. History now displays a missing value and allows recovery. Imported designs are validated before execution. Replication keeps the selected photon's contrast setting.
- Amplitude validation uses the drive equation directly. Thermal model computation stays inside the worker. A five-qubit weight enumerator provides an additional independent channel check.
- Browser screenshots now go to ignored test output. Structured editors, CSV parsing, saved result tables and study design imports have dedicated browser coverage.

## Security, accessibility and external verification

Use one trusted local session. Loopback host and browser-origin checks, bounded inputs, separate provider authorization and sanitized provider errors reduce exposure. The Git scan checks representative key, token, credential, private file and home-directory patterns. It cannot detect all private information. Do not import secrets or include personal data in report text. The [provider instructions](provider.md) explain exact opt-in steps and charges.

Keyboard activation, labeled controls, focusable result grids and 390-pixel layouts were exercised in Chromium. Numeric tables accompany visualizations. A formal accessibility audit, screen-reader validation and a broader browser matrix remain open.

Linux execution passed. The [workflow](../.github/workflows/platform.yml) defines Linux, Windows and macOS jobs. Native Windows and macOS runs are pending. Live AWS discovery, submission and result verification remain pending. A real offline Ollama model has not been exercised. Local research, calculations, Academy and evidence retrieval work without either service.

See [remaining limits](../KNOWN_LIMITATIONS.md), [handoff](../HANDOFF.md), [roadmap](../ROADMAP.md) and [changelog](../CHANGELOG.md) for future review.
