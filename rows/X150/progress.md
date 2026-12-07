# X150 progress

## Current state

- 2026-12-07: audit phase done; fixing phase. Pinned cleverly-tmle `main`
  7fec4e78 for every measurement. Venv: Python 3.13, `cleverly[dev]` + CatBoost 1.2.10,
  NumPy 2.5.4, pandas 3.1.1, scikit-learn 1.9.1.
- Done: promises.md (C1), probes p00-p25, coverage.md C1-C7, findings X150-F1 to F7 (all minor
  or nit, F5 an alarm handed to X151's declared study), findings review, two tutorials, C6
  cells R0 (default and 14 options), R1, R2 and the n and p ladders, all within thresholds.
  X136 evidence: rows/X136/audit-evidence-X150.md.
- F3 also covers X149's hand-over (late refusal of `simultaneous=True` with repeats, 40 learner
  fits first; p25). F7 also applies to X162 mediation (X145 fuzz). F6 is X182's (owner of
  `_support.py`, accepted 23:35Z); X182 tells X150 when it merges.
- Minors PR: cleverly-tmle #1019 (branch `claude/project-thread-epv1y8`, worktree
  /home/user/x150-minors): F1, F2, F3 (engine `simultaneous=None` default; explicit True refuses
  before any learner), F4, F7 (methods table and question-summary note naming
  `q_bounds=(lower, upper) or cross_fit=False`), seven tutorials re-executed (only that note
  changed; twins reproduced every other output). Implementation review (Opus medium, 12-07):
  nothing blocking; remediated in 02d99ec4 (RieszTMLEMethod passes an unset band through on a
  repeated fit, NumPy scalars accepted, saturation refusal skips ATT/ATC-only fits, six tests
  that read the old True default). CI running.
- Scale cells all done; F8 (major, n_jobs memory) is in the fix table, owner X136. Plans #1401
  merged the C6 table, F8 and the X136 evidence.
- Tutorials: point-treatment-tmle, cross-fitting and twins-causal-inference all reproduce.
- Next: merge #1019 after review and green CI; then the row waits on X182's F6 and closes.
