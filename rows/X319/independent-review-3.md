_Independent review, repeat on the fix, 2026-12-25 (UTC). Row X319, cleverly-tmle 1652ab22. The text below is unedited._

**Verdict — Request changes.** The fix closes the reported examples, but the new loading threshold still permits unsupported inference and can also withhold a supported estimate.

**2 blockers · 3 major · 1 minor**

## Findings

### 1. Blocker — A real loading can still pass, including in a joint test

`src/cleverly/inference/_projection_leverage.py:496`

**Input.** A saturated projection with an intercept and two modifiers, distributed as follows.

| Modifier 1 | Modifier 2 | Rows | Treatment |
|---:|---:|---:|---|
| −0.000018 | −0.000018 | 475 | Both arms |
| 0.000018 | 0.000018 | 475 | Both arms |
| 3 | −3 | 50 | Treated only |

Use varying outcomes in the observed arms.

Each slope's squared loading share on the empty cell is approximately `7.2e-11`. Both pass the new cutoff. The design Gram matrix has reciprocal condition number approximately `6.16e-10`, above the library's `1e-10` rank cutoff.

Yet three times the difference of the slopes is exactly the empty level's effect minus the average of the other two effects. The joint test still checks individual coefficient statuses at `effect_curves.py:287`, so it can reconstruct this missing direction.

Even a well-conditioned two-level basis exhibits the scalar problem. With levels 0 and 1 and the second level missing one arm, the contrast `intercept + 0.000005 * slope` has share approximately `2.5e-11`. Its loading is deliberate and far above floating-point rounding.

**Confidence:** High for the algebra and threshold comparison. I could not execute the complete fit.

**Smallest fix:** Check the unsquared loading against a floating-point error bound computed from the actual matrix products. Check the tested subspace jointly as well. Add both examples as regression tests.

### 2. Blocker — Cancellation can withhold a level that both arms inform

`src/cleverly/inference/_projection_leverage.py:493–496`

**Input.** A saturated basis `(1, V)` with `V = 1.1` and `V = 1.1001`, equal group sizes, both arms at the first level and one arm at the second. Request the curve at `1.1`.

The exact loading on the empty level is zero. Writing `g = 1.1001 - 1.1`, the empty column of the inverse is `(-1.1/g, 1/g)`. The implementation squares this column before evaluating the contrast.

A standard-library double-precision calculation of the four quadratic-form terms gave

```text
 121000000.00002666
-121000000.00002664
-121000000.00002664
 121000000.00002664
```

Their sum is `1.4901161193847656e-08`. The total loading should be 1. The unsquared dot product gives exactly zero in the same calculation.

The design passes the rank check, with reciprocal condition number about `5.1e-10`. The former 1% rule tolerated this residual. The new cutoff can turn it into a withheld interval. Exact rounding depends on the numerical implementation.

**Confidence:** High for the numerical failure mechanism, medium-high for this particular whole-fit reproduction.

**Smallest fix:** Retain the loading factors and compute squared norms after applying the contrast to those factors. Use a scale-aware rounding bound. Add shifted and nearly collinear versions of the supported-level test.

### 3. Major — Cell extrema can hide a third outcome value

`src/cleverly/inference/_projection_leverage.py:1416–1423`

**Input.** An intercept and dose, with the following observed outcomes.

| Dose | Outcomes |
|---:|---|
| 0 | 0.2, 0.5, 0.8 |
| 1 | 0.2, 0.2 |
| 2 | 0.2, 0.2 |

Use the identity link, or the logit link with bounds `(0, 1)`.

`known` contains only the distinct cell minima and maxima, so it contains `{0.2, 0.8}`. The scan takes the two-value branch. A negative slope separates both constant cells, although the outcome has three values and neither constant cell is at a link endpoint.

The same failure occurs with `0.2` replaced by a small positive value close to zero. The exact endpoint comparison never runs.

This is an existing defect that the revised branch leaves in place. It violates the requested distinction between two-valued and multivalued outcomes.

**Confidence:** High.

**Smallest fix:** Determine whether there are more than two distinct observed outcomes before reducing them to cell extrema. Use the same classification in the preliminary screen and full scan.

### 4. Major — Registered links with the same range miss the new check

`src/cleverly/longitudinal/msm.py:1295`

**Input.** Register a link under another name with the log link's inverse, derivative, cumulant and `support="nonnegative"`. Use the new count-outcome test's zero-cell design.

