# X163 progress

## Current state

- State: F1 merged (#1014), F4/F6/F7 merged (#1009); F2/F5 in #1020 (reviewed, CI). L0 scale cells done and pass. CatBoost cells wait on two runners.
- Branches: plans `claude/project-thread-tv7w2e`; code `claude/x163-minors` (#1020).
- Open PRs: cleverly-tmle #1020; the plans PR for this step.
- Running jobs: runners A (R1, threads) and B (R2, default) under rows/X163/brief-scale-L1.md once started; they push to plans branches claude/x163-scale-A and -B.
- Open decisions: none.
- Next step: merge #1020 on green; read the runner tables into rows/X137/audit-evidence-X163.md and coverage C6 (usability class); close the row when the fixes are merged and C6 is read.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: promises.md, probes p01 to p13, coverage.md and findings X163-F1 to F3 written.
- 2026-12-06: findings review 1 (findings-review-1.md): F1-F3 confirmed (F1 amended, F3 moved to shared inference), F4 and F5 added; fix-table entries X163-F4, X163-F1.
- 2026-12-06: F4 fix (#1009) with F6 and F7 folded in; three implementation reviews. F1 fix (#1014), two reviews. F2/F5 on claude/x163-minors.
- 2026-12-07: #1014 and #1009 merged; #1020 opened; L0 scale cells pass; runner brief pinned at b90d68cc.
