# X345 plan: no interval for an estimate that reads an arm whose outcome never varies

Rev 8, 2026-12-29, final. Reviews of rev 1 to 4: [1](plan-review.md), [2](plan-review-2.md), [3](plan-review-3.md), [4](plan-review-4.md). The first build stopped at the count of studies ([report](build-report.md)). Rev 6 and rev 7 had the two rounds of the independent challenge ([first](independent-plan-review.md), [answers](independent-plan-review-check.md); [second](independent-plan-review-repeat.md), [answers](independent-plan-review-repeat-check.md)). A longitudinal mean whose pooled last-visit rows vary while one of their treatment levels is constant is now [X385](../X385/scope.md): both questions of the build and the three blockers of the challenge concern that part only.

Code is cited at cleverly-tmle `3447345d` (main), which holds X336, X337, X340, X343, X347 and X355. `tmle` is `src/cleverly/estimators/tmle.py`, and `lest` and `lseq` are `estimator.py` and `sequential.py` in `src/cleverly/longitudinal/`. Numbers are in [probes/results.md](probes/results.md).

**In short.** When every row of an arm has the same outcome, the data show no spread for that arm, and the standard error leaves it out. For a yes/no outcome the library withholds such intervals. For a cost it shows them, some with the label `supported`, and they covered the truth in 0 of 190 draws. This row applies one rule to every outcome, and closes the routes that lack it, the targeting curve among them. With three or more arms it also gives back the `att` and `atc` intervals of a yes/no outcome that are withheld today only because an arm they do not read is constant. No estimate changes.

## 0. Sources read

| source | what it gives |
| --- | --- |
| `docs/roadmap.md` F41; `docs/technical-reference/inference.md`, "Small-sample scale" | the shipped rule for a yes/no outcome, and its reason. On the registered boundary law such intervals covered in none of 191 samples |
| `docs/architecture-invariants.md:317-363` | who sets each status, and the order of precedence |
| the [third X337 review](../../archive/closed/2026-12-29-X337.md), T1 and t1 | the finding |
| `docs/technical-reference/inference.md`, "Rows of one outcome value", and `src/cleverly/inference/_silent_outcomes.py` (X343) | the shipped rule for working models: the variance that rows of one value may hide, the shares .10 (withheld) and .01 (labelled), and its known misses |

No paper was read. The plan makes no claim that needs one: section 2 is arithmetic on the plug-in variance.

## 1. Scope

**Ships**

1. The constant-arm check of the point-treatment estimators runs for every outcome, at any constant value, not only at an end of the range.
2. `att` and `atc` record the two arms whose outcomes they read, so the check reaches them.
3. A controlled direct effect reads the rows at its fixed level. Today an arm that is constant only there is missed, for a yes/no outcome too.
4. The same rule on the routes that build their own estimates: `AdaptiveIPTW`, mediation, the external-control ATMLE, and `assess_score`.
5. A longitudinal mean whose followers all have one observed outcome at the last node takes `constant_node_plugin` at any value. Today only 0 and 1 on the unit scale count, which are the ends of the range.
   The rule holds at each reported horizon, for an end-of-study and a repeated outcome, whether the followers received one treatment level there or several. A yes/no outcome and an event keep today's rule.
6. `targeting_curve()` withholds each row that reads an arm with one outcome value, for a yes/no outcome too. Today it covered 0 of 45 with the label `supported`.
7. The label no longer hides an unsolved equation of an estimate that keeps its interval (section 2.4).

**Changes for a user.** The interval, p-value and standard error of such an estimate disappear, and `plugin_std_error` keeps the plug-in number of the full sample. Under a cluster jackknife or a replicate refit that number changes its source: a withheld estimate leaves the refit covariance, so the influence-curve diagnostic remains (.05902 in place of .06024 in one fit). Point estimates do not change. **Some intervals come back:** `att[a]` and `atc[a]` of a yes/no outcome with three or more arms, when only another arm is constant (section 5). A cost loses the interval whatever the arm's weight in the estimate is. The simultaneous band treats such an estimate as it treats a yes/no one today: a point fit reports none, and a longitudinal family can keep a band over its other members. The other arm's mean keeps its interval.

**Out of scope**

