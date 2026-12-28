# X334 plan review, fourth pass

Date: 2026-12-28

Reviewed: [plan.md](plan.md) rev 4 at plans commit `df12d7c3c7763217132756507b773e4b17120a02`, against cleverly-tmle `0c2e4d0b`. Only the added variance and what it touched were reviewed.

**Verdict: revise the plan before implementation starts.** There is one blocker, four majors, four minors and one nit. An added variance is the right repair, the tables reproduce, and an empty side is now handled. But a group counts as sound as soon as it shows both outcome values, even when the rows that carry its variance show one. A supported interval then covers .84 where today's covers .99.

The commands use `P=/home/user/cleverly-tmle/.venv/bin/python`, with `OMP_NUM_THREADS=1` and `OPENBLAS_NUM_THREADS=1`, and run from `/tmp/x334-review4/`. "Nothing added" is the skew-widened t above r of .3.

## Blocker

### 1. A group with a few light events hides a constant heavy part

**Severity:** blocker.

**Cause.** Section 2 defines a group as a level and a sign of the gap `h_a`, and adds nothing when the group shows both outcome values. The size of the gap is not read. When the policies differ much in S and slightly elsewhere, the light rows elsewhere supply the events, and the treated rows of S can still hold none. The curve then leaves out most of the variance and nothing is added.

**Package fits.** `$P het.py 1000` uses the `hidden_side` law: 6,000 rows, S 10%, 10% treated, risks in S .03 and .05, .20 outside. It compares "treat all" with a known `Stochastic` policy that treats nobody in S, and a share of the others. The plan's sum is computed with the fitted mechanism. No fit of any law had an addition: the state is "both values" in 1,000 of 1,000.

| contrast | label | MOVER (today) | plan | fits with no event among the treated of S | plan there | MOVER there |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| treat all, against treating .99 outside S and 0 in S | `supported` | .986 | **.842** | .170 | **.076** | .924 |
| treat all, against treating .95 outside S and 0 in S | `supported` | .984 | **.863** | .189 | **.291** | .968 |
| tilt of odds x10 against the natural course, .99 treated outside S | `experimental` | .910 | .913 | .160 | .487 | .487 |
| tilt of odds x5, .95 treated outside S | `experimental` | .951 | .955 | .159 | .792 | .830 |

Moving the second policy from 1 to .99 outside S undoes the whole repair, and turns a safe supported interval into one that covers .84. This is a fault of this rule and not one the library accepts for a static contrast. In the rows of S alone the arm is constant, and the library withholds that contrast.

**Why the plan did not see it.** In every stratum of `hidden.py` the gap is 0 or the policies differ fully, or differ from the natural course at one shared propensity. No law has one sign and level with gaps of very different size.

**Fix.** Read the size of the gap. One candidate: within each level and sign, order the units by the size of the gap. For each cut above which the observed outcomes take one value, or there are none, compute the bound over the units above the cut. Add the largest. With equal gaps this is the plan's rule. `$P het2.py 1000` gives .999, .994, .992 and .985 at the four laws above. It is not free: with a continuous covariate the top of the order is always constant. `$P cost.py` gives a median SE factor of 1.009 for a tilt of x2 at a risk of .3, 1.102 at a risk of .05, and 1.021 for x1.25 with a steep mechanism. The author should compare such rules on a search that includes unequal gaps, then add a stochastic pair to the study and to T11.

## Majors

### 2. For a side of about 2 to 5 rows the addition is not enough, and the search understates this

**Severity:** major.

**Cause.** With a constant side the error is the risk itself, which can be as large as the exact limit `q = 1 - (alpha/2)^(1/m)`. The addition covers an error of `1.96 sqrt(v / m)` when the side has its expected rows. For m of 4 and 5 that is .49 and .44, below q of .60 and .52. Capping p at 1/2 bounds the residual variance and does not make the interval reach q. When the mechanism is known, the sum uses the expected count and not m, so a side with fewer rows than expected gets still less.

