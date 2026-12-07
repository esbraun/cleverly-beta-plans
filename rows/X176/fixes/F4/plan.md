# X176-F4 fix plan: tipping_gamma search cost

Rev 1, 2026-12-07. Finding: [X176-F4](../../../../external-review/library-audit-2026-12-06/findings/X176-F4.md)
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

1. **Adaptive probe grid with today's resolution where a crossing can hide.** Coarse grid:
   `linspace(lo, hi, 65) ∪ {0}` plus `linspace(transition range, 65)` per magnitude (today's
   construction with 65 in place of 257 and 1,025). Then, per coarse interval
   `[x_i, x_{i+1}]` with deviations `d_i, d_{i+1}` of equal sign, bisect it when
   `min(|d_i|, |d_{i+1}|) <= 4 * h_i * s_i`, where `h_i` is the interval width and `s_i` the
   largest absolute secant slope over the interval and its two neighbours (a local Lipschitz
   estimate with a safety factor of 4). Bisection recurses on each half with the same rule until
   the width reaches today's finest spacing (the 1,025-point grid's), so wherever the curve comes
   near the null the probes are at least as dense as now; elsewhere a double crossing would need
   a slope over 4 times anything seen nearby. Intervals with a sign change go to `brentq` as now.
   All probes of one refinement level are evaluated in one `_tilt_frame` call (shared `inputs`).
2. **Point-only tilt for the point search.** `use_ci=False` reads only `psi`. Add a `point_only`
   switch through `_tilt_frame` → `_tilt_payload` → `targeted_tilt_estimates` that solves the tilt
   and forms the plug-in estimate but builds no influence curve, acceleration or interval. The
   `use_ci=True` search keeps the full path (it follows a limit). The public `missingness_tilt`
   never sets the switch.
3. **Warm start.** Each Newton solve in a probe batch starts from the previous gamma's fluctuated
   `(q, p)` instead of the fit's; the solve's tolerance and stopping rule are unchanged, so the
   solution is the same to `tol`. Kept only if the implementation measures a gain (it is the
   smallest of the three).

The returned value is unchanged in meaning (smallest |gamma| detected crossing, `brentq`
`xtol=1e-4`). No signature change (F3's plan owns the signature; this plan builds on F3's branch
if F3 merges first).

## Tests

- Reference equivalence: a test-local copy of today's dense-grid search (the `4e57880a` body,
  calling the public tilt) against the new function on 30 seeded laws (binary, 20% missing,
  n = 1,500, GLMs; `ate`, `rr`, arm means, `arm_gamma` with mixed signs and magnitudes 0.5 and 3,
  `use_ci` both ways): equal within 2e-4, or both `None`.
- Two-crossing witness: an `arm_gamma` direction whose contrast curve crosses the null twice
  0.05 apart (constructed by choosing the null between the curve's local extremum and its
  neighbours on a fitted law); the new search returns the nearer crossing. Mutation control: the
  coarse grid without refinement misses both and must fail the test.
- Tangent near-touch: a null 1e-3 below a local maximum's value is refined down to the finest
  spacing and the two roots are found.
- Point-only: `psi` from the point-only path equals the full path's to 1e-12 on the same probes.
- Existing: `test_missingness_tilt*.py`, `test_tipping*.py`, `test_post_fit_assessment_battery.py`.

## Acceptance (plan section 4)

p02 at n = 100,000, p = 100, L0, binary with about 20% missing: `tipping_gamma(estimand="ate")`
under max(60 s, 0.5 x fit) = 60 s; target under 15 s (about 10x fewer probe evaluations, each
about 35% cheaper). Rerun the harness cell `rows/X176/probes/scale/specs/R0-tipping.json` and
record it in `rows/X143/audit-evidence-X176.md`.

## Study

Study moved: none. `missingness-tilt-inference` measures the tilt's intervals at fixed gammas, not
the tipping search, and the tilt itself does not change.
