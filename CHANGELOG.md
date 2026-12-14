# Changelog

## 2026-12-14 — grok/dev

- Branched from `a44feee` (`codex/mp0-engineering-hardening`), the 2026-12-02 green Regression commit.
- Added `backend/business.py` and the Operations Lab: ten classical planning demos with a certified minimum, a greedy rule, simulated annealing, and absolute/relative optimality gaps.
- Small knapsack and portfolio instances also have an exhaustively enumerated QUBO. The enumeration is classical. No quantum processor is used.
- Documented a `business.v1` JSON job contract for Quantum Cost Intelligence and ChainMind without importing either project.
- Added `tests/independent/test_engine_references.py`. Those checks passed; no existing engine equation was changed.
- Recorded the Python result `.venv/bin/python -m pytest -q`: 988 passed, 1 warning, 57.35 s.

## Inherited

History before `a44feee` is in `BUILD_STATUS.md`, `DEVELOPMENT_BACKLOG.md`, and `SCIENTIFIC_VALIDATION.md`. This file does not restate those runs.
