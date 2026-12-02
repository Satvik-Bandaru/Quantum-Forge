# Delivery follow-up — 2026-12-02

The final local regression after the camera-test synchronization fix passed **960 Python tests (51.82 s), 51 browser tests (2.3 min), TypeScript and Vite (6.50 s)**, exit 0. This run completed in the continuing November 30 verification session and was reviewed on December 2. The unchanged app build is byte-identical. GitHub's earlier reset-camera timeout was independently reproduced under slow render callbacks; only two test poll deadlines changed, with all destination assertions retained. Hosted CI on the corrected commit is checked separately after publication. Evidence: `docs/verification/p3-ci-2026-11-30/REPORT.md`.

# Build status — Quantum Forge v0.6 with M2 hardening

## P2/P3 download and GitHub delivery — 2026-11-30

The live lab is updated, backed up and verified. GitHub `codex/mp0-engineering-hardening` received P2/P3 and the CI-only zsh setup correction (`9f007d3`). The extracted P3 macOS ZIP passed **960 Python tests in54.83 s,51 browser tests in2.7 min**, TypeScript and Vite5.82 s; all16 rebuilt frontend files match its prebuilt UI. Earlier archive and original saved history are preserved. Source97ff7f0 archive:45,824,138bytes,714files, checksum in `package-build.json`.

A final complete archive can include the CI/documentation-only follow-up; its manifest and checksum identify it. The local application/test/assets/dependency payload is unchanged. Hosted CI is tracked separately and not inferred from local results. Download report:`docs/verification/p3-delivery-2026-11-30/DOWNLOAD.md`. Unsigned source package; Python3.12/first-setup internet required.

## P2/P3 live activation verified — 2026-11-30

The existing feature checkout now includes P2/P3 (`676470c`) and runs at `http://127.0.0.1:8777`. A final consistent backup and preflight passed; no migration. All **238 original experiments, 12 circuits and 1 workspace** are unchanged. One concurrent new run was observed before the smoke check; the verified live Bell run brought the observed total to240.

Live browser smoke: **1 passed in8.9s**, real 3D click → Python Bell job → saved History reload;00=526,11=498 across1,024shots. All16 installed frontend files match the tested build. Full code regression remains **960 Python /51 browser tests** plus build/security passes. New PID22170 replaces the verified stopped PID51810. GitHub/archive publication follows separately; prior ZIP preserved. Evidence:`docs/verification/p3-delivery-2026-11-30/ACTIVATION.md`.

## P3 recovery verified — 2026-11-30

P3 recovers queued/running experiments across all history using bounded rowid batches in one transaction; History stays limited to 200. Completed/cache bytes and P2 corruption behavior are preserved. Nine new Python tests; independent review approved. Final isolated regression: **960 Python tests in 49.79 s, 51 browser tests in 2.4 min**, TypeScript passed, Vite **3.40 s**, installed dependencies and HTTP probes passed. JUnit has zero failures/errors/skips.

A consistent backup preflight passed with **238 experiments, 12 circuits, 1 workspace**, all preserved, schema v2 unchanged. The user has authorized live integration, GitHub sync and a refreshed download with advance notification. At this checkpoint those delivery actions are next; their results will be recorded separately. Report: `docs/verification/p3-recovery-2026-11-30/REPORT.md`. No science, dependency or schema changes.

## P2 history safety verified locally — 2026-11-30

On `codex/p2-history-safety` from `1c89b4a`, typed storage/API corruption errors, independent summary validation, atomic identity-safe recovery within the existing 200-record window, safe exports and history UI handling are implemented. Review-driven fixes also prevent permanent corruption from holding a cleaned-up worker slot and guard incomplete saved renderer/editor inputs.

Fresh unchanged baseline: **762 Python / 40 browser tests**, TypeScript and Vite passed. Final isolated regression: **951 Python tests in 46.35 s, 51 browser tests in 5.4 min**, TypeScript passed, Vite **10.05 s**. Both complete scripts and actual curl security probes exited 0; final JUnit has zero failures/errors/skips. Added 189 Python and 11 browser regressions. Timings exclude no tests; Vite timing excludes typechecking. Slower final browser/build timings were not investigated as a performance claim.

All 555 original tracked files and metadata for four user database files are unchanged. No dependencies, schema, scientific code or limits changed. P3's newest-200 recovery limit remains. No merge, push, live restart or download refresh. Report: `docs/verification/p2-history-2026-11-30/REPORT.md`. Stop for owner review before P3 or activation. Earlier entries below are historical checkpoints.

## Download refreshed and verified — 2026-11-30

