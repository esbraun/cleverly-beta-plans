# X158-F2 fix plan: one functional for the continuous-dose MSM

Rev 5.1, 2026-12-07 (plan reviews 1 to 4 folded in; review 4's re-check: clean for part A). Two PRs: part A fixes the estimand on the
existing arm path; part B tiles it for scale, proven bit-identical to part A. Finding:
[X158-F2](../../../../external-review/library-audit-2026-12-06/findings/X158-F2.md).
Pinned cleverly-tmle `4e57880a`. Depends on X158-F1 (label withheld, cleverly-tmle #1030).

## Problem

`MSM.linear(doses=grid)` on a continuous treatment defines the plug-in and the Gram matrix with
trapezoid weights on the user's grid (`msm.py:1100-1128`). The fluctuation's node covariate
`h phi(d_j) / g(d_j | W)` (no quadrature mass, `clever_weights = h`) and the observed-dose
covariate `h(A) phi(A) 1{A in [d_1, d_K]} / g(A | W)` (`estimators/targeting.py:433-490`) form one submodel
indexed by `(a, W)`, and its score is the efficient influence function of the Lebesgue integral

    beta = argmin_b E int_{d_1}^{d_K} h(a, V) {B(phi(a, V)'b) - Q(a, W) phi(a, V)'b} da,

not of the trapezoid sum. A point evaluation of `Q(a, W)` at a fixed dose of a continuous
treatment has no influence function, so the trapezoid functional is not pathwise
differentiable. The fit solves the integral's score but reports the trapezoid functional of
`Q*`: `Psi_T(Q*) - Psi(Q0) = (Psi_T - Psi)(Q*) + [Psi(Q*) - Psi(Q0)]`, and the first term holds
`eps' x (trapezoid - integral)[h phi Q*(1 - Q*) / g]`, an `O_P(n^-1/2)` term with a constant that
does not vanish (first-order variance missing from the IC) and, with a wrong `Q`, an `O(1)` bias
that breaks double robustness. Measured (probe `p06_cmsm.py`): oracle `Q`, grid (1.5, 2.5, 3.5),
n = 8,000: spread 1.8 to 2.2 times the reported SE. On a 41-dose grid of the same interval the
SE ratio is 0.97 to 1.01 (29 replicates), which isolates the quadrature as the fault. The
registered `continuous_*` cells mix this with a misspecified 6-bin density, so the oracle-`Q`
probe and the 41-dose control are the clean evidence. Ruled out by the review: the density
reading (`density_at` and `_density_on` read the same cached knots, `density.py:1146-1179`), the
link (identity and logit show the same SE ratio), dose atoms (refused without `policies=`).

## Estimand (the change users see)

The estimand is the integral above. `[d_1, d_K]` is its dose range and `h` its weight; both are
declared before the data, as now. `doses=` no longer weights the doses: it gives the range and a
set of required breakpoints of the quadrature, so at least two increasing doses are needed
(today three). Kinks and jumps of `h` or `phi` belong among `doses=`, where they become
breakpoints. This is the continuous-treatment MSM of Neugebauer and van der Laan (2007), with the
projection weight integrated against Lebesgue measure, as the smoothed dose-response curve
already does. No backward compatibility: the trapezoid reading is removed, not kept as an option.
A discretised-arm MSM (finite doses as arms) stays available as a different estimand through a
discrete treatment.

EIF (identity, log and logit canonical losses):
`D = M^-1 [h phi(A) 1{A in [d_1, d_K]} (Y - Q) / g(A | W) + int h phi (Q(a, W) - m(a, V; beta)) da]`,
`M = E int h m'(eta) phi phi' da`. Observation weights tilt `P` (the existing `w / mass`
normalisation); strata use the existing `I(S = s) / P(S = s)` blocks with per-stratum `M`. The
existing `msm_coefficients` formula is this EIF once the columns are quadrature nodes.

Stronger positivity: `g > 0` on all of `[d_1, d_K]` wherever `h > 0`, not only at the grid. Fits
with a gap bin or a range past the observed doses refuse more often, and `1/g` at the range's
ends is larger. The docs say so.

Remainder: split the quadrature error of `int h phi Q*` into (i) the `Q0` part, deterministic
and `o(n^-1/2)` when `h phi Q0` is piecewise smooth between breaks; (ii) the `eps` part, the
error on `h phi Q (1 - Q) / g`, controlled because the binned density is exp-linear between an
edge and a centre and those are breaks; (iii) the `Q_hat - Q0` part, which needs `Q_hat(., W)`
smooth on each piece. For a smooth learner the composite rule is effectively exact. For a
learner with steps in `a` (trees, zero-order HAL, binned regressions), the error is about
`TV x piece / nodes`, not `o(n^-1/2)` in the worst case, and with a fixed `density_bins` the
pieces never shrink. The docs state this condition; the doubling check (step 3) is its guard and
acts on the label.

## Construction, part A (PR 1: the estimand on the arm path)

Part A changes what is estimated and nothing about how arms move. The quadrature nodes are arms
of the existing materialised path (`MSMSet.evaluate`, `msm.py:1100-1128`), so every reader,
solver, targeting scheme, retarget and serialisation path keeps working. `MSMSet.evaluate` takes
the rule as an argument, so its callers change: the fit (`tmle.py:6886`), the pre-learner stratum
rank check (`_strata.py:493`, on the coarse rule), `_freeze_msm`
(`sensitivity/_simulated_confounding_fixed.py:314`) and `refute.py:3505`; each builds the rule
from the fit's density settings (`density_bins`, phase-two rows) through one helper.

1. **Rule.** Built after preparing the data and before any learner. Breaks: the fitted density's
   bin edges and centres (read from the same rows and bin count the density uses:
   `fit_mask=phase_two`, `edge_rows`), the grid doses, clipped to `[d_1, d_K]`. On each piece a
   Gauss-Legendre rule with `nodes_per_piece` nodes, default 4. The dose curve keeps 8; the MSM
   carries the nodes as arms, so `K` sets its memory, and the measured GL4 error on an exp-linear
   piece (relative 5e-10, 4e-7, 6e-5 at log-density changes of 1, 2.3, 4.6 across a piece) shows 4
   is enough for the density part; for a learner with steps in `a` the error is `O(1/nodes)`
   under either, and the doubling check is the guard. After the density fit, assert that
   `density.edges` within `[d_1, d_K]` are among the breaks. A shared helper in
   `dose_response.py`, `composite_rule(lower, upper, breaks, nodes)`, is factored out of
   `DoseResponse.quadrature`; the dose curve's numbers stay bit-identical (tested), and the
   refactor is declared in `tests/canonical/provenance-revisions.md`.
2. **`MSMSet.evaluate`** evaluates the design and weight at the rule's nodes: `weights` = `h x GL
   mass`, `clever_weights` = `h`, `dose_values` = the nodes. The observed-dose arrays are
   unchanged. The fine rule's nodes (`2 x nodes_per_piece` per piece) are further arms, **appended
   after** the coarse ones; `MSMSet` records the coarse count and exposes `coarse_design` /
   `coarse_weights` (and the fine ones); every projection reader uses them: `solve_projection`,
   `msm_coefficients` through `TargetContext` (`tmle.py:8730-8731`), retarget,
   `truncation_curve`, `score_check`, bootstrap, the sensitivity sweeps, the per-stratum
   `msm.subset`, the constant-cell signature and `refute.py:3505`. So no zero column enters any
   solve (under logit and log, `_projection_state`'s
   `einsum(optimize=True)` would otherwise move `U` by about 3e-14). An arm covariate only moves predictions, never the score
   (`submodel.py:203-209`), and the score scale reads only the observed covariate, so the fine
   nodes follow exactly the coarse fit's path under every solver and scheme. Where fine arms are
   still visible: the linear fluctuation's out-of-range `UserWarning` scans every arm
   (`iterative.py:1517`; it keeps scanning every arm, which is
   correct since a fine node's prediction out of range is also worth the warning, and the docs
   say the warning covers the fine nodes), and `one_step` moves every arm on every
   step and rejected candidate (cost about 3x; documented). Positivity is checked
   at every node of both rules with `h` (`targeting.py:460`), so the fine nodes are checked for
   support too; its `DataError` (`targeting.py:462-468`) names the dose range and the first
   failing dose rather than "grid doses". After targeting, the plug-in projection is solved again on the fine rule's weights.
3. **Shift policy.** `quadrature_shift` = the largest coefficient change between the coarse and
   fine rules over its SE, recorded on the MSM record. Above 0.05 SE: a note in
   `result.warnings`, a `DataWarning`, and the coefficients' intervals lose `supported` (reason
   names the shift). No refusal; the fine-rule estimate is recorded alongside.
4. **Simulated-confounding replay.** The functional is the integral in every cell, whatever rule
   computes it. Each replay cell builds its own rule from its own data (its density edges and
   centres plus the grid), as a fresh fit does, so the edge assertion and remainder part (ii) hold
   in every cell. A known design is re-evaluated at the cell's nodes rather than looked up in
   `model.doses`: the scalar branch of `_FrozenDoseFunction.__call__` (`:194-203`) calls
   `function(dose, frame)`, returns `np.ones(n)` for a `None` weight, and its frozen `values` and
   `doses` fields are removed. The baseline-rows guard of `_FrozenDoseFunction` (`_BaselineRows.check_data`,
   `check_frame`, `_simulated_confounding_fixed.py:120-137, 159-163`) is kept as an explicit
   baseline fingerprint check on the continuous path. `_freeze_msm`'s per-draw consistency check
   (`:314-346`) compares each stored cross-fitting draw with a re-evaluation on the same original
   data, so it keeps full array equality, with the rule rebuilt from the fit's density settings. The replay records its own doubling check.
5. **Memory guard.** The arm path holds `(n, K)` arrays per arm quantity and an `(n, K, p)`
   design, `K` = coarse plus fine nodes. A measured model in the form of `node_memory`, fitted on
   this path (measured peaks within 0.7 to 1.0 of the model as the acceptance band), counts the arm arrays, the `S`-fold block-stacked arm covariates of a stratified fit
   (`tmle.py:8945-8952`) and the constant-cell signature copy (`tmle.py:9579`), and refuses
   before any learner above `max_memory_bytes` or the 4 GiB default, naming `nodes_per_piece`,
   `density_bins` and the part B limit; `planned_fits` raises the same refusal. Review 1 measured
   `K` about 360-512 at 8 nodes per piece for n = 2,000-8,000, so about 180-260 coarse plus twice
   that fine at 4: the calibration family (n up to 8,000) fits well inside the budget (review 4 measured
   peak RSS 1.14 GiB marginal and 1.47 GiB stratified at n = 8,000 on the L2 law; 3.19 GiB
   stratified at n = 16,000). A default stratified fit on the L2 range tops out near
   n = 18,000-20,000, lower on wider dose ranges; the docs and the PR state that ceiling.
   `max_memory_bytes` becomes a keyword of `TMLE` (today only `DoseResponseTMLE` has it): a public
   API addition with its docstring, setting the budget only. Large-n fits
   that run today on a short grid refuse until part B; the PR and the docs say so. The saved result
   keeps what retarget, `truncation_curve`, `score_check`, bootstrap and the sensitivity sweeps need
   (as today); its size grows with `K`, stated in the docs.
6. `nodes_per_piece` is a keyword of `MSM.linear` and `MSM` (a quadrature setting, not part of
   the estimand), default 4.

## Part B (PR 2: tiling for scale), requirements recorded now

Part B gets its own plan revision and review before implementation, and must equal part A on
fixed fits: bit for bit on the identity link, and to a declared relative tolerance (about 1e-12)
under logit and log, where block accumulation reorders sums. Requirements from reviews 2 and 3:

- The nodes leave the arm path: a lazy continuous `MSMSet` (declaration, rule, frame,
  observed-dose arrays), node blocks evaluated per node on the whole frame (user design functions
  and `_BaselineRows.check_frame` unchanged), `MSM.linear` in closed form; predictions through
  `dose_nodes` / `NodePredictions` / `_node_pass`, removing the per-dose `counterfactual` dict
  (`_nuisance.py:3173`).
- Targeting solves on the observed doses and replays at the nodes: record each outer iteration's
  converged inner-Newton `step` (`iterative.py:688-697`) and replay elementwise with the shrink,
  exactly as `apply_logistic` does; `_solve_linear` replays its single unshrunk step. A stratified
  MSM is one solve over the block-stacked covariate (`tmle.py:8023-8081`); its replay uses the
  stratified node covariate `I(S=s) H / P(S=s)` per block.
- Each solver and scheme is replayed or refused before any learner, by its real keyword:
  `targeting_scheme="fold"` (a step sequence per fold, replayed on that fold's rows), `one_step`
  (up to 20,000 accepted steps: refuse, or replay every accepted step with the cost budgeted),
  `step_bound=`, `stopping=` and `iterate="best"` (same map through `apply_logistic`, so a prefix
  replay is exact), `target_weights=True` (refuse; today it fails after the learners).
- Readers to move to the lazy form: the rank check (`_strata.py:493`), `tmle.py:6886`,
  `TargetContext.msm_design/msm_weights` and `msm_coefficients` (`targets/base.py:480-481,
  595-605`, built at `tmle.py:8730-8731`), per-stratum estimates (`tmle.py:8935-8960`),
  `_arms_read_by_code` (`tmle.py:8776`), the constant-cell signature and loop
  (`tmle.py:9576-9580, 9606`: define a constant cell on a continuous dose or return an empty set,
  tested), `base.py:1545`, `msm.subset` (`tmle.py:8686, 8907`), `NuisanceEstimates.arms`
  (`_nuisance.py:959`), `refute.py:3505` and `refute.py:1688` (keep `dose_values` truthy);
  `omitted_variable.py:2741, 4399` and `missingness.py:1126` are unreachable (refused upstream),
  with tests showing so.
- Post-fit surfaces (retarget `tmle.py:7282`, `truncation_curve`, `score_check`, bootstrap,
  sensitivity sweeps, the round trip in `tests/e2e/test_stratified_alternating.py:91-117`): keep
  `NodePredictions` in the artifact (size `K n 8`) or refuse on a loaded result with a named
  `Refusal`; part B's plan chooses.
- A memory model measured on the tiled pass, as `node_memory` was.

## Tests (fast tier, part A)

- **Exact identity, nonzero witness.** On law-weighted rows of a finite exact law with a
  piecewise-constant dose density (the law family of
  `test_dose_response.py::test_the_estimators_targeting_recovers_the_truth_from_a_wrong_outcome_regression`):
  the true density's bins, a **wrong** `Q`, the dose support extending beyond `[d_1, d_K]`, `Q`
  non-smooth across the density edges, a non-constant `h(a, V)`, strata, non-uniform
  observation weights. Once the score is solved, `U(beta0, Q*) = -P0 H (Y - Q*) = 0`.
  - **Nuisance injection.** The fit's own density is an exp-linear polygon (`density.py:42-58`),
    so `1/g` is not polynomial on the real path. The exact test therefore calls the targeting
    and projection steps directly, as
    `test_dose_response.py:570-630` does for the curve: a stub density returning the true
    piecewise-constant `g`, the wrong `Q`, and the rule passed explicitly (`MSMSet.evaluate`'s
    rule argument, breaks at the true bin edges). The "edges are breaks" assertion belongs to the
    fit path and is tested there, not on the stub.
  - Identity link, `fluctuation="linear"`, `Q` polynomial of degree at most 3 on each piece: the
    rule is exact, so the targeted fit equals the integral truth to `1e-10`.
  - Logistic fluctuation, and the log and logit links: `Q*` is not polynomial, so the truth is
    computed on the law rows with a 64-node rule per piece (as `_exact_rows` does), and the
    tolerance is `max(10 x gap, 1e-12)`, `gap` the measured difference between the fit's rule and
    that rule on the same `Q*`. This check is near a tautology for the estimate; its power comes
    from the mutations below, each of which must miss by far more.
  - Each case asserts the untargeted fit misses by more than 100 times its tolerance.
- **Gateaux oracle.** Complex-step derivative of the integral functional along `W`, `A | W` and
  `Y | A, W` scores of the same law, on a nonlinear `theta(a)`: matches the **reported** IC; the
  inner product of the reported IC with the `A | W` score is zero. Tolerance: 10 times the
  measured quadrature gap of the unperturbed fit, frozen (the IC comes from the coarse rule, the
  derivative from the integral). (Fills the missing "nonlinear continuous-dose Gateaux
  oracle" of `msm-projections.md`.)
- **Deliberate mutations**, run in the identity / `fluctuation="linear"` exact case, and in the
  logit case with the tolerance **frozen from the unmutated fit** (a gap measured on the mutated
  fit would grow with the mutation); each must miss by more than 100 times that tolerance: trapezoid weights on the grid (today's code); a rule without the density breaks; the
  GL mass multiplied into the node covariate; dropping the observed-dose indicator
  `1{A in [d_1, d_K]}`.
- **Implementation-level witness.** On the probe law at a fast-tier n: the estimate equals a
  64-node per-piece integral of the same targeted predictions (`Q*` at those doses from extra
  zero-weight arms of the same fit, through a test-only hook that adds them, about 4,000 arms
  at a small n kept under the memory guard and within `tests/ci-budget.json`; the trapezoid needs
  further arms at the grid doses, since GL nodes are interior) within a tolerance measured on that law, and differs from their trapezoid on the
  grid by more than 50 times that tolerance.
- **Shift check.** Deterministic witness on the injected exact law: a step-in-`a` `Q` (or
  `nodes_per_piece=2` on an oscillating `Q`) moves the coefficients by a known amount above 0.05
  SE, so the warning fires and the label is withheld; a smooth `Q` does not fire.
- **Fine nodes ride along**: on a fixed fit, removing the fine arms leaves the coarse estimate,
  IC and fluctuation path bit-identical (fine arms appended, coarse slice solved), under the
  identity, log and logit links, the default solver, `targeting_scheme="fold"` and `one_step`.
- **Edges are breaks**: after the fit, `density.edges` in range are among the rule's breaks; a
  replay cell with moved doses builds its own rule (edges asserted there too).
- **Dose curve unchanged** by the helper refactor: bit-identical estimates on a fixed fit.
- **Memory**: the guard refuses before any learner (and in `planned_fits`); a measured peak lies
  within the model's band at two sizes.
- **Replay guard**: a simulated-confounding replay on different baseline rows is refused.
- **Changed tests**, each listed in the PR: `test_continuous_msm.py` (integration-measure
  round trip), `test_stratified_continuous_msm_exact.py`, `test_simulated_confounding_msm.py`
  (continuous cases and `_DOSES`, including
  `test_continuous_grid_uses_raw_weights_once_in_trapezoid_measure`),
  `test_continuous_msm_assessment.py`, `test_learner_assessment_dose.py:321`,
  `tests/e2e/test_stratified_alternating.py`, `_stratified_alternating_support.py`, and the
  `doses=` declaration and refusal tests in `test_msm.py`, `test_causal_study.py`,
  `test_refusals_before_the_nuisance_fit.py`, `test_support_label.py`,
  `test_treatment_covariates.py`, `test_outcome_by_arm.py`, `test_simulated_confounding_policies.py:581`,
  `test_simulated_confounding_off_axis.py:330`, `test_continuous_msm_mechanism_refusals.py`, and
  `tests/studies/stratified_incremental_msm_properties.py:158`. New modules join `tests/tiers.py`
  and `tests/docs_map.py`.

## Studies

- **Law truths move.** `tests/studies/stratified_alternating_law.py` (`quadrature()`,
  `l2_beta`, `l2_efficiency_sd`) uses trapezoid weights. The identity truths do not change (that
  MSM is correctly specified); the logit truths do, and `l2_efficiency_sd` moves under both links
  (its Jacobian `M` is a 5-point trapezoid Gram and its plug-in term a trapezoid sum). These
  are result-determining law edits for the `continuous_*` cells, listed in the PR, with a law
  test: the integral truth against an independent fine quadrature.
- **Regenerate** the `continuous_*` cells of `canonical-stratified-incremental-msm`
  (`double_robustness/continuous_*`) with the new truths and the study's declared seeds, through
  a runner brief after a study design review. They stay outcome-correct robustness cells (the
  6-bin density is misspecified), not calibration.
- **Calibration family** (declared, design-reviewed before any run), in that study: identity and
  logit links, marginal and stratum, a correct parametric outcome regression and the declared
  sieve hazard with default bins, n = 2,000 and 8,000, R = 2,000 (coverage MCSE about 0.005,
  SE-ratio precision about 1.6%), coverage and SE-ratio cells, a shrunken-SE control, and one
  wrong-`Q` cell with the sieve density as bias-only robustness (coverage not expected there).
  Design review checks `max 1/g` at the range's ends under the law (about 30) and n = 2,000
  behaviour, and budgets runtime from the measured `K` per fit. Only a passing calibration cell
  restores a licensed interval on the `T16.dose_*` rows (X158-F1); otherwise they stay
  point-only. The rows' cells then name the calibration cells.
- `point-msm` (T18) and the other MSM studies fit finite arms; they do not move (checked: no
  continuous MSM in their declarations).

## Docs

`docs/technical-reference/msm-projections.md` ("On a continuous dose" and lines 48-50, 255,
407-416: the Gateaux oracle is filled, the variations table, the validation limits),
`docs/user-guide/estimands.md:218-224` (end doses weighted by halves),
`docs/technical-reference/scope-and-refusals.md:1311` ("by the trapezoid rule"),
`docs/technical-reference/validation-methods.md:2707` (the replay's frozen grid weights),
`docs/technical-reference/dose-response.md` (the shared `composite_rule`), the `TMLE`
`max_memory_bytes` docstring, `DOSE_MSM_INTERVAL_LIMIT` (`_support_rows.py:72`) once the
calibration reads, the `MSM` and
`MSM.linear` docstrings (`doses` as range and breakpoints, kinks among `doses=`,
`nodes_per_piece`, at least two doses, the stronger positivity, the smoothness condition and
the shift check, the memory refusal and its large-n limit until part B, the artifact size), and
the evidence page's dose rows after regeneration.

## Settled questions (plan reviews 1 to 3)

1. The integral is the estimand. The grid sum is not pathwise differentiable, so a grid with a
   refusal would leave nothing to estimate.
2. The doubling check does not refuse; above 0.05 SE it warns and withholds `supported`.
3. The observed and node terms already read the same density (`density_at`, cached knots); the
   tiled pass keeps the node read on that path.
4. Split: part A fixes the estimand on the arm path (statistically complete; every surface keeps
   working); part B tiles it for scale and must equal part A bit for bit on the identity link and
   to about 1e-12 relative under logit and log.
5. A replay cell builds its own rule; the functional is the integral in every cell; the baseline
   guard stays.
