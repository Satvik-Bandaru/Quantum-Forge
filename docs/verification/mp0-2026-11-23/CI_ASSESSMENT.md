# M-P0 CI and quality assessment — 2026-11-23

## Scope and evidence status

This is a local, read-only assessment of the approved recovery baseline `62695964005bd2c2c3266e6468390a21a775ddc6`, inspected on branch `codex/mp0-engineering-hardening`. Source line references below describe that baseline before concurrent M-P0 changes. Only this new assessment file was written by this reviewer. No dependency installation, download, network request, user database access, live-service probe, or change to historical evidence occurred.

The prior recovery report records **747 Python tests and 40 browser tests**, with successful TypeScript/Vite and dependency compatibility checks (`docs/verification/v07-a-recovery-2026-11-22/REPORT.md:53`). Those are prior evidence, not test executions by this reviewer. Fresh M-P0 baseline and final regression results belong in the milestone report and its dated logs. No hosted CI result for the M-P0 branch has been checked or claimed.

`AGENTS.md`, `docs/codex/MASTER_PROMPT.md`, README, BUILD_STATUS, NEXT_SESSION, SCIENTIFIC_VALIDATION, the supplied M-P0 directive, test sources, CI and installation configuration were inspected. `START-HERE.md` and `MASTER_PROMPT_v0.7.md` were not found in this repository. The approved baseline already contains M2 and its authorized recovery repairs; this assessment does not propose a merge.

## Continuous integration configuration

`.github/workflows/regression.yml:3` runs on push, pull request and manual dispatch. It grants read-only contents permission, cancels superseded same-ref runs, uses Ubuntu with a 30-minute limit, Python 3.12, Node 22, locked Python requirements, `npm ci`, and Playwright Chromium. The job invokes `scripts/check-regression.sh` and retains logs/browser artifacts for 14 days (`regression.yml:23`, `:34`, `:41`, `:43`).

The script has `set -euo pipefail` (`scripts/check-regression.sh:4`). It runs interpreter/version checks, `pip check`, `npm ls --depth=0`, the complete pytest collection, and `npm run build`, in that order (`:12`). It then binds a temporary server to an ephemeral loopback port, supplies a temporary SQLite database, waits for health readiness and runs the browser suite (`:19`, `:34`, `:54`, `:81`). Cleanup stops its server; it does not reuse port 8777. Python tests and asset compilation remain sequential as required by AGENTS.md.

TypeScript checking **already exists**: `frontend/package.json:8` is `tsc -b && vite build`, with `strict: true` and source inclusion in `frontend/tsconfig.json:1`. Adding another TypeScript checker would duplicate the existing gate. The configuration uses `skipLibCheck: true` and includes `src`; a successful application build does not claim static checking of all dependency declarations or Playwright test source. Playwright does execute the test source.

`frontend/playwright.config.ts:12` sets per-test and global time limits, `forbidOnly` in CI, one worker, failure screenshots and retained failure traces. CI's Chromium run and the local Chrome path are documented configurations, not evidence of a comprehensive browser/OS matrix.

| Required detection area | Existing gate and concrete evidence | Assessment |
| --- | --- | --- |
| Numerical regressions | Full pytest includes `tests/reference/test_differential.py:45` (300 ideal circuit comparisons), `:84` (30 noisy circuit comparisons), analytic and independent ODE tests. | Substantial bounded regression detection; not proof for every input or physical apparatus. |
| Failed scientific invariants | `tests/test_physics.py:80`, `tests/reference/test_density.py:127`, `tests/test_thermal.py:63`, and `tests/test_research.py:176` check density physicality and/or conservation. | Invariants are enforced by tests in the ordinary suite. Preserve tolerances. |
| Python runtime errors | Full pytest imports and executes backend paths, real worker tests, timeout/recovery checks. | Detects exercised runtime failures; no static Python type checker is configured. |
| Dependency vulnerabilities | Script runs `pip check` and `npm ls --depth=0`; workflow has no vulnerability audit step. | **Confirmed detection gap.** These checks establish compatibility/inventory, not CVE status. No vulnerability-free claim is supported. |
| Invalid frontend code | Strict `tsc -b`, Vite production build and Playwright. | Existing application type/build and workflow gates are appropriate; linting is not configured. |
| Incorrect API behavior | `tests/test_api.py:22`, `tests/security/test_validation_recovery.py:40`, `:76`, plus integration and browser tests. | Real paths cover persistence/export and rejected malformed/nonfinite input. Not exhaustive input fuzzing. |
| Database persistence failures | `tests/test_api.py:67`, `tests/security/test_storage.py:30`, `:54`, `:114`, and jobs persistence-retry tests. | Covers reopen, migration/backup, rollback and transient failures. General corrupt-record recovery is not established by these tests. |
| Security policy regressions | `tests/security/test_http.py:13`, `:22`, `:61`, `:76`; HTTP body tests and job admission tests. | Host, Origin, body size and concurrency policies are exercised. Actual curl probe script exists but is not in the workflow. |

