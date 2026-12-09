# X152 progress

## Current state

- State: audit in progress (thread "Work through unclaimed audit rows"), pinned cleverly-tmle
  main `7f92b9e2`. Probes p00-p09 done (`probes/`); R0 scale cells done
  (`probes/scale/records/R0-table.md`: all under thresholds).
- Findings: F1 (provisional minor, complete-outcome `ey_obs` fits 20 learners; R1 decides),
  F2 (blocker, CDE intermediate level coding; fix PR cleverly-tmle #1089 on branch
  `claude/project-thread-beu2vb`, implementation review 1 remediated), F3 (minor, all-zero
  outcome raw sklearn error).
- Branches: cleverly-tmle `claude/project-thread-beu2vb` (F2 fix, PR #1089); plans
  `claude/project-thread-beu2vb`.
- Running jobs: R1 cells need a runner (`brief-scale-R1.md`), requested from the coordinator.
- Open decisions: none.
- Next step: merge #1089 after review 2 and green CI; promises.md (C1), probes for TrialATE,
  backdoor/explicit adjustment, `utils/bounds.py`, Monte Carlo smoke, tutorials; coverage.md;
  findings review.
- Scratch: `/tmp/audit-X152` (R0 outputs; delete at row end).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-09: claimed; probes p00-p09; F2 blocker filed and fixed in #1089; F1, F3 filed; R0
  cells read; R1 runner brief written.
