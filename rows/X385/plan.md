# X385 plan: no interval for a mean when a treatment level it reads shows one outcome value

Rev 1, 2026-12-30.

Code is cited at cleverly-tmle `3447345d` (main). `tmle` is `src/cleverly/estimators/tmle.py`, and `lest` and `lseq` are `estimator.py` and `sequential.py` in `src/cleverly/longitudinal/`. The build starts from main once [X345](../X345/plan.md) is merged, and "X345 line 12" means the table in section 3 of that plan. Numbers are in [probes/rev1/results.md](probes/rev1/results.md).

**In short.** A treatment rule can treat some people and not others. When all the treated people that such a rule reads have the same outcome, the standard error leaves their part out, and the interval is still shown. For a cost it covered the truth in 0 of 930, 0 of 1,023 and 0 of 4,022 simulated draws. This row withholds the interval of every estimate that reads such a level, whatever the outcome is. It has no share, bound or threshold. Its price is real: many yes/no intervals that it withholds would have covered.

## 0. Sources read

| source | what it gives |
| --- | --- |
| [scope.md](scope.md), with the ten points that the challenge settled | what a rule here must do |
| [X345 plan rev 8](../X345/plan.md), sections 2.1 to 2.2a, and its [first](../X345/independent-plan-review.md) and [second](../X345/independent-plan-review-repeat.md) reviews | the defect, the tolerance, the rows that count, the rule for a whole node, and the scripts of the failing laws |
| [rev6-rule.md](rev6-rule.md) | the rule that failed |
| `docs/technical-reference/longitudinal-tmle.md`, "A node with no event"; `src/cleverly/inference/_silent_outcomes.py` | the shipped supplement for a whole node, and the shares of X343 |
| `tmle:12755` (`_arms_read_by_code`) | why the natural course reads no arm |

No paper was read. Section 2 is arithmetic on the plug-in variance and claims no new interval.

## 1. Scope

**Ships**

1. A longitudinal mean takes `constant_node_plugin` when a treatment level that it reads holds one outcome value (section 2.2). Every outcome, every engine with an influence curve, and both survival models.
2. A contrast that reads such a mean takes the status, and so does a coefficient of `LTMLE(msm=)`.
3. The same rule for one visit: the mean of a rule, stochastic regime, tilt, policy or learned rule in `TMLE` and `AdaptiveIPTW` takes `constant_arm_cell_plugin` when the rows of an arm **that it reads** hold one value. X345 checks the whole arm only. A rule whose own treated rows all cost 0 is shown today, and covered in 0 of 95 draws.
4. The texts say which visit, level and regimen caused it, and what to do.

**Changes for a user.** The interval, p-value and standard error of such an estimate disappear, and `plugin_std_error` stays under `constant_node_plugin`. No point estimate, standard error, interval or label changes on an estimate that keeps its interval.

**The price.** The data cannot tell a level that hides much from one that hides little, so intervals that cover are withheld too:

| who loses an interval that covers | how often a draw has such a level | today's coverage on those draws |
| --- | --- | --- |
| yes/no, a tenth treated by the rule, risk .05 there, n = 400 | .45 | mean .963, contrast .933 |
| yes/no, 2% treated, risk .1 there, n = 1,000 | .47 | mean .963, contrast .950 |
| events over 12 visits, a tenth treated, hazard .03, n = 1,000 | .23 to .41 by horizon | mean .89 to .97, contrast .86 to .98 |
| a normal outcome with one row in the level | .20 | .936 |

Section 2.3 says why no refined rule replaces it here. [X387](../X387/scope.md) is the later row for a wider interval (section 9, question 1).

**Out of scope**

- An earlier visit of an event curve at which nobody, or nobody in a level, had the event, when later visits have events. The iterated-mean fit does not see it even for a static regimen: its standard error was .007 where the hazard fit gives .012, though the interval covered .997 in that law. [X386](../X386/scope.md) owns it.
- A combination of levels over visits (a treatment history) or a group of covariate values that holds one value. F41 records the same limit for an arm mean.
- A level with one or two exceptions. Its interval is shown.
- A node with a continuous dose, alone or as a component. It has no levels.
- The parametric g-formula. Its outcome model pools every history, so a level does not decide its standard error (X345, section 1).
- `BlipProjection`, structural nested means and working models of a point treatment. X343 and X327 own them.
- The shipped supplement for a **whole** node of a yes/no outcome stays. Section 2.4 corrects its text.

**Refused.** Nothing new.

## 2. Theory

The estimand, identification, estimate and influence curve are unchanged. **Linear-remainder verdict: not affected.** No reduced regression is fitted.

### 2.1 The defect

