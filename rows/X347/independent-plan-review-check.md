# X347: check of the independent plan challenge

Checked: plan rev 4 at `b38488f1` and its prototype, against the library at `e59fdeb8`. The challenge is `independent-plan-review.md` at `89793c79`. "Base" is the shipped code, "plan" the plan's prototype, and "improved prototype" is `evidence-review/fix.patch`, which is a **prototype and not a reviewed change**. Scripts are in `evidence-review/`.

**Recommendation: go on with amendments. No split and no stop.** One finding is a blocker (B2, narrow, with a small repair) and two are majors (B3, B4). The core rule held in every probe.

| finding | their rating | verdict | checked severity | new with the plan or older | must close before code |
| --- | --- | --- | --- | --- | --- |
| B1 a solved score is called separated | blocker | partly confirmed: the reason text is untrue there, the rule is right | minor | new | no |
| B2 a withheld bounded horizon moves an ordinary one | blocker | confirmed | **blocker** | new | **yes** |
| B3 the bootstrap band drops draws at the limit | blocker | confirmed, with another mechanism of harm | **major** | new on the hazard route, older on the iterated mean | **yes** |
| B4 nodes with only weight-0 followers | blocker | confirmed | **major** | older. New: a value outside the declared bounds | **yes** |
| M1 the second pass hides its failure | major | confirmed as a gap in the record | minor | new | no |
| M2 the no-study argument | major | partly confirmed: no study is needed, the gate needs a clearer order | minor | new | no |
| M3 route inventory | major | partly confirmed: the material gaps are B2 to B4 | minor | new | no |
| M4 tests that cannot fail | major | partly confirmed | minor | new | no |
| N1 ratio at zero | minor | confirmed | minor | new on this route | no |

"No" means that the finding goes into the same amendment as a sentence or a test.

## B1. A solved score is called separated

`findings.py` reproduces it: .75 (.690 to .802) on the base against 1, withheld, with the plan. With visit 2 bounded by [0, .8] it is .75 against .9.

- **The example is built, not typical.** The two residuals cancel only because the learner predicts exactly one half at both visits. The value .75 is the learner's.
- **Fitted learners.** `full_node_sim.py` case 0 has 400 rows and about nine followers left at visit 2. In 19 of 150 samples all of them fail by chance. The base gives .9995 or more in 18 of the 19, and an interior solution in one (.563, interval shown, truth .82). Of its 16 shown intervals, 2 cover.
- **The plan already says this.** Section 2.1 says that a finite solution can exist and comes from the learner. The iterated mean and the shipped static-arm rule also return 1 and withhold.

So replacing the value and withholding the interval is right. What is wrong is the reason that `separated_score_plugin` prints: "no finite solution" is false when a bounded limit 1 has one.

**Plan change.** Extend the reason of `separated_score_plugin` with the case "or the followers' outcomes lie at a limit that a declared bound excludes". Add the censored example to T2 and T8 with the withheld status.

## B2. A withheld bounded horizon moves an ordinary one

Confirmed. It needs three things together: iterative targeting, `isotonic=True`, and limit 1 excluded by a bound at a later full node. The value at the bound then starts from the untargeted hazard of the partial node, falls below the ordinary earlier horizon, and the projection pools the two.

On the challenge's law (`findings.py`) horizon 1 moves from .8 to .675, with the interval .617 to .728 in place of .739 to .850.

`full_node_sim.py` case 2 has 400 rows, event risk .97 at visit 1 and .4 at visit 2, visit 2 bounded by [0, .6], and a logistic learner without the interaction. Visit 2 is full in 14 of 500 samples. Horizon 1 is an ordinary estimate in all of them.

| horizon 1 in the 14 samples | shift | interval covers |
| --- | --- | --- |
| base | at most .01 SE | 14 of 14 |
| plan | 5.4 to 16.1 SE | **0 of 14** |
| improved prototype | at most .01 SE | 14 of 14 |

With a tree learner that finds the interaction (case 1, 22 samples) nothing moves in any version. The size of the harm is the learner's error at the partial node. The base shows a false interval at horizon 2 in these samples, so the plan repairs one interval and breaks the other.

It is a blocker because an interval that is right today becomes wrong, with a common learner. It is narrow.

**Smallest plan change**, tried in the improved prototype:

1. Section 2.2 and code item 3: for limit 1, the partial nodes keep the hazards of the last horizon at which this regimen and cause was an ordinary target. Without such a horizon they keep the state of the walk, as now. On the challenge's law both algorithms then give .82, where the plan gave .55 and .82.
2. `_project_fits`: a level with `hazard_limit_excluded` leaves the projection, and is afterwards raised to the largest level before it. No withheld value at a bound can then move an ordinary estimate.
3. T7 gains case 2 for both algorithms, with and without the projection: horizon 1 equals the fit that asks for horizon 1 alone. Mutations: start from the untargeted state, and leave the level in the projection.

