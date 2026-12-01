# Independent review and presentation-test transcript

Review and test execution occurred in the isolated P2 worktree. The reviewer initially requested changes; findings were resolved before the final regression. This file retains the review findings and captured command summaries supplied by the agent, **not full raw logs**. Other P2 red/green log files are direct command output.

## Findings resolved

- Permanent corrupt-record finalization occupied the only worker slot after cleanup. A typed catch now releases it after confirmed process cleanup, preserves the row, and logs the save failure. Transient persistence failures still retry.
- Incomplete result structures could crash renderers or show invalid evidence. View-specific validation checks the consumed structure, separately from CSV requirements. Raw JSON remains available for parseable incomplete result evidence.
- Legacy summaries without configuration crashed Challenges; incomplete Overview metadata understated totals. Both consumers now treat unavailable evidence explicitly.
- CSV could fail on missing envelope kind or Unicode IDs, allow result extensions to override record identity, and invent a circuit row for an absent result. These paths have targeted regressions and explicit behavior.
- Malformed progress/error text and explicit thermal-network stages could crash React. Storage/editor guards now reject them safely.
- The frontend could keep polling a corrupt active record indefinitely. Typed corruption stops tracking with an unknown-status notice; generic server failures remain retryable.

## Captured presentation-test commands and output

Working directory: isolated P2 worktree. The two red commands piped their summary through `tail`; the recorded evidence is the pytest failure summary, not the shell pipeline exit code.

```text
.venv/bin/python -m pytest -q tests/security/test_history_presentation.py --tb=no | tail -1
26 failed, 9 passed in 0.03s

.venv/bin/python -m pytest -q tests/security/test_history_presentation.py
...................................                                      [100%]
35 passed in 0.03s

# Four additional machine-display/navigation regressions, before their correction:
.venv/bin/python -m pytest -q tests/security/test_history_presentation.py --tb=no | tail -1
4 failed, 35 passed in 0.02s

.venv/bin/python -m pytest -q tests/security/test_history_presentation.py tests/security/test_history_errors.py tests/test_api.py::test_virtual_computer_run_history_and_export --tb=short
101 passed, 1 warning in 5.04s

.venv/bin/python -m pytest -q tests/test_api.py::test_run_persists_and_exports_actual_results tests/test_api.py::test_virtual_computer_run_history_and_export tests/test_api.py::test_general_experiment_job_and_invalid_program_validation tests/test_api.py::test_physical_lab_rabi_job_and_time_series_export tests/test_api.py::test_photonics_job_phase_power_and_validation tests/test_qubo_api.py::test_qubo_job_history_and_exports_preserve_real_solver_outputs tests/test_connected_api.py::test_real_connected_job_saved_exported_and_resource_metered tests/test_research_api.py::test_research_run_persists_physical_results_and_exports tests/test_thermal_connected_api.py::test_new_protocols_execute_and_export_full_saved_evidence --tb=short
11 passed, 1 warning in 7.46s
```

The warning was the existing FastAPI/Starlette httpx TestClient deprecation. No dependency was installed or changed. Root inspected the revised diffs and independently ran the final complete suite after these corrections.
