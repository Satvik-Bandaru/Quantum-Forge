# P2 — Experiment-history safety verification

Date: 2026-11-30. Scope: the first P2 milestone approved after the read-only engineering review. Branch: `codex/p2-history-safety`, based on `1c89b4a67627cb8765e836daa2f60ff42f0c513d`.

**Implemented and locally verified. Not merged, pushed, activated, or packaged.** The original checkout remains on `codex/mp0-engineering-hardening`; its live service was not restarted. P3 is a separate, unimplemented milestone.

## Behavior delivered

1. Storage validates JSON objects, matching database/document IDs, required identity/status and the known optional display metadata. Invalid JSON, nonfinite values, malformed structures and unencodable text raise a typed `CorruptRecordError`.
2. Non-NULL cached summaries are validated independently of the underlying document. NULL caches are projected only in memory. Reads never repair, delete, backfill or silently omit records. Compatible optional/unknown legacy fields are retained.
3. API failures use controlled JSON: HTTP 500, `error_code: corrupt_record`, string `detail`, `record_id` and `field`. Missing records alone produce 404. Stored contents are not disclosed in diagnostics.
4. Result-detail validation checks what existing lab views consume. CSV has separate requirements so unavailable visualization fields do not unnecessarily block usable numeric exports. Parseable incomplete results can still be exported as JSON without defaults or reconstruction. CSV for records with no result returns HTTP 409 / `result_unavailable` rather than invented circuit evidence. Identity/envelope fields cannot be overwritten by nested result extensions; Unicode download filenames use an ASCII fallback and RFC 5987 encoding.
5. Startup recovery validates its selected batch and commits updates in one SQLite transaction, addressed by the real row key. Completed results remain unchanged. A late invalid row or injected SQL failure rolls back all recovery writes. **Both history and recovery retain the newest-200 limit; P3 is intentionally unchanged.**
6. History shows load/refresh/open errors, retains last-good rows with a stale notice, and safely displays missing legacy values. Invalid saved editor configurations preserve the current draft. Overview avoids incomplete totals and Challenges guards unavailable inputs.
7. After a worker is confirmed stopped and cleaned up, permanent corrupt-record persistence errors release the worker slot while preserving the row. Transient SQLite/cleanup failures retain their retry behavior. The UI stops polling a specifically unreadable job, labels its status unknown, and lets the server enforce concurrency on a subsequent submission.

No schema, dependency, scientific equation, numerical tolerance, simulation cap, Host/Origin policy or worker limit changed. Saved-circuit/workspace corruption handling is outside this experiment-history milestone.

## Fresh baseline and final regression

Both runs used existing installed dependencies and disposable source copies under the original repository's ignored `.venv/` directory. Each script started its own ephemeral server and database. No tests used port 8777 or the owner's database. The frontend was built only in those copies.

| Check | Fresh unchanged baseline | Final P2 source |
| --- | --- | --- |
| Python / strict pytest | 762 passed, 1 warning, 46.41 s | **951 passed, 1 warning, 46.35 s** |
| TypeScript | Passed | Passed |
| Vite production build | 3.58 s | **10.05 s** |
| Browser suite | 40 passed, 2.3 min | **51 passed, 5.4 min** |
| Installed dependency consistency | Passed | Passed |
| Complete script exit | 0 | 0 |

Final JUnit: 951 tests, **0 failures, 0 errors, 0 skips**. This adds 189 Python and 11 browser regression cases without removing or weakening earlier tests. Build timings exclude TypeScript. The final browser/build run was slower than the baseline; this milestone makes no performance improvement claim and did not investigate the cause.

Commands, with `EVIDENCE` denoting this new dated directory:

```sh
# Working directory: .venv/p2-baseline-check, unchanged base source
QF_REGRESSION_ARTIFACTS="$EVIDENCE/baseline" bash scripts/check-regression.sh
# Working directory: .venv/p2-final-check, final source-matched copy
QF_REGRESSION_ARTIFACTS="$EVIDENCE/final" bash scripts/check-regression.sh
.venv/bin/python scripts/probe-local-security.py --output "$EVIDENCE/curl-probes"
```

