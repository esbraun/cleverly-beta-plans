# X237 plan review 3

**Verdict: amend then implement.** No blocker. Findings 1 and 2 are plan-text and study-table changes. Make
them before the study is declared and before the studied pairs are coded. The width reader, the learner
counts, the learned-rule limit and the texts can start now.

Read: plan rev 3 at plans commit `8cf2639d13c9cf6f1e881e1686920e1c68cf5b91`; code at `4940e26b`. This review
covers the fixes of [review 2](plan-review-2.md) and the text they touched.

Counts: **0 blockers, 2 majors, 5 minors, 1 nit.**

## Runs behind this review

Scripts are in [pilot/review3](pilot/review3), run with `/home/user/cleverly-tmle/.venv/bin/python`, at
most two processes, about 5 minutes in total.

| command | what it does |
| --- | --- |
| `gate.py` | the plan's unit rule on the draws of `T11.in_sample`, `clustered-in-sample-tmle` and the in-sample `T59` cells |
| `lab.py`, `lab2.py` | the support row, label and reason of `T11`, `T59` and `T29.clustered` fits today |
| `sub.py 1500`, `sub2.py 1500`, `sub3.py 1500` | coverage at the row-count limit with cluster-level covariates, gate silent or nearly silent |
| `more.py`, `rare.py` | units from replicate multipliers; how often the gate fires for a rare arm |
| `cells.py` | section 5 cell sizes and pass probabilities |
| `band.py` | a band's reason with a stand-in width sentence |

## Review 2's findings

| finding | resolved | why |
| --- | --- | --- |
| 1 mixed cluster | yes | the gate fires in every pilot 6 draw with one mixed cluster or with switched rows, and the test and mutation are in section 4. The branch where the gate stays silent has no study cell (new finding 1) |
| 2 learned-rule columns | yes | the study class declares 6. An undeclared class is a lower bound that never meets a pair or a learned-rule limit. The 5-covariate case is tested |
| 3 `T12` pair | yes | cell 19 gates the pair, and it names its unit. On 400 draws a count, no 60- or 100-cluster cluster-randomized draw falls outside it (smallest Kish sizes 43.8 and 75.2), and every 40-cluster draw does (mean 32.3), as the plan says. The `T59` pair added beside it is wrong (new finding 2) |
| 4 cell sizes | yes | recomputed below |
| 5 control mechanism | yes | "prior" is declared, and section 2 states the condition |
| 6 two numbers | **partly** | the table reads 65 columns, and review 1's note is corrected. Section 2 still says "54 columns" (new finding 7) |
| 7 refit text | **partly** | the sentence is read from the pair, but the `T59` pair is wrong (new finding 2) |
| 8 replicate units | **partly** | a unit is given, but identical multipliers do not identify it on ordinary files (new finding 3) |
| 9 weighted test | yes | the exact form is used at the wide design |
| 10 dose | yes | the pooled count governs, and a dose is tested |
| 11 one text for two routes | yes | the record is worded per kind in `support_for`. One path needs a line (new finding 4) |

## Major

**1. The row-count branch for clustered fits has no gated cell, and it is the looser branch.** When the gate
is silent, a clustered fit is supported up to .02 columns per *row*. That allows 39 cluster-level covariates on
100 clusters of 20. Cells 15 and 19 are both treated whole, so no study cell reaches this branch. The plan says
"The pilots show no loss beyond it", from 1,000-draw pilots at 50 clusters. Section 2 also gives the reason for
the strict branch as "cluster support goes no further than what was measured", and this branch does not meet
that reason. At the limit, `T12`, logistic outcome model, all 40 columns on 2,000 rows:

| treatment | mechanism | draws | coverage of supported intervals (MCSE) | SE/SD |
| --- | --- | --- | --- | --- |
| by row, probability .5 | logit | 1,500 (`sub2.py`) | .934 (.006) | .947 |
| the same, fresh seed | logit | 1,500 (`sub3.py`) | .946 (.006) | .974 |
| by row, probability .5 | prior | 1,498 (`sub.py`) | .941 (.006) | .990 |
| site probabilities .38 to .62, gate silent in 77% of draws | logit | 1,160 (`sub.py`) | **.928** (.008) | .948 |
| the same, gate silent in 78% | prior | 1,175 (`sub.py`) | .951 (.006) | 1.009 |

The formula gives .945 and .98. These runs do not show a failure: the first two rows pool to .940 (.004). They
also do not show the calibration that every other branch must show, and a sub-gate site effect reads lowest.
*Fix:* add two gated cells at 100 clusters of 20 with 39 cluster-level covariates and a fitted mechanism: one
treated by row, one with site probabilities .38 to .62. The second reports its share on each branch and gates
the intervals that stay supported. Pilot both first. If one fails, use the cluster unit for cluster-level
covariates whatever the gate says. Without the cells, support this branch only up to the 25 covariates the
pilots ran, and say so in the row's limits.

**2. The `T59` pair cannot be right, and the "every gated cell stays supported" test cannot pass.**

- *The unit is wrong.* Under the new replicate line the gate runs on the sampling units. It fires in 80% of
  `A15` draws, 98% of `A31` and 100% of `A63` (`gate.py`, 300 draws a cell), so the unit is clusters. The pair is
  in arm rows, and the plan says that a row pair never answers for clusters. The pair is then almost never read.
- *The number is wrong.* 142 is the *mean* Kish size of the smaller arm. The rule is "no fewer units", and 46%
  of `A15`'s own draws are below 142 (smallest 62.8).
