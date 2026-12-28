# X334 plan review, fifth pass

Date: 2026-12-28

Reviewed: [plan.md](plan.md) rev 5 at plans commit `22a054df02e61b2b128aec917af38bd7f7e06cf5`, against cleverly-tmle `0c2e4d0b`. Only the changes since rev 4 and what they touched were reviewed: the new added variance of section 2, its evidence, section 3 items 4 and 6, T5, T11 to T13, the study cells and section 6.

**Verdict: revise the plan before implementation starts.** There is one blocker, one major, three minors and one nit. Rev 5 closes the findings of the fourth pass for gaps of unequal size, small sides, empty sides, bands and the matrix, and every table that was rerun reproduces. But the rule reads the size of the gap and not the inverse-probability weight. When S holds two strata with unlike treatment chances, light rows with events again hide the heavy rows that show none. A `supported` interval of "treat all" against "treat all except in S" then covers .65 to .89 at four laws, where today's covers .94 to .98.

The commands use `P=/home/user/cleverly-tmle/.venv/bin/python`, with `OMP_NUM_THREADS=1` and `OPENBLAS_NUM_THREADS=1`, and run from `/tmp/x334-review5/`. "Nothing added" is the skew-widened t above r of .3.

## Blocker

### 1. Rows with equal gaps and unequal weights hide a constant heavy part, and the interval reads `supported`

**Severity:** blocker.

**Cause.** Section 2 orders a group by `c_i = |gap|` and says that the weights 1/g do not enter the order. In a deterministic pair all gaps are 1, so the whole of S is one cut. The variance of a treated row grows with 1/g squared. If one part of S is treated often and another rarely, the few events of the first part make the group show both values, and nothing is added for the second part. This is the fault of finding 1 of the fourth pass, with 1/g in the place of the gap.

**Package fits.** `$P lawfit.py 1000 v1 v2 v3 v4 v5 u4` compares "treat all" with a known policy that treats everybody but S, both given as interventions of one `TMLE` fit with a fitted, saturated mechanism. S has a part A with treatment chance .5 and a part B. The rows outside S have risk .20. Their treatment chance is .1, and .3 for `u4`. Risks are untreated, then treated.

| law | rows | part A: share, risks | part B: share, chance, risks | label `supported` | MOVER (today) | rev 5 | nothing added |
| --- | ---: | --- | --- | ---: | ---: | ---: | ---: |
| `v1` | 6,000 | 2%, .3 and .3 | 2%, .05, .1 and .1 | .975 | .968 | **.884** | .884 |
| `v2` | 6,000 | 1%, .3 and .3 | 2%, .05, .2 and .1 | .970 | .975 | **.856** | .856 |
| `v3` | 6,000 | .5%, .8 and .8 | 5%, .05, .05 and .05 | .988 | .979 | **.652** | .652 |
| `v4` | 20,000 | 1%, .3 and .3 | 2%, .05, .05 and .05 | 1.000 | .941 | **.885** | .885 |
| `v5` | 6,000 | 1%, .5 and .5 | 10%, .1, .05 and .03 | 1.000 | .971 | .922 | .922 |
| `u4` | 20,000 | 1%, .3 and .3 | 1%, .05, .1 and .1 | .994 | .895 | **.890** | .890 |

Among the `supported` fits alone, rev 5 covers .884, .863, .654, .885, .922 and .889. The added variance was positive in none of the 6,000 fits. With 1,000 fits the standard error is at most .015. The plan's own `reach.draw` gives the same at a known mechanism (`$P nv.py`, 40,000 draws): .874, .834, .655, .883, .917 and .872 for rev 5, and .958, .964, .973, .941, .975 and .875 for MOVER.

**The reason that section 2 gives for accepting this does not hold in the package.** The plan says that a static contrast of those rows "has the same weakness today". `lawfit.py` also fits the library's own ATE on the rows of S, 400 times a law.

