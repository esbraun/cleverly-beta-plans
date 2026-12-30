# X385 plan: no interval for a mean when a treatment level it reads shows one outcome value

Rev 4, 2026-12-30. Rev 3 amended only for working-model coefficients and few-cluster floors. [Closing findings and answers](rev4-answers.md).

Code is cited at cleverly-tmle `3447345d` (main). `tmle` is `src/cleverly/estimators/tmle.py`, and `lest` and `lseq` are `estimator.py` and `sequential.py` in `src/cleverly/longitudinal/`. The build starts from main once [X345](../X345/plan.md) is merged, and "X345 line 12" means the table in section 3 of that plan. Numbers are in [probes/rev3/results.md](probes/rev3/results.md), [probes/rev2/results.md](probes/rev2/results.md) and, for the parts that did not change, [probes/rev1/results.md](probes/rev1/results.md). The [first](independent-plan-review.md) and [second](independent-plan-review-repeat.md) challenge and the answers to [each](independent-plan-review-check.md) [of them](independent-plan-review-repeat-check.md) are beside this file.

**In short.** A treatment rule can treat some people and not others. When all the treated people that such a rule reads have the same outcome, the standard error leaves their part out, and the interval is still shown. For a cost it covered the truth in 0 of 930, 0 of 1,023 and 0 of 4,022 simulated draws. This row withholds the interval of every estimate that reads such a level, whatever the outcome is. It has no share, bound or threshold. Its price is high for yes/no outcomes: most of the intervals that it withholds there would have covered. [X387](../X387/scope.md) is to bring them back.

## 0. Sources read

| source | what it gives |
| --- | --- |
| [scope.md](scope.md), with the ten points that the challenge settled | what a rule here must do |
| [X345 plan rev 8](../X345/plan.md), sections 2.1 to 2.2a, and its [first](../X345/independent-plan-review.md) and [second](../X345/independent-plan-review-repeat.md) reviews | the defect, the tolerance, the rows that count, the rule for a whole node, and the scripts of the failing laws |
| [rev6-rule.md](rev6-rule.md) | the rule that failed |
| `tests/studies/few_cluster_{sequential,floor,moments,longitudinal_looks,longitudinal_record}.py` | how the few-cluster floors are decided |
| `src/cleverly/msm.py:2223-2233,2305-2317`, `longitudinal/msm.py:318-324,1175-1191,1543-1552,1572-1584`, `longitudinal/hazard.py:6200-6237` | design, link derivative and coefficient equation by cause |
| `_inference_status.py:445-466,789-805`, `tests/studies/few_cluster_longitudinal_pilot.py:237-246,266-302,314-330,362-418` | the two dependencies that change the floors |
| [Closing check](independent-plan-review-close-check.md) §2, [derivation](probes/rev4/rules.md), [reproduction](probes/rev4/repeat.out) and [fresh cases](probes/rev4/results.md) | which groups can vary separately and what the rule costs |
| `docs/technical-reference/longitudinal-tmle.md`, "A node with no event"; `src/cleverly/inference/_silent_outcomes.py` | the shipped supplement for a whole node, and the shares of X343 |
| `tmle:12755` (`_arms_read_by_code`) | why the natural course reads no arm |

No paper was read. Section 2 is arithmetic on the plug-in variance and claims no new interval.

## 1. Scope

**Ships**

1. A longitudinal mean takes `constant_node_plugin` when a treatment level that it reads holds one outcome value (section 2.2). Every outcome, every engine with an influence curve, and both survival models.
2. A contrast that reads such a mean takes the status, and so does a coefficient of a working model (`msm=` in `LTMLE`, `SDR` and `IPSI`) that reads a constant level among **its own** rows.
3. The same rule for one visit: the mean of a rule, stochastic regime, tilt, policy or learned rule in `TMLE`, and of a known rule or stochastic regime with declared probabilities in `AdaptiveIPTW`, takes `constant_arm_cell_plugin` when the rows of an arm **that it reads** hold one value. X345 checks the whole arm only. A rule whose own treated rows all cost 0 is shown today, and covered in 0 of 95 draws. `AdaptiveIPTW` accepts no other kind, and with an estimated mechanism or a missing outcome it shows no interval already (`iptw.py:24-46`, `:381-386`).
4. The texts say which visit, level and regimen caused it, and what to do.

**Changes for a user.** The interval, p-value and standard error of such an estimate disappear, and `plugin_std_error` stays under `constant_node_plugin`. No point estimate, standard error or interval changes on an estimate that keeps its interval. Its label can change. Below 40 clusters the few-cluster label can now apply to rules, stochastic plans and coefficients of categorical working models (section 5).

**The price.** The data cannot tell a level that hides much from one that hides little, so intervals that cover are withheld too. Coverage is that of the interval a user sees today (`ci`: a logit interval for a yes/no mean, limits combined from both means for its contrast), on the draws with a constant level:

| who loses an interval | how often a draw has such a level | mean covers | contrast covers |
| --- | --- | --- | --- |
| yes/no, a tenth treated by the rule, risk .05 there and .2 elsewhere, n = 400 | .45 | .966 | .961 |
| yes/no, 2% treated, risk .1 and .2, n = 1,000 | .47 | .971 | .984 |
| yes/no, 2% treated, risk .005 and .4, n = 1,000 | .96 | .947 | .962 |
| yes/no, half treated, risk .03 and .2, n = 400 | .08 | .934 | .925 |
| events over 12 visits, a tenth treated, hazard .03, n = 1,000 | .23 to .45 by horizon | .90 to 1.00 | .86 to 1.00 |
| a normal outcome with one row in the level | .20 | .936 | |

On a grid the losses add up: with 900 people, six visits, hazard .04 and a rule that treats 5%, 61 of 130 final risks lose the interval, and the restricted mean loses 121 of 130, of which at least 114 covered.

