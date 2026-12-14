# X182-F10 fix plan: an unsolved longitudinal score reads experimental

Rev 2 (review 1 remediated: [review-1.md](review-1.md)). Finding: [X182-F10](../../../../external-review/library-audit-2026-12-06/findings/X182-F10.md)
(blocker, witness X164 q03). Precedent: X150-F6 (`../F6-X150/`), the point-treatment score
condition. Builds on main after X164-F3 (cleverly-tmle #1093) merges; it touches the bootstrap fast
path, not the label, so the two do not overlap.

## Rule

A fit whose targeting left a score unsolved is not the targeted estimator any row measured,
whatever its key says, so it reads experimental. This is the longitudinal form of X150-F6 and
reuses its condition machinery (`with_score_condition`, `SCORE_OPENING`, `SCORE_ALTERNATIVE`).

Rev 2 judges each score row by its score alone (`_support._unsolved_row`), matching the point rule:

- under a declared `stopping=` rule, the row is unsolved when its `rule_ratio` exceeds one (the
  point check's `rule_ratio <= 1` bar, `validation/score.py`); the relative tolerance does not
  apply, since a met rule can leave a relative score above 1e-3 (G55 L4: 1.24e-3 at ratio 0.96);
- otherwise, when `|relative_score|` exceeds `tol` (1e-3).

`converged` is not read. A node that solved its score but stopped on another criterion (a
separated cell, a drift loop, a Newton step failure at a tiny residual) is still the targeted fit
that G51, separable-effects and survival-node-bounds measured (review 1, findings 1 and 2).
`LongitudinalScoreRow.passed` keeps its stricter conjunction for the report; the label no longer
reads it. Rows gain a `rule_ratio` field (None without a declared rule); `to_frame` is unchanged.

The key stays as it is. Under relative stopping a walk that reaches `tol` is the default estimator
(the submodel loss is concave in the coefficient), so recording the bound would demote converged
fits for nothing. The verdict, not the key, catches the short walk.

## Mechanism

- `validation/longitudinal.py`: `_fitted_scores(data, scaler, msm, repeats, *, tolerance)` builds
  the same `LongitudinalScoreDiagnostics` as `score_equations()` from the parts of a fit before the
  result exists (`_FittedDraws` stands in for the result), so the label and the report cannot
  disagree.
- `_support.py`: `longitudinal_score_reason(check)` returns `None` when every row passes, else one
  sentence: the unsolved nodes (at most four named, then a count), the largest relative score
  against the tolerance (default-rule rows), the largest rule ratio (declared-rule rows), how many
  of them stopped before converging, and the advice.
- `longitudinal/estimator.py`: `_with_score_verdict` runs right after the draws are fitted and
  before any reader of the classification (replicate stamping, the median over draws, the
  jackknife and replicate refits, the band, the bootstrap, `record_fit`). One verdict over every
  draw: a repeated fit whose second draw fails reads experimental even though the median takes the
  first draw's support record. Each draw's estimates, their contrast `components` (recursively)
  and the unprojected levels are restamped with `_support_of` (policy-weighted estimates keep
  `policy=True` when there is no working model).
- Only `_estimator == "tmle"` fits a fluctuation: SDR, IPSI and the sequential baselines have no
  score rows and are left alone. The report is built without a fallback: a fit whose report
  cannot be built raises rather than keep a label nothing checked.
- Docstrings: `_option_support.py` module text and `_stopping_options` say the short walk is
  caught by the score condition (X150-F6 point, X182-F10 longitudinal).

## Tests (`tests/unit/test_longitudinal_score_label.py`, every-interpreter tier, listed in `EVERY_WITH_STUDY_IMPORTS`)

- Default q03 fit: every estimate `supported`, no score sentence.
- `step_bound=1e-4`: estimate moves by more than 0.01, every estimate `experimental` with the
  sentence (tolerance, stopped, node named).
- The band carries the sentence once; the bootstrap fit reads the same label; save and load keep
  label and reason; contrast components carry the verdict.
- Repeats: a spy shows the verdict sees draws {1, 2} with `n_folds=2, repeats=2`.
- Predicate: a solved row with `converged=False` is solved; a declared rule met at relative score
  above `tol` is solved.
- G55 L4 (`draw_l4(2000, 1002)`, `scaled_var`): relative 1.24e-3, ratio 0.96, stays `supported`;
  mutation that ignores `rule_ratio` flips it to experimental.
- Deliberate mutation: a verdict that never fails restores `supported` on the bounded fit.
- SDR is untouched.
- Sweep: 346 targeted tests (survival DRTMLE, C-TMLE, hazard and longitudinal node bounds,
  separable effects, option-stopping design, tiers) plus the support-label and stopping modules.

## Probes behind "Study moved"

- G55 (`scaled_var`, `sample_size`), 12 seeds each: 0 label flips; L3 stays supported.
- G51 DRTMLE, first 200 draws of `both_1k` and `known_1k`: all `supported`. `both_1k` has 20 of
  200 draws with `converged=False`, worst relative score 9.1e-4 (below `tol`); `known_1k` worst
  9.3e-8. Under rev 1 those 20 draws would have flipped.
- Separable effects and survival node bounds: relative scores at most 2.3e-5, so no flip by
  construction.

## Study moved

None. The change is label-only: no estimate, interval or score moves, and no registered study
artifact records a fit's label. The probes show the registered laws keep their label under the
rev-2 rule. The `both_1k` tail sits close to `tol` (worst 9.1e-4 in 200 draws), so a rare draw of a
G51 user fit may read experimental; that is the same 1e-3 bar the point rule (X150-F6) applies,
and such a fit has an unsolved score by that bar.

## Docs

`settings.md` (`max_iter`, `step_bound`) and `longitudinal-tmle.md` (targeting options at each
node; the hazard walk's stop rule) state the label rule. `reading-output.md` already says a
correction step that stopped before solving its equation reads experimental.

## Implementation review 1 remediation

- Added witnesses for a bounded MSM fit (working-model term rows) and a bounded policy-weighted fit.
- Docstrings and docs now state the score-alone rule, and say the label can differ from the report's `passed`.
- Pre-existing crash fixed on the way: `SurvivalCTMLE` with two regimens on one arm shares one targeting record, filed under the regimen that ran it. On main, `score_equations()` failed for the other regimen. The verdict reads that report inside `fit`, so the crash would have stopped the fit. `_hazard_score_row` now reads the owning regimen's targets. The regression test in `tests/unit/test_survival_ctmle_retention.py` fails without the fix.
