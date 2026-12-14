# Operations research demos — 2026-12-14

`backend/business.py` minimizes ten bounded synthetic problems on the local CPU. Certificates are HiGHS through SciPy, OR-Tools CP-SAT, dynamic programming, Held–Karp, or exhaustive search. Simulated annealing and a named greedy rule are not overwritten with the certificate. A positive absolute gap is heuristic cost minus the certified minimum. The relative gap divides that by `max(|certified minimum|, 1)`. These runs do not use a quantum processor, ChainMind, or market data.

Hand-checked cases asserted by `tests/test_business.py` on this date, all passing inside the 988-test suite:

| Problem | Certified minimum | Independent check | Heuristic gap |
| --- | --- | --- | --- |
| Product mix | −26 (profit 26) | vertex (2, 4) | unit-profit greedy −20, gap 6 |
| Supplier selection | 67 | eight units at unit cost 4 plus two at unit cost 5, with both fixed costs | cheapest-unit fill 69, gap 2 |
| Inventory | 8 | order 2 then 0 beats lot-for-lot | lot-for-lot 12, gap 4 |
| Transportation | 16 | shipment `[[3, 2], [0, 4]]`, also enumerated in the test | instance-dependent |
| Two docks | 12 | partition `{6,6}` and `{5,4,3}` | longest-processing-time 13, gap 1 |
| Weighted tardiness | 2 | sequence 1, 0, 2 | earliest due date 5 |
| Knapsack | −8 (value 8) | items of weights 3 and 3 | density greedy −7; exhaustive QUBO matched |
| Portfolio | −5 | one project; both projects pay risk 10 | return/cost greedy 0, gap 5; exhaustive QUBO matched |
| Min-cost flow | 10 | two-hop path, not the direct arc | fewest-hop 50, gap 40 |
| Symmetric TSP | 4 | four-city tour enumeration in the test | nearest neighbor matched on this square |

Seed 42 transportation, shown in the Operations Lab, certified shipping cost 32 with HiGHS, CP-SAT, cheapest-cell, and annealing all at gap 0. Seed 42 network flow certified cost 8 against fewest-hop cost 40. A zero gap is agreement on that instance, not a general claim. Evidence is the pytest run recorded in `GROK.md`, not a hardware experiment.

# Regression preservation follow-up — 2026-12-02

All scientific code, reference cases, seeds and tolerances remain unchanged. The preceding hosted run passed 960 Python tests (54.03 s); after fixing the final camera test wait, all 51 local browser workflows passed (2.1 min), including Bell execution and History reload. These are distinct measured runs. Three camera-destination poll deadlines allow thirty seconds for software rendering; no numerical assertion was relaxed. This adds no hardware-accuracy or rendering-performance claim. Evidence: `docs/verification/p3-ci-2026-12-02/REPORT.md`; final exact-commit CI is recorded separately by GitHub/release verification.

# Scientific validation ledger

## Downloaded application regression — 2026-11-30

The extracted P3 package independently passed the existing **960 Python /51 browser tests**, including unchanged circuit references and physicality/conservation/reproducibility checks. No numerical model or tolerance changed. The CI follow-up only provisions the already-required zsh shell on Ubuntu. All16 rebuilt frontend files match the packaged UI. This is regression evidence, not additional hardware validation. See `docs/verification/p3-delivery-2026-11-30/DOWNLOAD.md`.

## P2/P3 live smoke evidence — 2026-11-30

The updated live service completed and saved browser-triggered Bell run `b26d53f8-5a0f-466a-b9b4-2ed3f2f6d8f6`, then reopened it after a page reload. 1,024shots, seed42,00=526 and11=498; exact ideal Bell probabilities and total sampled counts passed the existing browser assertions. No new scientific model or accuracy claim. All pre-existing saved records were preserved. Evidence:`docs/verification/p3-delivery-2026-11-30/ACTIVATION.md`.

## P3 regression preservation — 2026-11-30

All-history recovery changes only storage startup traversal. The complete suite passed **960 Python / 51 browser tests**, including the unchanged 248 independent circuit-reference cases. Nine added cases validate recovery boundaries, rollback and data preservation; no equations, seeds, tolerances or scientific tests changed. Isolated Bell evidence: 1,024 shots, 00=526, 11=498. This is classical simulation, with no new hardware accuracy or scientific coverage claim. Report: `docs/verification/p3-recovery-2026-11-30/REPORT.md`.

