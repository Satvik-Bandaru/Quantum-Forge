# Milestone A recovery — four reliability repairs

Work began 2026-11-22 and was finalized 2026-11-23 (America/Chicago); evidence retains its start-date directory. Branch: `codex/v07-a-recovery`, based on review commit `77edb92`. Application version remains 0.6.0.

**Outcome:** A-01 through A-04 are repaired and regression-tested. The previous worker-supervision blocker is resolved for the reproduced failure paths. This branch is ready for owner review; nothing was merged or pushed. This is a bounded reliability milestone, not a declaration of v1.0 or hardware accuracy.

## A. Implemented work

The owner authorized the four repairs after the Milestone A review. Implementation follows `docs/superpowers/plans/2026-11-22-reliability-recovery.md`.

| Finding | Repair | Regression evidence |
| --- | --- | --- |
| A-01: progress SQLite failure kills supervision | `Store.update_progress` uses an immediate SQLite busy timeout and atomic document/summary update. Failed progress metadata is logged and skipped; terminal persistence retains its retry behavior. RSS is checked even with queued progress messages. | Real temporary SQLite writer locks; monitor survival, queued result retention, timeout/RSS termination and a subsequent successful job. |
| A-02: setup failure leaves an orphan running row | Job ownership is established immediately after insert. Pipe/Process construction and start failures enter the existing finalization path outside the coordination lock. Partial resources close, closed processes are not queried again, and terminal persistence retries retain the original error and busy slot. | Pipe, Process construction, start and partially-started failure injection combined with terminal-write failure; resource closure, eventual failed status and a subsequent successful job. A real unstarted SpawnProcess checks closed-handle semantics. |
| A-03: invalid nonfinite inputs return 500 | A shared safe response handles FastAPI request errors and nested job-config validation. It retains location/message/type and excludes original inputs and exception context. | Raw `1e999`, `-1e999`, `NaN`, `Infinity`, `-Infinity` produce JSON-safe 422 responses; malformed JSON, model errors and Origin precedence remain covered. |
| A-04: defaults exceed reduced qubit cap | Targeted default validation on optimization `nodes` and experiment `qubits`. Default values and configured caps are unchanged. | Fresh interpreter with `QF_MAX_QUBITS=2`: omitted invalid defaults return 422 before enqueue; explicit valid configurations return 202 and survive worker-schema reconstruction. |

Production files: `backend/jobs.py`, `backend/store.py`, `backend/app.py`, `backend/models.py`, `backend/experiments.py`. Tests: extended `tests/security/test_jobs.py` and new `tests/security/test_validation_recovery.py` — **35 added cases**. Existing assertions were preserved; the controlled process fixture now models unstarted process state and resource closure.

No dependencies, schema changes, scientific algorithms, numerical tolerances, seeds, frontend changes or new facilities. Host/Origin rules, request-size caps, single-worker admission and configured timeout/memory values are unchanged.

## B. Scientific preservation

All existing science tests, including the 248 independent circuit-reference cases, ran in the full suite. Equations, assumptions, reference tolerances and seeds are unchanged; no new physical model or reference accuracy claim is introduced.

The browser suite executed Bell run `f6ee99af-6070-4a91-aa7b-a7bfaf899a67` through the isolated Python backend and reopened it from History after reload: **1,024 shots; 00=526, 11=498; Qiskit Aer/local CPU**. This is an actual temporary simulation run, not a hardware measurement or a change to the user's saved database. See `regression/playwright.log`.

External 97% coverage and QuTiP comparison figures remain unverified here; those optional tools were not installed. No new coverage percentage, physical uncertainty or hardware-calibration result is claimed.

## C. Software verification

Failing regressions were recorded before production edits:

```text
worker-red.log:       7 failed, 9 deselected in 13.50s
validation-red.log:  21 failed, 7 passed, 1 warning in 1.60s
```

The seven pre-existing passing validation cases cover behavior already correct before the patch. Initial failures are intentional defect reproductions, not remaining failures. Logs are retained unchanged.

After repair:

```text
$ .venv/bin/python -m pytest tests/security/test_jobs.py -q
16 passed in 2.39s

$ .venv/bin/python -m pytest tests/security/test_validation_recovery.py tests/security/test_http.py tests/test_http_boundaries.py -q
82 passed, 1 warning in 4.94s

$ .venv/bin/python -m pytest tests/security -q
106 passed, 1 warning in 7.22s

$ QF_REGRESSION_ARTIFACTS=docs/verification/recovery-current bash scripts/check-regression.sh
747 passed, 1 warning in 32.50s
✓ built in 3.02s
40 passed (2.0m)
exit 0
```

The full regression ran in `.venv/v07-a-recovery-2026-11-22`, with 163 source/config/document files matching the working tree, installed dependencies reused, its own frontend build and a temporary database/server. The temporary service reported ready; the script stopped it on completion. Dependency checks, TypeScript (`tsc -b`), Vite and all browser workflows passed. No tests were skipped or weakened to obtain this result.

An independent reviewer found no actionable issue in the combined patch and separately ran 55 worker/storage/validation tests successfully. Parent verification is recorded in `complete-regression.log`, `regression/` and `security.log`.

Actual HTTP probes used a separate temporary production-mode backend:

```text
$ .venv/bin/python scripts/probe-local-security.py --output docs/verification/v07-a-recovery-2026-11-22/curl-probes
passed: true
health: 200
evil-host: 403
testserver-host: 403
cross-port-origin: 403
fixed-300kb: 413
chunked-300kb: 413
first-job: 202
second-job: 409
cancel-first: 200
history: 200
exit 0
```

Commands, response bodies and verbose headers are in `curl-probes/results.json` and its adjacent files. Tests required scoped local shared-memory, loopback and browser permissions; no packages were downloaded or external services contacted.

Preservation checks confirmed **279 historical evidence files unchanged**, all **four database files' size/mtime metadata unchanged**, and all **163 copied files matched after testing** before intentional status/plan documentation updates. No real database contents were opened. See `preservation-before.json`, `preservation-after.json` and `source-manifest.json`.

Authored code/doc diff checks pass. Raw curl headers and npm stdout retain their original trailing whitespace/blank line; an unrestricted Git whitespace check reports those evidence bytes. They were not reformatted. Existing Starlette/httpx and Three.Clock deprecations and the large Three.js bundle advisory remain.

## D. Operational limitations

- Progress is best-effort metadata: contention can skip an intermediate message. Final results/errors remain retained for persistence retry.
- Permanent database failure keeps a terminal job's slot occupied while retrying. Successful persistence requires storage recovery; the patch does not bypass SQLite failures or discard the result.
- Timeout/RSS supervision is polled, not an operating-system hard resource guarantee. The contention tests verify the reproduced lock failure and queued-message cases; they do not establish resilience to arbitrary kernel or filesystem stalls.
- No restart of the existing service on port 8777, live migration, package refresh, merge, push or deployment occurred. The running process and existing ZIP were not activated with this patch. Verification used the patched source in isolated temporary services.

## E. Next milestone

The four requested repairs are complete. Stop here for owner review. The next proposed milestone is B: engineering hygiene (documentation, explicit table validation, Python 3.12/locked setup and CI-gap assessment). License selection and additional dependencies still require separate owner decisions. Physics-label changes, shared-core/schema work, cloud services and facility expansion remain outside this repair.
