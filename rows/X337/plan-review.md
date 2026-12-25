**Verdict: amend then implement.** The defect is real, and the rule repairs it for arm means. The rule as written does not repair fits whose score columns are not arms, and several routes, gates and labels need changes before the challenge.

Plan read: rev 1, plans commit `37a5b945`. Code: cleverly-tmle `9d282be4`, read only.
Counts: 1 blocker, 8 major, 4 minor, 0 nit.

Reruns and new checks used one thread per process. "Rule" is plan section 2.2 through the shipped `solve_fluctuation`, with the pair set by patching `shrink_probabilities` as the row's own scripts do. "Tiny" is a floor of 1e-9. "Low arm" is arm 0.

## Verified claims

| claim | verdict |
| --- | --- |
| The central check (`gain.py 5000 60`) | Reproduced in every cell. Cost to 1,000,000: -7.29 now, 0.00 tiny, 0.00 rule |
| Stability, 1-nearest-neighbour, risk .0185, n = 1,000, 300 draws (`stab.py`) | Reproduced: SD ratio 1.236 tiny, 1.000 rule |
| Stability by arm (`arms.py`) | Risks .005 and .05, 100 draws: 2.200 tiny, 1.000 rule. Risks .001 and .05, 8 draws: 1.931 tiny, 1.054 rule |
| Runaway seed 836 | Reproduced: untreated risk 1.0000 without the likelihood check, .0975 and converged with it |
| Bias of an arm mean is of order 1/log E | Holds on the laws tried (table below). The constant depends on confounding and on the noise, so .27 at E = 40 is not a proved maximum |
| Bias when the scored columns are not arms | **False** (finding 1) |
| Ceiling argument (Markov) | Holds: the bias is at most .0005 m. The mirrored binary law behaves like the original |
| A floor read from the data needs no new condition | Holds. Given the training folds, the clipped fits are a monotone class with one scalar index |
| The influence curve is unchanged | Holds for fixed columns. The product r · P(Q < floor) / √E is of smaller order than the SE |
| The linear-remainder form is absent | Holds. The rule fits no reduced regression on an estimated index |
| The likelihood check leaves the solution set unchanged | Holds for the score equations. It changes which root a walk reaches. The fallback `_newton` cannot lower the likelihood beyond 1e-12 relative |
| The solver already has every argument | False for several routes (findings 1 and 3) |
| Any number is written into the support key | False over time (finding 4) |
| Code anchors of section 3 | The anchors opened match their descriptions, except the dose-curve row (finding 2). Missing routes are in finding 3 |

Further inputs tried for arm means, with the true outcome model and a wrong propensity. Entries are bias/SE, low arm then high arm.

| law | draws | now | rule | tiny |
| --- | ---: | --- | --- | --- |
| 90% of rows near zero and rarely treated, cost, n = 20,000 | 40 | -2.09, .78 | -.07, .05 | .03, .01 |
| 95% of rows near zero, about 8 events per arm, n = 20,000 | 150 | -.44, .53 | -.22, .11 | -.10, -.01 |
| the same, about 60 events | 150 | -.29, .24 | -.15, .11 | -.09, .05 |
| 60 events, lognormal weights with log-SD 1.7 | 100 | .00, .10 | .02, .09 | .08, .03 |

The rule was stable in all of these. With about 3 events per arm it converged in 40% of fits.

## Findings

### 1. Blocker: "per column" fails when a column is not an arm

Section 2.2 takes the minimum over score columns and says "for arm means this is each arm". A working model has one column per coefficient, and `msm_submodel` (`fluctuation/submodel.py:860`) leaves `arm_columns` empty for that reason. An intercept column is nonzero on every row, so its m and E pool all arms. The odds-weighted ATT and ATC columns pool in the same way, and so does `longitudinal/msm.py:709`, which stacks the regimens and scores coefficients.

With a pooled floor, the bias of a low-risk arm in SE units is of order √(E_high / E_low) / (2 log E). That has no bound. The floor can also exceed the arm's whole risk, so every prediction is pinned.

Bias of the low arm with design (1, a). "Low events" is the expected number of events in that arm:

| risks, n | low events | draws | rule, columns = arms | rule, columns = (1, a) | tiny |
| --- | ---: | ---: | --- | --- | --- |
| .00005 and .3, 200,000 | 5 | 8 | -.46 SE (20 draws) | **2.30 SE, coverage .12, 0% converged** | .02 SE, 100% converged |
| .0001 and .3, 100,000 | 5 | 12 | not run | 1.21 SE, 0% converged | -.65 SE, 100% converged |
| .0008 and .3, 50,000 | 20 | 60 | .24 SE | .37 SE | .17 SE |
| .002 and .3, 50,000 | 50 | 60 | .24 SE | .32 SE | .19 SE |

The public path shows it too. `TMLE(msm=MSM(..., link="logit"))` at risks .0001 and .3, n = 100,000, one draw with 3 low-arm events, true intercept -9.21: the pooled floor 1.38e-4 gives -8.89 with SE .25, `bounds_pinned`. A floor of 1e-9 gives -9.29 and converges. The damage is large only when the low arm has few events, but the claim in 2.3 is wrong here for any count.

The plan is also inconsistent for hazards: 2.2 says per column, while 2.4 and section 3 say one pair per cause, pooled over arms. In 4 draws at two laws the hazard pooling did little harm (-.58 against -.48 SE at worst).

**Remediation.** Define the groups by the arms or regimens whose predictions the fit moves, not by score columns. Compute r on the scored rows of each group and take the minimum. State the group for ATT, ATC, working models, policies, a continuous dose and hazards. The solver does not receive the treatment, so the caller must pass the groups. Correct 2.3, and add an exact-law test with design (1, a) and a rare reference arm, plus a study cell for it.

### 2. Major: the rule would raise the floor of the dose curve

`dose_response.py:585` fixes `BOUND` at 1e-5. The table marks the route "changed", and the rule's cap is .0005. For an outcome with mean .5 and n = 1,000, r is .0036, so the floor becomes .0005. That is 50 times higher than today. The table says the defect there is 50 times smaller, so the change would create the bias it means to remove and move ordinary dose-curve fits.

**Remediation.** Give the resolver a cap argument, equal to today's floor on each route (1e-5 here), so that no route's floor can rise. Test that property on every route.

### 3. Major: routes are missing, and some cannot use the solver's own pair

- `longitudinal/joint.py:723` clips both candidates of `joint_initial="stack"` to `[1 - alpha, alpha]` before it picks their weight. The table omits it. It would also call `float("auto")`.
- `riesz/targeting.py:171` to `:186` (`check_direction`) refuses a fit when the clipped score has no root. It runs before the solver, so it needs the pair first. Section 3 cites only its callers. If it keeps .0005, it refuses fits that the new solver can solve. `riesz/longitudinal.py:675` also passes `alpha`, and `riesz/diagnostics.py` (`at_clip`) assumes a symmetric pair.
- `HazardInputs.bounds` (`hazard.py:675`) returns one scalar interval. One pair per cause needs array bounds in `clip_logits`, `moved`, `moved_into`, `_WalkLine`, `_newton` and `_classify`. Section 3 does not say so. The common downward shift in `clip_logits` also needs a definition when causes have different ceilings.

**Remediation.** Add these routes. State for each whether the caller or the solver resolves the pair, and require one resolved object to be passed on. Test that `check_direction` and the solve use the same pair.

### 4. Major: the support-key change does not reach fits over time

Section 1 says that an explicit number reads `experimental`, and section 3 says that any number is written into the key. Only `point_key` reads the bound (`_support.py:2909`). `longitudinal_key` (`:3095` to `:3362`) never reads it. Three fits with `alpha` at .9995, .995 and .9 got the same label and the same reason, with no mention of the bound. So `LTMLE(alpha=.9995)` would keep a supported label with the defect in place.

