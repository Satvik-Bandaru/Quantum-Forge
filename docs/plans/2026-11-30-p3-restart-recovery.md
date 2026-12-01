# P3 restart recovery implementation and delivery plan

> For agentic workers: use test-driven-development and independent review. User has authorized execution and requests notification before critical changes, without repeated permission questions.

**Goal:** Recover all saved queued/running experiments after restart, preserve completed results and the 200-record History display, then deliver the verified P2/P3 changes.

**Architecture:** Keep schema v2 and P2 validators. In one BEGIN IMMEDIATE transaction, page by descending SQLite rowid in fixed-size batches. Fully materialize each SELECT before writing that batch. Use a strict rowid cursor, without arithmetic or OFFSET. Validate every document/cache and only write exact active statuses. Any later failure rolls back all pages. Memory is bounded by batch rows, not bytes; startup work/lock duration remains O(total records).

**Tech Stack:** Existing Python/sqlite3/FastAPI, existing regression tools and packaging script. No new dependencies or schema.

**Spec:** User approved P3, integration, restart, GitHub sync and a refreshed download; provide notice before checkout/database/service/publication changes. Existing user data/evidence must be preserved. P2's typed corruption behavior remains. No scientific feature work.

## Tasks

- [x] Record the P2 baseline (951 Python / 51 browser full regression from the immediately preceding milestone) and freshly rerun focused storage/lifecycle tests.
- [x] Tests first: update the deliberate P2 200-window assertion to require oldest active recovery while retaining inactive/raw/history assertions; add >200/multiple-page, sparse/extreme-rowid, idempotence, late-corruption and late-SQL-failure fixtures. Retain red output.
- [x] Modify only Store._recover_interrupted_runs to bounded keyset batches inside one transaction. No history() change. Run focused tests and independent patch review.
- [x] Run all Python tests, TypeScript/Vite, browser regression and HTTP probes using a fresh disposable source copy. Retain source hashes and evidence; update four status docs and counts, then commit P3 separately.
- [x] Before live integration, announce it. Verify original checkout clean, save a consistent SQLite backup and compare raw saved records. Preflight new Store on a disposable backup copy; stop unsafe activation if historical corruption is discovered without repairing it. Wait for any actual active job before restart.
- [x] Fast-forward the existing feature checkout to verified commits (never force/reset); install the verified UI build, restart only the positively identified lab process, verify health and history preservation. No migration expected.
- [ ] Before publication, announce it. Push verified feature branch updates without force, verify remote SHAs and available CI status. Do not merge into main or alter unrelated work.
- [ ] Generate a uniquely named macOS ZIP using the existing packaging script, preserving earlier archives. Verify inventory/checksum, extract and execute appropriate regression with existing dependencies. Give a direct download link and current startup URL.

## Review focus

- Oldest active records, including negative/zero/minimum rowids, cannot be skipped.
- Completed, failed and unknown-status document/cache bytes stay identical.
- A bad old document/cache or injected write failure rolls back newer-page updates.
- Normal History remains newest200; repeat startup causes no additional writes.
- The all-record preflight can find previously unexamined corruption: preserve and report it, never silently fix or discard it.

## Authorization precedence

The user's current instruction authorizes the above delivery sequence and asks for notification before critical changes. Earlier AGENTS/status-file gates requiring another approval or forbidding a live restart are superseded for this bounded sequence. No unrelated destructive changes, schema changes, dependencies, paid services or external hardware are authorized.
