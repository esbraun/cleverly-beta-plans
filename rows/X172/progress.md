# X172 progress

## Current state

- State: fixing, with scale cells running. Findings F1 to F10 (F1, F2, F10 major; F3 to F9 minor;
  F6(b) folded into F10). F10 came from X163's notebook check (NCO in the adjustment set).
- Branches: plans `claude/project-thread-hl16lg`; cleverly-tmle `claude/project-thread-hl16lg`
  (F2 fix: 3 commits on main 7fec4e78, worktree /home/user/x172-wt).
- F2: plan reviewed (review 1 folded in), code, tests and docs done; implementation review
  running; then PR, merge.
- F1 (revision 2: `negative_control_learner=` plus preflight refusal) and F10 (refuse for every
  kind plus a Wald guard): plans written, plan review running. One PR for both after F2 merges.
- Running jobs: scale cells R0 (default, each test, sampled) and the n ladder at L0, local, via
  the X145 harness (`probes/scale/refute_route.py`, specs in scratch). CatBoost R1 cells go to a
  runner brief.
- Open decisions: none.
- Next step: merge F2; F1/F10 PR; R1 runner brief; `rows/X143/audit-evidence-X172.md`; minors PR
  (F3 to F9).
- Scratch: `/tmp/audit-X172` (harness specs and cells).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: promises.md (C1) written; probes p01 to p05 run (doc example, hand statistics, refit counts, arguments, checkpoints).
- 2026-12-06: probes p06 to p12 (family sweep, labels, smoke, design draws, edge inputs); findings F1 to F9; coverage.md.
- 2026-12-06: findings review 1 (F1 to F9 confirmed; F2 corrected; gaps closed by p13 or given verdicts in coverage.md).
- 2026-12-06: F1/F2 plan review 1 (F2 approvable after witness fixes, applied; F1 revised to rev 2). F2 code on cleverly-tmle branch. F10 filed. Scale route written; R0 and n-ladder cells started.