## B3. The bootstrap band drops draws at the limit

Confirmed. `studentized_critical_value` reads only draws in which every standard error is above 0. A resample that loses the rule's last event has a standard error of 0 with the plan, so the whole draw is left out. On the base the same draw has the floor's tiny standard error, so its deviation is in the hundreds and it raises the critical value.

`band_sim.py` and `band_summary.py`: 400 rows, one visit, about 200 followers, 200 draws, three members (rule, control, difference). The original fit always has a follower event. The Monte Carlo standard error is in brackets.

| rule risk | setting | samples | draws at the limit | critical value, median | joint coverage |
| --- | --- | --- | --- | --- | --- |
| .01 | base | 18 | .18 | 184 | 18 of 18 |
| .01 | plan | 124 | .17 | 2.33 | .968 (.016) |
| .01 | iterated mean, shipped | 49 | .16 | 2.35 | .959 (.028) |
| .02 | base | 25 | .08 | 3.96 | 25 of 25 |
| .02 | plan | 147 | .07 | 2.58 | **.864 (.028)** |
| .02 | plan, over 5% of draws at the limit | 49 | .19 | 2.25 | **.633 (.069)** |
| .02 | improved prototype | 96 shown of 147 | .07 | 2.94 | .990 (.010) |

On the 25 samples of risk .02 that both ran, the base covers in 25 and the plan in 21.

The last row applies the amended reading to the same draws.

- **The mechanism is not the control.** The challenge feared that the control's large deviations go with the draw. Leaving out only the member at the limit gives the same coverage (.864) as leaving out the draw. What is lost is the rule's own infinite deviation. The control and the difference alone cover .959.
- **Perspective.** The multiplier band of the same samples covers .837. A symmetric band with one or two events is poor with any critical value, and every such fit is labelled experimental. The iterated-mean route drops the same draws today (129 of 200 read in one sample).

It is a major and not a blocker: the row's own estimates and pointwise intervals are untouched, but the band goes from far too wide to too narrow, and section 2a says that "the draw enters".

**Smallest plan change.** A draw whose standard error is 0 counts as an infinite deviation, which is its studentized value. When the order statistic falls on such a draw, no band is shown. It is a few lines in `studentized_critical_value`. The improved prototype prints a band of missing limits in that case. The plan should return no band, with a stated reason.

The function is shared, so iterated-mean bands with such draws change too, and only those. Before code, count the zero standard errors in the recorded draws of the registered bootstrap-band studies, in the same first step as section 5. Do not use the word "enters" for the band in 2a. T10 checks the number of draws read, the critical value on a hand example, and the withheld band.

## B4. Nodes with only weight-0 followers

Confirmed. The support check counts rows, and the rule counts rows of positive weight.

`support.py b4`, a rule without events whose positive-weight followers are all censored before visit 2:

| case | base | plan | improved prototype |
| --- | --- | --- | --- |
| horizon 2 | .0010 (.0010 to .0011) | 0, withheld | refused |
| horizon 2, visit 2 bounded by [.2, .9] | .2007 (.2007 to .2008) | 0, withheld, outside the bound | refused |
| static arm, horizon 2 | .1449 (.1026 to .2006) | the same | refused |
| all followers of weight 0, rule alone, horizon 1 | .5 (.5 to .5) | the same | refused |
| the same beside a control | `LinAlgError` | the same | refused |

The defect is older, and for the rule without events the plan improves it. But the plan gives an answer where the sample says nothing about visit 2, and leaves the false interval of the static arm. Item 7 of the scope already repairs the refusal of the same situation for rows.

**Smallest plan change.** Extend item 7: refuse a regimen with no follower of positive weight at a node through its last horizon, unless every such follower had an event at an earlier node. The plan's own case in T2 (survivors of weight 0 after a full node) stays at exactly 1. T15 gains the rows of the table. The covariates-after-baseline route needs the same call, which the improved prototype lacks. A replicate refit that loses its followers must count as a failed replicate. T10 should say so.

## M1. The second pass hides its failure

`support.py m1` reproduces the situation. The base gives .0119 at horizon 1, unconverged (`bound_excludes_data`), and the masked pass .150, converged. The plan would report the first value under the second record.

The estimate is withheld with the right status in every case, and code item 4 already says that `validate()` reports the target as not solved. So no reader gets a wrong inference.

