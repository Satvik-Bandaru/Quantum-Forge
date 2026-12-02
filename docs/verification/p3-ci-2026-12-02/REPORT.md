# Final camera-test synchronization review — 2026-12-02

GitHub run 46955661453 at d86a2d2 passed **960 Python tests in 54.03 s** and the production build in **6.49 s**. The repaired equipment raycast/camera navigation test passed in 21.0 s. A separate camera close-up poll in the Bell workflow still used the default five-second deadline and failed while moving: expected absolute z-distance below 0.01, received 0.504. That workflow had already passed its actual Python submission, completed-result, sampled-count and ideal-probability assertions. The hosted total was 50 browser passes and one failure. hosted-red.log retains the exact failure; GitHub's live step status lagged behind execution, so the completed log is authoritative.

The remaining destination poll now uses the same bounded 30-second wait. Its target z=3.34 and tolerance 0.01 are unchanged. A source search confirms these are the three camera-destination polls; first-motion checks retain their previous deadline. All Bell scientific and History assertions remain unchanged. Independent review approved the one-line option plus comment; no production code, numerical model, global timeout, retry policy or dependency changed.

## Fresh local verification

The updated test was copied into the existing disposable source-matched checkout. Its diagnostic slow-frame injection had already been removed. The build and complete browser suite used an independent temporary database/service, leaving the user's live process/data and historical evidence untouched:

```sh
npm --prefix frontend run build
npm --prefix frontend run test:ui
```

Actual result: both commands exit 0; TypeScript passed, **Vite 2.91 s**, **51 browser tests passed in 2.1 min**. Bell workflow passed in 3.5 s and equipment navigation in 3.6 s. The temporary Bell run `9e5eb41a-5c06-45b9-9bb0-e932caa43b5a` returned 1,024 shots with 00=526 and 11=498, then reopened from History after reload. Result JSON and screenshot are retained here. Existing warning output remains in build/browser logs.

The 960-test Python result above is from the completed hosted run before this final test-only option, not a new local Python invocation. Python code, tests, dependencies and application build remain unchanged. The next hosted workflow reruns the complete regression for the exact published commit.

## Delivery verification

The final archive must use the corrected clean source commit, preserve earlier archives, and match the verified application/test/build inputs. PACKAGE-MANIFEST.json and its checksum identify the payload. The release-side verification records the archive comparison and the actual final hosted workflow result. This report deliberately records measured pre-publication evidence rather than predicting that result.

This completes the bounded P2/P3 delivery follow-up when hosted verification passes. No additional laboratory, schema migration, live restart, hardware connection or paid service is introduced.
