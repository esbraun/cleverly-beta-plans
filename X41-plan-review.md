# X41 plan review (plan rev 1, code at `bb7a0ce5`)

**Verdict: amend then implement.** The architecture (shared `_SequentialEstimator`, a package
`GLM`, stacked M-estimation curves, a points-only status for other learners) is sound and every
step is a standard Eligibility step. Both curve formulas are written wrong, and both study laws
fail as specified. Fix B1 to B3 in the plan before step 3 (curves) and before any study work.

| severity | count |
| --- | --- |
| blocker | 3 |
| major | 11 |
| minor | 13 |
| nit | 2 |

Reviewer checks ran in `/tmp/claude-0/x41review` (scripts `toy_curves.py`, `law_s_cells.py`,
`r_glm_stop.py`, outputs `*_out.txt`). The commands and outputs are quoted where used.

## Verified plan claims

| plan claim | verdict |
| --- | --- |
| `_SequentialEstimator` at `estimator.py:2976`; `_resolve_tilts` 3098; `_run_sdr` 2526; `_inference_status` 2691; `ltmle()/sdr()/ipsi()` 5011-5104 | verified |
| `fit_mechanism` (`sequential.py:800`) fits each node once for every plan, on rows uncensored and event-free before the node (`at_risk` = `fit_masks.uncensored & event_free`, 871), design `history_design` with earlier arms; censoring adds the current arm; weighted by `data.weights` | verified. The fitted model object is local to `cross_fit_companion` (`_nuisance.py:907-915`), so capturing it is new plumbing, as the plan says |
| `Folds.single` gives an in-sample fit | verified (`_nuisance.py:908-915`: fit on `flatnonzero(mask)`, predict every row) |
| `fit_regimen` (`sequential.py:2125`) is where `targeting=False` would go | verified, but an untargeted single-fold recursion already exists: `_untargeted_recursion_in_fold` (2335-2386) with `fit_rows` = all rows. See M1 |
| `_fit_node_regression` clips to `(0, 1)` by default (1653) | verified. Binomial predictions never bind; a Gaussian fit can |
| `predict_mean`/`predict_probabilities` call `predict` (regression), `predict_proba` + `classes_` (classification) | verified (`learners/_fitting.py:208-305`). The engine passes no `task` to the learner; see m3 |
| `known_mechanisms` path: declared node fits no learner, factor read at the assigned arm | verified (`sequential.py:882-892`, 936-942) |
| `cumulative` bounds each cumulative prefix (`CalcCumG` convention) | verified (`sequential.py:316-366`); ltmle `CalcCumG` matches (`R/ltmle.R:2004-2008`) |
| status machinery: Literal `_inference_status.py:44-51`, `NON_INFERENTIAL` "183" | Literal verified; the table starts at 174 (nit) |
| registry test needs a `### F32.` roadmap heading (`test_inference_status_registry.py:107-111`), precedence pinned in `PRECEDENCE` and the `inference.md` table order | verified; F32 is unused (highest is F31) |
| `methods.py:51` SDR no-fluctuation pattern; `SDRMethod` 1021; `study.py` availability 3239 and constructor table 3418 | verified |
| ltmle `CalcIPTW` (`R/ltmle.R:662-723`) is Hajek with no mechanism term | verified: intercept-only `quasibinomial` GLM, `weight = msm.weights * obs.weights / cum.g` on `uncensored & intervention.match` rows; `ltmle()` sets `working.msm = "Y ~ 1"`, `msm.weights = 1` (393-398); IC `w X (Y - m)` normalized |
| ltmle `gbounds=c(0.01, 1)`, `SL.library="glm"` (331) | verified |
| `stratify=TRUE` fits Q on followers (755-759) | verified for Q. **Not stated**: it stratifies `g` too (1657-1661). See M6 |
| `gcomp=TRUE` skips the update (1147-1149); "no valid gcomp variance" (635) | verified with a nuance: ltmle still prints an influence-curve SE for gcomp, and line 635 refuses only the robust variance. Neither is valid for the plug-in, so the plan's reading holds |
| stacked ICE curve of 2.3 | **wrong as written** (B3): the chain omits `phi_t` |
| IPW HT/Hajek curves of 2.4 | **wrong sign as written** (B3) |
| Hajek survival (IPW hazards, product) and Aalen-Johansen | correct: `E[lambda_t R_t Y_t] = P^d(T = t)`, `E[lambda_t R_t] = P^d(T >= t)` |
| bounded cumulative g and clipped prediction have derivative zero where binding | correct for the estimator as computed, when `P_0(cum g = bound) = 0` |
| linear-remainder pattern does not apply | correct: no regression takes `g_n` or `Qbar_n` as a covariate; the estimated pseudo-outcome is an outcome, carried by the `a_t` chain |
| q_bounds-from-data `n^-1` claim | holds only for bounded support with positive density at both ends (M9) |
| law S saturated and fittable at n = 500 | **false** (B1) |
| law G exactly specified for main-terms Gaussian ICE | **false as specified** (B2) |

