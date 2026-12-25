# X327 Plain SNMM intervals and the SNMM model check

Fix · priority not set: the coordinator or Eric ranks it · found by the X319 plan and its reviews

## Evidence

Code at cleverly-tmle `f82cf47f`, `src/cleverly/longitudinal/structural.py`.

- *Interval.* X231 corrected the curve of an unclustered SNMM for leverage and gave it a t reference. `docs/technical-reference/structural-dynamic-effects.md` records coverage of 0.93 for two coefficients of a binary outcome that rest on six or more rows, with that t. No study measures a binary outcome. The correction is the equal-weight case, so it is only partial with unequal weights.
- *Model check.* `_wald_pvalue` (line 1609) reads a chi-square, or a Hotelling law at one df. The X319 reviews found that such a joint test over-rejects a true null on projections: 8.4% at 5 terms and 12.3% at 8 on ordinary fits of 60 clusters of 20 (nominal 5%), and up to 27.3% in the pilot with thin terms (X319's pilot). Nobody has measured the SNMM's check.

- *Rows that are zero by algebra.* Found by the [X137 equivalence run](x137/report.md), severity S3. `_carrying_curve` in `src/cleverly/inference/influence.py` counts the rows where the influence curve is not exactly 0, and `satterthwaite_df` reads that count. For the intercept of a blip with a binary modifier, the curve is zero by algebra on the rows with the modifier at 1. Rounding leaves 177 to 592 of those rows, in the fits checked, at about 1e-16 of the largest term, so they are counted. The degrees of freedom then depend on rounding noise and read low: 1032.9 and 1030.8 on one estimate under two row orders inside `GLM.fit`, and 1098.3 when only rows above 1e-12 of the largest term count. At 2,000 units the interval's multiplier moves by up to 4.8e-5 relative between two versions of the code and by up to 1.5e-4 under a row permutation. In the thin cells of `snmm-near-floor` at 500 units, today's intervals are up to 0.15% wider than with the threshold, so the error found so far is small and conservative. Rounding-level rows also appear in the curves of regimen contrasts, such as `ate_regimen[r01 vs r00]`. The function serves every estimator, so the fix, a relative threshold, needs its own check of which other curves it moves. X319 (cleverly-tmle #1316) does not change this rule.

## First step

X319 is merged ([PR 1316](https://github.com/esbraun/cleverly-tmle/pull/1316), [the rule](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/inference.md#leverage-of-a-projection-coefficient)). It adds the shared module with the general correction, its deciding df and the joint reference. Measure both on the SNMM and plan.

## Acceptance criteria

- An SNMM coefficient near the cell floor covers near 0.95, or carries a label that says why not.
- The degrees of freedom of a plain SNMM estimate do not move under a row permutation, beyond rounding.
- The model check holds its level with several contrasts, dense and thin.
- `snmm-near-floor` gates today's rule. The plan says whether it reruns.
