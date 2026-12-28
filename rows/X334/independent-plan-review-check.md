# X334: check of the independent plan challenge

Checked: plan rev 8 at `3edd4ebb`, against the library at `0c2e4d0b`. The challenge is [independent-plan-review.md](independent-plan-review.md) at `9b275b6a`.
The scripts are in [evidence-review/](evidence-review/). They hold **prototypes and no reviewed change**. "Today" is the shipped interval (MOVER).

**Recommendation: go on with amendments, no stop. A hold is set for B3.** The formula credits variance that the contrast's curve does not hold, and the new interval can then cover far less than today's. A one-factor repair works in every law tried. Two more majors need an amendment before code. The change of interval itself stands.

**A repeat is due.** The repair of B3 changes the theory and intervals. The repeat reads the amendments for B3, B1 and M4 only.

| finding | their rating | verdict | checked severity | new with the plan or older | must close before code |
| --- | --- | --- | --- | --- | --- |
| B1 policies that coincide on the sample | blocker | confirmed | **major** | older; the plan keeps it and pins it in T9 | **yes** |
| B2 the reach is no exact bound with unequal weights | blocker | confirmed; the excess is at most 22% | minor | new claim | no |
| B3 one patient in two groups | blocker | confirmed, on ordinary stochastic policies | **blocker** | new | **yes** |
| M1 the reference is narrower than the plan | major | confirmed | minor | new | no |
| M2 the pilots order by cell averages | major | confirmed as a fact; the result holds with the fit's own predictions | minor | new | no |
| M3 missing conditions in the theory | major | confirmed; the conclusion stands under conditions to be stated | minor | new | no |
| M4 the audit of registered studies | major | confirmed by the plan's own numbers | **major** | new | **yes** |
| m1 the .91 holds at 95% only | minor | confirmed: .915, .885 and .873 at 95%, 90% and 80% | minor | new | no |
| m2 equality conventions | minor | confirmed | minor | new | no |

Checked count: 1 blocker, 2 majors, 6 minors. "No" means that the finding goes into the same amendment as a sentence or a test.

## B3. One patient in two groups

Confirmed. With several nodes a unit can sit in one group at node 1 and in another at node 2. The curve holds the **sum** of its two weights, and `V` adds their squares. When the signs differ, `V` counts events that the curve does not show, and these cancel the added variance of rows that do decide the contrast.

**Search** ([nodes_search.py](evidence-review/nodes_search.py)): random laws, known mechanism, no covariates, 1,000 to 8,000 rows, 2,000 draws each (1,500 or 1,000 at four nodes; standard error about .005). Cells give laws under .93 and the lowest coverage.

| policies | laws | today | nothing added | plan | credit | credit and nodes |
| --- | ---: | --- | --- | --- | --- | --- |
| 2 nodes, any two stochastic policies | 1,476 | 353, .353 | 59, .355 | 2, .895 | 0, .936 | 0, .936 |
| 2 nodes, one path has equal chance under both, seed 1 | 1,490 | 159, .551 | 70, .337 | 5, .875 | 0, .931 | 0, .932 |
| the same, seed 2 | 1,485 | 137, .598 | 65, .314 | 6, **.733** | 0, .935 | 0, .935 |
| 2 nodes, odds tilt against the natural course | 983 | 229, .409 | 31, .355 | 1, .922 | 0, .936 | 0, .936 |
| 3 nodes, the same tilt | 600 | 153, .385 | 33, .535 | 0, .935 | 0, .935 | 0, .935 |
| 4 nodes, the same tilt | 160 | 56, .550 | 15, .620 | 0, .936 | 0, .936 | 0, .936 |
| 3 nodes, one policy treats more at every node, seed 1 | 800 | 201, .385 | 45, .535 | 1, .913 | 1, .918 | 0, .937 |
| the same, seed 2 | 998 | 247, .293 | 61, .548 | 0, .930 | 0, .930 | 0, .930 |
| 4 nodes, the same | 250 | 80, .554 | 30, .468 | 2, .875 | 2, .875 | 1, .903 |

The plan is still far better than today over all laws. But at the worst laws of the "equal chance" rows it is worse than today:

| law | policy 1 | policy 0 | today | plan | credit |
| --- | --- | --- | ---: | ---: | ---: |
| 3,000 rows, risks .56, .0007, .0016, .22 for paths 00, 01, 10, 11 | .74, .56 | .58, .72 | 1.000 | .733 | 1.000 |
| 8,000 rows, risks .0019, .0011, .0013, .36 | .82, .14 | .27, .42 | .899 | .874 | 1.000 |

**Through the package** ([nodes_package3.py](evidence-review/nodes_package3.py), `LTMLE`, three treatment levels, 500 fits a law, standard error up to .017): the second law covers .922 today, .868 with the plan and 1.000 with the credit. Law 1361 covers .978, .934 and 1.000.

