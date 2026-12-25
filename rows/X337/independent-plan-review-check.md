# X337: check of the independent challenge of the plan

Challenge: [independent-plan-review.md](independent-plan-review.md), of [plan.md](plan.md) rev 5 (`b87c480c`). Two checkers who did not write the plan read the findings, with simulations and real fits, and one of them did the part on reach that the challenge could not. Scripts: [evidence/check](evidence/check/).

**No blocker, five majors. Keep the plan and change the rule a little.**

- **B1, before code:** the claim about contrasts in section 2.3 is false. The repair is one more argument of the floor: the size of the residuals of the initial fit.
- **B6, before the study is declared:** a hazard walk that returns its start passes cell F.
- **B7, text:** the shift bound of section 5.2 is false, and section 5.3 treats C10 in another way than the rest of the plan.
- **New, one sentence:** counts passed as weights would no longer equal the refit.
- **New, text:** support rows measured at a numeric bound would claim the automatic one.
- **Worth a pilot before the solver work:** clip only the start, then carry logits.

## Part 1: statistics

Reviewed: [plan.md](plan.md) rev 5 (`b87c480c`; the text has not changed since). Review: [independent-plan-review.md](independent-plan-review.md), findings B1 to B6, M1, M5, M6, m1 and "A simpler method worth testing". Code: cleverly-tmle `9d282be4`. The checker did not write the plan. No library code of the row exists.

**No blocker. Two majors, B1 and B6.** B1 is right that small arm biases do not make a small contrast bias. The planned rule is no worse than today there, but section 2.3 claims more. One extra limit in the rule repairs it in every law tried. B6 is right that a walk that does nothing would pass cell F. The other findings are real in part and need sentences.

| # | finding | verdict | reviewer | here | known before |
| --- | --- | --- | --- | --- | --- |
| B1 | small arm biases, large contrast bias | confirmed, also with some outcome noise. Today is the same or worse. Not seen in smooth laws | blocker | **major** | partly: plan review 10 saw .77 SD but only .11 SE. The claim in reported SEs is new |
| B2 | the derivative and remainder argument | confirmed for the bound: the slope is 4 and 8, not .5. The conclusion for the stack holds by order | blocker | minor | no |
| B3 | the declared range still moves the estimate | confirmed, same shift today (.36 SE). Without any clip the range can move a fit by .6 SE | blocker | minor | no |
| B4 | the hazard ceiling stays at .9995 | confirmed: -5 SE at n = 50,000. Unchanged from today | blocker | minor (wording) | yes: 2.4 keeps it, but its reason is too strong |
| B5 | empty groups and bounded nodes | empty arm: not a defect. Bounded node: confirmed, the floor can be negative | blocker | minor | the empty group yes, the signed outcome no |
| B6 | cell F can pass a walk that does nothing | confirmed | blocker | **major**, before the study is declared | no |
| M1 | events in clusters, and weights | partly confirmed. The error is on the safe side for bias; the SD rose 8% | major | minor | partly: 2a.3 lists clusters as not tried |
| M5 | what the pilots measured | confirmed in part. The rerun with the planned groups agrees | major | minor | partly |
| M6 | gates and controls | partly confirmed: margins of B and E, and bias in I | major | minor | partly: H is stated in the plan |
| m1 | the power is per law | confirmed. The plan already takes a product over cells | minor | nit | partly |

## How it was checked

- "Now" is the pair .0005, .9995. "Plan" is section 2.2 with the two arms as groups. "Tiny" is 1e-9. All three use the library's iterative solver, with its pair replaced.
- Three variants were added:
  - **start**: the plan's pair clips the start only. Logits are then carried with no clip after a step.
  - **interior**: the review's method. Only exact 0 and 1 are moved, to the plan's pair. No clip after a step.
  - **residual**: the plan's rule with a second limit (see B1). It clips after every step, as the plan does.
- Bias is in units of the mean reported SE. "SD" is the SD over today's SD.
- Not run: any registered study, the suite, or the new variants on nodes over time or hazard walks.

## B1: contrasts

**The example reproduces through the public `TMLE`.** At n = 20,000 today gives an ATE of .00400 (188 SE) and the plan .00366 (188 SE). At n = 200,000 today gives .00400 and the plan .00087, both 596 SE. With no noise, error and SE both shrink with the floor, so the ratio says nothing about the floor: 1e-9 gives 186 SE for an error of 7e-9. This version alone is not a reason to change the plan.

**With outcome noise the finding matters.** Same law, P(Y = 1) = d at W = 0 and 1 - d at W = 1, true outcome model, propensity fixed at .5. Bias of the ATE, and its coverage:

| d | n | draws | now | plan | start | residual | tiny |
| ---: | ---: | ---: | --- | --- | --- | --- | --- |
| .00005 | 2,000 | 400 | 24.5, .08 | 24.5, .08 | 10.9, .09 | 1.2, .09 | 1.4, .08 (1,000 draws) |
| .00005 | 20,000 | 150 | 42.4, 0 | **38.8, 0** | 13.3, 0 | .78, .57 | .94, .58 (400 draws) |
| .0002 | 20,000 | 150 | 11.9, .02 | **10.3, .02** | 3.0, .28 | .33, .85 | .48, .84 (400 draws) |
| .001 | 20,000 | 150 | .09, .91 | .07, .91 | .06, .91 | .06, .91 | .13, .93 (400 draws) |
| .00005 | 200,000 | 20 | 114, 0 | **15.8, 0** | 4.3, .10 | .45, 1.00 | .45, 1.00 |
| .0002 | 200,000 | 20 | 38.7, 0 | .37, .90 | .36, .90 | .36, .90 | .36, .90 |

The low coverage of "tiny" at small d comes from having almost no events, not from a floor. The arm means are fine throughout: at most .6 SE under the plan.

**A natural law shows nothing.** The outcome follows expit(k(w + .3x)) with k = 4, 8 or 14, with 3% to 30% of predictions under .0005. The propensity is a fitted main-terms model that is wrong. Rows: n = 2,000 (400 draws) and 20,000 (150 draws), with a true and a fitted outcome model. Now, plan and tiny differ by at most .03 SE for the ATE. The harm needs many rows whose true risk is under the floor at one end or both, and a covariate that nearly decides the outcome.

**Label.** The public fit mostly reads `experimental` in these laws, because its score is not solved. Under the plan, 1 of 12 fits reads `supported` at d = .0002 (coverage .08), and 3 of 12 at d = .0005 (bias 1.8 SE, coverage .67).

**Why.** An arm's SE contains the spread of Q(W). That spread cancels in the contrast, so the contrast's SE can be far below m/√E. What does not cancel is the residual y - Q.

**Repair.** m/√E is the same number as RMS(y)/√n, with RMS the root mean square over the group's n rows. Use RMS(y - Q)/√n as a second limit. The reported variance of any contrast contains the squared weighted residual, so the bias is again of order 1/log E in the contrast's own SE. For a rare outcome the two limits are nearly equal, so stability should not change. It did not: SD ratios within .01 of the plan's with 1-nearest-neighbour fits and trees.

**Severity: major.** Section 2.3 states a false claim, and the resolver needs one more argument. Not a blocker: the plan is never worse than today, the law is narrow, and the label mostly warns.

**A law for a study cell.** True propensity .3 and .7, fitted .5, d = .0002, n = 100,000, 150 draws. ATE bias in SDs: 2.78 now, .91 under the plan, .12 with the residual limit and .12 at 1e-9 (error .08). In the .1 and .9 law even 1e-9 has a bias from too few events, so that law cannot pass a bias gate.

**Change.** Section 2.2: "r(y) = min(√Σw²y², √Σw²(y - Q)²) / (Σw · max(1, log E)), over the rows of the group, where Q is the initial fit before any clip. The first term is m/√E. The pair never falls under 1e-12." Section 2.3, Contrasts: "Small arm biases do not imply a small contrast bias, because the spread of Q(W) cancels in the contrast's SE. The second term covers this: the contrast's reported variance contains the squared weighted residual." Section 3: "the resolver also takes the initial fit." Section 5.1, cell K: "binary, P(Y = 1) = .0002 or .9998 by a binary covariate, true outcome model, propensity .5 where the truth is .3 or .7, n = 100,000; gate as A, on the ATE; control: the rule without the residual term. The size pilot confirms the law first."

## B2: the derivative

**The bound in 2.3 is wrong.** It says that the slope of the estimate in the floor is at most P(Q < floor). In the B1 law that share is .5. The slope is -4 and 4 for the two arms and 8 for the ATE, also with noise of .0001. The step that solves the score adds the rest.

**The conclusion holds for one group's mean.** The slope is bounded by a constant that depends on the weights. The floor's own error is of order r/√E, which is 1/(√E log E) of the mean's SE. So the outcome-adaptive stack may drop this term. The clip indicators that it already differentiates stay. The review's list of conditions is the usual list for the estimator and is not specific to the floor.

**Severity: minor.** A wrong constant in an argument whose result stands.

**Change.** Section 2.3: "The derivative of the estimate in the floor is at most a constant times P(Q < floor). The constant depends on the ratio of the true to the fitted weights, because the fitted step answers the clip; it was 8 for a contrast in the review's example. The floor's own error is of order r/√E, so the product is still of smaller order than the SE of the group's mean. This is an argument by order, not a theorem for every composition."

## B3: the declared range

**Reproduced.** Y = 10W, n = 2,000, untreated mean: 4.96 with an upper bound of 20 and 4.92 with 40, a shift of .36 SE. **Today gives the same numbers,** because the cap binds. The residual limit gives 5.00 for both. "Start" moves by .35 SE.