**Remediation.** Add the option to the longitudinal key on every route that uses the clip, and to the other key builders that need it. Decide what mediation reports, since it has no support key. Test one supported longitudinal configuration at "auto" and at .9995.

### 5. Major: the hazard stability evidence is not for the planned rule, and cell F cannot see the difference

`results.md` says that "rule" is plan section 2. `hz5.py`, `hz7.py` and `hz8.py` keep the ceiling at .9995. The planned ceiling is 1 - min(.0005, r(1 - y)), which moves once there are more than about 36,300 person-visits. `hz7.py` ran at up to 120,000. `results.md` also records that a probe with a raised ceiling "had 2 runaways that reported convergence", and the plan does not mention this. Cell F uses at most 24,000 person-visits, so its ceiling never moves and it can pass without testing the rule.

I ran the full rule with the likelihood check at n = 12,000 (ceiling about 1 - .00034, tree hazards, six visits): 0 runaways in 19 draws at c = -5 and 0 in 32 at c = -7. That is reassuring but small.

**Remediation.** Either keep the hazard ceiling at .9995 and give the reason, or pilot the full rule above 36,300 person-visits. Put that size in cell F. Report the earlier probe in the plan.

### 6. Major: the likelihood check covers one walk of two

Section 2.4 adds the check to `_secant_step`. The separable-effects walk also takes Newton steps on the score, in `_jacobian_direction` (`separable.py:1068`). Its fallback loop (`:1255` to `:1283`) keeps the state with the smallest relative score and never compares the loss, although it records it. The plan lowers this walk's floor with no pilot, no check, no test and no study cell. The one-step hazard walk (`hazard.py`, `walk_curve`) also accepts steps on the score norm alone. It had no runaway in 6 draws, which is all the evidence there is.

**Remediation.** Pilot both walks with overfitting learners. Add a loss condition to the Jacobian fallback, or show why it cannot run away. Add a mutation test and a cell F arm.

### 7. Major: sizes and pass probabilities are not computed for the rule being tested

- **Cells A, C and D.** The plan gives a pass probability above .999 for "a cell with no bias", but the rule has a designed bias. On the law of cell C at n = 20,000, 8,455 draws give the rule a bias/SD of -.046 (`ey1`) and -.050 (`ate`), with Monte Carlo error .011. The tiny floor gives .009 and .013. The pass probabilities at 2,000 draws are then about .98 and .97, not .999. A designed bias of .10 SD would pass 37% of the time.
- **Cell F, runaways.** The gate allows no runaway. The pilots saw 0 in 620, so the 95% upper limit of the rate is .48%. In 4,000 fits, a rate of 1 in 4,000 passes 37% of the time, and 1 in 2,000 passes 14%.
- **Cell F, SD.** The gate is 1.10 at a risk of .005. The pilot's worst reading, 1.12, was at a risk of .001, and that law is left out. Section 2a.4 would end the row on the same number.
- **Controls.** "Must fail" does not say for which estimand. At .9995 the high arm of cell A is at .56 SE and the low arm at -7.29.

The open pilot of the cell C control is settled: 600 draws at n = 20,000 give -.53 SD (`ey1`) and -.60 SD (`ate`) at .9995, so its power at 2,000 draws is near 1. The low-risk arm gives .30 SD.

**Remediation.** Compute each pass probability at the piloted bias, and the family product with cell F and the controls. Replace the zero-count gate with a rate limit that the pilot can support, or enlarge the pilot. Gate the risk .001 law or declare its reading now. Name the estimand each control must fail on.

### 8. Major: changed routes and hard inputs have no evidence

- The rule was never run on the iterated-mean `LTMLE`. That row of `results.md` has an empty "rule" column, and no cell of section 5.1 uses this route. The pseudo-outcome at an earlier node is a smooth prediction, so E stops counting events. In my two-node fit with trees (n = 12,000, 20 draws), the untreated regimen had a median E of 6.8 at the last node and 24 at the first. The SD was within 1.5% of today's, so I found no harm, but that is one learner and one law.
- Section 2a.3 says that cell F and section 4 cover heavy weights, clusters, and a population mostly under the floor with E under 20. They do not. Cell F has none of these, and section 4 tests only integer weights.
- m and E are defined with observation weights. In the sequential route, the `weights` argument of the solver is the observation weight times the inverse-probability weight (`sequential.py`, `loss_weights`). In the point route it is the observation weight alone. The plan does not say which is meant.

**Remediation.** Add a sequential cell with bias and control gates, and an overfitting arm in which the last node is smooth. Add the hard inputs as pilots or cells, or delete the claim. Fix one definition of the weights and test it.

### 9. Major: the registered studies are not classified, and the probe rule overstates

`guide/studies.md` ("When a study reruns") asks for each registered study on the changed path to be classified in the plan. The plan postpones this to a script. The script then calls a study *unaffected* when no prediction moved in 20 draws. A cell that moves in 5% of fits passes that check 36% of the time. The pair also moves without rare events: for an outcome with mean .5 it leaves .0005 at about n = 22,900.

The plan names the R agreement check of C10 only. Other registered comparators state `alpha=0.9995` for the R side, for example `canonical_mar_attributable.py:466`, `canonical_mar_natural_course.py:137` and `canonical_mar_arm_indexed_cvtmle.py:214`. Under "auto" the two sides can use different floors.

The C10 decision itself is sound: a cell that moves is rerun because the row would name a setting nobody measured. The kept R check then covers `.995` only, so it must not support the "auto" rows as comparator evidence.

**Remediation.** List the studies and their expected class in the plan. Use *unaffected* only when a study cannot reach the changed code or every committed draw is identical, and otherwise *stands* with the judgement. State the setting for each R comparator and what its evidence then covers.

### 10. Minor: the bias argument is stated for one mean, not for contrasts

2.3 compares the bias with m/√E. A contrast can have a much smaller sampling error than its arms. On the confounded cost law at n = 100,000 (40 draws), the `ate` bias under the rule is .77 SD, against .29 for the tiny floor. The reported SE is conservative there, so the bias is .11 SE and coverage is 1.00.

**Remediation.** State the bound for arm means in units of the reported SE. Say why the SD-based gates of cells A, C and D are met for the `ate`.

### 11. Minor: very few events

max(1, log E) makes r close to the SE itself for E up to e. With about 3 events per arm, 60% of fits did not converge.

**Remediation.** Say in 2.3 that the rule promises nothing below about 10 effective events, and let the diagnostics show E.

### 12. Minor: "identical" hazard fits

The guard script used a slack of 1e-9. The plan names `_LINE_SEARCH_SLACK`, which is 1e-11 (`iterative.py:190`). The pilots therefore do not show that the planned slack never rejects a good step near convergence.

**Remediation.** Repeat the paired check with the planned slack before the identity test is written.

### 13. Minor: documentation list

`collaborative-tmle.md:535` to `:539` tells users to set .995 and says that the lasso sequences used .9995. `methods-learners.md:303` lists the settings refused when not at their default, and `point-treatment-tmle.md:935` and `:999` describe the measured bounds. `src/cleverly/_summary/vocabulary.py:634` and the `bounds_pinned` text at `iterative.py:129` show the symmetric pair to users.

**Remediation.** Add them to sections 3 and 7.

## Checks with no finding

- **Sources.** The plan says what it did not read and cites nothing for the rule. The R default matches `docs/references.md:125`.
- **Scope.** The extension uses standard steps, and nothing is traded for study time.
- **Plots and assessment.** The answers are complete for the option, apart from the Riesz clipping report in finding 3.
- **Nuisance standard.** The plan ships no learner, and no key reads one. Cell F uses overfitting learners to test the solver, which the standard allows.
- **Early challenge.** All four questions are answered. Findings 1, 3 and 8 correct answers 2 and 3.

## Open questions of section 9

1. An explicit .9995 should not stay `supported`. Agreed, once finding 4 makes that true over time.
2. The row should not wait for a source. Agreed, once 2.3 is corrected.
3. Wide bounds need no warning. Agreed for routes where the pair is resolved by arm.

