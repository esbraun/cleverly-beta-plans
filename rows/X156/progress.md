# X156 progress

## Current state

- State: auditing (thread "Audit learners, then shift policies (X156)"). Pinned cleverly-tmle
  `4e57880a`. C1-C7 done in [coverage.md](coverage.md); findings X156-F1 to F8 filed; findings
  review 1 done ([findings-review-1.md](findings-review-1.md)) and its required items applied.
- Fixes: F1-F4 (with X157-F1) in cleverly-tmle PR #1034 (CI running). F6 taken by X150 (branch
  `claude/x150-classifier-outcome`). F7 (minor) for X147/X182; F8 (blocker, label) for X182.
- Branches: plans `claude/project-thread-u9vq1a`; cleverly-tmle `claude/x156-contrast-refusal`.
- Running jobs: R1 CatBoost cells in the runner thread "Run X156 scale cells" (brief
  [scale/brief-R1.md](scale/brief-R1.md)); results go to plans branch `claude/x156-r1-runner`.
  Scratch: /tmp/x156 (delete at the end).
- Open decisions: none.
- Next step: merge #1034 on green; read the R1 table into coverage C6 and the X142 evidence;
  then the close-out plans PR (TRACKER fix-table entries for F1, F6, F8).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed by the X146 thread. promises.md, probes p01-p05, findings F1-F5.
- 2026-12-07: C6 R0 cells, X142 evidence, R1 brief; coverage.md; fix PR #1034 (F1-F4, X157-F1).
  Findings review 1: F6 raised to major; F7 and F8 filed; probes p08-p10 and the p03/p05/p06 fixes.
