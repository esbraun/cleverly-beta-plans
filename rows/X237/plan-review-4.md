# X237 plan review 4

**Verdict: amend then implement.** No blocker. Finding 1 is a one-line change to how a spline is counted. Make it
before the width reader is coded. The cap itself holds up. Everything else is text, a test list or a study
declaration.

Read: plan rev 4 at plans commit `367cfc7612ea484ff1b0be3043754bb851fc5a1c`; code at `4940e26b`. This review covers
the fixes of [review 3](plan-review-3.md) and what they touched.

Counts: **0 blockers, 1 major, 5 minors, 1 nit.**

## Runs behind this review

The scripts and their main outputs are in [pilot/review4](pilot/review4). They ran with
`/home/user/cleverly-tmle/.venv/bin/python`.

| script | what it does |
| --- | --- |
| `sweep.py`, `manual.py`, `pipe.py` | one draw of the primary fit of the licensing studies of in-sample point rows, and of many of them at 500 rows: input columns, Kish size, smallest arm, main's label |
| `spline.py` | the five in-sample `T49` and `T50` cells: columns within an arm, main's label |
| `crt.py`, `why.py`, `small.py` | the unit rule with the cap on the clustered studies' draws, their labels on main, and the `T59` labels |
| `het.py 1000`, `few.py 2000` | coverage at the cap when the effect varies by cluster, for `ate`, `ey1` and `ey0`, at 10 to 100 clusters |

## Review 3's findings

| finding | resolved | why |
| --- | --- | --- |
| 1 row-count branch | yes | the .20 cap, with pilot 7 behind it and cells 20 and 21 in front. The reason text, the cell 21 gate and the law need a line each (findings 2, 4 and 5) |
| 2 `T59` pair, evidence test | **partly** | the pair is gone, and the `T59` claim is true. The reworded test still cannot pass, on another row (finding 1), and its exception list is incomplete (finding 3) |
| 3 replicate units | yes | `data.replicates.groups` exists at `data/replicates.py:420`, and each source of it resolves a unit |
| 4 band | yes | `band_support` clears `conditions` at `_support.py:5156`, as cited |
| 5 gate's rows | yes | stated and tested |
| 6 `fits_outcome` | yes | `classify` has it |
| 7, 8 numbers | yes | 65. Thirty cells and controls at 8,000 make 240,000 |

## Major

**1. The gated in-sample cells of `T49` and `T50` lose support, because a spline is counted with a redundant column.**
The outcome model of these cells is `make_pipeline(SplineTransformer(n_knots=5, degree=3), LogisticRegression())` on
three covariates with `outcome_by_arm=True` (`projection_compositions.py:642`). Section 3 says "A spline counts its
bases per column", which is 7 each and 21 within an arm. At 2,000 rows the smallest arm never exceeds 1,000, so the
ratio is never below .021.

| cell | row | smallest arm, 1,000 draws | past .02 at 21 columns | at 18 columns | supported on main, 6 draws |
| --- | --- | --- | --- | --- | --- |
| `insample_2k` | `T49.in_sample` | 939 to 1,000 | 1.000 | .000 | 18 of 18 estimates |
| `insample_crr_2k` | `T50.in_sample` | the same law and size | 1.000 | .000 | 18 of 18 |
| `mtreat_both_4k` | `T49.in_sample.missing_both` | 921 to 1,086 | .986 | .000 | 8 of 12 |

(For `insample_crr_2k` the arm counts are those of `insample_2k`; `spline.py` read 200 draws of it directly, all past.)
These cells are gated and pass. For the six Wald cells of the two 2,000-row fits, coverage runs from .944 to .954 and
the SE ratio from .975 to 1.009. So section 2's "No other row gets a pair" and the test "Every gated cell ... stays
supported" contradict each other.

The count is wrong by the plan's own definition. `d` is "the number of columns the learner fits besides the
intercept". The bases of one spline sum to one, so one per covariate repeats the intercept. The design has 21
columns and rank 18 beside the intercept.
*Fix:* count a `SplineTransformer` with `include_bias=True` as its bases less one per input column. Then no draw of
these cells is past .02. Add the three cells to the "Rows keep their evidence" test by name, a mutation that counts
all bases, and this learner to "The count". No pair and no higher limit is needed.

