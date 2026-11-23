# Next session — M2 local-security/storage checkpoint

Repository: `/Users/satvikbandaru/Documents/AI and Database Projects/quantum-forge-lab`.
Branch: `codex/m2-security-storage`, based on M1 `4e893a1`. Read AGENTS.md and docs/codex/MASTER_PROMPT.md first. M0 snapshot remains `701f87a`; no history was rewritten.

## Implemented scope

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