- **A longitudinal mean of which one treatment level at the last visit holds one value while the other rows vary**, under a dynamic, incremental, stochastic or shifted regimen, or in which each level is constant at a different value. It stays as today, for every outcome, and [X385](../X385/scope.md) owns it. The texts of this row do not claim it.
- An otherwise constant arm with one or two exceptions. Its interval is shown; X337 labels it experimental when the predictions sit near an end of the range.
- Coefficients of working models that a group of equal outcomes sets, other than a whole arm or a regimen's whole followers: the rule of X343 reads them, with the misses its page lists.
- Structural nested means: [X327](https://github.com/esbraun/cleverly-beta-plans/blob/1d7f3c3b926cde32cde52e436c9c4214b039aa89/rows/X327/plan.md).
- The parametric g-formula when only one regimen's followers are constant. Its outcome model pools every history, so the followers do not decide its standard error. [X343](../../archive/closed/2026-12-29-X343.md) ran this case: the interval of an additive cost model covers .93 among the constant fits, and no rule is needed.
- A row of weight 0 beside a constant node of a yes/no outcome: [X382](../X382/scope.md). The new check for a cost reads rows of positive weight only.
- The fast longitudinal bootstrap, which fails on a panel with fewer than ten distinct rows: [Fix-22](../Fix-22/row.md).
- `LTMLE(survival_model="hazard")`, with or without `msm=`. It fits no last-node regression by level, builds its own cells, and keeps them, its status and its label.

**Already withheld:** `BlipProjection` (`few_deciding_units_plugin` in 32 of 32 draws).

**Refused.** Nothing new. The fits that refuse today because a constant arm at an end of the range leaves an equation without a solution (mediation with `submodel_alpha="auto"`, a point Riesz fit, a longitudinal working model) stay refused. With a set alpha, such as .9995, the mediation fit runs and takes the status of this row.

## 2. Theory

The estimand, identification, estimate and influence curve are unchanged. **Linear-remainder verdict: not affected.** No reduced regression is fitted.

### 2.1 The defect

The estimate's curve holds, for each arm $a$ it reads, the term $h_a(W)\,1\{A=a\}\{Y-\bar Q(a,W)\}$. Suppose that all $n_a$ outcomes of arm $a$ equal $c$. A regression fitted to them predicts $c$ or close to it, so the term is near 0 on every row. The variance estimate then holds nothing for the arm. Its true variance is $E[1\{A=a\}\,h_a^2\operatorname{Var}(Y\mid A=a,W)]$, which the data cannot bound: a value that independent rows show with a common probability $p$ is missed with probability $(1-p)^{n_a}$, and for a cost its size is free unless the user knows a true range. A range given only to scale the outcome (`q_bounds`) is not such knowledge. So no factor on the standard error repairs it. For a yes/no outcome the missed value is at least known.

The argument uses neither the range nor the value $c$. It holds for a control arm that costs 0, one that costs 5 in every row, and one at a declared bound.

### 2.2 The rule

An estimate takes `constant_arm_cell_plugin` when an arm that it reads shows one outcome value over the scored rows. Values count as one when their spread is at most $8\varepsilon M$, where $\varepsilon$ is the machine precision and $M$ is the largest $|Y|$ over all scored rows of the fit, not of the arm alone. Every caller passes the outcome in its own units, never a longitudinal step mapped to 0 to 1. That catches 0.1 + 0.2 beside 0.3, which reads `supported` today. The tolerance follows the size of the values, so it does not change with their unit but does change with a shift: costs 0 and 1 plus $10^{15}$ count as equal. The status text and the docs say "equal within numerical tolerance". A yes/no outcome is unaffected. A row is scored when its weight is positive, its outcome is observed, it lies in the estimate's stratum, and, for a direct effect, its intermediate has the fixed level.

An arm is **read** when its residual term has a nonzero weight in the curve:

| estimate | arms read |
| --- | --- |
| arm mean, `ate`, `par`, regimes, tilts, policies, projections | as today for a yes/no outcome |
| a registered custom target | the arms it records. One that records none reads every arm |
| `att[a]`, `atc[a]` | $a$ and the reference, not the other arms. Today a yes/no fit reads every arm here, so this gives intervals back |
| a mediation block $(a, a')$ | $a$ only: arm $a'$ enters through its mediator, not its outcome. A contrast takes the status of its blocks |
| an incremental mediation block | every arm with positive weight in its outcome term. The natural block reads none without an intermediate confounder, where its curve is $Y-\hat\psi$, and both arms with one, where the outcome residual carries a ratio that is not 1 (`_mediation_targeting.py:1286-1305`) |
| ATMLE of the trial effect | both arms, over the trial rows. If the trial's rows vary, the arm varies |
| `assess_score` | both arms for every row it reports, and the constant cells of X336's rule |
| `targeting_curve()` | both arms, over each set of rows that the quantity averages, by the table below |

| targeting-curve quantity | sets of rows |
| --- | --- |
| ATE, gain at 1, AUTOC, Qini | every row. An arm that is constant in one part of the score only is not seen, as F41 records for a marginal mean |
| gain at $q$ | the top fraction |
| TOC at $q<1$ | the rows above the cut, and the rows below it: it is $(1-q)$ times the difference of the two means |
| group effect | the group's rows |
| difference of two scores | the sets of both scores |

A constant arm over every row withholds every quantity. A set holds the tied blocks with a nonzero weight in the quantity, so a block that the cut divides belongs to both sides. An arm with no row in a set counts as constant. One withheld TOC removes the band of that score at every fraction, as the few-rows guard does today. TOC(1) is 0 by definition, has no row below the cut, keeps its own reason, and does not count for the band.

The indirect effect in the probes reads arm 1 only, and its interval covered .935 with arm 0 constant. A rule that withheld the whole fit would lose it.

The targeting curve's half-samples keep the doubly robust scores fixed and only draw rows. So a half-sample in which an arm happens to be constant is an ordinary draw. Only the full sample decides.

### 2.2a The last node of a longitudinal fit

Each reported horizon of an end-of-study or repeated outcome has a last node, whose target is the observed outcome of that time. Take its rows with a positive weight, an observed outcome and a nonzero clever covariate. When they hold one value by the tolerance of 2.2, in the outcome's own units, the mean takes `constant_node_plugin`, and so does a contrast that reads it.

- For a yes/no outcome and an event nothing changes: the value is 0 or 1, today's check finds it, and an `LTMLE` in reach keeps the shipped supplement.
- **A coefficient of `LTMLE(msm=)`** takes the status when its projection row is nonzero on such a regimen and horizon. The rule of X343 withholds 77 of 78 such coefficients in the probe of two and four regimens. The other one is shown and does not cover.
- The parametric g-formula pools every history, so its rows are all rows of the pooled outcome model. Its simulated fits carry diagnostic steps, so they are exempt from the shared function by name, and line 14 decides.
- A repeated outcome runs with `LTMLE`, `SDR` and `IPSI` only. The Riesz fit and both baselines refuse it, and keep doing so.
- A hazard fit is unchanged: X347 and X343 own its cells and its coefficients.

**The separation check stays apart.** `_separated` (`lest:7139`) skips the times that `constant_nodes` returns. The new facts live in a function of their own (line 12), so `constant_nodes`, `constant_target` and `_separated` keep their meaning. When both statuses apply, `precedent_status` decides, and either one withholds.

### 2.3 Alternatives rejected

| rule | why not |
| --- | --- |
| withhold only at an end of the range | a constant 5 has the same defect, and reads `supported` today |
| X337's few-event label alone | the interval is still shown with coverage 0 |
| drop the yes/no condition and nothing else (the review's second suggestion) | tried: `att` and `atc` stay shown, because on a cost they have no `bounds` and record no reads |
| check a constant level beside varying ones in this row (rev 2 to 6) | the challenge of rev 6 found intervals that cover .62 to .67 below both bounds of the share, and a cost whose interval covers in 0 of 4,022 draws through the exception for two units. The rule needs its own plan (X385), and the arms need none of it |
| for a whole arm, withhold by its share of the variance | an arm mean has no other rows to size the missing part, and for a cost any share can be wrong: 0 of 190 covered |
| an interval from a bound on the missed values | F41: no source gives one for a TMLE, and a cost has no bound on the size |

**When the constant is a fact.** Sometimes an arm costs nothing by design. Then its mean is known, and the effect is the other arm's mean minus that constant. The fit still shows the interval of `ey1`, and shifting it by the constant gives the interval of the `ate`. The status text says so, and adds that the constant must be known by design, not read from the data. When the constant arm is the control, the outcomes are complete and the weights equal, the treated part of `att` is a plain sample mean. With a constant treated arm, `att` still needs the control mean among the treated, so the text gives no shortcut. It never promises that `ey1` was requested or has an interval.

### 2.4 The label

`score_verdict_support` (`tmle:1507`) skips the score condition of the **whole fit** when one estimate has the constant-arm status. The reason was that a constant arm of a yes/no outcome leaves its own equation unsolved. With this row the skip would reach every cost with a constant arm, so an unsolved equation of the other arm would go unreported and `ey1` could read `supported`. The skip becomes narrow, row by row of `score_check()`:

| row | rule |
| --- | --- |
| an estimate's influence curve | left out when that estimate has the constant-arm status. This is the row that fails in practice, because its standard error is near 0 |
| a `fluctuation` row of a group with one column per arm | judged again without the columns of the constant arms, each kept column of `repeats[r].fluctuations[group]` against its own bar: the default threshold, or under a declared stopping rule that column's entry of `thresholds`. The row's displayed bar can belong to the column that leaves. A pooled fold-targeted record holds no thresholds: read its `folds`, drop the constant arms' columns in each, judge each kept column against that fold's threshold, and take the worst ratio. A stacked outcome record splits into its standard and its reduced scores where both hold thresholds (`targeting.py:2988-3011`). A check that cannot be split counts whole, and its sentence says that it is joint |
| a `fluctuation` row of any other group (`att`, `atc`, regimes, tilts, policies, working models), or with no score per column | left out when every estimate of the group has the constant-arm status; otherwise it counts whole |
| `(mechanism)`, sampling tilt | always counts: it reads no outcome |
| `(reduced)`, correction | by its arm, as for a column |

An arm is constant here when it holds one value over all scored rows of the fit. An arm that is constant in one stratum only does not take its column out, because the marginal mean reads that column and is shown. No new field is kept on the result. A yes/no fit whose joint group fails beside a shown estimate changes from its row's label to `experimental`; in the reviewer's fits every group row was solved, so none changed. `score_reason` gets the rows that are kept, so the sentence names them and their largest ratio only. It names the group, draw, fold and column of the largest one, also when the list of names is cut after four. It compares magnitudes: `_support.py:5041` divides a signed correction score today, so −7 beside 2 reads "2 times". The judgement of the columns runs outside the broad `except` of `tmle:1540`, so a fault in it raises.

X337's exemption (`constant_arm_rows`, `src/cleverly/estimators/_outcome_floor.py:134`) drops its few-event flag for a constant arm of a yes/no outcome. Its reason, that the status withholds every estimate that reads the arm, now holds for every outcome, so its yes/no condition goes. The same holds for `_separated_outside_constant_arms`.

## 2a. Four questions

1. **Can it work at all?** Yes. The prototype of rev 1 withholds the same estimates for a cost as main does for a yes/no outcome, on 17 routes.
2. **Which routes reach the code?** The table in section 4.
3. **Which input would break the rule?** (a) An arm with one row is constant by definition; withholding is right, since one row shows no spread. (b) An arm that is constant up to rounding: the tolerance of 2.2 catches it. (c) A refit that drops the only varying rows of an arm. A jackknife or replicate refit counts it as withheld and the replicate rules of X336 decide. The ordinary bootstrap keeps it, and that is right: the bootstrap reads only the refit's estimate, which is a valid draw, and no status. A studentized bootstrap band also reads the refit's standard error, and one zero there makes its critical value infinite, so that band is lost, as for a yes/no outcome today (T9). (d) A few strata with few rows. A yes/no outcome with a low risk often has a constant cell there, and a group effect loses its interval, as a stratum does today. (e) Outcomes of very different size: beside a scored value of $10^{15}$ the tolerance calls 0 and 1 equal. The docs name the scale.
4. **What ends the row?** A registered gated cell that loses its pass, or that cannot be computed, because of the rule. [studies.md](studies.md) projects none.

## 3. Code

| # | file | change |
| --- | --- | --- |
| 1 | `tmle:11840` | `checks_cells` is `cell_rows is not None`. The inherited range status reads `(0, 1)`, so it needs its own yes/no condition |
| 2 | `src/cleverly/targets/base.py:578`, `targets/builtin.py:1078` | a record `outcome_arms` beside `reads`, filled by `_conditional` with the arm and the reference. It is separate because `reads` means "a function of these means" to `_with_arm_components`, `CTMLE` and X337's `_unsolved_codes`, and `att` is not one. The guard at `tmle:11878` goes: every estimate is checked, against `reads`, else `outcome_arms`, else every code. A custom target on a cost has no `bounds`, so the guard skips it today. `ey_obs` records empty reads and stays shown |
| 3 | `tmle:11840-11935`, `_modifier_cells` (`:11962`) | the scored rows come from `targeted_rows(data, intermediate_value)` (`estimators/direct_effect.py:365`). `constant_outcome_cells`, `_arms_read_by_code` and `_modifier_cells` get that one mask |
| 4 | `src/cleverly/inference/influence.py:1871` | compare the spread with the tolerance of 2.2 in place of `numpy.unique`, also in `_pattern_has_constant_cell` (`tmle:12966`), which score calibration uses (a comparison takes .011 s against .045 s at a million rows). One helper, `one_value`, serves every line below |
| 5 | `tmle:12925` | pass a pattern limit for `msm` too: more patterns than terms already means the empty answer, when every pattern has a cell of positive weight. Patterns without one are legal, so they are dropped before the count. Without the limit a cost with a continuous modifier pays .57 s per million rows |
| 6 | `score_verdict_support` (`tmle:1507`), `score_reason` (`src/cleverly/_support.py:4997`) | section 2.4 |
| 7 | `_outcome_floor.py:134`, `_separated_outside_constant_arms` (`tmle:1580`) | drop the yes/no condition, and correct the two docstrings |
| 8 | `src/cleverly/estimators/iptw.py:1998`, `:2060` | `_targets` applies the check through `bounded_status`, with the arms of each owner from `_arms_read_by_code`, per stratum. An estimated mechanism already withholds, so this matters for a declared one. `_assemble` (`iptw.py:2015`) rebuilds each stratum estimate with `make_estimate`, so it passes `inference=estimate.inference`; without that every stratum loses the status |
| 9 | `src/cleverly/estimators/mediation.py:1396`, `:1445` | each block gets the status by the table in 2.2. `smooth_contrast` and `ratio_contrast` carry it to the effects |
| 10 | `src/cleverly/estimators/atmle_result.py:1203` | the status in place of `WORKING_MODEL_STATUS`, over the trial rows. The replays and derived estimates that build a second estimate from the fit take the same |
| 11 | `src/cleverly/effect_curves.py:3020`, `:3026` | `constant_arm` and `calibration` drop `_binary` and use `one_value`. `_cells` keeps its `binary=`, which since X343 selects the rule for silent cells of a cost |
| 12 | `lseq`, beside `constant_nodes` (`:5257`) | a new function that says whether the rows of 2.2a at a fit's horizon hold one value. It reads the outcome of `data` at that horizon, never the scaled target, and returns nothing for a hazard fit, an event or a fit with no step. `constant_nodes`, `constant_target` and `_separated` do not change |
| 12a | `_parameter_status` (`lest:7116`), `_msm_estimates` (`lest:7471`) | the status from line 12, passed to the ordinary and the policy-weighted calls (`:6433`, `:6490`, `:6506`, `:6758`, `:6806`), and never for a yes/no outcome. For a working model, computed outside the measured-term branch (`:7559`) and stamped on the support with it (`:7635`), each coefficient whose projection row is nonzero on such a regimen and horizon, iterated-mean recursion only |
| 13 | `longitudinal/baselines.py:666`, `:672` | the same condition for the IPW and g-computation baselines, through the function of line 12. IPW keeps its own event checks |
| 14 | `longitudinal/gformula.py:2606` | flag the last node when all rows of the pooled outcome model hold one value, at any value. |
| 16 | `src/cleverly/targeting_curves.py:1334`, `:198`, `:1591` | `targeting_fit` finds the constant arms of each set of rows in 2.2 from `data` and the block weights. `_TargetingRows` withholds those rows through a new `WITHHELD` reason, which also removes the band and the p-value. Both entry points (`study.py:7945`, `_curve_assessment.py:1178`) end here |
| 17 | `src/cleverly/_inference_status.py`: the records of the two statuses and the band note (`:1179`) | the texts: any outcome, a cost as the example, the advice of 2.3 |
| 18 | `_warn_parameter_statuses` (`lest:7325`) | the advice to report other horizons or a coarser grid stays for a survival fit only. For another outcome the warning names the regimen whose followers hold one value. `constant_node_parameters` (`:7443`) says any value, not 0 or 1 |

An earlier node of a longitudinal fit is not read for interior constants. There the target is a prediction carried back, and a regression on an intercept makes it constant with no defect (`constant_target`, docstring).

`BOUNDARY_NODE_OUT_OF_REACH` sends a continuous outcome to the status and not to the binomial supplement, so a cost never reaches it.

No new estimator, engine, option or status. The targeting curve gains one reason text.

## 4. Tests

New module `tests/unit/test_constant_arm_any_outcome.py`. A helper draws a frame whose arm 0 is constant. Each test runs the constant at an end of the range and inside it, unless the row says otherwise.

| test | asserts | mutation that must fail it |
| --- | --- | --- |
| T1 | `att` and `atc`, alone, together and beside `ate`: withheld, and so are `ate` and `ey0`; `ey1` is shown. The estimates and `plugin_std_error` equal those of the fit with the check off. A registered custom target that records no reads is withheld, and `ey_obs` is shown | restore the yes/no condition; restore the guard on `bounds` |
| T2 | near miss: one row of arm 0 differs by 1e-9 of the range. No estimate takes the status. An arm that holds `.1 + .2` and `.3` does, a change score of 5.6e-17 beside 0 does and so do the followers of a longitudinal regimen with two values equal at 100.3 up to rounding, `q_bounds=(100, 1000)` and every outcome between 100 and 105. The test asserts that their gap on the 0 to 1 scale exceeds the tolerance on that scale. Costs 0 and 1 in the arm vary, still vary after a factor of 100, and count as equal after adding $10^{15}$, with the status text saying "equal within numerical tolerance" | a tolerance of 1e-8 of the range; an exact comparison; the arm's own largest value as the scale; read the scaled step |
| T3 | three arms with arm 2 constant: `att[1]` and `atc[1]` are shown, `att[2]` and `atc[2]` withheld, on a cost and on a yes/no outcome. For the yes/no outcome the fit on main withholds all four, the point estimates are equal, and `simultaneous_bands()` on `att[1]` and `atc[1]` gives a band. The fit's own band stays absent, because the fit holds withheld members. Under a cluster jackknife and a replicate refit the two are shown with the refit standard error, and with the status that they have when arm 2 varies (few-cluster fits read `unmeasured_estimand_plugin`) | drop `outcome_arms`, so every code is read |
| T4 | the constant arm is the treated one | check only the reference |
| T5 | a direct effect whose arm is constant only at the fixed level is withheld at that level and shown at the other; yes/no and cost. An arm constant only at the other level changes nothing | pass `data.observed`; ignore the level |
| T6 | rows of weight 0 and rows with a missing outcome do not make an arm vary | drop either from the mask |
| T7 | strata: only the stratum with the constant arm is withheld. Fold-evaluated and repeated fits agree with the pooled one | drop `_carry_cell_status` |
| T8 | `effect_curve()` and `heterogeneity_test()` of a conditional contrast with a constant cell; regimes, tilts, discrete policies, natural course, `msm` and projections: the arms read are those of the yes/no case. The same design is fitted with a yes/no outcome and with a cost, and the set of withheld names is equal to a set written in the test | give the cost its own route |
| T9 | on data with more than ten distinct rows (Fix-22): clusters, linearized replicates, cluster jackknife and replicate refit: withheld. A jackknife or replicate refit that alone has a constant arm counts as failed, and the report names it. An ordinary bootstrap refit with one stays a draw, with 0 failed: the test names that draw, its point and its standard error, and runs a materialized and a count-weighted refit and asserts which one ran. The full-sample `plugin_std_error` of a withheld contrast is the influence-curve one | let the refit through; count it as failed in the bootstrap |
| T10 | `AdaptiveIPTW` with a declared mechanism, per arm, per regime and per stratum | drop the check; drop `inference=` in the rebuild |
| T11 | mediation, constant inside the range: blocks and effects by 2.2, for natural, interventional and incremental effects. The indirect effect that reads the other arm is shown. The natural block without a confounder is shown, and with one it is withheld. At an end of the range with `submodel_alpha=.9995`, for a cost and a yes/no outcome, the same blocks are withheld | withhold every block; read $a'$ in place of $a$; the natural block always reads none |
| T12 | ATMLE: constant over the trial rows with varying external rows is withheld; varying trial rows with constant external rows are shown | read all rows |
| T13 | `assess_score` with a constant arm on a cost: every row withheld. A constant cell of a two-valued score withholds the coefficient that reads it | restore `_binary` |
| T14 | `LTMLE`, `SDR`, a Riesz regimen fit, and the IPW and g-computation baselines, with learners under which those two show an interval: the regimen with one outcome value and its contrasts are withheld, and the other regimen is shown. Then `LTMLE`, `SDR` and `IPSI` with a repeated cost that is constant at one horizon only: that horizon is withheld and the other shown. The Riesz fit and both baselines still refuse a repeated outcome. `LTMLE(msm=)` with two and with four regimens, "never" constant at 5: each coefficient that reads it is withheld. A hazard working model with an empty node keeps its numbers bit for bit, and the test names its status and label. The warning for a cost names the regimen and does not speak of horizons. The parametric g-formula: withheld when every row holds 5, shown when only one regimen's followers do | restore the 0 and 1 condition; end-of-study only; leave the working model to the few-deciding-units check; apply the rule to a hazard fit; give the g-formula the followers' condition; leave the working model to X343's rule alone (a seeded draw in which its netting shows a coefficient) |
| T14a | the edges of 2.2a. A follower with weight 0 whose cost differs does not make the node vary. Nor does an observed, trained row of positive weight with a zero clever covariate, on a constructed step. An otherwise constant set with one exception varies. A dynamic rule whose followers hold two levels with one common value is withheld. The same rule with one constant level and one varying level keeps today's status, estimate and standard error bit for bit | read every trained row; ask for one level; extend the rule to a level |
| T14b | separation: on a cost whose followers hold one value at visit 2, the list of `constant_nodes` does not hold 2, and an injected separation record at visit 2 itself still makes `_separated` true. The winning status is asserted apart. A replicate design and a second truncation bound both keep the withheld status of the full fit | let `constant_nodes` return the new time; set the status before the survey step only |
| T15 | an earlier node with an intercept-only regression, whose carried target is constant inside the range: no status | read every node |
| T16 | label, on a real fit whose stored score vector is set, not on a stubbed check, for a cost and a yes/no outcome. An unsolved column of the varying arm reads `experimental`, and the sentence names it with its own ratio. An unsolved column of the constant arm alone leaves `ey1` its row. An unsolved mechanism column always counts. An untouched yes/no fit with a constant arm keeps `ey1` `supported`. With an arm constant in one stratum, the marginal mean still reads its column. Under `stopping="scaled_var"` the ratios (3, .5) and (3, 2), with the constant arm first, give a pass and a failure for the arm that stays, with the displayed bar at the other column's. The same on a fold-targeted fit, whose pooled record has no thresholds: a constant arm that fails 134 times over leaves no sentence when the kept column passes in each fold. Corrections −7 and 2 read "7 times" and name the first | the whole-fit skip; no skip; leave out a column for a constant stratum; take the ratio over all rows; use the row's displayed bar; count the fold record whole; keep the sign |
| T17 | X337's few-event flag ignores the constant arm on a cost, and still fires for the other arm | restore either condition |
| T18 | `marginal_bounds`, the omitted-variable bound, simulated confounding, `contrast()` and the simultaneous band refuse or withhold with the status, for `att` on a cost. A saved and loaded result keeps it. One parametrized case per consumer | for each consumer, replace the status of the estimate by `influence_curve`: its case must fail |
| T19 | the pattern limit of line 5 gives the same codes as no limit, on random designs with zero-weight cells, among them a pattern with no positive weight: three patterns, two terms, two of them with weight. A cell of `.1 + .2` and `.3` counts as constant | set the limit one too low |
| T20 | `targeting_curve()` through both entry points, a cost and a yes/no outcome. With a constant arm every row loses its standard error, interval, band and p-value, and says why. With an arm constant in one group only, that group's effect is withheld and the others shown. With an arm constant in the top fraction only, the gain and the TOC at that cut are withheld; constant below the cut only, the TOC is and the gain is not. The band goes with a withheld TOC. A tied block that the cut divides counts on both sides. A fit with no constant set keeps its band. A difference of two scores is withheld when one side is. The estimates are unchanged. A half-sample with a constant arm stays a draw. The plot draws points with no interval or band | remove the check; check the whole sample only; check the top only for a TOC; read TOC(1) as a constant set; count a constant half-sample as failed |

X337's `test_an_effect_among_the_treated_beside_a_free_arm_reads_experimental` pins the interval that this row withholds. It becomes a case of T1.

| route | answer |
| --- | --- |
| folds, in sample, repeats, fold evaluation, strata | T1, T7 |
| clusters, weights, replicates, refits | T6, T9 |
| contrasts, bands, stored copies, sensitivity replays | T18 |
| one-step targeting, linear fluctuation, weighted targeting, C-TMLE, DR-TMLE, point Riesz fit, two-phase and case-control fits | one shared check in `_estimates_for`; one parametrized case each in T1 |
| empty arm | unchanged: an arm with no scored row is a positivity failure |
| unconverged fits | T16 |
| continuous dose, vector treatment, dose curve | untouched: no arms, and no levels at a longitudinal node |

## 5. Studies

**No new registered study, and no rerun.** On every route but one the rule only withholds. T1 to T20 check it exactly.

**The intervals that come back.** The exception is `att[a]` and `atc[a]` of a yes/no outcome with three or more arms, when an arm that they do not read is constant. Their curve holds no outcome residual of that arm, so its missing variance is not theirs. The coverage was measured before the build, which need not repeat it. [returned.py](probes/rev6/returned.py) draws 8,000 samples a setting, with arm 2 without an event and, on the same samples, with events. The interval is the plug-in with the normal critical value.

| setting | `att`, arm 2 constant | `att`, arm 2 varies | `atc`, arm 2 constant | `atc`, arm 2 varies |
| --- | --- | --- | --- | --- |
| 600 rows | .953 (1.02) | .957 (1.03) | .953 (1.02) | .956 (1.03) |
| 600 rows, rare events | .949 (1.02) | .951 (1.04) | .951 (1.02) | .952 (1.03) |
| 200 rows | .945 (1.00) | .954 (1.07) | .944 (1.00) | .954 (1.05) |
| 1,200 rows, strong confounding | .948 (1.02) | .958 (1.08) | .956 (1.04) | .960 (1.06) |
| 600 rows, fitted in sample | .956 (1.04) | .960 (1.05) | .954 (1.02) | .958 (1.04) |

Each cell gives the coverage and, in brackets, the mean standard error over the standard deviation of the estimate. The simulation error of a coverage is .0024.

The returned intervals cover between .944 and .956. [returned_refit.py](probes/rev6/returned_refit.py) puts the pair rule in memory. The joint band of `att[1]` and `atc[1]` covers both effects in .958 of 4,000 samples, with arm 2 constant or not. With 30 clusters and the cluster jackknife the two intervals cover .956 and .951 in 800 samples, against .958 and .954 when arm 2 varies. A replicate refit replaces the standard error in the same way and was not measured. The build shows with T3 that its intervals are these, and counts the intervals that come back in registered draws as it counts the lost ones.

**What the screen says.** [studies.md](studies.md) goes through the 248 registrations. It is evidence from samples and not a proof of zero. No draw with a cost or another continuous outcome is expected to hold a constant arm or regimen. A yes/no outcome keeps today's answer on every route that has the check, but for the intervals above. For the routes that are new for a yes/no outcome the screen expects no draw. No gated verdict is known to change.

`plugin_interval` is empty under `constant_arm_cell_plugin`, unlike most statuses, so a study draw that newly takes it would record an interval with no limits.

**What the build does.**

1. Before any code it freezes, on main, which estimates show an interval in the studies of step 2.
2. It evaluates the real masks of section 2.2 on every registered draw, primary and gated property, of the studies that report a route that is new for its outcome (`studies.md`, section 2). That needs no fit: the outcome, arm, level, stratum and score sets of each draw are enough. For a score that a fit estimates, it uses the fitted one. A study whose data are missing from the checkout is fetched first.
3. With the finished code it refits each draw that step 2 finds, and compares availability, label and row with the frozen ones, gains and losses apart.
4. It stops and reports when a gated cell loses its pass or cannot be computed. A study that it could not check is listed as unresolved in the PR, never as unchanged. Any other change is reported and gets its row in `tests/canonical/recorded-before.md`.

## 6. Plots and assessment

No new estimator, engine, target or option, and no new status, so `KINDS` and the plot result matrix gain nothing. `constant_arm_cell_plugin` and `constant_node_plugin` have their plot and assessment behaviour already. What changes is which results reach it, and three-arm `att` and `atc` that leave it:

| operation | answer | shown by |
| --- | --- | --- |
| forest and effect plots, `summary()`, `to_frame()` | the estimate is drawn with no interval, as for a yes/no outcome | one cost case in `test_plotting_result_matrix.py` |
| mediation and ATMLE plots and summaries | the same, new for these results | one draw of each in that module |
| targeting-curve plot, table and `summary()` | points with no interval or band, and the reason in the table and the note | T20 |
| `contrast()`, `simultaneous_bands()`, omitted-variable and marginal bounds, simulated confounding, E-value | refused or withheld with the status's reason. `marginal.py:597` already checks for every outcome | T18 |
| missingness tilt | withheld by inheritance: it copies the reported status (`_tilt_targeting.py:756`) | T18 |
| `truncation_curve()` | withheld at every bound: each bound is estimated by the shared check. Probed | T18 |
| `refute()` | runs, and prints the plug-in standard error under that name. A test that needs an interval reads `descriptive`, as for a yes/no outcome. A single refit that is withheld has no Wald test, and the report says so (`refute.py:7690`). A placebo permutes treatment, so its arms vary and its refits are ordinary. Probed | T18 |
| `validate()`, `assess()` | run: they show the status and its count (`assessment.py:5510`) | T18 |
| `effect_curve()`, its band, `heterogeneity_test()` | read the coefficients of the conditional contrast. A coefficient that reads a constant cell already has the status for a yes/no outcome, and with line 1 for a cost. The points stay, and the standard error, the band and a test that reads a withheld coefficient are refused with the reason (`effect_curves.py:308`, `:877`, `:925`) | T8 |
| learner assessments | unchanged: they compare predictions and estimates, and read no interval | none needed |
| ATMLE refits | each refit takes the status by line 10 | T12 |
| nuisance diagnostics, balance, overlap | unchanged: they read no interval | none needed |

## 7. Docs

- `technical-reference/inference.md`: "Small-sample scale", the paragraphs on the check, and the status table rows for `constant_arm_cell_plugin` and `constant_node_plugin`.
- `architecture-invariants.md:317-363`, and its row on `score_check()` and the support label, which says that a constant arm leaves the label alone.
- `technical-reference/point-treatment-tmle.md:989`, `:1570` and X337's text on the exemption; `scope-and-refusals.md:68`, `:164`, `:170`; the mediation, ATMLE, adaptive IPTW and longitudinal pages, one sentence each.
- `conditional-effects.md`, the targeting-curve text; `sequential-baselines.md:110`; `parametric-gformula.md:204-211`; `hard-stop-review.md:130`; `validation-methods.md:4041`; `user-guide/capabilities.md`, the arm wording. `longitudinal-tmle.md`, the constant-node text: any outcome when the whole node is one value, and one sentence that names the gap: when the pooled rows vary, a constant treatment level among them is not checked, also when each level is constant at a different value, and the interval can be too narrow.
- `roadmap.md` F41 and F31: any outcome, and the limits of section 1.
- `user-guide/inference.md` and `reading-output.md`: what to do when an arm costs nothing (2.3).
- The point-treatment page: with three or more arms, `att` and `atc` read their own two arms.
- The release note.

## 8. Order of work and dependencies

1. Start the branch from main.
2. Steps 1 and 2 of section 5, before any code.
3. The code, with its tests.
4. Step 3 of section 5, with the finished code. It can stop the row.
5. Implementation review, then one independent review of the finished change before the PR merges.

X327 and X334 touch `_inference_status.py` and the longitudinal texts. First ready lands first. X385 (levels of a mixed regimen) starts from this row's function of line 12. X382 (`constant_target`) and X349 (averages that X343's rule withholds although they cover) are neighbours: this row does not change what they own.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Should a user be able to declare that an arm's outcome is fixed by design, and get an interval? | Not in this row. The interval of the other arm's mean gives the answer today, and the text says how |
| 2. Should an earlier-node cell be read when its carried prediction is constant for a real reason? | No. The recursion cannot tell the two causes apart |