**Where a yes/no interval fails.** When a small group that carries much weight has a high risk: with four treated followers of risk .5 it covers .664 and .619 in the two laws of X345's challenge. The outcomes do not show whether a level is of that kind. That is the reason to withhold them all here and to let X387 find a bound that separates them.

**Out of scope**

- An earlier visit of an event curve at which nobody, or nobody in a level, had the event, when later visits have events. The iterated-mean fit does not see it even for a static regimen: its standard error was .007 where the hazard fit gives .012, though the interval covered .997 in that law. [X386](../X386/scope.md) owns it.
- Treatment histories and covariate groups beyond the separate parts of a working model and the rows a coefficient reads (2.2). With 1, V, Z the groups V = 0 and V = 1 share a Z slope. The V coefficient stayed shown and covered in **0 of 29** flat draws. To notice this, tabulate follower counts and outcome ranges by V and received level at each visit for that horizon, restricting events to people still at risk. Look for a nonempty group with just one value. F41 records the same limit for an arm mean.
- The observed course, that is a plan that changes no treatment. Its levels are then groups of people like any other, and its mean is judged as the sample mean is. It has the same weakness: in the law of blocker 1 the sample mean of a cost covered 0 of the 47 draws whose treated half all cost 0.
- A level with one or two exceptions. Its interval is shown.
- A node with a continuous dose, alone or as a component. It has no levels.
- The parametric g-formula. Its outcome model pools every history, so a level does not decide its standard error (X345, section 1).
- `BlipProjection`, structural nested means and working models of a point treatment. X343 and X327 own them.
- The shipped supplement for a **whole** node of a yes/no outcome stays. Section 2.4 corrects its text.

**Refused.** Nothing new.

## 2. Theory

The estimand, identification, estimate and influence curve are unchanged. **Linear-remainder verdict: not affected.** No reduced regression is fitted.

### 2.1 The defect

The curve of a mean holds at the horizon's visit the term $\eta_i\{Y_i-\bar Q_i\}$, with $\eta_i$ the coefficient of row $i$. Group the rows with $\eta_i\ne 0$ by the treatment received at one visit. When all rows of a group have the outcome $c$, a regression that can follow the group leaves residuals near 0, and the variance estimate can hold almost nothing of $n^{-2}\sum\eta_i^2\operatorname{Var}(Y_i)$ over the group. The true size is not in the data. For a cost it is free. For a yes/no outcome it lies between 0 and $\tfrac14 n^{-2}\sum\eta_i^2$. X345 section 2.1 gives the argument for a whole arm. Nothing in it needs the group to be the whole arm. A pooled regression can leave residuals: a prediction of .4 on people who all had 0 leaves .4 each. So the rule is a precaution against variation that the sample does not show. It does not say that each such interval is wrong.

### 2.2 The rule

**The scored rows** of a fit are the rows whose outcome at the horizon enters its curve with a nonzero coefficient, a positive weight and an observed outcome. On an event curve they are at risk at the horizon, and the outcome is the event of the estimate's cause at that visit.

| fit | the coefficient |
| --- | --- |
| iterated means, `SDR`, Riesz, IPW | the clever covariate at the horizon, as in X345 section 2.2a |
| hazard | `hazard_clever` at the horizon |
| sequential g-computation whose interval reads the stacked curve | the multiplier of the last regression's score in `stacked_gcomp_curve`, `along` at the last node times the fit weights (`baselines.py:291-311`). An absolute entry, after the fit weights, up to $10^{-10}$ of the largest counts as zero |
| separable effects | none here. The builder already judges each arm by the event it reads there, at every visit (`separable.py:1639-1652`) |

The stacked curve needs its own row because the clever covariate's zeros are not its zeros. In the reviewer's law the treated people with W = 0 have a clever covariate and no influence on the estimate, and their varying costs hid the constant ones: 124 of 124 intervals were shown and none covered. The multiplier withholds all 124.

**The levels a fit reads** are the levels received among the scored rows, at **each** categorical visit up to the horizon, of a plan that is not the observed course. A visit that the plan leaves alone counts too. When a plan fixes visit 1 and leaves visit 2 natural, the people treated at visit 2 can all cost 0. In such a law the interval was shown in 47 of 47 draws and covered in none, in both orders of the visits.

**The observed course** is a plan that changes no treatment at any visit up to the horizon:

| plan at the visit | leaves it alone |
| --- | --- |
| an incremental tilt | when its factors are all equal |
| a policy on a categorical treatment | when each branch of positive probability maps **every** level to itself, at the history of each row of positive weight that is at risk there. Missing outcomes do not matter |
| a policy on a continuous dose | when `policy_moves_dose` says that it moves none |
| a joint policy | when each of its components leaves its own treatment alone, by the two lines above, on every branch of positive probability. A visit with a continuous component forms no levels itself, but it decides whether the plan is the observed course |
| a fixed level, a rule, a stochastic or learned rule | never, also when it happens to equal the observed law |

One function answers this for both engines. `TMLE` reads today whether a scored row moved, and `LTMLE` reads the declaration, so one policy that returns the received treatment keeps its interval in one and would lose it in the other. A policy that moves only a level or a row that no scored row shows still changes the ratios, so it is not the observed course.

A design whose treatment is set once has one such visit.

**The rule.** A mean takes `constant_node_plugin` when one of these levels holds one value among the scored rows, by the tolerance of X345 section 2.2 in the outcome's own units, with the largest value taken over the scored rows. One row is enough. The rule does not ask for the size of the level, its weight, its share of the variance or the kind of outcome.

