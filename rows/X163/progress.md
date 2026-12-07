# X163 progress

## Current state

- State: F1, F2, F4-F7 merged (#1014, #1009, #1020). F8 fix reviewed on code branch `claude/x163-f8` (SNM dose-target case added after review 2); its PR waits for X150's #1042 (shared `only_classifies`). Scale C6 read: F9 (memory, owners X137 and X136) and F10 (default learners unusable, owner X138) filed.
- Branches: plans `claude/project-thread-tv7w2e`; code `claude/x163-f8`.
- Open PRs: the plans PR for this step; runner B's plans PR #1452.
- Running jobs: none.
- Open decisions: none.
- Next step: when #1042 merges, rebase `claude/x163-f8` onto main, switch to `learners._fitting.only_classifies`, open and merge the F8 PR; then close the row (F9 and F10 stay with their scaling rows).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: promises.md, probes p01 to p13, coverage.md and findings X163-F1 to F3 written.
- 2026-12-06: findings review 1 (findings-review-1.md): F1-F3 confirmed (F1 amended, F3 moved to shared inference), F4 and F5 added; fix-table entries X163-F4, X163-F1.
- 2026-12-06: F4 fix (#1009) with F6 and F7 folded in; three implementation reviews. F1 fix (#1014), two reviews. F2/F5 on claude/x163-minors.
- 2026-12-07: #1014 and #1009 merged; #1020 opened; L0 scale cells pass; runner brief pinned at b90d68cc.
- 2026-12-07: F2/F5 merged (#1020). F8 filed (from X150's review) and fixed on `claude/x163-f8`, two reviews. CatBoost scale cells by runners A (plans #1441) and B (#1452); F9 and F10 filed.
