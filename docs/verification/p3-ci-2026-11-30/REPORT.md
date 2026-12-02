# Camera-test synchronization follow-up

Delivery review: 2026-12-02. The measurements below were produced during the continuing November 30 verification session; no historical result is relabeled as a new run.

## Confirmed hosted failure

GitHub run 46579134647 at source 06f3592 passed 960 Python tests (52.50 s) and the production build (6.47 s), then passed 50 browser tests and failed one. All five real equipment mesh clicks, close-up navigation, keyboard walking and drag checks passed. Only the final reset-camera assertion timed out after 5,000 ms: expected `3.500,3.150,8.350`, received the intermediate position `3.029,3.071,7.849`. See hosted-red.log and the retained GitHub workflow artifact.

The existing camera flight advances by at most 0.05 simulation seconds per frame over a 0.56-second transition. A software renderer can therefore take longer than five wall-clock seconds. This is a test synchronization correction, not a product rendering-performance improvement.

## Minimal change and controlled reproduction

Only the two camera destination polls in frontend/tests/main-lab.spec.ts receive a 30,000 ms timeout. Expected positions, tolerances, all five raycast selections, first-motion checks, walking, dragging and the overall test timeout are unchanged. There are no retries, skipped tests, reduced-motion overrides, application changes or new dependencies.

In a disposable source copy, a diagnostic requestAnimationFrame wrapper delayed callbacks by 600 ms immediately before reset. With the original five-second wait, the existing exact-position assertion failed at `2.571,2.994,7.363` (9.2 s test duration). With only the scoped timeout changes, the same probe passed (11.4 s test / 12.5 s runner). The diagnostic injection is preserved in slow-reset-probe.ts.txt and was removed from the copy before the complete regression. Production code never included it. Independent review approved the actual diff with no blockers.

## Complete local regression

Executed from `.venv/p3-ci-check/Quantum-Forge-Nexus-Lab`, with existing dependencies, its own temporary service/database and a new evidence directory:

```sh
QF_REGRESSION_ARTIFACTS="$REPO/docs/verification/p3-ci-2026-11-30/local-regression" bash scripts/check-regression.sh
```

Actual result: exit 0; **960 Python tests passed in 51.82 s**, zero JUnit errors/failures/skips; TypeScript passed; Vite built in **6.50 s**; **51 browser tests passed in 2.3 min**. The camera interaction test passed in 4.0 s. Installed dependency checks passed. Existing warning messages remain visible in the logs.

All 124 selected application/test inputs matched the original checkout before and after execution. Every rebuilt frontend payload file is identical to the installed frontend build. Live service, user databases and original historical screenshot/evidence files were not modified by this verification. input-manifest.json and local-regression-complete.log preserve the measured evidence.

## Publication checkpoint

This report records the pre-publication local verification. The corrected source must pass a new GitHub workflow before hosted CI is called green. A final archive must identify the exact corrected commit in PACKAGE-MANIFEST.json, pass payload/hash/mode checks, and retain earlier downloads. See the branch's latest workflow result and the release-side verification JSON for the final delivery result.

No additional laboratory, science model, database migration or live restart is part of this test-only follow-up. Existing P2/P3 behavior and model limitations are unchanged.
