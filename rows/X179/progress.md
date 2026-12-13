# X179 progress

## Current state

- State: auditing (claimed 2026-12-07 by the thread "Audit nuisance validation tools").
- Branches: plans `claude/x179-audit`; cleverly-tmle `claude/project-thread-hl16lg` (#1076,
  untracks `catboost_info/`, a coordinator-assigned chore, not an X179 fix).
- Open PRs: plans #1474 (claim, promises, probes, findings F1 to F3); cleverly-tmle #1076.
- Findings filed: F1 (major, time: default swaps refit the default library 3 times, ~365x the
  fit, plan counts refits only), F2 (minor: default GLM swap always fails on the classifier
  ratio route), F3 (major, label: pass-shaped outputs; censored PIT half taken by X131 on
  `claude/x131c-on21` 39c185dd, learner `flagged=False` half stays here).
- Running jobs: p05 history-check memory ladder (n 30k, 300k at p 100; p 300 at 100k), output
  appended to `results/p05_100k_x100.txt`. At R0 the history check (and `plan_only`, which
  runs it) adds 1.15 GB over the fit, about 14 copies of X: likely F4 (memory) once the ladder
  is read.
- Scale so far at R0 (100k x 100, logistic nuisances, 4 cores): fit 4.3 s; nuisance_models and
  inverse_weight_calibration 5 s, no extra memory; drift 63.5 s (20 refits); GLM swaps 159 s;
  history 10 s.
- Open decisions: none.
- Next step: read the p05 ladder and file F4; density checks (P23, P24) on a dose fit; P10, P11
  (assess() and reassignment refusals); coverage.md; findings review (Opus medium); fix table.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed by the X172 thread after X172 closed.
- 2026-12-07: promises.md (P1-P26); probes p01-p05; findings F1-F3 filed; X131 takes the PIT half of F3.
