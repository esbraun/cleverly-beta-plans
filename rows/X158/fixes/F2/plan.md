# X158-F2 fix plan: one functional for the continuous-dose MSM

Rev 3, 2026-12-07 (plan reviews 1 and 2 folded in). Finding:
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

#### Construction

1. **Rule.** Built after preparing the data and before any learner. Breaks: the fitted density's
   bin edges and centres (read from the same rows and bin count the density uses:
   `fit_mask=phase_two`, `edge_rows`), the grid doses, clipped to `[d_1, d_K]`. On each piece a
   Gauss-Legendre rule with `nodes_per_piece` nodes, default 4. The dose curve keeps 8: the MSM's
   logit projection sweeps every node on each Newton step, so halving `K` halves its cost, and the
   review's measurement of GL4 on an exp-linear piece (relative error 5e-10, 4e-7, 6e-5 at log-density
   changes of 1, 2.3, 4.6 across a piece) shows 4 is enough for the density part; for a learner with
   steps in `a` the error is `O(1/nodes)` under either, and the doubling check is the guard. After the
   density fit, assert that `density.edges` within `[d_1, d_K]` are among the breaks. A shared helper
   in `dose_response.py`, `composite_rule(lower, upper, breaks, nodes)`, is factored out of
   `DoseResponse.quadrature`; the dose curve's numbers stay bit-identical (tested), and the refactor
   is declared in `tests/canonical/provenance-revisions.md`. Positivity is checked at every node of
   both rules with `h` (no quadrature mass), so the fine nodes are checked for support too.
2. **The nodes leave the arm-indexed path.** A continuous MSM no longer builds one counterfactual
   design, prediction or `Submodel` arm per node, and `MSMSet` no longer stores `design`,
   `weights` or `clever_weights` arrays for it. `MSMSet` gains a lazy continuous form holding the
   declaration, the rule (nodes, quadrature weights, the coarse/fine split), the covariate frame
   and the observed-dose arrays (`(n, p)`, as today). Node quantities are produced in **node
   blocks**: for a block of `k` nodes, `phi` and `h` come from calling the user's design and weight
   functions once per node on the whole covariate frame (the evaluation axis is the node, never a
   row subset, so user functions and `_BaselineRows.check_frame` stay as they are), `(n, k, p)` at
   most per block. `MSM.linear` gets a closed form (`phi = [1, a, V, aV]` per row) so its blocks
   need no calls.
3. **Outcome predictions at the nodes** come from the dose curve's tiled pass (`dose_nodes`,
   `NodePredictions`, `_node_pass`): one `(n_f, K)` matrix per fold, `K` = coarse plus fine nodes,
   held for the fit. The density at a node block is read from the cached knots per block.
4. **Targeting: solve on the observed doses, replay at the nodes.** The node covariates enter no
   score (`submodel.py:203-209`): the score is `P_n H(A, W)(Y - Q*)` at the observed dose. So the
   solver runs on the observed-dose arrays alone and records its path: per step, the increment
   `delta_t` (Newton step after any line search) and the fixed shrink `alpha`. `Q*` at a node block
   is the elementwise replay `q <- shrink(expit(logit(q) + H_block @ delta_t), alpha)` for
   `t = 1..T`, starting from `shrink(q_0, alpha)`, which is exactly what `apply_logistic` does to an
   arm today (`fluctuation/iterative.py:1362-1378`); the linear fluctuation replays its single
   step. The nested stratum fluctuation records its own sequence per stratum block and replays it
   the same way. `Q*` at the nodes is never stored: each projection sweep recomputes it per block
   (cost `T` elementwise updates per block, `T <= max_iter`).
   Supported solvers for a continuous MSM: the iterative logistic solver, the linear solver and
   `one_step` (one recorded step). `targeting_scheme` bounded or ruled targeting, best-iterate
   selection that discards steps, and `target_weights=True` move arms by other maps; each is
   refused for a continuous MSM before any learner with a named `Refusal`, tested, until a replay
   for it is written.
5. **Projection and inference, tiled over node blocks.** `solve_projection` / `_projection_state`
   gain a node-block form: the Gram, the score, the Armijo loss trials and the per-row plug-in
   `int h phi (Q* - m) da` (an `(n, p)` array) are accumulated block by block; each Newton step of
   the logit projection is one sweep. `msm_coefficients` (`inference/influence.py:4370-4420`)
   reads the accumulated `M` and the `(n, p)` per-row integral instead of full arrays; strata use
   the same accumulation per stratum block. The fine rule's projection is a second accumulation on
   the same sweep (its weights), giving `quadrature_shift`.
6. **Every other reader of the node arrays** moves to the lazy form: the pre-learner stratum rank
   check (`_strata.py:493`) and `tmle.py:6886` accumulate the Gram over blocks; the constant-cell
   signature (`tmle.py:9576-9580`) is computed per block and combined (a hash per row over blocks,
   not an `(n, K p)` matrix); `base.py:1545` (`_is_intercept`) and `targets/base.py:595`
   (`msm_design`) read the first block; `msm.subset` / the `index` path (`tmle.py:8686`) subset the
   frame and the observed arrays; `NuisanceEstimates.arms` (`_nuisance.py:959`) returns no per-node
   arms for a continuous MSM and its readers (per-arm diagnostics, support, the saved result) say
   so. `refute.py:3505` and the replay (step 8) build the lazy form.
7. **Shift policy.** `quadrature_shift` = the largest coefficient change between the coarse and
   fine rules over its SE, recorded on the MSM record. Above 0.05 SE: a note in
   `result.warnings`, a `DataWarning`, and the coefficients' intervals lose `supported` (reason
   names the shift). No refusal; the fine-rule estimate is recorded alongside.
