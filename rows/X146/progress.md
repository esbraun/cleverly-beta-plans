# X146 progress

## Current state

- State: non-scale audit done and reviewed clean (plans #1385). Fixing: X146-F8 and F2 in
  cleverly-tmle #1006 (branch `claude/project-thread-u9vq1a`), X146-F1 and F3 in #1008 (branch
  `claude/x146-input-refusals`); both implementation-reviewed, waiting on CI. F9 belongs to X166
  (g-formula). F7 goes with X148-F6. Minors PR still to write: F4 docs, F5, F6, and a refusal of
  CatBoost `cat_features` (the float matrix carries no categorical column; found in #1008's review).
- C6 scale: X145's harness landed (plans #1387). Route `probes/scale_routes.py`, specs in
  `scale/specs/`. Long cells (CatBoost, LightGBM, 1,000-level category, threads) go to a runner
  under `scale/brief-R1.md` (branch `claude/x146-r1-runner`). Short cells (GLM and screening at
  R0 and R2, the category at R0) and the Super Learner fit count run in this thread.
  Scratch: /tmp/audit-X146 (pilots) and /tmp/audit-X146-R1 (runner).
- C4 fuzzer and C5 cross-check wait for X145's follow-up.
- Open decisions: none.
- Next step: merge #1006 and #1008 on green CI; read the runner's tables; write
  `rows/X138/audit-evidence-X146.md` and the C6 rows of coverage.md.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: promises, probes p01-p10, coverage and findings F1-F7 filed (thread "Audit learners and cross-fitting").
- 2026-12-06: findings reviews 1 and 2; F8, F9 added; probes p11-p15.
- 2026-12-06: fix PRs cleverly-tmle #1006 (F8, F2) and #1008 (F1, F3); scale route, specs and runner brief.