The macOS ZIP `releases/Quantum-Forge-Nexus-Lab-macOS-2026-11-30.zip` packages clean source commit `ca1a969`, already synced to GitHub on `codex/mp0-engineering-hardening`, with the prebuilt interface, laboratory assets and executable launcher. Size: 44,250,164 bytes; 569 payload files. The extracted download passed **762 Python tests in 38.48 s, TypeScript checking, Vite build in 3.49 s and 40 browser tests in 1.8 minutes**. All 16 rebuilt frontend files match the archive. Four saved databases' size/mtime metadata is unchanged.

This remains an unsigned source distribution requiring Python 3.12 and internet for first setup; installed dependencies were reused for verification, so a fresh network installation was not tested. No application code, dependencies, numerical models or schema changed. Report and checksum: `docs/verification/download-2026-11-30/REPORT.md`. Earlier dated entries describe their original checkpoints.

## M-P0 engineering hardening verified — 2026-11-23

Branch `codex/mp0-engineering-hardening`, base `6269596`. Fresh pre-change baseline: **747 Python tests in 38.26 s, 40 browser tests in 2.0 minutes**, TypeScript passed and Vite built in 5.43 s. Final scoped patch: **762 Python tests in 39.97 s, 40 browser tests in 2.4 minutes**, TypeScript passed and Vite built in 3.52 s. Both regression scripts exited 0; dependency checks and actual curl security probes passed. JUnit confirms zero failures/errors/skips. Vite timings exclude TypeScript checking.

Implemented explicit runtime table validation (including Python -O), Python 3.12/locked fresh setup, actionable incomplete-install diagnosis, preserved existing environments/manual fallback, corrected docs and strict pytest/JUnit reporting. Added 15 regression cases. No dependency, schema, physics or frontend source changes. Report: `docs/verification/mp0-2026-11-23/REPORT.md`.

M-P0 scoped corrections are complete; license choice remains blocked on the owner. Remaining confirmed findings: P2 corruption diagnostics can return generic/inconsistent API errors; P3 restart recovery scans only the latest 200 records. No API-created corruption or data loss was demonstrated. These findings, unmeasured coverage, absent vulnerability auditing and unverified hosted zsh/CI availability are explicit limits, not passed checks.

All 323 historical evidence files and metadata for four saved databases are preserved. The running port-8777 service and existing ZIP are unchanged. No merge, push or publication. Stop after M-P0; M-R0 needs owner review/go-ahead. Earlier entries below are dated historical checkpoints.

## Milestone A recovery verified — 2026-11-23

On `codex/v07-a-recovery` from review commit `77edb92`, all four reproduced defects are repaired: nonblocking best-effort progress writes preserve supervision; partial setup failures retain cleanup/persistence ownership; nonfinite request errors return safe 422 responses; reduced qubit caps validate omitted defaults before enqueue. **35 regression cases added; 747 Python tests passed in 32.50 s, 40 browser tests in 2.0 minutes, Vite build in 3.02 s, and 106 focused security tests in 7.22 s. TypeScript checking also passed.** Installed dependency checks and actual curl security probes pass.

The preceding review's P1 blocker is resolved for the reproduced paths. Full report, red/green tests and preservation evidence: `docs/verification/v07-a-recovery-2026-11-22/REPORT.md`. All 279 historical evidence files and metadata for four user databases are unchanged. No dependencies, schemas, scientific algorithms, numerical assumptions or frontend behavior changed. The existing service on 8777 and ZIP were not restarted/refreshed; the patched application ran in isolated verification. No merge or push. Stop for owner review before Milestone B; the earlier review below records the now-repaired findings.

## Milestone A readiness review — 2026-11-22

Review branch `codex/v07-a-readiness`, from M2 head `e420d4c`. Fresh isolated regression passed: **712 Python tests in 31.23 s, 40 browser tests in 1.9 minutes, TypeScript/Vite build in 5.38 s**, installed dependency checks and temporary startup. The focused security suite passed **71 tests in 5.18 s**; actual curl probes confirmed Host/Origin/body-size/concurrency rejection behavior.

**Merge recommendation: hold until the worker-monitor failure is repaired.** Targeted reproductions found four pre-existing reliability defects: a progress-write SQLite error can kill supervision (P1); Pipe setup failure can leave an orphan running row (P2); raw nonfinite validation inputs can cause HTTP 500 instead of 422 (P2); defaults can exceed a reduced qubit cap at admission, before worker validation rejects them (P2). None is a demonstrated M2 regression or authentication bypass. Existing migration/finalization checks pass; no migration data-loss defect was found.

