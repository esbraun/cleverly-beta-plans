# X345 plan: no interval for an estimate that reads an arm whose outcome never varies

Rev 5, 2026-12-25. Reviews: [1](plan-review.md), [2](plan-review-2.md), [3](plan-review-3.md), [4](plan-review-4.md), which found no blocker or major

Code is cited at cleverly-tmle `467d1647` (main). `X337:` marks a line on `6d0e6ed6` and `X336:` one on `2ad10a22`, because this row is built on both. `tmle` is `src/cleverly/estimators/tmle.py`. Numbers are in [probes/results.md](probes/results.md).

**In short.** When every row of an arm has the same outcome, the data show no spread for that arm, and the standard error leaves it out. For a yes/no outcome the library withholds such intervals. For a cost it shows them, some with the label `supported`, and they covered the truth in 0 of 190 draws. This row applies one rule to every outcome, and closes the routes that lack it, the targeting curve among them. No estimate changes.

## 0. Sources read

| source | what it gives |
| --- | --- |
| `docs/roadmap.md` F41; `docs/technical-reference/inference.md`, "Small-sample scale" | the shipped rule for a yes/no outcome, and its reason. On the registered boundary law such intervals covered in none of 191 samples |
| `docs/architecture-invariants.md:296-327` | who sets each status, and the order of precedence |
| the [third X337 review](../../archive/closed/2026-12-29-X337.md), T1 and t1 | the finding |

No paper was read. The plan makes no claim that needs one: section 2 is arithmetic on the plug-in variance.

## 1. Scope

**Ships**

1. The constant-arm check of the point-treatment estimators runs for every outcome, at any constant value, not only at an end of the range.
2. `att` and `atc` record the two arms whose outcomes they read, so the check reaches them.
3. A controlled direct effect reads the rows at its fixed level. Today an arm that is constant only there is missed, for a yes/no outcome too.
4. The same rule on the routes that build their own estimates: `AdaptiveIPTW`, mediation, the external-control ATMLE, and `assess_score`.
5. A longitudinal mean whose followers all have one observed outcome at the last node takes `constant_node_plugin` at any value. Today only 0 and 1 on the unit scale count, which are the ends of the range.
   A regimen that mixes treatment levels at the last node, such as an incremental, stochastic or shifted one, is checked level by level. The rule holds at each reported horizon, for an end-of-study, a repeated and a survival or competing-risk outcome, and for the coefficients of a longitudinal working model that read a constant regimen.
6. `targeting_curve()` withholds each row that reads an arm with one outcome value, for a yes/no outcome too. Today it covered 0 of 45 with the label `supported`.
7. The label no longer hides an unsolved equation of an estimate that keeps its interval (section 2.4).

**Changes for a user.** The interval, p-value and standard error of such an estimate disappear, and `plugin_std_error` keeps the number. An `LTMLE` of a yes/no outcome under a regimen that mixes levels (section 2.2a) keeps its interval, wider, when the constant level has six units or more, and loses it below that. The rule reads the count of the level and not its weight, so a rare level of little weight withholds too, although many such intervals cover today (97 of 104 in one probe). A fit that holds one reports no simultaneous band, as for a yes/no outcome today. The other arm's mean keeps its interval.

**Out of scope**

