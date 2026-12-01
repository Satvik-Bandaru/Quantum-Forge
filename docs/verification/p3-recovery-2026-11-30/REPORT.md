# P3 — All-history restart recovery

Date: 2026-11-30. Branch `codex/p3-restart-recovery`, based on P2 `5b4c9ab`. The user authorized P3 and subsequent integration, restart, GitHub sync and download refresh, with advance notice before critical changes. This report records the verified code milestone; delivery evidence follows separately.

## Change and preservation

Startup recovery now iterates every experiment using descending rowid keyset batches of 128. Each SELECT is fully materialized and closed before that batch is updated. One `BEGIN IMMEDIATE` transaction spans all batches; late corruption or a late SQL failure rolls back every earlier update. Only exact `queued` and `running` statuses become `interrupted`. P2 document/cache/identity validation remains in force. Completed and other inactive document/cache bytes stay unchanged. `history()` still returns the newest 200 records.

Memory use is bounded by rows per batch, not an absolute byte cap. Startup time and transaction duration grow with total history size; this is not a performance benchmark. All-record validation may expose old corruption previously outside the window; it fails closed without deletion or repair. No schema, dependency, scientific equations, numerical tolerances, UI source, compute caps or security policies changed.

## Tests actually run

The preceding P2 full baseline was 951 Python / 51 browser passes; it is recorded in the separate P2 evidence directory. A fresh focused unchanged baseline here passed **116 tests in 3.02 s**. New/updated recovery tests reproduced **9 failures / 87 passes in 0.35 s** before the production change. The final focused storage/lifecycle selection passed **125 tests in 3.10 s**.

Nine new Python cases cover older/middle/newer unfinished jobs with 201/513/1025 records, exact inactive/cache preservation, old malformed documents/caches/identities, late trigger-induced rollback, sparse/negative/zero/int64-extreme rowids and idempotence. The existing P2 window test was deliberately updated to require recovery of the oldest active row while retaining its History order/limit and inactive raw-byte assertions. No scientific test was weakened or removed.

Independent review found no blocker. Its separate command `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/security/test_restart_recovery.py tests/security/test_record_integrity.py` exited 0: **96 passed in 0.46 s**. This is a reviewer-provided captured summary, not a separate raw log.

Final full regression in `.venv/p3-validation`, with its own temporary server and database:

```sh
QF_REGRESSION_ARTIFACTS="$EVIDENCE/final" bash scripts/check-regression.sh
.venv/bin/python scripts/probe-local-security.py --output "$EVIDENCE/curl-probes"
```

`EVIDENCE` is this dated directory. The first command invokes strict pytest/JUnit, dependency checks, TypeScript/Vite and the complete browser suite. Both commands exited 0.

- **960 Python tests passed in 49.79 s**; JUnit: zero failures/errors/skips.
- **51 browser tests passed in 2.4 min**.
- TypeScript passed; Vite built in **3.40 s** (Vite timing excludes typechecking).
- Installed dependency checks passed. Existing deprecation/chunk-size warnings remain.
- Curl: health200; invalid Host/testserver/cross-port Origin403; fixed/chunked oversized bodies413; first job202, second409, cancellation/history200.
- Real isolated Bell run `02056b41-313d-4432-aaff-779fea57b333`: 1,024 shots, 00=526 and 11=498; reopened through History. Classical simulation only.

Raw evidence: `baseline-focused.log`, `recovery-red.log`, `recovery-green.log`, `final-complete.log`, `final/pytest.xml`, `final/playwright.log`, `curl-complete.log`, `curl-probes/results.json`, `isolated-bell-run.json`.

## Backup preflight and source identity

A WAL-aware online backup was created at `data/backup-before-p3-20261130-preflight.sqlite3`. The new Store was run against a disposable clone, never against the original during preflight. Schema v2 and SQLite integrity passed. All **238 experiments, 12 saved circuits and 1 workspace** were preserved exactly; no queued/running rows existed in that snapshot. See `activation-preflight.json`.

Before activation, all 555 original tracked-file hashes and metadata for the four pre-existing saved database files remained unchanged. The preflight backup is an additional file. `source-manifest.json` and `verification-preservation.json` confirm that all 175 copied source/test inputs matched both worktree and verification copy after the suite. Historical evidence was not overwritten. Status documentation was updated afterward without application-code changes.

## Remaining delivery and limitations

The tested code is ready for the authorized live update. Before changing the original checkout, stop only the verified idle lab process, retain a final consistent backup, fast-forward the feature checkout, install the verified build and restart without migration flags. Verify existing records and the new process before a smoke experiment. Publication must use a normal feature-branch push; retain previous downloads and create a uniquely named archive.

No new scientific accuracy, hardware calibration, coverage percentage or dependency vulnerability audit is claimed. Saved-circuit/workspace corruption handling and a corruption-repair tool remain outside this milestone. Old corrupt records require explicit diagnosis; recovery does not silently repair them.