Report, reproducible probes and raw outputs: `docs/verification/v07-a-2026-11-22/REPORT.md`. This milestone changes documentation/evidence only; no fixes, dependencies, scientific assumptions, merge, push or live-service/database changes. All 227 historical evidence files and metadata for four database files were preserved. External 97% coverage and QuTiP comparisons were **not reproduced** here. The review stops at the requested gate; bounded reliability repairs are recommended next, before hygiene or physics expansion.

## Verified download — 2026-11-22

Created `releases/Quantum-Forge-Nexus-Lab-macOS-2026-11-22.zip` (44 MB, unsigned macOS source distribution with prebuilt UI). The extracted package passed **712 Python tests, 40 browser tests, production build and integrity checks**. Python 3.12 and first-setup internet are required; Node is unnecessary for ordinary use. User databases are excluded. Details: `docs/verification/download-2026-11-22/REPORT.md`.

## Approved activation — 2026-11-22

The saved database upgrade and startup are complete. Schema v2 and backup both pass integrity checks; all 233 original experiments, 12 circuits and one workspace are preserved exactly. The lab is running on 127.0.0.1:8777. A new browser-triggered Bell experiment completed and reopened from History (00=526, 11=498; 1,024 shots). Fresh evidence: `docs/verification/activation-2026-11-22/REPORT.md`. Earlier pending-activation statements below describe their dated checkpoints and are now resolved.

## Reverification — 2026-11-16

Current implemented labs passed a fresh complete isolated regression: **712 Python tests, 40 browser tests, production build and dependency checks**. Security curl probes also passed. Source commit `0eff77e` has successful GitHub CI. The user service on port 8777 is stopped; actual database upgrade/startup remains pending owner approval. Full evidence: `docs/verification/run-all-2026-11-16/REPORT.md`. Proposed v0.7 additions are not claimed as implemented.

Updated 2026-11-15. M0 preserved v0.6 in local commits `701f87a` and `0eb18ac`. M1 uses branch `codex/m1-independent-reference` from `0eb18ac`; the user explicitly authorized publication to GitHub. Publication is verified separately after the M1 commit.

## M2 — Local security and storage (2026-11-15)

Branch `codex/m2-security-storage`, based on verified M1 commit `4e893a1`. Added exact same-origin mutation checks, production/test Host separation, backed-up opt-in schema migrations, cached history summaries, bounded saved-circuit retention and race-safe worker finalization outside the coordination lock. Finalization retries preserve results after transient OS/SQLite failures. No scientific model or UI feature changed; browser test API clients now send explicit Origin headers.

- Focused security suite: **71 passed, 1 warning in 4.58 s**.
- Full Python suite in source-matched isolated workspace: **712 passed, 1 warning in 31.04 s**.
- Production TypeScript/Vite build: **passed in 2.90 s**; installed Python/npm dependency checks passed.
- Actual curl probes: invalid Host and production testserver **403**, cross-port Origin **403**, 300,000-byte fixed/chunked bodies **413**, second concurrent job **409**; cancellation persisted.
- Full browser regression: **40 passed in 1.9 minutes**; complete regression script exited **0**. Actual 3D navigation/assets, Bell runs, History, photo hotspots, scientific controls and mobile workflows pass.

Evidence: `docs/verification/codex-m2/`. Initial sandboxed full run had 6 failures (OpenMP shared-memory denial), 699 passes; the same API tests passed with scoped shared-memory permission (16 passed, 6.08 s). Final full regression uses that permission. Initial lifecycle tests exposed a finalization retry defect, now covered by 9 passing worker tests. Failed-run evidence is retained.

Preservation check: all 118 historical evidence files match their original hashes; all three user database files retain their original sizes and modification times (contents were not opened).

The real database remains unmigrated and the live service has not been restarted. M2 code is verified separately from activation on saved user data. Existing databases require explicit owner opt-in and receive a WAL-aware backup before transactional upgrade; see `docs/LOCAL_SECURITY.md`. No dependencies added, paid services enabled, or download archive refreshed. Full multi-user/remote deployment security remains out of scope.

## M1 — Independent circuit references

Added bounded NumPy statevector/density references, 248 component/differential/metamorphic/import tests, fixed-seed reports, and documented statistical methods. Production application execution, API, worker/store logic, frontend, dependencies and user data are unchanged.

