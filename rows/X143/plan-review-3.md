# X143 part 1 plan review 3

Plan: `rows/X143/plan.md` at plans commit `24b1be7d` (rev 3). Previous review:
`rows/X143/plan-review-2.md` at plans commit `4308c26e`. Reviewed 2026-12-07.
Scope: a narrow repeat review. I checked the rev 2 to rev 3 diff against review 2's findings and
its remediation table, and the code changes `fa73ef9a..7156522e` on cleverly-tmle
`claude/project-thread-1qxgmk` (baseline `4e57880a`). I did not re-review unchanged work. Checks:
scratch scripts, venv Python, one thread each.

## Verdict: REVISE

Findings 2 to 6 of review 2 are fixed correctly:

- **Chunk edges (3).** The weighted frozen-baseline witness patches `_PREDICTION_ROWS` to 37 on
  the module that `_block_strength` reads, and it passes. The witness bites: a mutant that
  aligns every chunk with `fitted.baseline[:stop - start]` (the first chunk's predictions) fails it.
- **Replay comparison (4).** `calibration_compare.py` reproduces `calibration-candidate.json`
  byte for byte at the candidate head. The baseline and candidate files are identical (16 rows:
  longitudinal, survival panel, continuous time). Between `4e57880a` and the head, the three test
  modules it imports gained tests only, so the fixtures are the same at both commits.
- **Wording (2, 5, 6).** The text and the docstrings are fixed as asked, apart from the claims
  covered by finding 1 below.

Most of review 2 finding 1 is fixed. The certificate is now the projection of `d` on the column
space of the column-normalized design, at 1e-8 of the largest weight. The mathematics is right:
normalizing columns does not change the column space, so a feasible `d` (`Z'd = 0`) has a zero
projection. With the floor bypassed, the new witness rejects review 2's noise-1e-9 law at tau
0.2, 0.6 and 2/3, and the old certificate would fail it. The test also catches a mutant that
accepts every solve. I found no false rejection from a large design:

| design | `max\|Pd\| / max w` | dual fit |
| --- | --- | --- |
| near the floor (ratio 1.0e-6 to 2.5e-6), m = 20,000, 100,000 and 300,000 | 3e-12 to 4.5e-11 | equal to the primal fit at m = 20,000 |
| weights spanning 1e-12 to 1, 1e-9 to 1e-3, or 1/m | below 1e-15 | |
| outcome scaled by 1e-4 or 1e4, column means of 3e5 | below 1e-15 | |

The rejections for column scales of 1e6 and 1e-6 are correct solves (loss equal to 3e-16) rejected
at 1.8e-7 to 6e-7. They cost time only, as the remediation table says.

But the certificate tests only the equality rows of the dual, and the plan claims more than that.

## Findings

1. **major: §2 "Certificate after the dual solve", the "Equivalence is to the exact optimum"
   paragraph, `_LinearQuantile.fit` / `_dual_certified`.**

   **The problem.** The certificate checks only `Z'd = 0`. It does not check the box
   `-(1 - tau) w <= d <= tau w`, and it does not check `beta` at all. HiGHS's feasibility
   tolerances are absolute (about 1e-7). When the weights are small, those tolerances are as wide
   as the box itself, so the dual can return a point that breaks its bounds. The certificate
   accepts that point, and the coefficients read from it are not optimal. Measured on m = 3,000,
   p = 15, Gaussian design and noise (seed 5), with uniform weights of 1e-7:

   | measure | tau 0.2 | tau 2/3 |
   | --- | --- | --- |
   | route | `solver_ == "dual"` | `solver_ == "dual"` |
   | `max\|Pd\| / max w` | 2e-16 | 1e-16 |
   | worst bound violation, as a share of the bound width | 0.63 | 0.30 |
   | check loss above the optimum (relative) | 1.3e-5 | 1.7e-6 |
   | prediction error | 0.029 | 0.012 |

   The optimum here is the same programme solved with the weights divided by their maximum; the
   minimizer does not depend on the weight scale.

   The other weight scales I tried:
   - At a weight of 3e-8 or below, the dual reports infeasible, and the primal route runs.
   - At 3e-7 and above, the dual solve is exact.

   The baseline is no better at small weights. scikit-learn's primal fit was off by 0.046 at a
   weight of 1e-7, and by 0.015 at 3e-7, where the dual was exact. So this is not a regression
   against `4e57880a`. But two statements in the plan and the code are false at this scale:
   - "Equivalence is to the exact optimum".
   - "the component is what moves the coefficients" (in the plan and in the `_dual_certified`
     docstring).

   The weights are the user's sampling weights, passed through `_fit` without normalization. A
   user whose weights sum to 1 on a large sample reaches this scale.

   The 1e-7 case also shows that the strong-duality gap is blind whenever `d` is infeasible. That
   holds for an infeasible box as well as for `Z'd != 0`: here the gap was 1.6e-16.

   **Wanted fix.** There are three parts; each is a few lines.
   - Divide the weights by their maximum at the top of `fit`. The minimizer does not change, and
     the weights do not change at all when the maximum is 1, so neither SH1 nor the unit-weight
     witnesses move. This makes the 1e-7 case exact.
   - Complete the certificate so that it certifies optimality:
     - `Pd` small, as now;
     - the bound violation `max(lo - d, d - hi, 0)` at most 1e-8 times `max w`;
     - with `d` thus feasible, the gap `loss(beta) - y'd` at most a small relative tolerance.
       For a feasible `d`, `y'd` is a lower bound on the optimum, so a small gap bounds the
       excess check loss of the coefficients actually returned.

     On the accepted solves I measured, the gap was at most 1.1e-11 relative, so 1e-9 keeps a
     margin.
   - Add a witness: the uniform-weight-1e-7 law above at tau 0.2 and 2/3, asserting the
     following.
     - With rescaling, the dual route is taken and matches the rescaled optimum to 1e-8.
     - A deliberate-mutation control bites. The mutation removes the rescaling, for example
       by patching `fit` to skip it, or by calling `_fit_dual` with the raw weights. The
       certificate must then reject the solve through the bound test.

   Then restate the two claims in §2 and in the docstrings.

2. **nit: `_dual_certified` computes the projection through `solve(gram, ...)`.** Inside the floor
   this is accurate: the eigenvalue ratio is at least 1e-12, and on the near-floor designs above
   the result agreed with a QR projection to within a factor of 3. Below the floor, where the new
   witness runs, the normalized Gram is singular to working precision:
   - on the noise-1e-9 law, `eigvalsh` returns a negative smallest eigenvalue;
   - the computed values (9e-7 to 8e-5) are 400 to 500 times smaller than the true projection
     (4e-4 to 3.5e-2, from a thin QR of the normalized design).

   So the witness passes on a number that is not the quantity the plan describes. Here the
   margin is wide enough. The production path never reaches this regime, because the floor
   runs first. **Fix:** compute `q = qr(normalized)` and then `q @ (q.T @ d)` (cost `O(m p^2)`,
   the same as the Gram), or say in the witness docstring that the value there is not the
   projection.

3. **nit: §2 Affected study, expected-flip count.** The plan's "of order 1e-5" is right in
   spirit. The figure is about 8,600 x 1e-6 / 201, which is 4e-5; state that number, as review 2
   did.

## Remediation (plan rev 4)

| finding | adopted | plan section changed | note |
| --- | --- | --- | --- |
| 1 | adopted | §2 guards, witnesses; code | weights rescaled to max one; certificate adds the bound check and the duality gap at 1e-9 of the loss; witnesses: 1e-7 weights equal the unit fit, and mutation controls for bounds (1.5 d) and gap (coefficients moved 1e-3); claims restated |
| 2 | adopted (note) | witness docstring, §2 | Gram solve kept, since the floor precedes it in production; the witness docstring states the under-read |
| 3 | adopted | §2 Affected study | about 4e-5 |
