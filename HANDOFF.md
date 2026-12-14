# Handoff — 2026-12-14

## Where this branch is

- Branch: `grok/dev`
- Base: `a44feee6297014af2357f3ec10f1866389153226` (`codex/mp0-engineering-hardening`)
- Why that base: it is the newest commit with a green Regression workflow (2026-12-02, run 46958101647). It contains the M0–M2 and P2/P3 hardening (743 files). `main` is only the initial commit `d431825`.
- `codex/dev` is `438b6db` (2026-12-14): two commits on top of `d431825`, not on top of mp0. Its unique science is `backend/photons.py` plus `frontend/src/PhotonLab.tsx`: single-photon Mach–Zehnder counts and a Hong–Ou–Mandel delay scan.
- `claude/dev` is `ba4876c`: shared-development docs and a portable Playwright config, also based on `d431825`. `codex/dev` contains that commit plus the photon commit.

## Deliberately not done

- No merge of `codex/dev` or `claude/dev` into `grok/dev`. The histories meet only at `d431825`, so a merge would not be a clean fast-forward and would mix the thin tree with the hardened one.
- Hong–Ou–Mandel and the `codex/dev` photon-counting module were not copied. `backend/research.py` on this branch already has the validated one-photon Mach–Zehnder. HOM stays Codex's active work.
- Expansions 1–7 and 9–14 were not started. The owner replaced the original phase list and said to stop after expansion 8 and a verification pass.
- No pull request, no release, no license change, no credentials.

## What landed

Operations Lab, classical only:

- `backend/business.py` — ten problems, certified optima, greedy and simulated annealing, optimality gaps, optional exhaustive QUBO for small knapsack and portfolio instances.
- `frontend/src/OperationsLab.tsx` — new page, same dark shell.
- Job kind `business`, history validation, CSV export, compute-policy kind list.
- `docs/business-model.md` and `docs/integrations/chainmind-qci.md`.
- `tests/test_business.py` and `tests/independent/test_engine_references.py`.

## Verification already run

- `.venv/bin/python -m pytest -q` → **988 passed**, 1 warning, 57.35 s.
- Before any product edits, the same suite on `a44feee` was **952 passed and 8 errors**. The errors were `tests/test_launcher.py` because `zsh` was not installed. After `zsh` was installed, those 8 passed (0.92 s). The application code was not changed to skip them. The later 988 includes them.
- `npm --prefix frontend run build` exited 0.
- Browser, `http://127.0.0.1:8765/`, Operations Lab, shipment planning, seed 42: certified minimum **32**, HiGHS, CP-SAT, cheapest-cell, and annealing all gap 0. Desktop 1440px fit. At 390px the first build overflowed (`scrollWidth` 845). After the CSS width cap, `scrollWidth` was 390 before and after the run, and the form stayed on screen. At 1280px the results table scrolls inside its card (visible 588px, content 730px) rather than widening the page.

## Independent engine check

`tests/independent/test_engine_references.py` passed: CNOT direction in q0-first order, a new QUBO/Ising expansion, an independent lossy MZI transfer matrix, an eight-branch repetition-code channel at p=0.2, and a 0.5/1.5 MHz Rabi triangle. No production engine change was required. No P0–P3 defect in the existing Codex/Claude numerical code was reproduced on this base. `codex/dev` was not executed here, so this is not a test of that branch's photon module.

## Exact resume point

If the owner reopens the old list, the next unstarted item is Expansion 1 (Research Experiment Center). Do not start it from this handoff alone. If the next session stays on operations research, read `docs/business-model.md` and extend `backend/business.py` rather than adding a second optimizer stack.

Runtime notes for a fresh machine: Python 3.12 venv, `requirements.lock.txt`, Node 22, `npm --prefix frontend ci`, and `zsh` for launcher tests. The lab listens on `127.0.0.1:8777` in normal use. This session used port 8765 and `QF_DB_PATH=/tmp/qf-ui.sqlite3` so it would not touch a user database.