- `.venv/bin/python -m pytest -m reference -q`: **248 passed, 393 deselected, 1 warning in 12.37s**, exit 0.
- Explicit amplitude-sign and noise-oracle mutation guards: **2 passed in 0.71s**, exit 0.
- 300 ideal circuits: max phase-aligned amplitude error **1.5463617361248926e-15**; max norm deviation **1.5543122344752192e-15**.
- 30 noisy Aer comparisons: **0 Holm rejections** at family alpha 0.001; minimum adjusted p **0.725540558978316**. Minimum expected count **203.72163049717665**, minimum observed count **213**. Seeds and thresholds were not tuned after outcomes.
- `.venv/bin/python -m pytest -q`: **641 passed, 1 warning in 24.86s**, exit 0. `/usr/bin/time -l` reported **25.38s wall time**, **294,043,648 bytes maximum resident set size** (~280.4 MiB), and 239,289,400 bytes peak memory footprint. These are whole pytest-process measurements including imports, not per-model allocation or aggregate concurrent-worker memory. The full suite remains below the approximately 60-second target on this Mac.

Evidence: `docs/verification/codex-m1-reference/`; methods: `docs/VALIDATION-PLAN.md`. The first instrumented reference run passed all 248 tests in 10.60s, but macOS `/usr/bin/time -l` exited 1 because the sandbox denied its `sysctl kern.clockrate` query. The plain pytest retry above succeeded; the full-suite measurement uses scoped permission. Both records are retained.

M1 changes no API/job/store/UI code, so the build and browser suite were not rerun locally for this milestone. The latest complete application regression remains **M0: 393 Python tests, 40 browser tests, production build and isolated startup passed**, with evidence in `docs/verification/codex-m0-baseline/` and `docs/AUDIT-2026-11.md`. GitHub CI results, if triggered, must be distinguished from these local results.

## Historical v0.6 startup and integrated verification

The following records describe the earlier runnable v0.6 checkpoint; they are retained as historical evidence, not new M1 executions.

## Startup and complete regression

The actual `./start.command` launcher started the user instance at http://127.0.0.1:8777/. `/api/health` reports version 0.6.0 and ready. The in-app browser loaded the 3D Main Lab, selected the quantum computer and executed a Bell experiment through Python. The result was saved in the user's existing SQLite history; previous records were preserved.

`QF_REGRESSION_ARTIFACTS=docs/verification/runnable-2026-11-15 bash scripts/check-regression.sh` completed with exit 0:

- **393 Python tests passed in 16.66 s.**
- **40 browser tests passed in 2.0 minutes.** All existing modules and five new thermal/context/comparison/calibration workflows are included.
- TypeScript/Vite production build passed in 3.18 s.
- Python and npm dependency checks passed; no installation or new dependencies were needed.
- The regression's own temporary backend/database started as 0.6.0 and was cleaned up; it did not replace user history.

Logs: `docs/verification/nexus-runnable-{pytest,playwright,build,health,pip-check,npm-ls,server}.log`. Live health: `nexus-runnable-live-health.json`. The prior approval-review usage failure is resolved for these actions; no restriction was bypassed.

## Visible live experiment

Run `6ebe7a33-8e07-4bba-bf8a-b5138666fd01`: Bell state, 1,024 shots, seed 42, counts 00 = 526 and 11 = 498, Qiskit Aer local CPU. Full returned record: `docs/verification/nexus-runnable-live-bell.json`. Screenshot: `docs/screenshots/nexus-runnable-bell.jpg`.

The browser suite also verifies all five equipment selections, camera navigation, low-graphics mode, real local asset loading/retry, Photonics, connected instrument control sensitivity, faults, readout intervals, conditional amplitude calibration, dephasing, pinned comparisons, persistence and exact seeded thermal-run replay. Updated thermal evidence/screenshots are in `docs/verification/nexus-thermal-workflow.json` and `docs/screenshots/nexus-thermal-laboratory.png`.

## Reopening and downloading

Double-click `start.command` in the project or extracted download. Keep its Terminal window open while using the lab; Ctrl+C stops it. It opens an existing lab on 8777 when one is already running. Stop an older instance first if you intend to run another extracted version.

The macOS ZIP contains source, prebuilt frontend, local assets, executable launcher and handoff documents. It requires Python 3.12 and internet for first-time dependency installation; Node is not needed to use the included build. This is an unsigned source distribution, not a self-contained signed macOS app. The previous verified 0.5 archive is retained separately when refreshing the main download.

## Remaining boundaries

No physical hardware or paid service is connected. Thermal coefficients and two-level dynamics are educational approximations; calibration confidence assumes the declared nuisance settings. See SCIENTIFIC_VALIDATION.md for explicit scientific limits.

M1 independently checks the circuit/reference scope; a whole-phase scientific review of thermal/calibration and other models remains broader work. The prior runnable checkpoint had no hosted GitHub CI result; any new publication result is recorded separately. Nonblocking advisories remain: large lazy Three.js bundle and upstream Three.Clock/Starlette deprecations.
