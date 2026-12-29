# X345 plan: no interval for an estimate that reads an arm whose outcome never varies

Rev 6, 2026-12-29. Reviews of rev 1 to 4: [1](plan-review.md), [2](plan-review-2.md), [3](plan-review-3.md), [4](plan-review-4.md). The first build stopped at the count of studies ([report](build-report.md)); section 2.2a and section 5 answer its two questions.

Code is cited at cleverly-tmle `3447345d` (main), which holds X336, X337, X340, X343, X347 and X355. `tmle` is `src/cleverly/estimators/tmle.py`, and `lest` and `lseq` are `estimator.py` and `sequential.py` in `src/cleverly/longitudinal/`. Numbers of rev 1 to 5 are in [probes/results.md](probes/results.md), those of rev 6 in [probes/rev6/results.md](probes/rev6/results.md).

**In short.** When every row of an arm has the same outcome, the data show no spread for that arm, and the standard error leaves it out. For a yes/no outcome the library withholds such intervals. For a cost it shows them, some with the label `supported`, and they covered the truth in 0 of 190 draws. This row applies one rule to every outcome, and closes the routes that lack it, the targeting curve among them. Where a constant treatment level holds only a part of a longitudinal estimate, a yes/no outcome bounds that part, and the interval goes only when the part is large. No estimate changes.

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
   A regimen that mixes treatment levels at the last node, such as a dynamic, incremental, stochastic or shifted one, is checked level by level (section 2.2a). The rule holds at each reported horizon, for an end-of-study, a repeated and a survival or competing-risk outcome.
6. `targeting_curve()` withholds each row that reads an arm with one outcome value, for a yes/no outcome too. Today it covered 0 of 45 with the label `supported`.
7. The label no longer hides an unsolved equation of an estimate that keeps its interval (section 2.4).

**Changes for a user.** The interval, p-value and standard error of such an estimate disappear, and `plugin_std_error` keeps the number. Under a regimen that mixes levels (section 2.2a) a constant level costs a yes/no outcome its interval only when it may hide more than a tenth of the variance, and an `LTMLE` keeps the interval, wider, when the level has six units or more. A cost loses the interval whatever the weight of the level is. A fit that holds one reports no simultaneous band, as for a yes/no outcome today. The other arm's mean keeps its interval.

**Out of scope**

