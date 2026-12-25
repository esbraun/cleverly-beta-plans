# X337 plan: a targeting floor that follows the outcome's events

Rev 8, 2026-12-25

Code is cited at cleverly-tmle `9d282be4`. Pilot numbers are in [evidence/results.md](evidence/results.md).

## 0. Sources read

| source | what it gives |
| --- | --- |
| cleverly-tmle `docs/references.md`, lines 120 to 180, on R `tmle` 2.1.1 | R's default is the same `alpha = .9995`. So today's floor matches R, and R has the same bias |
| Gruber and van der Laan (2010), as the docs cite it | the logistic fluctuation of a bounded outcome needs starting values strictly inside (0, 1). **Not re-read first-hand for this plan.** The plan takes no claim about a floor from it |

No source read gives a rule for the floor. Section 2 derives this one, and section 5 measures it. Do not cite a paper for the rule.

## 1. Scope

**Ships**
1. A default floor and ceiling for logistic targeting that follow the outcome's own mean and effective events, on every route of section 3.
2. The point and node regressions clip the starting values only, and carry logits after that. The hazard walks clip after every step, as today, and get a likelihood check (section 2.4).
3. `submodel_alpha="auto"` as the default. A number still sets the fixed symmetric pair, for agreement with R.

**Changes for a user.** Fits whose predictions stay inside [.0005, .9995] do not change at all. An explicit number, .9995 included, reads `experimental`: the fixed floor is the defect.

**Out of scope.** The linear fluctuation (no floor). Clips of treatment, censoring and mediator-density probabilities: `g_bounds` owns those. The tilt, survival-time and A-TMLE routes, whose guards are 1e-9 or 1e-12 already.

**Refused.** Nothing new.

## 2. Theory

### 2.1 The defect

Let Q be the initial outcome fit on the unit scale and δ the floor. Targeting starts from max(Q, δ). If the propensity limit is right, the solved score removes the change. If it is wrong, the estimate keeps a bias of up to δ · P(Q < δ), even when Q is the truth. δ is fixed at .0005 of the declared range, while the SE shrinks with n and with the outcome's own size. So the bias in SE units has no bound.

### 2.2 The rule

Take one regression with outcomes y in [0, 1] and its scored rows. A **group** is a set of scored rows that carries one reported mean. The observed arms are always groups, and a smaller set with its own reported mean is one more. Groups may overlap. For each group, with observation weights w:

- m = Σwy / Σw, and E = (Σwy)² / Σ(wy)², the effective number of events. For an unweighted binary outcome E is the event count.
- r(y) = min(√Σw²y², √Σw²(y − Q)²) / (Σw · max(1, log E)), where Q is the initial fit before any clip. The first term is m/√E. The second is the size of the residuals. A group with no event is skipped.

This form of r stays positive for the signed outcomes of a bounded node. The pair never falls under 1e-12, the guard of `logit` (`utils/bounds.py:82`).

Then floor = min(cap, r(y) over groups) and ceiling = 1 − min(cap, r(1 − y) over groups). If every group is skipped, r is the cap. The **cap** is the route's floor today: 1e-5 for the dose curve and .0005 elsewhere. So no route's floor can rise.

| fit | groups |
| --- | --- |
| arm means, ATE, ATT, ATC, C-TMLE, DR-TMLE, Riesz | the observed arms, never the score columns |
| rules over a discrete treatment | the arms, and the followers of each rule |
| stochastic policies and tilts over a discrete treatment | the arms, and for each policy all rows, weighted by its probability of the observed arm (no inverse propensity) |
| baseline strata (`strata=`) | each group above within each stratum |
| working models over arms | the arms, each within the levels of a discrete modifier. A continuous modifier adds none |
| controlled direct effect (`intermediate=`) | each arm at each level of the intermediate variable, from the rows of `targeted_rows` (`direct_effect.py:365`), not all observed rows |
| continuous dose: shifts, working models, curves | one group, or one per stratum. No arm has its own mean there |
| natural course | one group, or one per stratum |
| a node of `LTMLE`, blips, SDR | the rows followed at that node, per regimen (and stratum). A stochastic regimen weights its rows by its cumulative policy probability (`cumulative_numerator`), with no inverse propensity |
| longitudinal working model | the rows followed at that node, per regimen-by-horizon cell of the stack, each within the levels of a discrete baseline modifier |
| hazard walks | per reported horizon: each cause by followed regimen and by observed treatment level, over the person-visits at risk up to that horizon. A hazard working model splits these by a discrete baseline modifier |
| backward hazard walk | one pair per node panel (`node_panel`, `hazard_backward.py:610`), the smallest over causes and the panel's horizons, each from the sub-nodes up to that horizon. Events and the risk set ρ are fractional, with weight wρ times the cumulative policy probability (`cumulative_numerator`), and no inverse propensity |
| mediation | the observed arms for outcome-scale fits, and the arms for the intermediate probability, each within a stratum |

The definition decides, not the table. The implementation lists every public estimate label and names the group behind it.

