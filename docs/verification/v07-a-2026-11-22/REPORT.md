# Milestone A — Nexus Lab v0.7 baseline and M2 readiness

Date: 2026-11-22 (America/Chicago). Review branch: `codex/v07-a-readiness`. Base: `e420d4c729ce1a69c89aa9ec0941d2c9115f5c46`, the existing `codex/m2-security-storage` head. Application version remains 0.6.0.

**Recommendation: hold unconditional merge approval until the watchdog failure below is repaired and regression-tested.** M2's implemented Host/Origin, migration, caching, retention and terminal-finalization changes pass their existing checks. The newly reproduced failures predate M2; they are remaining application reliability defects, not demonstrated M2 regressions.

## Scope and decision

The last supplied “Quantum Nexus Forge — v0.7 → v1.0” directive explicitly requests Milestone A: reproduce the baseline, assess M2, report blockers, then stop. That bounds this session. The downloaded MASTER_PROMPT_v0.7.md and merged review supply context and later milestone proposals; their entire roadmap is not authorization to implement it now. The review's scheduling estimates and agent assignments do not change this immediate review scope.

Only this report, evidence and status/handoff documentation changed. No production code, regression-test files, equations, seeds, limits, dependencies or schemas changed. No merge, push, deployment, package refresh, live-service restart or real-database access occurred. Review probe scripts under this new evidence directory are reproductions, not fixes or new regression tests.

## A. Findings, ordered by impact

### A-01 / P1 — A progress-write failure kills the sole worker monitor

Source: `backend/jobs.py:131`, exception handling at line 148. A SQLite exception from the progress update is outside the caught exception types. The terminal-finalization retry code does not handle it.

A real temporary SQLite writer lock was held beyond the production 10-second busy timeout. A controlled process object represented lifecycle state; no scientific worker was spawned. Actual output:

```text
real SQLite progress-write failure: {'monitor_alive': False, 'thread_exception': [('OperationalError', 'database is locked')], 'worker_alive': True, 'persisted_status': 'running'}
subsequent start: A simulation is already running. Wait or cancel it before starting another.
```

The dead monitor cannot perform timeout/RSS checks or receive results. Even if cancellation clears a job later, it does not restart the monitor. Repair must preserve or recover supervision when a progress write fails, without relaxing limits or holding the manager lock through OS waits. Add coverage for actual temporary DB contention and subsequent successful jobs. Parent independently reran the reproduction.

### A-02 / P2 — Setup failure before process.start leaves an orphan running record

Source: `backend/jobs.py:64–68`. Job persistence occurs before Pipe/Process construction; the cleanup handler begins only at `process.start()`.

Injecting `OSError('Too many open files')` at Pipe creation produced:

```text
injected pipe creation error: Too many open files
after pipe creation error: {'active': None, 'persisted_statuses': ['running'], 'monitor_alive': True}
```

No process exists for cancellation to finalize. Guard the entire post-insert setup and persist a terminal failure while closing resources already created. The injected resource failure demonstrates the path; it does not claim the Mac actually exhausted file descriptors.

### A-03 / P2 — Nonfinite validation errors become HTTP 500

Route example: `backend/app.py:125`; related saved-circuit/top-level JobRequest validation uses FastAPI's default validation-error serialization. Pydantic rejects the number, but the error response contains the original infinity/NaN value, which JSON serialization rejects.

```text
POST /api/apparatus/inspect body={"cryostat":{"elapsed_s":1e999}} status=500 response=Internal Server Error
raise_server_exceptions=True: ValueError: Out of range float values are not JSON compliant: inf
```

Saved-circuit configuration and a top-level job field reproduce the same problem. Nested `/api/jobs` configuration already returns a sanitized 422; string `"NaN"` also returns 422. Reproduce with raw numeric overflow, not only a string. Future repair should sanitize validation responses consistently and preserve 422 behavior, without exposing invalid values. No DB/lifespan/worker was started by this HTTP reproduction. Parent independently reran it.

