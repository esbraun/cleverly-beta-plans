# X158-F2 fix plan: one functional for the continuous-dose MSM

Rev 2, 2026-12-07 (plan review 1 findings folded in). Finding:
[X158-F2](../../../../external-review/library-audit-2026-12-06/findings/X158-F2.md).
Pinned cleverly-tmle `4e57880a`. Depends on X158-F1 (label withheld, cleverly-tmle #1030).

## Problem

`MSM.linear(doses=grid)` on a continuous treatment defines the plug-in and the Gram matrix with
trapezoid weights on the user's grid (`msm.py:1100-1128`). The fluctuation's node covariate
`h phi(d_j) / g(d_j | W)` (no quadrature mass, `clever_weights = h`) and the observed-dose
covariate `h(A) phi(A) 1{A in [d_1, d_K]} / g(A | W)` (`targeting.py:433-490`) form one submodel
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

## Construction

1. **Rule.** Built after preparing the data and before any learner. Breaks: the fitted density's
   bin edges and centres (read from the same rows and bin count the density uses:
   `fit_mask=phase_two`, `edge_rows`), the grid doses, clipped to `[d_1, d_K]`. On each piece a
   Gauss-Legendre rule with `nodes_per_piece` nodes (default 4; exp-linear times smooth needs no
   more, and it halves `K`). After the density fit, assert `density.edges` within `[d_1, d_K]`
   are among the breaks, rather than trusting the recomputation. A shared helper in
   `dose_response.py`, `composite_rule(lower, upper, breaks, nodes)`, is factored out of
   `DoseResponse.quadrature`; the dose curve's numbers stay bit-identical (tested), and the
   refactor is declared in `tests/canonical/provenance-revisions.md`.
2. **Fine rule rides along.** The doubled rule's nodes (`2 x nodes_per_piece` per piece) join the
   counterfactual set as extra columns with zero quadrature weight in the coarse projection.
   They are therefore fluctuated in the same pass, with every iteration, the nested stratum
   fluctuation under logit and the BOUND clipping applied identically, and need no stored `eps`
   sequence. After targeting, the plug-in projection is solved again on the fine rule's weights;
   `quadrature_shift` = the largest coefficient change over its SE, recorded on the MSM record.
3. **Shift policy.** Above 0.05 SE: a note in `result.warnings`, a `DataWarning`, and the
   coefficients' intervals lose `supported` (reason names the shift). No refusal, as for the dose
   curve; the fine-rule estimate is recorded alongside.
4. **Scale: the tiled node pass.** The nodes do not go through the arm-indexed MSM path (one
   counterfactual design, prediction, `Submodel` entry and per-arm record per code), which would
   carry hundreds to thousands of columns (review measurement: coarse plus fine `K` about 1,000
   at n = 2,000 and 3,500 at n = 100,000 with 8 nodes per piece). They use the dose curve's
   `dose_nodes` / `NodePredictions` tiled pass (`_nuisance.py:3175`, `_node_pass`): held
   `(n, K)` predictions per fold, `phi(a, V)` built per tile and never stored as `(n, K, p)`,
   the density at the nodes read per tile from the cached knots, the Gram matrix, scores and
   plug-in accumulated tile by tile. Newton iterations of the logit projection re-sweep the
   tiles. `nuisance.arms`, per-arm diagnostics and the saved result hold no per-node record:
   the saved MSM record carries the rule (nodes, weights) and the coefficients, not the node
   predictions (bounded artifact size; tested).
5. **Memory guard.** A measured model in the form of `node_memory`: held predictions
   `K n 8` plus the larger of the outcome stage and the targeting tile, measured on the new pass
   (0.7 to 1.0 of prediction is the acceptance band, as for X106 D3). Refuse before any learner
   above `max_memory_bytes` or the 4 GiB default, naming `nodes_per_piece` and `density_bins`.
   `planned_fits` raises the same refusal.
6. **Every caller of `MSMSet.evaluate`** takes the rule: the pre-learner stratum rank check
   (`_strata.py:493`), `tmle.py:6886`, `refute.py:3505` and `_freeze_msm`. The rank check uses
   the coarse rule's nodes.
7. **Simulated-confounding replay.** The replay freezes the baseline rule: the nodes and weights
   from the baseline fit are the replay's rule, so the functional is the same in every cell even
   when a treatment-strength cell moves the observed doses (and with them the bin edges).
   `_FrozenDoseFunction` looks up a node by index in the frozen rule instead of a scalar in
   `model.doses`; `_freeze_msm` compares the rule. The replay records no doubling check of its
   own (the baseline's applies to its rule).
8. `nodes_per_piece` is a keyword of `MSM.linear` and `MSM` (a quadrature setting, not part of
   the estimand), default 4.

## Tests (fast tier)

- **Exact identity, nonzero witness.** On law-weighted rows of a finite exact law with a
  piecewise-constant dose density (the law family of
  `test_dose_response.py::test_the_estimators_targeting_recovers_the_truth_from_a_wrong_outcome_regression`):
  the true density's bins, a **wrong** `Q`, the dose support extending beyond `[d_1, d_K]`, `Q`
  non-smooth across the density edges, a non-constant `h(a, V)`, strata, non-uniform
  observation weights; identity, log and logit links. Once the score is solved,
  `U(beta0, Q*) = -P0 H (Y - Q*) = 0`, so the targeted fit returns the integral truth to
  solver precision, and the untargeted fit misses it by far more than the tolerance.
- **Gateaux oracle.** Complex-step derivative of the integral functional along `W`, `A | W` and
  `Y | A, W` scores of the same law, on a nonlinear `theta(a)`: matches the **reported** IC; the
  `A | W` direction has zero derivative. (Fills the missing "nonlinear continuous-dose Gateaux
  oracle" of `msm-projections.md`.)
- **Deliberate mutations**, each must fail the exact identity: trapezoid weights on the grid
  (today's code); a rule without the density breaks; the GL mass multiplied into the node
  covariate; dropping the observed-dose indicator `1{A in [d_1, d_K]}`.
- **Implementation-level witness.** On the probe law at finite n: the estimate equals a fine
  independent integral (high-order rule, 64 nodes per piece) of the same targeted predictions on
  the same rows within `1e-8`, and differs from their trapezoid on the grid by more than 50 times
  that tolerance.
- **Shift check.** Fires (warning, label withheld) with a step-in-`a` outcome learner or
  `nodes_per_piece=2` on an oscillating `Q`; does not fire on a smooth `Q`.
- **Edges are breaks**: after the fit, `density.edges` in range are among the rule's breaks.
- **Dose curve unchanged** by the helper refactor: bit-identical estimates on a fixed fit.
- **Memory**: the guard refuses before any learner; a measured peak lies within the model's band;
  the saved artifact's size does not grow with `K`.
- **Changed tests**, each listed in the PR: `test_continuous_msm.py` (integration-measure
  round trip), `test_stratified_continuous_msm_exact.py`, `test_simulated_confounding_msm.py`
  (continuous cases and `_DOSES`, including
  `test_continuous_grid_uses_raw_weights_once_in_trapezoid_measure`),
  `test_continuous_msm_assessment.py`, `test_learner_assessment_dose.py:321`,
  `tests/e2e/test_stratified_alternating.py`, `_stratified_alternating_support.py`, and the
  `doses=` declaration and refusal tests in `test_msm.py`, `test_causal_study.py`,
  `test_refusals_before_the_nuisance_fit.py`, `test_support_label.py`,
  `test_treatment_covariates.py`, `test_outcome_by_arm.py`. New modules join `tests/tiers.py`
  and `tests/docs_map.py`.

## Studies

- **Law truths move.** `tests/studies/stratified_alternating_law.py` (`quadrature()`,
  `l2_beta`, `l2_efficiency_sd`) uses trapezoid weights. The identity truths do not change (that
  MSM is correctly specified); the logit truths and `l2_efficiency_sd`'s plug-in term do. These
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
`docs/user-guide/estimands.md:218-224` (end doses weighted by halves), the `MSM` and
`MSM.linear` docstrings (`doses` as range and breakpoints, kinks among `doses=`,
`nodes_per_piece`, at least two doses, the stronger positivity, the smoothness condition and
the shift check), and the evidence page's dose rows after regeneration.

## Settled questions (plan review 1)

1. The integral is the estimand. The grid sum is not pathwise differentiable, so a grid with a
   refusal would leave nothing to estimate.
2. The doubling check does not refuse; above 0.05 SE it warns and withholds `supported`.
3. The observed and node terms already read the same density (`density_at`, cached knots); the
   tiled pass keeps the node read on that path.
