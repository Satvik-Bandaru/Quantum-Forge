# Full application verification — 2026-11-16

Source commit: 0eff77e22a7047a258728bd7002c26f0c895acac. No application source changes.

Executed `bash scripts/check-regression.sh` in a source-matched isolated copy with temporary database and loopback port; exit 0.

- Python: 712 passed, 1 warning in 32.68 seconds.
- TypeScript/Vite build passed in 3.06 seconds.
- Browser: 40 passed (see regression/playwright.log for timing).
- Python/npm dependency checks passed.
- Actual curl Host/Origin/body/concurrency/cancellation probes passed; see http-probes/results.json.
- GitHub CI for the source commit completed successfully: https://github.com/Satvik-Bandaru/Quantum-Forge/actions/runs/43794912017

Browser coverage includes Main Lab equipment and camera navigation, local assets and photo hotspots, Bell execution/persistence, virtual computer, general algorithms, connected thermal/control protocols, physical dynamics, classical photonics, single-photon optics, repetition-code correction, optimization and mobile layouts.

The existing service at 127.0.0.1:8777 was stopped when checked (connection refused). Starting M2 with the real saved database requires the separately requested owner approval for its backed-up schema upgrade. No real database was migrated or service started on that port. Temporary regression service shut down normally.

The v0.7 roadmap is not fully implemented. In particular, two-photon HOM interference, nuisance-aware inference and a materials workspace are not covered as implemented features. Current calibration is explicitly conditional on declared nuisance settings. Passing tests is bounded software/numerical evidence, not physical hardware validation.

Historical verification artifacts were preserved by running browser outputs in the isolated copy. Source hashes were rechecked after the run. Nonblocking upstream deprecation and bundle-size warnings remain.