The curve of a mean holds at the horizon's visit the term $\eta_i\{Y_i-\bar Q_i\}$, with $\eta_i$ the coefficient of row $i$. Group the rows with $\eta_i\ne 0$ by the treatment received at one visit. When all rows of a group have the outcome $c$, their residuals are near 0, and the variance estimate holds almost nothing of $n^{-2}\sum\eta_i^2\operatorname{Var}(Y_i)$ over the group. The true size is not in the data. For a cost it is free. For a yes/no outcome it lies between 0 and $\tfrac14 n^{-2}\sum\eta_i^2$. X345 section 2.1 gives the argument for a whole arm. Nothing in it needs the group to be the whole arm.

### 2.2 The rule

**The scored rows** of a fit are those of X345 section 2.2a: positive weight, an observed outcome at the horizon, and a nonzero clever covariate. On an event curve they are at risk at the horizon, and the outcome is the event of the estimate's cause at that visit. On a hazard fit the clever covariate is `hazard_clever` at the horizon.

**The levels a fit reads** are the levels received among the scored rows, at **each** categorical visit up to the horizon whose treatment the regimen changes:

| plan at the visit | changes it |
| --- | --- |
| a fixed level, a rule, a stochastic or learned rule | yes |
| a policy | when `policy_moves_dose` says so |
| an incremental tilt | when its factors are not all equal |

A plan that changes no visit is the natural course. Its curve is the outcome minus its mean, so it reads no level. The point code has the same exception. A design whose treatment is set once has one such visit.

**The rule.** A mean takes `constant_node_plugin` when one of these levels holds one value among the scored rows, by the tolerance of X345 section 2.2 in the outcome's own units. One row is enough. The rule does not ask for the size of the level, its weight, its share of the variance or the kind of outcome.

- When the **whole** node holds one value, X345's rule decides, and a yes/no outcome in reach of the supplement keeps it.
- Two levels that are constant at different values are two constant levels.
- A contrast takes the status when either mean has it, as contrasts do today. So does each later function of the means.
- A coefficient of `LTMLE(msm=)` takes it when its projection row is nonzero on such a regimen and horizon, for the iterated-mean and the hazard recursion. X343's rule does not find the cost case: it showed 364 of 364 coefficients of a cost that missed the truth.

**Why every visit.** A rule may treat by a covariate at visit 1 and treat everybody at visit 2. The last visit then has one level, which varies. The people treated at visit 1 can still hold one value. In such a law the interval was shown and covered in 0 of 91 draws. Reading the last visit alone flags none of them.

**Only the full sample decides.** A refit that a cluster jackknife or replicate weights make reads the rule for a whole node and not this one. Such a refit gives a valid estimate, and a level that is constant only without one cluster is exactly what the jackknife measures. Without this, one constant level in one refit would withhold the estimate as `jackknife_refit_plugin`. The bootstrap reads no status already.

### 2.3 Alternatives rejected

| rule | why not |
| --- | --- |
| Rev 6 of X345: a share with a borrowed variance, a supplement for each level, an exception for one or two units | the challenge: coverage .62 and .66 below both bounds, 0 of 4,022 through the exception, 0 of 1,285 for a contrast per 100 |
| A share with the largest variance that a yes/no outcome can have, 1/4 in place of the borrowed one | It is sound: a share of .05 shortens the standard error by at most 2.5%. It gives almost nothing back. Below .05 lie none of the 306 estimates of four registered streams that have such a level, and in 3 laws with 2% or 5% treated many means but none of the contrasts. It would also need the coefficient of each route and a record that every later contrast carries |
| Withhold a cost only, and leave a yes/no outcome | half treated covers .83 to .89, rare events .61, and a sparse group with high risk .62 |
| Read only the last visit | the law of section 2.2 |
| Keep the yes/no interval and add the largest variance that the level can hide | promising, but it is a new interval that needs a study of its own (question 1) |
| Let a user declare a true range for a cost | a new option with a new claim. The other levels' means answer most such questions |

### 2.4 The text of the shipped supplement

For a whole node with no event, the supplement uses $\hat h_U(1-\hat h_U)$ as the largest variance of a row. That holds when the rows have like risks. With unequal weights or cluster sizes and one row of high risk it is not a bound: the challenge's law covers .49. The page and the docstring of `node_variance` say "at most" and get this condition. The number does not change, because its registered study passes.

## 2a. Four questions