| law | static contrast on S: coverage | its label |
| --- | ---: | --- |
| `v1` | .985 | `experimental` in 400 of 400 |
| `v2` | .973 | `experimental` in 400 of 400 |
| `v3` | .720 | `experimental` in 400 of 400 |
| `v4` | .905 | `experimental` in 400 of 400 |
| `v5` | .902 | `experimental` in 400 of 400 |
| `u4` | .935 | `experimental` in 400 of 400 |

At `v1`, `v2` and `u4` the static contrast does not have the weakness: the library widens it for the leverage of its arms, and says that it does not derive this correction for a policy. At all six laws the static contrast warns the user, because its weights sit on few effective rows. The policy contrast does not warn: its label reads the arms over all rows, and never the rows that decide the contrast. `reach_static.py` misses both facts because it is numpy without the leverage correction and without labels.

**Why the search did not show it.** Section 2a.3 says that no "one way" law is under .93. `reach.py` puts exactly one stratum in S for that kind, so it cannot hold two parts with unlike chances. A `graded` law of the search already shows the fault with a `supported` label. At seed 3, law 4243 (3,000 rows, chance .1 everywhere), `$P lawfit.py 600 "(3,4243)"` reads `supported` in 298 fits. There MOVER covers .997 and rev 5 .899.

**Fix.** Let the weight enter the order. `$P lawfit2.py 600 v1 v2 v3 v4 v5 u4 hidden` keeps the formula and orders by `|gap| / g`. It covers .997, .995, 1.000, .998, .993, .998 and 1.000. Its length over nothing added is 2.21, 2.67, 3.66, 1.81, 1.21, 1.66 and 1.48. The plan rejected this order because it makes `policy_pair` 1.46 times as long. That is a cost in length, and it does not outweigh a `supported` interval at .65. Two ways to lower the cost are worth trying:

- Use the order by weight only where the effective number of rows that took the level in the group (the sum of the weights, squared, over the sum of their squares) is low.
- Keep the order by gap, and let a contrast above r of .3 read `experimental` when the rows of a group fail the few-effective-rows rule that the library applies to a static arm. This makes the label honest and leaves the interval short. The rule must be checked at `hidden_side`, where a static contrast on S also reads `experimental` in 319 of 400 fits.

Whatever is chosen, let `reach.py` draw S from two or more strata in the one-way and two-way kinds. Add `v2` or `v3` as a study cell with the coverage floor, and add the same case to T11. Put observation weights and the denominators of `s_k` through the same check, because they are left out of the order for the same reason. Correct the sentence on the static contrast in sections 2 and 2a.3.

## Major

### 2. "Followed that policy to the end" is not defined for a stochastic or a survival regimen

**Severity:** major.

**Cause.** The count m holds the units that took level a, "then followed that policy to the end". Under a stochastic later node every treatment with a positive chance follows the policy. The order `c_i` stops at node k, so the later chances enter nowhere. Units that took a treatment with chance .01 then count as much as those that took the one with chance .99, and their events remove the part. T11 asks for "two stochastic regimens that differ at both nodes" against a hand formula, but the text does not give that formula.

**Evidence.** `$P follow.py 1000` fits two `LTMLE` regimens on 6,000 rows. They differ at node 1 in S (10%), and share one known stochastic node 2 that treats with chance u. S has risks of .03 and .05 for units treated at node 2.

| law | MOVER | every treatment with a positive chance counts | only the likelier treatment counts |
| --- | ---: | ---: | ---: |
| node 1 chance .5, node 2 chance .1, u .99, risk .10 if untreated at node 2 | .988 | .898 | .998 |
| the same, u .95 | .988 | .907 | .998 |
| node 1 chance .1, node 2 chance .5, u .90, risk .05 if untreated at node 2 | .996 | **.850** | .998 |

In the samples where the likelier followers on one side show no event, the first reading covers .819, .823 and .653. These fits read `experimental`, because no registered study covers the configuration. That is why this is not a blocker.