## Minor

**2. The reason text does not cover the cap.** Section 3 gives one sentence: "Above 0.02 the residuals the interval
reads can be too small, and the interval too narrow." When the cap decides, the limit is .20 per cluster, and nothing
shows a narrow interval there: review 3 calls it "no demonstrated calibration". The refit sentence "No study measured
this kind of interval above 0.02" is false there too. With two limits, "the larger of the two ratios counts" is also
not defined: .19 per cluster is allowed and .021 per row is not.
*Fix:* choose the governing count by ratio over its own limit. Give the cap its own sentence, for example "The outcome
model fits 25 columns to 100 clusters (0.25 per cluster). No study measured this interval above 0.20 per cluster."
Print the governing limit in the refit sentence. Test one fit that only the cap stops.

**3. The exceptions of the evidence test are incomplete, and one statement about a study is wrong.**

- The 40-cluster `unequal_crt` cells of `clustered-in-sample-tmle` *are* gated, on the coverage floor and bias, and
  pass. Only the calibration band is reported there. The plan says that the study "did not gate them".
- The study fits five estimands. That fit matches no row on main: 0 of 60 ATEs supported at 40 clusters, 0 of 60 at 60
  and 7 of 60 at 100. So "Its 60- and 100-cluster draws ... stay supported" is false for the study's own fit. Fitted
  for the ATE alone, it reads `T11.in_sample` or `T12`: 27 of 40 supported at 40 clusters, and 40 of 40 at 60 and at
  100. The 27 lose support under rev 4.
- `T11.in_sample` at 20 clusters of unequal size is past the cap in 13% of draws (4 of 30). Those draws are already
  experimental.

*Fix:* say that the test uses the study's own fit, and that the `clustered-in-sample-tmle` edge test fits the ATE alone.
List the 40-cluster `unequal_crt` cell as the one registered cell whose ATE-only label moves, because it did not
meet the calibration band's gate. Correct "did not gate them", and add the 20-cluster draws to the list.

**4. The cap removes support from `T11.in_sample` inside its declared range, and the plan says no label moves.** Three
columns on 10 to 14 clusters are .21 to .30 per cluster. At 10, 12 and 14 clusters with 40 or 100 rows each, treated by
row, main reads `T11.in_sample` supported in 20 of 20 draws at each size (`small.py`). Rev 4 turns them all
experimental. The study's own 10-cluster fits stay experimental only because their clusters are small enough for the
sparse-arm floor. The row's minimum is 10 clusters (`CLUSTER_COUNTS`), and its gated cell there has 3 columns and
passes the coverage floor (.919 to .940). My runs show no loss: 10 clusters of 40 cover .967 (.004) and 12 of 100 cover
.963 (.004), with SE/SD 1.11 and 1.09.
*Fix:* take one of these. Either give `T11.in_sample` a pair of 3 columns on 10 clusters that answers the cap only, never
the .02 row limit and never a fit whose gate fires. Its unit needs its own name, or it would license 10 clusters
treated whole. Or keep the strict reading, because that cell did not meet the calibration band, and say in section 2,
in the row's limits and in the moved-label list that two covariates now need 15 clusters. I recommend the pair.

**5. Cells 20 and 21 leave out what makes them informative.**

- *The law.* The plan does not state it. In pilot 7 the effect is .10 in every cluster, so the ATE has little
  cluster-level variance, and a cluster-level overfit has little to distort. The registered clustered studies
  use an effect that varies by cluster for this reason. I ran that harder case: at 100 clusters and 20 columns `ate`,
  `ey1` and `ey0` cover .943, .952 and .944 (.007) with SE/SD .99 to 1.03. At 50 clusters and 10 columns they cover
  .940 to .949 with .98 to 1.02. So the cells should pass.
- *The supported share in cell 21.* Its calibration gate reads the draws whose gate is silent, but nothing requires
  those draws to be supported. A floor or another condition could hold them back unseen.
