# X334 plan review, third pass

Date: 2026-12-28

Reviewed: [plan.md](plan.md) rev 3 at plans commit `3252bef622b63f8ff7b98146f3410927029000af`, against cleverly-tmle `0c2e4d0b`. Only the withholding rule, the three earlier minors, and what they touched were reviewed.

**Verdict: revise the plan before implementation starts.** There are two blockers, one major and three minors. Withholding is the right answer to a side that shows one outcome value, and the plan's tables reproduce. But the rule misses a side with no rows at all, where the new interval covers about 1% and reads `supported`. It also withholds sound intervals, and the study's gate cannot see that.

The commands use `P=/home/user/cleverly-tmle/.venv/bin/python`, with `OMP_NUM_THREADS=1`, and run from `/tmp/x334-review3/`. "New rule" is the skew-widened t above r of .3 and MOVER at or below it. "Shown" means not withheld by the rule of section 3 item 6.

## Blockers

### 1. A side with no rows is shown

**Severity:** blocker.

**Cause.** Item 6 withholds when "a group's observed outcomes with positive weight take a single value". A side of S that holds no row has no outcomes, so it forms no group and nothing is withheld. The outcome model then extrapolates to that side, and the curve holds no trace of its variance. This is the same fault as a constant side. `constant_outcome_cells` behaves the same way: its docstring says that an arm with no qualifying row is not returned.

**Package fits.** `$P pkg_empty.py` compares "treat all" with "treat all except in S", in sample, with the learners of `pilot_withheld.py`, 6,000 rows, a risk of .20 outside S and 1,000 fits a law. The rows below are the fits that read `supported` today and in which one side of S is empty.

| share in S, treated | risks in S, treated and untreated | fits | new rule | MOVER (today) | all shown fits of the law: new rule | all shown fits: MOVER |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| .008, .05 | .40 and .10 | 99 | **.010** | 1.000 | **.823** | 1.000 |
| .01, .05 | .50 and .50 | 58 | .845 | 1.000 | .985 | 1.000 |
| .005, .10 | .60 and .10 | 40 | **.125** | .975 | .937 | .998 |

So a supported interval goes from safe to nearly always wrong, which is what the withholding rule is meant to prevent.

**Why the plan did not see it.** `cells.py` drops these samples before it counts: `draw` keeps only draws with `(As>0)&(ns-As>0)`. The plan does not say so. By `$P dropped.py`, over 5% of samples have an empty side at 57 of the 4,074 laws, and up to 13.5%. The claim "0 laws under .93" is therefore conditional on both sides holding rows.

**The library does not accept this for a whole arm.** A fit with no treated row raises "DataError" (`$P noarm.py`). It is a fault of this rule.

**Fix.**

1. Define the groups from the two policies and not from the observed weights alone. For each treatment level and each sign, take the units whose two policies put different probability on that level. Withhold when the units of positive weight with an observed outcome that received that level are none, or show one value.
2. The record on each mean must then hold what the policy asks for at every level, because an observed weight cannot show a level that nobody received.
3. Count the empty samples in `cells.py`, or state that they are left out and give their share.
4. Add the empty side to T11, and a law with an empty side in several percent of samples to the study or to the package fits of section 2a.3.

### 2. The rule withholds sound intervals, and the study cannot see it

**Severity:** blocker, because the claim behind the rule does not hold for these contrasts and the gate meant to test the rule passes for a rule that withholds everything.

**Cause.** The rule withholds as soon as any one group is constant, whatever that group's part in the difference. When two policies differ in both directions, or on many rows and also on a few, a small group is often constant while it carries a percent or two of the variance. Section 2 fact 3 says that no interval built from the curve can be right there. That holds only when the constant group carries much of the variance.

**Package fits.** `$P pkg_over.py` fits two known rules on 2,000 rows. Rule one treats when X is under .4, rule two when X is over .98. A has chance .5, and the risks are .10 and .13. All 2,000 fits read `supported` today, with a median r of .55. The plan withholds **.2075** of them, and on those fits the new rule covers .947 and MOVER .949.

**Numpy draws** (`$P over.py`, 20,000 draws a law, saturated models):

| contrast | r | withheld by the plan | new rule on the withheld samples |
| --- | ---: | ---: | ---: |
| two rules, 5,000 rows, differing on 40% and, in reverse, on 1% | .689 | .172 | .948 |
| two rules, 5,000 rows, differing on 30% and, in reverse, on 2% | .765 | .166 | .949 |
| "treat all except in S" against the natural course, 6,000 rows, S 10%, 10% treated, risk .03 in S | .290 | .164 | .964 |
| the same, 2,000 rows, S 5%, 30% treated, risk .05 in S | .508 | .257 | .952 |
| tilt of a three-level treatment with factors .5, 1 and 2 against the natural course, 3,000 rows | .907 | .168 | .951 |

