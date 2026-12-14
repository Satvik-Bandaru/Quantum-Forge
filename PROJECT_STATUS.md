# Project status — grok/dev — 2026-12-14

Base commit: `a44feee` (mp0 engineering checkpoint, Regression CI green on 2026-12-02).

The hardened local laboratory from that checkpoint is intact: circuits, experiments, virtual computer, QUBO, optimization, Rabi, classical photonics, connected instruments, one-photon Mach–Zehnder, three-qubit bit-flip code, SQLite history, and the security/job limits.

Added on this branch only: Operations Lab. Ten classical planning demos with certified optima and optimality gaps. ChainMind and Quantum Cost Intelligence are documented as future JSON clients and are not imported.

Python: `.venv/bin/python -m pytest -q` → 988 passed, 1 warning, 57.35 s.
Frontend: `npm --prefix frontend run build` exited 0.
Browser: Operations Lab shipment-planning run, seed 42, certified cost 32, gaps 0. Mobile page overflow found and corrected (`scrollWidth` 390 at a 390px viewport).

Not in this branch: `codex/dev` Hong–Ou–Mandel work, and expansions 1–7 and 9–14.

No license was selected. No hardware run was performed. No pull request was opened.
