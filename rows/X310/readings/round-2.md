# X310 round 2: `TMLE` at its present standard error, read in full

Read 2026-12-25 at the run commit `5c34d8f9` ([reading](round-2.json)): [stage 1](round-2-stage-1.md) and the declared second look of `tmle:ad`, 40,000 draws in all. 4,704 chunks. No fit
failed or was withheld, and no unexpected error was recorded. All seven controls return their declared verdict.

**Outcome of `TMLE`: K defect at two folds. Five folds pass every gate in both cells.** Every calibration reading is *calibrated*.

| | `tmle:cs`, two folds | `tmle:cs`, five folds | `tmle:ad`, two folds | `tmle:ad`, five folds |
| --- | --- | --- | --- | --- |
| draws | 12,000 | 12,000 | 40,000 | 40,000 |
| excess error variance (margin 0.04) | 0.071, **defect** | 0.005, pass | 0.131, **defect** | 0.014, pass (upper bound 0.021) |
| shift in SD of the ten-fold error (margin 0.10) | 0.001, pass | -0.002, pass | -0.092, pass | -0.011, pass |
| blow-up | pass | pass | pass | pass |
| coverage (ten folds: 0.955 and 0.963) | 0.948 | 0.954 | 0.947 | 0.961 |
| coverage clause | covers | | under-covers (loss 0.017, SE 0.0007, margin 0.01) | |
| SE ratio (ten folds: 1.02 and 1.04) | 0.98 | 1.02 | 0.98 | 1.04 |

- **The close five-fold pass of stage 1 is firm now.** The upper bound of the excess in `tmle:ad` fell from 0.0399 to 0.021. The verdict was given at the first look, by the declared rule.
- **Under-covers is relative to ten folds.** The two-fold interval covers at 0.947 (99% interval 0.945 to 0.949), just under 0.95, while the ten-fold interval covers at 0.963.
- **The over-conservative reading of the first look did not hold.** The SE ratio at ten folds is 1.045, with a 99% interval of 1.035 to 1.054, inside the band of 0.93 to 1.07.
- No fold reversal was found.

**Against round 1** ([reading](stage-3-tmle.md)), at the earlier standard error: `tmle:cs` passed at two folds and the line was "not shown to cover". Five folds passed then too. Round 2 governs for
the shipped interval.

**Use.** The refusal of one two-fold split stands for `TMLE`, and its advice of five folds is measured at the present standard error. Round 2 has no further run.