**Weights.** m and E use observation weights only. They are sampling weights, so E counts rows and not the people they stand for. Bootstrap counts are frequencies: with counts c, E = (Σcwy)² / Σc(wy)² and the sums of squares take c once, so that the fast bootstrap (`longitudinal/frequency.py:593`) still equals the refit. With clusters E can exceed the number of independent events. The floor is then lower than needed. That is safe for bias and can cost stability: the SD rose by 8% with 3 event clusters. The weights never include the inverse-probability weight that the sequential solver receives inside `loss_weights`, or the clever covariate.

**Where it clips.** In the point and node regressions the pair clips the initial fit once. Every later step, alternation and carried fit moves on the logit scale with no clip but the guard. A clip after a step leaves the score unsolved: in the learner fits tried the score was solved in 55% to 65% with it and in all without it. Carried logits would let an arm with no event read as solved, with an SE near 0. So before the first step the solver runs `finite_root` on the fitting columns H, the fitting weights W and the clipped start. A finite root exists if and only if some p strictly inside (0, 1) solves HᵀW(y − p) = 0 over the scored rows with positive weight and a nonzero row of H. One Newton step from the current p certifies it: with s = HᵀW(y − p) and u = H(HᵀWVH)⁻¹s, a largest |u| under 1 is a proof. The [repeat review](plan-review.md#w1-major-the-root-check-refuses-fits-with-a-root-and-passes-fits-without-one) gives the code, which agreed with an exact linear program on 1,480 of 1,480 problems. If there is no root, the fit is `converged=False`, `separation_suspected`, under every stopping rule. An outcome column of zeros is no evidence by itself (a signed ATT column has a root), and neither is a prediction at the guard (a fit equal to its outcomes is there). The check runs only when `every_step` is false, so an explicit number still gives today's fit.

**Few events.** A fit reads `experimental` when, in a group, a scored initial prediction lies outside [cap, 1 − cap] and a count is under 10: E of y if it lies below, E of 1 − y if it lies above, and on either side the effective number of residuals. With e = y − Q over the scored rows of the group and Q the initial fit before any clip, that number is (Σwe²)² / Σw²e² when all scored outcomes are 0 or 1, and (Σw|e|)² / Σw²e² otherwise. 0/0 reads 0, and a group that r skips still counts. The rule promises nothing there, and a score that is now solved must not lift the label. Without the residual count, a law with thousands of events and a handful of rows that disagree with the outcome model reads `supported` with coverage .62; with it the label fired in all 400 draws. A fourth-power count fired falsely in 35% of ordinary cost fits. This one never fired alone in eight ordinary laws (40 draws each). The condition reads the cap and not the pair, so a fit inside [cap, 1 − cap] keeps its label.

**Who computes it.** The caller holds the treatment, rules and strata. It resolves the pair once, before the first step, and passes one `OutcomeFloor` to the solver and to everything else that clips. The solver does not know the arms, and takes no default. The pair is applied where the initial fit enters targeting. A call continues when its start is a targeted fit. It gets `floor.continued()`, which sets `clip_start` to false and keeps `lower` and `upper`, so it clips nothing but the guard unless `every_step` is true. These calls continue (lines at `36e56a91`): DR-TMLE's rounds and closing pass (`targeting.py:2221`, `:2244`, `:2312`, `:2334`, `:3408`, `:3453`), its missing-outcome rounds after the first (`:2674`), the tilt with a targeted mechanism (`:1195`), every C-TMLE link after the first (search, `apply` and `materialize`), and the C-TMLE production solve (`ctmle.py:4377`, `:4382`). `targeting.py:1024` restarts from the initial fit and keeps the pair. The counts and the share moved are computed once, with the pair, and travel with it. The pair then stays fixed for the solve and its carried fits.

### 2.3 Why it is enough

- **Bias of one group's mean.** The floor moves the start by at most r, on rows with Q < r. The SE of a group's mean is of order m/√E when its events are rare. So the bias is of order 1/log E in units of the reported SE, and only when the propensity is wrong and much of the group lies under the floor. It goes to zero. The constant depends on confounding and noise, so this is a rate and not a bound for one sample. The rule promises nothing below about 10 effective events in a group.
- **Pooling arms breaks this.** With one pooled m the bias of a low-risk arm is of order √(E_high/E_low)/log E, which has no bound. The same holds for a rule's followers, a stratum or an early horizon inside a common arm. That is why a group is the set behind one reported mean.
- **Contrasts.** Small arm biases do not imply a small contrast bias, because the spread of Q(W) cancels in the contrast's SE. With m/√E alone the ATE was 10 to 39 SE off where a covariate nearly fixes the outcome. The residual term covers this: the contrast's reported variance contains the squared weighted residual, so the bias is again of order 1/log E. For a rare outcome the two terms are nearly equal.
- **The upper side** is the same argument for 1 − y.
- **The rule reads held-out outcomes.** Cross-fitting refuses an outcome scale read from the data, because the estimand's map would move. Here the scale stays declared. Clips at a scalar level form a monotone one-parameter class, so no new empirical-process condition is needed.
- **The influence curve is unchanged.** The derivative of the estimate in the floor is at most a constant times P(Q < floor). The constant depends on the ratio of the true to the fitted weights, because the fitted step answers the clip; it was 8 for a contrast in the independent review's example. The floor's own error is of order r/√E, so the product is of smaller order than the SE of the group's mean. This is an argument by order, not a theorem for every composition.
- **Linear-remainder check.** The rule fits no reduced regression on an estimated index. The remainder does not have that form.

### 2.4 The hazard walks

**Floor.** One scalar per reported horizon t: the smallest r over causes, regimens and treatment levels. m is events up to t over person-visits up to t. The summed clip is then at most about 1/(√E log E) times the group's risk at t, for every horizon that is reported.

- `solve_per_horizon` solves each horizon alone, so each gets its own floor. The shared start is built at the smallest floor and clipped again for each horizon.
- The one-step and separable walks move all horizons at once, so they take the smallest floor over horizons.
- `HazardInputs.bounds` stays a scalar interval, so no array bounds are needed.
- `_bounded_records` (`hazard.py:4398`) stamps one set of clipped shares on every horizon. It must compute them per record, at that record's pair.

A common cause then sits under the floor of a rarer one. A floor for a cause 20 times rarer gave no runaway in 300 draws, and the SD moved by −6% to 3%. A rare first visit before common ones gave none in 119 per-horizon, 48 one-step and 170 separable draws, most with the floor at a tenth or a twentieth of the rule. The SD of the common risks at the last horizon moved by −4% to 3%. For the rare cause of the separable fits it rose by 17% and 21%, at a floor of a twentieth of the rule.

**Ceiling.** 1 − min(.0005, RMS(1 − y) / (√N · max(1, log E))) over the same groups and horizons, N the person-visits and E the effective number of non-events: the first term of r only. The clip moves the risk by at most .0005 of those still at risk, which was −5 SE at a risk of .99987 and 50,000 rows. The residual term is left out: a rare hazard has small residuals, so it would raise the ceiling in almost every fit, and tree fits then converge less often (.62 against .74 at a ceiling of .99995). Without it the ceiling leaves .9995 only above about 36,000 person-visits per group for a rare hazard (31,000 at a hazard of .2), or when a hazard is near 1. The two early runaways at a raised ceiling had no likelihood check. With the check a ceiling of .99995 gave none in 209 tree draws. A contrast of two risks that are both near 1 and nearly fixed by a covariate is not protected; the hazard page says so.

**Likelihood check.** A lower floor makes a latent fault reachable. It is reachable today too: one of 149 tree fits at .9995 reported a risk of .98. `_secant_step` (`longitudinal/hazard.py:3722`) accepts any step that lowers the score norm, and a hazard driven to 1 also has a small score. The check: reject a secant step whose `walk_loss` is above the loss of the **initial** fit, with relative slack 1e-11, and take the maximum-likelihood step that is already the fallback. Each maximum-likelihood step lowers the loss from the clipped start, so the iterated maximum-likelihood fit ends at or below the initial loss. Another root of the same scores need not. So the check chooses among roots, and changes no score equation. It changed none of 226 fits that converge today. Comparing with the previous step instead moved 19 of 195, so it is rejected.

In the one-step walk (`walk_curve`, `hazard.py:4132`) a candidate whose loss is above the initial loss is refused and its step halved, as for a candidate that raises the score norm. No pilot walk ever rose above its start. In the fallbacks of the separable walk (`separable.py:1255` to `:1283`) only a state that meets the condition can become the best state. The initial loss also limits the primary walk (`:1213` to `:1250`): its last state is the first best state only if it meets the condition; otherwise the start is. Both ran without a runaway (84 and 32 draws).

### 2.5 Alternatives rejected

| rule | why not |
| --- | --- |
| a fixed tiny floor (1e-9) | with 1-nearest-neighbour fits the SD rises by 24% to 118%; hazard walks run away |
| m · min(.0005, 1/n) | repairs the bias, but reads n and not events: hazard walks run away |
| m · .1/√E | the same: 17 runaways in 574 fits |
| the smallest r over arms only | a rule's followers with 5 events inside common arms: 2.33 SE bias, coverage .25 (8 draws). A rare first visit: 2.96 SE |
| the smallest r over score columns | an intercept column pools the arms: 2.34 SE bias and no converged fit in the low-risk arm |
| m/(√E log E) with no residual term (rev 5) | the ATE is up to 39 SE off when a covariate nearly fixes the outcome |
| move only exact 0 and 1 off the boundary, then carry logits | as unstable as no floor for a blend with a memorizing learner: SD ratio 1.48 to 1.64. The default learner library is a blend |
| m · .3/√E | works, but the bias in SE units does not go to zero |
| a warning, or `experimental` on wide bounds | leaves a wrong estimate, and cannot see rare binary outcomes |
| the linear fluctuation by default | leaves the outcome's range |
| telling users to declare narrower bounds | bounds must hold every possible outcome |

## 2a. Early challenge

1. **Can it work at all?** A version with no floor and the true outcome model has no bias. The rule matches it to two decimals in 10 cost cells and to .28 SE in 4 binary cells. The check that could kill the idea was stability with learners that predict exactly 0. It killed the first two rules (2.5). The third passes: SD ratio 1.000 to 1.003 at a risk of .0185, 1.09 to 1.14 in the low arm at a risk of .001, and 0 runaways in 341 hazard draws with the check.
2. **Which routes reach the code?** Section 3.
3. **Which input would break the rule?** Tried: 1-NN and unpruned trees with 7 to 700 events; bounds up to 100,000,000; half zeros; low noise; arm risks up to 6,000 times apart, with a working model; 90% to 95% of rows near zero; lognormal weights with log-SD 1.7; two visits, trees and 1-NN; a rare rule, stratum or first visit inside common arms. The worst are a 14% larger SD (1-NN, risk .001) and a bias of −.81 SE where no floor gives −.67 (10 draws). With 3 events per arm 60% of fits do not converge. An ATE where a covariate nearly fixes the outcome broke rev 5 and gave the residual term: over two visits the ATE was 3.2 SE off today and in rev 5, and .28 now. Learners that memorize their own rows (no cross-fitting) drive the residual to 0 and the floor to 1e-12, with an SD within 1.1% of today's. Clusters of 20 with one shared outcome: SD +8% with 3 event clusters.
4. **What ends the row?** It stops with no change of the default if cell F or I fails and no rule of the same form passes. It then marks a fit `experimental` when the floor moves the initial estimate by more than .1 SE.

## 3. Code

One new type and one resolver in `utils/bounds.py`: `OutcomeFloor(lower, upper, every_step, clip_start)`, with the counts and the share moved, and `resolve_outcome_floor(spec, y, initial, weights, counts, groups, cap)`. `shrink_probabilities` takes the pair. `apply_logistic` adds the step to the logits and clips again only when the floor says so. The solvers take a required `floor=` in place of `alpha=`, so a caller that forgets it fails. `solve_submodel` (`estimators/targeting.py:640`) sees no treatment, so its call sites (about 15) resolve the pair and pass it. A helper beside the resolver builds the groups of 2.2 from the treatment, policies and strata, so no call site writes its own.

| route | anchor | status |
| --- | --- | --- |
| the callers of `solve_submodel` | `estimators/targeting.py:640` and its call sites | changed: resolve the pair from the groups |
| iterative solver, ruled and bounded variants | `fluctuation/iterative.py:722`, `:874`, `:1213`, `apply_logistic` `:1399`, `_classify` `:1362` | changed |
| one-step solver, ruled variant | `fluctuation/one_step.py:132`, `:244`, `_classify_one_step` `:358` | changed |
| stacked solver, called by the blip prefix only | `fluctuation/_stacked.py:231`, `:244` | takes the prefix's own margin, as an explicit number, and so clips after every step as today |
| lazy node arms (continuous dose) | `fluctuation/node_arms.py:230`, `:470` | changed: the step holds the pair |
| carried fits | `iterative.py:727`, `:876`, `:1215` | the pair of the fitted rows |
| folds: pooled and fold-specific targeting | the solver's own rows | one pair per solve |
| refits: repeats, bootstrap, jackknife, replicate weights | the solver | recomputed per refit |
| observation weights, clusters | the solver | m and E use the weights; clusters do not enter |
| C-TMLE candidates | `estimators/ctmle.py:1995`, `:4847` to `:4875`, `:4959` | the selector resolves one pair per branch from that branch's training rows, and uses it for every candidate, `apply` and `materialize` |
| longitudinal C-TMLE | `collaborative.py:1327` to `:1369` | keeps the unclipped hazards and clips them per branch and horizon |
| replay recipes | `longitudinal/estimator.py:1831`, `:14783` | store the setting, "auto" or the number, and resolve it on their own rows |
| fast weighted bootstrap | `longitudinal/frequency.py:593` | passes counts as frequencies (2.2) |
| blip prefix | `longitudinal/_prefix.py:82`, `:605` | keeps its own margin: its range is padded from the data |
| pooled targeting | `_pooled_targeting.py:251` | a call site of `solve_submodel` |
| conversions and validators that reject "auto" | `ctmle.py:2333`, `_oat_stack.py:195`, `:1051`, `_support.py:2668`, `methods.py:776`, `:3995`, `tmle.py:2620`, `longitudinal/estimator.py:12627` | changed |
| derivative C-TMLE | `_ctmle_derivative.py:208` | changed, section 5.3 |
| outcome-adaptive stack | `estimators/_oat_stack.py:352` to `:357` | reads the pair; the clip after the step goes, and with it the outer indicator (`:357`, `:472`); the derivative in the floor is dropped (2.3) |
| MSM on a continuous dose | `estimators/tmle.py:11093` | reads the pair |
| EP learner and the learned rule with `loss="ep"` | `estimators/ep.py:1305`, `interventions/_rule_learners.py:418` | calls the resolver on its rows |
| DR-TMLE | through the solver in `targeting.py` | changed; the mechanism clips stay |
| Riesz TMLE, point, nested, over time | `riesz/engine.py:686`, `:774`, `riesz/nested.py:304`, `riesz/longitudinal.py:675`, `:701` | changed; the stage record keeps the pair, and `riesz/diagnostics.py` (`at_clip`) reads both ends |
| Riesz pre-check for a root | `riesz/targeting.py:171` to `:186` | resolves nothing: reads the pair when `every_step` is true, and the guard otherwise. A root anywhere in (0, 1) is enough for a solve with carried logits. `route_failure` (`:246`) gets the root check of 2.2 |
| stacked network and recursion starts | `longitudinal/joint.py:723` | the pair of the node's target; it now does `float(alpha)`, which fails on "auto" |
| `LTMLE`, blips, longitudinal MSM | `longitudinal/sequential.py:4754`, `:5005`, `longitudinal/msm.py:709` | changed; m and E of the node's pseudo-outcome with observation weights |
| nodes with a declared bound | `sequential.py:4832` | the pair on the rescaled node scale |
| hazard `LTMLE`, collaborative and backward walks | `hazard.py:675`, `:1285`, `:4377`, `hazard_backward.py`, `collaborative.py:1329` | changed, one scalar pair per horizon, or one per walk (2.4); at a node with declared bounds the pair applies on the rescaled scale; share clipped reads it |
| separable effects | `separable.py:663` | changed, one scalar pair (2.4) |
| competing-event drift | `drift.py:813` | the hazard only. The mechanism margins (`:224`, `:774`, `:803`) are 1 − `submodel_alpha` when a number is given, as today, and .0005 under "auto" |
| mediation | `_mediation_targeting.py:292` to `:339`, `:420` to `:466`, `:587`, `:921` to `:923` | outcome-scale fits use the outcome's pair, intermediate probabilities their own; the margin of `g` at `:920` follows the drift row |
| dose-response curves | `dose_response.py:585`, `estimators/dose_response.py:284` | changed, with cap 1e-5: `BOUND` is a fixed 1e-5 of the range, so the defect has the same form and is 50 times smaller |
| contrasts, stored results, plots | read targeted arrays | untouched |
| empty arm, no event, constant outcome | 2.2 | the group is skipped; the cap if none is left |
| solvers outside `fluctuation/` | `_mediation_targeting.solve_tilt` (`:139`), `dose_response.solve_fluctuation` | run `finite_root` too |
| a failed root check | `_inference_status.py:2019`, beside `constant_arm_cell_plugin` | changed: a status that withholds the interval. A Riesz stage raises, as today (`riesz/targeting.py:42`) |
| unconverged fits | `failure="bounds_pinned"` in `_classify` and `_classify_one_step` | compares with the pair when `every_step` is true, and with the guard otherwise |

`Fluctuation` gets `outcome_floor`, so a caller never recomputes the pair. The implementation greps for `shrink`, `alpha` and `0.9995` once more and adds any route this table misses.

`every_step` is true for an explicit number, which must give today's fit, and in the hazard walks. It is false for "auto" elsewhere.

**Settings.** `Targeting.submodel_alpha: float | "auto" = "auto"` (`methods.py:966`, `:3981`), and `alpha="auto"` on the engines (`tmle.py:2176`, `longitudinal/estimator.py:12527`, `mediation.py:966`, and the other constructors with .9995).

**Support key.** No option means "auto". Any number is written into the key, so it matches no "auto" row. The comparisons with .9995 and the nearest-row text (`_support.py:2912`, `:4108`, `:4215`, `:4515`) change with it, and so do `test_support_rows.py:1043` and `test_support_key.py:1029`. Today only `point_key` (`_support.py:2909`) reads the bound. `longitudinal_key` (`:3095`) must read it too, on every route that clips, or `LTMLE(alpha=.9995)` keeps its label. The implementation checks each other key builder. Mediation has no support key: its summary states a fixed number. The derivative C-TMLE rows (`_support_rows.py:2894` to `:2940`) drop `submodel_alpha=.995`.

**Rows measured at a number.** G27 (`canonical_ltmle_repeated.py:153`) and G39.ltmle.tau2, tau3 and tau5 (`canonical_mtp_pricing.py:126`, `canonical_mtp_pricing_censored.py:113`, `canonical_mtp_policy_variance.py:336`) cite cells at 1e-4 or 1e-5. Each gets a cell at "auto", or its text says which cells were measured at the number. The licence of `wald_policy` on tau2 and tau5 rests only on such cells, so it needs a cell at "auto" (section 5.1, L) or it is withdrawn.

**Study code.** Code that recomputes the library's targeting takes the pair from `resolve_outcome_floor`, or passes the number it was measured at. The files are listed in [the check](independent-plan-review-check.md), "Reach: study code with the old margin written in".

**Diagnostics.** `diagnostics.score_equations()` gives the pair, the smallest E over groups, and the share of scored rows that the floor moved at the start. The `bounds_pinned` text (`iterative.py:129`) and `_summary/vocabulary.py:634` name the pair.

## 4. Tests

| test | fails when |
| --- | --- |
| exact law: true Q, wrong g, bounds 0 to 1,000,000: the estimate equals the truth to the size of the rule | the floor reads the range |
| the same law with `submodel_alpha=.9995` misses by more than 5 SE | the witness has no power |
| doubling the declared upper bound, on a cost law whose mean is under 2% of the range, moves the estimate by less than .01 SE. Scaling the outcome and its bounds together gives the same estimate to rounding | any route keeps a floor on the range. Run for every route in section 3 that takes `q_bounds` |
| exact law with Y nearly fixed by W, with noise of .0002: the ATE is within .5 SE of the same draw at 1e-9, for one and two visits. Without noise: the ATE is within 1e-9 of 0 | the residual term is missing |
| bootstrap counts against the refit on repeated rows, some counts above 1 | counts are read as sampling weights |
| a node with bounds (.2, .8) and one group whose scaled mean is negative: the pair is the cap | r can be negative |
| a memorizing learner: the score is solved, and a second call from the targeted fit moves nothing | a clip after a step is back |
| an explicit number gives today's fit bit for bit on every route | the number no longer sets every clip that it sets today, after each step included |
| an arm whose cost is 0 in every row. `TMLE`: not converged, `separation_suspected`, with the warning and no interval. A Riesz stage: `CleverlyError` | the root check is missing |
| intercept + A with no event in arm 0, `targeting="one_step"`, `stopping="scaled_var"`: not converged | the check reads columns, or the guard, and not the root |
| an ATT with a stratum with no event, and the noiseless law: solved | the check refuses a fit that has a root |
| `finite_root` against a linear program on random signed, overlapping and zero-weight problems | the certificate is wrong |
| a second DR-TMLE round, a missing-outcome round, a tilt round, a second C-TMLE link and the C-TMLE production solve: predictions under the floor pass unchanged, and the fit reports the pair and label of its first call | the start is clipped again, or the pair is lost |
| 5 events in one arm; and P(Y = 1) = .00005 or .99995 by W, true outcome model, n = 20,000: the fit reads `experimental` | a solved score lifts the label |
| a cost with a lognormal error of log-SD 1, bounds 0 to 1,000, linear outcome model, n = 2,000: the label does not change | the residual count reads tails |
| y → 1 − y mirrors the estimate | floor and ceiling are swapped, or one side is left out |
| rare binary outcome, true Q, wrong g | the rule applies only to declared ranges |
| the pair from integer weights equals the pair from repeated rows for m, and E follows its formula | the weights are ignored |
| two arms with risks .00005 and .3, arm means and a working model with an intercept: the pair is the low arm's, and the low arm is within .5 SE of the same draw at a floor of 1e-9 | the arms are pooled |
| the same comparison for a rule with rare followers, a rare stratum, a rare modifier level, a rare first visit (both hazard algorithms), an intermediate level, a modifier level of a longitudinal working model, and a stochastic `LTMLE` policy that rarely draws the common arm (also on the backward hazard walk), each inside common arms | a group of 2.2 is missing. The arm-only floor must miss by more than 1 SE |
| on every route, the resolved floor is never above that route's floor today, 1e-5 for the dose curve | the cap is wrong |
| sequential node: the pair does not move with the propensity | `loss_weights` enters m or E |
| `check_direction` and the solve receive the same object | the pre-check refuses a fit that can be solved |
| predictions inside [.0005, .9995]: every array is identical to today's | the default moved an ordinary fit |
| arm with no event, all outcomes 0, all 1 | division by zero. The SE stays refused and the failure text is unchanged |
| hazard fit with a one-visit risk of .99987, n = 50,000: within 1 SE of the same draw at a ceiling of 1 − 1e-9 | the ceiling stays at .9995 |
| a walk that returns its start | cell F's gates pass it |
| hazard seeds 836 (c = -5) and 116 (c = -7): risk under .2 | the likelihood check is removed |
| at a fixed .9995, hazard fits that converge today are identical | the check rejects good steps |
| the separable and one-step walks report no state with a loss above its start, with a step forced uphill | the walk skips the check |
| key of "auto", .9995 and .995, on a supported point fit and a supported `LTMLE` | an explicit number keeps a `supported` label |
| the EP learner, C-TMLE and stack use the solver's pair | a private copy is left at .0005 |

## 5. Studies

### 5.1 New study `outcome-floor-targeting`

No comparator: R `tmle` has the defect. The reference is the known truth.

| cell | law and fit | gate | control, and the estimand it must fail on |
| --- | --- | --- | --- |
| A | cost (gamma, shape 4), bounds 0 to 1,000,000, point TMLE, 5 folds, declared true outcome function, constant propensity, n = 5,000 | 99% interval of bias/SD inside ±.15, each arm mean and ATE | .9995; `ey0` and `ate` |
| B | the same outcome, fitted log-link outcome model and logistic propensity, n = 5,000 | SE ratio and coverage gates | none |
| C | binary, risks .0001 and .02, as A, n = 20,000 | as A | .9995; `ey1` and `ate` |
| D | hazard `LTMLE`, 6 visits, the hazard of the pilots (c = −8) with the first visit's hazard five times higher (about 94 and 20 first-visit events), true hazard, constant propensity, n = 20,000, horizons 1 and 6 | as A, at both horizons | .9995; the untreated risk at horizon 6 |
| E | the same law, fitted pooled logistic hazard and propensity | as B | none |
| F | unpruned tree hazards. Per-horizon walk: c = −5, n = 1,000 and n = 2,000, and c = −7, n = 4,000, horizon 6; and a rare first visit (hazard .001, later .05, n = 12,000), horizons 1 and 4. One-step walk (n = 8,000) and separable walk (n = 6,000): a rare first visit, first and last horizon | at every law. Runaways (risk above .5; a fit that raises or gives no estimate counts): the 99% upper limit of the rate is at most 1%. Runaways that report convergence: at most .5%. The converged share is not lower than at .9995 by more than .05 (one-sided 99% limit). The mean estimate at the last horizon differs from that at .9995 by at most .35 of its SD (99% interval). A walk that returns its start must fail the cell | none; the two seeds of section 4 witness the check |
| G | two-visit `LTMLE`, cost to 1,000,000, true regressions, constant propensity, n = 5,000 | as A | .9995; the untreated mean |
| H | working model with an intercept, arm risks .002 and .3, true outcome model, constant propensity, n = 50,000 | as A, low-risk arm | pooled groups in a test, not here: at this law pooling does little harm |
| I | 1-NN point fits, risks .005 (n = 4,000) and .001 (n = 20,000) in the low arm | SD over its SD at .9995: at most 1.10, and at most 1.25 at the risk of .001 ; the bias differs from that at .9995 by at most .25 of its SD | the floor 1e-9 (ratios 2.2 and 1.8 to 3.3) |
| J | two-visit fits with trees and 1-NN, n = 4,000 | reported, no gate: even 1e-9 does no harm there (SD ratios .87 to 1.17) | none |
| K | P(Y = 1) = .0002 or .9998 by a binary covariate, true outcome model, propensity .5 where the truth is .3 or .7, n = 100,000, one visit; and the same with two visits, n = 20,000, reported only | as A, on the ATE | the rule without the residual term (.545 SD in 40,000 draws, .082 with it and at 1e-9) |
| L | the laws of the G39.ltmle.tau2 and tau5 cells, at "auto" | the gates of those cells | theirs |

**Why bias and not coverage.** With a wrong propensity the influence-curve SE is not guaranteed, so a coverage gate would test something this row does not claim.

**Why 1.25 at a risk of .001.** That arm has about 10 events and a learner that memorizes. Three pilot blocks gave 1.12, 1.09 and 1.14 (77 draws). The limit is set now, before the study, and the page reports the ratio.

**Sizes.** The rule has a small designed bias: −.05 SD in cell C (8,455 draws by the plan review). At 4,000 draws the 99% half-width is .041 SD, so a cell with that bias passes with probability .9999; at .08 SD it is .97. So A, C, D, G and H take 4,000 draws. K takes 6,000 and L the size of its registered cells. B and E take 3,200, raised if the design test needs it. F takes 2,100 fits per law: the gates then allow 10 runaways and 3 that report convergence, and pass with probability above .99 per law and gate (.96 over the six laws together) at true rates of .2% and 1 in 4,000. The paired differences of F need the fit at .9995 on the same draws. I takes 2,000 pairs per law. The design test takes 1 minus the sum of the failure probabilities of all gated cells with the pilot biases of A, D, G and H at a few hundred draws each, and raises the sizes until it reaches .90. B and E use the harness's standard SE-ratio and coverage margins, written out in the declaration, and a failed fit counts as a miss. The rule, the slack, the step sizes and the gates are frozen in the declaration. Study seeds do not overlap pilot seeds, and a later change of the rule needs new draws. That pilot runs before the declaration. It covers C, whose −.05 SD was measured with a clip after every step. It also runs 300 fits at each law of F, with the rule's own floor. Each law of F must have the pair under the cap in at least 95% of draws, except c = −5 with n = 1,000: that law stays for its known runaway and tests the likelihood check, and n = 2,000 tests the rule. The pilot reports the share of pairs that disagree on convergence, and the size of F follows from it. It also reports the difference of the converged shares. If that is below −.02 at a law, the gate or the law is settled before the declaration. The one-step and separable laws are those of `early.py` (first hazard .0015, later .05) and `seph1.py`. The pilot picks their public `step_size`, so that at least 95% of fits end before the 20,000-step limit: at .01 some tree fits reach it today.

**Budget.** An estimate of 70 to 120 CPU-hours for this study, which the size pilot measures again, and 20 to 60 for the screen, replay and probes of 5.2. That is at the pilots' .1 to 4 s a fit, most of it in D, E, F and I. Python only, on the placement of guide/studies.md.

### 5.2 Registered studies

**Two ways to move.** A fit changes when r is under the cap, or when today's solver clips after the start. The second is common in ordinary fits: 37% to 69% of draws with logistic models, risks of 2% to 6% and n of 1,000 or 2,000. The shifts there are expected to be small, but no bound is used: in `projection_methods`, cell `dr_slow_64k`, fits moved by up to .58 SE with no initial prediction clipped.

**The exact test.** A committed draw gives the same fit when all of these hold: r(y) and r(1 − y), and in a hazard walk the ceiling of 2.4, are at least the cap; no step clips after the start (today's fit, replayed); and in a hazard walk the likelihood check never fires. A cell is *unaffected* only if they hold for every committed draw.

**Order.** First a screen: a few draws per cell, counting clips after the start and r under the cap. A cell that shows one goes to the probe. Only a gated cell that shows none is replayed in full.

Every other cell is probed, whatever its n. It recomputes each gated statistic (bias, SE ratio, coverage, control) with the paired shifts, and stands only if every verdict holds at the unfavourable end of its interval.

| class | studies |
| --- | --- |
| *unaffected* without a test | linear fluctuation; IPW, g-formula and survival-time studies that never reach the clip |
| *unaffected* | cells that pass the exact test |
| **probe**: 300 paired draws per gated cell that the screen or the replay marks. The names are the least that is probed, not the whole list | `in_sample_design_width_events`, `in_sample_design_width_longitudinal`, `point_survival_hazard`, `hazard_msm`, `hazard_mtp`, `hazard_multinode`, `hazard_time_varying`, `hazard_time_varying_multinode`, `survival_node_bounds`, `option_ratio_trim_hazard`, `eliminated_competing_events`, `survival_ctmle` where it uses the discrete hazard, `separable_effects`, `longitudinal_calibration`, `continuous_time_longitudinal`, `boundary_node_ltmle`, `survival_dr_tmle`, `point_survival_curve`, `point_survival_curve_crossfit`, any other hazard study, `projection_methods`, `ltmle_repeated`, `cumulative_bound_rate`, `learned_regimen_ltmle_three_node_adaptive`, `blip_projection`, `categorical_incremental`, `inverse_weight_calibration`, `learned_regimen_ltmle_three_node`, `lmtp_ltmle_competing`, `lmtp_ltmle_competing_crossfit`, `long_horizon_categorical_ltmle`, `long_horizon_lmtp_parity`, `long_horizon_ltmle`, `long_horizon_ltmle_parity`, `mtp_density_tails`, `riesz_regimen`, and every cell that fails the exact test |
| section 5.3 | derivative C-TMLE |

A probed study that does not stand reruns. One that can move and stands gets a **Recorded before** row. The implementation turns this table into a list with one line per registered study, which the implementation review checks.

**R comparators.** R `tmle` runs at a fixed .9995. The affected ones include `canonical_mar_attributable`, `canonical_mar_natural_course` and `canonical_mar_arm_indexed_cvtmle`. Their committed agreement is with `cleverly` at the same fixed pair, and stays valid as that. From now on the comparator leg passes `submodel_alpha=.9995` explicitly, and its label says that it covers the fixed pair. The new study covers "auto". No row claims R agreement for "auto".

### 5.3 Derivative C-TMLE (C10)

Its rows were measured at .995, ten times today's default floor. Leaving them there keeps the defect on a supported route. The rows move to "auto". A C10 cell stands only if no start and no step clips at .995 in any committed draw: r is far above .0005 there, so "auto" is the pair .0005. Otherwise it reruns. In the check 6 of 11 cells clipped in the first draw, so most rerun. The R agreement check keeps `submodel_alpha=.995` explicitly. It then covers .995 only, so it is not comparator evidence for the "auto" rows, and they say so.

## 6. Plots and assessment

No new estimator, engine, target, family or estimand. The option changes the starting values inside targeting. Every plot and every refutation, validation and sensitivity operation reads the targeted arrays or refits with the stored settings, so all are **unchanged**, except:

| operation | change |
| --- | --- |
| `diagnostics.score_equations()` | shows the pair and the share moved (test) |
| weight calibration of incremental mediation (`_weight_families.py:404`) | describes the clip of `g`, which stays at .0005: it must stop reading `submodel_alpha` when that is "auto" (test) |
| refits (bootstrap, subset, placebo) | pass "auto" on, not a resolved pair (test) |
| planned X133 test | must read the start through the stored pair |

Kinds in `_capability_sweep_support.py` and the plot result matrix: no additions.

## 7. Docs

`docs/user-guide/settings.md:105`, `methods-learners.md:303` and `:1301`, `estimands.md` and `inference.md` where they describe `q_bounds`; `technical-reference/point-treatment-tmle.md:923` to `:937` and `:999`; `collaborative-tmle.md:535` to `:539` and the alpha caveat at `:1156`; `method-evidence/ctmle-derivative.md:42`, `hazard-time-varying-multinode.md:44` and `mtp-pricing.md:159`; the docstrings that item 10 of the check lists; `longitudinal-tmle.md` (hazard walk); `scope-and-refusals.md:127`, `:144`; `references.md` (R keeps the fixed floor); `method-evidence/` for the new study; release notes, which must say that estimates with rare outcomes or wide bounds can change. `docs/roadmap.md` has no item for this row.

## 8. Order and dependencies

1. X137 merges its hazard-walk change first; the hazard part builds on it. X319 (PR 1316) merges first, because both edit the support rows.
2. Resolver, solvers and point routes, with their tests.
3. Longitudinal, hazard check, mediation, private copies.
4. Settings, key, rows, docs.
5. Implementation review and the independent review, then the size pilot, the declaration, its design review and the run.
6. Probe of the registered studies, then the PR.

X314 edits DR-TMLE targeting and is on hold: whichever merges second takes the other's version. X330 splits the registry later.

## 9. Open questions

| question | recommendation |
| --- | --- |
| Should an explicit .9995 stay `supported`? | No. It is the defect, and "auto" gives the same numbers wherever it does no harm |
| Should the row wait for a source on the floor? | No. The argument in 2.3 uses standard steps, and the study measures it |
| Should wide bounds also warn? | No. After the fix the floor does not follow the declared range, except where the cap binds. The logistic curve still depends on the range: a poor outcome model moved the ATE by a median of .02 to .04 SE and at most .61 when the range doubled |
