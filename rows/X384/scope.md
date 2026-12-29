# X384 The median over repeated splits leaves out the hidden variance of a policy contrast

Opened on 2026-12-29 from the second challenge round of [X334](../X334/independent-challenge-rev-17-check.md). **S2**: intervals are far too short at laws with a hidden part, and every such fit seen so far reads `experimental`. An S1 would need one that reads `supported`.

## Finding

X334 adds a variance for outcomes that the deciding rows of a policy contrast did not show. With repeated cross-fitting (`repeats` over 1) the report is the median over splits. `median_estimates` in cleverly-tmle `src/cleverly/inference/influence.py` records no components and reads the splits' variances without that part. So nothing is added, while a single split of the same data has it.

| law | fits | the median covers | one split covers |
| --- | ---: | ---: | ---: |
| `two_stochastic`, two treatment nodes, three splits ([median.py](../X334/evidence-review/rev-17/median.py)) | 400 | .655 | 1.000 |
| `hidden_side`, one node, three splits ([median_one_node.py](../X334/evidence/median_one_node.py)) | 200 | .82 | at least .98 |

After X334 a flagged median with several nodes says so in its label. With one node it says nothing.

## Questions

1. Can a repeated fit of a policy contrast read `supported`? List the rows. If one can, this is an S1.
2. Which form holds: the splits' parts inside the median of the variances, the mean over splits of the part's root (as X334 does for the mean over splits), or the SE times the median factor (400 of 400 covered in one probe, perhaps too wide)?
3. Does the answer differ between one node and several?

It needs X334 merged first.