**Cost laws** (fitted outcome model, wrong propensity, range doubled, largest shift in SE over all draws and the three estimates):

| n, range | draws | now | plan | tiny |
| --- | ---: | ---: | ---: | ---: |
| 2,000, 300,000 | 100 | 1.65 | .008 | .008 |
| 5,000, 300,000 | 100 | 2.25 | .006 | .006 |
| 5,000, 1,000,000 | 100 | 6.92 | .002 | .002 |
| 50,000, 1,000,000 | 20 | 15.7 | .002 | .002 |

**The curve itself depends on the range.** For an outcome of mean 5 with bounds 0 to 10 or 0 to 20, a poor outcome model and no clip, the ATE moves by a median of .02 SE at n = 500 and .04 at n = 5,000, and by at most .50 and .61 SE. So "no effect" in section 9 is false, and the .01 SE test holds only for an outcome that is small on its range.

**Severity: minor.** Two sentences and the law of one test.

**Change.** Section 9: "After the fix the floor no longer follows the declared range, except where the cap binds. The logistic curve still depends on the range." Section 4: "doubling the declared upper bound, on a cost law whose mean is under 2% of the range, moves the estimate by less than .01 SE. A second test scales the outcome and its bounds together and expects the same estimate to rounding."

## B4: a hazard near 1

**Confirmed.** Public one-visit hazard `LTMLE`, true hazard, constant propensity, n = 50,000, 12 draws:

| true risk | ceiling | bias, treated and untreated | coverage | converged |
| ---: | --- | --- | --- | ---: |
| .999873 | .9995 | -4.7, -5.7 | 0, 0 | 0 |
| .999873 | 1 - 1e-9 | -.1, -.3 | .92, .92 | 1.00 |
| .999618 | .9995 | -1.0, -1.1 | 1.00, 1.00 | 0 |
| .999618 | 1 - 1e-9 | -.1, .3 | 1.00, .75 | 1.00 |

**The plan changes nothing here,** and says so. The fit did not converge in any draw. Section 2.4 gives a true bound (.0005 of those at risk) but does not say that it can be many SEs. Section 1 promises a ceiling "on every route".

**Severity: minor.** The same defect as today, not claimed as fixed. A ceiling by the rule may work now that the likelihood check exists: the plan review saw no runaway in 51 draws.

**Change.** Section 1: "The hazard walks get the floor only. Their ceiling stays at .9995." Section 2.4: "The clip moves the risk by at most .0005 of those still at risk. That can be several SEs when a visit's hazard is above .9995 (-5 SE at a risk of .99987 and 50,000 rows). It is a limit of this row, as today, and the hazard page says so."

## B5: empty groups and bounded nodes

**An arm with no event is handled.** The public `TMLE` returns a point estimate of .0005 for that arm, records `separation_suspected`, warns, and gives no SE. The hazard and recursion `LTMLE` hold the cell at 0 and give no SE. The plan changes none of this. The point estimate can only move closer to 0.

**A bounded node breaks the formula.** With bounds (.2, .8) the outcomes become -1/3 and 4/3. In one draw with a risk of .19 the followers have a scaled mean of -.006 and E = .09, so r = -.021 and the floor is negative. A single group like this never reaches the solver, because the root check refuses it (`bound_excludes_data`). In a node with several groups one such group would remove the floor for all of them. The same quantity written as √Σw²y² / Σw is positive for any sign: it gives .021 here, so the cap applies. Public fits with `node_bounds` read `experimental` today.

**Severity: minor.** One formula, on an experimental option.

**Change.** Section 2.2: "This form of r (see the change under B1) stays positive for the signed outcomes of a bounded node." Section 4: "a node with bounds (.2, .8) and one group whose scaled mean is negative: the pair is the cap." Also in section 4, on the arm with no event: "the SE stays refused and the failure text is unchanged."

## B6: what cell F gates

**Confirmed.** Cell F gates runaways only. Returning the initial hazards gives no runaway and reports no convergence, so it passes. Cells D and E gate bias, SE and coverage for the per-horizon walk. **No cell gates anything else for the one-step and separable walks,** and their convergence was as low as 4% in the pilots.

**The primary separable walk** starts `best` from its last state, which was accepted by score norm only (`separable.py:1213` to `:1250`). The plan's sentence covers the fallbacks. The test in section 4 ("report no state with a loss above its start") would catch it. In 24 walks with trees and a rare first visit, no reported state was above its start, and all ended in a fallback.

**Severity: major, before the study is declared.** The cell that decides whether the row stops (2a.4) cannot tell a working walk from one that does nothing.

**Change.** Section 5.1, cell F: "Also gated, on the same draws: the converged share is not lower than at .9995 by more than .02 (one-sided 99% limit), and the SD-scaled difference of the mean estimate from .9995 at the last horizon is inside ±.15. A fit that raises or returns no estimate counts as a runaway. A walk that returns its start must fail the cell." Section 2.4: "The initial loss also limits the primary separable walk: its last state is the first best state only if it meets the condition; otherwise the start is."

