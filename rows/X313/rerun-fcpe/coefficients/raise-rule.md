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

## What was done instead: a screen

Written on 2026-12-28 and 29, and corrected after the [check of the independent review](../../rerun-independent-review-check.md). The code is cleverly-tmle `tests/diagnostics/x313_later_code/run.py`.

**The reading is a screen, and not a pass of the study's gates.** It supports a row in `recorded-before.md`, whose bar is no strong reason to believe that a passing result is false ("The probe" in method benchmarking). It claims no error rate: some of its rules were set after readings were seen, a cell may pass on either of two bounds, and a cell may be read again on more draws. Only the cells with 8,000 draws were read by the study's own rule.

**Result.** 487 fits, 1,719 cells, all stand. 92 cells were read on all 8,000 draws, with a control width of at most 1.193. No entry was raised, so the study leaves `reruns-pending.md`, as `few-cluster-longitudinal-designs` did for X355. X356 and X359 therefore add their own change to its row in `recorded-before.md`.

How it departs from the rule above:

- **Coverage below 8,000 draws.** `B - U` is gone, because it ignores a shown interval that stops covering. A cell stands when the committed lower bound, less the net share of paired draws that lose their hit, is at least 0.90, or when the lower bound of the new draws alone is. A withheld interval is a miss on both sides.
- **Width below 8,000 draws.** The committed upper bound is scaled by the change of the mean standard error and of the spread of the estimates. The new draws' own upper bound is the other way to pass.
- **At 8,000 draws** the study's own coverage, bias and width rules decide, on the new draws alone.
- **Fits.** X333 and X337 also postdate the run. X337 moves many `DRTMLE` fits, so all 97 `DRTMLE` fits at or above an entry were fitted again on its code (merged as cleverly-tmle `15be3f69926`), at 200 draws first, because one fit costs up to 2 CPU seconds. The `TMLE` fits were read before X337, which moves them by about 0.0001 standard errors on average.
- **Draws.** 7 `DRTMLE` fits were read at 600 draws on both codes, because rare very large standard errors dominate their mean. The three that stayed open ran all 8,000 draws and pass.
- **The first control clause** counts only on a law that licenses it for the estimate, as in the study.
- **Pooled counts** (113 of 84,100 `DRTMLE` pairs lose a hit, 132 gain one) are descriptive. They decide no cell.
