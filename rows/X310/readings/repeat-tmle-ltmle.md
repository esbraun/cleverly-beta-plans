# X310 conditional stage: eleven repeats of the two-fold split, `TMLE` and `LTMLE`

Read 2026-12-24 at the run commit `feec0717`, once at level 0.01, with the driver's `read_conditional` ([numbers](repeat-tmle-ltmle.json)). One two-fold fit with
`repeats=11` against the ten-fold fit on the first-look draws. 140 CPU-h, plans `claude/x310-repeat-ckpt`.

| cell | excess | shift (SE) | coverage | SE ratio | withheld | clean |
| --- | --- | --- | --- | --- | --- | --- |
| `tmle:cs` | -0.08, pass | 0.00, pass | 0.966 | 1.08 | 0 | yes |
| `tmle:ad` | -0.19, pass | -0.10, undetermined | 0.985 | 1.18 | 0 | no |
| `ltmle:cs` | -0.22, -0.24, pass | -0.01, -0.01, pass | 0.983, 0.983 | 1.24, 1.23 | 3.1% | no |
| `ltmle:ad` | -0.12, -0.19, pass | 0.00, -0.01, pass | 0.962, 0.973 | 1.10, 1.15 | 0.1% | yes |

**Repeating the split removes the excess variance**, and the estimate then varies less than one ten-fold fit. Every interval becomes over-conservative.
**It is not a clean repair for either estimator**, because each fails one declared condition in one cell:

- `TMLE` keeps its shift of -0.10 SE against ten folds with adaptive learners. That is a bias of smaller training halves, which averaging over splits does not remove.
- `LTMLE` withholds the standard error of 3.1% of `ltmle:cs` fits, above the 1% bound: eleven splits give eleven chances of an unusable one.

So the alternative that a two-fold refusal names is **five folds**, which pass every gate for both estimators.