A survival outcome has a second gap, found by reading and not simulated. A unit with the event at node k takes no later treatment, so it did not literally follow "to the end". An implementer who drops it removes the events themselves, and adds a part to a group that has shown many.

**Fix.** Define a follower at a later node by a weight and not by a yes or no. For example, multiply `c_i` by the policy's chances of the later treatments that the unit took, and let a cut read those. If finding 1 is repaired by ordering on the weight, use the full weight of the group up to the end. Say that a unit with the event, or a competing event, stays in m with its outcome, and that its products stop there. Add the third law above and one survival contrast to T11.

## Minors

### 3. Two terms of V leave a choice

**Severity:** minor. `e_i` is "what unit i of the group adds to the contrast's curve from node k on". A group holds every unit with that sign of the gap, and also those who took another level. Their residuals belong to another group. `pilot_reach.py` sets them to 0 and the text does not say so. With several nodes, one residual can also belong to groups at two nodes when `s_{k+1}` is positive, and the text does not split it.

The first choice moved no coverage by more than .004 in the laws tried (column `lit` of `lawfit.py`). It would still fail T11 against a hand formula. **Fix:** write `e_i` as a formula: the unit's share `s_k |gap| / g` at the level it took, times the later weights of the followed policy, times the residuals, and 0 for units that did not take a.

### 4. "Stored variance" has two meanings

**Severity:** minor. Item 6 keeps the curve's variance and the added variance as two parts, and lets `std_error` read the sum only while the estimate reads the second rule. The `variance` field therefore cannot hold the sum: T10 replaces the components, and the choice then changes. But item 6 and T12 ask that the diagonal of `covariance()` "equals each stored variance", which would then be the curve's. **Fix:** say that `variance` holds the curve's part, that the diagonal is the square of `std_error`, and that the part is added after `leverage_scaled`. Say too that a contrast at r of .3 or less adds nothing to the diagonal.

### 5. The cost with few events is not reported

**Severity:** minor. Section 2a.3 gives a factor of 1.000 up to the 95% point for smooth tilts at risks of .05 to .30. At lower risks it is not. `$P rc2.py` is `reach_cost.py` at a risk of .01. For a tilt of x2 with 1,000 rows, about 10 events, the median factor is 1.229 and the 95% point 1.868. At .02 they are 1.000 and 1.243. With 4,000 rows they are 1.000 and 1.003 at a risk of .01. This is a fair price for so few events. **Fix:** report it beside the other numbers.

## Nit

### 6. One pilot law does not compute V as section 2 defines it

`node_one` in `pilot_reach.py` leaves the node 2 weight out of `part`. S is one stratum there and its residuals are 0 whenever a part is added, so the number stands. A comment is enough.

## Checks