**Which contrasts reach it.** Only two policies that are both stochastic at some node. Against a static or deterministic plan the weights of a unit never have opposite signs. All these fits read `experimental`: the registered rows measured stochastic plans against a static one. No supported failure was found, and the supported `IPSI` tilts were tried only through the tilt laws above. It is a blocker all the same: the formula is wrong on its own terms, no planned study cell reads it, and T11 would pin it, because its hand formula is the same formula.

**Smallest sound repair, tried ("credit").** Let `H_ig` be the weight of unit i's residual in group g, and `D_i` its weight in the contrast's curve, the signed sum of the `H_ig`. In `V`, multiply each squared term by

`min(1, D_i^2 / sum_g H_ig^2)`.

The groups together then credit no more than the curve holds. A residual of an intermediate node takes the same factor with its own partial weights. With one node the factor is 1 and the result is bit-identical (20,000 draws, [small.py](evidence-review/small.py)).

**Weights of one sign ("nodes").** The other half of the finding is that the groups' parts are summed "because outcomes of different rows are independent". One unit in two groups is one outcome, so its hidden errors add as errors, not as variances. The sound rule adds the parts within a node as variances, and the nodes' totals as standard errors, `(sum_k sqrt(T_k))^2`. With one node nothing changes. It costs little in the median law (SE factor 1.014 in place of 1.008 at three nodes) and more in the tail (95% point 3.42 in place of 2.53). The gain is small in these laws, but without it the sentence on independence is false. Recommended: take both.

The amendment also needs: a package cell with two stochastic policies that differ at both nodes, with the plan's present formula as the control that fails; the cancellation example of the report in T11, against a value worked out from the path weights; and mutations that drop the factor and that add nodes as variances. [X352](../X352/plan.md) carries the same sum to the log scale and must take the same repair.

## B1. Policies that coincide on the sample

Confirmed, and older than the plan. When no row tells the two policies apart, the library reports about (0, 0), p of 1 and `supported`. The plan keeps this on purpose (section 2a.2, last rows) and T9 pins it.

Package fits ([coincide.py](evidence-review/coincide.py)): the report's law, 4,000 rows, risks .7 and .3 in S. 700 fits a line, standard error up to .02.

| expected rows in S | fits without a row in S | coverage there | all fits: today, plan | supported with a row in S: today, plan |
| ---: | ---: | ---: | --- | --- |
| 1 | .376 | .015 | .594, .630 | .676, 1.000 |
| 2 | .131 | .000 | .721, .869 | .649, 1.000 |
| 5 | .010 | .000 | .836, .990 | .829, 1.000 |
| 10 | .001 | .000 | .913, .987 | .917, .988 |
| 25 | 0 | | .930, .949 | .930, .949 |

