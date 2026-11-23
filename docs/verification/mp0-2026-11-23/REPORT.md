# M-P0 engineering reliability and quality hardening

Date: 2026-11-23 (America/Chicago). Branch: `codex/mp0-engineering-hardening`. Baseline: `62695964005bd2c2c3266e6468390a21a775ddc6`, the locally committed, verified recovery checkpoint from the preceding authorized work. Version remains 0.6.0.

**Verdict: the scoped M-P0 corrections are complete and locally verified; license selection remains explicitly blocked on the owner.** Two additional history-resilience findings remain documented below. This is readiness for owner review, not a claim that every failure mode is solved or that the application is ready for remote deployment.

## 1. Baseline and M2 status

The working tree was clean before this milestone. The selected baseline includes M2 security/storage and the four authorized recovery fixes. `git merge-base --is-ancestor codex/m2-security-storage HEAD` succeeded; `git rev-list --left-right --count main...codex/m2-security-storage` returned `0 7`. No merge was needed or performed. The user's M-P0 continuation follows the verified recovery checkpoint; development did not switch to unreviewed main or another repository.

Before implementation, the full baseline ran in `.venv/mp0-baseline-2026-11-23`, using 163 matching source/config/document files, installed dependencies, a separate frontend build and temporary SQLite/server:

```text
$ QF_REGRESSION_ARTIFACTS=docs/verification/baseline bash scripts/check-regression.sh
747 passed, 1 warning in 38.26s
✓ built in 5.43s
40 passed (2.0m)
exit 0
```

TypeScript checking passed before Vite; 5.43 s measures Vite only. The earlier 712 count is the M2 checkpoint, and 393 is the earlier v0.6/M0 checkpoint. Neither is presented as the current test count. Raw output: `baseline-complete.log` and `baseline/`.

## 2. Files and behavior changed

- `backend/store.py`: reject invalid table selectors with controlled `ValueError` before opening a write transaction. This remains active with Python optimization. SQL uses fixed table names; the previous defect was not a demonstrated API-controlled SQL injection.
- `start.command`: fresh setup selects `python3.12` and `requirements.lock.txt`; missing prerequisites produce actionable errors. A metadata preflight catches missing declared packages after an interrupted installation. Existing environments are reused; there is no automatic fallback, deletion, recreation or repair. A prebuilt frontend continues to bypass npm.
- `scripts/package-macos.py`: update the generated `START-HERE.md` text to match the launcher, explicit ranged fallback and repair instructions. There is no root START-HERE source file; no existing ZIP was regenerated.
- `scripts/check-regression.sh`: enable `--strict-config --strict-markers` and JUnit output using installed pytest. Existing GitHub Actions artifact collection already includes that directory. No dependency or workflow runner was added.
- `tests/security/test_table_validation.py`: seven new cases, including a fresh `python -O` subprocess. Assert invalid calls raise the intended error and leave both tables unchanged, while valid inserts remain usable.
- `tests/test_launcher.py`: eight new cases executing the actual zsh script in disposable folders. Genuine virtual environments and metadata inspection are used; pip/npm operations are shims and launch.py is a sentinel. Covers fresh/default setup, missing prerequisites, existing environment/prebuilt UI, interrupted install/explicit repair and frontend failure.
- README, SCIENTIFIC_VALIDATION, BUILD_STATUS, NEXT_SESSION, DEVELOPMENT_BACKLOG and the factual test inventory in AGENTS: correct current counts, historical labels, spacing and setup guidance. `docs/DECISIONS.md` records the factual guidance update and scope choices. Add the implementation plan and dated verification evidence.

No scientific equations, models, solver behavior, seeds, numerical tolerances, request caps, Host/Origin rules, worker limits, dependencies, database schemas or frontend source changed.

## 3. Defects fixed and regression evidence

| Severity | Confirmed problem | Evidence | Fix status |
| --- | --- | --- | --- |
| P2 | `assert` disappears under `python -O`, letting invalid internal table selectors take the circuits branch; normal mode raises the wrong exception type. | `table-red.log`: 7 failures, including optimized subprocess. | Explicit ValueError; all new cases and existing storage cases pass. |
| P2 | Failed pip setup leaves an executable virtual environment; subsequent launcher use skipped installation and attempted launch with missing packages. | `install-red.log`: failed/incomplete setup cases fail before the patch. | Preflight refuses launch/build until the user explicitly repairs missing packages. |
| P3 | Fresh automatic setup used generic Python and ranged requirements instead of the tested path. | Launcher regression records the interpreter/install commands; missing preferred prerequisites previously fell back. | Python 3.12 + lock by default; manual fallback documented. |
| P3 | README current counts/spacing were stale; scientific ledger confused historical checkpoints with latest results. | Source inspection and independently reproduced baseline/final counts. | Corrected and dated; original verification artifacts unchanged. |
| P3 | Draft fallback instructions could recreate an existing environment. | Independent review checked Python's venv behavior. | Corrected before final regression: creation only when `.venv` is absent. |

