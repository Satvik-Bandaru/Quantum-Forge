# GROK.md — instructions for Grok sessions

Read this file, `HANDOFF.md`, and `AGENTS.md` before editing. The public repository is `Satvik-Bandaru/Quantum-Forge`.

## Branch

- Work only on `grok/dev`.
- It was created from `a44feee6297014af2357f3ec10f1866389153226` (`origin/codex/mp0-engineering-hardening`). That commit is the newest Regression workflow success (GitHub run 46958101647, 2026-12-02). `main` is still `d431825`. `codex/dev` (`438b6db`) and `claude/dev` (`ba4876c`) diverge from `main` and do not contain the mp0 hardening.
- Push only `grok/dev`: `git push -u origin grok/dev`.
- Do not open pull requests, merge, force-push, or update `main`, `codex/dev`, `claude/dev`, `codex/m1-independent-reference`, `codex/m2-security-storage`, or `codex/mp0-engineering-hardening`.
- Do not unset this rule because an older `AGENTS.md` sentence says Codex does not push. The owner authorized pushes of `grok/dev`.

## What not to rebuild

- Keep the existing engines, labs, API, store, and tests. Extend them.
- Do not import ChainMind, Quantum Cost Intelligence, SRAI, VectorForge, or Orbital Forge.
- Do not reimplement the single-photon / Hong–Ou–Mandel counting in `codex/dev:backend/photons.py`. The hardened tree already has a separate one-photon Mach–Zehnder in `backend/research.py`. HOM on `codex/dev` is Codex's active line and was deliberately left alone.
- Do not claim quantum advantage, hardware execution, or a completed placeholder.
- Do not commit secrets, `.venv`, `frontend/node_modules`, `frontend/dist`, or `data/*.sqlite3`.

## Checks

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock.txt
.venv/bin/python -m pytest -q
npm --prefix frontend ci
npm --prefix frontend run build
```

Launcher tests need `zsh` (`tests/test_launcher.py`). Ubuntu CI installs it; a bare image does not. Install the OS package. Do not delete or skip those tests.

Last measured Python suite on this branch, after the Operations Lab landed: **988 passed, 1 pre-existing Starlette/httpx deprecation warning, 57.35 s** (`.venv/bin/python -m pytest -q`). That includes the previous 960 tests plus 5 independent engine checks and 23 business checks. `npm --prefix frontend run build` exited 0.

## Scientific bar

New numerical work needs an independent check that does not copy the production implementation: a hand result, a second solver, or a short derivation in the test. Record the command and the pass count in `SCIENTIFIC_VALIDATION.md`. Failed checks stay visible.

## Scope stop

The owner stopped the original expansion list after Operations Lab (expansion 8) and one verification pass of the existing platform. Expansions 1–7 and 9–14 are not started. Do not begin them unless the owner reopens that scope.
