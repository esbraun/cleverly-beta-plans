# X159 progress

## Current state

- State: audit at cleverly-tmle main 4e57880a. promises.md (P1-P22), probes p01-p12, coverage.md draft. F1 (blocker, EP label ignores outcome type) fixed in cleverly-tmle #1027 (reviewed clean, based on #1010's branch, merges after #1010). F2 (minor, band below pointwise) filed. EP outcome-types study plan (plan-ep-outcome-types.md) rev 4: design review clean after three rounds. C6 R0 cells done (rerun of LOADED cells in /tmp/audit-X159/cells/*-R0c).
- Scratch: /tmp/audit-X159 (cells, fuzz, smoke results); delete at row end.
- Branches: plans `claude/project-thread-txmphh` (plans PR #1423); cleverly-tmle `claude/project-thread-txmphh` (#1027, worktree /home/user/x159-fix).
- Open PRs: cleverly-tmle #1027, plans #1423.
- Running jobs: R0 reruns (/tmp/audit-X159/run_r0b.sh).
- Open decisions: none.
- Next step: merge #1027 after #1010; ep-outcome-types declaration + design test + pilot on a cleverly-tmle branch; EP fuzz rerun on pinned main; n/p ladders and R1 cells; findings review; minors PR.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed by thread "Audit conditional effects and EP learner (X159)".
- 2026-12-07: probes p01-p06; heterogeneity test level smoke (R = 200, n = 2,000) clean at q = 1, 2, 10, 30 and binary q = 2; X159-F1 filed (EP label ignores outcome type).
