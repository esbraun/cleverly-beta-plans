# X150 progress

## Current state

- 2026-12-06 23:55Z: audit phase nearly done; fixing phase started. Pinned cleverly-tmle `main`
  7fec4e78 for every measurement. Venv: Python 3.13, `cleverly[dev]` + CatBoost 1.2.10,
  NumPy 2.5.4, pandas 3.1.1, scikit-learn 1.9.1.
- Done: promises.md (C1), probes p00-p25, coverage.md C1-C7, findings X150-F1 to F7 (all minor
  or nit, F5 an alarm handed to X151's declared study), findings review, two tutorials, C6
  cells R0 (default and 14 options), R1, R2 and the n and p ladders, all within thresholds.
  X136 evidence: rows/X136/audit-evidence-X150.md.
- F3 also covers X149's hand-over (late refusal of `simultaneous=True` with repeats, 40 learner
  fits first; p25). F7 also applies to X162 mediation (X145 fuzz). F6 is X182's (owner of
  `_support.py`, accepted 23:35Z); X182 tells X150 when it merges.
- Minors PR: cleverly-tmle branch `claude/project-thread-epv1y8` (worktree, not the pinned
  checkout) has F1 (named refusals for g_bounds, q_bounds, submodel_alpha, alpha), F2 (refuse a
  saturated auto bound under weights), F3 (`simultaneous=None` default on the engine: a repeated
  fit skips the band with a summary line; explicit True refuses before any learner), F4
  (docstring), F7 (methods table names `q_bounds=(lower, upper) or cross_fit=False`). Targeted
  tests not yet run (the machine was measuring); then docs_impact, PR, CI, merge.
- Running: the R1 thread-limit cells, then R1 three-arm and continuous cells (harness, scratch
  /tmp/audit-X150). The stopped runner's branch claude/x150-scale-ckpt is ignored.
- Next: record those cells in coverage C6 and the X136 file; twins tutorial; targeted tests and
  the minors PR; plans PR; summary to the coordinator. The row stays open ("fixing") until the
  minors PR and X182's F6 merge.