- When **all** scored rows at the horizon hold one value, X345's rule decides, and a yes/no outcome in reach of the supplement keeps it. A visit before the horizon at which nobody had the event does not excuse a level at the horizon.
- Two levels that are constant at different values are two constant levels.
- A contrast takes the status when either mean has it, as contrasts do today. So does each later function of the means. A part that both means share can cancel in the contrast. It is withheld all the same.
- With `isotonic=True` a value that the projection pools reads each horizon of its block. It takes the status when a horizon of the block has a constant level. The band reads the values before the projection, each by its own horizon, and leaves out a member whose displayed value is withheld. The block is kept from the projection itself (`lest:5084-5096`), with a middle member that did not move, since the list of moves leaves such a member out.
- For each working-model coefficient, keep the preceding rules for outcomes, visits, the observed course and whole nodes. Test levels within each regimen, horizon and cause on its scored rows with **nonzero loading**, first together, then separately in each block below. Any hit withholds that coefficient. Empty intersections never count. Both tests restrict to the coefficient's rows, including inside a block with several terms. Use the outcome tolerance on the scored rows of each test.
- A block is a group whose fitted predictors the equation can vary independently of all other groups. A group can have one fitted value, a line or several terms of its own. The check splits separate lines for V = 0 and V = 1 even beside another regimen or visit with a smooth curve. It does not cut a single line into its individual points.

**Compute the blocks before selecting followers.** For one cause stack the evaluated design X across people and cells in the projection. Exclude zero observation weight, zero projection weight and all-zero design vectors. Keep repeated rows for masses. Take the first linearly independent rows in order until there are p for p terms, forming B. Compute C = X B⁻¹. Join basis positions that occur together with nonzero entries in a row of C, taking transitive closure. Assign that row to their component. A coefficient j reads the components meeting the nonzeros in row j of B⁻¹.

Indeed, with θ = Bβ the predictors are Cθ. Multiplication of the score by B⁻ᵀ gives each summand the same component as its predictor. The component spans form a direct sum. In any independently variable split, the sum of the pieces' ranks equals total rank, so the basis rows in each piece must span that piece. No join can cross such a split. Thus the partition is the finest possible and independent of basis ([details](probes/rev4/rules.md)).

**Compute support without a cutoff.** If there are p distinct live rows, use them as B directly. Each row then selects one basis position and j reads it exactly when that entry of B⁻¹ is nonzero. Otherwise form J = Σ wᵢ hᵢ dᵢ xᵢ xᵢᵀ, with observation weight w, projection weight h and inverse-link derivative d at the fitted predictor, evaluated as in `msm.py:2305-2313`. Test entry j of J⁻¹xᵢ for nonzero. Positive factors and common normalisation cannot change this decision. In a read block an entire cell can still have zero loading.

Use exact ratios of the evaluated binary numbers, including the link slopes, throughout these support calculations. Clear denominators by design column and separately for w, h, d before multiplying. Use integer dot products and rational elimination for rank, coordinates and solves ([prototype](probes/rev4/support.py)). Diagonal column scaling just rescales rows of each inverse map to coefficients. Do not round rows, threshold a loading, invert the rounded fitted Jacobian or substitute a least-squares projection. The decision concerns the supplied numbers. Existing refusals stand. If exact arithmetic cannot settle support, the basis or solve fails, or live curvature is nonfinite or nonpositive, withhold every unresolved coefficient of that projection under `constant_node_plugin`, saying “Could not determine which rows this coefficient reads.” Record no invented constant level.

**Why a coefficient has rows of its own.** With columns 1−V and V, the second coefficient is the rule mean among people with V = 1. In 86 of 240 draws their treated followers had one cost while the other group varied. All 86 intervals were shown and none covered. With an intercept and slope the slope loads on both groups and missed in 44 of 44 such draws. Splitting by block catches both forms. A separate line in each group (1, V, Z, V·Z) also failed in 29 of 40 draws, with 0 covering. Removing one distinct row at a time catches none. The block test catches all 29.

**Why the earlier visits.** A rule may treat by a covariate at visit 1 and treat everybody at visit 2. The last visit then has one level, which varies. The people treated at visit 1 can still hold one value. In such a law the interval was shown and covered in 0 of 91 draws. Reading the last visit alone flags none of them.

**Only the full sample decides.** A refit that a cluster jackknife or replicate weights make reads the rule for a whole node or arm and not this one, in the longitudinal and in the point engine. Such a refit gives a valid estimate, and a level that is constant only without one cluster is exactly what the jackknife measures. Without this, one constant level in one refit would withhold the estimate as `jackknife_refit_plugin`: the reviewer's one-visit case loses its interval to one refit of 750 rows, and with the check off there it keeps the standard error of today with no failed refit. A refit with an empty arm or a failed regression still counts as failed. The bootstrap reads no status already.

### 2.3 Alternatives rejected

| rule | why not |
| --- | --- |
| Rev 6 of X345: a share with a borrowed variance, a supplement for each level, an exception for one or two units | the challenge: coverage .62 and .66 below both bounds, 0 of 4,022 through the exception, 0 of 1,285 for a contrast per 100 |
| A share with the largest variance that a yes/no outcome can have, 1/4 in place of the borrowed one | A share of .05 shortens the standard error by at most 2.5%. It gives means back when the rule treats few: 1,119 of 1,156 in the law with 2% treated and risk .005, where they cover .948. It gives back no contrast in any law and none of the 306 estimates of four registered streams. It needs the coefficient of each route and a record that every later contrast carries. X387 takes it up, since a user who gets the mean without its contrast gains little |
| Withhold a cost only, and leave a yes/no outcome | a sparse group with high risk covers .619 and .664. Constructed laws with a few heavy rows cover less than .10 (`widen.py`). The ordinary yes/no laws tried cover .86 or more, most of them .93 to 1.00, so this is the closest alternative. It would leave intervals labelled `supported` that miss a third of the time |
| Read only the last visit, or only the visits that the plan changes | the two laws of section 2.2 |
| Keep the yes/no interval and add the largest variance that the level can hide | promising, but it is a new interval that needs a study of its own (question 1) |
| Let a user declare a true range for a cost | a new option with a new claim. The other levels' means answer most such questions |