## Findings

### B1. blocker: law S has no MLE at any planned n

Evidence: `python -I law_s_cells.py 200` on a law-S panel (binary W, L1-L3, A1, A3, three-arm A2
with every arm at least 0.15, retention about 0.9 per node) prints:

```text
n=500 reps=200 median static followers at node 3 = 37
  g1 0.00, c1 0.04, g2 0.03, c2 1.00, g3 1.00, c3 1.00, Q3_static 1.00
n=2000 reps=200 median static followers at node 3 = 151
  g1 0.00, c1 0.00, g2 0.00, c2 0.89, g3 0.52, c3 1.00, Q3_static 0.64
```

The figures are the share of replicates in which a saturated node has a cell without every outcome
level (no finite MLE) or an at-risk row in a cell no fit row holds. `c3` has 192 cells for about
400 rows. A static plan through a three-arm node keeps about 8% of units (37 followers at n = 500
for a 16-cell `Q_3`). The plan's `GLM` raises `DataError` on separation, so every replicate fails.
`interactions=3` is not saturated either (M3). The law-S survival variant and the only multi-arm
calibration ride on this law.

Remedy: replace "saturated" by "correctly specified and low-dimensional". Use a Markov law whose
mechanisms and ICE functions lie in a declared GLM. For example, `Y` depends on `(W, L_3, A_3)`,
`L_t` on `(L_{t-1}, A_{t-1})`, `A_t` on `(L_t, A_{t-1})`. Then each `Q_t` is a function of
`(W, L_t)` and lies in a degree-2 model of the node design. Count cells and parameters per node in
the module docstring. The design test computes the probability that every node's MLE exists at
each n, and the ladder starts where it is at least 0.999. Count a `DataError` replicate as a
failure under the declared rule, and never drop it.

### B2. blocker: law G fails as specified

1. Gaussian `L_t` and `Y` with `q_bounds` at the population 0.0005 and 0.9995 quantiles:
   `OutcomeScaler.from_outcome` raises `ValueError` when any observed outcome lies outside
   `q_bounds` (`utils/bounds.py:223-228`). The chance that some observed outcome lies outside the
   central 99.9% is `1 - 0.999^m`. The command
   `python -I -c "for m in (500,1000,1460,2000): print(m, round(1-0.999**m,3))"` prints 0.394,
   0.632, 0.768 and 0.865.
2. Main-terms Gaussian ICE is exact for **static** plans only. A rule `d(L_t)` on a continuous
   `L_t` puts `beta_A d(L_t)` into `Q_t`. A policy whose `q_t` depends on `H_t` makes
   `sum_a q_t(a|H) Q_t(a, H)` nonlinear. Section 5.2 gates bias and calibration for the rule and
   the stochastic policy on G, so those g-computation cells are red by design.
3. Inside the recursion every target is on `[0, 1]` (`seed_carried`, `sequential.py:1390`), so
   `GLM(family="auto")` never selects the Gaussian family there. The exact specification needs
   `family="gaussian"` declared.