Actual red/green outputs:

```text
$ .venv/bin/python -m pytest tests/security/test_table_validation.py -q
7 failed in 0.13s                         # before the table fix

$ .venv/bin/python -m pytest tests/security/test_table_validation.py tests/security/test_storage.py -q
18 passed in 0.24s                       # after the fix

$ .venv/bin/python -m pytest tests/test_launcher.py -q
5 failed, 3 passed in 1.83s               # before launcher changes
8 passed in 1.46s                        # after launcher changes
```

The intentionally failing pre-fix logs are retained. No test was deleted, skipped or weakened to produce green results. The 15 new cases account for the increase from 747 to 762. Independent patch review found no production-code blocker; its fallback documentation correction was applied.

## 4. Final verification

Run in `.venv/mp0-final-2026-11-23`, a separate source-matched copy with 166 files and no copied user databases:

```text
$ QF_REGRESSION_ARTIFACTS=docs/verification/final bash scripts/check-regression.sh
No broken requirements found.
762 passed, 1 warning in 39.97s
✓ built in 3.52s
40 passed (2.4m)
exit 0
```

The script ran the full pytest collection with strict configuration/markers and `--junitxml`, then `tsc -b && vite build`, isolated startup/health and Playwright. **3.52 s is the Vite duration, not combined TypeScript/build time.** Installed environment: Python 3.12.8, Node 24.21.0. JUnit independently reports 762 tests, zero failures/errors/skips (`junit-check.json`, `final/pytest.xml`). No coverage measurement was performed, so no coverage delta or 97% claim is made.

`zsh -n start.command`, `bash -n scripts/check-regression.sh`, package-script Python AST parsing and authored diff checks passed. Existing Starlette/httpx deprecation, Three.Clock deprecation, color-variable warning and large Three.js bundle advisory remain.

The actual browser-triggered Bell run `617ed67c-cb3c-4c9a-ba3a-9d0186076390` returned 1,024 Qiskit Aer shots: **00=526, 11=498**, and reopened from History after reload. It belongs to the temporary verification database, not the user's history. The complete returned record is retained in `bell-run.json`. Other browser tests execute equipment interactions, numerical control changes, optical/QUBO/research workflows, replay, exports and mobile layouts. This is simulation execution evidence, not hardware calibration.

Actual production-mode curl probes also passed:

