# X327 Plain SNMM intervals and the SNMM model check

Fix · priority not set: the coordinator or Eric ranks it · found by the X319 plan and its reviews

## Evidence

Code at cleverly-tmle `f82cf47f`, `src/cleverly/longitudinal/structural.py`.

- *Interval.* X231 corrected the curve of an unclustered SNMM for leverage and gave it a t reference. `docs/technical-reference/structural-dynamic-effects.md` records coverage of 0.93 for two coefficients of a binary outcome that rest on six or more rows, with that t. No study measures a binary outcome. The correction is the equal-weight case, so it is only partial with unequal weights.
- *Model check.* `_wald_pvalue` (line 1609) reads a chi-square, or a Hotelling law at one df. The X319 reviews found that such a joint test over-rejects a true null on projections: 8.4% at 5 terms and 12.3% at 8 on ordinary fits of 60 clusters of 20 (nominal 5%), and up to 27.3% in the pilot with thin terms ([results](../X319/pilot/results.md)). Nobody has measured the SNMM's check.

## First step

Wait for [X319](../X319/plan.md) to merge. It adds the shared module with the general correction, its deciding df and the joint reference. Then measure both on the SNMM and plan.

## Acceptance criteria

- An SNMM coefficient near the cell floor covers near 0.95, or carries a label that says why not.
- The model check holds its level with several contrasts, dense and thin.
- `snmm-near-floor` gates today's rule. The plan says whether it reruns.