1. **Can it work at all?** Yes. The prototype ([proto.py](probes/rev1/proto.py)) withholds the right estimates on each route of [routes.py](probes/rev1/routes.py). On the laws of the challenge the rule needs no number: every draw that failed there was chosen to have a constant level, so each loses its interval by definition.
2. **Which routes reach the code?** The table in section 4.
3. **Which input would break the rule?** (a) A cost with many levels, such as a dose of 0 to 20 pills under a shift: a level with one row is likely, and the mean then loses its interval. This is the harshest consequence, and the docs say it: declare the dose continuous when a smooth dose response is meant. (b) A tilt near 1 loses its interval as a strong one does, though it hides little. (c) Two outcomes equal up to rounding: the tolerance. (d) A rule with one exception in the level: shown, as X345 leaves it. (e) An event curve on a fine grid: more horizons are lost than kept in small samples.
4. **What ends the row?** A registered gated cell that loses its pass, or that cannot be computed, because of the rule.

**The ten points of the scope**

| point | answer |
| --- | --- |
| 1 borrowed variance, 4 order of the supplement, 5 the bound of the supplement | no share and no supplement for a level. The text of the shipped one is corrected (2.4) |
| 2 one or two units | no exception. The price is in section 1 |
| 3 later contrasts | the status passes to each function of the means. A contrast per 100 is withheld in the prototype. T5 |
| 6 the coefficient of a row | only whether it is zero matters. The one-visit baselines share the clever covariate's zeros. T3 |
| 7 survey step and replay | the status survives both in the prototype. There is no label to lose. T6 |
| 8 inherited losses | the count reads finished estimates, contrasts included (section 5) |
| 9 few-cluster floors | only by the study's own deciding look (section 5) |
| 10 a test with real separation | T8 |

## 3. Code

| # | file | change |
| --- | --- | --- |
| 1 | `lseq`, beside the function of X345 line 12 | `constant_levels(data, fit, changed)` returns the visit, level, value and number of units of each constant level of 2.2. It shares the mask, the outcome and the tolerance with X345's function. `changed` holds the visits that the plan changes |
| 2 | `lest`, beside `_natural` of `policy_variance.py:207` | one function gives `changed` from a plan by the table in 2.2. `_moves` serves the policies. The builders `_estimates` (`:6381`) and `_policy_estimates` (`:6700`) and `_msm_estimates` (`:7471`) get it for each fit. The replay `_refit_bound` calls the same builders |
| 3 | `_parameter_status` (`lest:7116`) | X345 line 12a passes it a status for a whole node. The levels join there, for every outcome and also for a hazard fit. The supplement of an in-reach fit stays for a whole node only |
| 4 | `_msm_estimates` | X345 line 12a stamps a coefficient by its projection row. The same loop reads the levels, for both recursions |
| 5 | `longitudinal/baselines.py:666` | nothing of its own when lines 1 and 3 read its `steps`. T3 checks both baselines. On their event curves only the horizon's visit is read by level |
| 6 | the refitters of `_replicate_refit` (`lest:8150`) and of the cluster jackknife | a private flag on the refitter copy turns the levels off, beside `simultaneous = False` |
| 7 | `tmle:12755` `_arms_read_by_code`, and its caller (`:11840`) | for a regime, learned rule, tilt or policy the check reads the arm's rows with a nonzero density or ratio for that code, not the whole arm. An arm mean and a model coefficient keep X345's answer. `AdaptiveIPTW` (X345 line 8) calls the same function. Its strata pass their rows |
| 8 | `_inference_status.py`: `constant_node_plugin` and `constant_arm_cell_plugin`, and `BOUNDARY_NODE_OUT_OF_REACH` | the texts, and one new key for a level: no bound here covers people with unlike risks |
| 9 | `_warn_parameter_statuses` (`lest:7325`) and `constant_node_parameters` | the warning names regimen, visit, level, value and units, up to the ten names it lists today. Advice: when the value is fixed by design, take it as known; else use a regimen or a longer horizon whose levels vary. It promises no interval |
| 10 | `inference/node_variance.py`, docstrings | section 2.4 |

No new estimator, option or status.

**Not touched:** `constant_nodes`, `constant_target`, `_separated`, `boundary_loadings`, the estimates, every variance.

## 4. Tests

New module `tests/unit/test_constant_level.py`. One helper draws a panel with a chosen constant level.

