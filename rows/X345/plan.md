# X345 plan: no interval for an estimate that reads an arm whose outcome never varies

Rev 1, 2026-12-25

Code is cited at cleverly-tmle `467d1647` (main). `X337:` marks a line on `6d0e6ed6` and `X336:` one on `2ad10a22`, because this row is built on both. `tmle` is `src/cleverly/estimators/tmle.py`. Numbers are in [probes/results.md](probes/results.md).

**In short.** When every row of an arm has the same outcome, the data show no spread for that arm, and the standard error leaves it out. For a yes/no outcome the library withholds such intervals. For a cost it shows them, some with the label `supported`, and they covered the truth in 0 of 190 draws. This row applies one rule to every outcome, and closes the routes that lack it. No estimate changes.

## 0. Sources read

| source | what it gives |
| --- | --- |
| `docs/roadmap.md` F41; `docs/technical-reference/inference.md`, "Small-sample scale" | the shipped rule for a yes/no outcome, and its reason. On the registered boundary law such intervals covered in none of 191 samples |
| `docs/architecture-invariants.md:296-327` | who sets each status, and the order of precedence |
| the [third X337 review](../X337/implementation-review-r3.md), T1 and t1 | the finding |

No paper was read. The plan makes no claim that needs one: section 2 is arithmetic on the plug-in variance.

## 1. Scope

**Ships**

1. The constant-arm check of the point-treatment estimators runs for every outcome, at any constant value, not only at an end of the range.
2. `att` and `atc` record the two arms whose outcomes they read, so the check reaches them.
3. A controlled direct effect reads the rows at its fixed level. Today an arm that is constant only there is missed, for a yes/no outcome too.
4. The same rule on the routes that build their own estimates: `AdaptiveIPTW`, mediation, the external-control ATMLE, and `assess_score`.
5. A longitudinal mean whose followers all have one observed outcome at the last node takes `constant_node_plugin` at any value. Today only 0 and 1 on the unit scale count, which are the ends of the range.
6. The label no longer hides an unsolved equation of an estimate that keeps its interval (section 2.4).

**Changes for a user.** The interval, p-value and standard error of such an estimate disappear, and `plugin_std_error` keeps the number. A fit that holds one reports no simultaneous band, as for a yes/no outcome today. The other arm's mean keeps its interval.

**Out of scope**

- An arm with one or two different values. Its interval is shown; X337 labels it experimental when the predictions sit near an end of the range.
- Pooled working models where one group of equal outcomes sets a coefficient: [X343](../X343/scope.md) for longitudinal models. F41 records the limit for point models.
- Structural nested means: [X327](../X327/plan.md).
- A longitudinal regimen that mixes levels at the last node, when only one level is constant (section 9, question 2).

**Refused.** Nothing new. X337 already refuses a mediation fit whose constant arm is at an end of the range, because its equation has no solution. That stays.

## 2. Theory

The estimand, identification, estimate and influence curve are unchanged. **Linear-remainder verdict: not affected.** No reduced regression is fitted.

### 2.1 The defect

The estimate's curve holds, for each arm $a$ it reads, the term $h_a(W)\,1\{A=a\}\{Y-\bar Q(a,W)\}$. Suppose that all $n_a$ outcomes of arm $a$ equal $c$. A regression fitted to them predicts $c$ or close to it, so the term is near 0 on every row. The variance estimate then holds nothing for the arm. Its true share is $E[h_a^2\operatorname{Var}(Y\mid A=a,W)]$, which the data cannot bound: a value with probability $p$ is missed with probability $(1-p)^{n_a}$, and for a cost its size is free. So no factor on the standard error repairs it. For a yes/no outcome the missed value is at least known.

The argument uses neither the range nor the value $c$. It holds for a control arm that costs 0, one that costs 5 in every row, and one at a declared bound.

### 2.2 The rule

An estimate takes `constant_arm_cell_plugin` when an arm that it reads shows one outcome value over the scored rows. A row is scored when its weight is positive, its outcome is observed, it lies in the estimate's stratum, and, for a direct effect, its intermediate has the fixed level.

An arm is **read** when its residual term has a nonzero weight in the curve:

