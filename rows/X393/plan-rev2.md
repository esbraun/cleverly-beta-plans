# X393 plan rev 2: a refit whose data a declared node bound excludes counts as failed

**Stopped by its [second review](independent-plan-review-2.md). Do not build or amend.** [Scope](scope.md) says what a fresh plan must solve.

2026-12-30. Library anchors at cleverly-tmle `17615947`, under `src/cleverly/`. It replaces [rev 1](plan-rev1.md), dropped after [its review](independent-plan-review.md).

## The change in short

Under `cluster_variance="jackknife"` and `replicate_variance="refit"`, a refit in which a declared node bound excludes the data of a node counts as a failed refit, for each estimate that reads the node. The library already names the case: `failure="bound_excludes_data"` on the iterated mean, and the cells of `HazardFit.bound_excludes_data` on hazards. Every other refit that stops early still counts, and the docs say so.

**What a user sees.** Only a fit with `node_bounds=` and one of the two refit variances can change. Where a refit loses its events and falls outside the bound, the interval of that regimen and of its contrasts goes, with the shipped status `jackknife_refit_plugin` or `replicate_refit_plugin` and a warning that names the bound. No estimate and no shown number changes. A fit without `node_bounds=`, so every default fit, is the same in every bit. The remedy in the warning: widen or drop the bound, or use the influence-curve variance.

## 1. Why this case and no other

When the bound excludes the data, the node takes no step and keeps the bounded initial regression. All such refits sit at nearly one value, the bound. Their spread is lost to the jackknife. A capped walk loses nothing of that kind: it stops at a point that moves with the data.

| silent samples: full fit converged, some refits did not | number | SE over the default fit's, median | coverage of the arm |
| --- | ---: | ---: | --- |
| step bound .1, 5 steps (contrast) | 234 | 1.00 | .954 and .963 |
| `alpha=.99`, 1.2% to 3.3% events | 53 and 34 | 1.00 | .853 to 1, the same as the default's on those samples |
| **node bound .03**, 8 clusters, risk .05, .08, .10 | 164, 116, 85 | .61 to .68 | .988, **.733**, **.424** (unbounded 1.000, 1.000, .871) |
| **node bound .03**, 20 clusters, risk .05 | 119 | .61 | **.613** (unbounded 1.000) |

**The refits cause it, not the bound alone.** In those samples the bounded and the unbounded full fit give the same estimate (they differ by .0016 at most), so the shorter interval comes from the refits. Where all refits converge under the same bound, the standard error ratio is 1.00 and coverage is within .01 of the unbounded fit's ([declared](probes/declared-bound.md), [output](probes/output-bound.txt), 4,800 samples). Part of the low coverage is selection: the group holds the samples with few events, so the unbounded fit is the measure beside it.

**Why refits only.** Withholding the full fit too was tried ([output](probes/output-excluded-indep.txt)). With the influence curve and independent rows it takes 99 and 31 intervals that all cover. So a full fit keeps its status and its `ConvergenceWarning`.

## 2. The rule, tested

[Declared](probes/declared-refit-rule.md) before its draws. Law D at 8 and 20 clusters and a two-node hazard, 200 samples a cell, node bound .03 ([1](probes/output-refit-rule-1.txt), [2](probes/output-refit-rule-2.txt), [3](probes/output-refit-rule-3.txt)).

| arm that reads the bound | taken of 200 | they cover (unbounded) | kept intervals cover |
| --- | ---: | --- | ---: |
| 8 clusters, risk .05 | 125 | .792 (1.000) | .973 |
| risk .08 | 63 | .587 (.814) | .985 |
| risk .10 | 38 | .395 (.750) | .994 |
| risk .15 | 10 | .100 (.300) | .974 |
| 20 clusters, risk .05 | 85 | .318 (.774) | .974 |
| risk .08 | 13 | .077 (.385) | .936 |
| risk .15 | 0 | | .965 |
| hazard, 8 clusters, .05 at the bounded node | 89 | .921 (.955) | .955 |
| hazard, .10 | 17 | .824 (.882) | .967 |

The rule stands by its declared reading. The other arm loses nothing. The hazard group of 89 passes by a hair (.034 below the unbounded fit, limit .03), because most of the risk there comes from a node without a bound.

**Intervals that are right and go.** The contrast of the two arms reads the held refit too, and its interval was sound: 334 contrasts taken on the iterated mean, coverage .95 to .98 in the four groups of 38 or more. The held arm has little weight in it. The rule takes them all the same, as every failed refit does today. How much the arm weighs in the contrast is not known from the fit's settings, and a threshold on it would be a new constant without a source. All of these fits declared a bound that some refits break.