Remedy: use bounded noise (uniform or centred Beta), and declare `q_bounds` at the theoretical
support. Pass `GLM(family="gaussian")`. Make the rule read a binary baseline covariate
(`A_t = V` among followers keeps `Q_t` linear), and make the stochastic policy independent of the
history, or gate only static plans on G. The design test shows that the `(0, 1)` clip never binds
at the population fit.

### B3. blocker: both stacked-curve formulas are wrong as written

- 2.3: `a_{t+1}^T = a_t^T M_t^{-1} P_n[w R_t dZ_t/d beta_{t+1}]` has mismatched dimensions.
  The derivative of `U_t` in `beta_{t+1}` is `N_t = P_n[w R_t phi_t (dZ_t/d beta_{t+1})^T]`
  (`p_t x p_{t+1}`), so `a_{t+1}^T = a_t^T M_t^{-1} N_t`.
- 2.4: with `b = P_n[w R Y d lambda/d gamma]` and `d lambda/d gamma = -lambda d log(gc)/d gamma`,
  the curve is `w lambda R Y - psi + b^T I^{-1} S`, not `- b^T I^{-1} S`. The correct form is the
  projection `f - psi - E[f S^T] I^{-1} S`. The same sign applies to each Hajek `b`.

Evidence: `python -I toy_curves.py 2000` (T = 2, continuous W and L2, censoring, main-terms
logistic GLMs, central differences in each unit weight, h = 1e-5, n = 200):

```text
ICE stacked IF vs n*FD: max rel err 3.65e-10          (with N_t as above)
HT  IF sign + (f - psi + b'I^-1 S): max rel err 3.57e-10
HT  IF sign - (plan as written)  : max rel err 9.31e-01
Hajek IF sign +: max rel err 4.33e-10
Hajek IF sign -: max rel err 2.86e-01
MC reps=2000 n=500
  ICE:   stacked SE ratio 0.992  reduced-curve SE ratio 0.135
  HT:    stacked SE ratio 0.974  reduced-curve SE ratio 1.369
  Hajek: stacked SE ratio 0.972  reduced-curve SE ratio 1.011
```

The corrected curves are the estimator's derivative, and they are calibrated on the toy law.
Remedy: correct both formulas in 2.3 and 2.4 before the docs copy them. Add to the 2.3 table the
policy form of `a_1` (`sum_a q_1 m' phi_1(a)` at a policy first node), the probability-weighted sum
over the branches of a stochastic MTP, and the all-cause `(1 - Y_t)` factor for competing risks.

### M1. major: W8 compares against the targeted recursion

`fit_regimen` carries the targeted value (`sequential.py:2229`,
`carried = np.where(node.at_risk, step.value, _FILLER)`). Node 1's `initial` is therefore fitted
to `Z_1` built from `Qbar*_2`, not from the untargeted `Qbar_2`. Bit-for-bit equality with
g-computation fails for `T >= 2` whenever a fluctuation is nonzero.
Remedy: implement the recursion on `_untargeted_recursion_in_fold` with every row as `fit_rows`
(`sequential.py:2335-2386`, which carries `initial`/`initial_marginal`, line 2384), or add
`targeting=False` and test it against that function. Add an independent hand-written ICE (numpy
Newton, as in `toy_curves.py`) as the second witness.

### M2. major: W3 is vacuous or fails

`resolve_plans` collapses a one-hot policy into the rule by default (`regimen.py:948-1043`,
`_is_point_mass` 1180), so "bit-identical" holds by construction. With
`_collapse_point_masses=False`, `outcome_design` adds arm-indicator columns
(`sequential.py:1613-1627`) that are constant on the followers. An unpenalized Newton GLM then has
a singular information and raises `DataError`.
Remedy: give `GLM` R's handling of aliased columns (rank-revealing QR, coefficients `NaN`, aliases
recorded, curve on the identified columns). Run W3 on the non-collapsed policy path for both
baselines, and say so in the test.

### M3. major: W1/W2 "saturated `GLM(interactions=3)`" is not saturated, and the design can be singular