## Numerical correctness

**Status: substantial source-backed regression coverage; fresh pass status is supplied by the milestone runner.** The independent reference package has AST and fresh-interpreter import guards (`tests/reference/test_import_boundary.py:48`, `:77`). Hand-computed cases, production differential checks, metamorphic identities and a deliberately wrong RY-sign mutation test provide several different checks (`tests/reference/test_differential.py:123`, `:129`, `:140`; `tests/reference/test_metamorphic.py:42`, `:58`, `:87`).

Connected dynamics are compared with an independently written complex DOP853 ODE (`tests/test_connected.py:50`); thermal dynamics have independent exponential, linear, equilibrium and DOP853 checks (`tests/test_thermal.py:43`, `:50`, `:63`, `:88`). Research density physicality and seeded counts are checked in `tests/test_research.py:162` and `:176`.

**Limitation, low severity:** these are bounded numerical/model checks, not calibrated hardware validation or an exhaustive cross-library comparison. QuTiP and Stim are not installed. Retain the current mathematical scope and do not label unexecuted external comparisons as verified. No new equation or tolerance defect was established by this CI assessment.

## Scientific reproducibility

**Status: fixed seeds and replay paths are explicitly tested.** Seeds, shot counts, amplitude tolerance and family alpha are constants in `tests/reference/helpers.py:5`. The validation plan declares 300 ideal circuits, 30 noisy circuits, Holm correction at alpha 0.001 and limits of inference (`docs/VALIDATION-PLAN.md:25`, `:33`, `:41`). Seeded calibration equality is asserted by `tests/test_connected_calibration.py:59`; saved thermal runs are replayed by `tests/test_thermal_connected_api.py:95` and `frontend/tests/thermal-connected.spec.ts:72`.

**Evidence gap, low severity:** ordinary CI gets pass/fail logs but does not set the already supported `QF_REFERENCE_REPORT` variable. `tests/reference/test_differential.py:33` can retain inputs, seeds, errors and statistics at a new, nonexisting report path. Enable that output in a fresh artifact directory if richer numerical evidence is desired; it requires no new dependency and must never overwrite a prior report. A fixed-seed pass is repeatable regression evidence, not certainty that every statistical comparison will pass across all environments.

## Backend reliability

**Status: both real execution and controlled failure paths exist.** Examples include a real worker killed during execution (`tests/test_api.py:95`), timeout (`:59`), RSS limit (`:88`), terminal result retry (`tests/security/test_jobs.py:140`), cleanup failure (`:167`), progress-write error (`:249`), queued-message/resource-limit interaction (`:290`) and partial worker setup failure (`:321`). Nonfinite request errors must serialize as finite JSON and return 422 (`tests/security/test_validation_recovery.py:40`); malformed JSON has a dedicated test (`:76`).

**Residual limitation, low severity:** tests are bounded scenarios, and the watchdog remains polled. The recovery report already documents best-effort progress metadata and terminal persistence ownership. No claim of exhaustive scheduler/interleaving coverage is warranted. Keep the production execution tests alongside controlled doubles, which exercise different failure conditions.

## Frontend integration

**Status: application type checking, production compilation and backend-connected browser workflows are configured.** Bell execution and History reload are exercised in `frontend/tests/main-lab-interactions.spec.ts:4`; cross-session revision conflicts in `frontend/tests/connected-lab.spec.ts:71`; thermal changes/replay in `frontend/tests/thermal-connected.spec.ts:72`. These use the isolated server when invoked through the regression script.

**Limitation, low severity:** CI runs one Chromium configuration on Ubuntu. Local Chrome testing is a separate result, and Safari/Firefox/macOS coverage must not be inferred. No additional browser downloads or matrix expansion is proposed as an automatic M-P0 change.

## Database safety

**Status: disposable fixture coverage exists for backup, migration, rollback, retention and contention.** `tests/security/test_storage.py:11` creates the old schema locally; `:20` rejects unapproved upgrade; `:54` verifies committed WAL rows in the backup; `:114` checks rollback; `:146` ensures a failed insert does not prune saved circuits. These tests do not require user experiment history.

