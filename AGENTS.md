# Codex development

Read PROJECT_STATUS.md, ARCHITECTURE.md and README.md before editing. Check status, recent commits and related tests. Use the existing isolated Cloud checkout. Create a worktree only on explicit request. Use codex/dev for Codex, claude/dev for Claude Code and main for reviewed integration. Follow the README synchronization procedure. Preserve dirty files, other branches, running services and local data. Ask before publishing or creating remotes. Never force push or merge automatically into main.

Keep validation in the backend, CPU work in the worker and persistence in the parent. Distinguish analytic predictions from sampled counts. Check units, conservation, limiting cases, deterministic seeds and old history records. Add focused regression coverage for new scientific behavior.

Run the project virtual environment's Python with `-m pytest -q`, run `npm --prefix frontend run build` for UI changes and exercise affected browser workflows. Document evidence and limitations in PROJECT_STATUS.md. Review staged files by name and content. Keep keys, personal data, credentials, environment files and local experiment history out of Git and logs.

Read HANDOFF.md and MASTER_COMPLETION_TRACKER.md before resuming the expansion. Record the method, reproducibility tests and boundaries in SCIENTIFIC_VALIDATION.md and KNOWN_LIMITATIONS.md. Use a temporary database for browser regressions. Never include provider secrets or imported user datasets in Git.