### 2.4 The text of the shipped supplement

For a whole node with no event, the supplement uses $\hat h_U(1-\hat h_U)$ as the largest variance of a row. That holds when the rows have like risks and $\hat h_U\le .5$, which at 95% needs six units. With fewer the largest variance is 1/4: with one unit the supplement uses .024. With unequal weights or cluster sizes and one row of high risk it is not a bound: the challenge's law covers .49. The page and the docstring of `node_variance` say "at most" and get this condition. The number does not change here, because its registered study passes. [X387](../X387/scope.md) decides whether it should be capped.

## 2a. Four questions

1. **Can it work at all?** Yes. The [prototype of rev 1](probes/rev1/proto.py) withholds the right estimates on each route of [routes.py](probes/rev1/routes.py), and that of [rev 2](probes/rev2/proto.py) also on each failing draw of the challenge ([failing.py](probes/rev2/failing.py)). On the laws of the challenge the rule needs no number: every draw that failed there was chosen to have a constant level, so each loses its interval once the scored rows and the visits are right.
2. **Which routes reach the code?** The table in section 4.
3. **Which input would break the rule?** (a) A cost with many levels, such as a dose of 0 to 20 pills under a shift: a level with one row is likely, and the mean then loses its interval. This is the harshest consequence, and the docs say it: declare the dose continuous when a smooth dose response is meant. (b) A tilt near 1 loses its interval as a strong one does, though it hides little. (c) Two outcomes equal up to rounding: the tolerance. (d) A rule with one exception in the level: shown, as X345 leaves it. (e) An event curve on a fine grid: more horizons are lost than kept in small samples.
**Three attacks on rev 4** ([models](probes/rev4/attack-models.out), [floors](probes/rev4/attack-floors.out)).

1. Opposite smooth predictors for always and never, zero for the rule. Testing the entire block wrongly removes 60/60 slope intervals, 56 covering. Its loaded rows keep all 60 and flag the intercept 60 times.
2. The five-term projection at 15 clusters gives 0.5647598 both ways. A measured identity floor of 6 and a final rule mean at 40 disagree until the final maximum gives both 40.
3. One dropped pair at six clusters moves the pilot ratio from .700252 to .699. With no property change, the decision at 39 moves from pass at 1,000 to fail at 5,000. A floor of 7 must reach 40.

Across [26 fresh cases](probes/rev4/results.md) the exact test agrees with the known groups on all 1,560 draws, including both survival recursions and competing causes. It retains 420/420 smooth controls. It flags 33/60 one-person and 35/60 four-person site coefficients. The former have no interval today. The latter lose five, all covering.


**The ten points of the scope**

| point | answer |
| --- | --- |
| 1 borrowed variance, 4 order of the supplement, 5 the bound of the supplement | no share and no supplement for a level. The text of the shipped one is corrected (2.4) |
| 2 one or two units | no exception. The price is in section 1 |
| 3 later contrasts | the status passes to each function of the means. A contrast per 100 is withheld in the prototype. T5 |
| 6 the coefficient of a row | only whether it is zero matters, and each kind of curve brings its own (2.2). The stacked regression does not share the clever covariate's zeros. T3 |
| 7 survey step and replay | the status survives both in the prototype. There is no label to lose. T6 |
| 8 inherited losses | the replay reads finished estimates, contrasts included (section 5) |
| 9 few-cluster floors | 40 for all reachable entries unless a complete new measurement permits less, subject to final maxima (section 5) |
| 10 a test with real separation | T8 |

## 3. Code

| # | file | change |
| --- | --- | --- |
| 1 | `lseq`, beside the function of X345 line 12 | `scored_rows(data, fit)` gives the rows of 2.2. `constant_levels(data, fit)` returns the visit, level, value and number of units of each constant level. X345's function reads the same rows |
| 1a | `longitudinal/baselines.py:255` `stacked_gcomp_curve` | also returns which rows have a nonzero multiplier at the last node, and the fit keeps them in a new private field of `RegimenFit`, `None` elsewhere. A fit whose last node fitted no model keeps the clever covariate |
| 2 | `interventions/policy.py`, beside `policy_moves_dose` | one function says whether a policy maps every level to itself, from the component codes that both engines already evaluate per level (`:5721`, `component_codes`). For a joint policy it asks each component, with `joint_policy_moves` for the doses. `lest` builds from it, and from the tilt factors, whether a plan is the observed course up to a horizon. The builders `_estimates` (`:6381`), `_policy_estimates` (`:6700`) and `_msm_estimates` (`:7471`) read it for each fit. The replay `_refit_bound` calls the same builders. `policy_moves_dose` and `_natural` keep their present use in the variance |
| 3 | `_parameter_status` (`lest:7116`) | X345 line 12a passes it a status for a whole node. The levels join there, for every outcome and also for a hazard fit. The supplement of an in-reach fit stays where all scored rows of the horizon hold one value, and only there. A fit with `at_risk_levels` (separable effects) is not read by level. The block of an isotonic value is passed as the fits it reads, also in the replay (`lest:15754`). The status is set before design inference and before any derived estimate, so that these see it |
| 4 | `lest:7471,7558-7560,7607-7627`, X345 `9318aa3d` at `lest:7584-7586,7642-7643` | Keep X345's whole-node stamp. Beside `_model_scope.py:110-131` add a private helper returning block ids and row support per term from 2.2, once per solved cause. Pass the pooled and per-block masks as `support=` to `constant_levels` inside the term loop and combine by `precedent_status`. Keep existing `cells_read` for its existing tasks. Use first-order support even with leverage correction, for both recursions, SDR and IPSI. Include the term and block in diagnostics |
| 4a | `_longitudinal_floors.py:38-55`, `_inference_status.py:445-466,789-805` | section 5, keyed maxima in two passes. Assert the final table in `tests/unit/test_few_cluster_longitudinal_committed_record.py:243-255,272-310` |
| 5 | `longitudinal/baselines.py:666` | nothing of its own beside line 1a. T3 checks both baselines. On their event curves the outcome is the horizon's event, grouped by each categorical visit up to that horizon |
| 6 | the refitters of `_replicate_refit` (`lest:8150`) and of the cluster jackknife, and the two of the point engine (`tmle:6265-6279`, `tmle:6354`) | a private flag on the refitter copy turns the levels off, beside `simultaneous = False` |
| 7 | `tmle:12755` `_arms_read_by_code`, and its caller (`:11840`) | for a regime, learned rule, tilt or policy the check reads the arm's rows with a nonzero density or ratio for that code, not the whole arm. The exemption of a policy reads the function of line 2 in place of the moved scored rows. An arm mean and a model coefficient keep X345's answer. A fold-evaluated call takes the status of the whole sample, as today. `AdaptiveIPTW` (X345 line 8) calls the same function. Its strata pass their rows |
| 8 | `_inference_status.py`: `constant_node_plugin` and `constant_arm_cell_plugin`, and `BOUNDARY_NODE_OUT_OF_REACH` | the texts, and one new key for a level: no bound here covers people with unlike risks |
| 9 | `_warn_parameter_statuses` (`lest:7325`) and `constant_node_parameters` | the warning names regimen, visit, level, value and units, up to the ten names it lists today, and the warning of a point fit names the arm and the value. Advice: when the value is fixed by design, take it as known; else use a regimen or a longer horizon whose levels vary. It promises no interval |
| 10 | `inference/node_variance.py`, docstrings | section 2.4 |

