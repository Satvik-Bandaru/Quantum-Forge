# P2 experiment-history safety implementation plan

> For agentic workers: use the test-driven-development and subagent-driven-development workflows; keep file ownership separate and review the integrated patch.

**Goal:** Implement the P2 milestone approved by the user's “do it” after the read-only engineering review, without expanding the recovery window or changing science.

**Architecture:** Keep SQLite schema v2 and the existing document/cache layout. Centralize small storage-envelope validators and typed errors; use operation-specific result/export validation at the API boundary. Make the existing startup batch atomic on one connection. Surface readable errors in the existing frontend.

**Tech stack:** Existing Python/FastAPI/SQLite and React/TypeScript/Playwright only.

**Spec:** The approved review's six-point P2 proposal: typed corruption errors; appropriate JSON/field/identity validation; independent cached-summary validation; safe CSV validation; atomic identity-safe recovery within 200 records; visible initial/refresh errors. No repair, deletion, cache backfill, schema changes or numerical changes.

## Constraints and decisions

- Work only on `codex/p2-history-safety` in the isolated worktree based on `1c89b4a`.
- Preserve original checkout, real databases, historical evidence and live port 8777. Use disposable verification copies/databases; no dependencies, network installs, merge, push, ZIP refresh or activation.
- P3 is explicitly excluded: both history and startup recovery retain `ORDER BY rowid DESC LIMIT 200`.
- Error contract: HTTP 500, string `detail`, stable `error_code: corrupt_record`, `record_id`, `field` (`document`/`summary`). No stored contents or raw exception text in API errors. Missing rows alone return 404.
- `backend/record_validation.py` owns `CorruptRecordError(record_id, field='document', reason='invalid_structure')` (attributes `record_id`, `field`, `reason`) and `decode_record(raw, record_id, field='document')` / `validate_record(document, record_id, field='document')`.
- Storage envelopes require matching nonempty string id and status. Unknown status strings/extra fields and absent optional legacy fields are retained. When present, config/result/summary must have appropriate object/null shapes; reject nonfinite JSON numbers. Do not apply current request-model defaults or validation to historic configs.
- Cached history remains independent of a non-NULL cache's underlying document. A NULL cache is projected in memory, never backfilled by a read. Invalid cache returns an explicit error; no placeholder or silent omission.
- Startup validates the selected batch before committing any updates; one connection/transaction encompasses all recovery writes. Validate database/document identity and active-row summary generation; preserve nonactive raw document/cache bytes. Typed failures roll back all updates. Update only exact `queued`/`running` rows and use their database key.
- API result/export validation checks structures consumed by existing readers/serializers, preserving optional legacy metadata and unknown extension fields. Failed/running records with no result remain readable; unavailable fields are not invented.
- Frontend keeps readable error messages and handles absent optional legacy display values safely; opening an unsupported/incomplete saved configuration must show an error instead of corrupting current controls.

## Review focus

1. Mismatched embedded ID cannot alter a different completed record.
2. Malformed record late in the startup batch or injected SQL failure cannot leave earlier updates committed.
3. A valid summary must remain readable without parsing its corrupted underlying document.
4. Missing optional legacy metadata must not become fabricated results or crash History.
5. Partial result arrays/solver rows/CSV metadata must produce controlled errors without raw-record changes.

## Tasks

### 1. Storage envelope and recovery safety

Files: `backend/store.py`, new `backend/record_validation.py`, new `tests/security/test_record_integrity.py`.

- [x] Add failing fixtures for invalid JSON/scalar/array/nonfinite values, missing/wrong id/status, mismatched DB ID, malformed cache, NULL-cache fallback and byte-preserving failures.
- [x] Add failing startup identity/partial-write/write-failure fixtures plus legacy/unknown-field preservation. Pin the unchanged 200-row boundary.
- [x] Run the focused tests and retain red output before production changes.
- [x] Implement the shared contract, narrow error wrapping and atomic startup transaction. Keep cache independence and migration behavior unchanged.
- [x] Run focused storage/migration/lifecycle tests; retain green output.

### 2. API result and export boundaries

Files: `backend/app.py`, new `backend/history_validation.py`, new `tests/security/test_history_errors.py`.

- [x] Add failing HTTP list/detail/job/export cases for corrupt documents/caches, incomplete result families and genuine missing IDs. Check safe JSON errors, health availability and raw-row preservation.
- [x] Add complete/legacy/no-result compatibility cases, including valid cached-history independence and configuration preservation.
- [x] Run red tests before changing API behavior.
- [x] Add the typed exception handler, explicit missing-row detection and operation-specific result/CSV validation. Do not catch unrelated application exceptions indiscriminately.
- [x] Run new API tests and existing API suites.

### 3. History error presentation

Files: `frontend/src/App.tsx`, `frontend/src/api.ts` only if necessary, new `frontend/tests/history-errors.spec.ts`.

- [x] Add browser regressions for initial-load and refresh errors, preserved visible last-good history, open-run errors, and nullable legacy display metadata.
- [x] Prove failures against the unchanged frontend using an isolated server/copy.
- [x] Implement minimal existing-view handling, without redesign or changing numerical controls.
- [x] Type-check/build and run focused browser tests in the disposable verification copy.

### 4. Integration, review and handoff

- [x] Fresh baseline: existing full regression in a separate unchanged source copy. Historical review already passed 762 Python tests; distinguish each measured run.
- [x] Independent patch review; resolve important findings with regression tests.
- [x] Final full Python/TypeScript/build/browser regression and HTTP probes in a source-matched disposable copy; no source changes during it.
- [x] Confirm original-checkout hashes and real-database metadata unchanged; record actual commands/results under a new verification directory.
- [x] Update all four status documents and AGENTS test counts only from measured evidence.
- [x] One logical milestone commit after checks. Leave worktree available for review; stop before P3 and scientific-label/check changes.

## Final reviewed decisions

Review extended the same P2 failure handling to permanent corrupt-record worker finalization and existing Overview/Challenges/thermal editor consumers. No recovery-window expansion occurred. CSV for an absent result returns 409 `result_unavailable`; parseable incomplete result JSON remains exportable. View validation is separate from CSV shape requirements. Final complete regression: 951 Python / 51 browser passes, TypeScript/build and HTTP probes pass. Status docs updated after application-source freeze. Evidence and limitations: `docs/verification/p2-history-2026-11-30/REPORT.md`. One local milestone commit follows; no activation/publication.