## P2 numerical regression preservation — 2026-11-30

P2 changes history/storage error handling, exports and presentation, not scientific equations, references, seeds or numerical tolerances. The complete isolated suite passed **951 Python tests in 46.35 s**, including the unchanged 248 independent circuit-reference cases and existing analytic, physicality, conservation and reproducibility tests. The 189 new Python cases and 11 new browser cases concern engineering robustness.

All **51 browser tests passed in 5.4 min**, including a saved Python-backed Bell experiment with 1,024 shots (00=526, 11=498). Typed errors prevent malformed saved evidence from becoming misleading displayed measurements; missing results do not create fabricated CSV solver rows. This is classical simulation evidence, not hardware calibration or new independent scientific validation. No new coverage percentage, external-simulator comparison or model accuracy claim is made. Report: `docs/verification/p2-history-2026-11-30/REPORT.md`.

## Interpretation

This application performs classical CPU simulations. Numerical agreement with mathematical references does not establish physical-device accuracy. Educational equipment and photographs are distinct from measured simulation outputs. No hardware calibration has been performed.

## M-P0 numerical regression preservation — 2026-11-23

M-P0 changes engineering hygiene, launcher behavior, runtime table validation and regression reporting. Scientific equations, seeds, physical assumptions and numerical tolerances are unchanged. The fresh baseline passed 747 Python tests; the final suite passed **762 in 39.97 s**, including the unchanged 248 independent circuit-reference cases and existing analytic, ODE, conservation, physicality and fixed-seed replay tests. The 15 added cases concern table guards and launcher behavior, not new scientific validation.

All **40 browser tests** passed (2.4 minutes), including a Python-backed Bell run and saved History reload in a disposable database (1,024 shots; 00=526, 11=498). No new coverage percentage, QuTiP comparison or hardware-accuracy claim is made. Existing scientific/model limitations remain. See `docs/verification/mp0-2026-11-23/REPORT.md` for exact commands, failed pre-fix tests, final passes and remaining history-resilience findings.

## Milestone A recovery preservation — 2026-11-23

The four reliability repairs change worker recovery and request validation; equations, physical assumptions, reference seeds and numerical tolerances are unchanged. The fresh full suite passed **747 tests in 32.50 s**, including all 248 independent circuit-reference cases; the 35 added cases test failure handling and validation, not new physics. All **40 browser tests** passed, including a Python-backed Bell run and History reload in a temporary database (1,024 shots; 00=526, 11=498). No real user database was opened or changed. Evidence: `docs/verification/v07-a-recovery-2026-11-22/REPORT.md`.

No new coverage percentage, QuTiP comparison, hardware calibration or physical-accuracy claim is made. Existing model limitations remain in effect; best-effort progress persistence and polled resource supervision are operational behavior, not additional numerical validation.

## M2 regression preservation — 2026-11-15

M2 changes security, storage and worker lifecycle, not scientific equations, seeds or tolerances. The full suite passed **712 tests in 31.04 s**, including all existing independent references. Security/storage/lifecycle selection passed **71 tests in 4.58 s**. No new hardware-accuracy claim is made. Actual production HTTP probes verify Host/Origin boundaries, fixed/chunked body limits and one-worker enforcement. Evidence: `docs/verification/codex-m2/`; full application/browser result: BUILD_STATUS.md.

## M1 independent circuit-reference evidence

Methods, bounds, sources and preselected seeds: `docs/VALIDATION-PLAN.md`. Raw logs and full case configurations: `docs/verification/codex-m1-reference/`.