No new estimator, option or status.

**Not touched:** `constant_nodes`, `constant_target`, `_separated`, `boundary_loadings`, the estimates, every variance.

## 4. Tests

New module `tests/unit/test_constant_level.py`. One helper draws a panel with a chosen constant level.

| test | asserts | mutation that must fail it |
| --- | --- | --- |
| T1 | one visit, a varying node, a rule, a cost constant at 0 and at 5, and a yes/no outcome at 0 and at 1: the mean and its contrast are withheld, "never" is shown, and every estimate and `plugin_std_error` equals that of the fit with the check off, bit for bit. This is asserted on an ordinary fit, whose variance does not depend on the status | read the whole node only; the yes/no condition |
| T2 | the rows: a differing row of weight 0, with a missing outcome or outside the rule does not make the level vary. One differing scored row does. A level with one row is constant. Two levels constant at different values are withheld. `.1 + .2` beside `.3` is one value, also beside a huge value on a row that is not scored | each part of the mask, each with a differing row that only this part removes; an exception for one unit; an exact comparison; the scale of all rows |
| T3 | routes, by the table below, `IPSI` with its own residual weight among them, each with its withheld names written in the test. The stacked regression on the reviewer's design: withheld when only the treated with W = 1 are constant, shown when one of them varies, and the multiplier of the treated with W = 0 counts as zero after the fit weights. `SurvivalDRTMLE` and `SurvivalCTMLE` admit static arms only, so they are controls: a constant arm keeps today's answer, and a forced override of the status must fail the test. Separable effects: no relapse at the horizon in the arm that gives the other cause leaves the interval, estimate and standard error as they are, and none in the arm that gives relapse withholds it | skip the route; the clever covariate in the stacked fit; the union of the two arms |
| T4 | visits: the law of 2.2 (rule at visit 1, everybody at visit 2) is withheld. A repeated outcome loses only the horizon at which the level is constant. A design with one treatment is read at that visit at every horizon. A plan with one fixed and one natural visit is withheld for a constant level at the natural one, in both orders. An event curve is read at the horizon's event of the estimate's cause, for both survival models and both baselines: with the same people at risk, swapping the two causes at the horizon moves the status to the other cause, and an event at an earlier visit does not make the level vary | the last visit only; the changed visits only; the wrong horizon; all causes in place of one |
| T5 | later functions: `contrast()` times 100, `ratio()`, `rmst()` over a flagged horizon, `incidence_total()`, the restricted contrasts, the isotonic value whose block holds a flagged horizon, the band beside members that stay, and a flagged result that was saved and loaded are withheld or leave the estimate out. `rmst()` up to the flagged horizon reads the risks before it and is shown, and one horizon further it is withheld | replace the inherited status by `influence_curve` |
| T6 | separate fits: a replicate design, linearized and refitted, clusters, the cluster jackknife, three repeats, five folds, and `_refit_bound` at other bounds keep the status. A panel whose level is constant only without one cluster keeps its jackknife and its refit interval, in `LTMLE` and in `TMLE`, with an empty list of failed refits, while a refit whose whole arm is constant is still listed. The bootstrap has no failed draw. A full sample with a constant level under a refitted design falls back to the linearized variance, as a withheld status does today, and the test asserts that number | stamp before the survey step only; let the refits read the levels |
| T7 | what reads no level: a tilt of 1, a plan that leaves visit 1 alone and has at visit 2 a joint policy whose category stays and whose dose moves by 0, and a policy that returns the received treatment, in `TMLE` and in `LTMLE` alike, and a continuous dose. What does read levels: a tilt of 2, the same plan with a dose moved by .1, a policy that moves only people without an outcome, a policy that moves only a level that no row at that history shows, and a stochastic regime whose declared density equals the fitted one | the declaration alone; the moved scored rows alone |
| T8 | separation stays apart: a fold-average fit with real separation inside one fold and a constant level in the panel keeps both records. The test reads the separation record and the level record each on its own, not the one status that wins. A yes/no fit whose level is constant and whose node has a root is not separated | let `constant_nodes` return the visit of a level |
| T9a | With the check off assert shown first. For 1−V,V withhold the high term only. For 1,V withhold the slope only. Vary one high treated outcome and retain both. LTMLE, SDR and IPSI, one per engine. Include a second regimen with a separate coefficient that stays shown | X343 alone, a shared regimen mask, stamp all, loading alone |
| T9b | Use [fresh.py](probes/rev4/fresh.py) cost seeds 3854101 flat and 3854100 varying. For three, ghosts, units, masses, regimens, visits, crossed, loglines, sdr and tilt assert the indicated difference withheld only on the flat draw and base shown on both. Add the closing mixed design 1,V,(1−V)Z, with Z also scaled by 1,000, and 1,V,Z,V·Z with and without V·Z² on a flat high group. Include ghost rows once with zero projection and once with zero observation weight. Assert live block membership explicitly | global saturation, either dead weight included, rank deletion alone, pooled rows, a single test across visits or regimens |
| T9c | Survival and competing draws 3855100 and 3855101, first cause, both recursions with a separate early line, then separate final lines on hazard. Only the first draw loses the high difference. Keep the base and check scored sets against followers at risk. Repeat the two hazard fixtures of repeat.py with one coefficient per visit and group on the saturated one. Assert that only the high final group loses its interval when the other three groups vary. On the seven smooth controls at 3854100 keep the Z interval and a single block | omit hazards, pool causes or count earlier events, split every distinct row |
| T9d | `tiny` in [repeat.py](probes/rev4/repeat.py) and small in fresh.py, flat high group, withhold intercept too. For 1,.7V with high mass 10⁸ and low mass 1 (seed 38500) assert the high loading exactly absent for intercept and present for slope. Duplicate columns still refuse. Force an indeterminate derivative and assert the unresolved message | either relative cutoff error, spurious cancellation from the normal matrix, treating unresolved as clear |
| T9e | Equal weights at (1,x), x = −1,0,1, β = (.75,.5). Assert middle slope support absent for identity, present for log and logit and for identity after increasing the last weight by one floating-point step. In [attack_models.py](probes/rev4/attack_models.py) seed 3856100 keep the smooth slope, withhold the intercept. Use 1,V,x,V·x with x = −1,0,1 in each V group, equal positive weights and scored treated costs (0,10,0) and (1,2,3). The two endpoints in the first group alone flag the slope difference. Assert it on the helper | least squares for all links, whole block without loading restriction, loading pooled without intersecting blocks |
| T9f | Use [attack_floors.py](probes/rev4/attack_floors.py) for the two floor inputs of 2a. Assert equal labels for the two identical estimates after the raise. Vary order of duplicate raises and exercise the special all-link maximum. Omitting the low-count pair or using old pilot gates must leave the wrong decision in the fixture | raw maximum, last write wins, property-only or truncated pilot |
| T10 | one visit in `TMLE`: a rule whose treated rows are constant while the arm varies is withheld and a static regime of the same arm is shown, for a rule, a stochastic regime with zeros, a policy, a learned rule and a stratum. A tilt reads the whole arm, because its factors are positive: a whole constant arm withholds a tilt of 2 and not one of 1, and a varying arm keeps both. `AdaptiveIPTW` with declared probabilities: a rule and a stochastic regime, both forms, and a stratum; with a missing outcome its status stays `estimated_mechanism_plugin`. The **level flags** agree with those of `LTMLE` on the same scored rows. The warning names the arm and value | read the whole arm |
| T11 | a whole node of a yes/no outcome in reach keeps its supplement bit for bit, as does a static regimen. An event curve with no event at visit 1 keeps today's answer there and is withheld at visit 2 when only a level is constant there | let the level rule come first; excuse a level by any earlier empty visit |

