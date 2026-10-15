# X58 plan review (Opus high, plan stage)

Reviewer: Opus high plan reviewer, 2026-10-14. Plan: `X58-plan.md` rev 1. Code read at
`cleverly-tmle` `507aa11`. Review probes and logs: `reviews/x58/review/` (listed in section 4).
The plan's own probes were re-run where cheap (`x58_quad_null.py`, which had no log).

## 1. Verdict

The derivation is right, and the review checked it numerically. The fitted per-arm estimator is
the stated stacked Z-estimator. The analytic Jacobian matches a central finite difference to 1e-9
on nonzero blocks, including a law with eps* = -0.10. The closed form of 2.3 is correct. The
2.8 statement about `psi*`, and the correction to `hard-stop-review.md:175`, are correct. A
4,000-draw Monte Carlo per sample size confirms calibration at n = 500, 1,500 and 6,000. Two
misspecified-outcome Monte Carlos confirm calibration for `psi*`.

The plan has **no BLOCKER**. It has **8 MAJOR** findings, all in the evidence and code design.
Four witnesses or cells cannot see the term or mutation assigned to them (M1, M2, M3, M4, M6).
One witness that the derivation relies on is missing (M5). The numerical-refusal design names a
class that does not exist and bypasses the status machinery that contrasts rely on (M7). An
admitted X58a fit would publish `rr` and `or` intervals through `ratio()` before their part
ships (M8). Each finding has a concrete, cheap remedy. None of them trades statistical quality
for cost.

## 2. What the review confirmed