- *The size.* About 6,170 of 8,000 draws remain. The SE/SD leg then passes with probability .999 at .98 and .978 at
  .97, not the .99995 and .996 of the text.

*Fix:* declare a cluster-varying effect for both cells. Require at least 99% of cell 21's gate-silent draws to be
supported. Compute its pass probability at the expected silent count, or raise its replications to about 10,400.

**6. The question for Eric does not mention clusters.** Section 9 gives only "more than 10 columns at 500 rows". The
cluster limits are stricter for users: a trial treated by cluster needs 200 clusters for 4 columns, and a clustered fit
treated by row needs 5 clusters a column, row-level covariates included. *Fix:* add both to the card.

## Nit

**7.** "The cap is what the study gates" holds at 100 clusters only. Pilot 7 also ran 50, and the cap applies at every
count. At 20 and 30 clusters my runs cover .953 to .961 at .20 per cluster, with SE/SD 1.02 to 1.08. Say that the
study gates it at 100 clusters.

## Checks

1. *Pilot 7:* read honestly. The four cells cover .946 to .949 with SE/SD .995 to 1.019, and the gate-silent draws .948 to
   .949 with 1.000 to 1.019. The script has 19 and 9 covariates plus the treatment, so .20 exactly. The silent draws are
   3,086 of 4,000 for the narrow law at 100 clusters.
2. *Cells 20 and 21:* 19 covariates and the treatment are 20 columns, .20 per cluster and .01 per row. The .99 supported
   requirement of cell 20 is safe: the gate fires falsely in .05% of pilot draws, and the sparse-arm floor held back none.
3. *The cap's other interactions:* the 3-on-40 pair does not collide with it (.075 per cluster). A clustered dose always reads
   clusters, so the cap never applies. Replicate units take both cluster lines, and the `T59` cells are experimental in either
   case. For a smallest arm with a silent gate, the plan should say that the cap reads that arm's cluster weights, as the
   next table line does. With separate arm models at 19 columns on 100 clusters coverage is .943 to .951, so either
   reading is safe. A clustered `outcome_by_arm` fit reads no row today.
4. *`T59`:* true. All 48 fits (four cells, six draws, linearized and refit BRR) read experimental on main, each for both the
   sparse-arm floor and the undeclared bounds. *`T11.in_sample` at 10 clusters:* true, 60 of 60.
5. *Other in-sample point rows:* apart from finding 1, no input count is above .01 of the effective rows, at the primary
   size or at 500 rows where run. Case-control and two-phase weights leave Kish sizes above 770 for at most 5 columns.
   `T29.clustered` has a known outcome model, so its width is 0.
6. *Budget and pass probability:* 21 cells, 7 controls and 2 ridge cells at 8,000 are 240,000. Apart from cell 21 the
   probabilities stand.
7. *Fresh implementer:* the cited lines exist and match. Findings 1 to 4 are the places where the text would
   lead to a wrong count, a wrong sentence or a test that cannot pass. Nothing else blocks a build.

Not checked: the `T49` and `T50` bootstrap intervals were not refitted under a stand-in width condition. The sweep read
input columns, so study classes that build their own products were not expanded. It did not reach the `T33` vector rows
or the full-refit bootstrap study's fits, and property fits that differ from their study's primary fit were not run.
The planned evidence test must cover them all.

## Remediation (rev 5)

| finding | answer | where |
| --- | --- | --- |
| 1 | adopted: a spline counts its rank beside the intercept, and the three cells are in the evidence test by name | 2, 3, 4 |
| 2 | adopted: each ratio is read against its own limit, and the cap has its own text | 2, 3, 4 |
| 3 | adopted: the study's own fit is used, the 40-cluster cell is named as the one that moves, and "did not gate them" is corrected | 2, 4 |
| 4 | adopted, with the pair that answers the cap only | 2, 4 |
| 5 | adopted: a cluster-varying effect, a supported share for the gate-silent draws, and 10,400 draws in cell 21 | 5 |
| 6 | adopted: the card is reissued with the cluster limits | 9 |
| 7 | adopted | 2 |