## Remediation (rev 2)

All 13 findings are adopted.

| finding | change |
| --- | --- |
| 1 | 2.2: groups are arms or regimens, with a table per kind of fit; the caller resolves the pair. 2.3 corrected. Exact-law test and cell H |
| 2 | 2.2: the cap is the route's floor today. Test on every route |
| 3 | 3: `joint.py`, the Riesz pre-check, `riesz/longitudinal.py` and `at_clip` added. Hazards keep a scalar interval, the smallest r over causes and levels (2.4) |
| 4 | 3 and 4: `longitudinal_key` reads the setting; mediation states it |
| 5 | 2.4: the hazard ceiling stays at .9995, with the reason and the earlier probe |
| 6 | 2.4: the check covers the separable and one-step walks; pilots, a test and a cell F arm |
| 7 | 5.1: sizes at the piloted bias, rate limits in place of a zero count, the .001 law gated, controls name their estimand |
| 8 | Two-visit pilot, cells G and I. 2a.3 lists only what was tried. 2.2 fixes the weights |
| 9 | 5.2: classes from theory, a named probe list, and what each R comparison covers |
| 10, 11 | 2.3 |
| 12 | The check now compares with the initial fit. At slack 1e-11 it changed 0 of 226 converged fits; the earlier form changed 24 of 229 |
| 13 | 3 and 7 |

## Repeat review (rev 2)

**Verdict: amend then implement.** Counts: 1 blocker, 1 major, 4 minor. The rule, the cap, the hazard ceiling and the likelihood check are sound. The grouping table still pools groups that have their own reported estimate.

Plan read: rev 2, plans `3ba5d650`. Code: `9d282be4`, read only. "By arm" is the floor of the rev 2 table, "own group" is the smallest floor over the table's groups and the groups of R1, and "tiny" is 1e-9. All runs use the true outcome model and a constant propensity where the true one depends on the covariate. Bias is in units of the mean reported SE.

### R1. Blocker: the groups are arms where the reported mean belongs to a smaller set

Finding 1 is fixed for arm means and for working models over arms. The same pooling remains in four rows of the 2.2 table and in 2.4:

- **Rules and policies.** The table says "the observed arms". A rule's mean is over the rows that follow it, and both arms can have high risk while the followers have a low one. The `LTMLE` row uses followers, so the same rule gets two different floors on the two routes.
- **Baseline strata** (`strata=`). The table has no row. `stratify` (`fluctuation/submodel.py:1900`) gives each stratum its own score block, and the fit reports each stratum's mean. A working model with a baseline modifier has the same problem.
- **Hazard fits at several horizons.** 2.4 pools m over all visits. The risk at an early horizon reads only the early visits. The bound in 2.4 covers the last horizon only.
- **Longitudinal working model.** The stack holds regimen-by-horizon cells (`longitudinal/msm.py:408`), not regimens.

| reported mean | events in its own group | draws | plan's groups | own group | tiny |
| --- | ---: | ---: | --- | --- | --- |
| rule, public `TMLE`, followers' risk .00003, others .3, n = 400,000 | 5 | 8 | **2.33, coverage .25** | -.64 | -.64 |
| the same, n = 1,000,000 | 14 | 4 | .39 | -.26 | -.26 |
| rule, risk .0001, n = 200,000 | 12 | 12 | .63 | .59 | .59 |
| stratum, risks .00005 and .3, n = 200,000 (solver) | 3.5 | 6 | **1.60, converged 0** | .17, converged .83 | .05, converged 1.00 |
| horizon 1, hazard .00005 then .3, n = 200,000 (solver) | 3 | 12 | **1.14, converged 0** | -.17, converged .92 | -.05, converged 1.00 |
| the same, .0002 then .3, n = 100,000 | 6 | 30 | -.85, converged .37 | -.30, converged 1.00 | -.27, converged 1.00 |
| the same, .00002 then .3, n = 600,000 | not recorded | 6 | **2.96, coverage 0** | -.43 | -.51 |

"Solver" rows call `solve_fluctuation` on the same score. At one cause and horizon 1 the hazard fluctuation is a point fluctuation of the first visit's event. The harm is large only with few events, as in finding 1 (5 events), and was rated a blocker there.

**Fix.** Define a group as the scored rows that carry one reported mean:

- a rule: its followers; a stochastic policy: rows weighted by the policy's probability of the observed arm, with no inverse propensity;
- strata, and discrete modifiers of a working model: arm by stratum;
- a longitudinal working model: each regimen-by-horizon cell;
- hazards: each cause and followed regimen, over the visits up to each reported horizon. Resolve one scalar per horizon in the per-horizon solver, and the smallest in the one-step walk. The floor can then be far below a later common hazard, so repeat the runaway pilot at such a law.

Take the minimum with the arm floors. Correct "that is why groups are arms" in 2.3 and the total-bias sentence in 2.4. Add a test for a rule, a stratum and an early horizon.

### R2. Major: cell I has an arm whose control cannot fail

The control of cell I is the floor 1e-9, but its ratios come from 1-nearest-neighbour point fits. For the two-visit tree fits I ran `seq.py` in its tree mode with 1e-9 in place of the rule (n = 4,000, 40 draws). The SD ratios to .9995 are .87 and .96. The floor 1e-9 passes the 1.10 gate, so this arm cannot show the instability it is meant to detect.

**Fix.** Find a two-visit law where 1e-9 fails, for example 1-nearest-neighbour fits with a rare outcome, and pilot it. Otherwise report the tree arm without a gate.

### R3. Minor: the check on the one-step walk is not defined

2.4 says the condition applies "when they choose the state to report". `walk_curve` (`hazard.py:4132`) chooses no state under its default `iterate="last"`: it reports the last accepted step.

**Fix.** Say that a step above the initial loss is refused and halved, like a step that raises the score norm. For the separable fallbacks, say that only a state that meets the condition can become `best`. Also word the reason exactly: each maximum-likelihood step lowers the loss from a clipped start, so the iterated fit ends at or below the initial loss. A root of the same scores need not, which is why the check is a choice of root.

### R4. Minor: `solve_submodel` does not know the arms

Section 3 says `solve_submodel` (`:640`) resolves the pair from the observed arms. It receives the outcome, fit, submodel, weights and mask, but no treatment, rule or stratum. About 15 call sites would have to pass them.

**Fix.** Resolve at the call sites that hold the data, as 2.2 already says, and pass `floor=`.

### R5. Minor: the study classes miss hazard studies, and the .25 SE bound is not general

- These studies also run `survival_model="hazard"` and are not on the probe list: `separable_effects`, `longitudinal_calibration`, `continuous_time_longitudinal`, `boundary_node_ltmle`, `survival_dr_tmle`, `point_survival_curve` and `point_survival_curve_crossfit`. The class test reads arm means, but the floor acts on the hazard of one visit, and the shift adds up over visits.
- "An SE of .002 or more" holds for a binary outcome. A continuous outcome with small spread on a wide range has a smaller SE.

**Fix.** Classify on per-visit hazards and node means, and multiply the bound by the number of visits. State the bound for binary outcomes only. Probe a study when neither reading settles it. The 12 names on the probe list and the 3 R comparators are real studies. The judgement is sound for binary point studies.

### R6. Minor: a test that one draw cannot pass

The test for risks .00005 and .3 asks for the low arm "within .5 SE". One draw misses the truth by more than that most of the time.

**Fix.** Compare with the same draw at a floor of 1e-9, or use an exact law.

### Checked, no finding

