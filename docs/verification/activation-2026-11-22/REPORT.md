# Approved activation completed — 2026-11-22

The user explicitly approved backup, database upgrade and startup. The migration ran on November 16; this session finished startup and browser verification after the service had stopped.

- Current schema version: 2. Current database and original backup integrity: ok.
- Backup: `data/backup-20261116T065553833712Z-c12114ad.sqlite3`.
- All 233 original experiment documents, 12 saved circuits and 1 workspace match the backup exactly. Current experiment count is 236, including later runs.
- Started the existing `start.command` in Terminal. The service is ready at http://127.0.0.1:8777/ with existing limits; no migration bypass variable is needed for subsequent launches.
- Main Lab displayed Python simulator connected and 3D environment ready, with low graphics enabled.
- Clicked Quantum computer → Run Bell experiment. Run `e4e37cce-b6fc-43c4-ac64-52fc1db02de6` completed with Qiskit Aer local CPU, 1,024 shots, seed 42: 00=526, 11=498, 01=10=0. Ideal endpoint probabilities are 0.5 each. These are simulation results, not hardware measurements.
- Reloaded the browser and reopened the same run from History. Counts persisted unchanged. Screenshot: `bell-history.jpg`; full returned record: `bell-run.json`.

No application code or dependencies changed during activation. The full 712-Python/40-browser regression was previously executed on November 16; it was not repeated for this runtime-only activation. Fresh checks here cover schema, integrity, preservation, startup, 3D readiness, actual Bell execution and History reload.

Keep the launcher's Terminal window open. Ctrl+C stops the service; double-click `start.command` to reopen later. Running is not automatic background development.
