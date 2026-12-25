# X337 plan: a targeting floor that follows the outcome's events

Rev 1, 2026-12-25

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
2. A likelihood check on each step of the iterative hazard walk (section 2.4).
3. `submodel_alpha="auto"` as the default. A number still sets the fixed symmetric pair, for agreement with R.

**Changes for a user.** Fits whose predictions stay inside [.0005, .9995] do not change at all. An explicit number, .9995 included, reads `experimental`: the fixed floor is the defect.

**Out of scope.** The linear fluctuation (no floor). Clips of treatment, censoring and mediator-density probabilities: `g_bounds` owns those. The tilt, survival-time and A-TMLE routes, whose guards are 1e-9 or 1e-12 already.

**Refused.** Nothing new.

## 2. Theory

### 2.1 The defect

Let Q be the initial outcome fit on the unit scale and δ the floor. Targeting starts from max(Q, δ). If the propensity limit is right, the solved score removes the change. If it is wrong, the estimate keeps a bias of up to δ · P(Q < δ), even when Q is the truth. δ is fixed at .0005 of the declared range, while the SE shrinks with n and with the outcome's own size. So the bias in SE units has no bound.

### 2.2 The rule

For a regression with outcomes y in [0, 1], observation weights w and scored rows S:

- m = Σwy / Σw, and E = (Σwy)² / Σ(wy)², the effective number of events. For an unweighted binary outcome E is the event count.
- r(y) = m / (√E · max(1, log E)).
- floor = min(.0005, r(y)), and ceiling = 1 − min(.0005, r(1 − y)).
- Per column: r is computed on the scored rows where the column of the scoring covariate is nonzero, and the smallest value is used. For arm means this is each arm. A column with no event is skipped. If every column is skipped, the floor is .0005.

The pair is computed once per fluctuation, before the first step, from arguments the solver already has (`outcome`, `weights`, `observed`, `submodel`). It is then fixed for all steps and for every carried fit.

### 2.3 Why it is enough

- **Bias.** The floor moves the start by at most r, on rows with Q < r. For an outcome with mean m and E effective events, the SE of its mean is of order m/√E when events are rare. So the bias is at most of order 1/log E in SE units, and only when the propensity is wrong and much of the population lies under the floor. It goes to zero. With E = 40 the worst case is about .27 SE, against no bound today. In the pilots the rule agrees with the tiny floor to two decimals in every cost cell, and to .28 SE in the binary cells, where E is small.
- **The upper side** is the same argument for 1 − y. For a cost outcome the ceiling can stay at .9995 of the range. By Markov's inequality P(Q > .9995) is about m at most, so that bias is at most .0005 · m, far under the SE.
- **The rule reads held-out outcomes.** Cross-fitting refuses an outcome scale read from the data, because the estimand's map would move. Here the scale stays declared. The floor changes the start by at most r whatever value it takes. Clips at a scalar level form a monotone one-parameter class, so no new empirical-process condition is needed.
- **The influence curve is unchanged.** The derivative of the estimate in the floor is bounded by P(Q < floor), and the floor's own error is of order m/√E · r/m. The product is of smaller order than the SE.
- **Linear-remainder check.** The rule fits no reduced regression on an estimated index. The remainder does not have that form.

### 2.4 The hazard walk

m is events of the cause over person-visits at risk, pooled over visits, and E uses the same rows. Pooling gives a total bias of at most (1/√E log E) times the cumulative risk.

A lower floor makes a latent fault of the iterative walk reachable. `_secant_step` (`longitudinal/hazard.py:3722`) accepts any step that lowers the score norm. A hazard driven to 1 also has a small score, so a walk can end at a risk of 1.0. The check: accept a secant step only if `walk_loss` does not rise, with the relative slack `_LINE_SEARCH_SLACK`; otherwise take the maximum-likelihood step that is already the fallback. That step cannot raise the loss. The solution set is unchanged, because the solution of the submodel path starts from the initial fit and gains likelihood at each fluctuation.