- **Sizes.** The half-width at 4,000 draws is .0407 SD. The pass probability is .9999 at a bias of .05 SD and .968 at .08. In 2,100 fits, 10 runaways give a 99% upper limit of .96%, and 3 give .48%. The pass probabilities are .996 at a rate of .2% and .998 at 1 in 4,000.
- **Cell H.** 2,000 new draws at its law give a low-arm bias of -.011 SD under the rule and under 1e-9, and -.140 at .9995 (Monte Carlo error .022). The pilot's .29 SE was noise, and the cell can pass.
- **Budget.** A fit of cell D takes 1.3 to 1.4 s, so its two arms take about 3 CPU-hours.
- **Likelihood check on other routes.** `HazardState.from_hazards` clips the start, so its loss is finite. `walk_loss` uses the loss weight of a weighted walk and the quasi-binomial loss at a bounded node. The collaborative walk calls `solve_per_horizon`, and the backward walk calls `walk_curve`, so both inherit the check.
- **Cap and fixed hazard ceiling.** No route's floor can rise, and the clip above .9995 acts only on those still at risk.

Closed: 2, 3, 4, 5, 7, 10, 11, 12, 13. Closed except for the point named: 6 (R3), 8 (R2), 9 (R5). Not closed: 1 (R1).

## Remediation of the repeat review (rev 3)

All six findings are adopted.

| finding | change |
| --- | --- |
| R1 | 2.2: a group is the set of rows behind one reported mean, with the arms always included. Rows for rules, policies, strata, modifiers, stack cells and horizons. 2.4: one hazard floor per horizon. Pilot with a rare first visit: no runaway in 167 draws. Tests for each group; cell D gates horizon 1 |
| R2 | A 1-nearest-neighbour law over two visits does not fail at 1e-9 either (180 draws). The two-visit arm is now cell J, reported without a gate |
| R3 | 2.4: the one-step walk refuses and halves; the reason is worded for the maximum-likelihood steps |
| R4 | 3: call sites resolve the pair through one shared helper |
| R5 | 5.2: seven studies added, visits counted, the SE bound limited to binary outcomes |
| R6 | 4: compared with the same draw at 1e-9 |

## Second repeat review (rev 3)

**Verdict: amend then implement.** Counts: 0 blockers, 3 major, 2 minor. The definition of a group in 2.2 is right, and one floor per horizon can be built on the present code. The table still leaves out groups that the definition covers, and two gates of section 5.1 do not fit the new rule.

Plan read: rev 3, plans `19cb568b`. Code: `9d282be4`, read only. "Own group" is the smallest floor over the table's groups and the missing one. The outcome model is the truth and the propensity is a constant where the true one depends on the covariate, as in R1.

### S1. Major: three public fits still have a reported mean without a row

The helper of section 3 "builds the groups of 2.2", so a group that is absent from the table is not built.

- **Controlled direct effect** (`intermediate=`). The fit reports each arm's mean at each level of the intermediate variable (`tmle.py:3046`). Rows at the other level have a clever covariate of zero, but the solver gets `data.observed` as its mask (`tmle.py:10531`), so "the observed arms" pools the two levels. The set to use is `targeted_rows` (`direct_effect.py:365`).
- **Working model over regimens with a baseline modifier**, by recursion or by hazard. `RegimenMSM` evaluates its design on the baseline frame. The row for working models over arms splits by a discrete modifier. The longitudinal row does not, and neither does the hazard row, which `hazard_msm` uses.
- **Stochastic policy inside `LTMLE`.** "Followed" means a positive policy probability (`regimen.py:1083`), so a policy that rarely draws the common-outcome arm pools it with full weight. The point row weights by the policy. The `LTMLE` row does not. The hazard walk is safe where its groups also include the observed treatment levels.

Public fits, n = 200,000, common risk .3. Bias is in units of the mean reported SE:

| reported mean | truth | draws | plan's groups | own group | 1e-9 |
| --- | ---: | ---: | --- | --- | --- |
| untreated mean at intermediate level 0 | .00004 | 5 | **3.30, coverage 0** | .27 | .95 |
| modifier level 0 in a saturated `LTMLE` working model | .00004 | 5 | **4.46, coverage 0** | -.12 | -.14 |
| `LTMLE` policy that draws the common arm with probability .00001 | .00006 | 12 | **1.14** | .02 | -.03 |

In the first two rows the estimate is pinned at the plan's floor: .000127 in every draw, with an SD of 3e-7. These groups hold about 2 to 7 events, as in R1. The severity is major and not blocker because the general definition is already right and only its table is short.

**Fix.** Add rows for arm by intermediate level, and for regimen by horizon by level of a discrete baseline modifier (recursion and hazard). Weight the rows of a stochastic regimen by its cumulative policy probability (`cumulative_numerator`), with no inverse propensity. Add the three fits to the group test of section 4.

### S2. Major: cell D will fail its new gate at horizon 1

At n = 20,000 the untreated arm has 4.0 events at the first visit, and 1.6% of draws have none. The plan itself promises nothing below about 10. I simulated the first visit of that law, where the hazard fluctuation is a point fluctuation:

| n | untreated events | draws | untreated bias / SD, rule | 1e-9 | .9995 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 20,000 | 4.0 | 4,400 | **-.13** (error .015) | .01 | -.73 |
| 45,000 | 8.8 | 700 | -.04 (error .04) | -.01 | -1.68 |
| 60,000 | 12.0 | 900 | .03 (error .03) | .04 | -2.05 |

With 4,000 draws the gate needs an observed bias within .109 SD. At -.13 it passes about 1 time in 8. The size search cannot repair this, because more draws do not move a bias. The treated arm is fine at every size (.02 to .04).

**Fix.** Run cell D at n = 60,000, or raise its first-visit hazard until each arm expects at least 12 events. Update the budget. The .9995 control can then be required to fail at horizon 1 too.

### S3. Major: no gate covers the stability of the smaller floors

R1 lowers the hazard floor most where a rare first visit comes before common ones. Cell F has two constant-hazard laws and does not name its horizons. If it runs at the last horizon only, as the earlier pilots did (`hz11.py`, `sep.py`), the floor of rev 3 is the floor of rev 2 there. The new evidence is good but small: 0 runaways in 119 per-horizon draws and 48 one-step draws give 99% upper limits of 3.8% and 9.2%, against the 1% of cell F. No separable fit was run at such a law.

**Fix.** Add a law with a rare first visit to cell F, for example that of `early.py` (first hazard .001, later .05, horizons 1 and 4), with both hazard algorithms and the separable walk, under the same two gates. State the horizons of every law in F.

### S4. Minor: one record of clipped shares serves all horizons

`_bounded_records` (`hazard.py:4398`) computes one set of shares from one `HazardInputs` and stamps it on every horizon's record. With one floor per horizon it would report the shares at the wrong pair.

**Fix.** Say that shares are computed per record, at the pair that record stores.

### S5. Minor: the rule is not defined for the backward walk

`hazard_backward.py` gives `walk_curve` one panel per node. Later sub-nodes hold fractional events p/ρ on a fractional risk set ρ, and ρ sits in `loss_weight` together with the inverse-propensity weight (`node_panel`, `:610`). 2.2 excludes `loss_weights`, so it is unclear whether ρ counts.

**Fix.** State one pair per node panel, with weight wρ and without the inverse propensity.

### Checked, no finding

- **One floor per horizon.** `_target` (`hazard.py:4547`) solves each horizon from the same start and keeps only that horizon's slice. For free cells, clipping at the smallest floor and then at a larger one equals one clip, since `clip_logits` acts on each logit under an unchanged ceiling. The collaborative walk solves one regimen and horizon at a time through the same function.
- **Walks that move all horizons.** One-step, separable and `target_hazard_msm` each hold one state, so the smallest floor is the only consistent choice.
- **The one-step check** can be built: the initial loss is `losses[0]`, and a refused step uses the present halving.
- **ATT, ATC and shifts.** Their target weights are bounded by positivity relative to the arm, so the arm floor changes only the constant. They need no row.
- **Study names.** The seven added names are real studies.

Closed: R2, R3, R4, R5, R6. Closed except for the points named: R1 (S1, S2, S3).

## Remediation of the second repeat review (rev 4)

