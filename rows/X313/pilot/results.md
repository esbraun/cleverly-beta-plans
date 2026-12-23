# X313 development pilot, 2026-12-23

Library: cleverly-tmle `fc29f27c` (0.2.12). Seeds are the pilot's own (roots 313 and 3131). Development only: no draw here may
support a registered claim.

| file | what it is |
| --- | --- |
| `collect.py`, `collect_wide.py` | fit, and save each clustered arm estimate's per-cluster pieces |
| `fresh.py` | the laws of the plan's section 5, with exact truths, and their fits |
| `read.py` | every candidate rule on the same saved fits |
| `sizing.py`, `sizing.txt` | gate pass probabilities and the width at the count floor |
| `att_df.py` | df candidates of the ATT |
| `table-study-laws.txt`, `table-wide.txt`, `table-fresh-laws.txt` | the readings |
| `exact-check.txt` | the closed form of the plan's section 2 against the shipped base variance, by brute force |

A table cell reads coverage / root-mean-square SE over the SD / median width over the uncorrected normal interval. The
candidates are `base` (no factor), `U` (the factor of the plan alone), `U+d` (with the new df below 40 deciding clusters
only), `U+dall` (**the plan's rule**) and `loo+d` (a delete-one-cluster refit of the fluctuation). `c` is today's
cluster count of the arm, and today's floor is `c` = 2.

**Audit.** `read.py` rebuilds the shipped base variance from the saved pieces on every fit that is not fold-evaluated. No
cell differs by more than 1e-6 (a miss prints `AUDIT`).

**Which draws chose the rule.** The first two tables use laws of `few_cluster_point_estimands` and `sparse_arm_support`,
and the rule was chosen on them. The rule was then read on `fresh.py`. One thing changed after that reading: the plug-in part's
working share, from rows to squared averaging mass. It leaves equal clusters unchanged except on the ATT, and moves
no ATE or arm-mean coverage by more than 0.002 on any law. ATT coverage rises by up to 0.009 on the few-cluster laws and by 0.002 or less on the fresh ones.