The build also turns around one expectation of X345's T14a: a dynamic rule with one constant level in a varying node is withheld now.

| route | answer |
| --- | --- |
| `LTMLE`, `SDR`, `IPSI`, Riesz fit, IPW and g-computation baselines, policy-weighted variance | T3 |
| hazard `LTMLE`: one visit, several, a treatment set once, covariates after baseline, pooled hazards, two causes with one removed | T3, one case each |
| joint learners, a joint categorical treatment (its levels are the joint ones), `isotonic=True` | T3 and T5, one case each |
| `SurvivalDRTMLE`, `SurvivalCTMLE` | unchanged, static arms only. T3 has a control |
| separable effects | T3 |
| working models of `LTMLE`, `SDR` and `IPSI` | T9 |
| `TMLE`: strata, fold-evaluated estimates, raw and calibrated comparison, retargeting, repeats, the benchmark of a learned rule, contrasts, refits, bootstrap | T10 for the first five, T6 for refits and bootstrap |
| folds, repeats, clusters, weights, replicates, replays | T6 |
| contrasts, bands, stored copies | T5 |
| learned regimen, fold-average plan | T3: each draw is judged on its own scored rows |
| empty level | unchanged: a level that nobody followed has no scored row |
| unconverged fits | T8 |
| `ParametricGFormula`, continuous dose | untouched, T7 |

## 5. Studies

**No new registered study.** The row makes no new claim about an interval. It only withholds, and T1 to T11 check that exactly.

**Before any library code** the build runs a status-only replay on main as X345 left it. The masks of 2.2 are evaluated from outside, as in the prototype, and nothing in the library changes. Counting flags alone can stop the row but cannot clear it: whether a gate holds depends on the hits that disappear.

