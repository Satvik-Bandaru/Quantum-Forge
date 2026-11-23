# Next session — M-P0 complete, owner review gate

Repository: `/Users/satvikbandaru/Documents/AI and Database Projects/quantum-forge-lab`.
Branch: `codex/mp0-engineering-hardening`, from verified recovery commit `6269596`. Read AGENTS.md and `docs/verification/mp0-2026-11-23/REPORT.md` first. The latest named milestone was M-P0 only; do not start M-R0 automatically.

## Current checkpoint — 2026-11-23

Implemented table ValueError validation active under Python -O; Python 3.12/locked fresh setup; incomplete-install detection with explicit repair; reuse of existing environments and prebuilt UI; preserved manual ranged fallback; doc count/spacing/historical-label corrections; strict pytest config/markers and JUnit reporting through the existing CI script. START-HERE is generated in scripts/package-macos.py; no root source file exists. License selection remains an owner decision.

Baseline: 747 Python tests (38.26 s), 40 browser tests (2.0 minutes), TypeScript passed, Vite 5.43 s. Final: **762 Python tests (39.97 s), 40 browser tests (2.4 minutes), TypeScript passed, Vite 3.52 s**. Both complete regressions and curl security probes passed. JUnit reports zero errors/failures/skips. Fifteen added tests have retained red/green evidence. Vite timings exclude typechecking. No new dependencies, schema, numerical models, tolerances or frontend source changes.

## Remaining findings and next decisions

- P2 confirmed: corrupt/incomplete experiment documents or cached summaries can cause generic/inconsistent API errors. Disposable fixtures show no rewrite or API admission path that created the corruption. Define typed errors and minimal legacy-compatible validation before changing recovery policy; preserve raw records and cached history.
- P3 confirmed: startup recovery reuses the 200-row display window and can miss older running/queued records. Separate recovery iteration after agreeing on malformed-record handling; preserve completed results and display limits.
- Dependency vulnerabilities and coverage percentage are unassessed. No new audit/coverage tools were installed. The launcher tests use existing zsh; hosted Ubuntu availability and remote CI for this branch are not verified. A genuine fresh network install was not run; tests simulate pip/npm while using actual zsh/venvs/metadata inspection.
- No license has been selected. Additional dependencies, tools, schema changes, shared-core access and license text require owner decisions.

M-P0 is complete for scoped corrections, with the license item explicitly blocked and the above limitations recorded. M-R0 label/limit work can use this verified baseline only after owner review and go-ahead; resolve history robustness before calling v0.7 fully hardened. Do not change quantum physics engines in this milestone.

No merge, push, deployment, live-service restart or ZIP refresh occurred. All 323 historical evidence files and metadata for four saved databases were preserved; database contents were not opened. The current running process and existing ZIP do not include this patch. Prior approved database migration/activation remain completed; do not repeat migration or ask for its already-granted approval. Later sections are historical checkpoints.

## Historical M2 implementation scope

Exact same-origin mutation checks; production excludes testserver; explicit originless CLI opt-in. SQLite ordered migrations with owner opt-in, WAL-aware backups and rollback; history summary cache with legacy fallback; saved-circuit cap (default 1,000, minimum 100). Worker joins/termination occur outside the lock; cancellation races and transient finalization failures preserve slot ownership/results and retry safely.

No scientific equations, tolerances, dependency versions or application UI changed. Tests' direct API clients were updated for explicit test mode or Origin headers. Application version remains 0.6.0.

## Verification

71 focused security tests passed in 4.58 s. Full suite: 712 passed in 31.04 s. Build passed in 2.90 s. Curl probes: evil/testserver hosts and cross-port Origin 403; fixed/chunked 300 KB 413; second concurrent job 409; cancellation persisted. All 40 browser tests passed in 1.9 minutes and the regression script exited 0. BUILD_STATUS.md records the evidence. Logs include the initial sandbox OpenMP failures and successful permission-scoped rerun; no failing evidence was overwritten.

The browser regression uses a source-matched scratch copy under ignored `.venv/codex-m2-validation` with an independent temporary database/port, preserving historical screenshot/JSON files. Evidence is in `docs/verification/codex-m2/`. The user's live service was not restarted and real databases were not opened or migrated for verification.

## Activation completed — 2026-11-22

The user explicitly approved the actual database upgrade and startup. The backed-up migration ran on November 16; startup/browser verification completed November 22. Schema is v2; backup is `data/backup-20261116T065553833712Z-c12114ad.sqlite3`. All original records remain identical. Counts after the smoke run: 236 experiments, 12 saved circuits, 1 workspace. Do not repeat the migration or request its approval again.

Started `start.command` in Terminal; health and 3D readiness passed. Bell run `e4e37cce-b6fc-43c4-ac64-52fc1db02de6` completed (1,024 shots, seed 42, 00=526, 11=498) and reopened from History after reload. Evidence: `docs/verification/activation-2026-11-22/`. The service was left running; verify health before assuming it is still up. Normal subsequent startup requires no migration environment variable.

No application code/dependencies changed. Full regression remains the November 16 run (712 Python/40 browser tests); this activation added live preservation/startup/Bell/History checks.

The user requested a downloadable build after activation. The verified archive is now `releases/Quantum-Forge-Nexus-Lab-macOS-2026-11-22.zip`; its extracted copy passed 712 Python tests and 40 browser tests. See docs/verification/download-2026-11-22/REPORT.md. This is an unsigned source distribution requiring Python 3.12 and first-install internet. No merge to main, deployment, payments or hardware connection occurred. GitHub publication, if performed, is on this feature branch; verify the remote SHA rather than assuming it is present. Stop after M2 and await user review before M3 readability/refactoring or later scientific milestones. Do not access other repositories or Quantum Forge Downloads.