**Fitted policies.** X369 drew them ([results](https://github.com/esbraun/cleverly-beta-plans/blob/ed5371ff/rows/X369/probes/results.md), item 13): 12 clusters, node bound .03, two designs. The rule takes all 437 silent intervals of the fitted policy, and as groups they were sound: coverage .955 (245) and .990 (192). In 168 of these samples the fit without the bound shows an interval, so those are a real loss. In the first design coverage falls with the number of refits the bound excludes: 1.000 with one (167), .887 with two or three (71), 4 of 7 with more. The fixed plan of the same samples covers .581 (93) and .885 (191). The rule stays the same for both kinds of plan, and this is its largest cost. A limit on the number of excluded refits was seen only after the draws, so it is no basis for a rule.

## 2a. The four questions

1. *Can it work at all?* Yes, section 2.
2. *Routes.*

| route | state |
| --- | --- |
| iterated mean, `LTMLE`, jackknife | covered, T1 |
| iterated mean, replicate refits (JK1, BRR, Fay) | covered, T2. Same recursion and same status path; not drawn |
| hazard, iterative and one-step, held and backward engines | covered, T3. A regimen is affected if a cell it reads at or before its horizon is excluded, for any cause, since a risk reads the hazards of all causes. Backward and competing risks not drawn |
| cross-fitted and fold-targeted nodes | covered, T1 with two folds; T1 has a node that only a later fold excludes. The shipped joined solve hides that (section 3, item 0) |
| policy, dynamic and fitted regimens | the cells the plan can draw (`inputs.excluded` against the plan's support). X369's held policies use the same path |
| working models (`msm=`) | refused with `node_bounds=` (R-i3) |
| `SDR`, `IPSI`, sequential baselines | refuse `node_bounds=` (R-i4) |
| point `TMLE`, `CTMLE`, `DRTMLE` | no node bounds, untouched |
| full fit, bootstrap, influence-curve variance | untouched |
| stored results | the status is shipped; nothing new is stored |

3. *What would break it silently?* A refit marked for a regimen that does not read the cell (the other arm loses its interval), a mark that leaks into the full fit, and a fold whose failure the joined solve hides. T1 to T4.
4. *What is not claimed.* That intervals under a bound are right when no refit is excluded near the bound. That a full fit outside its bound has a good interval: it covers 0 to .35 under the jackknife here, and the rule takes those too when a refit is excluded as well.

## 3. The code

0. **A shipped fault to repair first**, found by [X369](https://github.com/esbraun/cleverly-beta-plans/blob/ed5371ff/rows/X369/probes/results.md) (item 13) and confirmed by reading. `_fluctuate_by_fold` (`longitudinal/sequential.py`, `combined = replace(solves[0], ...)`) keeps the `failure` of the first fold only, and `FoldFluctuation` has no `failure`. If only a later fold is excluded, the step says `converged=False` and `failure=None`, and a mark that reads `failure` misses it (179 of 437 samples there). So `FoldFluctuation` gets `failure`, filled from each solve, and the joined `failure` is the first one of any fold that is not `None`. This changes the record and the text of a warning, no number.
1. `longitudinal/estimator.py:7174`, beside `_separated`: `_bound_excluded(fit)`, true if a step has a fluctuation, or a fold of one, with `failure == "bound_excludes_data"`, or if `fit.hazard_bound_excluded`.
2. `RegimenFit` gets `hazard_bound_excluded: bool = False`, set where `hazard_limit_excluded` is set (`hazard.py:5987`, `hazard_backward.py:1803`): any excluded cell with node at or before the horizon and a level that the plan's support holds.
3. `_parameter_status` (7145) reads it only in a refit. The two refit loops (`_jackknife` 8323, `_replicate_refit` 8198) set a private attribute on their `refitter` copy, and the fit passes it on to the five calls of `_parameter_status`. The refit's estimate then takes `separated_score_plugin`, `refit_withheld` (`inference/cluster_jackknife.py:628`) counts it, and the full estimate takes the shipped status. No public option and no new status.
4. The warnings of both loops add, if a bound was the cause: "a declared node bound excludes the data of a node in the refit without cluster(s) [...]. Widen or drop node_bounds, or use the influence-curve variance". The two texts of each status in `_inference_status.py` name the case.

## 4. Tests

| test | fails if |
| --- | --- |
| T1 jackknife of law D, one seed whose full fit converges and some refits are excluded, both asserted, in sample and with two folds where only the second fold is excluded: the arm and the contrast are withheld, `failed_refits` equals the clusters found by hand refits, the other arm equals the fit without the rule | the mark is dropped, or reaches the other arm |
| T2 the same with `replicate_variance="refit"`, JK1 and one BRR design | one loop only |
| T3 hazard with an excluded cell at node 2: horizon 2 withheld, horizon 1 kept; the backward engine; a competing cause | the horizon or the arm is not read |
| T4 a full fit with an excluded node and the influence-curve variance keeps its interval, and a jackknife fit with a wide bound equals the fit without the rule in every bit | the mark leaks |
| T5 a capped walk whose refits stop early keeps its interval | the rule widens to every flag |

## 5. Studies

None. No registered study joins `node_bounds=` with a refit variance (a search of `tests/studies` for both in one file finds none). No shipped number moves. CPU-hours: 0. The full property grid is not needed: a rule that withholds is judged by what it takes, section 2.

## 6. Docs

PR 1375 (draft) has the first text, which is wrong on one point: it says that such refits alone made no interval too short. The build corrects it on that branch: `inference.md`, "Cluster jackknife" and "Replicate weights" (refits use the fit's targeting controls; one that stops early counts, without a warning; a declared bound that excludes the data of a refit withholds the interval, and why; the limits with a fixed `alpha` and rare events), `longitudinal-tmle.md`, "Node bounds" (the refit row), `point-treatment-tmle.md` (one sentence), the status table, release notes.

## 7. Limits of the evidence

One law with one bound for the iterated mean, one for hazards, 8 and 20 clusters, fixed plans; X369 adds two designs with fitted policies. Bounds from above, two or more bounded nodes, BRR and Fay were not drawn. The rule for them rests on section 1: a refit without a step sits at the bound. A probability near an upper bound is the mirror image.

## 8. X369

X369's item 3.5 and T7 withheld on every flag, which takes the sound capped walks above. Its rev 6 drops them, after its own declared check found no unsound group for fitted policies. This rule covers the `LTMLE` jackknife too. Neither build waits for the other.
