# HTTP and request-validation review — 2026-11-22

Reviewed commit: `e420d4c`, branch `codex/m2-security-storage`.
This directory contains new review evidence only. No production/test code or
existing evidence was changed by this review. No database was opened, no app
lifespan or scientific worker was started, and no socket/live service was used.

## Finding 1 — P2: nonfinite validation input becomes HTTP 500

Source: `backend/app.py:52` (FastAPI initialization without a sanitized
`RequestValidationError` handler); affected typed route at
`backend/app.py:125-127`, also saved-circuit and top-level job validation.

With a valid same-origin header, raw JSON
`{"cryostat":{"elapsed_s":1e999}}` sent to `POST /api/apparatus/inspect`
returns `500 Internal Server Error`. `1e999` is a syntactically valid JSON
number; Python decodes it to infinity. Pydantic correctly rejects it, but the
default FastAPI validation error includes the nonfinite input, which its JSON
response cannot serialize. With `raise_server_exceptions=True`, the exception
is `ValueError: Out of range float values are not JSON compliant: inf`.

Raw `NaN` and saved-circuit numeric fields exhibit the same path. In contrast,
the nested `/api/jobs` config handler at `backend/app.py:98-99` already omits
the original input and returns 422. The existing nonfinite API test at
`tests/test_connected_api.py:114` supplies the string `"NaN"`; that case returns
422 and misses numeric overflow/nonfinite response serialization.

Impact: malformed/out-of-range input produces an internal error instead of a
useful client error. This does not show data persistence, a server-process
crash, or an authentication bypass. Recommended follow-up: make global request
validation error serialization safe, preserving field/type/message, and cover
raw numeric overflow plus the existing string-input case.

This is pre-existing in source before M2. The same response was reproduced by
loading `4e893a1:backend/app.py` into memory with the installed dependencies and
unchanged request models. This establishes source lineage, not historical
behavior of a different dependency installation.

## Finding 2 — P2: lowered qubit caps do not validate omitted defaults

Source: `backend/models.py:9-10`, `backend/models.py:51`, and
`backend/experiments.py:13`.

With `QF_MAX_QUBITS=2`, `POST /api/jobs` with
`{"kind":"optimization","config":{}}` reaches the job manager and receives
202 with `nodes=5`; the corresponding default `experiment` request receives
202 with `qubits=3`. Pydantic does not validate omitted field defaults under
the current `StrictModel` configuration. Reconstructing the dumped config as
the worker does (`backend/jobs.py:36`) then rejects it with `ValidationError`.

The reproduction uses an in-memory job-manager stub to observe admission;
no real worker or database was used. By inspection, the real manager persists
the job before spawning and the worker will later fail it. Thus the issue is
invalid admission/history and wasted worker startup, not proven execution
above the safety cap. It affects customized lower limits, not default 12-qubit
operation. README promises validation feedback for customized lower limits.
Recommended follow-up: validate/clamp compatible defaults before job admission
and test omitted fields with lowered environment caps.

This is pre-existing before M2: the relevant models have identical Git blobs
at `4e893a1` and `e420d4c`, and the same admission behavior was reproduced with
the pre-M2 app source.

## Host, Origin, and body-limit checks

The focused boundary probe confirms production accepts the documented three
loopback hostnames, rejects `testserver` and an external hostname, and rejects
absent, mismatching, duplicate, null, and path-bearing mutation Origins. The
same application origin passes. These are browser-origin protections for the
documented trusted single local user. Absence of authentication is an explicit
deployment limit, not a newly found M2 bypass: a native local process can set
Host/Origin headers, and remote/multi-user deployment is unsupported.

Direct ASGI receive-message probes (genuine separate chunks) accepted exactly
256,000 body bytes and rejected 256,001 before reaching the downstream app.
Underdeclared lengths were still rejected; invalid and duplicate Content-Length
returned 400. The body limiter is byte-for-byte unchanged from the pre-M2 base.
No actionable browser-reachable Host/Origin/body-limit bypass was demonstrated.
Full-suite and live-network tests were not run by this review subtask.

## Reproduction commands and outputs

Run these from the repository root. Each completed with exit status 0; output
files preserve stdout and stderr, including the existing TestClient warning.

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/verification/v07-a-2026-11-22/http-review/repro.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/verification/v07-a-2026-11-22/http-review/repro.py --baseline
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/verification/v07-a-2026-11-22/http-review/repro.py --lowered-cap
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/verification/v07-a-2026-11-22/http-review/repro.py --baseline --lowered-cap
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/verification/v07-a-2026-11-22/http-review/boundaries.py
```

Corresponding output files: `nonfinite-current.txt`, `nonfinite-pre-m2.txt`,
`lowered-cap-current.txt`, `lowered-cap-pre-m2.txt`, `boundaries.txt`.

`source-lineage.txt` records the following command's output, with baseline and
current hashes adjacent for each file:

```sh
git rev-parse 4e893a1:backend/models.py e420d4c:backend/models.py 4e893a1:backend/experiments.py e420d4c:backend/experiments.py 4e893a1:backend/http_limits.py e420d4c:backend/http_limits.py
```

Assessment: no new M2 HTTP security regression was demonstrated. The two
pre-existing reliability findings should be fixed or explicitly recorded
before claiming all malformed/configured-limit input paths are handled.
