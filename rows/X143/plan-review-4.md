# X143 part 1 plan review 4

Plan: `rows/X143/plan.md` at plans commit `224bf4e9` (rev 4). Previous review:
`rows/X143/plan-review-3.md` at plans commit `24b1be7d`. Reviewed 2026-12-07.
Scope: a narrow repeat review. I checked the rev 3 to rev 4 diff against review 3's findings and
its remediation table, and the code change `9be31a18..0fa74369` on cleverly-tmle
`claude/project-thread-1qxgmk`. I did not re-review unchanged work. Checks: scratch scripts,
venv Python, one thread each. The 24 quantile and certificate tests in
`tests/unit/test_marginal_sensitivity.py` pass.

## Verdict: IMPLEMENT

All three findings of review 3 are fixed correctly. What remains is one minor point and two nits;
none of them blocks implementation.

**Finding 1 (major): fixed.**

- **Rescaling.** `fit` divides the weights by their maximum after it drops the rows of zero
  weight, so the maximum is positive. Unit weights do not change, so SH1 and the unit-weight
  witnesses do not move.
- **Direction of the gap check.** The dual is: maximize `y'd` subject to `Z'd = 0` and
  `-(1 - tau) w <= d <= tau w`. For a feasible `d` and any `b`, `y'd = u'd`, where
  `u = y - Zb`. Each term `u_i d_i` is at most `w_i rho_tau(u_i)`, so `y'd <= loss(b)`.
  `loss - y'd >= 0` is therefore the correct sign, and a small value bounds the excess loss.
  Rounding noise of either sign is harmless: a negative gap passes.
- **Order of the checks.** The projection and the bound checks run before the gap check, so the
  gap check is only read for a feasible `d`. That ordering is what closes review 3's blind spot.

**Finding 2 (nit): fixed.** The witness docstring states the under-read, and §2 says that the
projection is computed through the Gram matrix after the floor.

**Finding 3 (nit): fixed.** §2 Affected study now gives about 4e-5.

### The witnesses bite

| witness or control | projection | bound violation | relative gap | rejected by |
| --- | --- | --- | --- | --- |
| solver's answer (800 x 6, tau 0.7) | 1.2e-16 | 0 | 1.4e-16 | none (passes) |
| `1.5 d` | 2.5e-16 | 0.35 | -0.5 | the bound check only |
| `beta[1] + 1e-3` | 1.2e-16 | 0 | 9.6e-6 | the gap check only |

Each control isolates one check, with wide margins. A mutation that flips the sign of the gap
check also fails: the moved coefficients have `y'd - loss < 0` and would pass.

`test_tiny_weights_give_the_unit_weight_fit` also bites when the rescaling is removed. With the
raw 1e-7 weights, the dual solve on that law breaks its bounds:

