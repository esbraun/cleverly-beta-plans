# X163 progress

## Current state

- State: fixes in flight; C6 scale cells not yet run (X145 harness is on main, route probes/ltmle_route.py smoke-tested).
- Branches: plans `claude/project-thread-tv7w2e`; code `claude/project-thread-tv7w2e` (PR #1009: F4, F6, F7), `claude/x163-f1` (PR #1014: F1), `claude/x163-minors` (F2, F5; built on x163-f1; review 1 running, PR after #1014 merges).
- Open PRs: cleverly-tmle #1009 and #1014 (both reviewed; waiting on CI, then admin merge).
- Running jobs: none outside the session.
- Open decisions: none.
- Findings: F1 (#1014), F4 (#1009, threshold max(lower, 5/(sqrt(n_eff) ln n_eff))), F6 and F7 (#1009), F2 and F5 (minors branch; F5 refuses Kish < 3 in the shared weight intake, which also covers X151's point crash), F3 (X149's).
- Next step: merge #1009 and #1014 on green CI; open the minors PR after its review; run scale cells R0 (100k x 100, L0), R1 (CatBoost, likely a runner brief) and the n/p ladders; write rows/X137/audit-evidence-X163.md; TRACKER row.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: promises.md, probes p01 to p13, coverage.md and findings X163-F1 to F3 written.
- 2026-12-06: findings review 1 (findings-review-1.md): F1-F3 confirmed (F1 amended, F3 moved to shared inference), F4 and F5 added; fix-table entries X163-F4, X163-F1.
- 2026-12-06: F4 fix (#1009) with F6 and F7 folded in; three implementation reviews. F1 fix (#1014), two reviews. F2/F5 on claude/x163-minors.