| claim in the plan | check | result |
| --- | --- | --- |
| the stack reproduces `CTMLE` | stage table against `ctmle.py:1466-1603`, `_fit_per_arm_factors` (`ctmle.py:2617-2729`), `targeting.py:281-470`, `fluctuation/iterative.py:484-616,675-686` | correct, with one omission (m1: the post-fluctuation re-shrink) |
| analytic Jacobian `x58_quad.jacobian` | independent re-implementation of `theta -> P U(theta)` from the stage table, central FD, `review/fd_jacobian.py` | nonzero blocks agree to relative 4e-9 (M1 law, eps0* = -0.102), 2e-5 (pseudo-true law; the worst block is 2e-6 in size), 2e-7 (bound law L3, 16% clipped) |
| closed form 2.3 (`kappa_a`, `d_a`, `e_a`, vanishing `gamma` blocks) | re-derived by hand from the block-triangular solve | correct. Under a correct outcome model, `A_{eps,gamma} = A_{psi,gamma} = 0` and `A_{eps,beta} = -e_a` exactly. `kappa_a = 1` and `d_a - e_a = c_a` follow by the tower property when `G` is the projection and no bound binds |
| 2.8: `psi* - psi_0 = E[(1 - g_0/G~*)(Q* - Qbar_0)]`; knowing `g_0` does not move `psi*` | re-derived from the eps equation | correct (with `G~`, the clipped mechanism: `G*_a = g_0` must hold after the clip). The correction of `hard-stop-review.md:175` is right |
| calibration at the truth | `review/mc_large.py`, 4,000 draws per n, seeds disjoint from the plan's | SE ratio (ATE) 1.002, 0.992, 1.008 at n = 500, 1,500, 6,000; 99% intervals [0.974, 1.030], [0.963, 1.025], [0.982, 1.038]; coverage 0.946, 0.945, 0.955. Shipped curve 0.848, 0.838, 0.852 |
| calibration for `psi*` under a wrong outcome model | `review/mc_pseudo_true.py`, 3,000 draws, n = 1,500 | P1 (no `W1`, the plan's cell): ratios 1.013, 1.022, 1.015; coverage of `psi*` 0.954, 0.953, 0.959; of `psi_0` 0.55, 0.56, 0.30. P2 (no intercept column, eps0* = -0.10): ratios 1.021, 1.015, 1.013; coverage of `psi*` 0.959, 0.950, 0.956 |
| part (c) expansion of 2.9 | algebra | correct. With near-equal folds, row `i` enters the training fits with total weight `sum_{v != v(i)} (n_v/n)/(n - n_v) = (1/n)(1 + O(V/n))`. The remainder is `O_P(V n^{-3/2})`, smaller than the stated `O_P(V/n)`. The held-out empirical-process argument is the standard one. `gamma_{-v}` reads `beta_{-v}` on its own training rows, so its expansion carries the generated-regressor term inside `P_{n,-v}` |

Two numbers in the plan's summary are mislabelled (n1). The 1.038 ratio at n = 6,000 was Monte
Carlo noise: 4,000 draws read 1.008.

## 3. Findings

### MAJOR

**M1. The joint covariance cell has nothing to measure.**
Evidence: on `binary_active` the cross-arm correlation is 0.000 at the law (`quad_study_law.log`),
because the two arm indices `0.8 W1 - 0.8 W2` and `0.8 W1 + 0.8 W2` are uncorrelated
(`oat_per_arm_laws.py:406-411`). On W-d it is 0.039, and on `binary_sharp_null` 0.081 (the
re-run of `x58_quad_null.py`). The Monte Carlo SE of a correlation at R = 2,000 is about 0.022. A
curve that drops the cross term moves the ATE SE by 2% on W-d. That is inside every cell's
band. So the cell passes whether or not the covariance is right. The roadmap acceptance row
"joint effects" (`docs/roadmap.md:1044`) is then unmeasured. `review/joint_law_search.log`
shows laws where the term is material and the shipped deficit stays:

| law (shared prognostic index, `g` of `binary_active`) | corr | ATE SE ratio with the cross term dropped | shipped ratio |
| --- | --- | --- | --- |
| `logit Qbar = ±0.3 + 2.5 W1 + 0.8 W2` | 0.246 | 1.151 | 0.834 |
| `logit Qbar = ±0.3 + 3.5 W1 + 0.8 W2` | 0.337 | 1.228 | 0.834 |
| `g = expit(0.4 W1 + 0.8 W3)`, `logit Qbar = ±0.3 + 0.8 W1 + 3.5 W2` | 0.387 | 1.278 | 0.925 |

Remedy: run the `joint` cell on a shared-prognosis law with a correlation of at least 0.3. Gate the
ATE SE ratio and coverage there. Gate the covariance against the Monte Carlo covariance. Add a
"cross term dropped" negative control on the same draws, which must fail the band (expected
ratio about 1.23). Keep W6 as written: it is an exact identity, so it does not need a large
correlation.

**M2. W2 cannot catch its second mutation, a reversed `c' IF_beta`.**
Evidence: `review/reversed_term.log`. On `binary_active`, write the stacked ATE curve as
`D + T`, where `D` is the shipped curve. Then `corr(D, T) = -0.000`. So
`Var(D - T) = Var(D + T)`, and the reversed curve has the full SD 1.1234 (ratio 1.000). The plan
says "ratio well above 1.2" (`X58-plan.md:407`). On the U-shaped law the reversed ratio is 1.028,
still inside a 3% tolerance.
Remedy: remove the reversed-sign mutation from W2. Assign it to a row-wise check: W3 catches it,
because `corr(D + T, D - T) = (Var D - Var T)/(Var D + Var T) = 0.43`, far below 0.999. W2 keeps
the shipped-curve mutation (ratio 0.845).

**M3. W4 cannot catch "a curve that forces `kappa = 1`".**
Evidence: the corrected curve is `-A_n^{-1} U_i`. `kappa` is not a stored quantity of that curve.
A "`kappa_a` from the fit" computed as `P_n[v H]/P_n[R v H^2]` (`X58-plan.md:140`) stays
correct when the curve is mutated, for example by `A_{psi,eps} := -A_{eps,eps}` as in
`x58_quad.py:178-179`. W1 does not cover it either on its declared law: the mutation changes
`J[psi, eps]` from `E[vH]` to `E[R v H^2]`, which are equal when `kappa = 1`. Also, `kappa` moves
the arm SE by at most 2% (`review/kappa_arm_effect.log`: U-shaped law, cubic `G`, `ey0` 1.020).
So no study cell can see it either.
Remedy: make W4 a row-wise identity on the quadrature grid of the U-shaped law (`kappa_0 = 0.937`).
Run the production `_oat_stack` there, and compare each row of the arm curve with
`(q - psi) + kappa R H (Y - q) + (d - kappa e)' IF_beta`, to 1e-10 (eps* = 0 exactly at the law,
so the identity is exact). The forced-`kappa` mutation then fails by about
`|kappa - 1| |R H (Y - q)|`, which is about 0.06 per row. Keep the convergence of the fitted
`kappa` as a reported diagnostic only.

**M4. W1's law is blind to every clip mask in the Jacobian.**
Evidence: `review/fd_clip_mask.log`. On the plan's W1 law (`binary_active`, no intercept column),
`g_bounds` never binds (clipped share 0.000). Dropping the mask `m` changes `J` by exactly 0.0.
On the bound law with a correct outcome, the mask enters only through terms multiplied by `eps*`
or `E[Y - Q* | A, W]`. So it changes `J` by 2e-10, which is FD noise. No law in the plan or the
probes reaches the `alpha` clip (`q` outside `[0.0005, 0.9995]`) or the basis clip
(`q < 1e-6`). CLAUDE.md requires a nonzero witness for a mask that can vanish.
Remedy: run W1 on two laws. Law L3 is the steep-`g` law W-c with `g_bounds = (0.05, 0.95)` and an
outcome design with no intercept column: eps0* = -0.049, 16.4% of arm-0 rows are clipped,
dropping the mask moves `J` by 0.097, and the FD agreement is 1.8e-7 relative. Add a constructed
grid with mass beyond the `alpha` bound and below the basis clip, so that `mq` and the basis-clip
indicator each have a nonzero witness. Add the mask-dropping mutations to the mutation list.
Also note that on the plan's W1 law only arm 0 lacks a free intercept (`x = [A, W, A W]`), so
eps1* = 1e-14 and every arm-1 `gamma` block is zero (`review/fd_jacobian.log`, M1). An
arm-indexing bug that touches only arm 1 passes. Use a design with no arm intercept for either
arm, such as `[1, W, A W]`, or run each arm's mirror.

**M5. No witness checks that the stack's `U` is the system that the code solved.**
Evidence: W1 differences the stack's own `P_n U`. A wrong `U` (a stage that differs from the fit)
passes W1. W2 and W3 see only gross errors. The plan's representation was checked on three draws
by the probe (`X58-plan.md:100-102`), not by a test on the production path. Known differences
between the stage table and the code already exist (m1). The production stack also has to
reproduce the mechanism prediction clip to `[0, 1]` (`ctmle.py:2715-2717`), `g_bounds`, the basis
clip, the outcome scaler and the arm columns.
Remedy: add W0. On every admitted fit in the unit tier (binary, bound law, bounded outcome, the
misspecified law), read the production arrays and assert `P_n U_i(theta_n) = 0` block by block:
the outcome score, each arm's mechanism score, each fluctuation score and each `psi` row. Use the
solver tolerance with a named absolute floor. Add mutations: a basis without the intercept, a
`Q*` without the final re-shrink, and the wrong arm column. Each one must leave a nonzero score.

**M6. The bounded-outcome cell makes the scale factor invisible.**
Evidence: the cell declares `q_bounds = (0, 1)` with `Y ~ Beta` (`X58-plan.md:445`). The
curve is "times the scaler range" (`X58-plan.md:330-331`), and that range is 1. A mutation that
drops the range, or applies it twice, leaves every number unchanged. This is the CLAUDE.md pattern
of a term that vanishes at the chosen law.
Remedy: draw `Y = lower + (upper - lower) * Beta(...)` with `(lower, upper) = (2, 10)`, declare
`q_bounds = (2, 10)`, and add the dropped-range mutation to W2 or W0.

**M7. The numerical-refusal design names a class that does not exist and bypasses the status
machinery that contrasts rely on.**
Evidence: `InferenceError` is not in `src/cleverly/exceptions.py`, and the RM42 plan does not add
it (RM42-plan 3.1 adds `RefusalReason` codes only). `INFERENCE_GAP` is the theory-gap code: "every
status record is an inference gap" (RM42-plan 3.1). An ill-conditioned block on one fit is not a
theory gap. `std_error` refuses through the status only (`inference/influence.py:804`,
`refuse_inference(self.inference, ...)`). A refusal that is "not a status" (`X58-plan.md:380-381`)
therefore needs a new per-estimate path. `smooth_contrast`, `covariance()`, the band, `to_dict`,
`summary()` and `save()` must each honour that path. Otherwise a contrast of the refused estimate
computes an interval from whatever curve is stored. In the study harness, `CapabilityError` is
`FATAL` and `DataError` is `RECORDED` (`validation/_failures.py:30-50`). The class choice
therefore decides whether one ill-conditioned replicate stops the whole study.
Remedy: use the existing parameter-status mechanism. `PARAMETER_STATUSES` and
`constant_node_plugin` read one fitted quantity, and `smooth_contrast` and `median_estimates`
already propagate them (`docs/architecture-invariants.md:148-162`). Add a parameter status for a
failed stack, such as an ill-conditioned block or an unsolved fluctuation. Keep the plug-in curve
on that estimate. The existing inheritance then withholds every derived interval. Pick the
reason code with the RM42a owner. Declare the replicate policy for the n = 500 rung. Measure the
refusal and separation rates in the pilot.

**M8. An admitted X58a fit would publish `rr` and `or` intervals through `ratio()` and
`contrast()`.**
Evidence: `ratio()` and `contrast()` "inherit the inference status of the estimates [they read]"
(`estimators/base.py:942-1080`). On an admitted fit, `result.ratio("ey1", "ey0")` therefore
returns a Wald interval on the log scale. The plan scopes `rr` and `or` to X58b with their own
witness and cells (`X58-plan.md:55,191,276`). The roadmap says "Each extension enters through its
own acceptance cells" (`docs/roadmap.md:972`).
Remedy, preferred: bring the binary `rr` and `or` into X58a. They are the delta method on the
stacked arm rows, which `smooth_contrast` already applies. Add the gradient witness of 2.9 and
one `rr` cell on the log scale. Alternative: give a nonlinear derived contrast of an admitted fit
a withholding status until X58b, and test it. The predicate's "requested estimands" axis does not
see post-fit contrasts, so either remedy needs its own test.

### MINOR

**m1. The stage table omits the re-shrink after each fluctuation step.** `apply_logistic` returns
`.shrunk(alpha)` after every iterative step (`fluctuation/iterative.py:675-686`, `:572`). So `Q*`
is `clip(expit(logit(clip q) + eps H))`, and on a clipped row it depends on the path of steps.
`dQ*/deps = 0` on a row where the outer clip binds. The probe's `dqs_de = v H` is then wrong on
that row. This does not bind on any studied law. Remedy: write the outer clip into 2.1 and carry
its indicator in the Jacobian. Alternatively, count the rows where it binds and refuse through
M7's status when the count is not zero. W0 (M5) detects a mismatch either way.

**m2. C-solve cites the wrong solver.** `_negligible_bar` (`targeting.py:173-215`) is the DR-TMLE
reduction loop's bar. The per-arm fit uses `solve_fluctuation`, which declares convergence by
`relative_score <= tol` (`fluctuation/iterative.py:579-584`). Remedy: key C-solve and the 3.5
refusal on `Fluctuation.converged` and the absolute score at the realised `n`. Alternatively, use
`validation.score_check`.

**m3. State the conditions of 2.7 as Theorem 5.21 needs them.**
- 5.21 needs a Lipschitz bound `||U_t1 - U_t2|| <= Udot ||t1 - t2||` with `P Udot^2 < inf`, and a
  consistent `theta_n`.
- The outcome score's Lipschitz constant is about `|x|^2`, so the condition needs `E|x|^4 < inf`.
- "Bounded features" (`X58-plan.md:242`) is not the case for the study's Gaussian `W`.
- Add consistency: each stage is a concave log-likelihood or a monotone one-dimensional score.
- Add the consistency of `A_n` with indicator terms: Glivenko-Cantelli, plus C-clip continuity at
  `theta*`.
- With `g_bounds="auto"`, `lo_n -> 0` (`utils/bounds.py:111-118`), so "`G~ >= lo > 0`" fails.
  C-moments then needs `G*` bounded away from 0 and 1.

**m4. The plan says nothing about `g_bounds="auto"`, the default.** With auto bounds and a wrong
outcome model, `psi*_n` moves with `n` whenever the bound binds. The docs must say this. The study
covers declared bounds only, but users get `auto`. Remedy: add one `auto` cell on
`binary_active`. At n = 1,500, `lo = 0.0177` is tighter than the declared 0.01. Also state the
moving target in the summary text.

**m5. "It reads the fitted learners ... already on the result; no refit" is not true at
`507aa11`.** `fit_on_rows` returns a fitted clone that `_fit_per_arm_factors` discards
(`ctmle.py:2712-2720`). `NuisanceEstimates` has no model field (`_nuisance.py:486-514`). Only
`diagnostics_` survives. Remedy: have the learners publish `coef_`, the convergence flag and the
score norm in `diagnostics_`. The per-arm path already keeps those per arm (`ctmle.py:2718-2720`).
Alternatively, add an explicit coefficient field to `CTMLEOutcomeAdaptiveFit`. Plan the plumbing
in 3.2.

**m6. The rationale for the dual-curve design in 3.4 does not hold, and the design has a cost.**
No registered study fit can be admitted, because every registered fit uses sklearn pipelines.
So no registered number moves under either design. The plan's design breaks the documented
invariant "on an ordinary estimate [`plugin_std_error`] is `std_error` under a name that makes no
coverage claim" (`inference/influence.py:812-818`). It also forks the one study reader
(`schema.py:46-76`), and every derived path must carry two curves. Remedy, preferred: on an
admitted fit, `influence_curve` is the corrected curve and `plugin_*` read it. The
adaptive-propensity SE goes to a diagnostics entry. The new study then uses `reported_inference`
unchanged. If the plan keeps its design, it must list the `ParameterEstimate` field,
`_plugin_std_error`, `smooth_contrast`, `median_estimates`, the band, `to_dict` and
serialization changes.

**m7. The list of callers of the flag is incomplete (3.3).** The plan does not list:
- `src/cleverly/_inference_status.py:246` (a status reason that names the flag);
- `ctmle.py:119` (the module docstring);
- `tests/studies/canonical_ctmle_oat_per_arm.py:38,158,283,287,299` (`revert_flag`, `joint_cell`);
- `tests/studies/ctmle_oat_per_arm_properties.py:576` (`revert_flag_red_cells`);
- `docs/technical-reference/method-evidence/outcome-adaptive-per-arm-c-tmle.md:164`.

The manifest `tests/canonical/drtmle_oat_per_arm/manifest.json:25,118` records the flag. It
describes what ran, so it stays as it is. The study-only hook of 3.4 is also underspecified.
After the flag goes, the band is built only for a status that supplies inference. The hook must
therefore force the status for that one fit without starting the stack, because the stack needs
the parametric learners. Alternatively, the study builds the band from the plug-in curves with
the public band function. State which, and keep the 20-seed A/B replay.

**m8. Make the predicate an allow-list over every constructor option.** The `TMLE` and `CTMLE`
options include `screen_treatment`, `nuisance_bound`, `step_size`, `targeting_scheme`,
`cv_evaluation`, `learner_folds`, `interventions`, `policies`, `incremental`, `msm`,
`multiplier_kind` and `n_bootstrap` (`tmle.py:825-880`). `screen_treatment` wraps the
mechanism learner in a pipeline. An allow-list refuses a future option by default. Further:
- Check the learner type exactly (`type(x) is ParametricOutcome`), so that a subclass that
  overrides `fit` is refused.
- A callable `features` can be data-dependent, for example knots placed at quantiles. Admit only
  a declared vocabulary, or document that the callable must be a fixed function. Affine
  data-derived transforms are harmless by invariance.

**m9. RM42b's support rows have no learner axis.** RM42-plan 9.3 keys a row on target,
estimator, outcome, weighting, splitting, inference and pinned options. The X58 predicate keys
on the learner class. Remedy: send the learner-class axis to the RM42b plan now (its own review
is pending). Also state whether RM42b is a hard dependency of step 3. Making it soft avoids
blocking X58 on RM42b's Q1 decision for Eric.

**m10. W5's algebra is wrong.** "The curve equals the shipped curve times `kappa`"
(`X58-plan.md:410`) is not the identity. With the outcome pinned, the identity is
`(q - psi) + kappa R H (Y - q)`: only the residual term scales. On a sample, eps_n is not 0, so
the `gamma` blocks are `O_P(n^{-1/2})` and nonzero. Remedy: state the identity exactly and
evaluate it on the quadrature grid, where eps* = 0. If the identity runs on a sample, use an
`O(n^{-1/2})` tolerance.

**m11. The quadrature convergence pin fails on the kinked law.** `review/quad_nodes.log`: on
`binary_active` the relative change from 30 to 40 nodes is 8e-10. On W-c with
`g_bounds = (0.05, 0.95)` it is 6.7e-4, and from 40 to 50 nodes it is 2.5e-5. Remedy: integrate
piecewise at the kink. The kink is a level set of a one-dimensional index. Alternatively, pin a
tolerance measured per law, and use the 50-node value as the reference for the bound law's
truth and `kappa`.

**m12. The `kappa_law` and `bounds_active` cells cannot see `kappa` or the mask.** Forcing
`kappa = 1` moves the SE by at most 2.0% per arm and 1.0% for the ATE
(`review/kappa_arm_effect.log`). On the bound law with a correct outcome, the mask is invisible
(M4). Both cells are valid calibration cells on non-projection laws. Remedy: relabel their roles
as "calibration where `kappa != 1`" and "calibration with a binding bound". Name W4 (M3) and W1
(M4) as the evidence for the terms. Optionally, add L3 (wrong outcome and a binding bound) as a
cell. There, forcing `kappa = 1` moves the ATE SD by 4.5% and dropping `gamma` by 0.6%
(`review/fd_clip_mask.log`).

**m13. The power cell has nothing to discriminate.** At n = 2,000 on `binary_active`, the exact
power is `Phi(0.1186/(1.1234/sqrt(2000)) - 1.96) = Phi(2.76) = 0.997`. A 50% wider SE still
gives 0.93. Remedy: choose `n` so that the exact power is 0.80 to 0.90 (about n = 700), and
compute the floor in the design test (AGENT-BRIEF, power-cell sizing).

**m14. No test covers retarget or refit of an admitted fit.** Add three tests: a retarget to a
non-admitted estimand, a refit with a changed configuration, and a contrast of `ey1` and `ey0`.
The contrast must equal the stacked `ate` row exactly. RM42b's M4 pattern (the `_derived.py`
retarget) applies.

