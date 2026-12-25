# X310 round 2, stage 1: `TMLE` at its present standard error

Read 2026-12-25 at the run commit `5c34d8f9` ([reading](round-2-stage-1.json)): the seven controls and the first looks of `tmle:cs` (12,000 draws) and `tmle:ad`
(5,000), 1,204 chunks and 105 CPU-h on four cloud machines. No fit failed or was withheld. All seven controls return their declared verdict.

| | `tmle:cs`, two folds | `tmle:cs`, five folds | `tmle:ad`, two folds | `tmle:ad`, five folds |
| --- | --- | --- | --- | --- |
| excess error variance (margin 0.04) | 0.071, **defect** | 0.005, pass | 0.133, **defect** | 0.016, pass (upper bound 0.0399) |
| shift in SD of the ten-fold error (margin 0.10) | 0.001, pass | -0.002, pass | -0.094, undetermined | -0.012, pass |
| blow-up | pass | pass | pass | pass |
| coverage (ten folds: 0.955 and 0.966) | 0.948 | 0.954 | 0.949 | 0.964 |
| coverage clause | covers | | under-covers (loss 0.017, margin 0.01) | |
| SE ratio | 0.98 | 1.02 | 0.99 | 1.04 |

**`tmle:cs` is done:** at two folds its excess is a defect and its coverage clause covers.

**Five folds pass every gate in both cells.** A first verdict stands, so no later look can change it. In `tmle:ad` the pass is a close one: the upper bound is 0.0399 against a margin of
0.04. The page should print the estimate and bound of the second look beside it.

**`TMLE`'s line at two folds can no longer change either.** The under-covering clause of `tmle:ad` stands, and that is "K defect". Round 1 read "not shown to cover" at the
earlier standard error. The clause compares with ten folds: the two-fold interval itself covers at 0.949.

**Calibration.** `tmle:ad` reads *over-conservative* at ten and five folds (SE ratio 1.05 and 1.04). The declaration expected that at the first look, and its route holds.

**Next.** The two-fold shift of `tmle:ad` is open, so the declared second look runs: 35,000 more draws at all three fold counts ([brief 9](../runner-brief-9.md)). No other stop is
allowed. It cannot change the lines above. It settles the shift, reads the calibration again, and makes the close five-fold estimate about 2.8 times as precise. The study waits for briefs 6 and 7 anyway.
