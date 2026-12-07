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
2. Confirm, by reading `fluctuation/` and the DR-TMLE reduction code, that `mechanism.score`
   and `reduction.score` are on the rescaled outcome (the `p12` probe shows them constant in c);
   if either is on another scale (a treatment-mechanism score has no outcome units), it keeps
   its own unit and the plan is revised before code.
3. `Fluctuation.score_norm` docstring (`fluctuation/iterative.py:517`, and the sibling at
   `:302`) says the score is on the rescaled outcome; `ScoreCheckRow.score`'s docstring says the
   row reports it in the outcome's units.
4. Docs: `docs/technical-reference/validation-methods.md` "Score equations" already states
   the intended behaviour; add one sentence that the solver works on the rescaled outcome and
   the check converts its score to the outcome's units.

## Tests (`tests/unit/test_score_check_units.py`, new, library tier)

- units witness (`p02`/`p13`): continuous ATE, one-step targeting (`max_iter=1`), outcome times
  c for c in {1e-5, 1, 1e5}: every fluctuation row's score scales as c (ratio to c = 1 within
  1e-6 relative), the verdict is the same at every c, and at c = 1e-5 `score_equations`,
  `validate()` and `assess()` read passed.
- loose-direction witness: a deliberately unsolved fit (`max_iter=0` or a perturbed epsilon,
  whichever the fit API allows without private state) at c = 1e5 fails the fluctuation row;
  before the fix it passed.
- DR-TMLE continuous fit: `(mechanism)` and `(reduced)` rows scale with c (`p12`).
- binary outcome: rows equal the pre-fix rows exactly (control that span 1 changes nothing).

## Study impact

Studies that read score rows: `tests/studies/canonical_drtmle.py` (worst row score, `solver_passed`
from `failure` only), `canonical_multi_arm_drtmle.py`, `drtmle_foldwise.py` (finiteness only),
`cvtmle_properties.py`, `canonical_properties.py`. For each, the implementation step records the
outcome type of every cell: a binary outcome or an outcome already on [0, 1] with span 1 leaves
the recorded numbers unchanged; any cell with a continuous outcome of span other than 1 whose
artifact records a row score or a score verdict is regenerated in this PR. The PR body then
reads `study moved: none` or names each regenerated study.
