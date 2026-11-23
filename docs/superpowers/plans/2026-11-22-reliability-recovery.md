# Milestone A reliability recovery implementation plan

> For agentic workers: use the debugging and test-driven-development workflow task by task. Parent coordinates disjoint changes and a fresh final review.

**Goal:** Repair the four reproducible defects approved by the owner's “do it,” preserving scientific behavior and saved data.

**Architecture:** Retain the current FastAPI, spawned-worker and SQLite architecture. Keep progress persistence from disrupting supervision, cover partial worker setup with recoverable finalization, sanitize validation errors, and enforce configured caps on defaults.

**Tech stack:** Existing Python 3.12, FastAPI/Pydantic, SQLite, pytest and Playwright dependencies only.

**Spec:** `docs/verification/v07-a-2026-11-22/REPORT.md`, findings A-01 through A-04 and acceptance criteria in section E.

## Constraints

- Branch from reviewed commit `77edb92`; no merge or push.
- No dependencies, schema changes, algorithm changes or weakened resource limits.
- Never restart port 8777, open user databases or overwrite historical evidence.
- Use temporary databases and preserve source-matched regression isolation.
- Stop after this bounded repair milestone; later hygiene/physics work remains separate.

## Review focus

- A persistent SQLite writer lock must not suppress timeout/RSS supervision.
- A failed setup plus failed terminal write must retain a recoverable record and close partial resources.
- Late progress/finalization must never overwrite a terminal result or another job.
- Raw infinities, NaN and nested validation errors must serialize as safe 422 responses.
- Reduced caps must reject invalid omitted defaults before enqueue, while explicit valid inputs remain usable.

## Task 1 — Worker lifecycle (A-01/A-02)

Files: `backend/jobs.py`, `backend/store.py` only if required for bounded progress writes; `tests/security/test_jobs.py` or a focused new worker regression file.

- [x] Add failing tests using real temporary SQLite contention and controlled process boundaries. Assert the monitor survives, timeout/memory checks remain active, results persist after recovery and subsequent jobs work.
- [x] Add Pipe creation, Process construction/start failure tests. Assert failed status, closed resources and recoverable final persistence; no orphan running records.
- [x] Run targeted tests against the reviewed implementation and retain the failures.
- [x] Implement minimal lifecycle changes. Treat progress as best-effort metadata; maintain terminal persistence retries and active-slot identity. OS cleanup stays outside the coordination lock.
- [x] Run new tests and existing worker/security tests; retain actual outputs.

Interface: `JobManager.start/finish/cancel/close` retain existing public behavior. Store updates retain atomic document/summary writes.

## Task 2 — Validation boundary (A-03/A-04)

Files: `backend/app.py`, `backend/models.py`, `backend/experiments.py`; new `tests/security/test_validation_recovery.py`.

- [x] Add raw-body overflow/NaN/Infinity cases on apparatus, saved-circuit and top-level job validation, and assert 422 with JSON-safe details. Keep normal invalid-input and same-origin behavior covered.
- [x] Add isolated reduced-cap tests (`QF_MAX_QUBITS=2`) showing omitted optimization/experiment defaults are rejected before enqueue; explicit valid configurations remain accepted.
- [x] Run before fixes and retain expected failures.
- [x] Add safe shared validation-error handling and targeted default validation without changing physics, fixed default values or unrelated schemas.
- [x] Run validation/security tests and retain outputs.

Interface: existing routes and response envelopes remain; invalid configurations consistently return 422 rather than 500 or enqueueing an invalid job.

## Task 3 — Integrated verification and handoff

- [x] Fresh review of both patches against the approved scope, fault recovery and regression quality.
- [x] Run full regression in a source-matched scratch copy (pytest, installed dependencies, typecheck/build, isolated startup, all browser tests), then actual curl security probes.
- [x] Verify historical hashes and user-database size/mtime metadata unchanged; inspect full source diff and working-tree status.
- [x] Update BUILD_STATUS.md, NEXT_SESSION.md, DEVELOPMENT_BACKLOG.md and SCIENTIFIC_VALIDATION.md with measured outcomes and limitations. Add dated repair evidence without changing review evidence.
- [x] Make a local logical repair commit, report exact results and remaining limits, then stop.

Execution record: completed 2026-11-23. See `docs/verification/v07-a-recovery-2026-11-22/REPORT.md` for actual red/green outputs, full regression, preserved data/evidence and operational limits. Work remains on the local feature branch.