## M1: clusters and weights

- **Direction.** Fewer independent events make the true SE larger than m/√E. So the bias in SE units is smaller than the plan says, not larger. The cost can only be stability.
- **Clusters of 20 with one shared outcome** (n = 20,000, about 3 event clusters in the low arm, 47 draws). 1-nearest-neighbour: SD 1.08 under the plan and 2.29 at 1e-9. With the true outcome model all floors agree to .02 SE. The low arm's bias with 1-nearest-neighbour was .76 naive SEs, against .45 today. Those SEs ignore the clusters and are about a fifth of the SD.
- **Weights.** The library's weights are sampling weights. One row of weight 100 is one event, so E = 1 is right. Repeated rows are another design.

**Severity: minor.**

**Change.** Section 2.2, Weights: "The weights are sampling weights, so E counts rows and not the people they stand for. With clusters E can exceed the number of independent events. The floor is then lower than needed. That is safe for bias and can cost stability: the SD rose by 8% with 3 event clusters." Section 2a.3: move clusters to the inputs tried, with that number.

## M5: what the pilots measured

- **Right:** `gain.py` pools the arms, and `results.md` does not say so for that table. The hazard pilots pool the arms, and `results.md` says that. `learn.py` uses the linear fluctuation, also stated.
- **Rerun with the planned groups.** Six cost and binary laws, 60 to 200 draws. Low arm: -7.5 now and -.10 under the plan (cost to 1,000,000, n = 5,000); -23.3 and -.39 (n = 50,000, where 1e-9 also gives -.39); -28.0 and -.07 (low noise). Binary, risks .0001 and .02: -.88 and -.11. The conclusions stand.
- **`h1.py` returns 0 for an arm with no event.** That is what the library does in a hazard walk, so it is not a gap.
- **`arms.py` starts every run at seed 0.** Two blocks have 26 draws and different ratios (1.093 and 1.138), so they were not the same draws. The seeds are not recorded.
- **Constants chosen on the pilots.** True, and normal. The study draws are new.

**Severity: minor.**

**Change.** `results.md`: "`gain.py` pools the arms. With the arms as groups the low-arm biases are the same to .1 SE." Section 5.1: "The rule, the slack, the step sizes and the gates are frozen in the declaration. Study seeds do not overlap pilot seeds. A later change of the rule needs new draws."

## M6: gates

- **B and E** name no margins. They need them in the declaration.
- **I** gates an upper SD ratio only. An estimate that shrinks could pass. In the laws here without clusters, the plan's bias differed from today's by at most .16 SE.
- **H** is honest in the plan, and the pooled control is a test with a required miss of 1 SE. That is enough.
- **The unbounded gamma** does not matter. In cell A the range is at least 27 times the largest mean, so the tail is about e^-100. In `gain.py` at 300,000 it is about 1e-6 at the most extreme covariate value.
- **Joint power.** The plan multiplies cells whose estimates are correlated. A union bound is safe.

**Severity: minor.** All of it can be settled in the declaration.

**Change.** Section 5.1: "B and E use the harness's standard SE-ratio and coverage margins, written out in the declaration. A failed fit counts as a miss. I also gates the difference in bias from .9995: inside ±.25 of its SD. The family's pass probability is 1 minus the sum of the cells' failure probabilities."

## m1: the binomial statement

The figures reproduce: upper limits .96% and .48% for 10 and 3 of 2,100, and pass probabilities .9960 and .9979. Over five laws and both gates the union bound is .969. The plan already sizes the study on all gated cells.

**Severity: nit. Change.** Section 5.1, Sizes: after "above .99", add "per law and gate (.97 over the five laws together)".

## The simpler method

**As the review states it, it fails.** "Interior" keeps small predictions that are not exactly 0. A blend of a learner that memorizes with .1% of a logistic model has no exact 0, but is just as unstable. Low arm, risk .005, n = 4,000, 100 draws (150 for "residual"), right propensity:

| outcome model | plan: SD, converged | tiny | interior | start | residual |
| --- | --- | --- | --- | --- | --- |
| 1-nearest-neighbour (all exact 0 or 1) | 1.00, .61 | 2.18, 1.00 | 1.01, 1.00 | 1.01, 1.00 | 1.00, .59 |
| the same, blended | 1.00, .65 | 1.64, .99 | **1.64**, 1.00 | 1.01, 1.00 | 1.00, .63 |
| unpruned tree | 1.00, .60 | 2.38, .99 | 1.02, 1.00 | 1.02, 1.00 | 1.00, .54 |
| the same, blended | 1.00, .60 | 1.48, 1.00 | **1.48**, 1.00 | 1.02, 1.00 | 1.00, .55 |

The interior rule would fail cell I (limit 1.10) for blends, and the default learner library is a blend.