**Evidence.** `$P worst.py` runs the plan's rule (`e1`) in the plan's own `hidden.draw` on a grid of 795 laws with 1.5 to 12 expected treated rows in S. Ten are under .93, six under .92, and the lowest is **.892** (1,000 rows, 5 expected treated rows, chance .05, risks .50 and .20; constant in .152 of samples). All its parameters lie inside the ranges the plan states. The plan's own second run, `$P hidden.py 6000 1`, prints "lowest 0.914 under .93: 4, .92: 1". The plan cites that run for another number, and reports only the seed with 2 laws and .929.

Package fits, `$P low.py`, 1,500 a law:

| law | mechanism, label | MOVER | plan | share constant or empty | plan there |
| --- | --- | ---: | ---: | ---: | ---: |
| 6,000 rows, S 1.67%, chance .05, risks .50 and .20 | known, `experimental` | .917 | **.907** | .163 | **.433** |
| the same | fitted, `supported` | .920 | .975 | .135 | .837 |
| 3,000 rows, S 1%, chance .10, risks .60 and .20 | known, `experimental` | .991 | .970 | .384 | .922 |
| the same | fitted, `supported` | .993 | .989 | .448 | .978 |

The fall under .92 needs a known mechanism, which reads `experimental` here. That is why this is not a blocker.

**Fix.** Let the addition reach q: `v = max(p (1 - p), M q^2 / z^2)`, with M the side's expected rows under the mechanism that the sum uses, and p and q as above. `$P low.py` gives .995, .988, .997 and .996 for it in the four rows. Search small sides on purpose, report every seed that was run, and say in section 2 that the bound is on the variance and not on the error.

### 3. No gate limits an addition that is too large

**Severity:** major. `hidden_side` and `empty_side` have only a coverage floor, so any wider rule passes. `two_ways` is meant to stop that and does not. `VV=one $P broken.py hidden_side empty_side two_ways` (600 fits each) replaces the bound by `v = 1` at every constant side. Coverage is 1.000, .998 and .958, and the mean SE factor at `two_ways` is 1.023 against the limit of 1.05. That rule passes all three cells while the median SE factor in the constant samples of `hidden_side` goes from 3.6 to 14.1. The plan's rule has 1.0037 at `two_ways`, so the limit is over ten times looser than its excess.

An addition that leaves out the empty side is caught: `VV=noempty` covers .905 at `empty_side`, under the floor of .931.