| law | worst violation, share of bound width | prediction error |
| --- | --- | --- |
| seed 3, tau 0.6 (the test's law) | 0.66 | 0.019 |
| seed 3 and seed 5, tau 0.2 and 2/3 | 0.50 to 0.80 | 0.004 to 0.083 |

The certificate rejects every one of those solves, the primal route runs, and the `solver_`
assertion fails. With the rescaling, all five laws take the dual route and match the unit-weight
fit exactly (error 0.0).

### No false rejection on realistic designs

Every case below took the dual route and was certified.

| design | projection | bound violation | relative gap |
| --- | --- | --- | --- |
| 20,000 x 355, Cauchy errors, weights log-uniform on 1e-6 to 1, tau 2/3 (31.7 s) | 4e-15 | 0 | 3.7e-15 |
| 20,000 x 50, Cauchy errors scaled by 1 or 1e6, tau 0.2 and 2/3 | below 1e-15 | 0 | below 5e-16 |
| 5,000 x 60, skewed columns (`exp(2z)`), Cauchy x 10 errors, weights log-uniform on 1e-6 or 1e-9 to 1, tau 0.1, 0.5, 0.9, 4 seeds | below 1.3e-15 | 0 | below 2e-15 |
| ties: outcome on 5 values, weights 1e-6 to 1 | below 4e-17 | 0 | below 4e-16 |
| binary outcome and binary design | below 7e-15 | 0 | below 1.2e-14 |
| outcome location 1e3 to 1e8 times its spread | below 6e-16 | 0 | up to 5e-10 |
| column means 1e4 | 4.5e-11 | 0 | 7e-13 |

## Findings

1. **minor: `_dual_certified`, the gap tolerance `_DUAL_GAP * max(abs(loss), 1e-300)`, and §2
   check (iii).**

   **Problem.** The tolerance is relative to the loss. The rounding in `loss - y'd`, however,
   scales with `sum w |y|`, so the check rejects correct solves when the loss is small next to
   the outcome. Two cases:
   - **Exact or zero-loss fits.** A constant outcome (3.7) at tau 0.2 and 0.8, and an outcome
     that is exactly linear in the design at tau 0.2, 0.5 and 0.8 (2,000 x 10), give relative
     gaps of about 1.0. Both the loss and the gap are rounding noise. The fit takes the primal
     route. At tau 0.5 the constant outcome passes only because the gap there was negative
     (-inf relative).
   - **A large outcome location.** At a location 1e9 times the spread, the relative gap is
     6.4e-8 and the solve is rejected. At 1e10, the dual returns no marginals, and
     scikit-learn's primal fallback itself crashes with a `TypeError`. That is baseline
     behaviour, not new.

   Both rejections cost time only: the baseline primal solve runs. So this is not a correctness
   problem. But §2 promises the dual route wherever the certificate's premises hold, and a
   degenerate nuisance fit (a constant outcome in one fold, say) silently loses the speed-up.

   **Wanted fix.** Do one of the following.
   - Give the gap check a scale floor, for example
     `loss - objective <= _DUAL_GAP * max(loss, eps_scale * float(weight @ np.abs(target)))`.
     The `eps_scale` should be about 1e-6, so that the floor is of the order of the rounding.
     Add the constant-outcome case as a witness that the dual route is kept.
   - Or state in §2 and in the docstring that exact or near-exact fits fall back to the primal
     route.

2. **nit: §2 "so (iii) certifies the coefficients' optimality to that tolerance", and the
   `_dual_certified` docstring.**

   **Problem.** Checks (i) and (ii) admit `d` up to 1e-8 of the largest weight outside its
   feasible set. So `y'd` is a lower bound on the optimum only up to a term of order
   1e-8 x `sum w |y|`, not exactly, and the certified excess loss is
   "1e-9 of the loss plus that term". On every accepted solve I measured, the projection was
   below 5e-15 and the violation was 0, so this changes the stated guarantee and not the
   behaviour.

   **Wanted fix.** Say "to the certificate's tolerances", or name the extra term.

3. **nit: `test_tiny_weights_give_the_unit_weight_fit`.**

   **Problem.** Review 3 asked for a mutation control showing that the unscaled solve is rejected
   *through the bound test*. The test catches the removal of the rescaling only indirectly,
   through the `solver_` assertion. The bound check's own control is the synthetic `1.5 d`.

   I verified that the real unscaled solve on the test's law breaks its bounds by 66% of their
   width and is rejected. An optional strengthening: in the same test, solve the dual with the
   raw 1e-7 weights and assert that `_dual_certified` returns `False` with only the bound check
   failing. That gives the bound check a witness on a real solver output.

## Remediation (minor and nits; the loop ends here)

| finding | adopted | plan section changed | note |
| --- | --- | --- | --- |
| 1 | adopted | §2 guards, witnesses; code | gap tolerance is 1e-9 of max(loss, weighted absolute spread of y) plus 1e-12 of sum w abs(y); constant and exactly linear outcome witness keeps the dual route |
| 2 | adopted | §2 | "to the certificate's tolerances" |
| 3 | rejected | | the `solver_` assertion already fails when the rescaling is removed (review 4 confirmed); a second assertion on the unscaled solve would test HiGHS, not the library |