**One part of it is good: no clip after a step.** "Start" keeps the plan's floor for the starting values and carries logits after that.

- It solved the score in all these fits. The plan's rule solves it in 55% to 65%, as today, and in 20% to 36% at a risk of .001.
- Its SD is within 2% of the plan's at a risk of .005 and within 3% at .001 (25 draws).
- On the plan's bias cases it matches the plan to .02 SE, except the arm with 7 events (.18 against .05 SE, 100 draws).
- In B1 it cuts the ATE bias by about 3 times. It does not remove it. The residual limit does.
- Both together were as good as the better one in each case tried.

**What it needs.** With no event in an arm the step has no finite solution, so the present classification must stay. The hazard walks were not tried without the clip. They run away, so they keep it.

## Answers

1. **Is the plan's rule at least as good as today's floor in every case tried?** For bias, yes: equal in the exact B1 and B3 examples and in smooth laws, and far better on cost and rare outcomes. The one exception is the clustered memorizing learner (.76 against .45 naive SEs). For stability it costs a little: up to 6% more SD (trees, risk .001, 25 draws) and 8% with 3 event clusters.
2. **Does the simpler method work better?** Not as stated. It is as unstable as no floor for blended learners. The floor on the start with carried logits is better than the plan in convergence and equal elsewhere.
3. **Recommendation: change the rule, keep the plan.** Add the residual limit now. Test "start only" before the solver work, for the point and node regressions, and keep the clip in the hazard walks. The pilot is the scripts of this check plus one two-visit law and cell D's hazard law with the residual limit: about 1 to 3 CPU-hours, against the 30 to 45 of the study. If it fails, the plan's clip after each step stays, and only the residual limit is added.

---

## Part 2: library, reach and published studies

Reviewed: plan.md rev 5. Challenge: findings B7, M2, M3 and M4. Code: cleverly-tmle `9d282be4`. The checker did not write the plan. No library code of the row exists, so "the rule" below means the plan's pair put into today's solvers by a probe script.

**No blocker. Three majors, all repaired by text in the plan.**

- **B7, major:** the shift bound in section 5.2 is not a bound on the estimate. In one registered cell, single fits move by up to .58 SE, although no initial prediction is clipped in the draws where that was recorded. A sharper and exact test exists, and it settles most studies without a probe.
- **Fast weighted bootstrap (new), major:** as written, the rule breaks its documented equality with a refit. The margin differs by a factor of 1.5 to 1.6.
- **Rows measured at a numeric bound (new), major:** C10 is not the only such row. G27, G39.ltmle.tau2, tau3 and tau5 also rest on cells at 1e-4 or 1e-5.
- M2, M3 and M4 are right in part and need one sentence each.

| # | finding | verdict | reviewer | here | known before |
| --- | --- | --- | --- | --- | --- |
| B7 | the retention procedure can certify the wrong estimator | partly confirmed: the bound and the C10 rule are wrong. No verdict was found that would flip | blocker | **major** (text) | partly: the plan has the classes, and says that "unaffected" is never read off a sample |
| M2 | a second floor in the logit | confirmed in the code, no effect at realistic ranges | major | nit | no |
| M3 | C-TMLE selection and replay need more than a stored pair | partly confirmed: the storage is not specified. One pair per branch is enough | major | minor | partly: the plan names `ctmle.py:4875` |
| M4 | a number no longer reproduces the old fit | confirmed for the mechanism margins. The support-bound part is not a defect | major | minor | no |
| new 1 | frequency-weighted bootstrap | defect of the plan as written | not raised | **major** (one sentence) | no |
| new 2 | other registered rows at a numeric bound | gap in the plan | not raised | **major** (text) | no |

## How it was checked

- **Scan:** one draw per cell for 221 of the 241 study folders, with every clip counted and the smallest r of the rule computed. 2,372 of 2,481 cells gave a fit; the rest timed out, needed a missing package or failed. Twenty folders on routes without this clip were skipped by name.
- **Paired fits:** today's pair against the rule on the same draw, 2 to 14 draws a cell, in the cells that the scan marked as able to move.
- **Limits of the scan:** one draw. Groups are read from the score columns, or by cause, observed level and horizon for hazards. Policy weights are ignored. It finds cells that move. It does not prove that a cell never moves.
- No registered study was run. The full suite was not run.

## B7: retaining registered evidence

**The bound is wrong.** Section 5.2 bounds the shift by .0005 times the share of rows whose prediction starts under the floor. But every later step clips again, and DR-TMLE alternates between equations, each from the last targeted predictions. In `projection_methods`, cell `dr_slow_64k` (n = 64,000, wrong outcome model, slow propensity), a large step along the second covariate sends a few rows to 0 or 1:

| draws | predictions clipped at the start | mean shift, intercept; slope | largest shift |
| ---: | --- | --- | --- |
| 11 study draws | not recorded | .04 SE; .06 SE | .58 SE; .50 SE |
| 8 fresh draws | no row in any draw | -.05 SE; -.05 SE | .39 SE; .35 SE |

