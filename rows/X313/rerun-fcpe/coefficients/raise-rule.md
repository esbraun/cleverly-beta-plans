# X313: reading the coefficient entries of `few-cluster-point-estimands` on today's code

Written 2026-12-28, before the refits below were read. Only 30 draws of every cell, and 1,000 draws of six stacked fits, had been read. They showed that something moves, and that is why this rule exists.

**Why.** The finished rerun ran at `ffde0a0dd2e9`, before X319, X332, X336 and X339. No estimate moves on today's main. Nine of the 14 kinds of fit give the recorded numbers to the last digit. The five others:

| options | what moved | reading |
| --- | --- | --- |
| `msm_*`, `projection_*` | X319 and X336: wider standard errors, other degrees of freedom, and no interval where fewer than 3 clusters decide a coefficient | the study counts a hidden interval as a miss, so a count that passed in the record may not pass now: read by this rule |
| `learned_rule` | X332: the covariance between folds, added to the variance | the interval only widens, so coverage only rises. Read for width alone |

This is the case of X54 S-l3 ([its rule](../../../X54/raise-rule-l3.md)), with more draws. Each refit takes one fit alone, so it costs about 0.05 CPU seconds a draw.

**Refits.** The committed seeds of the property stream, on today's code, for the 385 coefficient fits at a count at or above the package's entry (`refit.py`).

1. Replicates 0 to 999 of every fit. A cell passes here only if all hold:
   - `B - U >= 0.90`. `B` is the cell's committed lower coverage bound. `U` is the 99% Jeffreys upper end of the share of draws whose interval is hidden now. Widening is given no credit.
   - The committed upper bound of the SE ratio, times the upper 99% end of the paired SE change on the audit draws, is at most 1.20. Where that fails, the 1,000 draws' own upper end is read.
   - The IID control keeps the clause it needs on a licensed law.
2. Every fit with a cell that does not pass runs all 8,000 replicates. Its rows then replace the committed ones, and the study's own rule reads them.

**Entry.** The study's `routes` reads the record with those rows replaced. The package entry is the larger of the entry now and that reading. An entry never goes down. The record, its verdicts and its measured floors do not change.

**Follow-up.** The study stays in `reruns-pending.md` for these coefficients, with the changes of X356 and X359 to the `DRTMLE` projection. Their declared rerun may lower an entry again.