- **Who meets it.** A rule on a rare level of a covariate, with fewer than about 5 such rows expected. If S is its own indicator column, the constant column is dropped and the rule fails with a `KeyError`, so no interval appears.
- **Why major and not blocker.** It is rare and older, and the true effect is tiny there (.0002). The plan makes all neighbouring cases better. But the label is wrong, and a test must not pin it.
- **Does it belong to this row?** Yes. The plan rewrites this very branch, and [guide/science.md](../../guide/science.md#defects-found-along-the-way) asks the row that finds a defect to fix it.
- **Repair.** A contrast of two different policies that agree on every row reads `experimental`, with the reason that no row of the sample tells them apart. The interval need not change. T9 then pins the label. It contradicts the plan's "no support row changes" only in wording, because `experimental_for` sets it per fit. The other option is to leave the label and state the case in the docs. That is not recommended: a p of 1 beside `supported` reads as proof of no effect. This one-line change of a label is the row owner's to take or to refuse with a reason. The ratio in X352 has the same case.

The searches of the plan leave these samples out without saying so: `reach.py` keeps only draws in which the difference's variance exceeds 1e-12 of the arm's. The text says that only withheld samples are left out. Correct the sentence.

## M4. The audit of registered studies

Confirmed by the plan's own table. The audit refits only where a side expects under 10 outcomes of the rarer kind. In `graded_pair` the policies differ on every row, and the treated side expects about 110 events: 108 outside S, at a gap of .01, and 1.8 in S. Counted over the rows where the policies differ, the audit would skip it, yet the added variance makes its interval 1.39 times as long.

**Repair.** Refit every group that takes the new rule and has a ceiling, length, power or rejection gate, unless its design shows that no cut can be hidden: under each policy pair, every cut by weight or by prediction expects 10 or more outcomes of the rarer kind. List them before code. State that a red verdict at a `supported` row stops the merge.

## Findings rated minor

- **B2.** The report's example is right: .0260 against .025, with an error 5% above the reach. For the weights `w_i` in order, the true limit is the largest `sum w p` with `prod(1 - p)` of at least `alpha / 2`. Its worst ratio to the plan's reach tends to **1.22** (one heavy row above many equal ones). It is exactly 1 with equal weights, also when the risks differ, and 1.02 to 1.05 for the smooth profiles tried ([bound.py](evidence-review/bound.py)). Write that the reach is exact for equal weights and at least .82 of the limit otherwise, and drop "exact" from item 1. No change of the rule is needed.
- **M1.** All four differences are there. The constant .3 gives .260 in the reference and .000167 in the plan's formula. A fractional outcome takes no MOVER in the point estimator (it reads `gaussian`, scale `skew_t`), so that case is a test of the helper. Give the reference alpha, general values and the unit's whole group residual, or call it a reference for binary outcomes at 95%.
- **M2.** The fact is right and the worry is not borne out. With the fits' own initial predictions and mechanism ([predictions.py](evidence-review/predictions.py)), 1,000 `supported` fits each:

  | law | today | nothing added | without the third set | cell averages | own predictions | SE factor, cell and own |
  | --- | ---: | ---: | ---: | ---: | ---: | --- |
  | `tied_parts`, risk .95 | .982 | .749 | .795 | .993 | **.995** | 2.18 and 2.93 |
  | the same, risk .80 | .970 | .845 | .920 | .994 | **.997** | 1.90 and 2.42 |

  Five cross-fitted runs of 200 (saturated, main effects and boosted models; `tied_parts`, `hidden_side`, `two_parts`) cover .995 or 1.000. The two calculations agree in only 10% to 15% of the in-sample fits, and the real one is **longer**, because an overfitted noise covariate sorts the zeros first. So report the length with real predictions, and add one cross-fitted fixture. The `hidden_side` length gate is safe, since S is its only covariate and the predictions are the cell averages.
- **M3.** State: positivity, bounded observation weights, both outcomes possible in the deciding rows, and predictions of a fixed limit. "Falls exponentially" and "V exceeds it" fail for a part with a structural zero. The conclusion stands there: its reach is of order 1/n, so its added variance is of order 1/n^2, against 1/n for the contrast.
- **m1, m2.** Confirmed. `np.isclose` keeps its absolute tolerance of 1e-8, so weights of 1e-9 and 9e-9 count as tied. Set it to 0. Recompute the added part when components are replaced, as section 3 item 6 already implies.

## What the report did not cover

One gap was tried and closed. When S has rows but one outcome value on both sides, the curve is almost zero too, and section 3 item 2 could then keep MOVER by its 1e-12 test. In 1,500 package fits ([zero.py](evidence-review/zero.py), 300 a law) the ratio stayed near 1e-7, because fitted risks are not exactly 0, and the plan's interval was used and covered. It rests on the learner, though. Decide the zero-spread branch by "no row has a gap" from the records, and not by the variance.

## Limits

The longitudinal prototype has no covariates in its groups. Four-node laws were few, and the last weak one has about 8 rows a path. Survival, censoring and `IPSI` fits were not run with the repair.

## Remediation, plan rev 9

| finding | answer | where in the plan |
| --- | --- | --- |
| B3 | adopted, both halves. The factor is formed per unit from the whole amounts that the groups add to the curve, not from the weights of the outcome residual. The two are the same without a residual of an earlier node, and with one the whole amount is well defined although the two policies predict differently there. A search with a covariate between the nodes, a study cell with two stochastic policies, the cancelling path in T11 with a value worked out by hand, and mutations of both halves | 2, 2a.3, 4 (T11), 5 |
| B1 | adopted: `experimental` with a reason, clustered contrasts included, and T9 pins the label. The label does not ask whether two policies differ by definition, because the data cannot say so and the reason is true in both cases. The sentence on the samples left out of the search is corrected | 1, 2a.2, 2a.3, 3 item 2, T9 |
| M4 | adopted, and the list is made now: each of 549 groups was judged by its study's own rule at an endless width. The verdict can turn at 97, and these are refitted, whatever events they expect. A red verdict at a `supported` row stops the merge | 5, 2a.4 |
| B2 | adopted: the reach is called a chosen measure, exact for equal weights and at least .82 of the limit otherwise | 2 |
| M1 | adopted: the reference takes alpha, general outcomes and the whole amount of a unit. The fractional outcome is a test of the helper | 2, T11 |
| M2 | adopted: the coverage and length with the fit's own predictions are reported, and T11 gains a cross-fitted fixture | 2a.3, T11 |
| M3 | adopted, with a shorter argument: under positivity every reach is of order log n / n, whether or not another outcome value is possible | 2 |
| m1 | adopted, with an alpha of .10 in T11 | 2, T11 |
| m2 | adopted: relative ties only, the equality at .3, and the added part is computed again when components are replaced | 2, 3, T8, T10, T11 |
| gap "zero spread" | adopted: the branch reads the records and not the variance | 3 item 2, T9 |

One change comes from the review of X353 and not from this challenge: the order by weight reads the treatment chance before the bound of the mechanism ([bounded_chance.py](evidence/bounded_chance.py)).