Under W1, the `C_2` design `(W, L_2, A_1, A_2 in 3 arms)` has 24 cells. A saturated fit needs the
term `W L_2 A_1 d_k`, of degree 4. A polynomial of binary columns repeats each column as its own
square, and products inside one categorical block are identically zero. Both make the information
singular. Exact-law equality with estimated mechanisms (W2) needs the truth inside the model.
Remedy: define `interactions` as products of distinct blocks only, add `interactions="saturated"`
(the full tensor product of block levels), and state the cell and parameter count of every node in
the test.

### M4. major: the mutation controls lack a witness map, and two of them cannot fail

- M3 (carry a targeted prediction) cannot fail on a saturated law: the fluctuation is zero there
  (plan 5.1 says so). It needs a nonsaturated witness: M1's fixed W8 or the hand-written ICE.
- M9 is a no-op. `R_t` already holds "event-free before t" (`data.py:1398-1410`; events are
  stored cumulatively), so `R_t Y_t = R_t dY_t`. Mutate the event-free factor of `R_t` instead.
- M6 and M7 drop mean-zero terms, so `P_n IF = 0` (W5) and the exact-law points (W1-W4) cannot see
  them. Only W6 and W7 can.

Remedy: add a table of mutation, the witness that fails, and the law it runs on. Run each mutation
once, and record the red test in the progress file.

### M5. major: K1 cannot fail for IPW, and its power is not computed

Law X changes only `Y`. Its main-terms logistic mechanisms stay exact, so IPW stays consistent,
and the cell declared red in `EXPECTED_RED` reads green. An `L_2 x A_1` term in `Y` is linear
among static-plan followers (`A_1` is fixed), so only the quadratic `L_3` term misspecifies ICE.
Remedy: also misspecify the mechanisms, for example `L_t^2` or `L_t x A_{t-1}` in `logit g_t`.
The design test computes the bias divided by the SE per estimator and n, and shows that the
coverage failure is powered.

### M6. major: P parity cannot run as specified

- ltmle refuses non-binary A nodes: `R/ltmle.R:2265`, "all Anodes should be binary". Law S has a
  three-arm `A_2`.
- `stratify=TRUE` also stratifies `g` by regime (`EstimateG`, `R/ltmle.R:1657-1661`). ltmle's IPTW
  in that call then divides by regime-stratified mechanisms, and `cleverly`'s mechanism pools every
  at-risk row.
- ltmle's default `Qform` holds earlier A columns. Under a rule they vary among followers, and
  `covariate_history` excludes them.

Remedy: run P on a binary law. Use two ltmle calls: gcomp with `stratify=TRUE` and a `Qform` of
W and L only, and IPTW with `stratify=FALSE` and a main-terms `gform` equal to `history_design`.
Set `Yrange = q_bounds` and `estimate.time=FALSE`. Use `GLM(family="binomial")` on law G for
parity, since ltmle's Q fits are always `quasibinomial`. Tolerance: ltmle calls `glm` with the
default `epsilon = 1e-8` (`ltmle.glm`, `R/ltmle.R:2635-2650`). `python -I r_glm_stop.py`
mimics `glm.fit`'s stop rule and prints `reps=300 max gap 1.45e-09`, the gap in mean prediction
per fit. P at 1e-6 is realistic. W9 at 1e-8 is marginal over 3 to 4 chained fits. Use 1e-7, or
record the observed maximum with that reason.

### M7. major: `weights_estimated=True` has no rule

`fit(..., weights_estimated=...)` "changes no number" (`estimator.py:3185`, 3240-3241). The stacked
M-estimator curve conditions on the weights. The package's own `estimated_weight_plugin` reason says
that argument "concerns the efficient influence curve", and these curves are not that curve.
Remedy: an estimated-weight baseline fit takes `estimated_weight_plugin` (extend its reason text),
or it refuses before fitting. Pin a test.

### M8. major: an IPW boundary node gets an interval that the package withholds for ICE

