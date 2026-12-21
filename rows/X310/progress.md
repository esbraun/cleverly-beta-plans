# X310 progress

## Current state

- State: plan phase done. Plan rev 5 (`rows/X310/plan.md`) passed plan review 5 clean after four
  remediated rounds (reviews 1-5 beside it, each with its remediation table). Next phase: the
  pilot (plan section 5.1), which is descriptive and gates nothing.
- Branches: plans `claude/project-thread-u9am08` (plans PR #1870, merged with the plan). No
  cleverly-tmle branch yet; the declaration branch will be `claude/x310-two-fold`.
- Open PRs: none after #1870 merges.
- Running jobs: none. Scratch: none.
- Open decisions: none for Eric yet. A card goes to him only if the gated study finds a K defect
  (plan section 1, Q2: recommend X165's option B).
- Next step: write the pilot driver in `rows/X310/pilot/` against cleverly-tmle main (pin the
  commit), covering plan 5 "Laws and arms", "Libraries", "Rate reading", "Fits per draw" (pilot
  column) and 5.1 items 1-7 plus the per-record output; smoke it here with two draws per
  estimator x arm (time each fit, including k2_r11 on a few draws); then write a mechanical
  Sonnet runner brief (guide/studies.md "Runner briefs": keepalive with tools/wait_run.py,
  checkpoint pushes to a `-ckpt` branch, Scratch line) with placement from the smoke's rate, and
  ask the coordinator for the runner(s). R = 300 draws per estimator x arm at n = 500.

## Log

One dated entry per step, newest last.

- 2026-12-21: row opened.
- 2026-12-21: plan rev 1.
- 2026-12-21: plan review 1 (revise); plan rev 2.
- 2026-12-21: plan review 2 (revise); plan rev 3.
- 2026-12-21: plan review 3 (revise); plan rev 4.
- 2026-12-21: plan review 4 (revise); plan rev 5.
- 2026-12-21: plan review 5 clean (implement); minors folded.
