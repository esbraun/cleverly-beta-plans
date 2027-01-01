# X384 The median over repeated splits leaves out the hidden variance of a policy contrast

Opened on 2026-12-29 from the second challenge round of X334 (`8269e88d63:rows/X334/independent-challenge-rev-17-check.md`). **S1** since 2026-12-30: a repeated fit that reads `supported` covers too little ([below](#supported-cases)). It was S2 while every such fit seen read `experimental`.

## Finding

X334 adds a variance for outcomes that the deciding rows of a policy contrast did not show. With repeated cross-fitting (`repeats` over 1) the report is the median over splits. `median_estimates` in cleverly-tmle `src/cleverly/inference/influence.py` records no components and reads the splits' variances without that part. So nothing is added, while a single split of the same data has it.

| law | fits | the median covers | one split covers |
| --- | ---: | ---: | ---: |
| `two_stochastic`, two treatment nodes, three splits (median.py (`8269e88d63:rows/X334/evidence-review/rev-17/median.py`)) | 400 | .655 | 1.000 |
| `hidden_side`, one node, three splits (median_one_node.py (`8269e88d63:rows/X334/evidence/median_one_node.py`)) | 200 | .82 | at least .98 |

After X334 a flagged median with several nodes says so in its label. With one node it says nothing.

## Supported cases

| repeated fit | covers | repaired by |
| --- | --- | --- |
| `paf` of `TMLE`, 5 folds, 3 splits, a treated side without events ([paf_median.txt](https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/evidence/paf_median.txt)) | .878 of 1,000 fits, .801 of the 613 `supported` ones | [X352](https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/plan.md), which takes complete variances into the median. 1.000 in its trial |
| two policies in `AdaptiveIPTW` with a declared treatment chance, 5 splits ([X396](../X396/scope.md)) | .862 of 600 fits, all `supported` | nobody yet |
| a rule against a static arm in `TMLE`, 3 splits | see the table above | nobody yet. It reads `experimental`: no registered row covers it |

So X352 does not end this row. `AdaptiveIPTW` first needs the added variance on one split (X396), and this row then carries it through the median. X352's form is a candidate for question 2: each split's complete variance, curve and added part, enters the median rule. With one treatment decision it covered .941 to 1.000 at six laws. It was not tried with several.

## Questions

1. Answered: yes ([below](#supported-cases)). The plan still lists every such row.
2. Which form holds: the splits' parts inside the median of the variances, the mean over splits of the part's root (as X334 does for the mean over splits), or the SE times the median factor (400 of 400 covered in one probe, perhaps too wide)?
3. Does the answer differ between one node and several?

It needs X334 merged first, and X396 for `AdaptiveIPTW`.
