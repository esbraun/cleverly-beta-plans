# Batch F implementation review 4: the text in `bb847087`

**Verdict: merge.** Every sentence that the commit adds or changes is true.

Counts: 0 blocker, 0 major, 0 minor, 0 nit.

Read: `git show bb847087` in cleverly-tmle, the rest of the "Negative controls" section, the user
guide's control paragraph, and `_control_estimator`'s bounds rule, `_rounding_scale_se` and
`_degenerate_control_reason` in `src/cleverly/validation/refute.py`.

## Verified, no finding

Each fit below has a learner that reproduces the control exactly, at n = 600 on one seed. The point
controls are `W1**2`, `clip(W1, -1, 1)` and the binary `W1 * W2 > 0`.

| fit | result |
| --- | --- |
| point, linear fluctuation, in sample and cross-fitted, all three controls | abs(estimate) at most 2e-16 SD, `z` withheld |
| point, logistic, in sample, continuous, no bounds | estimate 0, `z` withheld |
| point, logistic, continuous with bounds, in sample and cross-fitted | abs(estimate) at most 1e-4 SD, `z` from -1.12 to 0.56, printed |
| point, logistic, binary, in sample and cross-fitted | abs(estimate) at most 1e-4 SD, `z` -0.77 and -0.74, printed |
| panel (`W**2`) and repeated outcome (`W` at every node), in sample, no bounds | estimate 0, `z` withheld |
| the same two, with bounds, 1 and 2 folds | abs(estimate) at most 2e-4, `z` from -0.90 to 1.23, printed |

- **"Ordinary size, which can pass 1.96".** The cross-fitted `W1**2` control has a `z` SD of 0.87 over
  60 seeds, with a largest absolute value of 1.87. None of these passed 1.96. That part rests on
  review 3, which measured 2.74 and 5.3% above 1.96 over 150 seeds.
- **The section.** The bounds rule, the `1e-8` guard, the three-way table and the last sentence on the
  logistic residual agree with the new list and with the code.
- **The user guide.** "An estimate of 0 when the model fits it exactly" and "a control whose standard
  error is only rounding error gets no test statistic" agree with it.

The fast suite and the docs build were not run.