- An arm with one or two different values. Its interval is shown; X337 labels it experimental when the predictions sit near an end of the range.
- Coefficients of working models that a group of equal outcomes sets, other than a whole arm or a regimen's whole followers: the rule of X343 reads them, with the misses its page lists.
- Structural nested means: [X327](https://github.com/esbraun/cleverly-beta-plans/blob/1d7f3c3b926cde32cde52e436c9c4214b039aa89/rows/X327/plan.md).
- The parametric g-formula when only one regimen's followers are constant. Its outcome model pools every history, so the followers do not decide its standard error. [X343](../../archive/closed/2026-12-29-X343.md) ran this case: the interval of an additive cost model covers .93 among the constant fits, and no rule is needed.
- A continuous dose has no levels, so a longitudinal fit of one is checked over the pooled followers only.

- `LTMLE(survival_model="hazard")`, with or without `msm=`. It fits no last-node regression by level, builds its own cells, and keeps them, its status and its label.
- An earlier node of a survival fit at which one level has no event. The status sees it only when the whole carried target is constant, as for a static regimen today.

**Already withheld:** `BlipProjection` (`few_deciding_units_plugin` in 32 of 32 draws).

**Refused.** Nothing new. The fits that refuse today because a constant arm at an end of the range leaves an equation without a solution (mediation with `submodel_alpha="auto"`, a point Riesz fit, a longitudinal working model) stay refused. With a set alpha, such as .9995, the mediation fit runs and takes the status of this row.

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

This section reads every fit whose curve holds a residual term at the last node: the iterated-mean recursion and the estimators of lines 12 and 13. A hazard fit is unchanged: X347 and X343 own its cells and its coefficients.

Each reported horizon has a last node, whose target is an observed outcome: the end-of-study outcome, the repeated outcome of that time, or on a survival fit the event of the cause among the rows at risk. Take the rows of that node with a positive weight and a nonzero clever covariate, and split them by the treatment received there. A **constant level** holds one outcome value by the tolerance of 2.2.

**The whole node is constant** (one level or several, all with the same value). `constant_node_plugin`, for every outcome and any value. In reach of the boundary-node supplement (`_boundary_reach` returns `None`) a yes/no outcome keeps the shipped supplement of the pooled cell, down to one unit. `boundary-node-ltmle` measures that case.

**Some level varies, or two levels are constant at different values.** The estimate then reads a constant level for a part of its curve only. What that part hides depends on the outcome.

*A yes/no outcome or event.* The size of a missed value is known, so its variance has a bound, and the question is whether it matters. For a constant level $\ell$ with $m_\ell$ units let

$$ \sigma_\ell^2 = \min\{\hat\sigma^2,\ 3/m_\ell\}, \qquad \hat V^s = \frac1{n^2}\sum_u \Bigl(\sum_{i\in u}\sigma_{\ell(i)}\,|\eta_i|\Bigr)^2, \qquad s = \frac{\hat V^s}{\hat V^s+\hat V}. $$

$\eta_i$ is the coefficient of row $i$'s outcome residual in the curve of the estimate, over its constant levels; $u$ runs over the independent units; $\hat V$ is the reported variance; and $\hat\sigma^2$ is the mean squared outcome residual over the rows of the node outside the constant levels. A route that stores no targeted prediction (the baselines) uses the outcome less its mean over those rows. With no varying row $s=1$. This is the sizing that X343 ships for a silent set, with its two shares and with no netting, because one node is read.

An `LTMLE` in reach of the supplement adds it for each constant level of six units or more. It is the shipped one with the level as its cell: $s_m^2=\hat h(1-\hat h)$, $\hat h=1-(\alpha/2)^{1/m}$. That is the largest variance for a risk up to $\hat h$ only while $\hat h\le 1/2$, which at 95% means six units. So the condition in code is $\hat h\le 1/2$, not a count. Then two shares decide:

| share | over | decision |
| --- | --- | --- |
| $s_1$ | every constant level, with $\hat V$ before the supplement | above .01 the estimate reads `experimental` |
| $s_2$ | the constant levels without a supplement, with $\hat V$ after it | above .10 the estimate takes `constant_node_plugin` |

At $s_1\le .01$ the label does not change, and the small supplement stays.

*A cost.* The size of a missed value is free, so no share bounds what the level hides. Any constant level gives `constant_node_plugin`. One exception: a level of one or two units counts only when more than one unit, and at least 5% of the units of the node, hold its value (X343's `_COMMON_VALUE`). One row always has one value, and on a continuous outcome that says nothing.

**A contrast** has its own $\eta$, the difference of the two regimens' coefficients, and its own share. Two regimens that agree on the varying rows leave a contrast that reads little but the constant level: in one law the contrast covered .447 where the regimen's mean covered .933. It also takes a withheld status, or the label, from either mean, as contrasts do today. A row that both regimens read counts once, with the larger $\sigma_\ell$.

**A coefficient of `LTMLE(msm=)`.** When all followers of a regimen hold one value at a horizon, a coefficient whose projection row is nonzero there takes `constant_node_plugin`. The rule of X343 withholds 77 of 78 such coefficients in the probe of two and four regimens. The other one is shown and does not cover. A level of a regimen that mixes levels is left to X343.

**What the probes show** (one node, n = 400, a dynamic rule that treats a share of the rows; 1,500 draws a law, and only the draws with a constant level; `LTMLE` and `SDR` agree):

| outcome, treated share | draws | estimate | plug-in covers | rule | with the supplement |
| --- | --- | --- | --- | --- | --- |
| yes/no, .50, rare | 215 | mean | .605 | 215 over .10 | 1.000 |
| yes/no, .50 | 254 | mean | .843 | 254 over .10 | .965 |
| yes/no, .30 | 244 | mean | .869 | 244 over .10 | .963 |
| yes/no, .10 | 567 | mean | .947 | 119 over .10, 448 between | .963 |
| yes/no, .10, larger risk in the level | 438 | mean | .941 | 431 over .10, 7 between | .972 |
| yes/no, .10 | 567 | contrast | .935 | 567 over .10 | .986 |
| yes/no, .04, mostly under six units | 255 | mean | .933 | 13 over .10, 242 between (.94) | too few units in 243 |
| yes/no, .04, mostly under six units | 255 | contrast | .447 | 253 over .10 | too few units in 243 |
| cost, 1,000 with probability .005, .50 | 930 | mean | .000 | withheld | none |
| cost, 1,000 with probability .02, .10 | 1,023 | mean | .000 | withheld; by the share 762 would be shown | none |
| normal, .02, one row in the level | 297 | mean | .936 | not a constant level | none |

The two cost rows are why a cost takes no share. X343 sizes a cost by the other rows' values; that would show all 930 and all 1,023.

**The separation check stays apart.** `_separated` (`lest:7139`) skips the times that `constant_nodes` returns, because a node with one value over all its rows has no finite solution by construction. A node with one constant level and one varying level does have a solution, so its unsolved step must be reported. `constant_nodes` therefore keeps its meaning and its two other readers, and the new facts live in a function of their own (line 12). This answers the second question of the build.

### 2.3 Alternatives rejected

| rule | why not |
| --- | --- |
| withhold only at an end of the range | a constant 5 has the same defect, and reads `supported` today |
| X337's few-event label alone | the interval is still shown with coverage 0 |
| drop the yes/no condition and nothing else (the review's second suggestion) | tried: `att` and `atc` stay shown, because on a cost they have no `bounds` and record no reads |
| for a whole arm, withhold by its share of the variance | an arm mean has no other rows to size the missing part, and for a cost any share can be wrong: 0 of 190 covered |
| for a yes/no level, withhold whatever its weight (rev 5) | in one law above it withholds 567 of 567 means whose intervals cover .947. The part that is missing has a bound there |
| for a cost level, withhold by the share | it shows intervals that cover 0 of 762 |
| no supplement for a level: withhold a yes/no `LTMLE` above .10 as every other fit | with six units or more the supplement repairs the interval: .963 to 1.000 for the mean in the laws above, and 346 of 346 in the rev 3 probe |
| hold the variance at 1/4 for a level of five units or fewer | tried by the second review: 32 of 60 with one unit |
| an interval from a bound on the missed values | F41: no source gives one for a TMLE, and a cost has no bound on the size |

**When the constant is a fact.** Sometimes an arm costs nothing by design. Then its mean is known, and the effect is the other arm's mean minus that constant. The fit still shows the interval of `ey1`, and shifting it by the constant gives the interval of the `ate`. The status text says so, and adds that the constant must be known by design, not read from the data. For `att` the other arm's mean among the treated is a plain sample mean.

### 2.4 The label

`score_verdict_support` (`tmle:1507`) skips the score condition of the **whole fit** when one estimate has the constant-arm status. The reason was that a constant arm of a yes/no outcome leaves its own equation unsolved. With this row the skip would reach every cost with a constant arm, so an unsolved equation of the other arm would go unreported and `ey1` could read `supported`. The skip becomes narrow, row by row of `score_check()`:

| row | rule |
| --- | --- |
| an estimate's influence curve | left out when that estimate has the constant-arm status. This is the row that fails in practice, because its standard error is near 0 |
| a `fluctuation` row of a group with one column per arm | judged again without the columns of the constant arms: the largest score over the other columns of `repeats[r].fluctuations[group]`, against the row's own bar |
| a `fluctuation` row of any other group (`att`, `atc`, regimes, tilts, policies, working models), or with no score per column | left out when every estimate of the group has the constant-arm status; otherwise it counts whole |
| `(mechanism)`, sampling tilt | always counts: it reads no outcome |
| `(reduced)`, correction | by its arm, as for a column |

An arm is constant here when it holds one value over all scored rows of the fit. An arm that is constant in one stratum only does not take its column out, because the marginal mean reads that column and is shown. No new field is kept on the result. A yes/no fit whose joint group fails beside a shown estimate changes from its row's label to `experimental`; in the reviewer's fits every group row was solved, so none changed. `score_reason` gets the rows that are kept, so the sentence names them and their largest ratio only.

X337's exemption (`constant_arm_rows`, `src/cleverly/estimators/_outcome_floor.py:134`) drops its few-event flag for a constant arm of a yes/no outcome. Its reason, that the status withholds every estimate that reads the arm, now holds for every outcome, so its yes/no condition goes. The same holds for `_separated_outside_constant_arms`.

## 2a. Four questions

1. **Can it work at all?** Yes. The prototype of rev 1 withholds the same estimates for a cost as main does for a yes/no outcome, on 17 routes. For levels, [probes/rev6/levels_sim.py](probes/rev6/levels_sim.py) ran the rule of 2.2a on 12 laws with `LTMLE` or `SDR`.
2. **Which routes reach the code?** The table in section 4.
3. **Which input would break the rule?** (a) An arm with one row is constant by definition; withholding is right, since one row shows no spread. (b) An arm that is constant up to rounding: the tolerance of 2.2 catches it. (c) A refit that drops the only varying rows of an arm. A jackknife or replicate refit counts it as withheld and the replicate rules of X336 decide. The ordinary bootstrap keeps it, and that is right: the bootstrap reads only the refit's estimate, which is a valid draw, and no status (T9). (d) A few levels or strata with few rows. A yes/no outcome with a low risk often has a constant cell there. For a level, the share decides; in the law with .04 treated and most levels under six units it keeps 242 of 255 means, which cover .94, and withholds 253 of 255 contrasts, which cover .44. A group effect has no such allowance and loses its interval, as a stratum does today. (e) A rare huge cost in a level of little weight: the share would show it, so a cost takes none.
4. **What ends the row?** A registered study whose gated verdict the rule would turn red. [studies.md](studies.md) has the count; none is projected.

## 3. Code

| # | file | change |
| --- | --- | --- |
| 1 | `tmle:11840` | `checks_cells` is `cell_rows is not None`. The inherited range status reads `(0, 1)`, so it needs its own yes/no condition |
| 2 | `src/cleverly/targets/base.py:578`, `targets/builtin.py:1078` | a record `outcome_arms` beside `reads`, filled by `_conditional` with the arm and the reference. It is separate because `reads` means "a function of these means" to `_with_arm_components`, `CTMLE` and X337's `_unsolved_codes`, and `att` is not one. The guard at `tmle:11878` goes: every estimate is checked, against `reads`, else `outcome_arms`, else every code. A custom target on a cost has no `bounds`, so the guard skips it today. `ey_obs` records empty reads and stays shown |
| 3 | `tmle:11840-11935`, `_modifier_cells` (`:11962`) | the scored rows come from `targeted_rows(data, intermediate_value)` (`estimators/direct_effect.py:365`). `constant_outcome_cells`, `_arms_read_by_code` and `_modifier_cells` get that one mask |
| 4 | `src/cleverly/inference/influence.py:1871` | compare the spread with the tolerance of 2.2 in place of `numpy.unique` (a comparison takes .011 s against .045 s at a million rows). One helper, `one_value`, serves every line below |
| 5 | `tmle:12925` | pass a pattern limit for `msm` too: more patterns than terms already means the empty answer, when every pattern has a cell of positive weight. Without it a cost with a continuous modifier pays .57 s per million rows |
| 6 | `score_verdict_support` (`tmle:1507`), `score_reason` (`src/cleverly/_support.py:4997`) | section 2.4 |
| 7 | `_outcome_floor.py:134`, `_separated_outside_constant_arms` (`tmle:1580`) | drop the yes/no condition, and correct the two docstrings |
| 8 | `src/cleverly/estimators/iptw.py:1998`, `:2060` | `_targets` applies the check through `bounded_status`, with the arms of each owner from `_arms_read_by_code`, per stratum. An estimated mechanism already withholds, so this matters for a declared one. `_assemble` (`iptw.py:2015`) rebuilds each stratum estimate with `make_estimate`, so it passes `inference=estimate.inference`; without that every stratum loses the status |
| 9 | `src/cleverly/estimators/mediation.py:1396`, `:1445` | each block gets the status by the table in 2.2. `smooth_contrast` and `ratio_contrast` carry it to the effects |
| 10 | `src/cleverly/estimators/atmle_result.py:1203` | the status in place of `WORKING_MODEL_STATUS`, over the trial rows. The replays and derived estimates that build a second estimate from the fit take the same |
| 11 | `src/cleverly/effect_curves.py:3020`, `:3026` | `constant_arm` and `calibration` drop `_binary` and use `one_value`. `_cells` keeps its `binary=`, which since X343 selects the rule for silent cells of a cost |
| 12 | `lseq`, beside `constant_nodes` (`:5257`) | a new function `last_node_levels(fit, data)` returns the constant levels of the horizon's last node with their rows, units and value, and whether the whole node is one value. It reads the outcome or event of `data`, never the scaled target. `constant_nodes`, `constant_target` and `_separated` do not change: `constant_target` decides which node fits no learner, and `constant_nodes` which unsolved node is excused |
| 12a | `_parameter_status` (`lest:7116`), `_msm_estimates` (`lest:7471`) | the whole-node status for any outcome and value. For a working model, each coefficient whose projection row is nonzero on such a regimen and horizon, iterated-mean recursion only |
| 12b | `lest`, a step beside `_judge_unseen_means` (`:6618`), called from both builders (`:6550`, `:6847`) | the shares of 2.2a for each finished mean and contrast, from the gradients that `_judge_unseen` already uses, on the variance that it reads (the linearized one under replicate weights). A level status goes through `precedent_status`, and the contrast's recorded components take the statuses of their means. The label is `sparse_arm_plugin` with `CONSTANT_OUTCOME_REASON`, as X343 stamps it. With `repeats` above 1 it runs in each draw. A label in one draw labels the reported median |
| 13 | `longitudinal/baselines.py:666`, `:672` | the whole-node condition at any value for the IPW and g-computation baselines, on their survival branch too, through the function of line 12. Their levels go through line 12b |
| 14 | `longitudinal/gformula.py:2606` | flag the last node when all rows of the pooled outcome model hold one value, at any value. Line 12b skips this estimator: its model pools every history |
| 15 | `boundary_cells` (`lseq:5292`) | for a yes/no outcome or event in reach, one cell per constant level with $\hat h\le 1/2$ of a last node that is not constant as a whole. Two levels constant at different values give two cells. `boundary_loadings` itself does not change. A fit out of reach never asks |
| 16 | `src/cleverly/targeting_curves.py:1334`, `:198`, `:1591` | `targeting_fit` finds the constant arms of each set of rows in 2.2 from `data` and the block weights. `_TargetingRows` withholds those rows through a new `WITHHELD` reason, which also removes the band and the p-value. Both entry points (`study.py:7945`, `_curve_assessment.py:1178`) end here |
| 17 | `src/cleverly/_inference_status.py`: the records of the two statuses and the band note (`:1179`) | the texts: any outcome, a cost as the example, a level that may hide more than a tenth of the variance, the advice of 2.3 |
| 17a | `src/cleverly/_longitudinal_floors.py`, `ENTRY_RAISES` | the entries that the replay of section 5 raises |
| 18 | `_warn_parameter_statuses` (`lest:7325`) | the advice to report other horizons or a coarser grid stays for a survival fit only. For another outcome the warning names the regimen and the level that hold one value. For a level it names the level, its units and the share |

An earlier node of a longitudinal fit is not read for interior constants. There the target is a prediction carried back, and a regression on an intercept makes it constant with no defect (`constant_target`, docstring).

`BOUNDARY_NODE_OUT_OF_REACH` sends a continuous outcome to the status and not to the binomial supplement, so a cost never reaches it. This decides line 15.

No new estimator, engine, option or status. The targeting curve gains one reason text.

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
| T14 | `LTMLE`, `SDR`, a Riesz regimen fit, and the IPW and g-computation baselines, with learners under which those two show an interval: the regimen with one outcome value and its contrasts are withheld, and the other regimen is shown. The same at each time of a repeated cost. `LTMLE(msm=)` with two and with four regimens, "never" constant at 5: each coefficient that reads it is withheld. A hazard working model with an empty node keeps its numbers bit for bit, and the test names its status and label. The warning for a cost names the regimen and level and does not speak of horizons. The parametric g-formula: withheld when every row holds 5, shown when only one regimen's followers do | restore the 0 and 1 condition; end-of-study only; leave the working model to the few-deciding-units check; apply the rule to a hazard fit; give the g-formula the followers' condition; leave the working model to X343's rule alone (a seeded draw in which its netting shows a coefficient) |
| T14a | a cost under mixed regimens with one constant level: `IPSI`, a known stochastic regimen, a dynamic rule and a shifted categorical treatment, for an end-of-study and a repeated outcome. Withheld at a level of three units, whatever its weight, and at two units when their value is common. A normal outcome with one follower at a level: shown, label unchanged. A level that no row with a nonzero clever covariate holds is ignored | read only the pooled rows; ignore the clever covariate; end-of-study only; take the share for a cost; drop the exception for one row |
| T14b | the shares, for a yes/no outcome and an event. $\hat V^s$ equals the closed form computed in the test from the fit's stored steps, for independent rows, for clusters (square after the sum in a cluster), and with weights. Three seeded `SDR` fits with $s_2$ above .10, between .01 and .10, and below .01: withheld, `experimental` with `CONSTANT_OUTCOME_REASON`, unchanged. A second static regimen keeps its numbers and its label beside the mixed one | sum over rows in place of units; leave out the cap by $\hat\sigma^2$; read $\hat\sigma^2$ over every row; swap the two bounds; stamp the whole fit |
| T14c | a contrast has its own share: a seeded fit whose mean is labelled and whose contrast with "never" is withheld. Two regimens that agree on the constant level: their contrast has $s=0$, and takes a withheld status only from a mean. Two fits that read the same constant rows count them once | inherit only; add the two means' $\hat V^s$ |
| T14d | the supplement per level, `LTMLE` of a yes/no outcome and of an event. The added variance equals the closed form: $\sum_i s_m^2C_i^2/n^2$ for independent rows, $\sum_u(\sum_{i\in u}s_m\lvert C_i\rvert)^2/n^2$ over clusters. A level of six units is supplemented, one of five goes to $s_2$, and a cluster counts as one unit. At `alpha=.01` the least count moves to the one at which $\hat h\le 1/2$. Two levels constant at different values give two cells and no pooled one. A small supplement ($s_1\le .01$) leaves the label. A static regimen on a survival fit, where earlier events leave three followers at risk at the last node and none has the event: its interval is shown, its node record holds 3 units, and the added variance equals the closed form | no condition on $\hat h$; the condition on every cell; a fixed count of six; count rows in place of clusters; use the pooled count for $m$; add the pooled cell |
| T14e | separation: a fit whose last node has one constant level and an unsolved step on the other keeps `separated_score_plugin`. A node with one value on all its rows still does not | let `constant_nodes` return the time of a constant level |
| T14f | the study reader of section 5: replicate 8 of `correction_necessity` gives its committed rows. The raised floors: the committed-record test holds each entry to its measured value or to a named raise | the direct read; an entry raised with no name |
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

**No new study.** The rule shows nothing that was hidden, so there is no new interval to calibrate. What it claims is checked exactly by T1 to T15, and the label `experimental` says that no study measured a supplemented level.

**Which registered studies move.** [studies.md](studies.md) lists every registration on a route of section 3, with the expected number of constant arms and levels in each fit set, and the draws that the rule changes. The short form:

| studies | what moves |
| --- | --- |
| `longitudinal-repeated-sdr` (gated) | labels and withheld means on 1 to 14 of 1,000 draws a stream. No row, no verdict |
| `longitudinal-repeated-outcome`, `canonical-ltmle-survival-crossfit`, `canonical-ltmle-competing` and its cross-fitted twin (gated); `canonical-ltmle-survival` (reporting) | the supplement widens at most 3% of a stream's draws, by 15% at most. No interval is lost. The cells it reaches gate on bias, or are not gated, or move in the third decimal or later |
| `few-cluster-longitudinal-designs` (reporting) | the floors of the rule means and their contrasts on some designs, by the rule below |
| every other registration | nothing |

**The few-cluster floors.** That study counts a withheld interval as a miss, and at 6 to 9 clusters a dynamic rule often has a constant level. So some of its entries would read higher under this rule. The treatment is the one that X340 used, with no new run:

1. The build draws the committed property draws again, for the rule and the stochastic kinds of every design with two or three visits, at each count of the ladder from the lowest shipped floor on. It fits 100 draws a configuration, and 1,000 where the rule newly withholds more than 1%.
2. A newly withheld draw whose committed interval covered becomes a miss. An entry rises, through `ENTRY_RAISES` in `src/cleverly/_longitudinal_floors.py`, to the first count from which every later count of the ladder passes the study's own coverage rule.
3. The study page lists each raised entry beside its measured value, and `recorded-before.md` gets the text. `point-floors.csv` does not change. No threshold, seed or count changes.

An entry only rises, so a user gets the few-cluster label at more counts and never at fewer. The replay with the prototype projects about 20 of the 448 entries, all for a dynamic rule: from 7 or 8 clusters to about 10 on the two-visit survival designs, and up to 40 for the mean on three-visit designs with three levels ([studies.md](studies.md), section 3). The means it withholds there cover .85 to .91 today, against .93 to .96 for the draws with no constant level.

**The study that stopped the first build.** `longitudinal-repeated-sdr` keeps its verdicts.

- The rule of 2.2a withholds the visit-3 mean in 3 of the 1,000 draws of `correction_necessity`, in place of the 16 of rev 5, and labels the others. It withholds no contrast there.
- Every row of the study reads `plugin_std_error` and `plugin_interval` through `reported_inference`, which gives the same numbers under a withheld status. One reader does not: the control `uncorrected` at `sdr_repeated_properties.py:731` copies the paired estimate's `.std_error`. It would raise on those 3 draws.
- The change is that one read: `standard_error=reported_inference(result[estimand])[0]`. It returns the committed number on every draw. The family gates on bias alone (`control_row`, docstring), so no gate reads it. No threshold, seed, cell or count changes, and nothing reruns.
- A test fits replicate 8 of that family (seed 608841307, whose visit-3 mean the rule withholds) and compares its rows with the committed ones. Without the new read it raises.
- The share rule was not chosen to spare this study: with it the old read still fails. Its two bounds are those that X343 ships.

`canonical_longitudinal_sdr.result_rows` reads `.ci` and `.std_error` directly, and gets the same change. The other direct readers meet no withheld interval in any registered draw ([studies.md](studies.md), section 4).

**Rules for the build.** The build confirms the counts of the studies that `studies.md` marks "refit" with the final code. A study whose rows move gets a row in `tests/canonical/recorded-before.md` and the note on its page. If a gated verdict changes, the build stops and reports.

## 6. Plots and assessment

No new estimator, engine, target or option, and no new status, so `KINDS` and the plot result matrix gain nothing. `constant_arm_cell_plugin` and `constant_node_plugin` have their plot and assessment behaviour already. What changes is which results reach it:

| operation | answer | shown by |
| --- | --- | --- |
| forest and effect plots, `summary()`, `to_frame()` | the estimate is drawn with no interval, as for a yes/no outcome | one cost case in `test_plotting_result_matrix.py` |
| mediation and ATMLE plots and summaries | the same, new for these results | one draw of each in that module |
| targeting-curve plot, table and `summary()` | points with no interval or band, and the reason in the table and the note | T20 |
| longitudinal curves and summaries with a supplement per level | unchanged: they read the supplement as on a static regimen | T14d, one plot |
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
- `conditional-effects.md`, the targeting-curve text; `sequential-baselines.md:110`; `parametric-gformula.md:204-211`; `hard-stop-review.md:130`; `validation-methods.md:4041`; `user-guide/capabilities.md`, the arm wording. `longitudinal-tmle.md:1597-1681`, the boundary-node supplement: levels, the shares of 2.2a and the label. "Rows of one outcome value": one sentence that names the level rule and says why a cost takes no share there.
- `roadmap.md` F41 and F31: any outcome, and the limits of section 1.
- `user-guide/inference.md` and `reading-output.md`: what to do when an arm costs nothing (2.3).
- The release note.

## 8. Order of work and dependencies

1. Start the branch from main.
2. Section 2.2a first: lines 12 to 15 with T14 to T15, then the refits that `studies.md` leaves to the build, and the floor replay. It comes first because it can stop the row.
3. Lines 1 to 7 with T1 to T9 and T16 to T19. Then lines 8 to 11 and 16 to 18.
4. Implementation review, then one independent review of the finished change before the PR merges.

X327 and X334 touch `_inference_status.py` and the longitudinal texts. First ready lands first. X382 (`constant_target`) and X349 (averages that X343's rule withholds although they cover) are neighbours: this row does not change what they own.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Should a user be able to declare that an arm's outcome is fixed by design, and get an interval? | Not in this row. The interval of the other arm's mean gives the answer today, and the text says how |
| 2. Should a registered study measure the supplement per level, so that its label can be `supported`? | Not in this row. Open a row for it if a user needs the label |
| 3. Should an earlier-node cell be read when its carried prediction is constant for a real reason? | No. The recursion cannot tell the two causes apart |