| test | asserts | mutation that must fail it |
| --- | --- | --- |
| T1 | one visit, a rule, a cost constant at 0 and at 5, and a yes/no outcome at 0 and at 1: the mean and its contrast are withheld, "never" is shown, and every estimate and `plugin_std_error` equals that of the fit with the check off, bit for bit | read the whole node only; the yes/no condition |
| T2 | the rows: a differing row of weight 0, with a missing outcome or outside the rule does not make the level vary. One differing scored row does. A level with one row is constant. Two levels constant at different values are withheld. `.1 + .2` beside `.3` is one value | each part of the mask; an exception for one unit; an exact comparison |
| T3 | routes, by the table below, each with its withheld names written in the test | skip the route |
| T4 | visits: the law of 2.2 (rule at visit 1, everybody at visit 2) is withheld. A repeated outcome loses only the horizon at which the level is constant. A design with one treatment is read at that visit at every horizon. An event curve is read at the horizon's event of the estimate's cause, for both survival models | the last visit only; the wrong horizon; all causes in place of one |
| T5 | later functions: `contrast()` times 100, `ratio()`, `rmst()` over a flagged horizon, `incidence_total()`, the band, and a saved and loaded result are withheld or leave the estimate out. `rmst()` that stops before the flagged horizon is shown | replace the inherited status by `influence_curve` |
| T6 | a replicate design, linearized and refitted, clusters, the cluster jackknife, three repeats, five folds, and `_refit_bound` at other bounds keep the status. A panel whose level is constant only without one cluster keeps its jackknife and its refit interval, and the bootstrap has no failed draw | stamp before the survey step only; let the refits read the levels |
| T7 | what reads no level: the observed course as an incremental factor of 1, a policy that moves nothing, and a continuous dose. A tilt of 2 on the same data is withheld. A policy that moves visit 1 only reads visit 1 only | read every visit of every plan |
| T8 | separation stays apart: a fold-average fit with real separation inside one fold and a constant level in the panel reports both facts, `_separated` is true, and the test asserts first that the separation record exists. A yes/no fit whose level is constant and whose node has a root is not separated | let `constant_nodes` return the visit of a level |
| T9 | `LTMLE(msm=)`: with "never" and a rule and a cost, the coefficient of the rule is withheld and one that does not read the rule is shown. Both recursions | leave it to X343's rule |
| T10 | one visit in `TMLE`: a rule whose treated rows are constant while the arm varies is withheld and `ey1` is shown, for a rule, a stochastic regime, a tilt, a policy, a learned rule and a stratum. It agrees with `LTMLE` on the same data | read the whole arm |
| T11 | a whole node of a yes/no outcome in reach keeps its supplement bit for bit, as does a static regimen | let the level rule come first |

| route | answer |
| --- | --- |
| `LTMLE`, `SDR`, `IPSI`, Riesz fit, IPW and g-computation baselines, hazard `LTMLE`, policy-weighted variance | T3. All but a full matrix of the hazard fit were run in the prototype |
| `SurvivalDRTMLE`, `SurvivalCTMLE`, separable effects | T3, one case each. They report through `_estimates` |
| folds, repeats, clusters, weights, replicates, replays | T6 |
| contrasts, bands, stored copies | T5 |
| learned regimen, fold-average plan | T3: each draw is judged on its own scored rows |
| empty level | unchanged: a level that nobody followed has no scored row |
| unconverged fits | T8 |
| `ParametricGFormula`, continuous dose | untouched, T7 |

## 5. Studies

**No new registered study.** The row makes no new claim about an interval. It only withholds, and T1 to T11 check that exactly.

**Which draws are touched.** The [count for rev 6](studies.md) stands as a count of draws with a constant level at the last visit. Under this rule each of them loses the mean **and** its contrast. Nothing is widened or labelled any more, so no committed number of an iterated-mean study can move through a supplement. That leaves three things:

1. **Readers that ask for the interval directly** raise when it is withheld. The ones known to meet such draws are `sdr_repeated_properties.py:731` (26 of 1,000 draws), `canonical_longitudinal_sdr.py:630` and `:642` (2 draws), `ltmle_repeated_properties.py:986`, `ltmle_survival_properties.py:356`, `ltmle_survival_crossfit_properties.py:449`, `ltmle_competing_properties.py:372` and `_learned_regimen_k3_law.py:876` and `:929`. Each reads `reported_inference` in place of it. That returns the committed number bit for bit when the interval is shown and the retained plug-in when not. No gate, threshold, seed or count changes.
2. **Studies that count a withheld interval as a miss**, the few-cluster floors below.
3. **What the old count did not read:** hazard fits, visits before the last, and rules, tilts, policies and learned rules at one visit. A withheld estimate of a point fit has an empty `plugin_interval`, so there a committed row could lose its limits. This is unknown now.

**What the build does.** Steps 1 and 2 come before any library code.