- *Other rows are missing.* The `T59.linearized_in_sample_*` rows rest on the same cells and have no pair. `A31`
  and `A63` pass on arm rows (4/m at most .019 and .012) and fail on units (4 columns on a mean
  of 50 and 102 units in the smaller arm).
- *`T11.in_sample`'s own cells are not covered.* At 10 clusters they fit 3 columns to about 100 rows, a ratio of
  .03, in every draw. The only pair on that row is in clusters.

No label moves today. `lab.py` and `lab2.py` show these fits already experimental for the sparse-arm floor (and,
on `T59`, undeclared bounds). But the planned test "Every gated cell that licenses an in-sample point row stays
supported" fails on them, and the refit sentence would print a false study size.
*Fix:* drop the `T59` pair, and use the "No study measured" sentence there. Word the test as "every gated cell
whose fits are supported on main stays supported", and list `T11` at 10 clusters and the `T59` cells as
exceptions with their reason. State in the `m` table what the smallest arm's `m` is when the gate fires (the
Kish size of that arm's cluster weights), and test `outcome_by_arm=True` on clusters treated whole.

## Minor

**3. Identical multipliers do not identify the sampling unit.** The multiplier is `w_ri / w_i`, so published
weights rounded to two decimals give each row its own value. For a delete-one jackknife with 40 units and 800
rows, `more.py` finds 772 distinct multiplier rows and 40 zero patterns. The fit would then count rows. The
library already resolves the units: `ReplicateWeights.groups` (`data/replicates.py:420`), from `id=` or the
deletion pattern. *Fix:* read `data.replicates.groups`, and test a rounded file.

**4. `band_support` would state the width twice.** It clears `conditions` before it reads the band's own kind,
because each estimate already carries them (`_support.py:5156`). It would not clear a new field. `band.py`: a
`bootstrap_band` then carries the neutral and the "narrow" sentence together. A multiplier band repeats the
sentence whenever an estimate also has another condition, because the join removes only identical whole reasons.
*Fix:* clear `design_width` in the same `replace`, when estimates are given, and test both bands.

**5. The gate's rows are not stated.** `_arms_vary_by_cluster` takes no weights. Its present caller first drops
rows with zero weight mass (`cluster.py:1356`). Section 3 says only "the fit's treatment, clusters and weights".
*Fix:* say that it reads the rows the regression is fitted on (positive weight, outcome and treatment observed),
with cluster codes made contiguous, and add a test in which zero-weight rows alone would make it fire.

**6. `design_width(estimator, data)` cannot see `fits_outcome`.** `classify` receives it on a retarget
(`_support.py:4979`), and a retarget that uses no outcome regression has no width. *Fix:* pass it through.

**7. Section 2 still says "The pilot with 9 covariates and 54 columns covers .902".** Section 0 now gives 65 for
the same pilot. *Fix:* 65.

## Nit

**8.** Nineteen cells, seven controls and the ridge pair at 8,000 are 224,000 fits, not about 210,000.

## Checks

1. *Remediation table:* above.
2. *The gate:* it works for two or more arms, unequal clusters and overlapping indicators. With only singletons
   it returns true and the cluster count is the row count, so nothing changes. It rarely fires for a rare arm
   randomized by row: at most .6% over five designs, the highest at 1% treated in 200 clusters of 20 (`rare.py`).
   Findings 1, 3 and 5 are the gaps.
3. *Pairs and cell 19:* right row, right unit for `T11.in_sample` and `T12`. `T29.clustered` fires the gate in every
   draw, but its study's outcome learner is a "known" class with width 0, so it keeps support. Finding 2 is the gap.
4. *A record instead of a `Refusal`:* no path loses it. `with_score_condition`, the truncation, floor and policy-map
   updates, and the projection check all use `replace`, which keeps the field. The bootstrap summary reads
   `support_for` with its own kind. A retarget, a two-phase or case-control fit, and a projection band after a load
   all call `classify` again. `config.support_conditions` does not hold the record and does not need to. Derived
   contrasts join the stored reasons. Finding 4 is a repeat, not a loss.
5. *Section 5 (`cells.py`):* the share of draws inside .02 is above .9999 for cells 11 (30 columns) and 12 (22), .99999
   for cell 13 (18) and .9966 for cell 14 (7). One more column gives .9976 for cell 11 with lognormal weights, so
   the design test must fix the weight law, and 30 is the safe count. It gives .989, .976 and .508 for the
   others. Cell 10 has 44 columns and 35 distinct ones within an arm. The reader must count distinct ones:
   42 have a covariate power, because each product `A W_j` repeats `W_j` within an arm. The calibration gate passes with
   probability .99995 at SE/SD .98, .996 at .97 and .999 at 1.024. Every gated cell and control can meet its gate.
6. *Pilot 6:* every number quoted in sections 2 and 5 matches `pilot6.txt`. No finding.
7. *Consistency:* findings 1, 2 and 7. No other contradiction found.

## Remediation (rev 4)

| finding | answer | where |
| --- | --- | --- |
| 1 | adopted, with a cap in place of the untested limit: .20 columns per cluster when the gate is silent. [Pilot 7](pilot/pilot7.txt) reads .946 to .949 there, and cells 20 and 21 gate it for both ways of treating | 2, 3, 4, 5 |
| 2 | adopted. The `T59` pair is gone, the test is limited to fits supported on main, and the smallest arm's unit is stated | 2, 3, 4 |
| 3 to 7 | adopted | 2; 3 and 4; 3 and 4; 3; 2 |
| 8 | adopted | 5 |