1. **Findings of the fourth pass.** Finding 1 is closed for gaps of unequal size and is open for weights of unequal size (finding 1 here). Findings 2, 3, 4, 5, 7, 8, 9 and 10 are closed. Finding 6 is closed except for the terms of findings 2 and 3 here.
2. **The identity.** Checked by hand: the product of one policy's chances is the product of the minima plus, for each node, the minima before it, the positive part of the gap, and that policy's chances after it. The difference of two such sums is the formula of the plan, for any number of levels and for stochastic policies. No finding.
3. **The four consequences.** The first follows from the reach: V is subtracted, but the curve already holds it. The second and third hold for a fixed law. For the fourth, the ratio at 99% is .915 for a large m and above 1 for m of 1, so ".91 of its own limit" is the lowest value. No finding.
4. **Missing outcomes, three levels, cross-fitting, continuous treatments.** Read only, with no simulation. Each level and sign is its own group, an unobserved outcome does not enter m, and the fold's mechanism enters only the curve. The limits for continuous treatments are stated. No finding beyond 1 to 3.
5. **The search.** `$P reach.py 5000 1` and `2` print 4,580 and 4,592 laws, 21 and 32 under .93, 15 and 22 under .92, and lowest values of .756 and .754. MOVER, nothing added and the median and 95% factors agree too. `$P reach_static.py` lists 53 laws, split into 41, 7 and 5 as the plan says. `$P reach_small.py` gives 796 laws, the lowest .937, with 300 and 61 under .93 for the other two rules. `$P reach_cost.py` agrees. No finding beyond 1 and 5.
6. **Other laws.** `$P s1.py` ran seeds 3, 4 and 5, and set each low law beside static contrasts of the heavy rows and of all differing rows. The low laws are of the kind in finding 1, or have a handful of deciding rows.
7. **The package table.** `$P pilot_reach.py` was run in full. All eleven rows equal the plan to the digits it prints. `$P pilot_reach_covariates.py` with 1,500 fits gives .953 for `static_pair` and .955 for `policy_pair`, with mean length factors of 1.000 and 1.011. This agrees with the plan within the error of 1,500 fits. No finding.
8. **Bands.** `_critical_std_error` already divides out the leverage multiplier and reads the curve's own SE for the switched variance. The plan's rule fits there, and all three paths of `simultaneous_bands` read that function. No finding.
9. **Covariance.** `estimate_covariance` refuses the boundary-node supplement because that is not a quadratic form. A part added to the diagonal alone is one, so shipping it is consistent. No finding beyond 4.
10. **`interval_reference`.** The omitted-variable bound computes its SE from the draw's curve, and never from `std_error`, so adding the part to its square does not count it twice. The marginal bound also passes its own SE and curve. No finding.
11. **The boundary-node supplement.** `hazard_bound` needs m of 1 or more, and the plan sets q to 1 for m of 0. The larger of the two parts is right for outcomes that both bound. No finding.
12. **T5, T11, T12 and T13.** Each can fail for the reason it names. T12 fails if the band reads the summed SE. T11 has no case for findings 1 and 2.
13. **Gates.** With the reach 1.25 times too large, `$P pr_rf.py hidden_side` gives a length ratio of 1.560 against the limit of 1.5. With the reach twice too large, `two_ways` gives 1.0163 against 1.01. The shipped rule gives 1.423 and 1.004. So both gates can fail, and the right rule passes them with high chance. No study cell can fail for finding 1.
14. **Length against MOVER.** From the mean ratios of the table, the new interval is about 1.27 times MOVER's mean length at `hidden_side`, 1.14 times at `empty_side` and .61 times at `node_one`. No finding beyond 5.

## Remediation, plan rev 6

| finding | answer | where in the plan |
| --- | --- | --- |
| 1 | adopted, as the order by weight. V is now the plain variance that the curve shows for the group, without a discount, so the length at `policy_pair` is lower than with the order of `lawfit2.py`. The six laws cover .993 to 1.000. The one-way and two-way kinds of the search now also put two strata in S, and `two_parts` joins the study and T11. The label stays, because no `supported` law under .92 was found through the package | 2, 2a.3, T11, 5 |
| 2 | adopted: followers are defined, and a second set of cuts orders them by their full weight to the end. The three laws cover .993 to .998. A law with unlike chances at node 2 was added | 2, 2a.3, T11 |
| 3 | adopted: `e_i` has a definition, and is 0 for other levels | 2 |
| 4 | adopted: `variance` holds the curve's part, and the diagonal is the square of `std_error` | 3 item 6, T12 |
| 5 | adopted. The cost with rare events is reported | 2a.3 |
| 6 | adopted: `node_one` now passes the full weight | evidence |

Rev 6 also changes the choice between the two rules, on a finding of the [X352](../X352/row.md) plan. Two policies with r at most .3 can also have an interval that is far too short. MOVER now stays only for two means that share no row (plan sections 1, 2, 2a.3 and 3 item 2, T8, and the cell `low_correlation`).
