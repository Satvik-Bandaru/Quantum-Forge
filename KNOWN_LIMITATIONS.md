# Known limitations — 2026-12-14

## Inherited

- Classical CPU simulation only. No calibrated device, no quantum-advantage result, no remote compute, no accounts, no payments.
- The one-photon model excludes Hong–Ou–Mandel, dark counts, and multiphoton light. HOM is not implemented on this branch.
- Connected-bench and Rabi models are two-level and Markovian. Thermal networks are not calibrated refrigerators.
- QUBO constraints exist only when the user encoded the penalty. The lab does not certify feasibility of an arbitrary matrix.
- History display stays at the newest 200 rows. Recovery of older incomplete jobs is separate and already landed in mp0.
- No license has been chosen.
- Launcher regression tests require `zsh`. A machine without it errors those 8 tests; CI installs `zsh` rather than weakening them.
- Frontend bundle is large. Three.js logs a `Clock` deprecation and software WebGL can report GPU stalls. Those warnings were already present and were seen again while loading the main lab.

## Operations Lab

- Instances are synthetic or caller-supplied integers inside the bounds in `docs/business-model.md`. They are not company data.
- Warehouse scheduling is two identical docks and makespan only (`P2||Cmax`).
- Production scheduling is one machine and weighted tardiness, at most 7 jobs.
- Routing is symmetric TSP, at most 8 cities, not capacitated vehicle routing.
- Inventory has no backorders and no salvage value.
- The portfolio demo is not investment advice. Its risk matrix is a penalty, not a market covariance, unless the caller built one.
- Network flow is one supply node and one demand node.
- `shots` on a business job counts annealing proposals, not quantum measurements.
- A zero gap means that heuristic matched the certificate on that instance.
- QUBO encodings are enumerated classically and only for knapsack or portfolio models of at most 12 binary variables. Other problems do not claim a QUBO.
- At about 1280px the results table scrolls inside the card (about 588px visible of about 730px). The page itself does not grow. At 1440px the table fits.
- ChainMind and Quantum Cost Intelligence are not connected. See `docs/integrations/chainmind-qci.md`.