**Fix.** Set the `two_ways` limit near 1.01. Add at `hidden_side` an upper limit on the mean length over that of the rule with nothing added, around the value predicted for the shipped rule (1.38 in `VV=quarter`, which equals the plan's rule there).

### 4. A side that is empty at an earlier node gets nothing

**Severity:** major. Section 2a.2 lists "a constant or empty side" as covered. Section 3 item 6 reads a longitudinal group at the last node, from weights that carry the earlier nodes. When two regimens differ at node 1 and nobody in S took the treatment there, those cumulative weights are 0 for every unit of S. There is then no unit with a gap, no group, and no addition.

`LAW="(6000,.008,.05)" $P node1.py 1000` fits "always treat" against "treat at node 1 only outside S". In 83 of 1,000 fits no unit has a gap, and the rule covers **.060** there. At `LAW="(1000,.01,.3)"` it is 42 fits at .310, and at `LAW="(3000,.004,.3)"` 23 fits at .174. MOVER covers 1.000 in all three. These contrasts read `experimental`, because no registered study covers the configuration.

**Fix.** Form the groups at each node where the regimens differ, from what each regimen asks of the units still following, and add an empty group at the node where it empties. Otherwise name the gap in sections 1 and 2a.2. T11 needs an empty side at node 1.

### 5. The simultaneous band and the covariance matrix

**Severity:** major. Item 6 says that the band "reads the same sum", and section 6 says that every operation already answers for the boundary-node supplement. That answer is a refusal: `_checked_items` raises `BOUNDARY_NODE_BAND_REFUSAL`, and `_rule_covariance` raises `NODE_COVARIANCE_REFUSAL`. The plan ships a band instead, and does not mention the matrix.

- **Band.** `_critical_std_error` (`multiplier.py`) standardizes each curve by the reported SE, except for the switched variance and the leverage multiplier. With the sum there, the standardized curve has a variance under 1 and the critical value falls for every member. `$P band.py` has four independent estimates. The critical value is 2.521, and 1.964 once three of them carry a variance 12 times that of their curve. The fourth member's band is then almost pointwise. T11 asks only that the band agrees with `std_error`, and would pass.
- **Matrix.** `estimate_covariance` promises a diagonal equal to each stored variance. It is built from the curves, so it would miss the added part.

**Fix.** State that the critical value reads the curve's own SE, as for the switched variance, and test it with a second member whose limits must not shrink. Say whether `covariance()` adds the part to the diagonal or refuses, and add its row to section 6.

## Minors

### 6. The terms of the formula are not fully defined

- Observation weights enter the variance squared. Section 2 names only weights "from earlier nodes".
- With missing outcomes the weight also holds one over the chance to be observed. `h_a^2 g_a` is then not the expected square of the weight.
- For an empty side a saturated fitted mechanism is 0, and the sum depends on the lower bound that replaces it. The plan does not say that the bounded mechanism is read. `pilot_added_variance.py` uses a floor of `.5/n` in its place, which no library fit uses. With the library's `5 / (sqrt(n) log n)`, `$P low.py` with the `empty_side` law covered .990, and 1.000 on the 112 empty fits, so the prediction for the cell stands.

**Fix.** Write the sum as `n^-2 sum_i w_i^2 E[H_i^2 | history] v`, with the bounded mechanism and the observation chance, and use it in the pilot.

### 7. The reason given for `v = 1` is not the right one

The plan says that 1 bounds the squared error of any prediction. That error is shared by the whole side and is not an average of independent errors, so the sum is not a bound on its square. For a side of share s with M expected rows the error can reach s, while the added SE is `s / sqrt(M)`. The interval still reaches s while M is under 3.84, and above that a side is empty with probability under `exp(-3.84)`, or .022. **Fix:** give this argument.

### 8. Compositions the text leaves open

- A longitudinal contrast can already carry the node supplement for the same constant outcomes. That supplement sums the two regimens' absolute weights, so it already bounds the gap, and the new term is added on top. The interval is only too wide. `_default_variance` also returns the supplemented variance, so "r reads the curve alone" is not true of such an estimate today. **Fix:** skip a node that the supplement covers, and say what r reads.
- `interval_reference` gets a `std_error` from the sensitivity code that is computed from the end's curve, and item 4 drops the components. The added part must be kept on the estimate and added to the square of that number. T5 names no fixture with an added part, so an end that loses it passes. **Fix:** say this in item 4 and give T5 such a fixture.

### 9. Statements that rev 4 made false

- Section 1: "Point estimates, standard errors and influence curves do not change." `std_error` now changes when a part is added.
- Section 1: "Simultaneous bands do not read it", beside item 6. The sentence means MOVER and reads as the new rule.
- Section 5 recomputes committed cells "from the committed estimate, SE, acceleration and df". An added part cannot be recomputed from these. The later bullet on refits covers coverage ceilings and lengths, and should cover power gates as well.

**Fix:** correct the three sentences.

## Nit

### 10. The header of `hidden.py`

It still says "When to withhold a contrast" and gives `p = 2 / (m + 4)`, which is not the chosen rule (`e1`).

## Checks

1. **Formula, other parts.** Summing over groups is right: given the treatments and covariates, outcomes of different rows are independent, so the groups' residual parts are uncorrelated with each other and with the part of the curve that depends on covariates. The asymptotic claim holds for a fixed law with groups that grow. No finding beyond 1, 2, 6 and 7.
2. **The search.** `$P hidden.py 4500 11` prints 4,019 laws, 550 under .93 and lowest .216 with nothing added, 13 and .894 with 1/4, 2 and .929 with 1, and SE factors 1.05 and 4.10. `$P hidden.py 6000 1` prints 2,234 of 4,667. All equal the plan. No finding beyond 2.
3. **The package table.** `$P pav.py hidden_side empty_side two_ways` is the pilot with 600 fits a law. MOVER, nothing added and added are .992, .862 and 1.000; then 1.000, .488 and .993; then .952, .952 and .953. These agree with the plan. The scripts' `v` equals the plan's. No finding beyond 6.
4. **Unlike strata inside S.** `$P under.py`, 40,000 draws. With propensities .95 and .05 in two halves of S the plan covers .934 and the static contrast of the rows of S .900. With one stratum nearly empty of events, .956 and .960. With high risks, .961 and .937. With the mechanism truncated at .05, .824 and .737. The library accepts these misses for a static contrast today. No finding.
5. **Cross-fitting and observation weights.** `$P cfw.py`, 600 fits each at the `hidden_side` law: .997 cross-fitted and .967 with weights of .4 and 1.6, against .848 and .827 with nothing added. Both read `experimental`. No finding beyond 6.
6. **Three levels.** Checked by reading: each level and sign is its own group, so an empty third level is seen from the policies' gaps. No simulation was run. No finding.
7. **Leverage order.** The fit records components before `apply_leverage`, which multiplies `variance`, and `result.contrast()` records them after. The plan's rule, the multiplier on the curve's part only, is right for both, and needs the two parts kept apart as item 6 says. No finding.
8. **Other readers.** Refuters, tables, forest plots and `CoverageStudy` read `std_error`, `ci` or the test, and get the sum. No finding.
9. **Predicted numbers and the joint chance.** `$P gates.py`: the floor passes from 3,724 of 4,000. It passes with chance 1.000 at .993 and .999, and 0 at .851 and .475. `two_ways` passes its coverage and tail gates with chance 1.000, and `$P v.py` gives a mean SE factor of 1.0038 against the plan's 1.004. The joint chance stays above .95. No finding.
10. **The red-cell reading.** Each of the three cells has an outcome in section 2a.4. No finding.
11. **T5 and T11.** The new end of T5 (r of .28 and .32) can fail for its reason. T11 can fail for each mutation it names. Both lack the cases of findings 1, 4, 5 and 8.
12. **Leftovers of the withholding rule.** None in the plan. The remaining uses of "withheld" describe today's library or the rejected answer. The plan stands alone. No finding beyond 9.

## Remediation, plan rev 5

| finding | answer | where in the plan |
| --- | --- | --- |
| 1 | adopted, with cuts by the size of the policies' gap. The part is reduced by the variance that the curve already shows for the group, with light rows discounted, so it costs nothing where events are not rare. Ordering by the weight, as `het2.py` does, made the interval of `policy_pair` 1.46 times as long. A stochastic pair joins the study and T11 | 2, 2a.3, T11, 5 |
| 2 | adopted, as one term: the added SE times z is the largest error at the exact limit, for constant and empty sides alike. Small sides were searched on purpose, and both seeds are reported | 2, 2a.3 |
| 3 | adopted: a length limit of 1.5 at `hidden_side`, and 1.01 at `two_ways` | 5 |
| 4 | adopted: groups form at every node, from the share that both policies still have in common | 2, 3 item 6, T11 |
| 5 | adopted: the critical value reads the curves alone, and `covariance()` adds the part to its diagonal | 3 item 6, 6, T12 |
| 6 | adopted. The mechanism enters the formula only for nodes before the group's own | 2 |
| 7 | adopted: the empty side has the same argument as the constant one | 2 |
| 8 | adopted: the larger of the two parts, and the part is kept at a bound end | 3 items 4 and 6, T5, T13 |
| 9 | adopted | 1, 5 |
| 10 | adopted. The plan's own search is now `reach.py` | evidence |
