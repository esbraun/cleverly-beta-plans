# X172 progress

## Current state

- State: fixing, with scale cells pending. Findings F1 to F10 (F1, F2, F10 major; F3 to F9 minor;
  F6(b) folded into F10).
- Branches: plans `claude/project-thread-hl16lg`; cleverly-tmle `claude/project-thread-hl16lg`
  (F2, PR #1011) and `claude/x172-f1-f10` (F1 and F10, built on F2; worktree /home/user/x172-wt,
  F2 worktree /home/user/x172-f2).
- F2: PR #1011 open, implementation review clean (minors applied), waiting on CI, then merge.
- F1 (`negative_control_learner=` plus a preflight refusal) and F10 (exact-degeneracy refusal on
  the default kind plus a rounding-scale Wald guard): plans reviewed twice; code, tests and docs
  done on `claude/x172-f1-f10`; targeted modules green (1943 passed); implementation review
  running. PR after #1011 merges (merge main in first).
- Running jobs: none here. First R0 and n-ladder cells ran LOADED (concurrent tests); rerun them
  on an idle machine (specs in `/tmp/audit-X172/specs`, plus `R0-fit.json` as the plain-fit
  baseline; the nco cell needed a binary control, route fixed). R1 CatBoost cells: brief
  `rows/X172/scale/brief-R1.md`, runner requested from the coordinator.
- Open decisions: none.
- Next step: merge #1011; F1/F10 PR; R0 reruns; `rows/X143/audit-evidence-X172.md`; minors PR
  (F3 to F9).
- Scratch: `/tmp/audit-X172` (harness specs and cells).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: promises.md (C1) written; probes p01 to p05 run (doc example, hand statistics, refit counts, arguments, checkpoints).
- 2026-12-06: probes p06 to p12 (family sweep, labels, smoke, design draws, edge inputs); findings F1 to F9; coverage.md.
- 2026-12-06: findings review 1 (F1 to F9 confirmed; F2 corrected; gaps closed by p13 or given verdicts in coverage.md).
- 2026-12-06: F1/F2 plan review 1 (F2 approvable after witness fixes, applied; F1 revised to rev 2). F2 code on cleverly-tmle branch. F10 filed. Scale route written; R0 and n-ladder cells started.
- 2026-12-06: F2 PR #1011 opened. F1 (rev 3) and F10 (rev 2) plans re-reviewed and implemented on claude/x172-f1-f10. R0 cells ran LOADED; nco cell hit F1 at scale.
