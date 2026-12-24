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
| `cap.py`, `cap.txt` | other caps on the factor |
| `contrast.py`, `contrast.txt` | `att - ate`, whose inputs share rows: the sum of section 2 with and without its bound |
| `att_floor.py`, `att_floor.txt` | the `site24` ATT below the floor, by count: SE, SD, bias and coverage |
| `correlation.py`, `correlation.txt` | normal cluster totals with independent and with fully shared rows |
| `table-study-laws.txt`, `table-wide.txt`, `table-fresh-laws.txt` | the readings |
| `exact-check.txt` | the closed form of the level against the shipped base variance, by brute force |

A table cell reads coverage / root-mean-square SE over the SD / median width over the uncorrected normal interval. `c` is today's
cluster count of the arm, and today's floor is `c` = 2.

| candidate | factor | df |
| --- | --- | --- |
| `shipped` | today's | today's |
| `base` | none | today's reference |
| `U` | on the whole variance | today's reference |
| `U+min` | on the whole variance | the smaller of the exact and the deciding-clusters df (revision 2 of the plan) |
| `R` | on the arm's residual part, never above the largest arm factor | today's reference |
| `R+minarm` | as `R` | the smallest df over the arms |
| `R+exact` | as `R` | the exact df alone |
| `R+min` | as `R` | the smaller of the two (**the plan's rule**) |

**Audit.** `read.py` rebuilds the shipped base variance from the saved pieces, fold-evaluated fits included. No
cell differs by more than 1e-6 (a miss prints `AUDIT`).

**Which draws chose the rule.** The form of the factor was chosen on laws of `few_cluster_point_estimands` and `sparse_arm_support`. Review 1 corrected the scale of the ATT, PAR and PAF residuals. The smaller of the two df was chosen on theory and
`correlation.py`, before `siteu`, `fold15` and `insample14` were read. The factor moved to the residual part after review 2 read `site24`: that is where its `E` is derived, and `site24` showed the cost of doing
otherwise. So no law of `fresh.py` is fresh for every choice. After that move 8,000 more fits each were drawn on `siteu` and `site24`, 4,000 on `fold15` and 2,000 on `site24k`, all counted in the tables. A cap of 3 or 5 was read then and rejected. Review 3 added the bound of the factor and the exact df of the reported form. On the laws of `fresh.py` no fitted estimate moved by more than 0.001 in coverage or 0.003 in SE over SD. In the study laws with few clusters the bound moves coverage by at most 0.008 and SE over SD by at most 0.02.
The registered study draws everything again.

A delete-one-cluster refit of the fluctuation was read in revision 1 and rejected. Its columns are in the table of commit `d7020ce6`.