All five findings are adopted.

| finding | change |
| --- | --- |
| S1 | 2.2: rows for the controlled direct effect, modifiers of longitudinal and hazard working models, and weighted stochastic regimens. The definition decides over the table. 4: the three fits join the group test |
| S2 | Cell D raises the first visit's hazard five times: about 20 untreated events, and a simulated bias under .01 SD |
| S3 | Cell F names its horizons and adds a rare first visit for the per-horizon, one-step and separable walks, under the same gates. A new separable pilot has no runaway in 170 draws |
| S4 | 2.4: shares are computed per record |
| S5 | 2.2: one pair per node panel, with weight wρ |

## Third repeat review (rev 4)

**Verdict: amend then implement.** Counts: 0 blockers, 1 major, 2 minor. S1, S2, S3 and S4 are closed. S5 has a rule now, but the rule names a wrong group for one kind of public fit (T1).

Plan read: rev 4, plans `0b701a66`. Code: `9d282be4`, read only.

### T1. Major: the new row for the backward walk pools the arms of a stochastic policy

The row gives "one pair per node panel ... with weight wρ". A regimen with a known stochastic policy also takes this walk (`refuse_multinode_time_varying`, `hazard.py:5285`, admits it). Its panel holds every row whose observed arm the policy can draw. With weight wρ, a policy that rarely draws the common-outcome arm counts that arm in full. This is the third failure of S1, which rev 4 repairs for `LTMLE` only. The row for the other hazard walks is safe because it also has the observed treatment levels. This row has none.

Public one-step fit, n = 3,000, covariate after baseline, policy that draws arm 1 with probability .00001: the panel of node 1 has 1,513 rows of arm 0 and 1,487 rows of arm 1, all with nonzero weight.

Calculation at one node without later sub-nodes: n = 200,000, about 12 events in the rare arm, a risk of .3 in the other arm, true hazard, constant propensity, 60 draws:

| pair | mean floor | bias / SD |
| --- | ---: | ---: |
| the row of rev 4 (wρ) | 8.4e-5 | **-.79** |
| weighted by the policy too | 1.4e-5 | -.14 |
| 1e-9 | 1e-9 | -.12 |

The row also does not say that the pair is the smallest over causes and over the panel's reported horizons, although `walk_curve` moves them all at once. A pair pooled over all sub-nodes is dominated by later common events. The cost there is small: about .1 to .2 SD at 12 first-visit events, because fractional events make E large.

"The definition decides, not the table" does not repair this, because the row states an explicit formula. No test in section 4 covers the backward walk.

**Fix.** State the row as: per node panel, the smallest r over causes and over the panel's reported horizons, from the sub-nodes up to that horizon, with weight wρ times the regimen's cumulative policy probability at the node (`cumulative_numerator`), and no inverse propensity. Add a policy that rarely draws the common arm, with a covariate after baseline, to the group test of section 4.

### T2. Minor: cell F needs a step cap that no public fit offers, and one law has no hazard

- 5.1 caps the steps of the one-step and separable walks. `walk_curve` and `walk_separable` have `max_steps`, but `_target` (`hazard.py:4547`) and `target_separable` (`separable.py:1367`) do not pass it, and the estimator does not expose it. The pilot replaced the function (`early.py`).
- "In both arms" has no meaning in F, which has no control arm.
- The one-step law gives n = 1,000 and "a rare first visit" only. The pilot at that n used a first hazard of .003, not the .001 of the per-horizon law.

**Fix.** Name the cap (the pilot used 1,000) and say how the study sets it: a study-side wrapper, or an argument passed through in section 3. Give the first and later hazards of the one-step and separable laws.

### T3. Minor: two text errors

- 2.4 says "The SD at the last horizon moved by −4% to 2%", and now counts the 170 separable draws. `results.md` gives ratios of .98 and 1.03 for the common cause there, and 1.17 and 1.21 for the rare cause (at a twentieth of the rule). **Fix.** Report the separable ratios separately, with the rare cause.
- Section 4, group test: a comma is missing between "a rare modifier level" and "a rare first visit".

### Status of S1 to S5

| finding | status |
| --- | --- |
| S1 | Closed. The three rows name the right sets, and the anchors `targeted_rows` and `cumulative_numerator` are right. The three fits are in the group test |
| S2 | Closed. I simulated horizon 6 of the new law: 600 draws, about 183 and 39 events, risks .0124 and .0076. Bias / SD under the rule is between -.10 and .12 (treated) and between -.03 and .22 (untreated) in four blocks of 150 draws, with means -.01 and .09, and within .005 of the floor 1e-9. The .9995 control gives -1.25 to -1.58 for the untreated risk, so it fails as declared |
| S3 | Closed. The horizons are named, and the rare first visit is under the same gates for all three walks. T2 is about the text |
| S4 | Closed |
| S5 | Open in part: T1 |

## Remediation of the third repeat review (rev 5)

All three findings are adopted.

| finding | change |
| --- | --- |
| T1 | 2.2: the backward-walk weight includes the cumulative policy probability; the smallest pair over causes and horizons. 4: the case joins the group test, which closes it |
| T2 | 5.1: the two laws are named, and the public `step_size` replaces a cap on steps |
| T3 | 2.4 and 4: text corrected |

## Review of rev 6

**Verdict: amend then implement.** Counts: 0 blockers, 5 majors, 5 minors. The rule with the residual term, the hazard ceiling and the start-only clip are sound. What is missing is text and code around the start-only clip, the label rule, and two laws of cell F.

Plan read: rev 6, plans `3eb5e615`. Checker's findings: `independent-plan-review-check.md`, plans `1a9f98d6`. Code: `9d282be4`, read only. The numbers below come from the library's solvers with the pair and the clip after a step replaced, or from exact calculations on strata counts.

### V1. Major: with carried logits, a fit with no root reads as solved

2.2 says that with no event in an arm "the step has no finite solution, so the present failure classes and refusals stay". They do not. Today the clip after each step keeps the score open, and that is what makes `converged` false. Without it one Newton solve drives the arm to about 1e-12, the relative score falls under 1e-10, and the solver returns `converged=True, failure=None`. Public `TMLE`, iterative solver, one arm with only zeros:

| outcome | today | start only |
| --- | --- | --- |
| binary, n = 500 and 4,000 | not converged, `separation_suspected`, warning | converged, no failure, no targeting warning. The SE is still refused, by another check |
| cost, bounds 0 to 5,000, n = 4,000 | arm mean 2.5, SE .05, `separation_suspected`, warning | arm mean 8e-9, **SE 1.3e-10**, converged, **no warning** |

- **Riesz.** `route_failure` (`riesz/targeting.py:246`) returns early on `converged`. The pre-check skips a group whose outcomes are all equal. So the `separation_suspected` error of such a stage goes away and the interval is no longer withheld.
- **`LTMLE`** is safe for a node with one constant value: it stops before the solver, and both variants agree.
- **`bounds_pinned`.** `_classify` and `_classify_one_step` compare predictions with the pair. Without a clip after a step no prediction is pinned, so the text would be false. The one-step fit above gets this class while its score still falls.

The test of section 4 ("the failure text is unchanged") would fail on the design of section 3.

**Fix.** Section 2.2: "Before the first step the solver checks that the score has a finite root. A score column whose scored outcomes are all 0 or all 1 has none, and neither has a fit that ends with scored predictions at the guard of `logit`. Such a fit is `converged=False`, `separation_suspected`, whatever its score." Section 3, last row of the table: "`bounds_pinned` compares with the pair only when `every_step` is true, and with the guard otherwise." Section 4: add the arm with all-zero cost, and the same stage of a Riesz fit.

### V2. Major: the label rule misses the case that the residual term was added for

