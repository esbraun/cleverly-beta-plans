# X177 progress

## Current state

- State: audit probes, scale cells, coverage and findings F1-F5 written; findings review next.
- Branches: plans `claude/project-thread-cv1ur3`.
- Open PRs: none.
- Running jobs: none. Scratch: /tmp/audit-X177 (deleted at the end of the audit).
- Open decisions: none.
- Next step: findings review (fresh subagent, review model), then fix-table entry for F4 (major) and the minors PR (F1, F2, F3, F5).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed (thread "Audit positivity, truncation and balance (X177)").
- 2026-12-07: promises.md, probes p01-p09, scale cells (X143 evidence), coverage.md; findings X177-F1 to F5 (F4 major, the rest minor).
- 2026-12-07: findings review 1 (rows/X177/findings-review-1.md): F1-F5 confirmed; F4 understated (105 s default call at n = 300k, m = 6; cost model 2x-16x); F3 reworded; new F6 (DEFAULT_GAMMA_GRID). Remediated in the finding files and coverage.
- 2026-12-07: findings review 2: one major (F4's prototype claim had no committed probe; now `probes/review2/fastpass.py`) and six minors (line numbers, F2 severity reason, coverage rows); all remediated.