**Confirmed baseline defect, medium severity:** `backend/store.py:31` validates the table selector with `assert`, which disappears under optimized Python. The subsequent code selects one of two fixed SQL paths, so this evidence does **not** establish arbitrary SQL injection. The required M-P0 fix is an explicit `ValueError` before SQL and a subprocess regression under `python -O`; its final implementation and execution status are recorded separately by the implementer.

**Unverified resilience risk, medium severity:** `backend/store.py:23`, `:48`, `:72` and `:76` parse saved experiment documents without a corrupt-record recovery policy. The existing malformed-JSON sentinel at `tests/security/test_storage.py:89` only demonstrates that cached history avoids loading the full document. It does not demonstrate successful startup/get/export on corrupt or incomplete records. Reproduce using generated temporary databases and document failure behavior before deciding on a recovery policy; never silently delete real records. This assessment did not reproduce a new corruption defect.

## Security boundaries

**Status: production Host/Origin and resource boundaries have concrete regression tests.** `tests/security/test_http.py:13` rejects untrusted Host/testserver in production; `:22` checks exact same-origin mutation requirements; `:45` checks the explicit CLI override; `:61` checks fixed and streamed oversized bodies; `:76` checks duplicate Origin headers. `tests/test_http_boundaries.py:5`, `:14`, `:21` cover malformed Content-Length, actual-body enforcement and valid streamed replay.

**Confirmed assurance gap, medium severity:** no dependency vulnerability scan is configured or performed. `pip check` and `npm ls` are not vulnerability audits. Installed metadata confirms `pip-audit` is absent. Adding an auditing package and obtaining an advisory database or running a networked npm audit requires the owner authorization specified by AGENTS.md. No CVE presence/absence conclusion is made here.

**CI integration gap, low severity:** `scripts/probe-local-security.py:16` launches its own temporary production app and `:65` checks actual curl responses, including explicit chunked encoding and second-job 409. The CI workflow currently does not call it. It can be proposed as a serial additional gate using existing Python and system curl, with a fresh output path and uploaded artifacts. This reviewer only inspected it; the parent milestone runner owns any fresh execution.

## Installation reproducibility

**Status: CI uses the preferred lock file and Python 3.12.** `requirements.lock.txt` pins package versions; `.github/workflows/regression.yml:26` selects Python 3.12 and `:36` installs that file. `npm ci` uses the committed npm lock.

**Confirmed baseline inconsistency, medium severity:** `start.command:5` uses generic `python3` and `:6` uses the ranged `requirements.txt`. That differs from the repository's Python 3.12/locked setup guidance. The scoped M-P0 launcher correction should prefer Python 3.12 and `requirements.lock.txt`, retaining documented fallbacks. A successful existing-environment regression cannot establish that a fresh offline or online installation succeeds. No clean installation was attempted by this reviewer.

**Residual limitation, low severity:** version locks do not freeze all environmental inputs: the workflow uses `ubuntu-latest`, Node 22, a Python 3.12 patch selected by setup, and major-version action tags. Treat a successful run as evidence for the recorded toolchain. Do not claim bit-identical installations from lock files alone. No new runner/action version or downloaded package was selected during this review.

## Maintainability

**Confirmed readability debt, low severity:** measured locally, `frontend/src/App.tsx` is 38,335 bytes in 106 lines and `frontend/src/connected/ConnectedLab.tsx` is 36,709 bytes in 112 lines. Dense files increase review effort. This is existing debt, not evidence of a functional defect; formatter installation and broad refactoring remain separate approved work.

**Confirmed evidence-handling risk, medium severity:** `QF_REGRESSION_ARTIFACTS` redirects the shell logs but does not redirect browser-generated evidence. For example, `frontend/tests/thermal-connected.spec.ts:105` and `:133` write fixed files in `docs/verification/`; `frontend/tests/connected-lab.spec.ts:45` and `frontend/tests/main-lab-interactions.spec.ts:35` also write fixed JSON paths. Running the script directly in the working repository can rewrite historical evidence. Preserve the established source-matched scratch-copy procedure for local verification and copy only new dated evidence back. Configurable browser output paths would be a separate fix; this reviewer did not change test behavior or historical artifacts.

**Owner decision:** no root project LICENSE/COPYING file and no tracked license-named file were found. This is a repository observation, not legal advice or a claim about dependency licenses. The owner must select the project's license; no license was invented.

