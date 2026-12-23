# X313 development pilot, 2026-12-23

Library: cleverly-tmle `fc29f27c` (0.2.12). Seeds are the pilot's own (roots 313 and 3131). Development only: no draw here may
support a registered claim.

| file | what it is |
| --- | --- |
| `collect.py`, `collect_wide.py` | fit, and save each clustered arm estimate's per-cluster pieces |
| `fresh.py` | the laws of the plan's section 5, with exact truths, and their fits. `site24k` is `site24` with the true propensity |
| `scales.py` | redraws each data set for the treated share and mean outcome that put a residual part on the curve's scale |
| `read.py` | every candidate rule on the same saved fits |
| `sizing.py`, `sizing.txt` | gate pass probabilities for the plan's rule and each control |
| `correlation.py`, `correlation.txt` | normal cluster totals with independent and with fully shared rows |
| `table-study-laws.txt`, `table-wide.txt`, `table-fresh-laws.txt` | the readings |
| `exact-check.txt` | the closed form of the level against the shipped base variance, by brute force |

A table cell reads coverage / root-mean-square SE over the SD / median width over the uncorrected normal interval. The
candidates are `base` (no factor), `U` (the plan's factor with today's reference df), `U+closed` (df of the deciding clusters), `U+exact`
(Bell-McCaffrey df of the reported form), `U+min` (**the plan's rule**, the smaller of the two) and `U+minarm` (the smallest df over the arms). `c` is today's
cluster count of the arm, and today's floor is `c` = 2.

**Audit.** `read.py` rebuilds the shipped base variance from the saved pieces, fold-evaluated fits included. No
cell differs by more than 1e-6 (a miss prints `AUDIT`).

**Which draws chose the rule.** The factor was chosen on laws of `few_cluster_point_estimands` and `sparse_arm_support` and then read on the first five laws of
`fresh.py`. Those five also corrected the df: review 1 found that the ATT, PAR and PAF residuals were not on the curve's scale. The smaller of the two df was chosen on theory and
`correlation.py`, before `siteu`, `fold15` and `insample14` were read. So only those three laws are fresh for the final rule. The registered study draws
everything again.

A delete-one-cluster refit of the fluctuation was read in revision 1 and rejected. Its columns are in the table of commit `d7020ce6`.
