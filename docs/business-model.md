# Operations Lab model

Version `business.v1`. Every problem is solved on the local CPU. The reported `exact_optimum` is a minimum. Profit, packed value, and pre-risk return are also reported as `natural_objective` so the sign is explicit. `shots` is the number of simulated-annealing proposals.

Absolute gap = heuristic minimum − certified minimum. Relative gap = absolute gap / max(|certified minimum|, 1). A heuristic that beats the certificate aborts the run instead of publishing a negative gap.

## Problems

| `problem` | Decision | Certificate | Greedy rule |
| --- | --- | --- | --- |
| `cost` | Nonnegative integer production quantities | HiGHS MILP and CP-SAT | Add one unit of the highest unit profit that still fits |
| `supply` | Integer quantities and fixed opening costs | HiGHS MILP and CP-SAT | Fill cheapest unit cost first |
| `inventory` | Nonnegative orders, no backorders, no salvage | Finite-horizon DP | Lot-for-lot |
| `transportation` | Balanced shipments | HiGHS LP and CP-SAT | Cheapest remaining cell |
| `warehouse` | Dock in {0,1} for each job | Subset DP for makespan | Longest processing time, ties to dock 0 |
| `production` | A permutation | All permutations, n ≤ 7 | Earliest due date, ties to the lower index |
| `allocation` | 0-1 knapsack | DP | Value/weight, ties to the lower index |
| `finance` | Projects under a budget | All subsets, n ≤ 8 | Return/cost, ignoring risk |
| `network` | Integer arc flows, one source and one sink | Successive shortest paths and HiGHS LP | One unit at a time along the fewest-hop residual path |
| `routing` | Symmetric TSP tour from city 0, return included | Held–Karp, n ≤ 8 | Nearest neighbor, ties to the lower index |

Annealing is Metropolis. Neighbors are described in the result `limitations`. Infeasible neighbors are rejected. The start is the greedy solution, except network annealing, which starts from a single feasible path assignment.

## QUBO

Knapsack and portfolio instances with at most 12 binary variables, including binary slack for the capacity or budget, are expanded to a squared penalty and enumerated. The penalty is `sum(values or returns) + 1`. The expansion is checked against the closed-form polynomial for every bitstring. The decoded cost must equal the certificate or the run fails. The execution string is `exhaustive classical evaluation, not a quantum processor`. Other problems set `quantum_formulation.available` to false.

## References

- Huangfu and Hall, Mathematical Programming Computation 10, 119–142 (2018), through SciPy's HiGHS interface.
- Google OR-Tools CP-SAT: https://developers.google.com/optimization/cp/cp_solver
- Kirkpatrick, Gelatt, and Vecchi, Science 220, 671–680 (1983).
- Held and Karp, Journal of the Society for Industrial and Applied Mathematics 10, 196–210 (1962).
- Wagner and Whitin, Management Science 5, 89–96 (1958), for the inventory recursion's lot-sizing lineage. This demo adds no salvage value and no backorders.
- Ahuja, Magnanti, and Orlin, Network Flows (Prentice Hall, 1993), successive shortest paths.

## Bounds

Lists are short on purpose (at most 8 cities, 7 jobs, 12 dock jobs, 6 inventory periods, capacity 40, and similar caps in `normalize_instance`). Requests outside those bounds are HTTP 422 and are not stored. A structurally valid instance that the solver cannot complete becomes a failed job with the solver message, not a fabricated optimum.