1. **Which studies.** The build starts from all 248 registrations, with those that keep only summaries and those that read bands, and keeps every one that reports a mean of section 1 or a function of one. The table in [studies.md](studies.md), section 2 names those with a constant level at the last visit. Not counted there, and to be found first: hazard fits, natural visits and visits before the last, tilts, policies and learned rules, working models, and one-visit rules.
2. **Which draws.** The masks of a known rule need the data only, so all registered draws are made again from their seeds and masked. A mask from the data alone is used only where it contains every possible flag. A plan that is fitted (learned rule, tuned policy), a stacked regression and a working model whose loadings depend on the fit need the fit.
3. **What is replayed.** Each flagged draw is fitted with the status put in where the means are built, so that design inference, contrasts, bands and the study's own contrasts follow from it. The study's **own reader** then reads the result, and its own summary computes each gate from the committed rows with these replaced. A study that keeps only summaries is computed again from the draws, first without the masks, which must give the committed summary.
4. **Stop** when a gated cell loses its pass, a required gate cannot be computed (a band that misses a declared member is such a case), or a gated input stays unresolved, and report it. A reporting row that stays unresolved is listed in the PR as unresolved, never as unchanged.
5. After the code is finished, the same draws are fitted with it, and availability and row must equal the replay. Once the floors are set, the label is looked up again on **every** draw of a study with clusters that reads a raised entry, flagged or not. Labels are compared with that lookup, and limits with the committed ones. Changed rows go into `tests/canonical/recorded-before.md`.

**Readers that ask for the interval directly** raise when it is withheld. Known to meet such draws: `sdr_repeated_properties.py:731` (21 of the 31 flagged draws of its 1,000), `canonical_longitudinal_sdr.py:630` and `:642` (2 draws). Candidates: `ltmle_repeated_properties.py:986`, `ltmle_survival_properties.py:356`, `ltmle_survival_crossfit_properties.py:449`, `ltmle_competing_properties.py:372`, `_learned_regimen_k3_law.py:876` and `:929`, `canonical_hazard_mtp.py:519` and `:531`, `canonical_hazard_msm.py:319` and `:331`, `hazard_msm_properties.py:685`, `:735` and `:829`, `hazard_multinode_properties.py:846` and `:1140`. Only a reader that meets a newly withheld estimate changes, to `reported_inference`. For a longitudinal estimate with an ordinary variance that returns the committed number bit for bit. For a point estimate the limits are empty, and `evidence/schema.py:153-183` counts the draw as a miss. No gate, threshold, seed or count changes.

**The few-cluster floors.** They come after the code. `few-cluster-longitudinal-designs` and `few-cluster-longitudinal-msm` count a withheld interval as a miss, and their floors ship in `_longitudinal_floors.py`. Rare events make constant levels common there: 15%, 22% and 38% of the draws of three designs at 8, 15 and 30 clusters. So floors of a dynamic rule will rise.

These two tables decide labels. A floor too low can imply measurement where none supports the interval. A floor too high adds a label. Use **rule (b)**. It needs no screen to exempt an entry. Rule (a), masking property and both pilot streams and counting fit-dependent support as flagged, raises 258 of 281. Saving the other 23 labels would require maintaining the complete dependency check. The [cost and queue](floor-count.md) and [entry list](probes/rev4/entries.csv) use effective floors.

1. **Default to 40.** Start at the shipped `LONGITUDINAL_ESTIMAND_FLOORS`. In both families on every categorical design take `rule_mean`, `rule_contrast`, `stochastic_mean`, `stochastic_contrast` and `msm_{identity,log,logit}`. For every present entry below 40 set a provisional 40. This raises 95 rule, 92 stochastic and 94 coefficient entries before exceptions. It includes coefficients that could be fitted with only static plans because they share the entry. All other entries keep their shipped floors subject to step 4. Preserve missing kinds.
2. **Freeze the queue before running.** A unit is one study and design. Pay for every key once across families, mechanisms, estimates and links. Include both pilots as triggered and the full property ladder for that design, even below today's floors, so the driver can resolve deferred cells. Use [order.csv](probes/rev4/order.csv) ranks 1–14 in order, 91 entries at an estimated 342.25 CPU-hours. Rank 15 would reach 384.11. The pricing formula, ties and checkpoint limits in [floor-count.md](floor-count.md) are part of this rule. No substitution or extension from early stops. Hard cap 384 CPU-hours combined. Ask the owner about extra time using actual costs, without waiting or spending more.
3. **Only a complete new run can replace a provisional 40.** Classify the selected designs of both studies as fix reruns to lift the conservative label. Unselected reachable entries lose the claim below 40. Unreachable kinds are unaffected. Declare separately and review before launch. With finished code and provisional floors, restrict the study's `Spec.designs` to the one design (`few_cluster_longitudinal_designs.py:643-661,735-756`). Keep both families, original seeds, sizes, counts, gates and stopping rules. Every pilot draw counts, including below the floor. Redo all 400 scaled draws per key and 400 per requested step key for both mechanisms, adverse removal, step selection, licences, heavy flags, deferrals and follow bounds (`few_cluster_longitudinal_pilot.py:180-229,237-246,266-302,314-418`). No adverse plan in the projection pilot's bounds. Use the new gates with the driver's full positive and control streams, losses and looks, resolution and `routes` (`few_cluster_longitudinal_looks.py:360-375,734-799,872-918`, `few_cluster_longitudinal_record.py:482-569,671-745`). Regenerate draws from seed. Keep a separate record without patching sums. For a complete routed entry use max(shipped, routed). A refused, missing, unowned, incomplete or unresolved route stays 40. Keep shipped follow limits. If a new rule or stochastic minimum follow share exceeds the shipped minimum for that family, design and class, leave the mean and contrast for that class at 40. For every projection link require the larger of its own pilot minimum and the applicable mean minimum for each class to be no higher than the shipped model limit, else leave it at 40 (`_inference_status.py:607-636`).
4. **Inherit last.** Merge raw floors and all existing and new raises by maximum on (family, design, kind), combining model tuples link by link and skipping absent values. Replace the provisional value with the result of step 3 before merging. Finish the means and contrasts first. For every identity entry take the maximum with **all final** mean and contrast entries for that family and design. For `IN_SAMPLE_LTMLE_DESIGN` apply the final `arm_mean_always_never` minimum to every link in each family, as at `_inference_status.py:464-465`. Emit at most one raise per key in `ENTRY_RAISES` and one tuple per family and design in `MODEL_ENTRY_RAISES`, with reasons separately recording measured, inherited and precautionary floors.
5. **Interpretation.** The same keyed streams repeat the observed prefix. Later looks may reach new draws. Starting floors, eligibility and costs depend on earlier results and stopping times. Freezing the queue prevents discretionary changes. It gives no independent confirmation and the original error rates do not carry over. Put this in the record and the docs.

