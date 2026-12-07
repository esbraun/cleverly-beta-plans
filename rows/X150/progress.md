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
- Minors PR: cleverly-tmle #1019 MERGED 12-07 (bcaa3232): F1, F2, F3 (engine `simultaneous=None`
  default; explicit True refuses before any learner), F4, F7 (methods-table "yes, see note" and a
  `methods_need` note naming `q_bounds=(lower, upper) or cross_fit=False`), the review remediation
  and three CI rounds (tiny weighted exact-law fixtures now pass an explicit bound; Opus reviewed
  the one tolerance change, sigma^2 rel 1e-3 to 3e-3 at the law's mechanisms).
- X156-F6 (owner X150): cleverly-tmle #1042 (branch `claude/x150-classifier-outcome`, worktree
  /home/user/x150-f6), shared `learners._fitting.refuse_classifier_outcome` / `only_classifies`,
  called by point TMLE, DoseResponseTMLE and MediationTMLE. Opus reviewed and remediated. After
  it merges: tell X154 (ATMLE, X154-F6), X163 (longitudinal, X163-F8) and X156.
- Scale cells all done; F8 (major, n_jobs memory) is in the fix table, owner X136. Plans #1401
  merged the C6 table, F8 and the X136 evidence.
- Tutorials: point-treatment-tmle, cross-fitting and twins-causal-inference all reproduce.
- Next: merge #1042 on green CI; then the row waits on X182's F6 and closes.
