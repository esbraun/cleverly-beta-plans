# X176-F4 fix plan: tipping_gamma search cost

Rev 2, 2026-12-07 (plan review: analytic curvature floor, outward pruning, point-only
root finding, NaN rule, witness preconditions, CI budget; no batching claim). Finding: [X176-F4](../../../../external-review/library-audit-2026-12-06/findings/X176-F4.md)
(major, time). Code at cleverly-tmle main `4e57880a`.

## Problem

`tipping_gamma` (`missingness.py:1234`) evaluates the targeted tilt at every point of
`unique(linspace(lo, hi, 257) ∪ {0} ∪ linspace(transition range, 1025) per magnitude)`: 1,025
distinct gammas for the default call (the 1,025-point grid over (-8, 8) contains the 257-point
one), then `brentq` per bracket. Profile at n = 10,000 (14.0 s, `prof_tip.py` in the row's
scratch): 1,024 `targeted_tilt_estimates` calls; `solve_tilt` 8.3 s (about 4 Newton iterates per
gamma), the influence-curve objects and their intervals 3.2 s (`ParameterEstimate` construction,
`curve_acceleration`, mover intervals), which a point search (`use_ci=False`) never reads.

The dense grid exists for one reason (code comment at 1352): a contrast can be non-monotone in
gamma, so two crossings can share an interval whose ends have the same sign. Its resolution
(spacing (hi - lo)/1024, 0.0156 on the default search) is the guarantee to keep.

## Change

1. **Coarse grid, then refinement where a crossing can hide.** Coarse grid:
   `linspace(lo, hi, 65) ∪ {0}` plus `linspace(transition range, 65)` per magnitude (today's
   construction with 65 in place of 257 and 1,025). A coarse interval `[x_i, x_{i+1}]` of width
   `h` whose deviations `d_i, d_{i+1}` share a sign is bisected when either rule fires:
   - **curvature floor (point search only, a real bound):** each tilted arm regression is
     `expit(logit Q + m_a gamma)`, whose second derivative in gamma is at most
     `m_a^2 / (6 sqrt 3)`. The plug-in deviation's curvature is therefore at most
     `M = 2 * sum_a m_a^2 * mean((1 - pi_a) |b_a|) / (6 sqrt 3)`, with `b_a` the target's arm
     weights from `inputs` and the factor 2 covering the targeting step's perturbation. A
     function with curvature at most `M` and equal-sign ends can reach 0 inside only if
     `min(|d_i|, |d_{i+1}|) <= M h^2 / 8`. For a ratio the rule is applied to
     `m1 - c * m0` (c the null), which has the same zero set and a curvature bound of the same
     form;
   - **secant rule (both searches):** `min(|d_i|, |d_{i+1}|) <= 4 h s_i`, `s_i` the largest
     absolute secant slope over the interval and its two neighbours. The `use_ci=True` search
     follows a confidence limit, which has no analytic bound, so it relies on this rule alone;
     the docstring says the interval search is a dense heuristic, as today's is.
   Bisection recurses with the same rules down to today's finest spacing (the 1,025-point grid's).
   A non-finite deviation at either end refines the interval (to the finest spacing) instead of
   being compared, and an interval with a non-finite end at the finest spacing is skipped, as
   today.
2. **Outward from 0.** Coarse intervals are processed in order of their distance from 0 on each
   side; once a crossing is bracketed, no interval farther from 0 than it on either side is
   refined or root-found. The answer (smallest |gamma| crossing) is identical.
3. **Point-only tilt for the point search.** `use_ci=False` reads only `psi`. A `point_only` switch
   through `_tilt_frame` → `_tilt_payload` → `targeted_tilt_estimates` solves the tilt and forms
   the estimate without the influence curve, acceleration or interval. Both the probe
   evaluations and `brentq`'s `deviation` use it (today `deviation` goes through `row_at`, the
   full path). The `use_ci=True` search keeps the full path; `missingness_tilt` never sets it.
4. **Warm start** of each Newton solve from the neighbouring gamma's fluctuated `(q, p)`, same
   tolerance and stopping rule; kept only if it measures a gain. `_tilt_frame` loops over gamma
   (one `targeted_tilt_estimates` call each), so evaluating a refinement level in one call saves
   nothing by itself and is not claimed.

The returned value is unchanged in meaning (smallest |gamma| detected crossing, `brentq`
`xtol=1e-4`). Built on F3's branch (F3 changes the signature and the null).

## Tests

- Reference equivalence: a test-local copy of today's dense-grid search (the `4e57880a` body,
  calling the public tilt) against the new function. Fast tier: 6 seeded laws (binary, 20%
  missing, n = 1,000, GLMs) covering `ate`, `rr`, an arm mean with an explicit null, `arm_gamma`
  with mixed magnitudes, `use_ci` both ways, inside `tests/ci-budget.json`. A one-off 30-law sweep
  (probe `external-review/library-audit-2026-12-06/evidence/X143/X176-scale/F4/equivalence.py`, recorded in the PR body) widens the check without a
  CI cost; the `slow` marker is reserved for notebooks, so it is not a test. Equal within 2e-4, or both `None`. The test
  asserts that at least 2 of the fast cases are non-monotone or have two roots, so the equivalence
  is informative.
- Two-crossing witness: `arm_gamma={1: 3, 0: 0.5}` on `ate` (same-sign mixed magnitudes, a
  non-monotone contrast), null set explicitly between the local extremum and its neighbours. The
  test first asserts its preconditions: both roots lie strictly inside one coarse interval whose
  ends share a sign, and the dense reference finds them. The new search returns the nearer root.
  Mutation controls: (a) no refinement misses both and fails; (b) the secant rule without the
  neighbour slopes and without the curvature floor misses a symmetric dip and fails.
- Tangent near-touch: a null 1e-3 below a local maximum; the test computes the root separation
  `sqrt(8e/M)` and asserts it is below the coarse spacing (so refinement is needed), then that
  both roots are found.
- Point-only: `psi` from the point-only path equals the full path's to 1e-12 on the same probes.
- Existing: `test_missingness_tilt*.py`, `test_tilt_sweep_reuse.py`,
  `test_post_fit_assessment_battery.py`.

## Acceptance (plan section 4)

p02 at n = 100,000, p = 100, L0, binary with about 20% missing: `tipping_gamma(estimand="ate")`
under max(60 s, 0.5 x fit) = 60 s; target under 15 s (about 10x fewer probe evaluations, each
about 35% cheaper). Rerun the harness cell `external-review/library-audit-2026-12-06/evidence/X143/X176-scale/scale/specs/R0-tipping.json` and
record it in `external-review/library-audit-2026-12-06/evidence/X143/audit-evidence-X176.md`.

## Study

Study moved: none. `missingness-tilt-inference` measures the tilt's intervals at fixed gammas, not
the tipping search, and the tilt itself does not change.