| Date | Check | Measured result |
| --- | --- | --- |
| 2026-11-15 | Reference pytest selection | 248 passed, 393 deselected; 12.37 s |
| 2026-11-15 | Explicit mutation guards | 2 passed; 0.71 s |
| 2026-11-15 | Ideal circuit comparisons | 300; maximum aligned amplitude error 1.5463617361248926e-15 |
| 2026-11-15 | State normalization deviation | maximum 1.5543122344752192e-15 |
| 2026-11-15 | Noisy circuit comparisons | 30; 8,192 shots each; 0 Holm rejections at alpha 0.001 |
| 2026-11-15 | Minimum adjusted p-value | 0.725540558978316 |
| 2026-11-15 | Minimum expected / observed bin counts | 203.72163049717665 / 213 |
| 2026-11-15 | Full Python suite | 641 passed; 24.86 s pytest / 25.38 s wall |
| 2026-11-15 | Whole pytest-process maximum RSS / peak footprint | 294,043,648 / 239,289,400 bytes |

The new package uses no production execution or simulator imports. Both reference kernels share their own gate definitions; hand-derived component tests, production differential checks and import guards provide separate checks. The noisy family uses an asymptotic test with nonzero false-rejection risk; success is bounded regression evidence. The 24 formula checks in the supplied external research report were not rerun or newly claimed by M1. Thermal, calibration inference and real-device accuracy are outside this circuit-reference milestone.

## Existing verified models

- `docs/rabi-model.md`: rotating-frame driven two-level system, constant Lindblad generator, analytic resonant/detuned Rabi and T1/T2 references; density trace, Hermiticity and positivity tests.
- `docs/mzi-model.md`: classical coherent optical amplitudes, loss and optical power; this is not a single-photon experiment.
- `docs/qubo-model.md`: bounded optimization with exact reference and objective consistency.
- `docs/virtual-computer.md`: ideal states and final noisy sampled counts are explicitly distinct.
- Historical baseline: 215 Python tests and 26 browser tests passed on 2026-11-15; raw evidence is in `docs/verification/`.

## Connected bench — implemented and component-validated

See [full equations, conventions and sources](docs/connected-model.md). Five typed instruments and five directed signal links determine one finite-temperature, rotating-frame two-level experiment. The basis is ground |0>, excited |1>, with Z = diag(1,−1); stored detuning is device minus source, so the Hamiltonian has −detuning × Z. Time is µs, drive/detuning MHz, absolute carrier GHz, bath temperature K.

- Exponential cooldown advances only through explicit simulated elapsed time. Temperature fixes Gibbs initialization and bosonic upward/downward rates with detailed balance.
- Microwave power after line attenuation determines field drive through the declared device coupling. Pulse phase/duration and source/device frequency change actual segment propagators.
- Finite square pulses include detuning and decoherence throughout Rabi, Ramsey, echo, T1, frequency and amplitude sweeps. Readout applies a confusion channel followed by seeded binomial trials.
- Readout calibration prepares ideal synthetic |0> and |1>; estimates and plug-in standard errors identify the configured assignment model only. No physical device was calibrated.
- 63 component tests cover analytical Rabi/thermal/T1/Ramsey/echo references, physical sign/phase, an independently coded DOP853 ODE, subdivision consistency, maximal bounded requests, density finiteness/trace/Hermiticity/positivity, faults, ports, seeds and failed numerical propagation.
- Same-method subdivision is explicitly a floating-point consistency check, not an independent error estimator. Dense sampling may still miss oscillations; the result and UI show resolution warnings.

[Real browser control comparisons](docs/verification/nexus-connected-controls.json) contain full returned records for power, detuning and temperature changes. The visible in-app Ramsey run [96e7ff4b](docs/verification/nexus-native-ramsey-run.json) executed 101 ensembles × 1024 shots at source 5.0003 GHz, device 5 GHz. Numerical checks passed; model runtime 0.0240 s, worker wall 0.2464 s, worker high-water RSS 62,291,968 bytes (~59.4 MiB). These are actual observations, not performance guarantees.

## Quantum research — implemented and component-validated

See [quantum channel definitions and primary references](docs/research-models.md).

