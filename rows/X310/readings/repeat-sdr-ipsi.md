# X310 conditional stage: eleven repeats of the two-fold split, `SequentialDR` and `LongitudinalIPSI`

Read 2026-12-27 at the run commit `feec0717`, once at level 0.01, with the driver's `read_conditional` ([numbers](repeat-sdr-ipsi.json)). One two-fold fit with
`repeats=11` against the ten-fold fit on the first-look draws ([brief 7](../runner-brief-7.md)). 996 chunks and 558 CPU-h on the laptop, plans `claude/x310-repeat-ckpt`,
`ckpt/x310-repeat/laptop`. No unexpected error. With it, the conditional stage of round 1 is complete ([`TMLE` and `LTMLE`](repeat-tmle-ltmle.md)).

| cell | excess | shift | coverage | SE ratio | withheld | clean |
| --- | --- | --- | --- | --- | --- | --- |
| `sdr:cs` | -0.24, -0.25, pass | -0.01, -0.01, pass | 0.985, 0.981 | 1.26, 1.24 | 5.8% | **no** |
| `sdr:ad` | -0.15, -0.20, pass | 0.00, -0.03, pass | 0.970, 0.972 | 1.11, 1.17 | 0.2% | yes |
| `ipsi:cs` | -0.09, -0.13, pass | 0.01, 0.02, pass | 0.966, 0.961 | 1.07, 1.09 | 1.2%, not shown to exceed 1% | yes |
| `ipsi:ad` | -0.02, -0.06, pass | 0.02, 0.04, pass | 0.952, 0.955 | 1.02, 1.04 | 0 | yes |

- **`LongitudinalIPSI`: eleven repeats are a clean repair of two folds** in both cells.
- **`SequentialDR`: not a clean repair.** All gates pass and the intervals over-cover. But 5.8% of the `sdr:cs` fits report no standard error, above the 1% bound. One split withholds 0.6%, and
  eleven splits give eleven chances of an unusable one, as for `LTMLE`.
- Two of 5,000 draws of `sdr:ad` cannot be split into two folds and count as failed.

**What it means for the refusal.** Nothing changes. The library refuses one split of two to four folds and runs two or more distinct splits. In no cell of the four estimators did
eleven repeats show excess variance or lose coverage. The failures are an interval that is not reported, which the user sees, and `TMLE`'s undetermined shift. The refusal keeps
naming five folds, the one alternative that passes for all four estimators. Limits that the page must state: two to ten splits were never measured, repeated intervals are
mostly wider than needed, and `TMLE`'s repeats were read at its earlier standard error.
