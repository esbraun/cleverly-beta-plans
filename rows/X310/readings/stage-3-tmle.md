# X310 stage 3, first part: the outcome of `TMLE`

Read 2026-12-23 at the run commit `feec0717` ([reading](stage-3-tmle.json)): everything in [the stage 2 cloud reading](stage-2-cloud.md), with the second
look of `tmle:ad` (20,000 draws in all, 144 CPU-h for the 15,000 new ones). No fit failed.

| `tmle:ad` | ten folds | five folds | two folds |
| --- | --- | --- | --- |
| excess error variance (margin 0.04) | | 0.01, pass | 0.069, **defect** |
| shift in SE (margin 0.10) | | -0.01, pass | -0.094, pass |
| coverage | 0.966 | 0.964 | 0.955 |
| SE ratio | 1.06 | 1.05 | 1.02 |

**Outcome of `TMLE`: not shown to cover, at two folds.** `tmle:cs` passed every gate. With adaptive learners the two-fold defect found at the first look
stands. Its coverage clause stays undetermined: two-fold coverage is 0.0108 (SE 0.0009) below ten-fold coverage, and the clause asks whether the loss is
within 0.01. So the study does not extend `TMLE`'s support to two folds. The interval itself covers at 0.955, so this is a loss of precision against ten
folds, not under-coverage of 0.95.

**Five folds pass every gate** in both cells. Every calibration reading of `TMLE` is *calibrated*: the over-conservative readings of the first look (ratio
1.06) did not hold at 20,000 draws.

**Next.** The declared conditional stage for `TMLE` and `LTMLE`: one two-fold fit with eleven repeats, on the first-look draws
([brief 5](../runner-brief-5.md)). It asks whether repeating the split repairs two folds, to name the refusal's alternative.