**m15. Make the conditioning refusals invariant to reparametrization.** The basis
`(1, l, l^2, l^3)` with `|l|` up to 13.8 is badly scaled. The fitted `G` and the curve are
invariant to the scaling of the basis, but a raw reciprocal condition number is not. Remedy:
equilibrate the columns, or orthogonalize the basis internally, before the `1e-12` tests in 3.1
and 3.5.

### NIT

**n1. The summary mislabels two numbers.** The values 1.1231 and 1.1233 "measured"
(`X58-plan.md:26`) are mean stacked SEs times `sqrt(n)`. The measured spreads in the plan's
own logs are 1.109 and 1.082. The 4,000-draw re-run gives 1.118, 1.132 and 1.114 at n = 500,
1,500 and 6,000. "Where the shipped curve reads 0.856 and 0.877" are SE ratios, not coverages.

**n2. 2.3 gives the wrong reason why the `gamma` blocks are small.** The plan says the arm
intercepts make eps* nearly 0. With no intercept column, eps0* = -0.10 and dropping `gamma` still
moves the ATE SD by 0.02% (`review/fd_jacobian.log`, M1). On L3, dropping it moves the SD by
0.6%. The terms nearly cancel between the eps and `psi` rows. They are not small because eps*
is small.

**n3. Keep the general case in the correction.** The correction in section 9 of the roadmap text
at `:955-956` should keep "for a wrong outcome model, every block enters".