### 2.5 Alternatives rejected

| rule | why not |
| --- | --- |
| a fixed tiny floor (1e-9) | with 1-nearest-neighbour fits the SD rises by 24% to 118%; hazard walks run away |
| m · min(.0005, 1/n) | repairs the bias, but reads n and not events: hazard walks run away |
| m · .1/√E | the same: 17 runaways in 574 fits |
| m · .3/√E | works, but the bias in SE units does not go to zero |
| a warning, or `experimental` on wide bounds | leaves a wrong estimate, and cannot see rare binary outcomes |
| the linear fluctuation by default | leaves the outcome's range |
| telling users to declare narrower bounds | bounds must hold every possible outcome |

## 2a. Early challenge

1. **Can it work at all?** A version with no floor and the true outcome model has no bias, and the rule matches it to two decimals in 10 cost cells and to .28 SE in 4 binary cells. The check that could kill the idea was stability with learners that predict exactly 0. It did kill the first two rules (2.5). The third passes: SD ratio 1.000 to 1.003 at a common rare risk, 1.12 at a risk of .001 with 25 draws, and 0 runaways in 620 hazard fits.
2. **Which routes reach the code?** Section 3.
3. **Which input would break the rule?** Tried: 1-NN and unpruned trees with 7 to 700 events; bounds up to 100,000,000; half zeros; low noise; arm risks 100 to 250 times apart. The worst found are a 12% larger SD (1-NN, low-risk arm, .001) and a bias of -.81 SE where no floor gives -.67 (10 draws). Not tried: a population where most rows have a risk far under the floor and E is under 20; heavy weights; clusters. Section 5 cell F and section 4 cover them.
4. **What ends the row?** The row stops with no change of the default if cell F shows a converged runaway, or an SD ratio above 1.10 at the gated laws, and no rule of the same form passes. It then ships `experimental` for fits where the floor moves the initial estimate by more than .1 SE.

## 3. Code

One new type and one resolver in `utils/bounds.py`: `OutcomeFloor(lower, upper)` and `resolve_outcome_floor(spec, y, weights, mask, columns)`. `shrink_probabilities` takes the pair. Every private copy goes through them.

| route | anchor | status |
| --- | --- | --- |
| iterative solver, ruled and bounded variants | `fluctuation/iterative.py:722`, `:874`, `:1213`, `apply_logistic` `:1399`, `_classify` `:1362` | changed |
| one-step solver, ruled variant | `fluctuation/one_step.py:132`, `:244`, `_classify_one_step` `:358` | changed |
| stacked solver (repeated outcomes) | `fluctuation/_stacked.py:231`, `:244` | changed; one pair per component |
| lazy node arms (continuous dose) | `fluctuation/node_arms.py:230`, `:470` | changed: the step holds the pair |
| carried fits | `iterative.py:727`, `:876`, `:1215` | the pair of the fitted rows |
| folds: pooled and fold-specific targeting | the solver's own rows | one pair per solve |
| refits: repeats, bootstrap, jackknife, replicate weights | the solver | recomputed per refit |
| observation weights, clusters | the solver | m and E use the weights; clusters do not enter |
| C-TMLE candidates | `estimators/ctmle.py:4875` | reads the pair of the solve that gave `epsilon` |
| derivative C-TMLE | `_ctmle_derivative.py:208` | changed, section 5.3 |
| outcome-adaptive stack | `estimators/_oat_stack.py:352` to `:357` | reads the pair; its derivative in the floor is dropped (2.3) |
| MSM on a continuous dose | `estimators/tmle.py:11093` | reads the pair |
| EP learner and the learned rule with `loss="ep"` | `estimators/ep.py:1305`, `interventions/_rule_learners.py:418` | calls the resolver on its rows |
| DR-TMLE | through the solver in `targeting.py` | changed; the mechanism clips stay |
| Riesz TMLE, point and nested | `riesz/engine.py:686`, `:774`, `riesz/nested.py:304` | changed; the stage record keeps the pair |
| `LTMLE`, blips, longitudinal MSM | `longitudinal/sequential.py:4754`, `:5005`, `longitudinal/msm.py:709` | changed; m and E of the node's pseudo-outcome |
| nodes with a declared bound | `sequential.py:4832` | the pair on the rescaled node scale |
| hazard `LTMLE`, collaborative and backward walks | `hazard.py:675`, `:1285`, `:4377`, `hazard_backward.py`, `collaborative.py:1329` | changed, one pair per cause; share clipped reads it |
| separable effects | `separable.py:663` | changed, one pair per factor |
| competing-event drift | `drift.py:813` | the hazard only; `g_a` and `g_r` keep .0005 |
| mediation | `_mediation_targeting.py:292` to `:339`, `:420` to `:466`, `:587`, `:921` to `:923` | outcome-scale fits use the outcome's pair, intermediate probabilities their own; `g` at `:920` keeps .0005 |
| dose-response curves | `dose_response.py:585`, `estimators/dose_response.py:284` | changed. `BOUND` is a fixed 1e-5 of the range, so the defect is 50 times smaller there and has the same form |
| contrasts, stored results, plots | read targeted arrays | untouched |
| empty arm, no event, constant outcome | 2.2, last rule | floor .0005, as today |
| unconverged fits | `failure="bounds_pinned"` | reads the pair |

