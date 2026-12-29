# X313: reading the coefficient entries of `few-cluster-point-estimands` on today's code

Written 2026-12-28, before the refits below were read. Only 30 draws of every cell, and 1,000 draws of six stacked fits, had been read. They showed that something moves, and that is why this rule exists.

**Why.** The finished rerun ran at `ffde0a0dd2e9`, before X319, X332, X336 and X339. No estimate moves on today's main. Nine of the 14 kinds of fit give the recorded numbers to the last digit. The five others:

| options | what moved | reading |
| --- | --- | --- |
| `msm_*`, `projection_*` | X319 and X336: wider standard errors, other degrees of freedom, and no interval where fewer than 3 clusters decide a coefficient | the study counts a hidden interval as a miss, so a count that passed in the record may not pass now: read by this rule |
| `learned_rule` | X332: the covariance between folds, added to the variance | the interval only widens, so coverage only rises. Read for width alone |

This is the case of X54 S-l3 ([its rule](../../../X54/raise-rule-l3.md)), with more draws. Each refit takes one fit alone, so it costs about 0.05 CPU seconds a draw.

**Refits.** The committed seeds of the property stream, on today's code, for the 385 coefficient fits at a count at or above the package's entry (cleverly-tmle `tests/diagnostics/x313_later_code/run.py`).

1. Replicates 0 to 999 of every fit. A cell passes here only if all hold:
   - `B - U >= 0.90`. `B` is the cell's committed lower coverage bound. `U` is the 99% Jeffreys upper end of the share of draws whose interval is hidden now. Widening is given no credit.
   - The committed upper bound of the SE ratio, times the upper 99% end of the paired SE change on the audit draws, is at most 1.20. Where that fails, the 1,000 draws' own upper end is read.
   - The IID control keeps the clause it needs on a licensed law.
2. Every fit with a cell that does not pass runs all 8,000 replicates. Its rows then replace the committed ones, and the study's own rule reads them.

**Entry.** The study's `routes` reads the record with those rows replaced. The package entry is the larger of the entry now and that reading. An entry never goes down. The record, its verdicts and its measured floors do not change.

**Follow-up.** The study stays in `reruns-pending.md` for these coefficients, with the changes of X356 and X359 to the `DRTMLE` projection. Their declared rerun may lower an entry again.

## Departures from the rule as first written

Made on 2026-12-28 and 29. The code is cleverly-tmle `tests/diagnostics/x313_later_code/run.py`.

- **No raise was needed**, so the study does not stay in `reruns-pending.md`. It gets a row in `recorded-before.md`, as `few-cluster-longitudinal-designs` did for X355. X356, X359 and X337 therefore add their own change to that row.
- **`DRTMLE` fits** start at 400 draws (200 after X337, below) and not 1,000, because one costs 2 CPU seconds a draw. Fewer draws make `U` larger, so the test is stricter. A cell that does not pass at 400 is read on more draws until `B - U` or the width test decides. It need not reach 8,000.
- **X333** also postdates the run and moves the estimates of a few log-ratio projection draws at 9 and 10 clusters. The refits ran with it.
- **The width test** scales the committed bound by the change of the mean standard error against the record, and by the change of the spread of the shown estimates. Where the paired change of the mean standard error has a lower upper end, that one is used. The pairs are the 100 audit draws, or refits of the same draws by the code before X337.
- **The first control clause** counts only on a law that licenses it for the estimate, as in the study.
- **Learned rules** are read at 400 draws. The added covariance is cut at zero, so an interval cannot shorten. A cell passes when no draw is withheld and no paired draw loses a hit.
- **The bias clause** is read again only at 8,000 draws.
- **A second way to pass below 8,000 draws**: the lower coverage bound of the refitted draws themselves is at least 0.90, with each withheld interval as a miss. This is the study's own test on fewer draws, so it is stricter. It was added after 1,800 draws of one `DRTMLE` cell showed a coverage of 0.929 and `U` = 0.0305 against a room of 0.0273.
- **X337** merged on 2026-12-29 (cleverly-tmle `15be3f69926`), before this registration. It moves estimates and standard errors of many `DRTMLE` fits. So all 97 `DRTMLE` fits with a cell at or above an entry, of every option, were fitted again on its code, at 200 draws first. The `TMLE` fits were read before X337, which moves them by about 0.0001 standard errors.
- **The width of `DRTMLE`.** A few draws carry very large standard errors, so 200 draws cannot settle the width of a cell near 1.20. Seven such fits were read at 600 draws on both codes and compared draw by draw. The three that stayed undecided ran all 8,000 draws, as step 2 says.
- **What 200 draws do not show.** `B - U` counts withheld intervals, not a `DRTMLE` interval that X337 moves off the truth. No single cell can rule that out on 200 draws. Over all 651 cells, 98 of 91,100 paired draws lose a hit and 143 gain one, and no cell loses more than two net.
