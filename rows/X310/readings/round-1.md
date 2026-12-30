# X310 round 1, read in full: `BlipProjection` ends undetermined at two folds

Read 2026-12-30 at the run commit `feec0717` ([reading](round-1.json)): every row of round 1, with the second look of `blip:ad` ([brief 6](../runner-brief-6.md): 1,800
chunks, 860 CPU-h on Google, plans `claude/x310-stage-3-ckpt`, `google-shard-1..15`). No unexpected error. All 18 controls return their declared verdict. Every other
cell, control, reported cell and repeated fit reads exactly as in [stage 2](stage-2.md) and the two notes on the repeats ([1](repeat-tmle-ltmle.md), [2](repeat-sdr-ipsi.md)).

**`BlipProjection`: five folds pass every gate in both cells. Two folds are undetermined.**

| | `blip:cs`, 48,000 draws | `blip:ad`, 24,000 draws |
| --- | --- | --- |
| excess at two folds, five coefficients (margin 0.04) | -0.027 to 0.041, upper bound 0.051, **undetermined** | -0.012 to 0.028, upper bound 0.038, pass |
| excess at five folds | 0.000 to 0.025, upper bound 0.035, pass | -0.011 to 0.012, upper bound 0.023, pass |
| shift, blow-up | pass at both | pass at both |
| coverage, ten folds | 0.919 to 0.947 | 0.941 to 0.951 |
| coverage, five folds | 0.920 to 0.945 | 0.940 to 0.952 |
| coverage, two folds | 0.925 to 0.942 | 0.939 to 0.952 |
| calibration | n defect (the declared route: the A1 coefficients under-cover at n = 500 at every fold count) | calibrated |
| fold reversal | yes, on the A1 intercept | no |

26 of 24,000 draws of `blip:ad` cannot be split into two folds and count as failed.

**Use.** Both looks are spent, so no more draws are allowed. "Undetermined" gives no ground to refuse two folds for `BlipProjection`, and none to extend its support to them. With
adaptive learners two folds pass, and in `blip:cs` two-fold coverage is within 0.005 of ten-fold coverage. Eric's refusal covers the other four estimators and stays that way.

**Outcomes of round 1**

| estimator | two folds | five folds |
| --- | --- | --- |
| `TMLE` ([round 2](round-2.md) governs: K defect) | not shown to cover | pass |
| `LTMLE` | K defect | pass |
| `SequentialDR` | K defect | pass |
| `LongitudinalIPSI` | K defect | pass |
| `BlipProjection` | undetermined | pass |

## Does today's library still give these fits?

Stored draws refitted on cleverly-tmle main at `fcae02df`, with the study's own driver: 50 draws of every `cs` cell and 4 of every `ad` cell, at all fold counts.

| estimator | estimate | standard error |
| --- | --- | --- |
| `SequentialDR`, `LongitudinalIPSI` | same | same |
| `LTMLE` | same to 0.0005 SE | same to 0.0001 |
| `TMLE` | same | the one round 2 was drawn for: the same as in the refit at `6ca18fa2` |
| `BlipProjection` | same in `blip:ad` to 0.0001 SE; moves in `blip:cs`, on one two-fold fit by 0.5 SE | **larger on every fit**: by 2 to 3% in `blip:ad` and 4 to 6% in `blip:cs` on average |

**What the larger standard error does to the reading.** 3,000 stored draws of `blip:cs` were refitted at all fold counts ([numbers](blip-present-se.json); the plan was 12,000
draws and 100 of `blip:ad`, stopped early because the question below was settled and the standard error will change again). The change comes from the leverage correction of
projection coefficients, and perhaps in part from the X337 outcome limit. The median standard error grows by 3.9% at two folds, 3.2% at five and 3.0% at ten.

| paired change of the excess, five coefficients | change | upper bound of the largest (one-sided 95%, each) |
| --- | --- | --- |
| two folds | -0.026 to -0.014 | -0.005 |
| five folds | -0.012 to 0.001 | 0.008 |

- **Five folds still pass.** Their stored upper bound is 0.035 and the margin 0.04. The one coefficient whose change can reach 0.008 has a stored excess of 0.000. The two largest
  stored excesses, 0.025 and 0.019, change by -0.012 and -0.005.
- **Two folds would do better, not worse.** The stored excesses of 0.041 and 0.038 would fall to about 0.02. That is a projection on 3,000 draws, not a reading, so the declared
  outcome stays "undetermined".
- `blip:ad` was compared on 4 draws only: 2.8%, 2.7% and 2.4% larger.

So nothing is rerun. The page prints the outcome with a "Recorded before" row that names this change.

**A known defect shows here too.** On main, 50 of 24,500 split fits (0.2%) report a standard error over 10 times its median, and some over 10,000 times. No stored fit does. This is
X380 (closed, cleverly-tmle #1371), here on 500 independent rows with no clusters. X380's repair will change these standard errors once more.
