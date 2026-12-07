# X172 progress

## Current state

- State: fixing. Scale audit done (R0, n ladder, R1 all pass; default class slow, not a finding;
  plans #1402 and this PR). Findings F1 to F10 (F1, F2, F10 major; F3 to F9 minor; F6(b) folded
  into F10).
- Branches: plans `claude/project-thread-hl16lg`; cleverly-tmle `claude/project-thread-hl16lg`
  (F2, PR #1011) and `claude/x172-f1-f10` (F1 and F10, built on F2; worktree /home/user/x172-wt,
  F2 worktree /home/user/x172-f2).
- F2: PR #1011 open, implementation review clean, docs waivers added for the memory-budget entry;
  waiting on CI, then merge.
- F1 and F10: code, tests, docs and implementation review done on `claude/x172-f1-f10`. PR after
  #1011 merges (merge main in first, rerun targeted tests).
- Running jobs: none. R1 table is on plans branch `claude/x172-r1-runner` (9d94700a).
- Open decisions: none.
- Next step: merge #1011; F1/F10 PR; minors PR (F3 to F9).
- Scratch: `/tmp/audit-X172` (harness specs and cells).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: promises.md (C1) written; probes p01 to p05 run (doc example, hand statistics, refit counts, arguments, checkpoints).
- 2026-12-06: probes p06 to p12 (family sweep, labels, smoke, design draws, edge inputs); findings F1 to F9; coverage.md.
- 2026-12-06: findings review 1 (F1 to F9 confirmed; F2 corrected; gaps closed by p13 or given verdicts in coverage.md).
- 2026-12-06: F1/F2 plan review 1 (F2 approvable after witness fixes, applied; F1 revised to rev 2). F2 code on cleverly-tmle branch. F10 filed. Scale route written; R0 and n-ladder cells started.
- 2026-12-06: F2 PR #1011 opened. F1 (rev 3) and F10 (rev 2) plans re-reviewed and implemented on claude/x172-f1-f10. R0 cells ran LOADED; nco cell hit F1 at scale.
- 2026-12-07: R0 and n-ladder evidence (plans #1402); R1 CatBoost cells reported (2.8 h default, 1.5 h sampled, counts equal plan, 1.76 GB peak); evidence and coverage updated.