- By the plan's formula the shift in the fresh draws is 0.
- Rerunning today's floor against itself gives 1e-12 SE, so the shift is real. It comes from the outcome fits only. The number of alternations changes too (102 solves against 68 in the worst draw).
- The verdict does not flip: these cells are controls with biases of -1.34 and -1.00 SD.
- This cell has n above 10,000, so the plan would probe it. The theory sentence is still false as written.

**A sharper test is exact.** The rule equals today's pair whenever r is at least .0005 in every group. The fit is then identical in every draw, wherever its predictions lie. For an unweighted binary outcome:

- a group of at most 2,000 rows never has r under .0005;
- a mean near .5 needs about 22,900 rows, and a mean of .05 about 6,100 rows, before r falls under it.

A fit can move only if r is under the cap **and** some step clips. Almost all registered cells fail the first condition.

**Size elsewhere.** Outside `dr_slow_64k`, the largest shift in any paired fit was .003 SE, and the SE changed by less than .01%.

**C10.** 6 of the 11 cells that ran clip at .995 in the first draw, so they move, and by the plan's own rule they rerun. The shifts are at most .003 SE (2 to 4 draws). The sentence "a cell whose fits are all identical … stands" contradicts "unaffected is never read off a sample of draws": 300 identical draws still allow a rate of moved draws of 1% (95% upper limit), and a rate of .5% is missed 22% of the time. For C10 the exact test must use .995: r is far above .0005 there, so "auto" is the pair .0005, and a cell is identical only if no step clips at .995.

**Hazard walks need one more condition.** Section 2.4 adds a likelihood check. It can change a fit whose pair does not change. The scan did not test it.

**Severity: major.** The plan would keep evidence on a bound that is false, but the repair is text, and no flipped verdict was found.

**Change.** Replace the judgement in 5.2: "A cell is *unaffected* if r is at least the cap in every group for every committed draw, which can be computed from the outcomes alone, and, in a hazard walk, if the likelihood check never fires. Every other cell is probed with paired fits, whatever its n. The clip acts at every step and every alternation, so the share of initial predictions under .0005 bounds nothing. A probed cell recomputes each gated statistic (bias, SE ratio, coverage, control) with the paired shifts, and stands only if every verdict holds at the unfavourable end of its interval." In 5.3: "A C10 cell stands only if no step clips at .995 in any committed draw. Otherwise it reruns."

## M2: the logit guard

`utils/bounds.py:82` clips at 1e-12, so a margin of 1e-14 becomes 1e-12. Cost outcome, n = 5,000, arm means near 1,331 and 1,947: the estimates are the same for declared ranges from 1e6 to 1e11. They move by .03% at 1e12 to 1e13, and are wrong only at 1e15.

**Severity: nit.** It takes a range about a billion times the mean.

**Change.** "The resolver returns max(r, 1e-12), the guard of `logit`, and the diagnostics say when that guard sets the pair."

## M3: C-TMLE selection and replay