The rule reads `experimental` when a group has E < 10. In the contrast law of 2.3 each arm has thousands of events, but only a few rows disagree with the outcome model, and those rows carry the variance. Today the open score mostly keeps the label down. Rev 6 solves the score, so the label rises. Public `TMLE`, n = 20,000, P(Y = 1) = .00005 or .99995, true propensity .3 or .7 and fitted .5, 40 draws:

| | score solved | reads `supported` | coverage of the ATE |
| --- | ---: | ---: | ---: |
| today | 0 | .15 | .05 |
| rev 6 | 1.00 | **1.00** | **.62** |

The smallest E is about 3,000, so the rule never fires. At .0002 the coverage is .91 (propensity .3 or .7) and .82 (.1 or .9), 40,000 draws, with a floor of 1e-9 as well. So this is a lack of information and not a floor error, and a label is the right tool. The rule also does not say whether E is of y or of 1 − y when the ceiling moved a prediction.

**Fix.** 2.2: "A fit reads `experimental` when the pair moved a prediction in a group and one of these is under 10: E of y (floor moved), E of 1 − y (ceiling moved), or the effective number of residuals, (Σw²(y − Q)²)² / Σw⁴(y − Q)⁴." Section 4: this law as a label test.

### V3. Major: the one-step and separable laws of cell F never use the rule

r is at least 1/N for a group of N person-visits, and the check's own statement is that a group of 2,000 never gets under .0005. I computed the pair on the laws of F (two-fold trees, first term and residual term, 200 draws):

| law | draws where the floor is under .0005 | median floor |
| --- | ---: | --- |
| one-step, n = 1,000, first hazard .003 | **0** | .0005 |
| separable, n = 1,500, first visit a tenth | **.025** | .0005 |
| per horizon, rare first visit, n = 3,000 | .005 at horizon 1, 1.00 at 4 | .0005 and .00046 |
| per horizon, c = −5, n = 1,000 | .33 | .0005 |
| per horizon, c = −7, n = 4,000 | 1.00 | .00012 |

In the first two laws the "auto" fit is today's fit plus the likelihood check. Their gates cannot fail because of the floor. Those pilots divided the rule by 10 or 20, which the study does not. F decides whether the row stops (2a.4), and for these two walks it would decide on no evidence.

**Fix.** Use sizes at which the rule acts (40 draws each): one-step n = 8,000 with first hazard .0015 (floors .00034 and .00024), separable n = 6,000 (.00045 and .00017), per-horizon rare first visit n = 12,000 (.00023 and .00018). Or keep the sizes and gate the pilots' divided floor. State in 5.1: "each law of F has the pair under the cap in at least 95% of draws", and rerun the step-size pilot at the new sizes. The budget line changes with it.

### V4. Major: `OutcomeFloor` cannot express "clips the initial fit once"

Every solver call starts with `initial.shrunk(alpha)`. DR-TMLE hands the last targeted fit to the next call in each round and in both orders (`targeting.py:2221`, `:2244`, `:2312`, `:2334`, `:3408`, `:3453`), and C-TMLE's `apply` clips the start of every link of its chain (`ctmle.py:4875`). With the one object of section 3, (lower, upper, every_step), each of these clips again. That is the mechanism that moved `dr_slow_64k`. In a two-equation alternation (n = 20,000, risk near .01, 40 draws) 46% of rows end under the floor when the start is clipped once. Clipping at each call moves the arm mean by .034 SE on average, in one direction.

The other routes can be built as described: node arms, carried fits, the outcome-adaptive stack, mediation, the dose curve and EP. Mediation and the dose curve already clip the start only, and EP clips only the inputs of its regression.

**Fix.** Section 3: "The pair is applied where the initial fit enters targeting. A call that continues from a targeted fit gets `floor.continued()`, which clips nothing but the guard unless `every_step` is true. DR-TMLE's rounds, its closing pass and every C-TMLE link after the first use it." The test of a second call then belongs to these routes, not to a memorizing learner only.

### V5. Major: the exact test of 5.2 no longer clears cells from their outcomes, and its cost is not stated

The test is right for point and node fits. But rev 6 adds a second way to move: a clip after the start, whatever r is. The scan of the check cleared cells because r was at the cap, so its lists do not hold for rev 6. A clip after the step is common in ordinary fits at the cap: logistic models, risks of about 2% to 6%, n = 1,000 and 2,000, right propensity, 200 draws: 37% to 69% of draws. So a cell is cleared only by replaying every committed draw, which costs about as much as a rerun of the study, or it is probed. Neither is in the budget, and "any other cell" now covers most logistic studies.

Two conditions are also missing. In a hazard walk the ceiling must be at .9995 too. For C10 the start must not clip at .995 either: a start between .995 and .9995 moves without any step that clips.

**Fix.** 5.2: "r(y) and r(1 − y), and in a hazard walk the ceiling of 2.4, are at least the cap." 5.3: "no start and no step clips at .995". Add an order: first a cheap screen on a few draws per cell that counts clips after the start, then the replay only where it shows none and the cell is gated, and the 300 paired draws elsewhere. Give the CPU-hours of both, and say that the probe table is a floor and not the list.

### V6. Minor: a test in section 4 cannot pass

"Exact law with Y nearly fixed by W, with and without noise: the ATE is within .5 SE of the same draw at 1e-9." Without noise the residual is 0, the pair is 1e-12, and the error and the SE both follow the floor. n = 20,000: the two estimates differ by 184 SEs of the 1e-9 fit and by 184,000 SEs of the "auto" fit, although the ATE error is 3e-12.

**Fix.** Without noise, ask that the ATE is within 1e-9 of 0. Keep the .5 SE for the noisy law.

### V7. Minor: the numbers of cell K belong to another method

.91 and .12 were measured with a clip after every step. Under rev 6 (40,000 draws) the control gives .545 SD and the rule .082, the same as 1e-9. The control still fails and the rule still passes, but at 4,000 draws it passes with probability about .95, not .99. The .08 comes from few disagreeing rows.

**Fix.** Give the new numbers, and take 6,000 draws. The −.05 SD quoted for cell C is also from the clip after every step, so the size pilot must cover C.

### V8. Minor: the convergence gate of F can fail with equal shares

The gate asks for a one-sided 99% limit inside .02 at 2,100 pairs. If 10% of pairs disagree and the shares are equal, it passes 72% of the time, and 39% at 20%. The ".99 per law and gate" covers the runaway gates only. The laws at c = −5 and −7 gain converged fits, so they are safe. The one-step pilot showed .47 and .43.

**Fix.** The pilot of F reports the discordant share, and the size follows from it (about 5,400 pairs at 10%), or the margin is .05. Also say whether the .35 SD gate is on the estimate or on its 99% interval.

### V9. Minor: the person-visits at which the ceiling moves

2.4 says "about 26,000 person-visits per group". For a rare hazard √N log N = 2,000 gives 36,000. It is 31,000 at a hazard of .2 and 23,000 at .5.

### V10. Minor: text

- The only caller of `solve_stacked` is the blip prefix (`_prefix.py:616`). The table says "changed; one pair per component" for the first and "keeps its own margin" for the second. Say which pair the solver gets there, and whether it clips after a step.
- 2.2, Weights: "They never include the inverse-probability weight" now follows two sentences on clusters. "They" must be "The weights".
- `riesz/targeting.py:171` asks for a root inside the clip. With carried logits a root anywhere in (0, 1) is enough, so with the pair it can refuse a stage that the solve can solve. It must read the guard when `every_step` is false.

### The three changes beyond the check

| change | result |
| --- | --- |
| clip the start only | Right for bias and stability. V1, V4 and V5 are its consequences |
| ceiling from the first term of r | Sound. It is a limit that can only rise, and the unprotected contrast is named. V9 is a number |
| label at E < 10 | Right idea, wrong count for contrasts: V2 |

### Status of the checker's findings