[Checks](probes/rev4/attack-floors.out) reproduce both failures and enforce inheritance after every single mean or contrast raise. [Restricted driver checks](probes/rev4/gates.out) reproduce all 66 old routes on six designs. These are checks of the rule. No new floor has been measured.

**The cost to a user** is a label: with fewer than 40 clusters the estimate of a dynamic rule on such a design shows the same limits, marked as not measured at this count. In five draws tried with the entry raised from 30 to 40 all limits stayed and three labels changed.

## 6. Plots and assessment

No new estimator, engine, target, option or status, so `KINDS` and the plot result matrix gain nothing.

| operation | answer | shown by |
| --- | --- | --- |
| forest plots, `summary()`, `to_frame()`, `curve()` and its plot | the estimate is drawn without an interval, as under the status today. A curve has gaps in its band | T5, one case in `test_plotting_result_matrix.py` |
| `contrast()`, `ratio()`, `rmst()`, `incidence_total()`, `simultaneous_bands()` | inherited, or left out of the band | T5 |
| `truncation_curve()` | the status at each bound, from the rows that this bound scores | T6 |
| `validate()`, `assess()` | run, and show the status and its count | T5 |
| sensitivity analyses that need an interval | refuse or withhold as under the status today | T5 |
| nuisance diagnostics, balance, overlap, learner assessments | unchanged: they read no interval | none needed |

## 7. Docs

- `technical-reference/longitudinal-tmle.md`: "A node with no event" gets a part on treatment levels. The sentence of X345 that names the gap goes. The statement that a grid node without an event has a constant regression holds for the horizon's visit only, and the text says so and names X386's gap. The supplement gets the condition of 2.4.
- `technical-reference/inference.md`: "Small-sample scale" and the two rows of the status table. `architecture-invariants.md:317-363`.
- `point-treatment-tmle.md`, `sequential-baselines.md`, `scope-and-refusals.md:68` and `:164`, and the pages of `SDR`, `IPSI`, survival and learned rules: one sentence each.
- `user-guide/longitudinal-estimators.md` and `user-guide/inference.md`: when it happens, that intervals that cover are lost too, what to do, and the advice on doses with many levels. **Beside the rule, what it does not find:** a constant treatment history or covariate group, a level with one or two exceptions, a visit before the horizon without an event, a continuous or mixed dose, and the observed course. A shown interval is no proof that none of these is there. A longer horizon can still lack events.
- Both guides and the working-model part of `technical-reference/longitudinal-tmle.md` get this example. “Separate fitted lines for two groups are checked separately. With 1, V, Z the groups share the Z slope. The check can miss a constant level within V = 1. In a cost example the V interval covered in 0 of 29 such draws. At the horizon, count followers with observed outcomes and list the smallest and largest outcome by V and treatment received at each visit. For events, use only followers still at risk and the event of interest at that horizon. Equal limits in a nonempty group deserve attention even if the interval is shown.”
- `roadmap.md` F31 and F41, the few-cluster page and the release note. Distinguish a default 40 from a measured failure and state the limits on reuse in section 5.

## 8. Order of work and dependencies

1. Wait for X345 to merge, and start from main.
2. The replay of section 5, steps 1 to 4. It can stop the row.
3. The code with its tests, lines 1 to 6 and then line 7.
4. The readers, the floors, and then step 5 of section 5.
5. One review of the row's own when the same model family wrote plan and code, then the independent review of the finished change, before the PR merges.

X334 and X327 touch `_inference_status.py` and the longitudinal texts. First ready lands first. X382 changes how a row of weight 0 counts in `constant_target`; this row already reads rows of positive weight.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Should a yes/no outcome keep a wider interval in place of none? | Not in this row. The largest variance that a level without an event can hide has a closed form for any risks and weights ([widen.py](probes/rev1/widen.py)): when outcomes are independent, the risks that remain possible satisfy $\prod(1-p_i)\ge\alpha/2$, each risk counts with at most 1/2 in $p(1-p)$, and with equal weights and $\hat h_U\le.5$ the bound is the shipped $\hat h_U(1-\hat h_U)$. The probe caps $\hat h_U$ at .5, the shipped code does not. It makes the standard error 11% longer with a tenth treated and covers .973 there. It still covers .124 in the stress law of six rows with large weights. It needs a registered study and the handling of contrasts, so it is a row of its own after this fix, [X387](../X387/scope.md). The coordinator chose this on 2026-12-30, not Eric, who can change it until the build merges. The choice was made on figures that were too low for yes/no outcomes. The corrected ones (section 1) make X387 more urgent. The recommendation stands, because an interval that covers .62 cannot be told from the others here |
| 2. Should the level rule for one visit be a row of its own? | No. It is the same defect and the same rule, and a one-visit `LTMLE` and `TMLE` must not disagree |