- An arm with one or two different values. Its interval is shown; X337 labels it experimental when the predictions sit near an end of the range.
- Pooled working models where a group smaller than a regimen's followers at one level, or than an arm by modifier cell, sets a coefficient: [X343](../../archive/closed/2026-12-29-X343.md) for longitudinal models. F41 records the limit for point models.
- Structural nested means: [X327](https://github.com/esbraun/cleverly-beta-plans/blob/1d7f3c3b926cde32cde52e436c9c4214b039aa89/rows/X327/plan.md).
- The parametric g-formula when only one regimen's followers are constant. Its outcome model pools every history, so the followers do not decide its standard error. [X343](../../archive/closed/2026-12-29-X343.md) ran this case: the interval of an additive cost model covers .93 among the constant fits, and no rule is needed.
- A continuous dose has no levels, so a longitudinal fit of one is checked over the pooled followers only.

- `LTMLE(survival_model="hazard")`, with or without `msm=`. It fits no last-node regression by level, builds its own cells, and keeps them, its status and its label.
- An earlier node of a survival fit at which one level has no event. The status sees it only when the whole carried target is constant, as for a static regimen today.

**Already withheld, checked on X336 and X337:** `BlipProjection` (`few_deciding_units_plugin` in 32 of 32 draws).

**Refused.** Nothing new. X337 refuses a mediation fit whose constant arm is at an end of the range, because its equation has no solution. That refusal applies only with `submodel_alpha="auto"`. With a set alpha, such as .9995, the fit runs and takes the status of this row.

## 2. Theory

The estimand, identification, estimate and influence curve are unchanged. **Linear-remainder verdict: not affected.** No reduced regression is fitted.

### 2.1 The defect

The estimate's curve holds, for each arm $a$ it reads, the term $h_a(W)\,1\{A=a\}\{Y-\bar Q(a,W)\}$. Suppose that all $n_a$ outcomes of arm $a$ equal $c$. A regression fitted to them predicts $c$ or close to it, so the term is near 0 on every row. The variance estimate then holds nothing for the arm. Its true share is $E[h_a^2\operatorname{Var}(Y\mid A=a,W)]$, which the data cannot bound: a value with probability $p$ is missed with probability $(1-p)^{n_a}$, and for a cost its size is free. So no factor on the standard error repairs it. For a yes/no outcome the missed value is at least known.

The argument uses neither the range nor the value $c$. It holds for a control arm that costs 0, one that costs 5 in every row, and one at a declared bound.

### 2.2 The rule

An estimate takes `constant_arm_cell_plugin` when an arm that it reads shows one outcome value over the scored rows. Values count as one when their spread is at most $8\varepsilon M$, where $\varepsilon$ is the machine precision and $M$ is the largest $|Y|$ over all scored rows of the fit, not of the arm alone. Every caller passes the outcome in its own units, never a longitudinal step mapped to 0 to 1. That catches 0.1 + 0.2 beside 0.3, which reads `supported` today. A yes/no outcome is unaffected. A row is scored when its weight is positive, its outcome is observed, it lies in the estimate's stratum, and, for a direct effect, its intermediate has the fixed level.

An arm is **read** when its residual term has a nonzero weight in the curve:

| estimate | arms read |
| --- | --- |
| arm mean, `ate`, `par`, regimes, tilts, policies, projections | as today for a yes/no outcome |
| a registered custom target | the arms it records. One that records none reads every arm |
| `att[a]`, `atc[a]` | $a$ and the reference, not the other arms |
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

### 2.2a The last node of a longitudinal fit, level by level

This section reads the iterated-mean recursion, and the estimators of lines 12 and 13 that follow it. A hazard fit is unchanged: its working-model intervals with an empty node covered in 88 to 91 of 93 draws for each of three coefficients in the third review's probe.

Each reported horizon has a last node, whose target is an observed outcome: the end-of-study outcome, the repeated outcome of that time, or on a survival fit the event of the cause among the rows at risk. Take the rows of that node with a positive weight and a nonzero clever covariate, and split them by the treatment received there. The node is flagged when one level holds one outcome value. A static regimen reads one level, so this contains the rule above. The coefficient of a level's residuals is not zero, and their share of the variance is missing, exactly as in 2.1.

- **A cost, and any fit out of reach of the boundary-node supplement** (`IPSI`, `SDR` and the others in `BOUNDARY_NODE_OUT_OF_REACH`): `constant_node_plugin`.
- **A coefficient of `LTMLE(msm=)`:** a regimen's followers at one level that hold one value form a constant cell. A coefficient whose projection row is nonzero on that regimen and horizon takes `constant_node_plugin`. This is the rule that `_modifier_cells` applies to a point `msm`. It holds for a cost and a yes/no outcome, and no supplement applies, because the targeting is pooled. The iterated-mean recursion refuses a whole regimen at 0 or 1 already (`longitudinal/msm.py:712`), and stays so.
- **A fit in reach** (`_boundary_reach` returns `None`): an `LTMLE` of a yes/no outcome or event under a static, dynamic, known stochastic or shifted regimen. Each constant level becomes one `BoundaryCell` with its own rows, in place of the pooled cell and never beside it.

**The supplement per level.** The shipped supplement adds $s_m\,|C_i|$ with $s_m^2=\hat h(1-\hat h)$ and $\hat h=1-(\alpha/2)^{1/m}$ for the $m$ units of the cell. A level at which only 0 was seen has an unknown but bounded risk, which is why a supplement is possible here and not for a cost. $\hat h(1-\hat h)$ is the largest variance for a risk up to $\hat h$ only while $\hat h\le 1/2$. Above that it falls again, and with one unit it is .024 while the variance can be .25. So where the last node mixes levels, a level whose bound exceeds 1/2, which is five units or fewer at 95%, gives `constant_node_plugin` in place of the supplement.

The floor applies only there. A cell that is the whole node, because its rows hold one level, keeps the shipped supplement, as does every earlier node. `boundary-node-ltmle` measures that case down to one unit, and the shipped interval covered 1,557 of the 1,570 draws with one to five units in its cell `interior_n100`, regimen "always". At a larger risk five units or fewer give no proved bound there either. That is a limit of the shipped supplement, which this row does not change.

| units in the level | constant draws | covered without the cell | covered with it |
| --- | --- | --- | --- |
| 1, 2, 3 | 114 | 0 | 29 |
| 6 | 92 | 0 | 92 |
| 10 | 85 | 0 | 85 |
| 20 | 94 | 1 | 94 |
| 30 | 75 | 11 | 75 |

The table is for a known stochastic regimen at n = 300 ([probes](probes/results.md), sections 7 and 8). The supplement is cautious, and it repairs intervals that cover almost never. No registered study measures it for a mixed regimen, so an estimate whose supplement holds a cell of one of several levels reads `experimental` and says so, as does a contrast that reads it. A static regimen in the same fit keeps its label. The hazard fits build cells per level already. This row changes neither their cells nor their labels.

### 2.3 Alternatives rejected

| rule | why not |
| --- | --- |
| withhold only at an end of the range | a constant 5 has the same defect, and reads `supported` today |
| X337's few-event label alone | the interval is still shown with coverage 0 |
| drop the yes/no condition and nothing else (the review's second suggestion) | tried: `att` and `atc` stay shown, because on a cost they have no `bounds` and record no reads |
| withhold by the arm's share of the variance, as X327 does | the share is estimated from the arm that shows no spread. X327 can pool a working variance over the cells; a TMLE does not assume one |
| withhold a yes/no `LTMLE` whenever one level of a mixed regimen is constant | with six units or more the supplement repairs the interval, in 346 of 346 constant draws |
| hold the variance at 1/4 for a level of five units or fewer | tried by the second review: 32 of 60 with one unit |
| an interval from a bound on the missed values | F41: no source gives one for a TMLE, and a cost has no bound on the size |

**When the constant is a fact.** Sometimes an arm costs nothing by design. Then its mean is known, and the effect is the other arm's mean minus that constant. The fit still shows the interval of `ey1`, and shifting it by the constant gives the interval of the `ate`. The status text says so, and adds that the constant must be known by design, not read from the data. For `att` the other arm's mean among the treated is a plain sample mean.

### 2.4 The label

`score_verdict_support` (X337: `tmle:1455`) skips the score condition of the **whole fit** when one estimate has the constant-arm status. The reason was that a constant arm of a yes/no outcome leaves its own equation unsolved. With this row the skip would reach every cost with a constant arm, so an unsolved equation of the other arm would go unreported and `ey1` could read `supported`. The skip becomes narrow, row by row of `score_check()`:

| row | rule |
| --- | --- |
| an estimate's influence curve | left out when that estimate has the constant-arm status. This is the row that fails in practice, because its standard error is near 0 |
| a `fluctuation` row of a group with one column per arm | judged again without the columns of the constant arms: the largest score over the other columns of `repeats[r].fluctuations[group]`, against the row's own bar |
| a `fluctuation` row of any other group (`att`, `atc`, regimes, tilts, policies, working models), or with no score per column | left out when every estimate of the group has the constant-arm status; otherwise it counts whole |
| `(mechanism)`, sampling tilt | always counts: it reads no outcome |
| `(reduced)`, correction | by its arm, as for a column |

An arm is constant here when it holds one value over all scored rows of the fit. An arm that is constant in one stratum only does not take its column out, because the marginal mean reads that column and is shown. No new field is kept on the result. A yes/no fit whose joint group fails beside a shown estimate changes from its row's label to `experimental`; in the reviewer's fits every group row was solved, so none changed. `score_reason` gets the rows that are kept, so the sentence names them and their largest ratio only.

X337's exemption (`constant_arm_rows`, X337: `src/cleverly/estimators/_outcome_floor.py:133`) drops its few-event flag for a constant arm of a yes/no outcome. Its reason, that the status withholds every estimate that reads the arm, now holds for every outcome, so its yes/no condition goes. The same holds for `_separated_outside_constant_arms`.

## 2a. Four questions

The row is outside the early challenge trial, so there is no separate challenge.

1. **Can it work at all?** Yes. The prototype withholds the same estimates for a cost as main does for a yes/no outcome, on 17 routes, and the supplement per level ran on 1,320 draws.
2. **Which routes reach the code?** The table in section 4.
3. **Which input would break the rule?** (a) An arm with one row is constant by definition; withholding is right, since one row shows no spread. (b) An arm that is constant up to rounding: the tolerance of 2.2 catches it. (c) A refit that drops the only varying rows of an arm. A jackknife or replicate refit counts it as withheld and the replicate rules of X336 decide. The ordinary bootstrap keeps it, and that is right: the bootstrap reads only the refit's estimate, which is a valid draw, and no status (T9). (d) A few levels or strata with few rows. A yes/no outcome with a low risk often has a constant cell there, so mixed regimens and group effects lose or widen more intervals than whole arms do. The list of section 5 counts them.
4. **What ends the row?** A registered study with a gated interval that the rule would withhold in more than a negligible share of its replications. Section 5 settles this before the code is final.

## 3. Code

| # | file | change |
| --- | --- | --- |
| 1 | `tmle:11219` (X337: `tmle:11288`) | `checks_cells` is `cell_rows is not None`. The inherited range status reads `(0, 1)`, so it needs its own yes/no condition |
| 2 | `src/cleverly/targets/base.py:580`, `targets/builtin.py:1029` | a record `outcome_arms` beside `reads`, filled by `_conditional` with the arm and the reference. It is separate because `reads` means "a function of these means" to `_with_arm_components`, `CTMLE` and X337's `_unsolved_codes`, and `att` is not one. The guard at `tmle:11255` goes: every estimate is checked, against `reads`, else `outcome_arms`, else every code. A custom target on a cost has no `bounds`, so the guard skips it today. `ey_obs` records empty reads and stays shown |
| 3 | `tmle:11160-11303`, `_modifier_cells` | the scored rows come from `targeted_rows(data, intermediate_value)` (`estimators/direct_effect.py:365`). `constant_outcome_cells`, `_arms_read_by_code` and `_modifier_cells` get that one mask |
| 4 | `src/cleverly/inference/influence.py:1787` | compare the spread with the tolerance of 2.2 in place of `numpy.unique` (a comparison takes .011 s against .045 s at a million rows). One helper, `one_value`, serves every line below |
| 5 | `tmle:12079` | pass a pattern limit for `msm` too: more patterns than terms already means the empty answer, when every pattern has a cell of positive weight. Without it a cost with a continuous modifier pays .57 s per million rows |
| 6 | `score_verdict_support` (X337: `tmle:1455`), `src/cleverly/_support.py` `score_reason` | section 2.4 |
| 7 | X337: `_outcome_floor.py:133-162`, `tmle:1526-1555` | drop the yes/no condition, and correct the two docstrings |
| 8 | `src/cleverly/estimators/iptw.py:2035-2080` | `_targets` applies the check through `bounded_status`, with the arms of each owner from `_arms_read_by_code`, per stratum. An estimated mechanism already withholds, so this matters for a declared one. `_assemble` (`iptw.py:2013`) rebuilds each stratum estimate with `make_estimate`, so it passes `inference=estimate.inference`; without that every stratum loses the status |
| 9 | `src/cleverly/estimators/mediation.py:1353`, `:1402` | each block gets the status by the table in 2.2. `smooth_contrast` and `ratio_contrast` carry it to the effects |
| 10 | `src/cleverly/estimators/atmle_result.py:1165` | the status in place of `WORKING_MODEL_STATUS`, over the trial rows. The replays and derived estimates that build a second estimate from the fit take the same |
| 11 | X336: `src/cleverly/effect_curves.py:2909-2925` | `constant_arm` and `calibration` drop `_binary`, and `_cells` passes `binary=True`, which means "one value counts as constant". X336's bound for the risk rows already has a scale for an unbounded outcome |
| 12 | `src/cleverly/longitudinal/sequential.py:5093` | `constant_nodes` also reports the last node of the fit's horizon by the rule of 2.2a, for an end-of-study, a repeated and a survival or competing-risk outcome. The step keeps the received level of its rows for this, and the check reads the outcome or event of `data`, not the scaled target. `constant_target` keeps its meaning, because it decides which node fits no learner and a change there would move estimates |
| 12a | `longitudinal/estimator.py:6946` `_msm_estimates` | the constant cells of 2.2a over `msm_fit.fits`, read against the projection rows of each coefficient, for the iterated-mean recursion only |
| 13 | `longitudinal/baselines.py:657-671` | the same condition for the IPW and g-computation baselines, which read followers, on their survival branch too, through one helper beside `constant_nodes` |
| 14 | `longitudinal/gformula.py:2606` | flag the last node when all rows of the pooled outcome model hold one value, at any value |
| 15 | `sequential.py:5128` `boundary_cells`; `longitudinal/estimator.py:6681` | one cell per constant level of the last node for a yes/no outcome or event, in place of the pooled cell. The choice between supplement and status is made before `boundary_loadings`, from the units of each cell, only at the last node, and only when it holds more than one level. `boundary_loadings` itself does not change. The `experimental` label is set per estimate, as the sparse-arm label is, not through a condition of the whole fit |
| 16 | `src/cleverly/targeting_curves.py:1334`, `:198`, `:1591` | `targeting_fit` finds the constant arms of each set of rows in 2.2 from `data` and the block weights. `_TargetingRows` withholds those rows through a new `WITHHELD` reason, which also removes the band and the p-value. Both entry points (`study.py`, `_curve_assessment.py:988`) end here |
| 17 | `src/cleverly/_inference_status.py:2050`, `:1838`, `:1108` | the texts: any outcome, a cost as the example, the advice of 2.3 |
| 18 | `longitudinal/estimator.py:6858-6866` `_warn_parameter_statuses` | the advice to report other horizons or a coarser grid stays for a survival fit only. For another outcome the warning names the regimen and the level that hold one value. For the floor it names the level, its units and the bound |

An earlier node of a longitudinal fit is not read for interior constants. There the target is a prediction carried back, and a regression on an intercept makes it constant with no defect (`sequential.py:5255`, docstring).

`BOUNDARY_NODE_OUT_OF_REACH` sends a continuous outcome to the status and not to the binomial supplement, so a cost never reaches it. This decides lines 12 and 15.

No new estimator, engine, option or status. The targeting curve gains one reason text, and a longitudinal estimate one label reason.

## 4. Tests

New module `tests/unit/test_constant_arm_any_outcome.py`. A helper draws a frame whose arm 0 is constant. Each test runs the constant at an end of the range and inside it, unless the row says otherwise.

| test | asserts | mutation that must fail it |
| --- | --- | --- |
| T1 | `att` and `atc`, alone, together and beside `ate`: withheld, and so are `ate` and `ey0`; `ey1` is shown. The estimates and `plugin_std_error` equal those of the fit with the check off. A registered custom target that records no reads is withheld, and `ey_obs` is shown | restore the yes/no condition; restore the guard on `bounds` |
| T2 | near miss: one row of arm 0 differs by 1e-9 of the range. No estimate takes the status. An arm that holds `.1 + .2` and `.3` does, a change score of 5.6e-17 beside 0 does, and so does a longitudinal level with two values equal at 100.3 up to rounding, `q_bounds=(100, 1000)` and every outcome between 100 and 105. The test asserts that their gap on the 0 to 1 scale exceeds the tolerance on that scale | a tolerance of 1e-8 of the range; an exact comparison; the arm's own largest value as the scale; read the scaled step |
| T3 | three arms with arm 2 constant: `att[1]` and `atc[1]` are shown, `att[2]` and `atc[2]` withheld, on a cost and on a yes/no outcome | drop `outcome_arms`, so every code is read |
| T4 | the constant arm is the treated one | check only the reference |
| T5 | a direct effect whose arm is constant only at the fixed level is withheld at that level and shown at the other; yes/no and cost. An arm constant only at the other level changes nothing | pass `data.observed`; ignore the level |
| T6 | rows of weight 0 and rows with a missing outcome do not make an arm vary | drop either from the mask |
| T7 | strata: only the stratum with the constant arm is withheld. Fold-evaluated and repeated fits agree with the pooled one | drop `_carry_cell_status` |
| T8 | `effect_curve()` and `heterogeneity_test()` of a conditional contrast with a constant cell; regimes, tilts, discrete policies, natural course, `msm` and projections: the arms read are those of the yes/no case. The same design is fitted with a yes/no outcome and with a cost, and the set of withheld names is equal | give the cost its own route |
| T9 | clusters, linearized replicates, cluster jackknife and replicate refit: withheld. A jackknife or replicate refit that alone has a constant arm counts as failed, and the report names it. An ordinary bootstrap refit with one stays a draw, with 0 failed | let the refit through; count it as failed in the bootstrap |
| T10 | `AdaptiveIPTW` with a declared mechanism, per arm, per regime and per stratum | drop the check; drop `inference=` in the rebuild |
| T11 | mediation, constant inside the range: blocks and effects by 2.2, for natural, interventional and incremental effects. The indirect effect that reads the other arm is shown. The natural block without a confounder is shown, and with one it is withheld. At an end of the range with `submodel_alpha=.9995`, for a cost and a yes/no outcome, the same blocks are withheld | withhold every block; read $a'$ in place of $a$; the natural block always reads none |
| T12 | ATMLE: constant over the trial rows with varying external rows is withheld; varying trial rows with constant external rows are shown | read all rows |
| T13 | `assess_score` with a constant arm on a cost: every row withheld. A constant cell of a two-valued score withholds the coefficient that reads it | restore `_binary` |
| T14 | `LTMLE`, `SDR`, a Riesz regimen fit, and the IPW and g-computation baselines, with learners under which those two show an interval: the regimen with one outcome value and its contrasts are withheld, and the other regimen is shown. The same at each time of a repeated cost. `LTMLE(msm=)` with two and with four regimens, "never" constant at 5: each coefficient that reads it is withheld. A hazard working model with an empty node keeps its numbers bit for bit, and the test names its status and label. The warning for a cost names the regimen and level and does not speak of horizons. The parametric g-formula: withheld when every row holds 5, shown when only one regimen's followers do | restore the 0 and 1 condition; end-of-study only; leave the working model to the few-deciding-units check; apply the rule to a hazard fit; give the g-formula the followers' condition |
| T14a | mixed regimens with one constant level: `IPSI`, a known stochastic regimen, a dynamic rule and a shifted categorical treatment. Each for an end-of-study, a repeated and a survival outcome where the fit takes it. A cost, and `IPSI` or `SDR` of a yes/no outcome: withheld. A level that no row with a nonzero clever covariate holds is ignored | read only the pooled rows; ignore the clever covariate; end-of-study only |
| T14b | the supplement per level, `LTMLE` of a yes/no outcome and of an event. The added variance equals the closed form computed in the test: $\sum_i s_m^2C_i^2/n^2$ for independent rows, and $\sum_u(\sum_{i\in u}s_m|C_i|)^2/n^2$ over clusters $u$, with two flagged rows in one cluster. Levels of one and five units are withheld and the warning gives the reason, a level of six is supplemented, and a cluster counts as one unit. Two levels constant at the same value give two cells and no pooled one. A static regimen on a survival fit, where earlier events leave three followers at risk at the last node and none has the event: its interval is shown, its node record holds 3 units, and the added variance equals the closed form. A second static regimen, `supported` when fitted alone, keeps its numbers and that label beside the mixed one. The mixed one and its contrast read `experimental` with the reason, and `boundary_node_parameters` lists them | no floor; the floor on every cell; square before the sum in a cluster; count rows in place of clusters; use the pooled count for $m$; add the pooled cell; lower the label of the whole fit; do not lower it |
| T15 | an earlier node with an intercept-only regression, whose carried target is constant inside the range: no status | read every node |
| T16 | label, on a real fit whose stored score vector is set, not on a stubbed check, for a cost and a yes/no outcome. An unsolved column of the varying arm reads `experimental`, and the sentence names it with its own ratio. An unsolved column of the constant arm alone leaves `ey1` its row. An unsolved mechanism column always counts. An untouched yes/no fit with a constant arm keeps `ey1` `supported`. With an arm constant in one stratum, the marginal mean still reads its column | the whole-fit skip; no skip; leave out a column for a constant stratum; take the ratio over all rows |
| T17 | X337's few-event flag ignores the constant arm on a cost, and still fires for the other arm | restore either condition |
| T18 | `marginal_bounds`, the omitted-variable bound, simulated confounding, `contrast()` and the simultaneous band refuse or withhold with the status, for `att` on a cost. A saved and loaded result keeps it. One parametrized case per consumer | for each consumer, replace the status of the estimate by `influence_curve`: its case must fail |
| T19 | the pattern limit of line 5 gives the same codes as no limit, on random designs with zero-weight cells | set the limit one too low |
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

**No new study.** The rule shows nothing that was hidden, so there is no new interval to calibrate. What it claims is checked exactly by T1 to T15.

The supplement per level widens an interval that is shown today, or withholds it below six units, and the label `experimental` says that no study measured it. A study that would raise that label is not part of this row.

**Which registered studies move is open.** The row changes yes/no outcomes too, so the shape of the outcome does not settle it. Before the code is final, the implementation writes `rows/X345/studies.md`: every registered study on a route of section 3, for both kinds of outcome, by the scored rows of that route.

| route | studies to start from | rows to scan |
| --- | --- | --- |
| point `TMLE` on a cost | every non-binary law; `small-sample-wald` and `asymmetric-wald` are done: at most 4.4e-16 a replication for H2 | arm, arm by stratum, arm by modifier cell |
| direct effects | `canonical_cde_tmle`, `cde_tmle_properties` | arm at the fixed level |
| `AdaptiveIPTW` with a declared mechanism | the `adaptive_iptw` family | arm, regime, stratum |
| mediation, ATMLE | `mediation_static`, `mediation_incremental` and its slow variant, the `adaptive_tmle` pair | arm, trial rows |
| `targeting_curve()` | `targeting-curves` | arm, top fraction, group |
| mixed regimens | the `lmtp`, `longitudinal_mtp`, `mtp`, `stochastic`, `ipsi` and `incremental` families | level at the last node among rows with a nonzero clever covariate |
| static longitudinal regimens of a cost, end-of-study and repeated | the `lmtp` parity, repeated-outcome and longitudinal families | level at the last node of each horizon |
| survival and competing risks under mixed regimens | the survival, `ipsi` and `boundary_node_ltmle` families; `boundary_node_ltmle` has static regimens, so 0 changes are expected. Count the widened and the withheld draws apart | level among rows at risk at each reported horizon |
| longitudinal working models | `ltmle_msm`, `lmtp_ltmle_msm`; `hazard_msm`, with 0 changes expected | level of each regimen and horizon |
| baselines and the g-formula | `sequential_baselines`, `parametric_gformula_study` | followers by level; the pooled model |
| `assess_score` | `score_assessment` | arm, cells of the score |
| labels | every study that records a label of a fit with a constant arm | rows of 2.4 |
| refits | studies of the jackknife and replicate refits | arm within each refit |

Each line gives the exact probability of a constant cell or, where the law gives none, a count over the committed seeds: draws withheld, draws widened, labels changed. A count of widened draws does not show whether a two-sided gate moves, so for such a study the list also gives the gated ratio of the standard error with the added variance, computed from the committed draws or from a refit of the widened draws alone. A study with a count above 0 is read again by its own rule. Nothing reruns unless a gated verdict changes; if one would, the row stops and the plan is revised. The implementation review checks the list.

Budget: under 2 CPU-hours, for the counts. The counts draw data and fit nothing, except where the clever covariate needs the fitted mechanism.

## 6. Plots and assessment

No new estimator, engine, target or option, and no new status, so `KINDS` and the plot result matrix gain nothing. `constant_arm_cell_plugin` and `constant_node_plugin` have their plot and assessment behaviour already. What changes is which results reach it:

| operation | answer | shown by |
| --- | --- | --- |
| forest and effect plots, `summary()`, `to_frame()` | the estimate is drawn with no interval, as for a yes/no outcome | one cost case in `test_plotting_result_matrix.py` |
| mediation and ATMLE plots and summaries | the same, new for these results | one draw of each in that module |
| targeting-curve plot, table and `summary()` | points with no interval or band, and the reason in the table and the note | T20 |
| longitudinal curves and summaries with a supplement per level | unchanged: they read the supplement as on a static regimen | T14b, one plot |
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
- `architecture-invariants.md:296-327`, and its row on `score_check()` and the support label, which says that a constant arm leaves the label alone.
- `technical-reference/point-treatment-tmle.md:1133` and X337's text on the exemption; `scope-and-refusals.md:158`; the mediation, ATMLE, adaptive IPTW and longitudinal pages, one sentence each.
- `conditional-effects.md`, the targeting-curve text; `sequential-baselines.md:110`; `parametric-gformula.md:204-211`; `hard-stop-review.md:130`; `validation-methods.md:3856`; `user-guide/capabilities.md:179`. The longitudinal text on the boundary-node supplement: levels, and the label.
- `roadmap.md` F41 and F31: any outcome, and the limits of section 1.
- `user-guide/inference.md` and `reading-output.md`: what to do when an arm costs nothing (2.3).
- The release note.

## 8. Order of work and dependencies

1. X336 and X337 are not merged. Start the branch from main after both land. If the row must start sooner, merge both branches locally and take main again before the review.
2. The list of section 5, from the laws alone. It comes first because it can stop the row.
3. Lines 1 to 7 with T1 to T9 and T16 to T19. Then lines 8 to 11 and 16, then 12 to 15, 17 and 18.
4. Implementation review, then one independent review of the finished change before the PR merges.

X327 and X343 touch `_inference_status.py` and the longitudinal texts. First ready lands first. X343's plan has read section 2.2 and names where the two meet (its section 8).

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Should a user be able to declare that an arm's outcome is fixed by design, and get an interval? | Not in this row. The interval of the other arm's mean gives the answer today, and the text says how |
| 2. Should a registered study measure the supplement per level, so that its label can be `supported`? | Not in this row. Open a row for it if a user needs the label |
| 3. Should an earlier-node cell be read when its carried prediction is constant for a real reason? | No. The recursion cannot tell the two causes apart |