**Plan change.** `limit_targets` marks an excluded target as "at a bound, from a separate pass that did not converge", with that pass's iteration count. T16 asserts it and T14 reads it. Say in the docs that this value lies one floor above the bound (.0119 against .01), while the baseline route gives .01.

## M2. Is a study needed?

**No new study.** The guide asks for a study when a row adds an interval, a critical value or a claim. The row withholds intervals and shows none that is hidden today. With the amendment of B3 the critical value only rises or is withheld. No registered result is claimed for limit targets. The existing studies stand unless the first count finds affected draws. The rule on reruns applies then, and a change that only moves numbers is no reason.

Two sentences of section 5 need repair:

- The second and third readings overlap. Ask first whether any registered margin (coverage, joint coverage, standard-error ratio, failures) could turn if every affected draw counted against it. Only if none can turn does the second reading apply.
- The count also covers bounded draws with an excluded limit under `isotonic=True`, and draws with a zero standard error in the bootstrap-band studies.

The "7,122 unchanged estimates" are stated correctly, but the 506 controls that move belong in the same sentence.

## M3. Route inventory

These routes were run with the plan's rule (`routes.py`), and nothing was wrong:

| route | result |
| --- | --- |
| three arms, clusters and weights | the rule at horizon 1 is 0 with plug-in SE .0223, as the iterated mean. The other arms agree |
| a cause absent among followers | 0, withheld. The other cause is .4280, as the iterated mean |
| a cause at its lower bound beside an ordinary cause | .05 and .0668, withheld. The total is .916 with its standard error withheld |
| three repeats, three folds | `constant_node_plugin`. The restricted mean is withheld |
| restricted mean with an excluded first horizon | 1.99, withheld. Horizon 2 does not move |
| percentile bootstrap | the control keeps its interval. The rule's is marked as a diagnostic |

Not run: post-treatment covariates with two causes, replicate weights end to end, and save and load. The Riesz variant refuses survival. The collaborative estimator and drift take static arms only, where the shipped held cells apply. The longitudinal hazard route has no delayed-entry argument.

**Plan change.** Add these as one line each to the table of 2a: the last three as untouched or refused, with the refusal that a test pins. The weight-0, projection and band rows come from B2 to B4.

## M4. Tests that cannot fail

True for T7 (projection), T10 (band) and T8 (coherence), and closed by B2 and B3. T12 should compare the whole curve of the control and not only its standard error. T9 should state one restricted mean by hand. The section 6 rows for plots and sensitivity rest on shipped statuses with their own tests, and need no numerical test here.

## N1. Ratio at zero

Confirmed: `ratio()` raises "needs both inputs strictly positive". The iterated mean reaches the same check at 0. The refusal is right. **Plan change:** sections 1.3 and 6 and T9 say "refused" for a ratio with a limit of 0, and "withheld" for one with a limit of 1.

## Extra findings

| finding | severity | origin | what to do |
| --- | --- | --- | --- |
| **E1.** When every follower fails from one of two causes, no cause is at a limit, but their sum is. `incidence_total()` prints .99987 with a standard error of 5e-6 on the hazard route, and 1 with 4e-18 on the iterated mean (`routes.py total`) | minor | older, both routes | a sentence in the docs with the combination case, and a separate row that withholds the total's standard error |
| **E2.** The iterated mean also counts weight-0 rows as support. The static arm of B4 gives .572 (.548 to .596) from rows of weight 0 only | major | older, other route | a separate row, or the shared support check if the amendment of B4 is made there |
| **E3.** A declared bound that the data contradict, with some events, still shows a tight interval: a control with observed risk near .025 and lower bound .05 shows .0501 (.0412 to .0609) (`routes.py "cause bounds"`). The rule covers only zero events | minor | older | record it with the combination case. The user's bound is false there |

## The improved prototype

- On twelve fits without a limit target it is bit-identical to the base in estimates, standard errors, intervals, curves, walk records and bootstrap bands (`identical.py`): plain, one step, isotonic, folds, repeats, clusters with weights, two kinds of bounds, two causes, a covariate after baseline, and the bootstrap on both survival models.
- Six test modules (bootstrap intervals, node bounds, empty, full and held cells, several nodes) pass with the rule off and on, 197 each. Three more (policies, outcome floor, targeting rules) give 123 passed and the 3 failures that the plan's results file already names.
- It lacks the second pass, the support check after baseline and the withheld-band reason.

## Repeat challenge

**A repeat is due** under `guide/early-challenge.md`. The repairs of B2, B3 and B4 change an estimate, a critical value and a refusal, and B2 is a confirmed blocker that sets a hold. The repeat reads only those three amendments. B1, M1 to M4 and N1 close with text and tests.
