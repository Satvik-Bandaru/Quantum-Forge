# Verified macOS download and GitHub delivery — 2026-11-30

P2/P3 are active in the existing local lab. All original saved records remain unchanged. A real browser Bell run completed, saved and reopened from History; see ACTIVATION.md. GitHub feature branch `codex/mp0-engineering-hardening` was pushed from `1c89b4a` to `9f007d3`, without force or main-branch changes. The running application code is unchanged by subsequent CI/documentation commits.

## Extracted archive verification

Initial verified P3 archive: `releases/Quantum-Forge-Nexus-Lab-macOS-2026-11-30-p3.zip`. Clean source `97ff7f0f78ca89b7a6048afa382686c87c0b9815`; 714 payload files;45,824,138 bytes; SHA-256 `a4c68faf4e000ddb45ef4cee77aeb5f7c8eaaafcdf41fb4c3752c309187b093e`.

The packager and an independent review verified CRC/inventory, payload SHA-256, Unix modes, executable launcher, image/model assets and exclusions. No user database, installed dependencies, .env or Git metadata is included. All 714 extracted payload hashes matched before testing.

Complete regression was then executed FROM the extracted package, using existing dependencies and its own temporary server/database:

```sh
QF_REGRESSION_ARTIFACTS="$EVIDENCE/package-regression" bash scripts/check-regression.sh
```

Actual output: **960 Python tests passed in54.83 s**, zero JUnit failures/errors/skips; TypeScript passed; Vite built in **5.82 s**; **51 browser tests passed in2.7 min**; script exit0. Existing dependency checks also passed. All16 rebuilt frontend files are identical to those in the ZIP. Only the browser tests' documented screenshot/evidence outputs changed inside the disposable extracted copy; original historical evidence was untouched. `package-regression-complete.log`, `package-after-tests.json` and the package-regression folder retain the evidence.

The previous November30 archive is preserved exactly:44,250,164 bytes; SHA-256 `2165d8029c1a23767fa0a5f2fdadc75f3c6c9f12f2d38347b75a576c8c5fdba4`.

## GitHub CI correction

The previous GitHub run `46542059165` failed with8 launcher setup errors because the Ubuntu runner lacked zsh;754 other Python tests passed. Fetched evidence is in `ci-prior-failure.md`. Commit `9f007d3` adds zsh to the hosted runner only. Application dependencies, tests and local machine packages are unchanged. The corrected run `46578467378` is being observed; its hosted test result is not implied by the local passes above.

A final `-p3-complete.zip` may be built from this documentation checkpoint to include the CI correction and delivery ledger. Its own PACKAGE-MANIFEST.json and adjacent checksum identify the precise payload/commit. Application code, tests, assets and dependency manifests must match the fully tested archive; only CI setup and documentation may differ. This does not warrant repeating unchanged scientific tests.

## Use and limits

Extract the entire archive and double-click start.command. Python3.12 and internet for initial Python package installation are required. The interface is prebuilt; Node is not required for normal use. This is an unsigned source distribution, not a standalone signed .app. A completely fresh network installation was not tested locally; existing installed dependencies were reused. The launcher reuses a healthy service on8777, so stop another running copy before testing a different extracted version. The owner's live service was left running.

No physical hardware, paid services, new science modules or schema migrations were introduced. Future science expansion is outside this engineering delivery.