The registry accepts such a link. The new lookup recognizes only the literal names `"log"` and `"logit"`, so the equivalent registered link receives `limits=()`. Its zero cells escape the new separation check.

The same applies to an equivalent registered logit link. The existing support validation already obtains the registered `Link` object at `longitudinal/msm.py:493`.

**Confidence:** High.

**Smallest fix:** Obtain the endpoints from the registered link's declared range, adding explicit endpoint metadata if `support` alone is insufficient. Test an equivalent registered link.

### 5. Major — The bootstrap fix leaves an attachment route inconsistent

`src/cleverly/inference/influence.py:3459–3472`, `src/cleverly/inference/results.py:2308–2314`

**Input.** Take a withheld projection coefficient and call its public `with_bootstrap()` method with the ordinary percentile summary from its bootstrap draws. Alternatively, call `derived_bootstrap()` on withheld inputs with the optional `derived` argument omitted.

`with_bootstrap()` simply copies the supplied summary. The standalone record can therefore still have `diagnostic=False` and `withheld=False`, while `bootstrap_is_diagnostic(estimate)` returns true.

The optional derived route also sets `withheld=False` when no derived estimate is supplied and discards the inputs' withheld flags. It lacks the information needed to establish that the derived interval is reportable.

The new bootstrap test exercises the normal fit attachment and a reportable derived contrast. It does not exercise either route above, or a derived estimate that is itself withheld.

**Confidence:** High for the direct attachment route and the helper's behavior.

**Smallest fix:** Centralize normalization of the flags in `ParameterEstimate.with_bootstrap()`. Require the derived estimate when its status is needed to distinguish withheld inputs from a reportable combination. Test a withheld derived contrast and a serialization round trip.

### 6. Minor — The documentation promises withholding beyond the implemented scope

`docs/user-guide/conditional-effects.md:142–143`; `docs/technical-reference/inference.md:798–802`

**Input.** Three modifier levels, a linear basis with two terms, both arms at two levels and only treated observations at the third.

The user guide promises that coefficients and points reading the third group have no interval. `empty_cells()` explicitly skips this unsaturated basis. The technical reference also says that a centred modifier's intercept reads every cell, which requires conditions on the basis and centring.

The absolute promise that no small share passes is also contradicted by finding 1.

**Confidence:** High.

**Smallest fix:** Qualify the empty-group statement by saturation and the applicable targeting design. Describe the centred two-level example explicitly. State the numerical tolerance accurately.

## Checked and found sound

- **One-unit directions — no finding.** The `lost` calculation retains the 1% share separately from `unread`.
- **Built-in link endpoints — no finding on scale.** `cell_outcomes()` reads original outcomes or event indicators. The projection also operates on the original scale. The built-in log and logit endpoints are correct independently of `q_bounds`. Exact membership excludes nearby interior values whenever the multivalued branch is reached. Identity receives no additional endpoints.
- **Repeated linear program — no finding for feasible solves.** Each successful additional direction moves at least one previously unresolved row, and feasible increments cannot undo previous movement in exact arithmetic. A nonzero solver status returns no answer, and the caller conservatively withholds. I found no concrete nonterminating input. An explicit iteration bound would make the floating-point termination argument stronger.
- **Repeated sparse-arm label — no finding.** The report's prior status is combined by precedence only when the report is withheld for few deciding units. I found no reachable case where the change introduces an unrelated restriction.
- **Normal bootstrap attachment and persistence — no finding.** The ordinary fit and derived attachment paths now use the final estimate's status. The saved-result implementation serializes the record itself. Repeated derived contrasts deliberately have no attached bootstrap, and longitudinal fits refuse simultaneous bootstrap and multiple repeats.
- **Dead-coordinate whitening — no finding.** The change removes the artificial variance of a dead coordinate while retaining the positive-spread requirement.
- **Tests and block-reference documentation.** The centred empty-cell example, quadratic joint example, whole-fit zero-cell cases, additional LP groups, failed-solver stub, repeated sparse-arm case and dead-coordinate case target the intended changes. The indicator coding, ordinary outcomes and `1e-3` LP case are controls that should already pass. The block-reference percentages agree with the supplied review evidence after rounding.

## What I could not check

I reviewed `1652ab22` statically and used short standard-library numerical calculations. I ran no tests or studies, imported no scientific libraries, and changed no files. I could not verify the exact NumPy contraction order, HiGHS behavior at feasibility tolerances, complete-fit counterexamples, mutation-test outcomes or serialization round trips at runtime.