### A-04 / P2 — Defaults can exceed a reduced configured cap at admission

Sources: `backend/models.py:51`, `backend/experiments.py:13`. With `QF_MAX_QUBITS=2`, omitted default values produce:

```text
optimization: status=202, configured_cap=2, accepted_nodes=5
worker reconstruction: ValidationError, location=('nodes',), message=Input should be less than or equal to 2
experiment: status=202, configured_cap=2, accepted_qubits=3
worker reconstruction: ValidationError, location=('qubits',), message=Input should be less than or equal to 2
```

The in-memory job stub proves invalid admission; reconstruction with the worker's schema proves rejection before computation. This is not evidence that computation exceeds the cap. Validate defaults at the boundary or choose cap-compatible defaults and test lowered configurations.

The HTTP defects also reproduce using `4e893a1` app.py with identical relevant model sources and the current installed dependencies; this establishes source lineage, not historical dependency behavior. Worker defects are likewise present before M2. Raw outputs and scripts: `http-review/` and `persistence-review/`. A probe exiting 0 means it successfully reproduced the defect, not that the defect is fixed.

## B. M2 changes ready for owner review

- Production rejects testserver; testing requires an explicit non-user-data DB path.
- Mutations require exact scheme/host/effective-port Origin, with explicit opt-in for originless CLI use. Missing/duplicate/invalid Origin checks are covered.
- Both declared and streamed request bodies are capped at 256,000 bytes. Invalid/duplicate Content-Length handling is tested.
- One job, timeout and memory checks pass existing tests; RSS is a polled watchdog, not a hard operating-system allocation cap. A-01 qualifies runtime reliability under storage faults.
- SQLite upgrades are opt-in, versioned and transactional, with a SQLite backup including committed WAL pages. Tests cover legacy fixtures, rollback, future-version rejection and idempotence. No concrete migration data-loss defect was identified in this review.
- Cached history retains the legacy fallback; circuit retention is bounded. Finalization keeps the busy slot through confirmed process exit and successful persistence, with retries for transient terminal cleanup/storage failures.
- The application architecture is one trusted local user. It has no login/authentication boundary between local processes; Host/Origin checks are not multi-user authentication. Remote/accounts/payments remain disabled.

## C. Fresh software verification

Run in `.venv/v07-a-readiness-2026-11-22`, a source-matched isolated copy with its own temporary DB and loopback port. Existing dependencies were reused; no installation performed.

```text
$ QF_REGRESSION_ARTIFACTS=docs/verification/v07-a-current bash scripts/check-regression.sh
712 passed, 1 warning in 31.23s
✓ built in 5.38s
40 passed (1.9m)
exit 0

$ .venv/bin/python -m pytest tests/security -q
71 passed, 1 warning in 5.18s
```

The regression includes installed dependency checks, TypeScript (`tsc -b`), Vite production build, temporary startup/health and all existing browser workflows. The Python suite includes the 248 independent circuit-reference tests and existing analytic/ODE/physicality checks. No new physics test, tolerance or seed was introduced.

Actual curl probes, using an independent temporary production-mode backend:

| Probe | Status |
| --- | ---: |
| Health | 200 |
| Evil Host | 403 |
| Production testserver Host | 403 |
| Cross-port Origin | 403 |
| Fixed 300,000-byte body | 413 |
| Chunked 300,000-byte body | 413 |
| First job | 202 |
| Second concurrent job | 409 |
| Cancellation and persisted History | 200 |

Evidence: `regression/`, `complete-regression.log`, `security.log`, `curl-probes/results.json`. The fresh standard suites all pass; targeted failure probes expose gaps in their current coverage. Upstream Starlette/Three.Clock and bundle-size advisories remain.

Preservation: all 227 historical evidence files retain their hashes; all four database files retain size and modification-time metadata. Database contents were not opened. All 161 copied source/config/document files matched at the end of testing, before the intentional review-doc updates. See `preservation-after.json`.

