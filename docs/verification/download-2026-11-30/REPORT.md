# Download verification — 2026-11-30

Archive: `releases/Quantum-Forge-Nexus-Lab-macOS-2026-11-30.zip` (44,250,164 bytes). Source: clean commit `ca1a969134cd0aa7f9e4bb5919b7fa5c30daa0a2`, published on `codex/mp0-engineering-hardening`. These verification documents were recorded after packaging; they do not change the application in the archive.

SHA-256: `2165d8029c1a23767fa0a5f2fdadc75f3c6c9f12f2d38347b75a576c8c5fdba4`.

The existing packaging script included 569 payload files: source, prebuilt interface, local photographs/textured models, executable `start.command`, locked requirements and generated `START-HERE.md`. It excluded user SQLite databases, virtual environments, installed dependencies, environment files and Git metadata. ZIP CRC, manifest inventory, individual hashes/sizes and Unix permissions passed. The adjacent `.zip.sha256` matches the archive.

## Extracted-package regression

The archive was extracted under `.venv/download-check-2026-11-30/Quantum-Forge-Nexus-Lab`. Verification reused the repository's installed Python and npm dependencies. It used the existing regression script, a temporary database and an ephemeral loopback port; it did not use or restart the user's port-8777 instance.

```text
$ QF_PYTHON=<existing-venv>/bin/python QF_REGRESSION_ARTIFACTS=<release-evidence> bash scripts/check-regression.sh
No broken requirements found.
762 passed, 1 warning in 38.48s
✓ built in 3.49s
40 passed (1.8m)
exit 0
```

The build includes TypeScript checking; 3.49 s is Vite's duration only. JUnit independently reports 762 tests, zero failures/errors/skips. Browser checks include the real 3D assets, equipment raycast/navigation, simulated experiments, Bell run/history, photonics, connected instruments and responsive layouts. All 16 rebuilt frontend payload files match the ZIP byte for byte. Size/mtime metadata for all four saved databases is unchanged. Full command output and compact verification metadata are retained alongside this report.

## Startup and limits

Extract the entire ZIP, install Python 3.12 if needed, and double-click `start.command`. Internet is needed for the first Python dependency installation; Node is unnecessary for ordinary use because the frontend is prebuilt. Leave the Terminal window open while using the lab. An already running lab on port 8777 is reused by the launcher; stop that instance when intending to launch the extracted version.

This is an unsigned source ZIP, not a standalone signed macOS application. A genuine fresh network dependency installation was not tested. Existing scientific approximations and documented M-P0 limitations remain; this packaging task changes no application code, numerical behavior, dependency or database schema. The downloadable ZIP is a local artifact, not a GitHub Release upload.