Today's rule withholds none of these samples. In the tilt, the weight of the middle level lies above 1 in one small stratum and below 1 elsewhere, so the split by sign makes a small group out of one ordinary arm. The third row has r below .3, so the rule takes away an interval that this row otherwise leaves alone. One such contrast also removes the whole simultaneous band of its fit (`constant_arm_members`).

**The search did not cover this.** `cells.py` and all four laws of `pilot_withheld.py` have policies that differ on one subset in one direction. The count "at 30 of the 3,367 laws" says nothing about the contrasts above.

**The gate.** At `hidden_side` the gate limits the share of fits that show an interval and miss. No gate limits the withheld share, there or at `subset_pair`. `$P gates.py` tries rules that ask for f outcomes of the rarer kind on each side:

| f | `hidden_side`: withheld | `hidden_side`: 99% upper end of the misses that show (limit .05) | `subset_pair`: withheld | `subset_pair`: chance to pass the coverage gate |
| --- | ---: | ---: | ---: | ---: |
| 1 (the plan) | .165 | .0053 | .007 | 1.000 |
| 2 | .462 | .0053 | .045 | .998 |
| 5 | .964 | .0050 | .513 | .000 |
| withhold always | 1.000 | .0013 | 1.000 | no shown fit to read |

A rule that withholds every fit passes `hidden_side`, control included. The rule with f of 2, which section 2a.3 rejects, passes both cells.

**Fix.**

1. Make the condition depend on how much of the difference the constant groups decide. One candidate is their share of the sum of squared weight gaps over the deciding rows. `$P hidden_share.py` separates the cases: the median share in withheld samples is .903 at the `hidden_side` law and .679 at 1,000 rows with S of 5%, against .025 and .017 for two rules in two directions and .001 against the natural course. The 5% to 95% range is .245 to 1.000 for the second law and at most .040 for the last three. Choose the limit on a search that holds both kinds, and keep the whole-arm rule of today as it is.
2. Search laws with two directions, a natural-course contrast and three levels, and report the share withheld where the interval is sound.
3. Gate the withheld share at both cells: a two-sided range around .174 at `hidden_side` and an upper limit at `subset_pair`. State what happens when no fit is shown.
4. Add to T11 a pair with a small constant group whose interval must show. Correct section 2 fact 3 and "only the samples above lose an interval".

## Major

### 3. Reusing the status switches off the fit's score check

**Severity:** major. Section 6 says that every operation already has its answer for the status. One does not. `score_verdict_support` (`tmle.py`, near 1470) returns early when any estimate of a fit has `constant_arm_cell_plugin`, on the ground that the arm's equation is then unsolvable. That reason holds for a constant whole arm and not for a constant part of one. Under the plan, one withheld policy contrast removes the experimental label from every other estimate of a fit whose score equations are unsolved.

`$P score.py` reads 401 fits with a constant side of S at the third law of finding 1. The score check passes on 374, so the equations are usually solvable. It fails on 27, and there both policy means read `experimental` today. After the change they would read `supported`.

Three texts have the same problem. `_constant_cell_cause` (`assessment.py`) blames an unsolved score on an arm with one outcome value. `NO_CONSTANT_ARM_BANDS` and the status's `plain_reason`, which `summary()` prints, say that a whole arm or treatment group in the stratum shows one value. All three would be false for the new contrasts, and the plan changes only the refusal text.

**Fix.** Let `score_verdict_support` and `_constant_cell_cause` tell a whole arm from a deciding group, or give the contrast a status of its own. List every reader of `CONSTANT_ARM_CELL_STATUS` in section 6 with its answer. Add to T11 a fit with a failed score check and a withheld contrast whose means stay `experimental`. Change the four texts.

## Minors

### 4. An end with its own means can still read MOVER's multiples

Section 3 item 4 changes the check that raises, and expects an end whose r is above the limit to read the new rule from its own curve. The next statement of `interval_reference` is `transported = rule == "mover" and endpoint.interval_scale != "mover"`. For an estimate with r of .28 and an end with r of .32 it is true, so the limits are the estimate's MOVER multiples and not the new rule. T5 asks only that the estimate "takes" the end, and fails when the end reads the identity interval, so it does not catch this. **Fix:** say that an end with valid means is never transported, and let T5 compare its limits with `skew_widened_ci`.

### 5. A contrast of two contrasts escapes the rule

