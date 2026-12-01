# Previous GitHub CI failure

Run: https://github.com/Satvik-Bandaru/Quantum-Forge/actions/runs/46542059165
Commit: 1c89b4a67627cb8765e836daa2f60ff42f0c513d

Fetched directly through the GitHub connector before publication. Eight launcher test setup errors were caused by absent zsh on Ubuntu; application tests otherwise reported 754 passes. The local Mac already has zsh. The correction installs this existing test requirement only on the hosted runner; no Python/npm application dependencies or tests are changed.

Exact relevant log lines:

```text
2026-12-01T00:06:04.6119298Z >       assert self.zsh is not None, 'Launcher regression tests require zsh; no install is attempted.'
2026-12-01T00:06:04.6120001Z E       AssertionError: Launcher regression tests require zsh; no install is attempted.
2026-12-01T00:06:04.6128417Z >       assert self.zsh is not None, 'Launcher regression tests require zsh; no install is attempted.'
2026-12-01T00:06:04.6129138Z E       AssertionError: Launcher regression tests require zsh; no install is attempted.
2026-12-01T00:06:04.6137718Z >       assert self.zsh is not None, 'Launcher regression tests require zsh; no install is attempted.'
2026-12-01T00:06:04.6138439Z E       AssertionError: Launcher regression tests require zsh; no install is attempted.
2026-12-01T00:06:04.6146666Z >       assert self.zsh is not None, 'Launcher regression tests require zsh; no install is attempted.'
2026-12-01T00:06:04.6147472Z E       AssertionError: Launcher regression tests require zsh; no install is attempted.
2026-12-01T00:06:04.6155626Z >       assert self.zsh is not None, 'Launcher regression tests require zsh; no install is attempted.'
2026-12-01T00:06:04.6156311Z E       AssertionError: Launcher regression tests require zsh; no install is attempted.
2026-12-01T00:06:04.6164295Z >       assert self.zsh is not None, 'Launcher regression tests require zsh; no install is attempted.'
2026-12-01T00:06:04.6165021Z E       AssertionError: Launcher regression tests require zsh; no install is attempted.
2026-12-01T00:06:04.6173007Z >       assert self.zsh is not None, 'Launcher regression tests require zsh; no install is attempted.'
2026-12-01T00:06:04.6173682Z E       AssertionError: Launcher regression tests require zsh; no install is attempted.
2026-12-01T00:06:04.6181516Z >       assert self.zsh is not None, 'Launcher regression tests require zsh; no install is attempted.'
2026-12-01T00:06:04.6182496Z E       AssertionError: Launcher regression tests require zsh; no install is attempted.
2026-12-01T00:06:04.9068067Z ERROR tests/test_launcher.py::test_fresh_setup_uses_python312_and_locked_dependencies - AssertionError: Launcher regression tests require zsh; no install is attempted.
2026-12-01T00:06:04.9070249Z ERROR tests/test_launcher.py::test_missing_python312_does_not_silently_use_python3 - AssertionError: Launcher regression tests require zsh; no install is attempted.
2026-12-01T00:06:04.9072690Z ERROR tests/test_launcher.py::test_missing_lock_does_not_silently_install_ranged_dependencies - AssertionError: Launcher regression tests require zsh; no install is attempted.
2026-12-01T00:06:04.9075155Z ERROR tests/test_launcher.py::test_existing_environment_is_reused_without_python312_lock_or_node - AssertionError: Launcher regression tests require zsh; no install is attempted.
2026-12-01T00:06:04.9077376Z ERROR tests/test_launcher.py::test_failed_install_requires_explicit_repair_before_next_launch - AssertionError: Launcher regression tests require zsh; no install is attempted.
2026-12-01T00:06:04.9079934Z ERROR tests/test_launcher.py::test_incomplete_existing_environment_stops_before_build_or_launch - AssertionError: Launcher regression tests require zsh; no install is attempted.
2026-12-01T00:06:04.9082263Z ERROR tests/test_launcher.py::test_missing_frontend_is_built_before_launch - AssertionError: Launcher regression tests require zsh; no install is attempted.
2026-12-01T00:06:04.9084314Z ERROR tests/test_launcher.py::test_failed_frontend_install_stops_before_launch - AssertionError: Launcher regression tests require zsh; no install is attempted.
2026-12-01T00:06:04.9086023Z 754 passed, 1 warning, 8 errors in 54.85s
2026-12-01T00:06:05.6227066Z ##[error]Process completed with exit code 1.
```

