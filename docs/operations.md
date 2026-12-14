# Local planning interface

In Advanced Labs choose Supply chain. Start with an example or import a UTF-8 JSON object such as

```json
{"problem":"transport","costs":[[3,6],[5,2],[1,3]],"capacity":[2,1],"seed":42}
```

Use integer cost units. Remove customer identifiers and credentials before import. The file is copied into local run history. This schema is independent of ChainMind and Quantum Cost Intelligence. A separate converter may supply this JSON or POST the same object as `inputs` under `{"kind":"lab","config":{"lab":"business","inputs":{...}}}` on the local job API. Poll the returned ID. Full run JSON includes `result.formulation`, the ordered bit names and verified candidates in `result.tables`. CSV is a table export with JSON row values. No automatic external reads, writes or shared database.

- Transport assigns every order row to one source column. Warehouse and production use the same unit-capacity assignment with jobs and time slots. Each capacity counts jobs.
- Inventory selects lots to cover a minimum budget in units. Allocation minimizes negative benefits under a maximum budget. Use one cost row and matching positive quantities.
- Route uses a directed distance matrix and one vehicle returning to node zero. Network finds a unit flow from first to last, with zero indicating no edge.
- Binary variables, integer penalties, infeasibility and simulation limits follow Constrained optimization. The solver reports the best observed sample even when infeasible. Check the feasibility column before using costs.
