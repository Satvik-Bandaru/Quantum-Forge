# ChainMind and Quantum Cost Intelligence

Schema `business.v1`. Quantum Forge does not import, call, or share a database with ChainMind or Quantum Cost Intelligence. A future client would submit a job to the local API and read the certificate and gaps. Nothing in this repository performs that call.

## Request

`POST /api/jobs` on the loopback origin (the same rule as every other mutation):

```json
{
  "kind": "business",
  "config": {
    "problem": "transportation",
    "seed": 5,
    "shots": 400,
    "instance": {
      "supply": [5, 4],
      "demand": [3, 6],
      "cost": [[2, 3], [4, 1]]
    }
  }
}
```

Omit `instance` to generate a bounded synthetic instance from `seed`. `shots` is the annealing budget, from 50 to 2000. Field names and integer bounds are in `docs/business-model.md`. Unknown fields are rejected. The body cap remains 256 KB.

## Response

Poll `GET /api/jobs/{id}` until `status` is `completed` or `failed`. A completed `result` includes:

- `schema_version`: `business.v1`
- `exact_optimum`: certified minimum of the solver objective
- `natural_objective`: `{name, sense, value}` in domain units
- `solvers[]`: `algorithm`, `family` (`exact`, `exact cross-check`, or `classical heuristic`), `objective`, `absolute_gap`, `relative_gap`, `feasible`, `solution`, `runtime_s`
- `classical_agreement.certified`: true when the run is returned
- `quantum_formulation`: either an exhaustive classical QUBO record or `available: false`
- `limitations`: including the statement that no quantum processor was used

`GET /api/history/{id}/export?format=csv` writes one row per solver with the same gaps. JSON export returns the stored document.

## How a future client should map problems

| External concern | `problem` | Do not treat as |
| --- | --- | --- |
| Procurement cost, supplier choice | `supply` or `cost` | a quantum-advantage benchmark |
| Shipments | `transportation` | a road-network traffic model |
| Replenishment | `inventory` | stochastic or multi-echelon inventory |
| Dock assignment | `warehouse` | a full warehouse simulator |
| One machine | `production` | a job shop |
| Budget packing | `allocation` | the QUBO lab's knapsack |
| Project selection under a quadratic penalty | `finance` | financial advice or a market forecast |
| A small flow network | `network` | a plant or power-grid model |
| A toy tour | `routing` | capacitated vehicle routing |

Quantum Cost Intelligence should read `exact_optimum`, `natural_objective`, and the gaps, and should ignore a heuristic row when it needs a certificate. `family` is the discriminator. ChainMind should send its own numbers in `instance` only after a human has chosen to run the local lab. This API has no API key and is not exposed beyond loopback.

## What is not in the contract

- No webhook, account, price, or remote solver.
- No ChainMind table names, credentials, or production records.
- No promise that annealing or a QUBO encoding beats HiGHS, CP-SAT, or the DP.