8. **Simulated-confounding replay.** The functional is the integral in every cell, whatever rule
   computes it. Each replay cell builds its own rule from its own data (its density edges and
   centres plus the grid), exactly as a fresh fit does, so the edge assertion and remainder part
   (ii) hold in every cell. A known design is re-evaluated in the cell, not frozen: the continuous
   path no longer uses `_FrozenDoseFunction`, and `_freeze_msm` compares the declaration (the
   `MSM` and the rule settings) rather than arrays. The replay records its own doubling check.
9. **Memory guard.** A measured model in the form of `node_memory`: held predictions `K n 8`, plus
   the larger of the outcome stage and the targeting/projection stage (one node block's
   `(n, k, p)` design, its density and `Q*`, the `(n, p)` per-row integral and observed-dose
   arrays per stratum cell). Fitted on the new pass, with measured peaks within 0.7 to 1.0 of the
   model as the acceptance band (as for X106 D3). Refuse before any learner above
   `max_memory_bytes` or the 4 GiB default, naming `nodes_per_piece` and `density_bins`;
   `planned_fits` raises the same refusal. The saved MSM record holds the rule and the
   coefficients, not node predictions; artifact size does not grow with `K` (tested).
10. `nodes_per_piece` is a keyword of `MSM.linear` and `MSM` (a quadrature setting, not part of
   the estimand), default 4.

## Tests (fast tier)

- **Exact identity, nonzero witness.** On law-weighted rows of a finite exact law with a
  piecewise-constant dose density (the law family of
  `test_dose_response.py::test_the_estimators_targeting_recovers_the_truth_from_a_wrong_outcome_regression`):
  the true density's bins, a **wrong** `Q`, the dose support extending beyond `[d_1, d_K]`, `Q`
  non-smooth across the density edges, a non-constant `h(a, V)`, strata, non-uniform
  observation weights. Once the score is solved, `U(beta0, Q*) = -P0 H (Y - Q*) = 0`.
  - Identity link, `fluctuation="linear"`, `Q` polynomial of degree at most 3 on each piece: the
    rule is exact, so the targeted fit equals the integral truth to `1e-10`.
  - Logistic fluctuation, and the log and logit links: `Q*` is not polynomial, so the truth is
    computed on the law rows with a 64-node rule per piece (as `_exact_rows` does), and the
    tolerance is 10 times the measured gap between the fit's rule and that rule on the same `Q*`.
  - Each case asserts the untargeted fit misses by more than 100 times its tolerance.
- **Gateaux oracle.** Complex-step derivative of the integral functional along `W`, `A | W` and
  `Y | A, W` scores of the same law, on a nonlinear `theta(a)`: matches the **reported** IC; the
  `A | W` direction has zero derivative. (Fills the missing "nonlinear continuous-dose Gateaux
  oracle" of `msm-projections.md`.)
- **Deliberate mutations**, each must miss the exact identity by more than 100 times its
  tolerance: trapezoid weights on the grid (today's code); a rule without the density breaks; the
  GL mass multiplied into the node covariate; dropping the observed-dose indicator
  `1{A in [d_1, d_K]}`; replaying the node update without the per-step shrink.
- **Replay equals the arm update.** On a small fit (`K` about 20), materialise the nodes as
  `Submodel` arms through the existing solver in the test and compare with the replay: equal to
  `1e-12`, on a law where the shrink binds (predictions within `alpha` of 0 or 1 at some nodes)
  and with strata (the nested fluctuation).
- **Implementation-level witness.** On the probe law at finite n: the estimate equals a 64-node
  per-piece integral of the same targeted predictions (`Q*` at arbitrary doses from the learner
  and the replay) within a tolerance measured on that law, and differs from their trapezoid on the
  grid by more than 50 times that tolerance.
- **Shift check.** Fires (warning, label withheld) with a step-in-`a` outcome learner or
  `nodes_per_piece=2` on an oscillating `Q`; does not fire on a smooth `Q`.
- **Refused solvers**: bounded, ruled, best-iterate and `target_weights=True` refuse for a
  continuous MSM before any learner; `planned_fits` raises the same.
- **Edges are breaks**: after the fit, `density.edges` in range are among the rule's breaks; a
  replay cell with moved doses builds its own rule (edges asserted there too).
- **Dose curve unchanged** by the helper refactor: bit-identical estimates on a fixed fit.
- **Memory**: the guard refuses before any learner; a measured peak lies within the model's band
  at two sizes; the saved artifact's size does not grow with `K`; no array of shape `(n, K, p)`
  is built (a block-size probe).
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

 Studies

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
`docs/user-guide/estimands.md:218-224` (end doses weighted by halves), the `MSM` and
`MSM.linear` docstrings (`doses` as range and breakpoints, kinks among `doses=`,
`nodes_per_piece`, at least two doses, the stronger positivity, the smoothness condition and
the shift check), and the evidence page's dose rows after regeneration.

## Settled questions (plan reviews 1 and 2)

1. The integral is the estimand. The grid sum is not pathwise differentiable, so a grid with a
   refusal would leave nothing to estimate.
2. The doubling check does not refuse; above 0.05 SE it warns and withholds `supported`.
3. The observed and node terms already read the same density (`density_at`, cached knots); the
   tiled pass keeps the node read on that path.
4. The nodes leave the arm-indexed path (memory); the node update is an elementwise replay of the
   solver's recorded steps, exact for the solvers it covers; the others refuse.
5. A replay cell builds its own rule; the functional is the integral in every cell.