- Bit-flip QEC: encode arbitrary α|0>+β|1> into 8-dimensional space, apply all eight independent X-error patterns, parity projectors and ideal recovery, then decode/partialtrace. The independent logical probability is pL=3p²−2p³; arbitrary-state fidelity is compared with the logical mixture, not equated to1−pL for every input. Pattern/syndrome/logical error counts and computational-basis measurements have distinct meanings. No general-noise protection or noisy-syndrome performance is claimed.
- Photon optics: propagate vacuum plus two one-photon modes, apply complete-positive path dephasing, unequal arm loss and detector inefficiency. Optical population and detector outcomes conserve probability; counts sum to exactly the submitted trials. Loss and missed detection are separate. Classical-looking fringe shape alone is not evidence of nonclassical light.
- 56 tests cover independent polynomials, complex states, interference amplitudes, complete loss, disabled detectors, endpoint channels, density physicality, seeds and request bounds. Exact 101-point reference sweeps are not additional sampled measurements.
- Independent review additionally checked 30 randomized QEC and 30 photon cases: maximum deviations 4.44e−16 and 1.11e−16 respectively.

## Persistence, failures and resource evidence

Nine new API tests execute real workers, verify immutable history/CSV/JSON, restart persistence, invalid inputs, graph interlocks, cancellation and explicit local compute policy. Apparatus saves use transactional optimistic revisions. Browser regressions cover a second session saving while a draft navigates away/back, and delayed initial loading; an older draft cannot silently acquire a newer base revision.

Every completed worker records wall time and process high-water RSS, including imports. Connected results separately record model time and a current RSS snapshot; these labels are not interchangeable. Existing watchdog time/memory bounds and single-job concurrency remain. `/api/compute/policy` declares two free local categories and an inactive remote boundary; no accounts, metering charges, payments or remote services exist.

## Remaining scientific limits

No calibrated hardware accuracy is established. The connected model excludes multilevel transmon leakage, pulse distortion, non-Markovian noise and correlated environments. Cryogenic cooldown supports the legacy first-order model and the new constant-coefficient lumped thermal network; neither is calibrated refrigerator thermodynamics. The photon model excludes source imperfections, dark counts, detector timing and multiphoton/HOM effects. Materials science, noisy repeated QEC and inference with uncertain nuisance parameters remain backlog items. Final integrated build/test evidence is recorded in BUILD_STATUS.md.

## Historical integrated verification — 2026-11-15

On 2026-11-15, the complete regression passed: 343 Python tests, 35 browser tests, dependency checks, production build and isolated backend startup. See BUILD_STATUS.md and docs/verification/nexus-final-*.log. The prior 215/26 baseline and all then-new tests are included; no separate full-platform/hardware validation is implied.

## v0.6 connected thermal and calibration extension

See docs/thermal-model.md for the three-node energy equations, capped cooling, fixed room boundary and numerical limits. Twenty-two added thermal/signal tests verify independent exponential/linear limits, isolated equilibrium, energy conservation, DOP853 agreement, tolerance refinement, boundary behavior, faults and declared signal provenance. The calculated mixing-chamber temperature drives existing Gibbs populations and thermal transition rates. No heat is silently inferred from microwave attenuation.

Twenty added calibration tests cover a separate analytical damped Bloch formula, sampled-count likelihood recovery, fixed-seed repeatability, changed power, Wilson intervals including zero/all-success counts, conditional confidence intervals, invalid/weak/unbracketed fits, optimizer failure, undersampling aliases and subnormal ranges. Dephasing uses actual finite Ramsey pulses; its ideal instantaneous-pulse T2 reference is an approximation comparison, not a fitted Tphi measurement.

Eight new integration tests cover numerical failure without apparatus mutation, CSV physical evidence, connected timeout lifecycle, worker numerical failure, actual thermal jobs and exact saved replay, both new protocols and legacy configs. Historical v0.6 verification on 2026-11-15: 393 Python tests passed in 16.66 s, 40 browser tests passed in 2.0 minutes, production build passed in 3.18 s, and the actual v0.6 launcher/live backend completed a saved Bell run. The former approval-review blocker was resolved through normal approval. Independent whole-phase review remains separate from these verified execution checks; see BUILD_STATUS.md.

Pulse-calibration uncertainty is conditional on the declared temperature, coherence and assignment parameters; it excludes their uncertainty and model discrepancy. The conservative resolution guard deliberately declines calibration for undersampled acquisitions even when a low-frequency aliased likelihood fits well. Physical parameter uncertainties remain unknown/null until evidence supports an estimate; numerical tolerances are not physical error bars.
