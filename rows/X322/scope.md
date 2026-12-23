# X322 Limit placebo and E-value verdicts to unweighted fits

Fix row, found while planning X320 on 2026-12-23 at cleverly-tmle `ac229ecbc`. Priority S1 is proposed, the level of
X320, because the harm is the same: a verdict that rests on evidence from another kind of fit.

## Evidence

A five-fold `TMLE` of a Gaussian outcome with random row weights (n = 2,500, `edge.py pointw` in
`rows/X320/probes/`) reads placebo rung `L2` and `passed=True`. The cell behind the row, T1 of the point refuter
calibration study, fitted no weights. `FitConfiguration.weighted` records the weights correctly on a point fit, but
the point, band and omitted-variable rows leave the scope's `weighted` axis unset, so it covers every value. No
statement is made about the rule's real error rate on weighted fits.

X320 restricts the longitudinal rows and the E-value row for survival fits. This row owns the rest.

## First step

List every row of `VERDICT_EVIDENCE` whose scope leaves `weighted` unset, and read from its study whether any cell ran
weights. Check whether a decision to cover weighted fits is recorded anywhere.

## Acceptance criteria

- A row covers weighted fits only if a passing cell ran them. Other weighted fits keep their numbers, with no verdict
  and the weights named as the reason.
- The containment check fails a row that leaves the axis unset.
- Unweighted controls keep their verdicts. Coordinate the band rows with X264.
