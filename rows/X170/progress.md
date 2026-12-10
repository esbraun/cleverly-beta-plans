# X170 progress

## Current state

- State: audit in progress (thread "Deliver audit row X170"), pinned cleverly-tmle main f29d9f85 (0.2.10).
- Done: p01 identities/invariances at n=2000 (all pass), p02 edge/refusal sweep at n=600.
- Candidate findings: raw crashes on degenerate inputs (no events, empty baseline, n_folds=1, missing column); unvalidated settings (g_bounds<=0, tilt, step_size, tol, empty hazard_library); string covariate crash is X163-F1's residual.
- Branches: plans claude/project-thread-2zn8yw.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Next step: support-label probes (C5), chunked-memory probe, promises.md, scale route, findings files.
- Scratch: /tmp/audit-X170 (cloud session disk; delete at phase end).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-10: audit restarted at f29d9f85; probes law.py, p01, p02 committed.