| finding | status |
| --- | --- |
| B1 | Closed for the rule and 2.3. The label is open: V2 |
| B6 | Closed for a walk that returns its start: with no converged fit it fails the share gate even at today's 4% to 5%. V3 is new |
| B7 and C10 | The false bound is gone. The replacement needs V5 |
| Frequency weights | Closed. The formulas for E and both sums of squares equal those of repeated rows |
| Rows at a numeric bound | Closed. Cell L or withdrawal is stated |
| B2, B3, B4, M1, M3, M4, M5, M6, m1 | Closed |
| B5 | Closed for the bounded node. The empty arm is open: V1 |
| M2 | Closed. The diagnostics do not say when the guard sets the pair (nit) |
| Reach, items 1 to 11, and the study code | Closed, except the stacked solver: V10 |

## Remediation of the review of rev 6 (rev 7)

All ten findings are adopted, with the review's own tested fixes.

| finding | change |
| --- | --- |
| V1 | 2.2: a root check before the first step. 3: `bounds_pinned` reads the guard. 4: an arm of zero costs, also in a Riesz stage |
| V2 | 2.2: the label also counts effective residuals, and names the side. 4: the law as a label test |
| V3 | Cell F uses sizes at which the pair is under the cap in at least 95% of draws |
| V4 | 2.2: `floor.continued()` for DR-TMLE rounds and later C-TMLE links, with a test |
| V5 | 5.2: a screen, then a full replay or a probe, with a budget. The missing conditions are added there and in 5.3 |
| V6 to V10 | Text, the numbers and size of cell K, the margin of the share gate (.05), and the person-visits of 2.4 |

## Repeat review of rev 7

**Verdict: amend then implement.** The rule, the start-only clip and the hazard part stand. Three of the ten closings need new text: the root check (V1), the label rule (V2) and the list of continuing calls (V4). Counts: 0 blockers, 3 majors, 3 minors, 1 nit.

Read: plan rev 7, plans `29ddaa57`, diff against `3eb5e615`. Code: cleverly-tmle `36e56a91`, so X137 and X319 are in. The numbers come from the library's solvers with the clip after a step replaced by the guard, from row-level simulations of the rule, or from exact binomial limits.

| finding | status in rev 7 |
| --- | --- |
| V1 | Open. The check is wrong in both directions: W1. The `bounds_pinned` row is right |
| V2 | Open. In the law that it quotes, the label never fires when the outcome model is the true one: W2 |
| V3 | Closed for the rare first visits. One law of F still fails the 95% condition: W4 |
| V4 | Partly closed. Two DR loops and the reported C-TMLE fit are missing, and the pair is lost: W3 |
| V5 | Closed. The two causes, the test and the order are right, and so is 5.3 |
| V6 | Closed |
| V7 | Closed. At 6,000 draws and a bias of .082 SD cell K passes with probability .996 |
| V8 | Closed for equal shares: .997 at 20% disagreement. W6 for unequal shares |
| V9 | Closed |
| V10 | Closed |

### W1. Major: the root check refuses fits with a root and passes fits without one

The text gives two conditions. Neither is the condition for a finite root. Start-only solves, n = 4,000, the signed column built as A/g − (1 − A)/(1 − g), which has the sign pattern of ATT and ATC. "Column" is the first condition, "guard" the second:

| fit | finite root | column says none | what the solver returns |
| --- | --- | --- | --- |
| one signed column (ATT, ATC), all its scored outcomes 0, such as a stratum with no event | **yes** | **yes** | solved, smallest prediction 9.8e-4. False alarm |
| predictions equal to the outcomes, pair 1e-12 | **yes** | no | solved, at the guard. **False alarm** by "guard" |
| half the rows with Q = 0 and y = 0, pair 1e-12 | **yes** | no | the same false alarm (Newton solver) |
| intercept + A, no event in arm 0 | no | **no** | Newton: at the guard. One-step with `scaled_var`: **converged, smallest prediction 6.8e-8, not at the guard. Missed** |
| the same with a continuous modifier | no | **no** | one-step with `scaled_var`: **converged at 2.2e-5. Missed** |
| signed column, y = 0 where it is positive and 1 where it is negative | no | no | converged, caught by "guard" only |
| the only event of an arm has weight 0 | no | no, if weight-0 rows are read | caught by "guard" only |

- With a column of mixed sign, outcomes that are all 0 still give a root: the positive rows go down and the negative rows go up (`submodel.py:1069`, `_contrast_submodel` `:1179`).
- The second condition also contradicts section 4. The noiseless law must give an ATE within 1e-9 of 0, and its fit ends at the guard, so it would read `separation_suspected`. In-sample fits that memorize their rows would too.
- A node outcome outside [0, 1] can have no root with no outcome equal to 0 or 1.

**Exact condition.** Let H be the fitting columns, w the fitting weights, over rows that are scored, have w > 0 and have a nonzero row of H. A finite root exists if and only if some p with every entry strictly in (0, 1) solves HᵀW(y − p) = 0. This holds for every layout, for signed columns and for outcomes outside [0, 1]. One Newton step tests it: with p the current prediction, v = p(1 − p), s = HᵀW(y − p) and u = H(HᵀWVH)⁻¹s, the vector p + vu solves the equation, and it lies in (0, 1) when max|u| < 1. A fit with no root can never pass, and a fit with a root passes once Newton is near it.

```python
def finite_root(H, y, w, start, steps=40):
    keep = (w > 0) & np.any(H != 0, axis=1)
    H, y, w = H[keep], y[keep], w[keep]
    if not len(y):
        return True
    eta, w = logit(start[keep]), w / w.sum()
    loss = lambda e: np.sum(w * (np.logaddexp(0, e) - y * e))
    L = loss(eta)
    for _ in range(steps):
        p, q = expit(eta), expit(-eta)
        s = H.T @ (w * np.where(y > 0.5, (y - 1) + q, y - p))  # q, not 1 - p: 1 - p rounds to 0
        info = H.T @ (H * (w * p * q)[:, None])
        d = np.sqrt(np.diag(info))
        if not np.all(d > 0):
            return False
        step = np.linalg.lstsq(info / np.outer(d, d), s / d, rcond=1e-13)[0] / d
        u = H @ step
        solved = np.all(np.abs(info @ step - s) / d <= 1e-6 * np.max(np.abs(s / d)))
        if solved and np.max(np.abs(u)) <= 0.99:
            return True
        t = min(1.0, 20 / np.max(np.abs(u)))
        while t > 1e-10 and not loss(eta + t * u) <= L + 1e-13 * abs(L):
            t /= 2
        eta, L = eta + t * u, loss(eta + t * u)
    return False
```

It agreed with an exact linear program in 1,480 of 1,480 random small problems (1,081 with a root): signed, disjoint and overlapping columns, up to 3 columns, zero weights, fractional outcomes and outcomes outside [0, 1]. It also decided the cases above that I ran at n = 200,000 correctly: .01 to .06 s with a root, .65 s without. The linear program needed 31 s there.

**Fix.** Replace the two sentences of 2.2 by: "Before the first step the solver runs `finite_root` on the fitting columns, the fitting weights and the clipped start. If it finds no root, the fit is `converged=False`, `separation_suspected`, under every stopping rule. A prediction at the guard is no evidence. The check runs only when `every_step` is false, so an explicit number still gives today's fit." Section 3: the solvers that do not go through `fluctuation/` need it too: `_mediation_targeting.solve_tilt` (`:139`) and `dose_response.solve_fluctuation`. Section 4: add the ATT with a stratum with no event (solved), the noiseless law (solved), and intercept + A with no event in arm 0 under `targeting="one_step"`, `stopping="scaled_var"` (not solved).

### W2. Major: the label does not fire in its own law, and fires in ordinary cost fits

**It does not fire.** The rule asks that the pair moved a prediction. In the law of V2 the residual term puts the floor at about 1.2e-5·√K for K disagreeing rows in an arm, and the true prediction is .00005. So the pair moves nothing. n = 20,000, propensity .3 or .7 fitted as .5, 400 draws:

| P(Y = 1) and 1 − P | outcome model | coverage | rev 7 fires | fix below fires |
| --- | --- | ---: | ---: | ---: |
| .00005 | true | **.62** | **.00** | 1.00 |
| .00005 | fitted by W | .98 | 1.00 | 1.00 |
| .0002 | true | .94 | .00 | 1.00 |
| .0002 | fitted by W | .97 | .82 | 1.00 |

The .62 is the number that 2.2 quotes. Dropping the movement condition is not enough: with no disagreeing row in an arm all residuals are equal and small, the fourth-power count is n, and it is under 10 in only .66 of the draws. The test of section 4 says "with a prediction moved", so it would skip these draws.

**It fires falsely.** For a cost with a lognormal error of log-SD 1, bounds 0 to 1,000, a linear outcome model and n = 2,000, a prediction moved in every draw and the third count was under 10 in 35% of 60 draws, with E of y above 10 in all. The fourth-power count measures the tail of the residuals and not missing information. For the plain mean of 1,000 such costs, coverage is .974 in the draws with a count under 10 and .941 in the rest.

**0/0.** A group with no event is skipped for r, and nothing says that it counts for the label. Residuals that are all 0 give nan, and nan < 10 is false, so such a fit reads `supported`.

**Fix.** 2.2: "A fit reads `experimental` when, in a group, a scored initial prediction lies outside [cap, 1 − cap] and a count is under 10: E of y if it lies below, E of 1 − y if it lies above, and on either side the effective number of residuals. With e = y − Q over the group's scored rows and Q the initial fit before any clip, that number is (Σwe²)² / Σw²e² when all scored outcomes are 0 or 1, and (Σw|e|)² / Σw²e² otherwise. 0/0 reads 0. A group that r skips still counts." An unweighted binary fit then counts Σe². Tested: the table above, and 0 of 40 draws where only the residual count fires in each of eight ordinary laws (binary at 25% and 3% with forests or 1-NN, costs with log-SD 1, 1.5 and 2, half zeros, low noise). The condition reads the cap and not the pair, so fits inside [.0005, .9995] keep their label, as section 1 says. Section 4: use the true outcome model in the law at .00005 and drop "with a prediction moved"; add the log-SD 1 cost as a fit whose label does not change.

### W3. Major: calls that continue are missing, and the pair is lost for the report

The list in 2.2 names six DR-TMLE calls and "every C-TMLE link after the first". Two more loops and one more start continue from a targeted fit:

- `targeting.py:1195`, the tilt with a targeted mechanism (`solve_with_mechanism`): each round starts at `fluctuation.targeted`.
- `targeting.py:2674`, DR-TMLE with missing outcomes (`_solve_missing_outcome_reduction`): each round after the first starts at `targeted_q`.
- `ctmle.py:4377` and `:4382`: the production solve after the selection starts at the selected targeted fit (`targeting_outcome`), or at the derivative update. This is the fit that is reported, and it is not a link of the chain.

As written these clip again, which is the fault of V4. `targeting.py:1024` starts at the initial fit on purpose and must keep the pair.

`floor.continued()` returns a floor at the guard, and `Fluctuation` stores the floor it was solved with. DR-TMLE and C-TMLE report their last call. So `score_equations()` would show the pair 1e-12 and a share moved of 0, and the label rule would see nothing.

**Fix.** 2.2: "A call continues when its start is a targeted fit: the DR-TMLE calls listed, `:1195`, `:2674` after its first round, every C-TMLE link after the first (in the search, `apply` and `materialize`), and the C-TMLE production solve (`ctmle.py:4377`, `:4382`)." Give `OutcomeFloor` a field `clip_start`, which `continued()` sets to false while it keeps `lower` and `upper`. The counts and the share moved are computed once, where the pair is resolved, and travel with it. Section 4: run the "pass unchanged" test on these three routes, and check that a DR-TMLE and a C-TMLE fit report the pair and the label of their first call.

No other call clips twice or never: a carried fit follows the call that carries it, the fold solves and the alternation at `:1024` start afresh, and with an explicit number `continued()` changes nothing.

### W4. Minor: one law of cell F fails the plan's own condition

5.1 asks that every law of F has the pair under the cap in 95% of draws. The per-horizon law c = −5, n = 1,000 has it in 33% (200 draws, two-fold trees). At n = 2,000 it is 100%, with a median floor of .00030. c = −7 at 4,000 (.00012), the rare first visit at 12,000 (.00023 and .00018) and the one-step law at 8,000 (.00034 and .00024) are at 100%. I did not recompute the separable law.

**Fix.** Cell F: c = −5 with n = 2,000. Seeds 836 and 116 stay as tests at their own sizes.

### W5. Minor: "no interval" has no code, and a Riesz stage raises

`converged=False` does not withhold an interval in `TMLE`. An arm with cost 0 in every row gives today ey1 = 2.5 with the interval 2.43 to 2.57 and warnings. With carried logits it would be an interval of width near 0 at 0. The status that withholds, `constant_arm_cell_plugin`, held the interval for the binary outcome and not for the cost. In a Riesz stage `separation_suspected` is in `RAISED_FAILURES` (`riesz/targeting.py:42`), so the fit raises. The test of section 4 asks for a warning there.

**Fix.** Section 3: "A fit that fails the root check takes a status that withholds its interval, beside `constant_arm_cell_plugin` (`_inference_status.py:2019`)." Section 4: "In `TMLE`: not converged, with the warning and no interval. In a Riesz stage: `CleverlyError`, as today."

### W6. Minor: the share gate of F needs the difference too

The margin .05 is right for equal shares. At 2,100 pairs with 20% disagreement and a true loss of .04, the size of the loss in the old one-step pilot (.43 against .47), the gate passes 10% of the time. More pairs do not repair it cheaply: 90% needs about 26,000. The pilot reports only the share that disagrees.

**Fix.** "The pilot reports the difference of the converged shares as well. If it is below −.02 at a law, the gate or the law is settled before the declaration."

### W7. Nit: the exact test for hazard walks

"No step clips after the start" is not needed in a hazard walk, which clips after every step in both versions. Equal pairs and no likelihood refusal are enough. As written the test is only stricter and sends more cells to the probe.

### Checks with no finding

- The exact test for point and node fits: a fit with r at the cap on both sides and no clip after the start is the same in both versions, C-TMLE candidates and DR-TMLE rounds included. The screen can only send a cell to the probe, and a pass needs the full replay.
- 5.3: with no clip at .995 at the start or after it, every prediction lies in [.005, .995], so the pair .0005 changes nothing, given that r is at the cap. The exact test asks for that.
- Sizes: 10 of 2,100 has a 99% upper limit of .96% and 11 has 1.02%; 3 has .48% and 4 has .55%. The pass probabilities are .996 and .998 per law, .97 over five laws. Cells A, C, D, G and H: .9999 at .05 SD and .97 at .08 SD.
- The Riesz pre-check at the guard is the exact condition for disjoint columns.
- Not checked: whether the merged X137 and X319 code moves an anchor or a claim of 2.4. By their diff statistics they touch only `hazard.py` in the solver files.

## Remediation of the repeat review of rev 7 (rev 8)

All seven findings are adopted.

| finding | change |
| --- | --- |
| W1 | 2.2: the certificate `finite_root` replaces both conditions. 3 and 4: the solvers outside `fluctuation/`, and four tests |
| W2 | 2.2: the label reads the cap and not the pair, and counts residuals with the review's formula. 4: the true outcome model, and an ordinary cost |
| W3 | 2.2: every call that continues, and `clip_start`; the pair, the counts and the share moved travel with the floor |
| W4 | Cell F keeps c = −5 at n = 1,000, as its declared exception, and adds n = 2,000 |
| W5 | 3 and 4: a status that withholds the interval; a Riesz stage raises |
| W6 | 5.1: the pilot reports the difference of the converged shares |
| W7 | No change: the stricter test only sends more hazard cells to the probe |
