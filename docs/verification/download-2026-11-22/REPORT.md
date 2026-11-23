# Download verification — 2026-11-22

Release: `releases/Quantum-Forge-Nexus-Lab-macOS-2026-11-22.zip` (43,965,920 bytes). Source commit `3fd9e55941c4968c0d1c5e1b9420b6452c36a23d`; 393 payload files including source, prebuilt interface, local photos/models, executable launcher and START-HERE.md. SQLite databases, .env, virtual environments and installed dependencies are excluded.

CRC, SHA-256, inventory, size and permission checks passed. The extracted package ran the full regression using the existing verified dependencies, an isolated temporary database and an ephemeral loopback port:

- 712 Python tests passed in 32.73 s.
- Production build passed in 3.92 s.
- 40 browser tests passed in 1.8 min.
- Dependency checks passed; regression exited 0.
- All 16 rebuilt frontend payload files match the archive byte for byte.

This is an unsigned macOS source distribution, not a self-contained .app. Python 3.12 and internet are needed for first setup. Follow the locked installation in START-HERE.md, then double-click start.command. Node is not needed to use the prebuilt interface. A clean internet dependency installation was not performed during verification; existing installed packages were reused for testing.

The user's running service and saved history were not used by these tests. The archive creates a new local history on first use; stop another running lab before launching this extracted copy because the launcher reuses port 8777.