Final diff inspection confirms that application/test sources are unchanged. `git diff --cached --check` passes for the authored Markdown/probe scripts; its unrestricted run exits 2 for trailing spaces in raw curl verbose headers and the final blank line from npm output. Those raw evidence bytes are intentionally retained rather than reformatted.

## D. Reconciliation of the supplied review

| External item | Current assessment |
| --- | --- |
| 712 Python / 40 browser baseline | Reproduced here with the timings above. |
| 97% backend statement coverage | Not reproduced: coverage/pytest-cov are not installed. No local percentage claimed. |
| QuTiP max difference 5.37e-9 and additional leakage/RB/tool comparisons | External reported evidence only; QuTiP/scqubits and the original reviewer scripts are unavailable in this environment. No reimplementation or installation attempted. |
| M2 unmerged | Still unmerged; this review adds no merge. |
| Pending activation/no refreshed ZIP | Stale: approved activation is recorded in `activation-2026-11-22`; extracted-package verification and download are recorded in `download-2026-11-22`. |
| No project LICENSE | Confirmed. Owner must choose terms; no license added or recommended here. |
| README/validation typos | Confirmed at README:3 and SCIENTIFIC_VALIDATION:35,79. Hygiene work remains. |
| assert table allows SQL interpolation | Assert disappears with python -O, but current queries use fixed table names. Arbitrary internal table values fall into the circuits branch; no API-controlled SQL injection demonstrated. Explicit ValueError is appropriate hardening. |
| Launcher uses generic Python/ranged requirements | Confirmed at start.command:5–6 and README:16–17. Generated START-HERE already documents Python 3.12 plus locked setup; align launcher in hygiene milestone. |
| No frontend typechecking in CI | Overstated: CI invokes `tsc -b && vite build`. Coverage, lint, Bandit, pip-audit and macOS CI gates are separate gaps. |

Physics-label items remain later work, not newly validated physical results:

- **A1:** source allows min(200 MHz, 5% carrier frequency); current defaults are 10 MHz and leakage is already explicitly excluded. Clarify that the high-drive limit does not validate a multilevel transmon. The review's 21% leakage and RWA-error numbers were not rerun.
- **A2:** λ is passed to Qiskit depolarizing channels for named gates including virtual-Z-family gates, SWAP and CCX. Label λ and explain the per-named-gate abstraction before changing behavior.
- **A3:** device Gibbs population/rates directly use the modeled bath temperature, as already documented. A separate effective temperature/floor would be a declared phenomenological model; the external 35 mK claim is not a universal preset justified by this review.
- **A6:** detection probabilities are clipped and normalized before their sum is checked (`research.py:207–228`). Moving the sum check earlier is insufficient if no_click is still defined as the complement. Check raw bounds/clipping and independently computed vacuum plus missed-detection mass before normalization. Existing density physicality tests mitigate but do not establish that this check is independent.

## E. Next milestone and approvals

**Next recommendation:** a bounded Milestone A recovery patch for A-01/A-02 plus consistent invalid-input handling (A-03/A-04), each covered by deterministic regressions. It should preserve existing algorithms, limits and real databases. Acceptance: failure injection does not kill supervision or leave orphan running jobs; numeric overflow produces 422; reduced-cap defaults are rejected or bounded before enqueue; all 712 existing tests plus new cases and all 40 browser tests pass.

After that, proceed to B/M-P0 hygiene, then separately scoped physics-label work. Do not start either in this review session. The later scientific/benchmark/core roadmap remains proposed.

No new approval was needed for this isolated review. Future license selection, additional validation/security packages, forge-core repository access/dependency and sidecar/schema changes need the owner's decisions. No dependencies, license choice, shared core or new DB layout were implicitly authorized here. Nothing was fixed, skipped or weakened to obtain the passing baseline.