Direct outputs: [baseline-complete.log](baseline-complete.log), [final-complete.log](final-complete.log), [final/pytest.xml](final/pytest.xml), [final/build.log](final/build.log), [final/playwright.log](final/playwright.log). The test script itself supplies the precise Python/build/browser commands. Both complete scripts and the curl command exited 0.

The final browser suite exercised all established labs, actual canvas equipment interactions/local assets, controls that change computed results, history reload/export and mobile layouts. A real Python-backed Bell run `99c94da6-1cdf-40b3-8fd6-d49fcf1aa68f` completed with 1,024 shots: **00=526, 11=498**. Its record is [bell-run.json](bell-run.json), and its browser screenshot is [main-lab-bell-result.png](main-lab-bell-result.png). This is a local classical simulation, not physical hardware evidence.

## Focused failures and independent review

The retained red logs demonstrate the previously failing behavior. Initial storage red: 62 failed / 3 passed; summary checks: 9 failed / 69 passed; API red: 38 failed / 7 passed. Review-driven export cases: 10 failed / 51 deselected, then 61 API cases passed. Permanent-corruption/display-metadata red: 10 failed / 1 passed; the final focused storage/lifecycle selection passed 123 tests. Frontend follow-ups progressed from reproduced initial/refresh/legacy failures to 11 passing focused browser tests.

Independent review requested changes and identified presentation, export, UI-consumer and worker-slot failures. All reported blockers received scoped fixes and regression cases before the final full run. The presentation test command summaries are retained separately in [REVIEW.md](REVIEW.md); they are a captured transcript, not full raw logs. An early exploratory Challenges browser test used an incorrect navigation locator; `frontend-legacy-consumers-red-verified.log` is the corrected red run demonstrating the actual crash. Earlier failed evidence is retained rather than overwritten.

## HTTP boundary probes

[curl-probes/results.json](curl-probes/results.json) and [curl-probes-complete.log](curl-probes-complete.log) report `passed: true`:

- Health: 200; invalid Host, production `testserver` Host and cross-port Origin: 403.
- 300,000-byte fixed-length and chunked bodies: 413.
- First job: 202; simultaneous second job: 409; cancellation: 200.
- History: 200 with the cancellation persisted. Probe server was stopped after its checks.

## Preservation and reproducibility

[preservation-before.json](preservation-before.json) and [preservation-after.json](preservation-after.json) cover all **555 original tracked files**, the original HEAD and size/mtime metadata for **four saved database files**: unchanged. Database contents were not opened for this milestone. All historical evidence in the original checkout is included in that tracked-file comparison.

[final-source-manifest.json](final-source-manifest.json) records 174 copied files. After testing, the worktree still matched every entry. The copy's only changed tracked input was `docs/main-lab-verification-bell.json`, which the existing browser test intentionally writes as output; its new contents were preserved under this dated evidence directory. The initial broad hash check detected that generated artifact. [final-source-after-tests.json](final-source-after-tests.json) explicitly records it; application code, tests and dependency manifests remained identical. Status docs were updated only after verification, with no further application edits.

## Limitations and next gate

- P3 remains reproducible by design: older queued/running records beyond the newest 200 are not recovered. The normal History display limit is unchanged. Next milestone requires separate approval and tests for older incomplete jobs and completed-result preservation.
- Corrupt startup batches fail closed and roll back; this patch supplies no repair tool or automatic record reconstruction. An unreadable active job can lose its unsavable terminal result; the raw stored row remains intact and the failure is logged. A UI unknown status is not a claim that hardware or a worker completed successfully.
- Optional legacy evidence remains available where the consuming view supports it; structurally incomplete render inputs produce controlled errors. JSON evidence export is available when the envelope itself is valid. This is not a proof that every possible malformed future schema is supported.
- Numerical models and all 248 independent circuit-reference tests are unchanged and included in the full suite. No new scientific/hardware accuracy, coverage percentage, vulnerability audit or external-simulator comparison is claimed.
- Existing warnings remain: deprecated httpx TestClient integration, large frontend chunks and Three.Clock deprecation. No dependency changes were authorized or made.
- This is a local feature-branch commit only. The live service, original checkout, GitHub branch and downloadable ZIP have not received P2. Stop here before P3, activation, push or further science work.