`Fluctuation` gets `outcome_floor`, so a caller never recomputes the pair. The implementation greps for `shrink`, `alpha` and `0.9995` once more and adds any route this table misses.

**Settings.** `Targeting.submodel_alpha: float | "auto" = "auto"` (`methods.py:966`, `:3981`), and `alpha="auto"` on the engines (`tmle.py:2176`, `longitudinal/estimator.py:12527`, `mediation.py:966`, and the other constructors with .9995).

**Support key** (`_support.py:2909`). No option means "auto". Any number is written into the key, so it matches no row. The derivative C-TMLE rows (`_support_rows.py:2894` to `:2940`) drop `submodel_alpha=.995`.

**Diagnostics.** `diagnostics.score_equations()` gives the pair and the share of scored rows that the floor moved at the start.

## 4. Tests

| test | fails when |
| --- | --- |
| exact law: true Q, wrong g, bounds 0 to 1,000,000: the estimate equals the truth to the size of the rule | the floor reads the range |
| the same law with `submodel_alpha=.9995` misses by more than 5 SE | the witness has no power |
| doubling the declared upper bound moves the estimate by less than .01 SE | any route keeps a floor on the range. Run for every route in section 3 that takes `q_bounds` |
| y → 1 − y mirrors the estimate | floor and ceiling are swapped, or one side is left out |
| rare binary outcome, true Q, wrong g | the rule applies only to declared ranges |
| the pair from integer weights equals the pair from repeated rows for m, and E follows its formula | the weights are ignored |
| two arms with risks .0002 and .02: the pair is the low arm's | the columns are pooled |
| predictions inside [.0005, .9995]: every array is identical to today's | the default moved an ordinary fit |
| arm with no event, all outcomes 0, all 1 | division by zero |
| hazard seeds 836 (c = -5) and 116 (c = -7): risk under .2 | the likelihood check is removed |
| hazard fits that converge today without a fallback: identical | the check rejects good steps |
| key of "auto", .9995 and .995 | an explicit number keeps a `supported` label |
| the EP learner, C-TMLE and stack use the solver's pair | a private copy is left at .0005 |

## 5. Studies

### 5.1 New study `outcome-floor-targeting`

No comparator: R `tmle` has the defect. The reference is the known truth.