- **Point C-TMLE.** `_Selector.target()` returns the fit and epsilon only. `apply` (`ctmle.py:4847` to `:4875`) clips twice with the estimator's own `alpha`, and `_Recipe` (`:1995`) and `materialize` (`:4959`) replay it without a pair. The plan's row for `:4875` states the right principle and no place to store the pair.
- **One pair is enough.** The pair depends on the outcomes, weights, arms and rows, not on the propensity candidate. So each branch (a fold's training rows, or all rows) has one pair for all its candidates.
- **Cost of a mismatch.** With one event in the low arm, a replay that keeps the old margin gives .0001005 where the solve's pair gives .0001095, a tenth of an SE.
- **Longitudinal C-TMLE.** `_HazardSelector` (`collaborative.py:1327` to `:1369`) builds its start once from all rows. A pair per branch and horizon needs the unclipped hazards. The leak that the review fears is overrated: today's start already reads all rows. The replay recipes (`longitudinal/estimator.py:1831`, `:14783`) hold a numeric `alpha`.

**Severity: minor.** The principle is in the plan. The place is missing.

**Change.** "The selector resolves one pair per branch from that branch's training rows, keeps it, and uses it for every candidate, for `apply` and for `materialize`. The hazard selector keeps the unclipped hazards and clips them per branch and horizon. The replay recipes store the setting ('auto' or the number) and resolve it on their own rows."

## M4: explicit numbers

`longitudinal/drift.py:224` to `:237`, `:774` and `:803` to `:812`, and `_mediation_targeting.py:920`, read the user's `alpha` for the propensity margins. The plan fixes these at .0005. With `submodel_alpha=.995`, today's fit is then not reproduced. `SurvivalDRTMLE`, n = 2,000, steep propensity:

| setting | risk a1 (SE) | risk a0 (SE) | difference (SE) |
| --- | --- | --- | --- |
| .995, as today | .24848 (.02520) | .24373 (.02851) | .00475 (.03782) |
| .995, mechanism margins at .0005 | .24884 (.02516) | .24629 (.02627) | .00255 (.03617) |

`_weight_families.py:403` to `:424` is not a defect: the note and the bound read one variable, so the change that the plan names covers both.

**Severity: minor.** Only a non-default number is affected, and such a fit reads `experimental`.

**Change.** "The mechanism margins are 1 − `submodel_alpha` when a number is given, as today, and .0005 under 'auto'. A test checks that a number gives today's fit bit for bit on every route."

## Reach: what the plan does not name

| # | place | what is there | severity | change |
| --- | --- | --- | --- | --- |
| 1 | `longitudinal/frequency.py:593` to `:600` | the bootstrap passes counts as weights and promises the result of a refit on repeated rows | **major** | "Bootstrap counts are frequencies: with counts c, E = (Σcwy)² / Σc(wy)²." |
| 2 | registered rows at a numeric bound: `canonical_ltmle_repeated.py:153` (.9999, row G27), `canonical_mtp_pricing.py:126` and `canonical_mtp_pricing_censored.py:113` (1 − 1e-5, rows G39.ltmle.tau2, tau3, tau5), `canonical_mtp_policy_variance.py:336` (1 − 1e-5) | the longitudinal key never records the bound. The licence of `wald_policy` on G39.ltmle.tau2 and tau5 rests only on fits at 1 − 1e-5 | **major** | "Each row that cites a cell at a numeric bound either gets a cell at 'auto' or says which cells were measured at the number. `wald_policy` on G39.ltmle.tau2 and tau5 needs a cell at 'auto', or it is withdrawn." |
| 3 | `longitudinal/_prefix.py:82`, `:605` to `:608` | the blip prefix clips at its own 1e-3 of a range padded from the data, then calls the stacked solver | minor | "The blip prefix keeps its own margin; the pair does not apply on its padded range." |
| 4 | `estimators/ctmle.py:2333`, `_oat_stack.py:195`, `:1051`, `_support.py:2668` | `float(alpha)` or `Fraction(alpha)` fails on "auto" | minor | add to the route table, beside `joint.py:723` |
| 5 | `methods.py:776` to `:782`, `:3995`, `tmle.py:2620`, `longitudinal/estimator.py:12627` | validators `.5 < alpha < 1` reject "auto" | minor | add to "Settings" |
| 6 | `_support.py:2912` to `:2917`, `:4108`, `:4215` to `:4235`, `:4515` to `:4528` | compare with .9995, and nearest-row text for a numeric bound | minor | add to "Support key" |
| 7 | `drift.py:224`, `:774`, `:803` | see M4; the plan names `:813` only | minor | as M4 |
| 8 | `_pooled_targeting.py:251` | a caller of `solve_submodel` outside `estimators/` | minor | add to the call sites |
| 9 | `tests/unit/test_support_rows.py:1043`, `test_support_key.py:1029` | pin that only the derivative rows have a non-default bound | minor | "These two tests change with the key." |
| 10 | user text and docstrings: `longitudinal/estimator.py:7162`, `:12223`, `methods.py:840`, `:3955`, `tmle.py:1816`, `blip.py:830`, `drift.py:1594`, `collaborative.py:1824`, `utils/bounds.py:93`, `_support.py:954`, `_support_rows.py:103`, `ctmle.py:883` | state .9995 or one numeric bound | nit | the final search covers them |
| 11 | docs: `method-evidence/ctmle-derivative.md:42`, `method-evidence/hazard-time-varying-multinode.md:44`, `method-evidence/mtp-pricing.md:159`; `collaborative-tmle.md:1156`, where the plan says `:1150` | state the bound | nit | add to section 7 |

**Item 1 in numbers** (margin from counts read as weights, against the refit on repeated rows): 1.167e-4 against 7.5e-5 (n = 20,000, risk .001), 2.111e-4 against 1.328e-4 (n = 20,000, risk .01), 3.894e-4 against 2.556e-4 (n = 50,000, risk .3). Read as frequencies, the two are equal. The code's guard uses a replicate with all counts 1, so it cannot see this.

**Cache keys and saved fields.** No cache key holds the setting. The saved fields are `TargetingSpec.alpha`, the node arms' `_Step.alpha`, `_HazardReplay.alpha`, `_LongitudinalReplayRecipe.alpha`, `HazardInputs.alpha`, `SeparableInputs.alpha`, and the estimators' `alpha`, `submodel_alpha` and `targeting["alpha"]`. No migration is needed: the project keeps no compatibility.

## Reach: study code with the old margin written in

The plan names three R comparators. These are missing:

| file under `tests/studies` | what happens |
| --- | --- |
| `_mediation_static_law.py:1010`, `:1031`, `:1137`; `_mediation_incremental_law.py:403`, `:432`, `:484`; `mediation_incremental_btilt.py:174`; `_learned_rule_law.py:291`, `:536` | pass the estimator's setting into a private target function: these fail on "auto" |
| `mtp_pricing_own_curve.py:59`, `mtp_boundaries_own_curve.py:56`, and through them `mtp_pricing_censored_own_curve.py` and `mtp_tail_size_common.py` | private curves with a fixed bound, compared with the library to 1e-8 in unit tests |
| `oat_parametric_quadrature.py:35`, `oat_multi_arm_quadrature.py:37` | population values at a fixed floor. Under "auto" the floor goes to 0 in the limit |
| `separable_effects_law.py:222`, `deep_ltmle_stack_screen.py:668`, `long_horizon_mutations.py:42`; `tests/canonical/ctmle_sequences/preflight.py:86`, `tests/canonical/option_fixtures/parity.py:295` | pass a number: they need the pair from it after the signature change |

**Not a problem:** `long_horizon_reference.py:67` and the R adapters `long_horizon_lmtp_adapter.R:20` and `ltmle_horizon_adapter.R:26` hold [5e-4, .9995] only to check that no prediction would be clipped. The floor can only fall, so the check stays valid. Leave the R files alone, because their hashes are gated.

**Change.** "Study code that recomputes the library's targeting takes the pair from `resolve_outcome_floor`, or passes the number it was measured at. The implementation lists each such file."

## Reach: registered studies

**Not named by the plan, and able to move** (a clip, and r under .0005, in the scan):

| study folder | cells able to move | largest shift found |
| --- | --- | --- |
| `projection_methods` | `dr_slow_64k` | .58 SE (above) |
| `ltmle_repeated` | 3 of 15 | none beyond rounding in 6 draws a cell |
| `cumulative_bound_rate` | 2 of the 2 that ran | 6e-6 SE |
| `learned_regimen_ltmle_three_node_adaptive` | 1 of 2 | 2e-6 SE |
| `blip_projection` | 1 of 15 | none beyond rounding |
| `mtp_pricing`, `mtp_policy_variance` | 2 of 12; 1 of 6 | not at the default: these fits set 1 − 1e-5, so a number still gives today's fit |

**Not named, r under .0005, but no clip in the one draw:** `categorical_incremental`, `inverse_weight_calibration`, `learned_regimen_ltmle_three_node`, `lmtp_ltmle_competing`, `lmtp_ltmle_competing_crossfit`, `long_horizon_categorical_ltmle`, `long_horizon_lmtp_parity`, `long_horizon_ltmle`, `long_horizon_ltmle_parity`, `mtp_density_tails`, `riesz_regimen`. Each needs the exact test on its committed draws.

**Named for a probe, by the scan:**

| result | studies |
| --- | --- |
| can move | `in_sample_design_width_longitudinal` (5 of 58 cells, at most .003 SE), `survival_dr_tmle` (`both_16k`, .0001 SE), `continuous_time_longitudinal` (`day_cf`; 98 s a fit, not paired; `cont_cf` did not finish) |
| r under .0005 in some cell, but no clip in that cell or not on the same side | `point_survival_hazard`, `hazard_time_varying`, `hazard_time_varying_multinode`, `survival_node_bounds`, `point_survival_curve` |
| r at or above .0005 in every cell that ran, so the pair is today's | `in_sample_design_width_events`, `hazard_msm`, `hazard_mtp`, `hazard_multinode`, `option_ratio_trim_hazard`, `eliminated_competing_events`, `survival_ctmle`, `separable_effects`, `longitudinal_calibration`, `boundary_node_ltmle`, `point_survival_curve_crossfit` |

The third group is likely unaffected by the floor. The exact test on the committed draws settles it without a refit, apart from the likelihood check.

**Dose-response studies:** their cap is 1e-5. For a binary outcome with a mean near .3, r falls under it only at about 4 million events. They clip in some cells, but their pair does not change.

**Reruns.** A study reruns only when the change is meant to fix it, or gives strong reason to doubt a passing result. On this evidence that means C10, and new cells at "auto" for `wald_policy`. A study that can only move gets a row in `tests/canonical/recorded-before.md`.

**Severity: minor for the lists.** The plan's catch-all sends unsettled studies to the probe. The names save work and stop an omission.

**Change.** "Add to the probe list: `projection_methods`, `ltmle_repeated`, `cumulative_bound_rate`, `learned_regimen_ltmle_three_node_adaptive`, `blip_projection`, and the eleven studies with r under .0005. Run the exact test first; it removes most of the present list."

## Not checked

- `deep_ltmle_stack` and `deep_ltmle_crossfit` (a package is missing), `hte3_ep`, the C-TMLE witness folders, and 109 cells in all that did not run.
- The new likelihood check of the hazard walks, and policy weights in r.
- Whether a gated statistic changes over a study's full number of draws. The paired fits show sizes only.
