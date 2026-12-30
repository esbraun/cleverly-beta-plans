# X385 plan: no interval for a mean when a treatment level it reads shows one outcome value

Rev 3, 2026-12-30.

Code is cited at cleverly-tmle `3447345d` (main). `tmle` is `src/cleverly/estimators/tmle.py`, and `lest` and `lseq` are `estimator.py` and `sequential.py` in `src/cleverly/longitudinal/`. The build starts from main once [X345](../X345/plan.md) is merged, and "X345 line 12" means the table in section 3 of that plan. Numbers are in [probes/rev3/results.md](probes/rev3/results.md), [probes/rev2/results.md](probes/rev2/results.md) and, for the parts that did not change, [probes/rev1/results.md](probes/rev1/results.md). The [first](independent-plan-review.md) and [second](independent-plan-review-repeat.md) challenge and the answers to [each](independent-plan-review-check.md) [of them](independent-plan-review-repeat-check.md) are beside this file.

**In short.** A treatment rule can treat some people and not others. When all the treated people that such a rule reads have the same outcome, the standard error leaves their part out, and the interval is still shown. For a cost it covered the truth in 0 of 930, 0 of 1,023 and 0 of 4,022 simulated draws. This row withholds the interval of every estimate that reads such a level, whatever the outcome is. It has no share, bound or threshold. Its price is high for yes/no outcomes: most of the intervals that it withholds there would have covered. [X387](../X387/scope.md) is to bring them back.

## 0. Sources read

| source | what it gives |
| --- | --- |
| [scope.md](scope.md), with the ten points that the challenge settled | what a rule here must do |
| [X345 plan rev 8](../X345/plan.md), sections 2.1 to 2.2a, and its [first](../X345/independent-plan-review.md) and [second](../X345/independent-plan-review-repeat.md) reviews | the defect, the tolerance, the rows that count, the rule for a whole node, and the scripts of the failing laws |
| [rev6-rule.md](rev6-rule.md) | the rule that failed |
| `tests/studies/few_cluster_{sequential,floor,moments,longitudinal_looks,longitudinal_record}.py` | how the few-cluster floors are decided |
| `docs/technical-reference/longitudinal-tmle.md`, "A node with no event"; `src/cleverly/inference/_silent_outcomes.py` | the shipped supplement for a whole node, and the shares of X343 |
| `tmle:12755` (`_arms_read_by_code`) | why the natural course reads no arm |

No paper was read. Section 2 is arithmetic on the plug-in variance and claims no new interval.

## 1. Scope

**Ships**

1. A longitudinal mean takes `constant_node_plugin` when a treatment level that it reads holds one outcome value (section 2.2). Every outcome, every engine with an influence curve, and both survival models.
2. A contrast that reads such a mean takes the status, and so does a coefficient of a working model (`msm=` in `LTMLE`, `SDR` and `IPSI`) that reads a constant level among **its own** rows.
3. The same rule for one visit: the mean of a rule, stochastic regime, tilt, policy or learned rule in `TMLE`, and of a known rule or stochastic regime with declared probabilities in `AdaptiveIPTW`, takes `constant_arm_cell_plugin` when the rows of an arm **that it reads** hold one value. X345 checks the whole arm only. A rule whose own treated rows all cost 0 is shown today, and covered in 0 of 95 draws. `AdaptiveIPTW` accepts no other kind, and with an estimated mechanism or a missing outcome it shows no interval already (`iptw.py:24-46`, `:381-386`).
4. The texts say which visit, level and regimen caused it, and what to do.

**Changes for a user.** The interval, p-value and standard error of such an estimate disappear, and `plugin_std_error` stays under `constant_node_plugin`. No point estimate, standard error or interval changes on an estimate that keeps its interval. Its label can change: with fewer than 40 clusters more estimates of a dynamic rule carry the few-cluster label, because the floors rise (section 5).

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
- A combination of levels over visits (a treatment history) or a group of covariate values that holds one value, except the groups that a saturated working model names itself (2.2). F41 records the same limit for an arm mean.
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
- A coefficient of a working model is judged on the rows that it reads. Its loading on row $i$ of a regimen and horizon is its entry of $J^{-1}h\varphi$, the projection matrix times the weighted design. The scored rows of 2.2 with a nonzero loading are its scored rows, by the relative tolerance of `cells_read` ($10^{-9}$). The levels are tested among them, for the iterated-mean and the hazard recursion, `SDR` and `IPSI`.
- When the working model has as many distinct design rows, over people, regimens and horizons, as it has terms, it is saturated: each coefficient is a sum of means of the groups that share a row. Then the levels are tested in each such group with a nonzero loading.

**Why a coefficient has rows of its own.** With the columns 1−V and V the second coefficient is the mean of the rule among people with V = 1. Its treated people had one cost in 86 of 240 draws while those with V = 0 varied. All 86 intervals were shown and none covered. The same model with an intercept and a slope in V hides the same group behind a loading that is nowhere zero: 44 of 44 slopes were shown and none covered. The second bullet makes the two ways of writing one model agree. A model that is not saturated smooths over groups, and a constant group in it is a covariate group, which section 1 leaves out. X343's rule finds neither case, and it showed 364 of 364 coefficients of a cost that missed the truth.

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
4. **What ends the row?** A registered gated cell that loses its pass, or that cannot be computed, because of the rule.

**The ten points of the scope**

