# Architecture

Local launcher (`start.command`, `launch.py`) starts one Uvicorn process on `127.0.0.1:8777`. FastAPI (`backend/app.py`) serves `frontend/dist` and `/api`. Vite dev (port 5178) proxies API calls during UI development. One trusted local user. Mutations require the server's own Origin unless `QF_ALLOW_ORIGINLESS=1`.

1. React `App.tsx` owns navigation and saved configurations. Lab components submit `{kind, config}`.
2. `http_limits.py` caps the body at 256 KB. Pydantic rejects unknown fields before a job starts.
3. `jobs.py` spawns one CPU worker, with a timeout and RSS watchdog. The parent writes SQLite through `store.py`. A second job gets HTTP 409.
4. History and CSV export re-validate the saved document (`history_validation.py`) and do not repair corrupt rows.

## Scientific engines

| Kind | Module | What it actually computes |
| --- | --- | --- |
| `circuit` | `quantum.py`, `science.py` | Qiskit/Aer statevector and noisy samples. q0 is the leftmost bit. |
| `experiment` | `experiments.py` | Eleven named algorithms with analytic references where the module states them. |
| `machine` | `machine.py` | Bounded assembly/QASM, ideal snapshots, final noisy counts. |
| `optimization` | `science.py` | Max-Cut and knapsack. CP-SAT, exhaustive optimum, simulated QAOA, Ocean simulated annealing. |
| `qubo` | `qubo.py` | User QUBO, Ising map, five classical/simulated solvers. |
| `physics` | `physics.py` | One driven two-level Lindblad system. |
| `photonics` | `photonics.py` | Classical coherent Mach–Zehnder fields and meter noise. Not photon counting. |
| `research` | `research.py` | Ideal three-qubit bit-flip channel, or one-photon Mach–Zehnder density matrix. |
| `connected` | `connected.py`, `instruments.py`, `thermal.py` | Simulated cryostat, microwave, pulse, and readout bench. |
| `business` | `business.py` | Ten classical planning models. HiGHS, CP-SAT, DP, or enumeration certifies the minimum. Annealing and greedy report gaps. |

`backend/reference/` is an independent NumPy circuit package. It must not import Qiskit, PennyLane, or the production executors.

## Operations integration

`POST /api/jobs` with `kind: "business"` is the only integration surface for a future ChainMind or Quantum Cost Intelligence client. Schema `business.v1` is documented in `docs/integrations/chainmind-qci.md`. There is no network client, credential, or shared database.

## Persistence

`data/experiments.sqlite3` is local user data and is gitignored. Tests pass `create_app(db_path=tmp, testing=True)` and must keep the file outside `data/`.