## Test completeness

**Status: broad existing coverage by scenario, unmeasured code coverage.** Full pytest collects `tests/`, including reference and security suites (`pytest.ini:2`). The `reference` marker is registered; `sbc` is explicitly reserved for future simulation-based calibration. A marker's registration does not mean that facility exists.

**Confirmed measurement gap, medium severity:** the installed environment lacks `coverage` and `pytest-cov`, and the regression command has no code-coverage options. No current line/branch percentage or coverage delta was measured. External 97% coverage and QuTiP results remain unverified, as the prior recovery report already states. Test totals are not coverage percentages.

**Reporting gap, low severity:** the current pytest invocation creates only its console log, not a JUnit report or slow-test summary; `pytest.ini` does not enable strict marker/config checking. The installed pytest exposes native `--strict-config`, `--strict-markers`, `--junit-xml=path` and `--durations=N` options. These can improve collection/configuration failure detection and diagnosability without adding packages. They do not expand scientific test coverage or replace missing adversarial cases.

## Recommended CI changes using existing capabilities

These are recommendations, not changes performed by this reviewer. Parent implementation and final evidence determine which are adopted.

1. Add native pytest strict configuration/marker handling, JUnit output under the selected artifact directory, and a bounded slow-test summary. Keep the full suite and visible warnings. Verify the changed invocation on the complete suite.
2. Set `QF_REFERENCE_REPORT` to a fresh file inside the current run's artifact directory so existing differential tests retain numerical inputs and outcomes. Pair the report with the pytest exit status; a partial report from a failing run is not a pass.
3. Add the existing production curl probe as a sequential step after the regression, with a new output directory and matching artifact upload. Check that curl exists on the executing runner; local `/usr/bin/curl` was observed. Do not target the user service.
4. Keep Python 3.12, locked installs, strict frontend build and isolated browser execution. Record executed tool versions. Avoid duplicate frontend type-check tooling.
5. Continue disposable scratch copies for local browser verification until browser evidence paths can be redirected without rewriting historical files. Hosted CI has a disposable checkout, but artifact labeling should still distinguish generated results from checked-in historical evidence.

Coverage measurement, a Python lint/type-check tool, external numerical cross-check packages and vulnerability advisory scanning are separate proposals requiring dependency/network authorization as applicable. No particular new tool version is recommended without that review. No download, dependency addition or test weakening is necessary for items 1–5.

## Local inspection command evidence

Commands below inspect capabilities; they are not regression test executions. The metadata inventory is reformatted from the actual JSON output for readability, and pytest help is excerpted. Full baseline/final regression command outputs are supplied by the milestone runner.

```text
$ git rev-parse HEAD
62695964005bd2c2c3266e6468390a21a775ddc6

$ .venv/bin/python [importlib.metadata inventory]
Python: 3.12.8
pytest: 9.2.0
pytest-cov: not installed
coverage: not installed
ruff: not installed
mypy: not installed
pip-audit: not installed
qutip: not installed
stim: not installed
fastapi: 0.162.0
starlette: 1.10.0
numpy: 2.5.4
scipy: 1.18.1

$ .venv/bin/python -m pytest --help [selected actual options]
--strict-config       Enables the strict_config option
--strict-markers      Enables the strict_markers option
--durations=N         Show N slowest setup/test durations (N=0 for all)
--junit-xml=path      Create junit-xml style report file at given path

$ wc -l -c frontend/src/App.tsx frontend/src/connected/ConnectedLab.tsx
     106   38335 frontend/src/App.tsx
     112   36709 frontend/src/connected/ConnectedLab.tsx
     218   75044 total

$ git ls-files '*LICENSE*' '*license*' '*COPYING*' '*copying*'
[no output]

$ command -v curl
/usr/bin/curl
```

## Readiness recommendation

The existing CI is a meaningful regression gate for the current local educational laboratory. Its numerical, API, storage, security-policy, frontend and browser checks support M-P0 evaluation, conditional on the fresh baseline/final runs. It does not establish a clean vulnerability audit, measured code coverage, exhaustive failure recovery, all-platform behavior or calibrated hardware accuracy.

Complete the scoped runtime-validation, installation and documentation corrections; incorporate the separate adversarial findings and fresh test outputs; explicitly carry forward unresolved license and optional-tool decisions. No next-milestone work should start automatically. This assessment alone is not an M-P0 completion verdict or authorization for M-R0.
