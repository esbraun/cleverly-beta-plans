# X165-F10 pilot gate review (2026-12-10)

Runner stopped at the pilot gate as declared: `sizing.json` rule `review`, no departed group,
binding groups already extended to 2,000 kept fits, family final pass 0.173 at the 12,000 cap.
Results: cleverly-tmle `claude/x165-f10` at 72c69eba, `tests/canonical/snmm_cell_floor/{tune,pilot}`,
code pin 561b3cd6. Pilot cost 10.3 CPU-h, 240 family cells, no failures that stop the run.

## What binds

Only the two-fold arms. Pooled shipped coverage by arm (all laws, n, bands):

| arm | n = 500 | n = 2,000 | worst (law) |
| --- | --- | --- | --- |
| glm_k1 | 0.952 | 0.948 | 0.948 (additive) |
| glm_k10 | 0.951 | 0.949 | 0.947 (product) |
| spline_k10 | 0.948 | 0.947 | 0.944 (balanced) |
| glm_k2 | 0.935 | 0.940 | 0.927 (balanced) |
| spline_k2 | 0.930 | 0.941 | 0.928 (balanced) |

The one-fold and ten-fold arms are calibrated in every band from [5, 10) up (no pooled group below
0.944). The two-fold shortfall does not close with information inside the candidate range:
glm_k2 reads 0.933 / 0.935 / 0.942 / 0.942 in bands 5-10 / 6-12 / 8-16 / 10-20, spline_k2 0.931 /
0.934 / 0.938 / 0.940. No K in {5, 6, 8, 10} passes the family, so the declared rule cannot choose a
floor (study doc: "If K is 10 or none passes, the plan returns to review").

## Why: the variance, not the floor

Same draws (common random numbers), paired kept fits:

| pair, n = 500 | true SD of error | mean reported SE | median df | coverage |
| --- | --- | --- | --- | --- |
| glm_k2 / glm_k10 | 0.359 / 0.345 | 0.325 / 0.325 | 16.5 / 16.2 | 0.942 / 0.953 |
| spline_k2 / spline_k10 | 0.650 / 0.367 | 0.357 / 0.334 | 16.1 / 16.1 | 0.933 / 0.949 |

(n = 2,000 the same direction: glm 0.341/0.334 against SE 0.305 both; spline 0.355/0.338.)
Two-fold fits on the same data have a larger true spread, while the reported SE and the
Satterthwaite df match ten-fold. The influence-function variance does not carry the extra
nuisance-estimation noise of fitting each fold on half the rows. Robust scale of z (MAD) is 1.09
for glm_k10 against 1.18 for spline_k2 at n = 500, so it is a scale shortfall, not only a few
outliers. The `t` at `k_eff - 1` descriptive column covers about 0.945 to 0.954 on two-fold arms,
because its smaller df happens to widen enough; it has no derivation and is not a fix.

So the cell floor is settled for the one- and ten-fold arms (K = 5 would pass on this pilot), and
the two-fold arms show a separate defect: the shipped interval undercovers when nuisances are
cross-fitted on two folds with thin cells (k_eff below 20). `n_folds = 2` is not the default (10)
but is a documented option, and appears in the class docstring example.

## Proposal (card to Eric)

Split within the row:

1. **F10 (floor).** Restrict the floor family to the arms the floor governs (`glm_k1`, `glm_k10`,
   `spline_k10`), keep the two-fold arms read and reported in every cell, red with owner F10b,
   and run the primary sized by the pooled rule on those arms. A post-pilot change to the family
   is a declaration change, so it goes through an Opus design review before the primary runs.
2. **F10b (two-fold variance).** New fix in X165: diagnose and fix the interval under few-fold
   cross-fitting in thin cells (candidates: a cross-fit variance term that carries the
   between-fold spread of the fold estimates, a floor read on training-fold `k_eff`, or a
   refusal for `n_folds < 5` below a training-fold floor). Opus plan and review, then a study
   gated on the two-fold arms. Check whether other cross-fitted estimators share it.

Alternatives: keep the two-fold arms in the family and hold F10 until F10b lands; or refuse
`n_folds = 2` in thin cells now (cheaper, but removes a working option rather than fixing it).