With "treat none" as the reference, a user gets "treat all" minus "treat all except in S" as `result.contrast` of the two reported differences. Its inputs are not means, so it has no components, reads the identity interval, and gets no check. `$P pkg_nested.py`: 400 fits at the `hidden_side` law, all `experimental` and on the identity scale. The 69 with a constant side cover .072, and the others .997. The behaviour is not new and the label is on, so the impact is low. The plan says without limit that "such a contrast now takes the same status". **Fix:** let a derived estimate carry the record of its inputs, or name this route as out of scope in section 1 and in the docs.

### 6. The search table does not say which samples it leaves out

Beside the samples of finding 1, `draw` leaves out those with no event, or only events, over the whole of S. **Fix:** state the conditions beside the table of section 2a.3.

## Checks

1. **The plan's tables.** `$P cells.py` prints 4,074 laws, 707 under .93 for the new rule and 559 for MOVER, lowest .449 and .458, then .937 and 0 laws once withheld. The other signals give .912, .900 and .858. All equal the plan. `$P pw_short.py`, 500 or 300 fits a law, gives a withheld share of .010, .162, .357 and .410 and coverage without withholding of .944, .848, .780 and .750, in agreement with the plan's 4,000 and 2,000 fits. No finding.
2. **Shown intervals far under .95 with both sides holding rows.** `$P under.py`. S with two strata, one nearly empty of events: the shown contrasts cover .955 to .980, and the static contrast of the same rows of S .954 to .966. Three levels: .996 and .965. With unequal treatment chances inside S the contrast covers .910 against .906 for the static contrast, and with weights truncated at .05 it covers .879 against .858. Those misses are ones the library already accepts for a whole arm. No finding.
3. **Two policies that swap on two subsets.** The four groups are found. The withheld samples cover .861 and .811, and the shown ones .973 and .975 (`$P under.py`). No finding beyond blocker 2.
4. **Equal weights on shared rows.** `$P exact.py`, with a random forest for the treatment: the largest gap where the two policies agree is 0.0 for `TMLE` in sample and cross-fitted, and for `LTMLE` with 1 and 5 folds. Each fit divides by one shared mechanism. A binding `ratio_trim` uses a quantile per plan and can break this, but such a fit carries its own status. No finding.
5. **Static arms, observation weights, missing outcomes, continuous treatments.** For two static arms the groups are the two whole arms, which is today's rule at any r. Rows of weight 0 and unobserved outcomes are left out, as today. A policy on a continuous treatment splits by sign only, so its groups are large in ordinary samples. No finding.
6. **Who can supply the record.** By reading: the point fit has the densities and the mechanism where it stamps the status. `_carry_cell_status` copies a status by name. The longitudinal builder has both fits and the shared mechanism. The two-phase `_mapped`, the stratum embedding and the tilt refit rebuild each mean from named arguments, so each needs the new field passed on, as the plan says, and each copies the status of the contrast. `_difference_of_means` has both means. `smooth_contrast` with `scale="ratio"` returns the ratio through the same call, with its inputs at hand. No finding beyond blocker 1 and minor 5.
7. **A status on the contrast alone.** `_mover_arms` reads the status of the means and not of the contrast. `bound_limits` turns a withheld estimate into the identity rule and drops its components, so the bounds have an answer. The band is refused for the whole fit. No finding beyond blocker 2 and major 3.
8. **The rounding tolerance.** Both 1e-12 limits leave a tilt of odds 1 + 1e-12 on MOVER and without a deciding row. T9 fails if the comparison is with 0. No finding.
9. **The other gates and the joint chance.** No gate changed at the other six cells. `thin_tilt` remains the weakest, at about .99, and the two changed cells pass with a chance over .999, so the joint chance stays above .95. That figure is arithmetic only until blocker 2 is fixed. No finding.
10. **The red-cell reading.** `hidden_side` has an outcome, and the diagnosis comes first. It needs a line for a withheld share outside its range once that gate exists. No finding.
11. **Tests T5, T9 and T11.** T9 can fail for the reason it names. T11 can too for a constant group, and lacks the cases of findings 1, 2 and 3. T5 lacks the comparison of minor 4.
12. **Wording.** The plan holds current facts and stands alone, apart from the claims named above. No finding.

## Remediation, plan rev 4

| finding | answer | where in the plan |
| --- | --- | --- |
| 1, 2 | adopted, by another route. Nothing is withheld. The interval adds a bound on the variance that a constant or empty side hides, as the library does for a longitudinal node without events. A small side adds almost nothing, so no threshold is needed. Over 4,019 laws of three kinds, empty sides included, 2 are under .93 and the lowest is .929. Without it 550 are, and the lowest is .216 | 1, 2, 2a.3, 3 item 6, T11, 5 |
| 3 | no longer applies. No status is set | 3 item 6 |
| 4 | adopted | 3 item 4, T5 |
| 5 | adopted, as out of scope | 1 |
| 6 | adopted. The search states what it leaves out | 2a.3 |
