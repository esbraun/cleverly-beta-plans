# X314 independent solver documentation review

Reviewed the library diff `613d6582743..37d99ae85a8` against the implementation at
`37d99ae85a8` and [root remediation](root-remedy.md). Static review only.

**One minor correction before publication. No blocker or major.** In
`docs/technical-reference/dr-tmle/targeting.md:438`, replace the sentence about
`n_iter` with "The `n_iter` field records the configured Newton iteration limit
and excludes recovery work." In `src/cleverly/fluctuation/mechanism.py:489`,
`solve_mechanism` sets the field to `max_iter`. The bounded updates preserve it
through `replace`. Even a skipped zero design can report 50 with no Newton steps
(`fluctuation/iterative.py`, `_newton_logistic` early return).

The remaining edits agree with the paths checked.

- `fluctuation/mechanism.py` distinguishes the skipped design's full-sample
  divisor from Newton's total weight. It checks warm and hybrid endpoints
  directly and keeps the last valid endpoint on a recovery miss. The strict
  1% rule describes that endpoint. The likelihood, curvature and carry wording
  matches the selected branch.
- `fluctuation/_bounded_root.py` uses unit total mass and positive-weight
  column scales, checks the mapped score and adds the gradient check for a
  failed free step. The description of directional searches and coupled
  updates allows for flat stretches and exhaustion.
- `estimators/targeting.py` uses the recording indicator, arm weights and
  ceiling immediately below one for observation fits. The distinction between
  frozen and restated scores is warranted. `estimators/iptw.py` applies the
  fitted coefficients to bounded fold predictions before refitting and
  reassessing the relative score. The revised D2 qualification is warranted.

This review leaves the existing hold unchanged. The final documentation
impact review and assessment of registered evidence remain separate.

## Response

Minor 1 adopted at 93376101877. The field records the configured limit.