1. It freezes on main which estimates of these studies show an interval.
2. It evaluates the real masks of 2.2 on every registered draw of every study that reports a mean of point 3 or of the table in studies.md, section 2, by the method of the [X345 count](../X345/study-count.md). It lists each draw, mean and contrast.
3. With the finished code it refits those draws and compares availability, label and row with the frozen ones.
4. It stops and reports when a gated cell loses its pass or cannot be computed. A study that it could not check is listed as unresolved in the PR, never as unchanged. Other changes get a row in `tests/canonical/recorded-before.md`.

**The few-cluster floors.** `few-cluster-longitudinal-designs` counts a withheld interval as a miss, and its floors ship in `LONGITUDINAL_ESTIMAND_FLOORS`. Rare events make constant levels common there: 15%, 22% and 38% of the draws of three designs at 8, 15 and 30 clusters. So the floors of a dynamic rule will rise on many event designs, some to 40. A floor changes a label only. The build sets them so:

- For each entry of a rule, stochastic or working-model kind it takes the study's own first 3,000 registered draws at the shipped floor and evaluates the masks. An entry without a flagged draw stands.
- For the others it refits the flagged draws, puts the new availability into the study's record, and applies the study's own decision (`few_cluster_sequential.decide`) at its own looks: 3,000 draws, then 8,000. Below 3,000 nothing can fail.
- A cell that fails moves the entry to the next count of the study's ladder, where the same is done. A cell that is open at the last look counts as the study's rules say. An entry never falls.
- Raises go into `ENTRY_RAISES` of `_longitudinal_floors.py`, as X340's did, with the reason. The committed run is not edited.
- The short replay in studies.md, section 3 only sets the order of the work.

The build brings this back as a question when it needs more than 24 hours of a 16-core machine.

## 6. Plots and assessment

No new estimator, engine, target, option or status, so `KINDS` and the plot result matrix gain nothing.

| operation | answer | shown by |
| --- | --- | --- |
| forest plots, `summary()`, `to_frame()`, `curve()` and its plot | the estimate is drawn without an interval, as under the status today. A curve has gaps in its band | T5, one case in `test_plotting_result_matrix.py` |
| `contrast()`, `ratio()`, `rmst()`, `incidence_total()`, `simultaneous_bands()` | inherited, or left out of the band | T5 |
| `truncation_curve()` | the status at each bound. Another bound does not change which rows are scored | T6 |
| `validate()`, `assess()` | run, and show the status and its count | T5 |
| sensitivity analyses that need an interval | refuse or withhold as under the status today | T5 |
| nuisance diagnostics, balance, overlap, learner assessments | unchanged: they read no interval | none needed |

## 7. Docs

- `technical-reference/longitudinal-tmle.md`: "A node with no event" gets a part on treatment levels. The sentence of X345 that names the gap goes. The statement that a grid node without an event has a constant regression holds for the horizon's visit only, and the text says so and names X386's gap. The supplement gets the condition of 2.4.
- `technical-reference/inference.md`: "Small-sample scale" and the two rows of the status table. `architecture-invariants.md:317-363`.
- `point-treatment-tmle.md`, `sequential-baselines.md`, `scope-and-refusals.md:68` and `:164`, and the pages of `SDR`, `IPSI`, survival and learned rules: one sentence each.
- `user-guide/longitudinal-estimators.md` and `user-guide/inference.md`: when it happens, that intervals that cover are lost too, and what to do. The advice on doses with many levels.
- `roadmap.md` F31 and F41, the few-cluster page when floors rise, and the release note.

## 8. Order of work and dependencies

1. Wait for X345 to merge, and start from main.
2. Steps 1 and 2 of section 5. They can stop the row.
3. The code with its tests, lines 1 to 6 and then line 7.
4. Step 3 of section 5, the readers and the floors.
5. One review of the row's own when the same model family wrote plan and code, then the independent review of the finished change, before the PR merges.

X334 and X327 touch `_inference_status.py` and the longitudinal texts. First ready lands first. X382 changes how a row of weight 0 counts in `constant_target`; this row already reads rows of positive weight.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Should a yes/no outcome keep a wider interval in place of none? | Not in this row. The largest variance that a level without an event can hide has a closed form for any risks and weights ([widen.py](probes/rev1/widen.py)): the risks that remain possible satisfy $\prod(1-p_i)\ge\alpha/2$, and with equal weights the bound is the shipped $\hat h_U(1-\hat h_U)$. It makes the standard error 11% longer with a tenth treated and covers .973 there. It still covers .124 in the stress law of six rows with large weights. It needs a registered study and the handling of contrasts, so it is a row of its own after this fix, [X387](../X387/scope.md). The coordinator chose this on 2026-12-30, not Eric, who can change it until the build merges |
| 2. Should the level rule for one visit be a row of its own? | No. It is the same defect and the same rule, and a one-visit `LTMLE` and `TMLE` must not disagree |
