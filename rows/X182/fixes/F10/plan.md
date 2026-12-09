# X182-F10 fix plan: an unsolved longitudinal score reads experimental

Rev 1. Finding: [X182-F10](../../../../external-review/library-audit-2026-12-06/findings/X182-F10.md)
(blocker, witness X164 q03). Precedent: X150-F6 (`../F6-X150/`), the point-treatment score
condition. Builds on main after X164-F3 (cleverly-tmle #1093) merges; it touches the bootstrap fast
path, not the label, so the two do not overlap.

## Rule

The longitudinal score report already carries the verdict: `LongitudinalScoreRow.passed` is
`converged and relative_score <= tolerance` at `DEFAULT_TOLERANCE` (1e-3), a conjunction its
docstring defends (a failed Newton step with a small residual must not pass). A fit whose report
fails anywhere is not the targeted estimator any row measured, whatever its key says, so it reads
experimental. This is the longitudinal form of X150-F6 and reuses its condition machinery
(`with_score_condition`, `SCORE_OPENING`, `SCORE_ALTERNATIVE`).

The key stays as it is. Under relative stopping a walk that reaches `tol` is the default estimator
(the submodel loss is concave in the coefficient), so recording the bound would demote converged
fits for nothing. The verdict, not the key, catches the short walk, which is what the module
docstring claimed and now does.

## Mechanism

- `validation/longitudinal.py`: `_fitted_scores(data, scaler, msm, repeats, *, tolerance)` builds
  the same `LongitudinalScoreDiagnostics` as `score_equations()` from the parts of a fit before the
  result exists (`_FittedDraws` stands in for the result), so the label and the report cannot
  disagree.
- `_support.py`: `longitudinal_score_reason(check)` returns `None` when every row passes, else one
  sentence: the unsolved nodes (at most a few named, then a count), the largest relative score
  against the tolerance, how many of them stopped before converging, and the advice.
- `longitudinal/estimator.py`: `_with_score_verdict` runs right after the draws are fitted and
  before any reader of the classification (replicate stamping, the median over draws, the
  jackknife and replicate refits, the band, the bootstrap, `record_fit`). One verdict over every
  draw: a repeated fit whose second draw fails reads experimental even though the median takes the
  first draw's support record. Each draw's estimates and the unprojected levels are restamped with
  `_support_of` (policy-weighted estimates keep `policy=True` when there is no working model).
- Only `_estimator == "tmle"` fits a fluctuation: SDR, IPSI and the sequential baselines have no
  score rows and are left alone. The report is built without a fallback: a fit whose report
  cannot be built raises rather than keep a label nothing checked.
- Docstrings: `_option_support.py` module text and `_stopping_options` say the short walk is
  caught by the score condition (X150-F6 point, X182-F10 longitudinal).

## Tests (`tests/unit/test_longitudinal_score_label.py`)

- Default q03 fit: report passes, every estimate `supported`, no score sentence.
- `step_bound=1e-4`: report fails, estimate moves by more than 0.01, every estimate
  `experimental` with the sentence (tolerance, non-convergence, node named).
- The band carries the sentence once; the bootstrap fit reads the same label with the sentence
  once; save and load keep label and reason.
- Deliberate mutation: a verdict that never fails restores `supported` on the bounded fit.
- SDR is untouched (`_with_score_verdict` returns its inputs).
- Sweep: 912 targeted longitudinal, MSM, policy, survival C-TMLE, bootstrap and support-label
  tests; no ordinary fit is relabelled (one unrelated failure, `threads_per_fit` repeat witness,
  is red on main and fixed by cleverly-tmle #1088).

## Study moved

None. No registered study ran a fit whose score report fails (each passes its gate at the default
tolerance), so no verdict moves; the change only demotes fits outside every row.
