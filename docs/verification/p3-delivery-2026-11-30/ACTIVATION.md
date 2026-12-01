# P2/P3 live activation — 2026-11-30

The user authorized integration, restart, GitHub synchronization and a refreshed download, asking for notice before critical changes. Notice was sent before the live stop/update. Verified code commit: `676470c` (P3), including P2 `5b4c9ab`. The existing feature checkout was fast-forwarded without a merge commit; no main-branch changes or force operations.

## Activation evidence

- Confirmed old listener PID51810, `launch.py`, correct repository cwd, no running/queued recent experiment and no compute child. Sent SIGTERM only to that process and confirmed exit.
- Created final WAL-aware backup `data/backup-before-p3-20261130-activation.sqlite3`; SHA-256 `f1b0b865bbe30fbc5af83f7817fcc00991741e5bb23cfa660548e878f306b29d`. The earlier backup-copy preflight passed. No migration was needed or enabled.
- Installed all 16 frontend files from the exact verified build; saved the old build under ignored `.venv/p3-private-preflight/dist-before-activation`.
- Started the normal `start.command` in Terminal. New listener PID22170 runs `launch.py` from the intended checkout; health is ready and the migration flag is absent. Source commit and build hashes distinguish this activation from the prior service even though the app version remains0.6.0.
- All **238 pre-existing experiments, 12 circuits and 1 workspace** were preserved exactly, including raw stored documents and caches. The first strict whole-table comparison noticed an additional completed connected experiment since the backup, not a changed/deleted existing row. Its origin was not established by this agent. The diagnostic is retained.
- Live Playwright Bell test passed **1 test in8.9s**. It clicked the actual 3D equipment, submitted a Python job, checked results, reloaded History and reopened the run. Run `b26d53f8-5a0f-466a-b9b4-2ed3f2f6d8f6`: 1,024 shots,00=526 and11=498. After this smoke test,240 experiments existed; all original rows still matched the backup.

The first live test command used an overanchored grep pattern and matched zero tests; `live-smoke.log` preserves that selection error. Corrected command and output are in `live-smoke-verified.log`:

```sh
PLAYWRIGHT_BASE_URL=http://127.0.0.1:8777 npm --prefix frontend run test:ui -- tests/main-lab-interactions.spec.ts -g 'Bell experiment executes'
```

It ran from a separate `.venv/p3-live-smoke` copy so historical screenshot/JSON evidence in the original checkout was not overwritten. The new record and screenshot are `live-bell-run.json` and `live-bell-result.png` here. This is classical simulation, not physical hardware.

## Delivery status at this checkpoint

The lab is running at http://127.0.0.1:8777 with verified P2/P3. Code regression:960 Python /51 browser passes; TypeScript/Vite and HTTP probes passed (separate P3 report). GitHub publication and the new archive are the next authorized actions. The previous November30 ZIP is retained; its full hash and size are in `post-smoke-preservation.json`. No new dependency, schema, science or external service was added.