A horizon or survival node with no event among followers gives `h_t = 0` (Hajek), or an
identically zero HT term. The node's curve term is then identically zero, although the true hazard
can be positive. This is the F31 situation (`constant_node_plugin`), and the plan applies that
status only to ICE regressions. The same holds for an end-of-study IPW with every follower at 0
or at 1.
Remedy: stamp `constant_node_plugin` on every IPW parameter, contrast and rmst that reads such a
node, and add a test of it.

### M9. major: the `q_bounds=None` argument needs a condition, and an unbounded outcome breaks it

With a binomial-family GLM the estimand depends on the scale. The `n^-1` rate holds only when the
outcome has bounded support and a density bounded away from 0 at both ends. For an unbounded
outcome, the padded sample range (`bounds.py:231-236`) grows without limit, so the quasi-binomial
limit has no fixed value. The Gaussian family is exempt, apart from the clip.
Remedy: a continuous outcome fitted with a binomial-family `GLM` and `q_bounds=None` refuses
before fitting, as `_refuse_unbounded_cross_fitted_scale` does (`estimator.py:3850`). An
alternative is a status that withholds the interval. State the bounded-support condition in the
contract.

### M10. major: several interval claims have no registered cell

Section 1.1 ships intervals for survival (HT, and Hajek through the hazard product), competing
risks (Aalen-Johansen), three-arm mechanisms, HT normalization, modified treatment policies under
g-computation (Q7), weights and clusters. The only survival and multi-arm cells sit on law S (B1).
Eligibility ("its own evidence ... an interval or another repeated-sampling claim also needs a
registered study") needs each distinct curve step covered.
Remedy: add calibration cells for a GLM-exact survival law (ICE, HT and Hajek hazards), one
competing-risk law, a three-arm law (the redesigned S), HT on G, and one MTP g-computation cell.
Alternatively, ship the uncovered combinations points-only and refuse their intervals by name.

### M11. major: the code table omits the replay path that Q6 relies on

`_refit_bound` reruns `_run_recursion` and recomputes the status from data and folds only
(`estimator.py:4723`). For a baseline the status depends on the learners, so a replay of an
adaptive fit stamps `influence_curve`, and `_fitted_replay_matches` then fails. Section 3 also
omits `longitudinal_truncation_curve`, the `LongitudinalConfig.estimator` literal (658, 824),
`_ESTIMATOR_TITLE` (296), and the assessment capability sweep (`_capability_sweep_support.py:860-862`).
Q6 points users to the truncation curve.
Remedy: add these entries to section 3. Store the learner-dependent status inputs in the replay
recipe. Add sweep rows for both estimators. Decide whether g-computation offers a truncation curve
(its estimate reads no `g`), and refuse it by name if it does not.

### Minor

- m1. A `StatusRecord` has one `summary_label` and one `diagnostic_noun`. Section 2.5 gives
  `adaptive_baseline_plugin` two labels (`untargeted-curve se`, `fixed-mechanism se`). Use one
  label, or two statuses. `test_the_summary_labels_are_distinct` passes either way.
- m2. `GLM.score(x, y, w)` returning score contributions clashes with the scikit-learn
  `estimator.score` metric that searches and CV call. Rename it, for example to
  `score_contributions`.
- m3. "`auto` reads the task the engine passes": `fit_learner` calls `model.fit(x, y,
  sample_weight=...)` with no task (`_fitting.py:187`). Infer the task from the dtype
  (`as_target` casts classification targets to int) and document it.
- m4. `CrossFitting()` defaults to `enabled=True, n_folds=10` (`methods.py:232-233`). The plain
  `estimate(method="gcomp")` would hit the cross-fitting refusal. Default both Methods to
  `CrossFitting(enabled=False)`.
- m5. Q4: a diagnostic-only mechanism can abort a g-computation fit through GLM separation,
  `preflight_mechanism_support` or `preflight_known_mechanisms`. Refusing `density_bins`/`ratio` on
  g-computation conflicts with fitting the density for support diagnostics at a continuous MTP node.
  Make a diagnostic-mechanism failure degrade the diagnostic only.
- m6. W6 as written uses a forward difference and compares with `IF_i / n`. With observation
  weights the derivative is `IF_i / (n w_i)`, because the reported curve carries `w_i`. Use central
  differences and fit GLMs to a step tolerance of 1e-14. `toy_curves.py` reaches 4e-10.
- m7. K2 for Hajek can sit near 1 (toy: 1.011, against 1.369 for HT). The design test must predict
  the ratio per normalization and show that the reading is powered. W7's 1% threshold needs the
  same check.
- m8. Clusters and observation weights inherit LTMLE's few-cluster floor, which
  `clustered-few-cluster-tmle` measured for LTMLE only. State that the floor is inherited, or add a
  clustered cell.
- m9. Docs list: add `natural-extension-verdicts.md` (the 2.6 record), `references.md`,
  `architecture-invariants.md` (the shared-machinery paragraph at 584), `longitudinal-tmle.md` (the
  "Reach for" lines at 23-26 and the refusal tables), `docs/api/methods.md` and
  `docs/api/object-index.rst`. Tests: `test_documentation_api.py:EXAMPLE_TARGETS` (SDRMethod and
  IPSIMethod are on the spine at 63-64), `test_estimator_contract.py` (130, 160), and the capability
  sweep. No other file under `docs/` or `tests/` names X41.
- m10. The `adaptive_baseline_plugin` reason says "data-adaptive learner", but it also covers a
  parametric scikit-learn `LogisticRegression` (Q2). Name both cases in the reason.
- m11. A full-refit bootstrap draw can raise `DataError` on separation. Declare how the bootstrap
  counts such a draw, and never drop it silently.
- m12. W5 at 1e-12 needs the GLM score tolerance stated. Newton stopping at a step tolerance of
  1e-10 can leave `P_n U_t` above 1e-12 relative.
- m13. `g_bounds` passed to g-computation changes no estimate. Say so in the docs, or refuse a
  non-default value.

### Nits

- n1. `docs/roadmap.md:383` cites the stacked-equation step, which is at line 381.
  `_inference_status.py` "183" is 174.
- n2. The cross-fitting refusal text names only `SequentialGComputation`. Name the estimator
  that was called.

## Answers to Q1-Q7

| # | answer |
| --- | --- |
| Q1 | Agree: default `GLM()` main terms, with two conditions. M9 applies to continuous outcomes. `summary()` states the parametric-model condition next to every interval. GLM failures (separation, aliasing per M2) refuse with a remedy |
| Q2 | Agree: no. Phrase the status reason as in m10 |
| Q3 | Agree |
| Q4 | Fit the mechanism for diagnostics, but never let it refuse a g-computation fit (m5) |
| Q5 | Agree: Hajek default, as in ltmle `CalcIPTW` |
| Q6 | Agree: `(0.01, 1)` on the cumulative product. The interval covers the target only where the bound does not bind at the truth. The truncation curve needs M11 |
| Q7 | Ship, with the multi-branch derivative (B3), support diagnostics, and one registered cell (M10) |

## Other checks

- The new status, with `reopened_by="F32"` and a new future-investigation row, is consistent with
  the registry tests and the roadmap rules. Precedence after `estimated_weight_plugin` is right,
  because both are fit-level statuses. A fit-level status is the better design: every estimate
  reads the same regressions. A refusal would contradict the roadmap text ("reports a point
  estimate only, under a status"). F32 can cite undersmoothed-HAL plug-in results as a reopen route
  once one is read.
- Refusing cross-fitting is right. A parametric M-estimator needs no sample splitting, and a
  cross-fitted plug-in or IPW with data-adaptive nuisances keeps its first-order bias.
- The refusal list is complete apart from M7 (`weights_estimated`). Learned rules,
  estimated-density `Stochastic` and continuous static assignments are refused upstream
  (`refuse_regimen_rules`, `refuse_continuous_assignments`). List them in the pinned refusal tests.
- Replicate sizing: per-cell pass probability ≥ 0.90 (AGENT-BRIEF) or family-wise ≥ 0.95 both
  work. At about 50 gated cells, family-wise 0.95 needs R near 4,000. No finding beyond computing
  it in the design test.
