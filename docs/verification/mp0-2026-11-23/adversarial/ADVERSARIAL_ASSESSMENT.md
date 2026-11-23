# M-P0 adversarial storage and recovery audit — 2026-11-23

Reviewed source baseline: `6269596` (including the four repaired issues in `3629148`). This audit did not change production files, tests, schemas, dependencies, or historical evidence. All SQLite mutations were to newly generated temporary databases. No application data or service on port 8777 was used. The main M-P0 verification report owns the fresh full-suite and browser results.

## Commands and measured evidence

```text
$ .venv/bin/python docs/verification/mp0-2026-11-23/adversarial/probe_storage.py
```

The complete observations and the existing Starlette/httpx deprecation warning are in `probe_storage.log`. This is an observation script, not a passing acceptance test for the current error behavior. It executes the real Store and TestClient routes, creates no computation workers, and removes only its generated temporary directory on exit.

```text
$ .venv/bin/python -m pytest -q tests/security/test_http.py tests/security/test_storage.py tests/security/test_validation_recovery.py tests/security/test_jobs.py tests/test_http_boundaries.py
109 passed, 1 warning in 8.99s
```

Complete output: `focused-existing-tests.log`. The warning is `StarletteDeprecationWarning: Using httpx with starlette.testclient is deprecated; install httpx2 instead.` No dependency change was attempted. The additional scientific/API tests mapped below were inspected rather than separately rerun by this auditor; their execution belongs to the parent agent's full regression.

## Confirmed conditional limitations

### P2 — Corrupt persisted documents lack a controlled read/export error contract

Affected source at the reviewed baseline: `backend/store.py:45-48`, `backend/store.py:68-77`, `backend/app.py:154-168`, and `backend/app.py:176-237`.

Reproduction: start an app on a fresh temporary DB, use parameterized SQLite to insert one controlled damaged record, then call history, individual detail, and JSON/CSV export. A malformed JSON document yields plain-text HTTP 500 for all four reads. A malformed cached summary yields HTTP 500 for history while valid individual detail and exports still work. A document containing only an `id` is returned as HTTP 200 by detail and JSON export, but its CSV export raises a server error. A nonobject `[]` document is returned as HTTP 404 by detail despite a present database row, and the history endpoint returns an object containing only `summary: null`. An incomplete circuit result returns HTTP 200 for detail/JSON but fails CSV export.

This is a confirmed diagnostics/response-shape gap after direct corruption, not evidence that valid API requests can create corruption. In every probe, the stored rows remained unchanged. The health endpoint remained available. Malformed JSON, nonobject documents, and missing status cause startup refusal (`JSONDecodeError`, `TypeError`, or `KeyError` respectively); refusal is a safe fail-closed outcome. The weakness is the unclassified exception and inadequate diagnostic contract, not the refusal itself.

Minimal corrective direction, if selected for a follow-up: introduce a typed stored-record error for malformed JSON and invalid top-level shape; translate it to a structured server-error response identifying the affected record without exposing its contents. Validate the fields required by each export branch before building CSV, and preserve raw JSON export where that is useful for recovery. Keep legacy-document compatibility, cached history performance, and refusal of unsafe startup. Do not silently skip, delete, rewrite, or fabricate corrupt records; do not map every unrelated exception to corruption. Define this contract before adding fixtures and regression assertions.

Verification status: reproduced with disposable fixtures; no correction made by this audit.

### P3 — Restart recovery is limited to the latest 200 experiment rows

Affected source at the reviewed baseline: `backend/store.py:23-25` and `backend/store.py:68-72`.

Reproduction: generate an oldest `running` record followed by 200 completed records, then reopen Store. The oldest record remains `running`, because startup reuses the user-facing history query with `LIMIT 200`. The fixture does not represent an ordinary uninterrupted single-worker session; it tests recovery of an older stale state that may already exist. No data loss or concurrent-worker bypass was observed.

Recommended follow-up: separate restart recovery iteration from the display-history limit, using a bounded iteration over all relevant rows and preserving the display limit of 200. Establish a safe malformed-row policy before widening startup inspection. Regression fixture: more than 200 rows with old queued/running records must become interrupted while completed records and results remain unchanged.

Verification status: reproduced; no correction made by this audit.

### Controlled SQLite failures fail closed

Duplicate experiment insert raises `IntegrityError`; missing update raises `KeyError`; non-finite insert/update raises `ValueError`. All leave the original rows unchanged. Temporarily renaming the experiment table inside a disposable DB makes submission return HTTP 500 before a worker exists. The monitor stays alive. Restoring that same generated table makes history return HTTP 200 with an empty list. This is an unavailable-storage failure, not a worker leak or permission bypass. Clearer storage-unavailable diagnostics could be added with the corruption-error contract, without retrying or mutating data automatically.