**n4. 2.8 can claim more for `psi*`.** `psi*(P)` is pathwise differentiable in the nonparametric
model under 2.7, and the stack is asymptotically linear with that gradient. So the estimator is
regular for `psi*`, and locally uniform coverage of `psi*` follows. The irregularity applies to
`psi_0` off the outcome model. This is optional, but it sharpens the docs.

**n5. 1.2 gives no reason for the default-`alpha` restriction.** 1.2 restricts `alpha` "(section
2.6)", but 2.6 treats any `alpha` under C-clip. State the reason, or admit any `alpha`.

**n6. Cross-check `psi*` with a production fit.** Compare the quadrature `psi*` of the pseudo-true
cell with one production fit at n = 2e6. The SE is about 8e-4, against a 0.037 gap from `psi_0`.
The cost is negligible, and the check makes the truth independent of the stage table.

## 4. Review probes

Each probe is under `reviews/x58/review/` with its log beside it. Each reuses the plan's
`x58_probe.py` or `x58_quad.py` and runs in under 3 minutes on 4 cores.

| script | what it measures | finding |
| --- | --- | --- |
| `fd_jacobian.py` | the analytic Jacobian against a central FD of an independent `P U(theta)` on 4 laws | section 2; M4 (arm-1 blocks zero); n2 |
| `fd_clip_mask.py` | whether W1 can see the `g_bounds` mask | M4 |
| `mc_large.py` | 4,000 draws at each of n = 500, 1,500, 6,000 on `binary_active` | section 2; n1 |
| `mc_pseudo_true.py` | coverage of `psi*` under two wrong outcome models | section 2 |
| `joint_law_search.py` | laws where the cross-arm covariance is material | M1 |
| `reversed_term.py` | the SD of a reversed generated-design term | M2 |
| `kappa_arm_effect.py` | how far `kappa` moves each arm's SD | M3, m12 |
| `quad_nodes.py` | quadrature convergence on a smooth law and a kinked law | m11 |

The plan's `x58_quad_null.py` was also re-run (no log existed; now `review/quad_null_rerun.log`). On `binary_sharp_null`, the ATE
SD is 1.0677, the correlation is 0.081, and the shipped ratio is 0.833.