| point | answer |
| --- | --- |
| 1 borrowed variance, 4 order of the supplement, 5 the bound of the supplement | no share and no supplement for a level. The text of the shipped one is corrected (2.4) |
| 2 one or two units | no exception. The price is in section 1 |
| 3 later contrasts | the status passes to each function of the means. A contrast per 100 is withheld in the prototype. T5 |
| 6 the coefficient of a row | only whether it is zero matters, and each kind of curve brings its own (2.2). The stacked regression does not share the clever covariate's zeros. T3 |
| 7 survey step and replay | the status survives both in the prototype. There is no label to lose. T6 |
| 8 inherited losses | the replay reads finished estimates, contrasts included (section 5) |
| 9 few-cluster floors | 40, unless no draw is flagged or a full new run of the study's driver gives less (section 5) |
| 10 a test with real separation | T8 |

## 3. Code

| # | file | change |
| --- | --- | --- |
| 1 | `lseq`, beside the function of X345 line 12 | `scored_rows(data, fit)` gives the rows of 2.2. `constant_levels(data, fit)` returns the visit, level, value and number of units of each constant level. X345's function reads the same rows |
| 1a | `longitudinal/baselines.py:255` `stacked_gcomp_curve` | also returns which rows have a nonzero multiplier at the last node, and the fit keeps them in a new private field of `RegimenFit`, `None` elsewhere. A fit whose last node fitted no model keeps the clever covariate |
| 2 | `interventions/policy.py`, beside `policy_moves_dose` | one function says whether a policy maps every level to itself, from the component codes that both engines already evaluate per level (`:5721`, `component_codes`). For a joint policy it asks each component, with `joint_policy_moves` for the doses. `lest` builds from it, and from the tilt factors, whether a plan is the observed course up to a horizon. The builders `_estimates` (`:6381`), `_policy_estimates` (`:6700`) and `_msm_estimates` (`:7471`) read it for each fit. The replay `_refit_bound` calls the same builders. `policy_moves_dose` and `_natural` keep their present use in the variance |
| 3 | `_parameter_status` (`lest:7116`) | X345 line 12a passes it a status for a whole node. The levels join there, for every outcome and also for a hazard fit. The supplement of an in-reach fit stays where all scored rows of the horizon hold one value, and only there. A fit with `at_risk_levels` (separable effects) is not read by level. The block of an isotonic value is passed as the fits it reads, also in the replay (`lest:15754`). The status is set before design inference and before any derived estimate, so that these see it |
| 4 | `_msm_estimates` | X345 line 12a stamps a coefficient by its projection row. The same loop passes each coefficient's rows to `constant_levels` as `support=`, group by group for a saturated model. A sibling of `cells_read` in `_model_scope.py` returns the loadings by row, from the solved projection and not from the least-squares one. The first-order loading decides also where the leverage-corrected curve is reported. The `SDR` and `IPSI` projections (`msm.py:1522-1552`) go through the same loop |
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
| T9 | working models. The two laws of 2.2, for `LTMLE`, `SDR` and `IPSI`: with the columns 1−V and V the coefficient of V = 1 is withheld and the other shown, with an intercept and a slope both the slope is withheld and the intercept, which is the mean at V = 0, shown, and with a varying group none is withheld. The hazard recursion the same, with one coefficient per visit and group. Then with "never" and a rule, the coefficient of the rule is withheld and one with a zero projection row on the rule is shown. Iterated means with a cost, and the hazard recursion with an event whose node varies while one level has none, since a cost has no hazard. The test asserts first that X343's rule shows the coefficient | leave it to X343's rule; stamp every coefficient; judge the regimen's rows once for all coefficients; the loading alone in the saturated model |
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

An entry of these tables says from how many clusters on an estimate goes without the few-cluster label. So a floor that is too high costs a label and no interval, and a floor that is too low is the error to avoid. So the rule below raises where it does not know, and it corrects no stored sum. It is fixed here, before any draw is read:

1. **An entry stands** when no draw behind it is flagged: no draw, positive or control, up to its deciding look, in any cell of the entry at the shipped floor or a higher count of the ladder. The draws are made again from their seeds and masked. A cell whose flags need the fit counts as flagged.
2. **Every other entry goes to 40**, the count from which no floor is asked. Entries of means and contrasts go into `ENTRY_RAISES`, those of coefficients into `MODEL_ENTRY_RAISES`, with the reason.
3. **An entry gets a lower number only by a full new run** of its keys with the finished code: each count from the shipped floor up, by the study's own driver, with its seeds, pilot, gates, looks, resolution pass and `routes`. Counts below the shipped floor keep their committed cells, since no entry may fall below it. No moment is corrected and no draw is taken over from the old run. When the driver or `routes` refuses, the entry is 40. The new cells go into a record of their own, and the committed runs are not edited.
4. **Which entries are run** is settled by cost alone, before any result: the committed CPU hours of the keys, cheapest entry first, up to 384 CPU hours in both studies together, which is a day on 16 cores. The list is committed before the first run.
5. **What it is.** A second reading of draws that were already read. It shows what the new rule does to the recorded decisions and confirms nothing independently. The docs say so.

One flagged draw is enough to raise an entry, so most entries for event outcomes will go to 40, also of stochastic plans. For event outcomes up to 45% of their draws are flagged at the shipped floor. Below 40 lie today 95 entries of a rule, 92 of a stochastic plan and 94 of a working model with treatment levels, and 214 of these 281 have a flagged draw ([count](floor-count.md)). To run all their keys again from the shipped floor up would take about 1,920 and 593 CPU hours, six to seven days on 16 cores. The build measures the time and asks Eric whether to spend more than the day of point 4. The row does not wait for the answer. In the one entry read closely, `k3_l3_none_survival` at 39 clusters, 640 of the first 3,000 draws are flagged. That alone fails the coverage test, so there a full run gives 40 as well.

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
- `roadmap.md` F31 and F41, the few-cluster page when floors rise, and the release note.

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