```text
$ .venv/bin/python scripts/probe-local-security.py --output docs/verification/mp0-2026-11-23/curl-probes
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

Full outputs are in `final-complete.log`, `final/`, `curl-probes/results.json` and adjacent response/header files. No packages were downloaded for verification; scoped permissions were used for local shared memory, loopback servers and browser execution.

Preservation checks: **323 historical evidence files unchanged; all four saved database files' size/mtime metadata unchanged; all 166 copied files matched after testing**, before final status-document updates. Database contents were not opened. See both manifests and `preservation-before.json`/`preservation-after.json`.

## 5. Reliability and adversarial testing

The ten requested categories are mapped to exact tests and probes in `adversarial/ADVERSARIAL_ASSESSMENT.md`. Existing malformed/nonfinite, Host/Origin/body, concurrency, real/controlled worker, rollback, fixed-seed replay and recovery tests ran in the full final suite. The auditor separately ran 109 existing focused cases successfully (8.99 s, one existing warning).

New disposable probes cover missing, SQL-looking, long and encoded-NUL identifiers (404 without changes); duplicate/missing/nonfinite SQLite operations (rollback); unavailable storage (no spawned worker or monitor death); malformed documents/summaries and incomplete records; and restart recovery beyond the display window. Those last two expose remaining limitations, not passing recovery behavior:

| Severity/status | Affected code and evidence | Recommended follow-up |
| --- | --- | --- |
| **P2 confirmed, unresolved:** corruption error-contract gap | `backend/store.py` reads and startup; `backend/app.py` detail/export. Controlled malformed JSON produces generic API 500; some incomplete shapes return 200 then fail CSV, or are misreported as 404. Startup rejects malformed records without changing their bytes. `adversarial/probe_storage.log`. No API path creating this corruption was found. | Define a typed storage-error response and minimal legacy-compatible structural validation. Preserve raw records and fail closed; no silent deletion, omission, reconstruction or fabricated result. |
| **P3 confirmed, unresolved:** restart scan covers only newest 200 rows | `Store.__init__` reuses `history(full=True)`. A generated oldest running record followed by 200 completed records remains running after reopen. No data loss/concurrent worker bypass observed. | Separate recovery iteration from the display limit, after defining malformed-record handling; test older queued/running rows and preservation of completed records. |

These are recorded rather than expanding M-P0 into an undefined damaged-history recovery policy. No real history was used as disposable data or repaired automatically.

## 6. Separate quality assessment

Detailed source evidence and baseline CI evaluation: `CI_ASSESSMENT.md`.

| Area | Verified boundary and remaining limitation |
| --- | --- |
| Numerical correctness | Full reference/analytic/ODE/physicality tests pass; no equations changed. Bounded numerical agreement does not establish hardware accuracy. |
| Scientific reproducibility | Existing fixed-seed and saved-run replay tests pass; no cross-version/platform bitwise guarantee or new QuTiP result. |
| Backend reliability | Lifecycle recovery tests and actual workers pass; watchdog remains polled and storage-corruption diagnostics remain P2. |
| Frontend integration | Strict application TypeScript, Vite and 40 real browser workflows pass; Safari/Firefox and hosted macOS are not tested here. |
| Database safety | Transaction/backup/rollback/retention and optimized table-guard tests pass; corruption and old-row recovery limits above remain. |
| Security boundaries | Actual Host/Origin/body/concurrency checks pass for a single trusted local user. No multi-user authentication claim. Dependency-vulnerability status is unassessed. |
| Installation reproducibility | Default setup uses the tested interpreter/lock and preserves existing environments. Tests simulate package/build operations; a genuine fresh network install was not run. Metadata preflight checks distribution presence only, not integrity or full compatibility. |
| Maintainability | Current docs and historical labels corrected; bounded changes avoid scientific/UI refactoring. Dense frontend files remain separate future work. |
| Test completeness | 762 Python/40 browser tests pass; strict marker/config and JUnit evidence now use existing tools. Coverage percentage is unmeasured; exhaustive failures and concurrency schedules are not covered. |

Existing CI already runs strict application typechecking through its build, full pytest and browser checks. M-P0 adds strict pytest configuration/marker enforcement and machine-readable results through the script CI already calls. No new CI workflow, packages or hosted run was added. `pip check`/`npm ls` are compatibility checks, not vulnerability scans. Recommend separately authorized coverage/security tooling, numerical-report retention and a macOS verification job. zsh is now required for launcher tests (already required by the macOS launcher); hosted Ubuntu availability and this branch's remote CI remain unverified.

## 7. Pending decisions, diff and milestone gate

- **License:** no root LICENSE or package license field exists; none was selected or added. Owner choice remains required.
- **Optional tools:** coverage, pytest-cov, pip-audit, Bandit, Ruff, mypy, QuTiP and Stim are absent (`optional-tools.json`). No installs, vulnerability scan or coverage measurement were run. These are proposed approvals, not hidden task success claims.
- **Operations:** the existing service on port 8777 and downloadable ZIP are unchanged. No user-data access, activation, schema change, merge, push, deployment or publication occurred.
- **Git:** changes remain on the M-P0 feature branch from `6269596`; production changes are the runtime table guard and launcher setup checks, plus existing regression/reporting and generated package guidance. New tests, documentation and dated evidence account for the remaining diff. Commit follows successful required verification only. Final diff: 77 files changed, 4682 insertions(+), 37 deletions(-). Most files are retained baseline/final/probe evidence. Authored code/docs whitespace checks pass; the unrestricted check reports original whitespace in raw logs only (`whitespace-check.json`), which is preserved rather than reformatted.

**M-R0 recommendation:** proceed only after owner review of M-P0 and an explicit next-milestone instruction. Bounded label/limit work can use this verified baseline, but the P2/P3 history findings and unassessed dependency vulnerabilities must remain visible. Resolve history robustness before claiming a fully hardened v0.7 release. Do not start new physics engines, licensing decisions, shared-core work or remote services automatically.