| estimate | arms read |
| --- | --- |
| arm mean, `ate`, `par`, regimes, tilts, policies, projections | as today for a yes/no outcome |
| `att[a]`, `atc[a]` | $a$ and the reference, not the other arms |
| a mediation block $(a, a')$ | $a$ only: arm $a'$ enters through its mediator, not its outcome. A contrast takes the status of its blocks |
| an incremental mediation block | every arm with positive weight in its outcome term; the natural block, whose curve is $Y-\hat\psi$, reads none |
| ATMLE of the trial effect | both arms, over the trial rows. If the trial's rows vary, the arm varies |
| `assess_score` | both arms for every row it reports, and the constant cells of X336's rule |

The indirect effect in the probes reads arm 1 only, and its interval covered .935 with arm 0 constant. A rule that withheld the whole fit would lose it.

### 2.3 Alternatives rejected

| rule | why not |
| --- | --- |
| withhold only at an end of the range | a constant 5 has the same defect, and reads `supported` today |
| X337's few-event label alone | the interval is still shown with coverage 0 |
| drop the yes/no condition and nothing else (the review's second suggestion) | tried: `att` and `atc` stay shown, because on a cost they have no `bounds` and record no reads |
| withhold by the arm's share of the variance, as X327 does | the share is estimated from the arm that shows no spread. X327 can pool a working variance over the cells; a TMLE does not assume one |
| an interval from a bound on the missed values | F41: no source gives one for a TMLE, and a cost has no bound on the size |

**When the constant is a fact.** Sometimes an arm costs nothing by design. Then its mean is known, and the effect is the other arm's mean minus that constant. The fit still shows the interval of `ey1`, and shifting it by the constant gives the interval of the `ate`. The status text says so. For `att` the other arm's mean among the treated is a plain sample mean.

### 2.4 The label

`score_verdict_support` (`tmle:1436`, X337: `tmle:1455`) skips the score condition of the **whole fit** when one estimate has the constant-arm status. The reason was that a constant arm of a yes/no outcome leaves its own equation unsolved. With this row the skip would reach every cost with a constant arm, so an unsolved equation of the other arm would go unreported and `ey1` could read `supported`. The skip becomes narrow: an equation is left out only when every estimate that reads its column has the constant-arm status. A joint row of several columns is left out only when all its failing columns are. If the check cannot tell the columns apart, the condition applies, which errs toward `experimental`.

X337's exemption (`constant_arm_rows`, X337: `src/cleverly/estimators/_outcome_floor.py:133`) drops its few-event flag for a constant arm of a yes/no outcome. Its reason, that the status withholds every estimate that reads the arm, now holds for every outcome, so its yes/no condition goes. The same holds for `_separated_outside_constant_arms`.

## 2a. Four questions

The row is outside the early challenge trial, so there is no separate challenge.

1. **Can it work at all?** Yes. The prototype withholds the same estimates for a cost as main does for a yes/no outcome, on 17 routes.
2. **Which routes reach the code?** The table in section 4.
3. **Which input would break the rule?** (a) An arm with one row is constant by definition; withholding is right, since one row shows no spread. (b) An arm that is constant up to rounding, such as 0.1 + 0.2 beside 0.3. The rule compares exact values, as for a yes/no outcome, so it misses this. The docs say so. A tolerance would need a scale that a constant arm does not give. (c) A refit of a jackknife or a bootstrap that drops the only varying rows of an arm. It now counts as withheld, as for a yes/no outcome, and the replicate rules of X336 decide (T9).
4. **What ends the row?** A registered study with a gated interval that the rule would withhold in more than a negligible share of its replications. None is known (section 5).

## 3. Code

| # | file | change |
| --- | --- | --- |
| 1 | `tmle:11219` (X337: `tmle:11288`) | `checks_cells` is `cell_rows is not None`. The inherited range status reads `(0, 1)`, so it needs its own yes/no condition |
| 2 | `src/cleverly/targets/base.py:580`, `targets/builtin.py:1029` | a record `outcome_arms` beside `reads`, filled by `_conditional` with the arm and the reference. It is separate because `reads` means "a function of these means" to `_with_arm_components`, `CTMLE` and X337's `_unsolved_codes`, and `att` is not one. The check at `tmle:11255` reads `reads`, else `outcome_arms`, else every code |
| 3 | `tmle:11160-11303`, `_modifier_cells` | the scored rows come from `targeted_rows(data, intermediate_value)` (`estimators/direct_effect.py:365`). `constant_outcome_cells`, `_arms_read_by_code` and `_modifier_cells` get that one mask |
| 4 | `src/cleverly/inference/influence.py:1787` | compare with the first value in place of `numpy.unique` (.011 s against .045 s at a million rows) |
| 5 | `tmle:12079` | pass a pattern limit for `msm` too: more patterns than terms already means the empty answer, when every pattern has a cell of positive weight. Without it a cost with a continuous modifier pays .57 s per million rows |
| 6 | `tmle:1436`, `src/cleverly/_support.py` `score_reason` | section 2.4 |
| 7 | X337: `_outcome_floor.py:133-162`, `tmle:1526-1555` | drop the yes/no condition, and correct the two docstrings |
| 8 | `src/cleverly/estimators/iptw.py:2035-2080` | `_targets` applies the check through `bounded_status`, with the arms of each owner from `_arms_read_by_code`, per stratum. An estimated mechanism already withholds, so this matters for a declared one |
| 9 | `src/cleverly/estimators/mediation.py:1353`, `:1402` | each block gets the status by the table in 2.2. `smooth_contrast` and `ratio_contrast` carry it to the effects |
| 10 | `src/cleverly/estimators/atmle_result.py:1165` | the status in place of `WORKING_MODEL_STATUS`, over the trial rows. The replays and derived estimates that build a second estimate from the fit take the same |
| 11 | X336: `src/cleverly/effect_curves.py:2909-2925` | `constant_arm` and `calibration` drop `_binary`, and `_cells` passes `binary=True`, which means "one value counts as constant". X336's bound for the risk rows already has a scale for an unbounded outcome |
| 12 | `src/cleverly/longitudinal/sequential.py:5093` | `constant_nodes` also reports the last node when `trained_on` rows of an end-of-study fit show one outcome value. `constant_target` keeps its meaning, because it decides which node fits no learner and a change there would move estimates |
| 13 | `longitudinal/baselines.py:671`, `longitudinal/gformula.py:2606` | the same condition for the IPW and g-formula baselines, through one helper beside `constant_nodes` |
| 14 | `src/cleverly/_inference_status.py:2050`, `:1838`, `:1108` | the texts: any outcome, a cost as the example, the advice of 2.3 |

An earlier node of a longitudinal fit is not read for interior constants. There the target is a prediction carried back, and a regression on an intercept makes it constant with no defect (`sequential.py:5255`, docstring).

`BOUNDARY_NODE_OUT_OF_REACH` sends a continuous outcome to the status and not to the binomial supplement, so line 12 never reaches the supplement. `boundary_cells` (`sequential.py:5128`) still sees only 0 and 1.

No new estimator, engine, option or status.

## 4. Tests

New module `tests/unit/test_constant_arm_any_outcome.py`. A helper draws a frame whose arm 0 is constant. Each test runs the constant at an end of the range and inside it, unless the row says otherwise.

| test | asserts | mutation that must fail it |
| --- | --- | --- |
| T1 | `att` and `atc`, alone, together and beside `ate`: withheld, and so are `ate` and `ey0`; `ey1` is shown. The estimates and `plugin_std_error` equal those of the fit with the check off | restore the yes/no condition; drop `outcome_arms` |
| T2 | near miss: one row of arm 0 differs by 1e-9 of the range. No estimate takes the status | a tolerance |
| T3 | three arms with arm 2 constant: `att[1]` and `atc[1]` are shown, `att[2]` and `atc[2]` withheld, on a cost and on a yes/no outcome | read every code when `reads` is absent |
| T4 | the constant arm is the treated one | check only the reference |
| T5 | a direct effect whose arm is constant only at the fixed level is withheld at that level and shown at the other; yes/no and cost. An arm constant only at the other level changes nothing | pass `data.observed`; ignore the level |
| T6 | rows of weight 0 and rows with a missing outcome do not make an arm vary | drop either from the mask |
| T7 | strata: only the stratum with the constant arm is withheld. Fold-evaluated and repeated fits agree with the pooled one | drop `_carry_cell_status` |
| T8 | regimes, tilts, discrete policies, natural course, `msm` and projections: the arms read are those of the yes/no case. The same design is fitted with a yes/no outcome and with a cost, and the set of withheld names is equal | give the cost its own route |
| T9 | clusters, linearized replicates, cluster jackknife and replicate refit: withheld. A refit that alone has a constant arm counts as failed, and the report names it | let the refit through |
| T10 | `AdaptiveIPTW` with a declared mechanism, per arm and per regime | drop line 8 |
| T11 | mediation, constant inside the range: blocks and effects by 2.2, for natural, interventional and incremental effects. The indirect effect that reads the other arm is shown | withhold every block; read $a'$ in place of $a$ |
| T12 | ATMLE: constant over the trial rows with varying external rows is withheld; varying trial rows with constant external rows are shown | read all rows |
| T13 | `assess_score` with a constant arm on a cost: every row withheld. A constant cell of a two-valued score withholds the coefficient that reads it | restore `_binary` |
| T14 | `LTMLE`, `SDR`, `IPSI`, a Riesz regimen fit, and the IPW and g-formula baselines: the regimen with one outcome value and its contrasts are withheld, and the other regimen is shown | restore the 0 and 1 condition |
| T15 | an earlier node with an intercept-only regression, whose carried target is constant inside the range: no status | read every node |
| T16 | label: with a constant arm, a stubbed score check that fails on the other arm's column reads `experimental` and names it. One that fails on the constant arm's column alone leaves `ey1` its row. Both for a yes/no outcome and a cost | the whole-fit skip; no skip |
| T17 | X337's few-event flag ignores the constant arm on a cost, and still fires for the other arm | restore either condition |
| T18 | `marginal_bounds`, the omitted-variable bound, simulated confounding, `contrast()` and the simultaneous band refuse or withhold with the status, for `att` on a cost. A saved and loaded result keeps it | |
| T19 | the pattern limit of line 5 gives the same codes as no limit, on random designs with zero-weight cells | set the limit one too low |

X337's `test_an_effect_among_the_treated_beside_a_free_arm_reads_experimental` pins the interval that this row withholds. It becomes a case of T1.

| route | answer |
| --- | --- |
| folds, in sample, repeats, fold evaluation, strata | T1, T7 |
| clusters, weights, replicates, refits | T6, T9 |
| contrasts, bands, stored copies, sensitivity replays | T18 |
| one-step targeting, linear fluctuation, weighted targeting, C-TMLE, DR-TMLE, point Riesz fit, two-phase and case-control fits | one shared check in `_estimates_for`; one parametrized case each in T1 |
| empty arm | unchanged: an arm with no scored row is a positivity failure |
| unconverged fits | T16 |
| continuous dose, vector treatment, dose curve | untouched: no arms |

## 5. Studies

**No new study.** The rule shows nothing that was hidden, so there is no new interval to calibrate. What it claims is checked exactly by T1 to T15.

**No registered study moves.** The rule can touch a gated interval only when an arm of a non-binary outcome is constant on the scored rows.

- Laws whose outcome has a density: only an arm of one row is constant.
- `small-sample-wald` and `asymmetric-wald`, law H2, a cost with a point mass at 0: the exact probability is at most 4.4e-16 a replication. `small-sample-wald` also counts such a draw as withheld already (`tests/studies/small_sample_wald.py:252`).
- Discrete laws of a non-binary outcome, longitudinal last nodes, mediation, ATMLE and `AdaptiveIPTW`: the implementation lists each registered study with such an outcome in `rows/X345/studies.md`, with the exact probability of a constant arm or, where the law gives none, a count over the committed seeds. The implementation review checks the list. A study with a count above 0 is read again by its own rule before the PR. Nothing reruns unless a gated verdict changes.

Budget: under 1 CPU-hour, for the counts.

## 6. Plots and assessment

No new estimator, engine, target or option, and no new status, so `KINDS` and the plot result matrix gain nothing. `constant_arm_cell_plugin` and `constant_node_plugin` have their plot and assessment behaviour already. What changes is which results reach it:

| operation | answer |
| --- | --- |
| forest and effect plots, `summary()`, `to_frame()` | supported: the estimate is drawn with no interval, as for a yes/no outcome. One case with a cost in `test_plotting_result_matrix.py` |
| mediation and ATMLE plots and summaries | new for these results: one draw of each with a withheld estimate, in the same module |
| `simultaneous_bands()`, omitted-variable and marginal bounds, simulated confounding, E-value | refused with the status's reason: T18 |
| nuisance diagnostics, balance, overlap | unchanged: they read no interval |

## 7. Docs

- `technical-reference/inference.md`: "Small-sample scale", the paragraphs on the check, and the status table rows for `constant_arm_cell_plugin` and `constant_node_plugin`.
- `architecture-invariants.md:296-327`.
- `technical-reference/point-treatment-tmle.md:1133` and X337's text on the exemption; `scope-and-refusals.md:158`; the mediation, ATMLE, adaptive IPTW, conditional effects and longitudinal pages, one sentence each.
- `roadmap.md` F41 and F31: any outcome, and the limits of section 1.
- `user-guide/inference.md` and `reading-output.md`: what to do when an arm costs nothing (2.3).
- The release note.

## 8. Order of work and dependencies

1. X336 and X337 are not merged. Start the branch from main after both land. If the row must start sooner, merge both branches locally and take main again before the review.
2. Lines 1 to 7 with T1 to T9 and T16 to T19. Then lines 8 to 11, then 12 and 13.
3. The list of section 5.
4. Implementation review, then one independent review of the finished change before the PR merges.

X327 and X343 touch `_inference_status.py` and the longitudinal texts. First ready lands first. X343 should read section 2.2 before it plans, because it extends the same idea to pooled cells.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Should a user be able to declare that an arm's outcome is fixed by design, and get an interval? | Not in this row. The interval of the other arm's mean gives the answer today, and the text says how |
| 2. A stochastic or modified-treatment regimen reads several levels at the last node. If one level is constant and the others vary, the status misses it. A point tilt catches it | Leave it out here. It is the same for a yes/no outcome today, where the boundary supplement would have to be built per level. Open a row for it when this one closes, with a probe first |
| 3. Should an earlier-node cell be read when its carried prediction is constant for a real reason? | No. The recursion cannot tell the two causes apart |
