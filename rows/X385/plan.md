# X385 plan: no interval for a mean when a treatment level it reads shows one outcome value

The [contrast revision](#revision-of-2026-12-31-contrasts), as amended for [ratios and event curves](#revision-of-2027-01-01-ratios-and-event-curves), governs all contrast references, including T1–T11, the reader checks and the historical cost comparisons below.

Rev 5 amendment, 2026-12-30. Section 5 pairs fits on one main and recomputes whole gates only if they could turn ([check](probes/rev5/results.md#replay-check)). Rev 5, 2026-12-30. [Rev 4 review and amendments](rev5-answers.md) on recoding, X353, the four minors and costs. Rev 4, 2026-12-30. Rev 3 amended only for working-model coefficients and few-cluster floors. [Closing findings and answers](rev4-answers.md).

Code is cited at cleverly-tmle `3447345d` (main). `tmle` is `src/cleverly/estimators/tmle.py`, and `lest` and `lseq` are `estimator.py` and `sequential.py` in `src/cleverly/longitudinal/`. The build starts from main once [X345](https://github.com/esbraun/cleverly-beta-plans/blob/8fef39ef9ea0cf538f874fcb1f5d1d7edc37ac8a/rows/X345/plan.md) and [X353](https://github.com/esbraun/cleverly-beta-plans/blob/535cbc30af97c2fabe345033048e6db906466414/rows/X353/plan.md) have merged, and "X345 line 12" means the table in section 3 of that plan. Numbers are in [probes/rev3/results.md](probes/rev3/results.md), [probes/rev2/results.md](probes/rev2/results.md) and, for the parts that did not change, [probes/rev1/results.md](probes/rev1/results.md). The [first](independent-plan-review.md) and [second](independent-plan-review-repeat.md) challenge and the answers to [each](independent-plan-review-check.md) [of them](independent-plan-review-repeat-check.md) are beside this file.

**In short.** A treatment rule can treat some people and not others. When all the treated people that such a rule reads have the same outcome, the standard error leaves their part out, and the interval is still shown. For a cost it covered the truth in 0 of 930, 0 of 1,023 and 0 of 4,022 simulated draws. This row withholds every such mean. A binary difference can keep its own X334 interval. Direct ratios have a separate evidence requirement under the same decision. Its price is high for yes/no outcomes: most of the intervals that it withholds there would have covered. [X387](../X387/scope.md) owns the means only.

## 0. Sources read

| source | what it gives |
| --- | --- |
| [scope.md](scope.md), with the ten points that the challenge settled | what a rule here must do |
| [X345 plan rev 8](https://github.com/esbraun/cleverly-beta-plans/blob/8fef39ef9ea0cf538f874fcb1f5d1d7edc37ac8a/rows/X345/plan.md), sections 2.1 to 2.2a, and its [first](https://github.com/esbraun/cleverly-beta-plans/blob/8fef39ef9ea0cf538f874fcb1f5d1d7edc37ac8a/rows/X345/independent-plan-review.md) and [second](https://github.com/esbraun/cleverly-beta-plans/blob/8fef39ef9ea0cf538f874fcb1f5d1d7edc37ac8a/rows/X345/independent-plan-review-repeat.md) reviews | the defect, the tolerance, the rows that count, the rule for a whole node, and the scripts of the failing laws |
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
2. Except for direct binary pairs admitted below, a contrast that reads such a mean takes the status, and so does a coefficient of a working model (`msm=` in `LTMLE`, `SDR` and `IPSI`) that reads a constant level among **its own** rows.
3. The same rule for one visit: the mean of a rule, stochastic regime, tilt, policy or learned rule in `TMLE`, and of a known rule or stochastic regime with declared probabilities in `AdaptiveIPTW`, takes `constant_arm_cell_plugin` when the rows of an arm **that it reads** hold one value. X345 checks the whole arm only. A rule whose own treated rows all cost 0 is shown today, and covered in 0 of 95 draws. `AdaptiveIPTW` accepts no other kind, and with an estimated mechanism or a missing outcome it shows no interval already (`iptw.py:24-46`, `:381-386`).
4. The texts say which visit, level and regimen caused it, and what to do.

**Changes for a user.** The interval, p-value and standard error of such an estimate disappear, and `plugin_std_error` stays under `constant_node_plugin`. No point estimate, standard error or interval changes on an estimate that keeps its interval. Its label can change. Below 40 clusters the few-cluster label can now apply to rules, stochastic plans and coefficients of categorical working models (section 5).

**The price before X334.** Size and weights bound the variance a yes/no level can hide. No validated rule yet separates levels hiding much from those hiding little, so intervals that cover are withheld too. Historical coverage used the earlier interval (`ci`: a logit interval for a yes/no mean, limits combined from both means for its contrast), on the draws with a constant level:

| who loses an interval | how often a draw has such a level | mean covers | contrast covers |
| --- | --- | --- | --- |
| yes/no, a tenth treated by the rule, risk .05 there and .2 elsewhere, n = 400 | .45 | .966 | .961 |
| yes/no, 2% treated, risk .1 and .2, n = 1,000 | .47 | .971 | .984 |
| yes/no, 2% treated, risk .005 and .4, n = 1,000 | .96 | .947 | .962 |
| yes/no, half treated, risk .03 and .2, n = 400 | .08 | .934 | .925 |
| events over 12 visits, a tenth treated, hazard .03, n = 1,000 | .23 to .45 by horizon | .90 to 1.00 | .86 to 1.00 |
| a normal outcome with one row in the level | .20 | .936 | |

On a grid the losses add up: with 900 people, six visits, hazard .04 and a rule that treats 5%, 61 of 130 final risks lose the interval, and the restricted mean loses 121 of 130, of which at least 114 covered.

**Where a yes/no interval fails.** When a small group that carries much weight has a high risk: with four treated followers of risk .5 it covers .664 and .619 in the two laws of X345's challenge. X387 should take up validation of a variance bound for returning yes/no intervals, starting with event-curve means.

**Out of scope**

- An earlier visit of an event curve at which nobody, or nobody in a level, had the event, when later visits have events. The iterated-mean fit does not see it even for a static regimen: its standard error was .007 where the hazard fit gives .012, though the interval covered .997 in that law. [X386](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X386/scope.md) owns it.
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
- A contrast or later function inherits either loss unless the direct binary pair passes the applicable revision below. Resolve the pair before inheriting a level hit.
- With `isotonic=True` a value that the projection pools reads each horizon of its block. It takes the status when a horizon of the block has a constant level. The band reads the values before the projection, each by its own horizon, and leaves out a member whose displayed value is withheld. The block is kept from the projection itself (`lest:5084-5096`), with a middle member that did not move, since the list of moves leaves such a member out.
- For each working-model coefficient, keep the preceding rules for outcomes, visits, the observed course and whole nodes. Test levels within each regimen, horizon and cause on its scored rows with **nonzero loading**, first together, then separately in each block below. Any hit withholds that coefficient. Empty intersections never count. Both tests restrict to the coefficient's rows, including inside a block with several terms. Use the outcome tolerance on the scored rows of each test.
- A block is a group whose fitted predictors the equation can vary independently of all other groups. A group can have one fitted value, a line or several terms of its own. The check splits separate lines for V = 0 and V = 1 even beside another regimen or visit with a smooth curve. It does not cut a single line into its individual points.

**Compute the blocks before selecting followers.** Follow [fparts](evidence-review/rev4/h.py) in binary64.

1. For each cause stack X in projection order across people and cells. Exclude zero observation weight w, zero projection weight h and all-zero vectors. Keep repetitions. Divide each live column by its maximum absolute value to get A. Take as B the first p pivot rows of A from SciPy pivoted QR of Aᵀ (p terms). Form H = B⁻¹ and C = A H before thresholding either. No weight magnitude or link slope enters this partition.
2. Set τ = max(10⁻⁹, 100 ε κ₂(A)), with ε the spacing at 1. In C and H separately set entries of absolute value ≤ τ times their own row's largest absolute entry to zero. Join basis positions occurring together in a row of C and take transitive closure. Assign the row to that component. Coefficient j reads a component if row j of H has a remaining entry there.
3. In each component take K from C on its rows and basis positions, and U from H on those positions (columns). For one direction use L = K Uᵀ without weights. For several use d, the inverse-link slope at the fitted predictor (`msm.py:2305-2313`). Set m = w h d rowwise. Take R from QR of K with rows multiplied by √(m/max m) within this component. Solve (RᵀR) Z = Uᵀ and use L = K Z. In either case row i loads on j precisely when |Lᵢⱼ| > τ max(10⁻³⁰⁰, maxᵣ |Lᵣⱼ|), with r confined to that component. Apply both tests above to those loaded rows.
4. Keep existing collinearity refusals. Withhold as unresolved only for a failed solve (including inability to form a finite basis, coordinates or solution) or a nonfinite or nonpositive d in a multidirection component. A failed basis affects the projection. A failed component affects only coefficients reading it. Use `constant_node_plugin` with “Could not determine which rows this coefficient reads.” Record no invented level.

For the intended design in exact arithmetic let β denote the coefficients after scaling. Then θ = Bβ gives predictors Cθ. Multiplying the score by B⁻ᵀ separates the components. In any direct sum the basis rows of each piece span it, so no join crosses such a split. This gives the finest independent groups ([derivation only](probes/rev4/rules.md)). Scaling changes coefficient units without moving zeros. Stored products can break exact identities. Near τ a discarded real loading can leave an interval shown, and dropping a real connection can split a group and wrongly withhold. A rounding residual above τ can instead add a read or join groups and hide a flat level. Use the computed comparisons, with no promise of invariance at the boundary.

**Why a coefficient has rows of its own.** With columns 1−V and V, the second coefficient is the rule mean among people with V = 1. In 86 of 240 draws their treated followers had one cost while the other group varied. All 86 intervals were shown and none covered. With an intercept and slope the slope loads on both groups and missed in 44 of 44 such draws. Splitting by block catches both forms. A separate line in each group (1, V, Z, V·Z) also failed in 29 of 40 draws, with 0 covering. Removing one distinct row at a time catches none. The block test catches all 29.

**Why the earlier visits.** A rule may treat by a covariate at visit 1 and treat everybody at visit 2. The last visit then has one level, which varies. The people treated at visit 1 can still hold one value. In such a law the interval was shown and covered in 0 of 91 draws. Reading the last visit alone flags none of them.

**Only the full sample decides.** A refit that a cluster jackknife or replicate weights make reads the rule for a whole node or arm and not this one, in the longitudinal and in the point engine. Such a refit gives a valid estimate, and a level that is constant only without one cluster is exactly what the jackknife measures. Without this, one constant level in one refit would withhold the estimate as `jackknife_refit_plugin`: the reviewer's one-visit case loses its interval to one refit of 750 rows, and with the check off there it keeps the standard error of today with no failed refit. A refit with an empty arm or a failed regression still counts as failed. The bootstrap reads no status already.

### 2.3 Alternatives rejected

| rule | why not |
| --- | --- |
| Rev 6 of X345: a share with a borrowed variance, a supplement for each level, an exception for one or two units | the challenge: coverage .62 and .66 below both bounds, 0 of 4,022 through the exception, 0 of 1,285 for a contrast per 100 |
| A share with the largest variance that a yes/no outcome can have, 1/4 in place of the borrowed one | A share of .05 shortens the standard error by at most 2.5%. It gives means back when the rule treats few: 1,119 of 1,156 in the law with 2% treated and risk .005, where they cover .948. It gives back no contrast in any law and none of the 306 estimates of four registered streams. It needs the coefficient of each route and a record that every later contrast carries. X387 takes up the means |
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

**Three attacks on rev 4** ([models](probes/rev4/attack-models.out), [floors](probes/rev4/attack-floors.out)).

1. Opposite smooth predictors for always and never, zero for the rule. Testing the entire block wrongly removes 60/60 slope intervals, 56 covering. Its loaded rows keep all 60 and flag the intercept 60 times.
2. The five-term projection at 15 clusters gives 0.5647598 both ways. A measured identity floor of 6 and a final rule mean at 40 disagree until the final maximum gives both 40.
3. One dropped pair at six clusters moves the pilot ratio from .700252 to .699. With no property change, the decision at 39 moves from pass at 1,000 to fail at 5,000. A floor of 7 must reach 40.

The [rev 4 table](probes/rev4/results.md) had agreement on 1,560 draws, but exact ratios missed 21/21 flat differences after centring V at .3. The [revised test](probes/rev5/results.md) catches all 21 under each of six codes. On the original 26 cases it changes only the 32 flat `small` intercepts, keeping 31 hits and one miss. The revised test retains 420/420 smooth controls. It flags 33/60 one-person and 35/60 four-person site coefficients. The former have no interval today. The latter lose five, all covering.


**The ten points of the scope**

| point | answer |
| --- | --- |
| 1 borrowed variance, 4 order of the supplement, 5 the bound of the supplement | no share and no supplement for a level. The text of the shipped one is corrected (2.4) |
| 2 one or two units | no exception. The price is in section 1 |
| 3 later contrasts | apply the revision to a direct difference, otherwise pass the status. A contrast per 100 is withheld in the prototype. T5 |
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
| 3 | `_parameter_status` (`lest:7116`) | X345 line 12a passes it a status for a whole node. The levels join there, for every outcome and also for a hazard fit. The supplement of an in-reach fit stays where all scored rows of the horizon hold one value, and only there. A fit with `at_risk_levels` (separable effects) is not read by level. The block of an isotonic value is passed as the fits it reads, also in the replay (`lest:15754`). Carry all causes through design inference. Resolve the pair before publishing or deriving from it |
| 4 | `lest:7471,7558-7560,7607-7627`, X345 `9318aa3d` at `lest:7584-7586,7642-7643` | Keep X345's whole-node stamp. Beside `_model_scope.py:110-131` add a private helper returning block ids and row support per term from 2.2, once per solved cause. Pass the pooled and per-block masks as `support=` to `constant_levels` inside the term loop and combine by `precedent_status`. Keep existing `cells_read` for its existing tasks. Use first-order support even with leverage correction, for both recursions, SDR and IPSI. Include the term and block in diagnostics |
| 4a | `_longitudinal_floors.py:38-55`, `_inference_status.py:445-466,789-805` | section 5, keyed maxima in two passes. Assert the final table in `tests/unit/test_few_cluster_longitudinal_committed_record.py:243-255,272-310` |
| 5 | `longitudinal/baselines.py:666` | nothing of its own beside line 1a. T3 checks both baselines. On their event curves the outcome is the horizon's event, grouped by each categorical visit up to that horizon |
| 6 | the refitters of `_replicate_refit` (`lest:8150`) and of the cluster jackknife, and the two of the point engine (`tmle:6265-6279`, `tmle:6354`) | a private flag on the refitter copy turns the levels off, beside `simultaneous = False` |
| 7 | `tmle:12755` `_arms_read_by_code`, and its caller (`:11840`) | for a regime, learned rule, tilt or policy the check reads the arm's rows with a nonzero density or ratio for that code, not the whole arm. The exemption of a policy reads the function of line 2 in place of the moved scored rows. An arm mean and a model coefficient keep X345's answer. A fold-evaluated call takes the status of the whole sample, as today. `AdaptiveIPTW` (X345 line 8) calls the same function. Its strata pass their rows |
| 8 | `_inference_status.py`: `constant_node_plugin` and `constant_arm_cell_plugin`, and `BOUNDARY_NODE_OUT_OF_REACH` | the texts and one new key for a level. Explain which variance remains unmeasured and when X334 applies |
| 9 | `_warn_parameter_statuses` (`lest:7325`) and `constant_node_parameters` | the warning names regimen, visit, level, value and units, up to the ten names it lists today, and the warning of a point fit names the arm and the value. Advice: when the value is fixed by design, take it as known; else use a regimen or a longer horizon whose levels vary. It promises no interval |
| 10 | `inference/node_variance.py`, docstrings | section 2.4 |

No new estimator, option or status.

**Not touched:** `constant_nodes`, `constant_target`, `_separated`, `boundary_loadings`, the estimates, every variance.

## 4. Tests

New module `tests/unit/test_constant_level.py`. One helper draws a panel with a chosen constant level.

| test | asserts | mutation that must fail it |
| --- | --- | --- |
| T1 | one visit, a varying node, a rule, a cost constant at 0 and at 5, and a yes/no outcome at 0 and at 1: the mean and any ineligible contrast are withheld, an eligible difference equals the off result, "never" is shown, and every estimate and `plugin_std_error` equals that of the fit with the check off, bit for bit. This is asserted on an ordinary fit, whose variance does not depend on the status | read the whole node only; the yes/no condition |
| T2 | the rows: a differing row of weight 0, with a missing outcome or outside the rule does not make the level vary. One differing scored row does. A level with one row is constant. Two levels constant at different values are withheld. `.1 + .2` beside `.3` is one value, also beside a huge value on a row that is not scored | each part of the mask, each with a differing row that only this part removes; an exception for one unit; an exact comparison; the scale of all rows |
| T3 | routes, by the table below, `IPSI` with its own residual weight among them, each with its withheld names written in the test. The stacked regression on the reviewer's design: withheld when only the treated with W = 1 are constant, shown when one of them varies, and the multiplier of the treated with W = 0 counts as zero after the fit weights. `SurvivalDRTMLE` and `SurvivalCTMLE` admit static arms only, so they are controls: a constant arm keeps today's answer, and a forced override of the status must fail the test. Separable effects: no relapse at the horizon in the arm that gives the other cause leaves the interval, estimate and standard error as they are, and none in the arm that gives relapse withholds it | skip the route; the clever covariate in the stacked fit; the union of the two arms |
| T4 | visits: the law of 2.2 (rule at visit 1, everybody at visit 2) is withheld. A repeated outcome loses only the horizon at which the level is constant. A design with one treatment is read at that visit at every horizon. A plan with one fixed and one natural visit is withheld for a constant level at the natural one, in both orders. An event curve is read at the horizon's event of the estimate's cause, for both survival models and both baselines: with the same people at risk, swapping the two causes at the horizon moves the status to the other cause, and an event at an earlier visit does not make the level vary | the last visit only; the changed visits only; the wrong horizon; all causes in place of one |
| T5 | later functions: `contrast()` times 100, ineligible `ratio()`, `rmst()` over a flagged horizon, `incidence_total()`, the restricted contrasts, the isotonic value whose block holds a flagged horizon, the band beside members that stay, and a flagged result that was saved and loaded are withheld or leave the estimate out. `rmst()` up to the flagged horizon reads the risks before it and is shown, and one horizon further it is withheld | replace the inherited status by `influence_curve` |
| T6 | separate fits: a replicate design, linearized and refitted, clusters, the cluster jackknife, three repeats, five folds, and `_refit_bound` at other bounds keep the status. A panel whose level is constant only without one cluster keeps its jackknife and its refit interval, in `LTMLE` and in `TMLE`, with an empty list of failed refits, while a refit whose whole arm is constant is still listed. The bootstrap has no failed draw. A full sample with a constant level under a refitted design falls back to the linearized variance, as a withheld status does today, and the test asserts that number | stamp before the survey step only; let the refits read the levels |
| T7 | what reads no level: a tilt of 1, a plan that leaves visit 1 alone and has at visit 2 a joint policy whose category stays and whose dose moves by 0, and a policy that returns the received treatment, in `TMLE` and in `LTMLE` alike, and a continuous dose. What does read levels: a tilt of 2, the same plan with a dose moved by .1, a policy that moves only people without an outcome, a policy that moves only a level that no row at that history shows, and a stochastic regime whose declared density equals the fitted one | the declaration alone; the moved scored rows alone |
| T8 | separation stays apart: a fold-average fit with real separation inside one fold and a constant level in the panel keeps both records. The test reads the separation record and the level record each on its own, not the one status that wins. A yes/no fit whose level is constant and whose node has a root is not separated | let `constant_nodes` return the visit of a level |
| T9a | First assert shown with the check off. For LTMLE, SDR and IPSI with a flat high level, withhold only high for 1−V,V and only slope for 1,V. Vary one high treated cost and retain both. Keep a second regimen's separate coefficient | whole node alone misses high, loading alone misses slope, stamping all loses low, sharing masks loses the second regimen, ignoring variation fails the changed cost |
| T9b | [fresh.py](probes/rev4/fresh.py) 3854101 flat and 3854100 varying. In every case here assert live blocks, base shown both times and difference lost only when flat. Use three, units, masses, ghosts (zero projection then zero observation weight) | a pooled test alone misses three, units and masses, including either dead mass joins ghosts |
| T9b | Same seeds for regimens, visits, crossed, loglines, sdr and tilt. Repeat the [closing cases](probes/close-check/blocks.py) with mixed 1,V,(1−V)Z at Z and 1,000 Z, and separate 1,V,Z,V·Z with and without V·Z² on a flat high group | pooling regimens or visits misses the corresponding split, global saturation misses mixed, deleting one distinct row misses separate lines, skipping nonlinear links, SDR or IPSI misses its positive |
| T9b | [centred.py](evidence-review/rev4/centred.py) 938500–938539, 1,u,Z,uZ. For u = V, V+1, V−.3, V−mean(V), standardised V and .1V require two blocks matching V, 21 flat differences withheld and 19 varying retained per code. Compare the two fixed coefficients in [challenge.py](probes/rev5/challenge.py) across all 24 transformations on both twins | pooled test alone misses both integer codes, exact partition catches only 0,3,3,0 of 21 for the latter four respectively, marking every coefficient loses the unchanged low intercept |
| T9c | Survival and competing risks 3855100 and 3855101, first cause, both recursions with a separate early line, then separate final lines on hazard. Only the first draw loses the high difference. Keep the base and compare scored sets with followers at risk. Repeat both hazard fixtures of repeat.py, one coefficient per visit and group on the saturated one. Only the high final group loses its interval when the other three vary | pooling causes or counting earlier events changes scored sets, omitting hazard misses its positives, sharing across horizons loses the early coefficient |
| T9c | Keep the Z interval and one block on each of the seven smooth controls at 3854100 | splitting every distinct row creates singleton levels |
| T9d | 1,.7V with high mass 10⁸ and low mass 1 (38500). High loading absent for intercept and present for slope. Assert identical input A to pivot selection and tolerance calculation with unit or extreme positive weights in the weighted twins. On the bridge in challenge.py assert split at .99τ and joined at 1.01τ both unscaled and after multiplying its second column by 10⁶, then append the independent pair (1,1),(1,1.00001) on new columns and recompute τ | reading every group loses the low term, weighted partition changes A, skipping scaling or using absolute cutoffs changes the bridge, fixed 10⁻⁹ joins below the elevated τ |
| T9d | Duplicate columns still refuse. Force a failed block solve and separately zero and nonfinite slopes in a two-direction block. Assert the unresolved message only on affected terms. Repeat bad slopes in one direction with known support | silently clearing failures, reporting a fictitious level or requiring one-direction curvature |
| T9e | Equal weights at (1,x), x = −1,0,1, β = (.75,.5). Middle slope support absent for identity, present for log and logit. In [attack_models.py](probes/rev4/attack_models.py) 3856100 keep the smooth slope, withhold the intercept | least squares for every link misses both middle reads, testing a whole block loses the smooth slope |
| T9e | 1,V,x,V·x with x = −1,0,1 in each V group, identity, equal positive weights and scored treated costs (0,10,0) and (1,2,3). Only the first group's endpoints flag the slope difference on the helper | either pooled loadings alone or entire blocks without loading restriction miss the flat pair |
| T9f | In `tests/unit/test_few_cluster_point_estimands_record.py` check the measured maxima separately, then apply exactly the nine defaults marked "floor not verified for this version" in section 5. Pin the resulting table in `tests/unit/test_estimand_floor_snapshot.py` | missing or extra raise, changed measurement or static floor |
| T9f | [attack_floors.py](probes/rev4/attack_floors.py) for both floor inputs of 2a. Assert equal labels after the raise, vary duplicate raise order and exercise the special all-link maximum. Check the low-count pilot pair | raw maximum, last write wins, identity-only inheritance on the special design, property-only or truncated pilot |
| T9f | Inject an unmeasured shared 40 above a lower complete route and check restoration down to the old floor, including identity recomputation. Separately require 40 on an incomplete route and inheritance of a higher measured static floor on a complete one | filtering on current floors or retaining the screen raise prevents restoration, accepting partial data lowers the incomplete 40, losing the static raise understates identity |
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

**No new registered study.** The row makes no new claim about an interval. It retains a screened subset of the existing X334 intervals. See the revision for the checks and changed registered row.

**Before any library code** freeze one main containing both X345 and X353 for the status-only replay. Record its commit, dependencies, reader versions and seeds. [Same draws can give different fits](probes/rev5/results.md#replay-check) across library versions. The masks of 2.2 are evaluated from outside, as in the prototype, and nothing in the library changes. Make the list now from the declarations at `3447345d`, including shared plans. After both merges compare the study modules and readers before fitting.

1. **Which studies.** The build starts from all 248 registrations, with those that keep only summaries and those that read bands, and keeps every one that reports a mean of section 1 or a function of one. The table in [studies.md](studies.md), section 2 names those with a constant level at the last visit. Not counted there, and to be found first: hazard fits, natural visits and visits before the last, tilts, policies and learned rules, working models, and one-visit rules.

Trace all direct, indirect and uncertain inputs, including reader exceptions, shared denominators, selection and stopping. Record why any gate is independent. Apply these five steps.

1. *Leave out* the three floor studies. Default 40 decides their entries. Entries not reachable by the rule are unaffected.
2. *Class A, fixed values.* Every gate input is a longitudinal estimate read through `reported_inference` or a reader that will be switched to it, with no use of status, availability, bands, or design inference. Fit flagged draws twice and require equal rows unless the [withheld-draw ruling](evidence-review/withheld-draws/README.md) applies. A qualifying refusal outside a band family requires a successful off fit on identical sample seeds. Read the affected gate as class B. For fixed windows apply rule 6 of that ruling.
3. *Class B, all others*, including every one-visit rule mean, band, replicate or jackknife design, and any input whose class is uncertain. For a known rule, evaluate the data mask on **all** registered draws, without fits. No flag means no effect. Where the flag needs a fit (learned rules,
   tuned policies, tilts, working-model loadings), fit the first 400 registered draws of the cell.
4. *Worst case first.* Apply the [sampled-gate rule](evidence-review/sampled-gates/README.md) to the committed class B rows. Use the known flags where available. Otherwise take k as the one-sided 99% upper share times the draw count, rounded up. Count k misses, hits first, keeping estimates and SEs. Then omit each clause's own worst k and reread with the original study settings. Both readings must pass. Keep a committed red gate red and report both readings, including any reversal.
   For every eligible open gate extend step 3 automatically. Fit the remaining registered draws of each shared stream once with the rule off, cheapest first. Reread the committed rows with exactly the flagged draws as misses and omitted. Stop for review on a lost pass. Report unaffordable streams and open gates of the four private summaries as unresolved with prices.
5. *Only a gate that could turn* is fitted in full: all its draws on the frozen main, each side with its own stopping rule, as described under the steps. No committed row is spliced into such a run. Price each such gate and report it before starting.

The worst-case step does not mix libraries. It asks whether the *committed* verdict survives the largest loss that the rule can cause.

For paired and full fits use identical data, folds, seeds and settings. Inject the status at construction before design inference, contrasts and bands. Run the study's readers and derived calculations on both sides. Record availability, rows and failures by key. For step 5 include controls, linked cells and extra draws through each stop, even for summary-only studies. Report baseline failures separately.

Run replay in independent shards by study and block of draws. Sum CPU time across shards. Stop and report at 160 CPU-hours for the screen, flagged pairs and screen extensions of the first run, and at 150 for the second (310 in all, first 110 and 270). The second limit was added on 2026-12-31, before the second run. The reason is the price: the first plan took 1.1 seconds a draw for most studies, and `learned-rule-ep-declared` and `learned-rule-ep` take about 36 and 28. The change rests on timings of single draws and on no result. Both studies left the first run before a draw of theirs was fitted, and run with the three clustered studies of rule 7 ([brief](replay/runner-brief.md#the-second-run)). This is in addition to the floor hours. A full fit under step 5 is outside both caps and needs a separate decision. On 2026-12-31 the second limit rose from 110 to 150, while the run was at about 10. Its largest draws take 100 to 115 CPU-seconds and a block of `learned-rule-ep-declared` about 7.5 CPU-hours, not the 5.8 priced. No result had been read. Seeds, draws, gates and extension rules did not change.

**Stop only that study** and withhold all its verdicts when a gated cell loses its pass, a required gate cannot be computed, or a gated input stays unresolved, and report all stops together after the other studies finish. The shared cap still ends all fitting. A reporting row that stays unresolved is listed in the PR as unresolved, never as unchanged.

For an incomplete simultaneous band apply all four conditions.

1. Require the gate to hold both counting incomplete bands as misses and omitting those draws. Stop and report a pass in only one reading.
2. Count a miss only in the band's row. Read retained plug-in intervals for the pointwise control. Require identical control rows on both sides. Stop if any control, including identity scale or normal reference, would gain a miss.
3. Require the missing names to equal exactly the declared members with status `constant_node_plugin`. Raise on any other difference. Count a band unbuilt because too few members remain as a miss under the same check.
4. Report without a verdict the count of incomplete bands, coverage among complete bands and the fraction of incomplete bands covering their remaining members. Use the whole family's critical value from retained curves in the row.

**Verification after the build.** Fit the same draws with the finished code and require availability, rows and gate decisions to match the rule-on replay using the same starting floors. Once the floors are set, the label is looked up again on **every** draw of a study with clusters that reads a raised entry, flagged or not. Check labels against that lookup. Require every retained interval to have exactly the same limits as on that main without the rule. Obtain fresh baseline fits for any draws missing from the replay. Changed rows go into `tests/canonical/recorded-before.md`.

**Readers that ask for the interval directly** raise when it is withheld. Known to meet such draws: `sdr_repeated_properties.py:731` (21 of the 31 flagged draws of its 1,000), `canonical_longitudinal_sdr.py:630` and `:642` (2 draws). Candidates: `ltmle_repeated_properties.py:986`, `ltmle_survival_properties.py:356`, `ltmle_survival_crossfit_properties.py:449`, `ltmle_competing_properties.py:372`, `_learned_regimen_k3_law.py:876` and `:929`, `canonical_hazard_mtp.py:519` and `:531`, `canonical_hazard_msm.py:319` and `:331`, `hazard_msm_properties.py:685`, `:735` and `:829`, `hazard_multinode_properties.py:846` and `:1140`. Only a reader that meets a newly withheld estimate changes, to `reported_inference`. For a longitudinal estimate with an ordinary variance that returns the same number bit for bit as the direct read on that main when shown. For a point estimate the limits are empty, and `evidence/schema.py:153-183` counts the draw as a miss. No gate, threshold, seed or count changes.

**The few-cluster floors.** They come after the code. `few-cluster-longitudinal-designs` and `few-cluster-longitudinal-msm` count a withheld interval as a miss, and their floors ship in `_longitudinal_floors.py`. Rare events make constant levels common there: 15%, 22% and 38% of the draws of three designs at 8, 15 and 30 clusters. So floors of a dynamic rule will rise.

**One visit.** `few-cluster-point-estimands` also counts a withheld interval as a miss. Set these entries of `POINT_ESTIMAND_FLOORS` to 40 in the same change, with a separate list of these nine unmeasured entries for the lookup to give the reason "floor not verified for this version": `regime_mean` and `regime_contrast` in `tmle_in_sample`, `tmle_stacked` and `tmle_fold_evaluated` (six), and
`learned_rule_contrast_static` (30) and `learned_rule_mean` (39) in `tmle_fold_evaluated` and `learned_rule_contrast_static` (39) in `tmle_stacked` (three). Other learned-rule entries are at 40 already. `known_regime_mean` was measured on a static plan
only and does not move. Add the study to section 5's list and the entries to the record and docs. Only a label changes. Only a complete new run may lower an entry. No run enters the queue.

Record each change separately from the measured floors in the study record. Each new value is 40 and each reason is "floor not verified for this version". These are the old values at `3447345d` in `_inference_status.py:659` and following. A dash means no change.

| family | `regime_mean` | `regime_contrast` | `learned_rule_contrast_static` | `learned_rule_mean` |
| --- | --- | --- | --- | --- |
| `tmle_in_sample` | 30 | 15 | - | - |
| `tmle_stacked` | 30 | 9 | 39 | - |
| `tmle_fold_evaluated` | 20 | 8 | 30 | 39 |

**Longitudinal fits.** These two tables decide labels. A floor too low can imply measurement where none supports the interval. A floor too high adds a label. Use **rule (b)**. It needs no screen to exempt an entry. Rule (a), masking property and both pilot streams and counting fit-dependent support as flagged, raises 258 of 281. All 23 untouched entries are stochastic end outcomes. Sixteen are queued. A later validated screen could restore the other seven labels without new fits. Saving them now would require maintaining the complete dependency check. The [cost and queue](floor-count.md) and [entry list](probes/rev4/entries.csv) use effective floors.

1. **Default to 40.** Freeze [entries.csv](probes/rev4/entries.csv), including each effective `shipped` lower limit, and [order.csv](probes/rev4/order.csv) at `3447345d`. Use those exact keys, even if now at 40. They are 95 rule and 92 stochastic means and contrasts shared with [X353 §5a](https://github.com/esbraun/cleverly-beta-plans/blob/535cbc30af97c2fabe345033048e6db906466414/rows/X353/plan.md), plus 94 categorical working-model entries across all links, even for a fit using only static plans. Set all 281 provisionally to 40. Mark every 40 without a run "floor not verified for this version" as in `UNMEASURED_LONGITUDINAL_ENTRIES`. Remove the two `G07` entries from `MEASURED_KINDS`. Give the 60 working-model entries still below 40 their own unmeasured list alongside the 34 already marked by inheritance. Do not encode an unmeasured 40 as a plain raise in `ENTRY_RAISES` or `MODEL_ENTRY_RAISES`. A complete eligible run ending at 40 carries no mark. Preserve missing kinds and all other entries subject to step 4.
2. **Keep the frozen queue.** Run [order.csv](probes/rev4/order.csv) ranks 1–14 in order. These 14 study and design combinations cover 91 entries at an estimated 342.25 CPU-hours. The original rule took the longest prefix within 384 CPU-hours. Rank 15 would have brought it to 384.11. That rule fixed the list. No substitutions or extensions, even after early stops.
   Charge each key once across families, mechanisms, estimates and links. Include both pilots as triggered and the full property ladder, even below today's floors. This lets the driver resolve deferred cells. Follow the pricing, ties and [execution limits](floor-count.md) for whole-key shards. The cap for all floor shards together is **800 CPU-hours** (the owner's choice of 2026-12-30). If time runs short, drop whole combinations starting at rank 14 and working back. Their entries stay at 40.
3. **Only a complete new run can replace a provisional 40.** Classify the selected designs of both studies as fix reruns to lift the conservative label. Unselected reachable entries lose the claim below 40. Unreachable kinds are unaffected. Declare separately and review before launch. For every new run use a library containing merged X345 and X353, finished X385 code and provisional floors. Then restrict the study's `Spec.designs` to the one design (`few_cluster_longitudinal_designs.py:643-661,735-756`). Keep both families, original seeds, sizes, counts, gates and stopping rules. Every pilot draw counts, including below the floor. Redo all 400 scaled draws per key and 400 per requested step key for both mechanisms, adverse removal, step selection, licences, heavy flags, deferrals and follow bounds (`few_cluster_longitudinal_pilot.py:180-229,237-246,266-302,314-418`). No adverse plan in the projection pilot's bounds. Use the new gates with the driver's full positive and control streams, losses and looks, resolution and `routes` (`few_cluster_longitudinal_looks.py:360-375,734-799,872-918`, `few_cluster_longitudinal_record.py:482-569,671-745`). Regenerate draws from seed. Start fresh records and checkpoints. Never import old or replayed pilot results, looks, decisions, rows or sums into a floor run. For a complete eligible route use max(3447345d effective floor, routed). Apply this rule to the 187 shared keys, replacing X353's 185 unmeasured values and its two measured `G07` results, and to the 44 unmeasured static entries from the same nine queued mean designs at no extra cost. A refused, missing, unowned, incomplete or unresolved route stays at an unmeasured 40. Keep shipped follow limits. If a new rule or stochastic minimum follow share exceeds the shipped minimum for that family, design and class, leave the mean and contrast for that class at 40. For every projection link require the larger of its own pilot minimum and the applicable mean minimum for each class to be no higher than the shipped model limit, else leave it at 40 (`_inference_status.py:607-636`). Both follow-limit rules leave unmeasured 40s marked "floor not verified for this version".
4. **Inherit last.** Rebuild from raw floors and direct raises. Discard superseded provisional values and their inherited effects before merging. X353 measured four static entries and raised none. Keep those results. The other 173 static and continuous entries count as unmeasured 40s in every maximum unless replaced under step 3. Thus the four queued identity entries of `k2_l2_censored_competing` and `k2_l3_none_survival` stay at 40. Combine the remaining direct floors and raises by maximum on (family, design, kind), combining model tuples link by link and skipping absent values. Finish the means and contrasts first. For every identity entry take the maximum with **all final** mean and contrast entries for that family and design. For `IN_SAMPLE_LTMLE_DESIGN` apply the final `arm_mean_always_never` minimum to every link in each family, as at `_inference_status.py:464-465`. Emit at most one raise per key in `ENTRY_RAISES` and one tuple per family and design in `MODEL_ENTRY_RAISES`, with reasons separately recording measured, inherited and unmeasured floors. Keep unmeasured floors in the unmeasured lists and out of the raises.
5. **Interpretation.** The same keys repeat the data prefix. Fits, pilot choices and stopping looks can change with the library even before X385. Later looks may reach new draws. Starting floors, eligibility and costs depend on earlier results and stopping times. Freezing the queue prevents discretionary changes. It gives no independent confirmation and the original error rates do not carry over. Put this in the record and the docs.

[Checks](probes/rev4/attack-floors.out) reproduce both failures and enforce inheritance after every single mean or contrast raise. [Restricted driver checks](probes/rev4/gates.out) reproduce all 66 old routes on six designs. These are checks of the rule. No new floor has been measured.

**The cost to a user** is a label: with fewer than 40 clusters the estimate of a dynamic rule on such a design shows the same limits, marked as not measured at this count. In five draws tried with the entry raised from 30 to 40 all limits stayed and three labels changed.

## 6. Plots and assessment

No new estimator, engine, target, option or status, so `KINDS` and the plot result matrix gain nothing.

| operation | answer | shown by |
| --- | --- | --- |
| forest plots, `summary()`, `to_frame()`, `curve()` and its plot | the estimate is drawn without an interval, as under the status today. A curve has gaps in its band | T5, one case in `test_plotting_result_matrix.py` |
| `contrast()`, `ratio()`, `rmst()`, `incidence_total()`, `simultaneous_bands()` | apply the revised pair check, otherwise inherit or exclude from the band | T5 |
| `truncation_curve()` | the status at each bound, from the rows that this bound scores | T6 |
| `validate()`, `assess()` | run, and show the status and its count | T5 |
| sensitivity analyses that need an interval | refuse or withhold as under the status today | T5 |
| nuisance diagnostics, balance, overlap, learner assessments | unchanged: they read no interval | none needed |

## 7. Docs

- `technical-reference/longitudinal-tmle.md`: "A node with no event" gets a part on treatment levels. The sentence of X345 that names the gap goes. The statement that a grid node without an event has a constant regression holds for the horizon's visit only, and the text says so and names X386's gap. The supplement gets the condition of 2.4.
- `technical-reference/inference.md`: "Small-sample scale" and the two rows of the status table. `architecture-invariants.md:317-363`.
- `point-treatment-tmle.md`, `sequential-baselines.md`, `scope-and-refusals.md:68` and `:164`, and the pages of `SDR`, `IPSI`, survival and learned rules: one sentence each.
- `user-guide/longitudinal-estimators.md` and `user-guide/inference.md`: when it happens, that intervals that cover are lost too, what to do, and the advice on doses with many levels. **Beside the rule, what it does not find:** a constant treatment history or covariate group, a level with one or two exceptions, a visit before the horizon without an event, a continuous or mixed dose, and the observed course. A shown interval is no proof that none of these is there. A longer horizon can still lack events.
- Both guides and the working-model reference must quantify small groups. In 60 draws of 600 people an indicator lost a shown interval 19 times at size 8 and 15 at 12, rarely from 20 (3 at 20, none at 40). With effect coding the intercept also reads that group and goes with it.
- Both guides and the working-model part of `technical-reference/longitudinal-tmle.md` get this example. “Separate fitted lines for two groups are checked separately. With 1, V, Z the groups share the Z slope. The check can miss a constant level within V = 1. In a cost example the V interval covered in 0 of 29 such draws. At the horizon, count followers with observed outcomes and list the smallest and largest outcome by V and treatment received at each visit. For events, use only followers still at risk and the event of interest at that horizon. Equal limits in a nonempty group deserve attention even if the interval is shown.”
- `roadmap.md` F31 and F41, the few-cluster page and the release note. List all nine one-visit changes in section 5 with old values, 40 and reason "floor not verified for this version". Explain the label and the need for a complete new run to lower it. Distinguish a default 40 from a measured failure and state the limits on reuse in section 5.

## 8. Order of work and dependencies

1. Start from main containing merged X345 and X353. Check the X353 §5a handoff against the frozen `3447345d` keys (364 eligible, exactly the frozen 187 shared, others static). Verify 358 unmeasured 40s and six measured entries, including the two shared G07 results that X385 replaces. Check provenance and that X353 already applies step 4's final maxima between merges (committed-record test, lines 254–255). If the lists or classifications differ, the record is missing or the maximum fails, stop before replay and report the differences to the owner for reconciliation and review. Never regenerate the list from current floors.
2. Apply the five replay steps and stop check in section 5.
3. The code with its tests, lines 1 to 6 and then line 7.
4. The readers, the floors, and then verification after the build in section 5.
5. One review of the row's own when the same model family wrote plan and code, then the independent review of the finished change, before the PR merges.

Use merged X334 for the contrast check. Coordinate the status text with X327. X382 changes how a row of weight 0 counts in `constant_target`; this row already reads rows of positive weight.

## 9. Open questions

**Price for the owner** ([review §§4,7](independent-plan-review-rev4.md)). Of the original 596 shown intervals flagged, 266 covered. Removing `small` (31/32 covered) leaves 235/564. Among these, rare costs covered 0/310, four-person sites 5/5, survival 112/120 and competing risks 118/129. In 85 draws with 500 people, six visits and a rule following a changing state at hazard about .02, 90 of 401 shown visit risks lose limits (22%, about half at visits 5 and 6), 89 covering. At .05 it was 10/209 (5%, 35 draws). Section 1's grid loses 61/130 final risks and 121/130 restricted means. These probes give no assurance for contrasts.

**Computing.** No planned run has started. This edit changes no result anyone has seen. The rule and study list stay fixed. [Floor runs](floor-count.md) cost an estimated 342.25 CPU-hours for the queue and 3,336.07 for all 43 combinations. At 8,000 draws per recorded property fit, the queue would cost 757.4 CPU-hours with recorded pilots and overhead. Only ranks 1–8 would fit within 384 hours. They cost 356.2 CPU-hours and cover 53 of 91 entries.

The cap is 800 CPU-hours across independent floor shards, chosen by the owner on 2026-12-30. The runs are part of one measuring campaign on the main that holds X380, X353 and X385, and none starts before those merges. Use the drivers' `--shard` and `--shards` with whole keys. Limit each machine to four one-thread workers and 14 GB. The longest queued key at 8,000 draws takes about 9.7 hours. Use one commit and identical package versions. Move a key only after it stops. Resume from its checkpoint with the same stamp. For each design finish a phase before its next. Different designs may run at the same time. Stop each shard at seven wall hours to save it. Run the scaled pilot, required step pilot, property and required resolution in that order.

Both pilot drivers already accept repeated `--only DESIGN:SIZES`. Add a design selector to the shared property driver for both property and `--resolve`. Use the same restricted `Spec.designs` for both. At `3447345d` the split was checked on two keys in each study. One call for six draws and two calls for draws 0–2 and 3–5 gave identical rows bit for bit.

Shard replay by study and block of draws. Allow a separate 310 CPU-hours for the screen, flagged pairs and screen extensions, 160 for the first run and 150 for the second. Price and report any full fit separately for decision before starting. Budget finished-code verification separately.

| question | recommended answer |
| --- | --- |
| 1. Should a yes/no mean keep a wider interval in place of none? | Not in this row. The largest variance that a level without an event can hide has a closed form for any risks and weights ([widen.py](probes/rev1/widen.py)): when outcomes are independent, the risks that remain possible satisfy $\prod(1-p_i)\ge\alpha/2$, each risk counts with at most 1/2 in $p(1-p)$, and with equal weights and $\hat h_U\le.5$ the bound is the shipped $\hat h_U(1-\hat h_U)$. The probe caps $\hat h_U$ at .5, the shipped code does not. It makes the standard error 11% longer with a tenth treated and covers .973 there. It still covers .124 in the stress law of six rows with large weights. The proposed mean bound needs a registered study, so it is a row of its own after this fix, [X387](../X387/scope.md). The coordinator chose this on 2026-12-30, not Eric, who can change it until the build merges. The choice was made on figures that were too low for yes/no outcomes. The corrected ones (section 1) make X387 more urgent. The recommendation stands, because no validated rule yet separates the .62 case |
| 2. Should the level rule for one visit be a row of its own? | No. It is the same defect and the same rule, and a one-visit `LTMLE` and `TMLE` must not disagree |

## Revision of 2026-12-31: contrasts

This replaces the blanket inheritance in 2.2. Use X334 as shipped at `830b94d61c45` (archived plan at `8269e88d63`, sections 1–2), the [review](evidence-review/x334-overlap/README.md) and [cautions §§2,4,5](../../guide/cautions.md). The [build and reader inventory](evidence/overlap/sites.md) is part of this section. X387 owns means only.

**1. Decide the difference on its own rows.** Only an X385 proper level hit in a varying node can be set aside. Keep separate causes by mean, including visit, horizon, cause, level, value and count. Require a direct, untransformed difference of two binomial outcome means of one fit, including an individual event risk at one horizon. Require resolved family *and* binary outcome semantics. Bounds, observed values and the string `skew_t` alone prove nothing.

Build the candidate with only the two proper-level causes omitted. Run all ordinary checks to completion, including both component checks, whole-arm and whole-node checks, separation, range, unseen histories, design, truncation, leverage and support. A competing refusal vetoes release even if it lost precedence originally. Require the ordinary reported candidate and both internal means to supply inference. Use `with_components` in subtraction order (same units, curve, covariance and point identities, existing tolerance), `_difference_arms()` present, `_mover_arms()` absent and actual `interval_scale == "skew_t"`. Require two complete ordered policy records of this fit, matching endpoint, cause, indexed rows and decisions, `compatible`, not `identical`, with at least one positive-mass group from `_groups`. Compare all levels using X334's gap tolerance. An inactive, zero-weight or unreachable discrepancy alone does not qualify.

At the fit alpha compute B by `hidden_variance(left,right,alpha)`, with both signs, full paths, fold weights, residual credit and cross-node combination unchanged. Require finite nonnegative B. Let N be the existing node variance already included (zero absent) and H = max(0, B − N). Require a completed calculation, finite valid reported spread and limits and `_hidden == _added == H` from that calculation. No positive tolerance. The added amount enters exactly once. Require the parameters and level provenance to refer to the same original fit and split, including after loading. A shared level with equal coefficients can cancel, different coefficients on that level need their own bound. A genuine zero after credit or node overlap qualifies. A default zero from an early return never qualifies. The user gets the candidate's exact SE, asymmetric limits, p-value, variance source and ordinary support, with the existing X334 flag where applicable.

**2. Several decisions.** Count non-held decisions as in X334, including shared ones. One decision always takes H. With more, retain zero H or positive H only when the existing factor sqrt(1 + H/V) exceeds `1.3 * (1 + 1e-9)` using the reported pre-addition variance V and X334's infinite factor for positive H at zero V. Otherwise withhold for missing H. Do not change a no-hit fit. This avoids both an unpaid term and a new interval requiring registration. Positive additions at several decisions retain `experimental` today, mapped to `thin_data / few_events`. Do not create an experimental-theory caution for that label. In every restored case, including zero, carry the inputs' cautions once, with `thin_data / few_events` (rarer count 0). Keep current warnings, floors and any stricter labels. For example, “One treatment level had 0 events. The mean has no interval. The difference accounts for that level, but sparse events can make its interval too narrow. Check the follower counts at this visit.” Use non-events for all ones.

**3. Limits of the exception.** Allow pooled, single-split categorical TMLE or LTMLE comparisons of fixed, rule and known stochastic plans with ordinary influence-curve inference, including three or more levels, several visits and unpooled single-event horizons under either survival engine. Also allow single-decision LTMLE fold-average fitted categorical policies with all validation maps and their actual equal-fold weights. No extension to point fold averages. Their ordinary SE/SD was 1.265 unweighted and 1.270 weighted. Finish the candidate arithmetic there and retain the computed `_hidden` and `_added` as private diagnostics before applying the existing withholding status. Do not expose these as a reported SE, interval, test or band, or let the diagnostic alter the original on-side replay spread. Gate the public variance-source and hidden-error columns on release.

Everything else keeps the original on-side decision. This includes costs and other continuous outcomes, MOVER, missing records, identical policies, coefficients, learned rules, clusters (also singleton designs), replicate inference, repeated splits including means and medians, projections, pooled horizons, competing causes, policy-weighted unions and unscreened engines. Only the January revision can admit a direct RR or OR. Other log and transformed targets stay withheld. Affected means always stay withheld. Retain `constant_arm_cell_plugin` at a point or `constant_node_plugin` longitudinally, with ordinary precedence and the point and permitted plug-in diagnostics only. State the missing level variance or lack of a validated bound for this target, or the independent refusal when it wins. An excluded route without a level hit is unchanged.

**4. Propagation.** Store both original causes and the pre-level inputs privately. Point synthetic components must retain the real code-to-mean association. Never expose a private unblocked mean through the public components. Use a private eligible pair for interval algebra and diagnostic MOVER comparisons. Resolve after final variance assembly and before status inheritance or band selection. Re-evaluate on replacement, retargeting and bound replay, clearing stale fields. Persist the decision, records and support across same-version save/load. Summaries, exports, plots and tests read the final estimate. Older results without evidence cannot be promoted.

For a later two-mean subtraction require slopes (+1,−1) in subtraction order, no transform and the same identity and record checks, including on reloaded results. Use the same decision as the stored ordered pair when present, reversing sign, endpoints and tails when reversed. Without a stored contrast rerun the full check on the private inputs. If evidence is incomplete inherit the loss. Leave unrelated no-hit calls alone. A later function reading the restored difference inherits the saved withholding cause since its curve alone drops H. No new bootstrap interval or simultaneous coverage. Exclude restored members as well as withheld means from automatic families, preserve other members' normal rules, and refuse an explicit family requiring them. Preserve existing full-family refusal where applicable. A pointwise bound supplies no joint covariance.

**5. Tests and single mutations.** Keep the four regression cases in the inventory byte-for-byte. Add the following checks. Run each mutation separately and require the named test to fail.

| Test | Required observation | Mutation |
| --- | --- | --- |
| C1 | Both orientations, two and three levels, the [hand reaches](evidence/overlap/exact.out), same-level unequal gaps, exact cancellation and net-of-node zero. Verify SE, endpoints and inverted p against the paired off fit | drop the addition, require H positive, or add B twice |
| C2 | Delete either record in turn, permute rows, change horizon or cause, duplicate a policy, change only dead rows, force MOVER or a bounded cost | read the left record alone, or accept an empty group as zero |
| C3 | At 1.3 and relative offsets 5e-10 and 2e-9 require withheld, withheld, paid with flag. Use registered policy_pair draw 1955 and a no-hit twin | accept zero added without comparing H, or use the curve variance instead of V |
| C4 | Both mean orders, separation hidden behind a level status, whole-cell, cluster and repeat controls, RR and OR outside the January exception. No lost mean regains inference | clear a final status by name or let any complete variance qualify |
| C5 | Unequal fold masses, stored fold maps and weighted point fixture. Check private amount and public refusal independently, and public longitudinal eligibility | use the first map throughout, or promote the point diagnostic |
| C6 | Later direct subtraction, reverse, save/load, plot, export, changed bound, 100 times the difference and a difference of differences | lose the provenance on load or derive from the bare curve |
| C7 | Mixed automatic and explicit bands, bootstrap and an unchanged neighbor. Include zero H | filter solely on supplies_inference or positive added variance |
| C8 | Replay both sides of the registered affected cells, including private MOVER controls and full-family counts | read public withheld limits, switch a whole draw instead of a contrast, or drop a miss |

**6. Evidence and replay.** [Protocol and scripts](evidence/overlap/README.md), [final screens with Monte Carlo errors](evidence/overlap/report.out), [registered counts](evidence/overlap/raw.out) and [other streams](evidence/overlap/other.out). The exact-law checks and the section 4 screens assess the existing interval. Every restored draw has a caution. Use the unmarked stratum of the whole thin law and report restored draws separately. No claim of unmarked conditional coverage on a constant level. Refit with just the level test disabled to detect masked losses, including 57 of 61 apparent longitudinal fold restorations. On a fresh asymmetric fold stress 325 of 335 restored differences covered.

Across 88,000 registered correlated draws restore 770 low_correlation, 828 half_hidden, 290 two_ways, 26 subset_pair and 31 empty_side. Seven prior separations stay lost. Only 21 of 26 restored subset_pair intervals covered. Publish that limitation. One former hit in policy_pair (1955, seed 8404816690885, factor 1.234359) loses its interval. Its [gate reconstruction](evidence/overlap/gates.out) still passes. Do not carry that row unchanged. On 45,600 hazard draws the rule at horizon three in the 1,000-row ladder, draw 772, qualifies. The ladder reads the static and stochastic comparisons. Check whole-fit readers separately because the mean stays lost. All 82,400 MTP seeds are continuous-dose designs. Verify against full artifacts before asserting registered equivalence.

Both frozen replays run unchanged. For every contrast gate compare both readings. Two passes need nothing, two failures remain red. With one pass, mix by study, stream, draw and estimand using the off row only for a verified restoration and the on row otherwise, then recompute the whole gate with the original pairing, windows, band rules and stops. Missing proof requires a paired check, never imputation. The second run's clusters and learned rules have no exception. No change to means, floors, budgets, seeds or ledgers.

## Revision of 2027-01-01: ratios and event curves

**A is on hold.** Keep December's direct difference decision and the existing
ratio refusals. The revised proposal to cover a flat level by testing membership
in flat groups fails too. A group on a shared prefix can carry arbitrarily
little of a row's signed coefficient. See [the counterexample](evidence/ratios-events-build/overlap.py)
and [the reading](ratios-events-build-report.md). The accepted jump at 1.3
does not resolve the missing variance. Section A and its tests below describe
deferred work. The fresh screens did not test the revised group calculation.

A transform, rescaling, split summary or stratum embedding must not reuse
the restored difference's exception. Keep stronger refusals. Check direct
and later transforms, saving, retargeting, means and medians over splits,
and bands. Recheck December's two named keys on the runner. No change
to any direct pair bound, its cutoff or its registered gates.

B incorporates the independent review.

Read the [two findings and answers](evidence/ratios/report.md), including its build inventory, and the [Google protocol](runner-brief-ratios.md). Base for review `ed1d27b3`. A and B are independent. Change no estimate, curve, formula, label, support floor, study threshold or replay. The December difference decision stands in full.

### A. Direct ratios

**Release condition.** No ratio route is cleared yet. Admit each RR or OR only after its hand checks and both fresh screens pass [cautions §4](../../guide/cautions.md) under the protocol. A missing, inconclusive or failed result retains withholding for that route and kind. Read the registered gates again with that exact set of releases. Publish red gates as such. A failure from an omitted term cannot justify returning it, or a new variance default.

**One pair decision.** Extend December §§1–4 at the existing level decision. Keep `_level_loss`, the two public inputs and their ordered record identities, each hit and its private pre-level mean. Keep public difference components exclusive to differences. For a ratio retain its ordered inputs and kind privately alongside X352's `_contrast`. Do not run difference assembly on it or clear its bound. Re-enter ordinary ratio construction once on the two pre-level inputs before inherited refusal. No recursion into the exception. Require public statuses to supply inference or carry only the matching proper-level refusal, both private means and the candidate to supply ordinary inference, and at least one proper hit. Every other refusal, including one masked by precedence, vetoes release.

Keep the same binary semantics, matching fit, cause, horizon, rows, policy order, split, covariance, support, ordinary checks and record completeness as in December. Require compatible, nonidentical policies that actually share rows by `shared`, no response or split records, and nonempty positive-mass `_groups` at the actual slopes. Check point, covariance and curve identities against both input pairs at the December tolerance. Replace subtraction, `with_components`, difference-arm and MOVER tests by these identities for `ratio_contrast` and an actual `log_skew_t` procedure.

For ordered means a,b take log(a) − log(b) for RR or logit(a) − logit(b) for OR. Use (1/a, −1/b) or (1/[a(1−a)], −1/[b(1−b)]) respectively on the reported mean curves and all carried terms. Require the same log point, its exponential and this linear combination. Preserve domain errors (nonpositive RR input, OR outside the open unit interval). For restoration require both strictly interior. No clipping. Require finite slopes, log point, positive finite ratio, finite positive spread, finite log limits and positive finite ordered exponentiated limits, and a finite inverted test against one. Underflow or overflow fails closed.

Use X352 `hidden_variance(left,right,alpha,slopes,require_group=True)` with the existing signs, cuts, residual credit and paths. Require finite B ≥ 0 matching the candidate bound, finite nonnegative node variance N on that scale (zero absent) and pre-addition V. Require `_hidden == _added == max(0,B−N)` exactly and the ordinary procedure to have run. Call that net amount H. Require the reported SE to be sqrt(V+H). December §2 applies unchanged, including strict > 1.3 × (1+1e−9) at several decisions for H positive and infinite factor at zero V. Credit a computed zero. Check every group even when both means hit. Never clear a level by cancellation of the unscaled policy weights.

**Scope by screen.** One pooled split, ordinary independent unweighted categorical TMLE or LTMLE, fixed static or known deterministic rule pairs sharing rows. Point binary treatment needs rule, three or more levels also need three. A point rule against a known stochastic policy needs share. Binary-treatment longitudinal pairs need single for one decision, end for two with a final binary endpoint, event for two with an individual iterated risk. Only these combinations. Test additional level counts for agreement. No survival complements, hazard engine, fold averages, fitted or learned policies, extra decisions, repeated splits, clusters including singletons, alternative designs or other December exclusions. A no-hit result is unchanged.

Use the same check at construction and on a later `ratio()` including after loading. Rebuild from current evidence on replacement, retargeting or bound change. In reverse, negate log point and curve, swap and negate log tails, invert and swap limits and preserve H, SE and p. A moved `interval_reference` takes the moved log point and supplied pre-addition variance (otherwise V), carrying the original addition once, without testing the moved point as a new fitted pair. Do not save that temporary reference as a restoration. Keep the public means withheld. All later functions of a released ratio inherit its saved loss, even at H zero. Apply December's export, band, bootstrap and old-artifact rules. Never release arbitrary smooth or transformed functions, user log contrasts, `par` or `paf` under this provision.

**Display.** Keep today's ordinary support, including `experimental` for policy ratios and the existing several-decision flag. In support.reason append “A treatment level had 0 events. The ratio accounts for that level, but sparse events can make its interval too narrow. Check the follower counts.” Say non-events for ones, both when needed. Carry each input caution once including `thin_data / few_events` (rarer count 0). No new theory caution. Withheld means and ineligible pairs keep `constant_arm_cell_plugin` or `constant_node_plugin` with missing level variance, an unpaid amount or no validated bound for this target, subject to ordinary precedence. Show point and permitted diagnostic SE only.

### B. Hazard event curves

For an individual risk from single-event, unpooled hazard LTMLE within X353, use
the ordinary supplemented mean if every proper constant level is zero and every
scored row of each such level carrying a nonzero horizon coefficient belongs to
a zero-event cell of that fit at that horizon with order and mass. Check exact
rows across all visits and the mean's own loadings. Keep every independent
refusal, including unseen histories judged with the binomial part alone. Keep
the support label and explain zero events, possible undercoverage and checking
followers (thin_data / few_events, count 0).

Leave ones, unpaid rows, projections, competing events, later covariates,
pooled fits, repeats, unsupported designs and other engines closed. Preserve
whole-node decisions. Functions follow their inputs and ordinary variance
rules. Decide direct differences separately under December. No change to
bands, bootstrap, frozen replays or study gates.

Test earlier and final hits together and apart, equal counts on different rows,
a paid and unpaid level together, missing order or mass, earlier cells only,
both values among four followers, censoring, weights, small coefficients,
shared paths, independent vetoes, saved and retargeted fits, functions and bands.
Check hidden keys miss on every arm and retain width. Mutate the row and
loading checks and the unseen-history variance separately.

Read all eight gated cells of thin-node-supplement on the finished build before
merge. Publish the two weak reported visits in the evidence page for X387.
See [the review](evidence-review/ratios-events/README.md) and
[build report](ratios-events-build-report.md).

### Deferred pair tests

Run each mutation alone. Keep C1–C8 with the narrowed C4 above.

| Test | Observation | Mutation |
| --- | --- | --- |
| A1 | Paired off fit and hand X352 bound for both kinds and orders, one and both inputs hit, 2 and 3 levels, unequal slopes on shared mass, cancellation and node credit | use unit slopes or credit N twice |
| A2 | Each boundary and its interior neighbor in each position, log underflow and overflow, moved point with and without supplied spread, inverted p | clip a zero or count H twice |
| A3 | C3 cutoff offsets, zero V and paid zero, empty and dead groups, missing or mismatched records, separation behind the level, actual unpaid empty_shared | accept zero added without checking H |
| A4 | Every excluded route, transformed two-mean target, par/paf and unsupported kind, direct and later ratio, refit and load, reverse and later function | promote on the presence of a bound alone |
| A5 | C6–C7 exports, bands and bootstrap even at zero H, unchanged neighboring mean and difference | clear the saved cause or filter on H alone |
| A6 | Reproduce lost counts and paired controls in the report, including tilt_few | encode a loss as withheld |