| cell | law and fit | gate | control |
| --- | --- | --- | --- |
| A | cost (gamma, shape 4), bounds 0 to 1,000,000, point TMLE, 5 folds, declared true outcome function, constant propensity, n = 5,000 | 99% interval of bias/SD inside ±.15, each arm mean and ATE | the same fits at .9995 must fail |
| B | the same outcome, fitted log-link outcome model and fitted logistic propensity, n = 5,000 | SE ratio and coverage gates | none |
| C | binary, risks .0001 and .02, as A, n = 20,000 | as A | as A |
| D | hazard `LTMLE`, 6 visits, risks .0075 and .0046, true hazard, constant propensity, n = 20,000 | as A | as A |
| E | the same law, fitted pooled logistic hazard and propensity | as B | none |
| F | unpruned tree hazards, n = 1,000 and 4,000, and 1-NN point fits at a risk of .005 | no converged fit with a risk above .5; SD at most 1.10 times that at .9995 | the walk without the likelihood check at the two seeds |

**Why A, C and D gate bias and not coverage.** With a wrong propensity the influence-curve SE is not guaranteed, so a coverage gate would test something this row does not claim.

**Sizes.** A, C and D: 2,000 draws. The 99% half-width is .058 SD, so a cell with no bias passes with probability above .999. B and E: 3,200 draws each. The guide gives a pass rate of .95 at 2,400 for the SE-ratio rule; the design test computes it at 3,200 and raises the number until all gated cells together reach .90. F: 2,000 pairs per law. The design test computes the chance that the SD-ratio gate passes at a true ratio of 1.03. Controls: the pilots give -7.3 SE (A), -3.2 SE (D) and -1.3 SE at 50,000 (C). **C must be piloted at 20,000 before the declaration**; if its control has power under .99, raise n.

**Budget.** About 6 CPU-hours: the pilots took .1 to .6 s a fit. Python only.

### 5.2 Registered studies

Method-benchmarking gives two reasons to rerun: a fix, or strong reason to believe a passing verdict is false. The implementation runs one probe script over each study on a changed path: 20 draws of each cell, counting fits where either pair moves a prediction.

- No prediction moved in any fit: *unaffected*.
- Moved: a paired probe of 300 draws at base and head. The verdict still passes with the shift added: *stands*, with a **Recorded before** row. Otherwise it reruns.
- Expected to be moved: binary studies with tree or neighbour learners, and rare-hazard cells (`rare_hazard_10k`, `rare_hazard_wide`).

### 5.3 Derivative C-TMLE (C10)

Its rows were measured at .995, ten times today's default floor. Leaving them there keeps the defect on a supported route. The rows move to "auto". The paired probe covers every C10 cell. A cell whose fits are all identical at .995 and "auto" stands; any other cell reruns, because the label then speaks about a setting that was not measured. The R agreement check keeps `submodel_alpha=.995` explicitly, and the row says so.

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

`docs/user-guide/settings.md:105`, `methods-learners.md:1301`, `estimands.md` and `inference.md` where they describe `q_bounds`; `technical-reference/point-treatment-tmle.md:923` to `:937`; `collaborative-tmle.md:535` and the alpha caveat at `:1150`; `longitudinal-tmle.md` (hazard walk); `scope-and-refusals.md:127`, `:144`; `references.md` (R keeps the fixed floor); `method-evidence/` for the new study; release notes, which must say that estimates with rare outcomes or wide bounds can change. `docs/roadmap.md` has no item for this row.

## 8. Order and dependencies

1. X137 merges its hazard-walk change first; the hazard part builds on it. X319 (PR 1316) merges first, because both edit the support rows.
2. Resolver, solvers and point routes, with their tests.
3. Longitudinal, hazard check, mediation, private copies.
4. Settings, key, rows, docs.
5. Implementation review and the independent review, then pilot C, the declaration, its design review and the run.
6. Probe of the registered studies, then the PR.

X314 edits DR-TMLE targeting and is on hold: whichever merges second takes the other's version. X330 splits the registry later.

## 9. Open questions

| question | recommendation |
| --- | --- |
| Should an explicit .9995 stay `supported`? | No. It is the defect, and "auto" gives the same numbers wherever it does no harm |
| Should the row wait for a source on the floor? | No. The argument in 2.3 uses standard steps, and the study measures it |
| Should wide bounds also warn? | No. After the fix the declared range has no effect to warn about |
