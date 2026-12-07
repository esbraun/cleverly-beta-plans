# X178-F3 fix plan: score rows in the outcome's units

Finding: [X178-F3](../../../../external-review/library-audit-2026-12-06/findings/X178-F3.md).
Code branch: `claude/project-thread-h6som5`, the same PR as F1, F2 and the minors.

## The defect

`score_check` (`validation/score.py:651-760`) compares `fluctuation.score_norm`, and the
`(mechanism)` and `(reduced)` rows' scores, against `threshold = tolerance * se / sqrt(n)`. The
scores are computed on the outcome rescaled to [0, 1] by `nuisance.scaler` (span
`scaler.range`), the bar is in the outcome's units. The declared-rule branch already multiplies
by the span (`_rule_bar`), and the longitudinal check does too (`validation/longitudinal.py:1329`).
The score of `(Y - a) / span` is the outcome-unit score over `span`, so the conversion is exactly
a multiplication by `span` (the shift `a` cancels in a residual).

## Change

1. In the default (relative) branch of each of the three row kinds, multiply the score and its
   `score_initial` by `span` before the comparison and in the reported row; the bar stays the
   outcome-unit `threshold`. The rule branches are already in outcome units; check each of
   `_rule_bar` and `_ratio_bar` and leave them. A binary outcome has `span == 1`, so its rows are
   byte for byte unchanged.
2. Review 1 confirmed every converted score is linear in the rescaled residual (fluctuation,
   IPSI and DR-TMLE mechanism, reduced and missing-outcome equations), and that `_rule_bar` and
   `_ratio_bar` are already in outcome units.
3. `Fluctuation.score_norm` and `FoldFluctuation.score_norm` docstrings say the score is on the
   rescaled outcome. The effect-curve `score_norm` reports (`_pooled_targeting.py`,
   `targeting_curves.py`) are out of scope (they compare against no outcome-unit bar).
4. Docs: `docs/technical-reference/validation-methods.md` "Score equations" already states
   the intended behaviour; add one sentence that the solver works on the rescaled outcome and
   the check converts its score to the outcome's units.

## Tests (`tests/unit/test_score_check_units.py`, new, library tier)

- units witness (`p13`): continuous ATE, one-step targeting, outcome times c for c in
  {1e-5, 1, 1e5}: the verdict is the same at every c, and at c = 1e-5 `score_equations`,
  `validate()` and `assess()` read passed (failed before the fix).
- exact identity (R13) on each fit, continuous DR-TMLE included at a span far from 1: every
  fluctuation, `(mechanism)` and `(reduced)` row's score equals its record's score times
  `scaler.range`.
- loose-direction witness: a deliberate mutation (the record's rescaled score set to twice the
  bar over the span at span 1.4e6) fails the row; before the fix it passed.
- binary outcome: rows equal the pre-fix rows exactly (control that span 1 changes nothing).

## Study impact

None (review 1 R12): the DR-TMLE canonicals are binary (span 1), `drtmle_foldwise.py` checks
finiteness only, and `canonical_properties.py` and `cvtmle_properties.py` read the unitless
`relative_score_norm`. `study moved: none`. Also run the summary-fidelity tests and the
`point_treatment_tmle` and `cross_fitting` notebook cells (`-m slow`), which render score rows.