## Coverage map for the ten requested adversarial categories

| Requested category | Existing coverage inspected | Audit evidence and bounded gap |
| --- | --- | --- |
| 1. Invalid JSON and malformed API requests | `tests/security/test_validation_recovery.py::test_malformed_json_keeps_useful_422`, validation-details tests; `tests/test_http_boundaries.py` | Included in the 109-test focused run. Invalid JSON stays a useful JSON 422; body-limit edge cases run. |
| 2. Negative and non-finite numeric inputs | `test_nonfinite_request_returns_json_safe_422`; model rejection matrices in `tests/test_physics.py`, `tests/test_photonics.py`, `tests/test_connected.py`, `tests/test_thermal.py`; apparatus revision validation in `tests/test_connected_api.py` | Non-finite HTTP matrices included in the focused run. Negative-domain/model cases are mapped for full regression. Non-finite Store insert/update also observed to roll back. |
| 3. Unauthorized and oversized requests | `tests/security/test_http.py`: untrusted hosts, exact origins, duplicate origins, explicit CLI override, 300 KB fixed/chunked bodies; `tests/test_http_boundaries.py` | Included in focused run. These are trusted-local deployment boundaries, not an account authentication system. |
| 4. Invalid experiment identifiers | `tests/test_api.py::test_api_validates_input_and_circuit_save_load` checks missing ID | New disposable probe checks missing, SQL-looking, 4096-character, and encoded NUL IDs through detail/cancel/export: all 404; original rows unchanged. No UUID-only validation was assumed, preserving legacy IDs. |
| 5. Concurrent experiment submissions | `tests/test_api.py::test_single_job_limit_and_cancel_are_persisted`; `tests/security/test_jobs.py::test_cancel_during_watchdog_termination_does_not_block_or_release_slot` | Real-worker API test maps to full regression; controlled lifecycle contention is included in focused run. Additional simultaneous HTTP arrival stress was not run. |
| 6. Interrupted or failed workers | `tests/test_api.py`: timeout, memory termination, unexpected exit, process lookup race, queued-result exit race; `tests/security/test_storage.py::test_v1_upgrade_and_interrupted_run_refresh_summary`; security lifecycle tests | Focused tests cover restart and controlled setup/cleanup failures. Existing real-worker tests map to full regression. New >200-row fixture exposes the limited recovery range above. |
| 7. Incorrect SQLite operations | Storage migration backup/rollback/idempotence, future-schema refusal, duplicate circuit retention rollback; real SQLite lock contention in `tests/security/test_jobs.py` | Included in focused run. New probes add duplicate experiment write, missing update, non-finite writes, and unavailable table; no retained partial rows or worker leak observed. Parent owns the optimized-Python table-name validation correction. |
| 8. Corrupt/incomplete experiment records | Existing `test_summary_updates_without_parsing_result_for_history` deliberately corrupts the large document to prove cached reads avoid parsing | New fixture probes document, summary, top-level shape, missing status, and incomplete result. The API diagnostics gap above remains. Existing cache-only sentinel behavior must be preserved in any fix. |
| 9. Identical-seed repeatability | `tests/test_science.py` circuit sampling, QAOA/annealing, repeated effective seeds; `tests/test_qubo.py::test_seed_reproduces_sampling_and_search_without_comparing_timings`; physical, photonics, research and connected sampling tests; `tests/test_thermal_connected_api.py::test_thermal_network_run_persists_and_replays_exact_samples` | Existing tests compare actual seeded samples/search evidence and exclude timings where appropriate. Inspected, not separately rerun by this auditor; the parent full regression provides execution evidence. No cross-version/platform bitwise reproducibility claim. |
| 10. Recovery after controlled failure | Security jobs tests cover transient finalization failures, cleanup exceptions, lock contention, partial setup and successful next jobs; `tests/test_thermal_connected_api.py` verifies numerical failures are reported before save | Lifecycle cases included in focused run. Unavailable disposable SQLite table recovers after restoring the fixture. Persistent storage corruption deliberately remains a fail-closed condition; no destructive recovery behavior is proposed. |

No new security exploit, numerical regression, or unresolved recurrence of the four previously repaired issues was established by this bounded audit. This statement is limited to the inspected paths and measured probes, not a guarantee over every possible failure.

## M-P0 scope decision

Corruption diagnostics and recovery beyond 200 records remain explicit limitations for this milestone. No API-created corruption was found. Changing recovery of damaged historic records requires a deliberate policy that preserves legacy data and avoids silent omission, automatic repair, or schema changes. The parent agent is handling the separately approved table-name runtime guard and optimized-Python regression tests. No production data-recovery changes or tests asserting the faulty HTTP 500 behavior as desirable were added.
