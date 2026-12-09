# X152 progress

## Current state

- State: audit in progress (thread "Work through unclaimed audit rows"), pinned cleverly-tmle
  main `7f92b9e2`. Probes p00-p14 done (`probes/`); R0 scale cells done
  (`probes/scale/records/R0-table.md`: all under thresholds); Monte Carlo smoke p11 passes;
  tutorials pass; [coverage.md](coverage.md) written.
- Findings: F1 (provisional minor, complete-outcome `ey_obs` fits 20 learners; R1 decides),
  F2 (blocker, CDE intermediate level coding; fix PR cleverly-tmle #1089, three implementation
  reviews, no open findings; waiting on CI), F3 (minor, all-zero outcome raw sklearn error).
- Branches: cleverly-tmle `claude/project-thread-beu2vb` (F2 fix, PR #1089); plans
  `claude/project-thread-beu2vb`.
- Running jobs: R1 cells need a runner (`brief-scale-R1.md`), requested from the coordinator.
- Open decisions: none.
- Next step: merge #1089 on green CI; findings review (fresh Opus subagent); read R1 results,
  settle F1, write `rows/X136/audit-evidence-X152.md`; minors PR (F3, F1); close the row.
- Scratch: `/tmp/audit-X152` (R0 outputs, smoke output; delete at row end).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-09: claimed; probes p00-p09; F2 blocker filed and fixed in #1089; F1, F3 filed; R0
  cells read; R1 runner brief written.
- 2026-12-09: promises (36), probes p10-p14, smoke and tutorials pass; coverage.md.
