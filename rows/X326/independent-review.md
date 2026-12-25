_Independent review, 2026-12-24. Row X326 Part A, cleverly-tmle commits `2239d9229ed9...e9bc7c70f880`. The text below is unedited._

**Verdict — Request changes.**

**2 blockers · 3 major · 2 minor**

The repair has the right first-order expansion for a regular, single-split estimate. I found failures in its finite-sample behavior, repeated-split arithmetic, and evidence checks.

## Findings

### 1. Blocker — Increasing confidence can narrow the interval

`src/cleverly/sensitivity/_limits.py:143–150`  
`tests/unit/test_moved_mean_limits.py:534–546`  
`plan.md:191`

**Input.** A lower end with a normal reference, \(\hat\psi=.02\), \(SE_\psi=.00626\), \(b=.024\), \(SE_b=.00368\), and correlation \(r=.9999\). These are feasible covariance inputs. Near-perfect positive correlation arises when the same rare outcomes dominate the mean and residual-variance curves.

**Calculation.** The point end is −.004. Applying the implemented formula gives approximately

| One-sided level | \(d_L\) | \(q\) | Lower limit |
|---|---:|---:|---:|
| .90 | .006628 | .005211 | −.005420 |
| .95 | .008076 | .006885 | −.005195 |
| .975 | .009205 | .008414 | −.004801 |
| .99 | .010386 | .010287 | −.004176 |

The lower limit moves inward as confidence increases. With \(r\) near one, the root approaches \(|d_L-q|\). The two distances grow at different rates and can cancel.

Strength monotonicity can fail too. With \(\hat\psi=.002\), \(SE_\psi=.002\), \(SE_b/b=.5\), \(r=.999\), and level .95, increasing \(b\) from zero to .0005 raises the lower limit from .000385 to .000522.

The real-fit grid misses both cases. The plan's monotonicity criterion therefore does not follow from its proposed formula.

**Confidence:** High for the arithmetic and failure of the proposed rule. Medium for its frequency in fitted data.

**Smallest fix:** Add both counterexamples as regression tests. Enforce outward nesting in level and strength, or derive a replacement that guarantees it. Recheck coverage wherever that changes the limits.

### 2. Blocker — The audit passes two changed studies without examining their changed intervals

`tests/studies/evidence/asymmetric_audit.py:229–231,1121–1133`  
`tests/canonical/asymmetric-audit-screen.csv:128,180`  
`tests/studies/evidence/asymmetric_refit.py:122`

**State.** Both `learned-rule-ovb-limits` and `ovb-limit-default-level` remain in `CURRENT`, with reasons saying their committed runs used the shipped intervals.

The changed evidence pages explicitly establish that those runs used the old rule.

`screen_row()` returns immediately for `CURRENT`. It sets the coverage change to zero without loading the study. The committed screen consequently records zero for both studies, even though the new evidence pages report changes up to .008 and .010.

The recorder also retains version 2, so the audit cannot distinguish records obtained before support for `moved_mean_half_width` was added. The separate interval audit still reconstructs a logit interval at the recorded end (`tests/studies/evidence/interval_audit.py:842–850`).

This is a gate passing for the wrong reason. The plan permits retaining historical studies after a successful probe, but that does not make the historical intervals current.

**Confidence:** High.

**Smallest fix:** Classify the two studies as historical runs covered by the paired probe, with an explicit audit disposition and checked evidence. Version the recorder change and require appropriate records for affected groups. Correct the claim about the shipped-rule audits in `docs/technical-reference/method-evidence/ovb-limit-coverage.md:19–22`.

### 3. Major — Repeated splits can lose the entire half-width to cancellation

`src/cleverly/sensitivity/_limits.py:147–150`  
`tests/unit/test_moved_mean_limits.py:602–637`

**Input.** Five splits with identical point centers and the following standard errors. Within each split, the two curves are positively aligned for the upper end.

| Split | Mean SE | Bias SE |
|---|---:|---:|
| 1–2 | .015625 | .03125 |
| 3 | .015625 | \(2^{-40}\) |
| 4–5 | .046875 | \(2^{-40}\) |

The median rule gives \(SE_\psi=.015625\), \(SE_b=2^{-40}\), and \(SE_{\rm end}=.046875\) to displayed precision. Take \(\hat\psi=.5\), \(b=.1\), and level .95.

The resulting \(r\) is approximately \(-2^{36}\), which the implementation deliberately permits. Here \(d=.0256782\) and \(q=1.4960\times10^{-12}\).

The intended expression gives

\[
\sqrt{d^2+q^2-2rdq}=.0770648.
\]

The implemented rearrangement subtracts two quantities of order \(10^{18}\) to recover a quantity of order \(10^{-3}\). In double precision it can return zero. The subsequent `max(0, square)` conceals the cancellation.

The existing below-minus-one test uses \(r\approx-1.92\), far from this boundary.

**Confidence:** High.

**Smallest fix:** For negative correlations, evaluate the original sum directly, where all terms are nonnegative. Keep the cancellation-resistant rearrangement for positive correlations. Add the five-split witness.

### 4. Major — The paired-probe acceptance decision is not independently checkable

`plan.md:293–297`  
`tests/canonical/recorded-before.md:58,142`  
`docs/technical-reference/method-evidence/ovb-limit-default-level.md:3–10`  
`docs/technical-reference/method-evidence/learned-rule-ovb-limits.md:3–10`

**State.** The change retains the registered studies and their licenses based on a stated 1,000-draw paired probe. The diff contains its conclusions, but no per-cell paired counts, reconstructed intervals, or executable check of that acceptance decision.

A coverage change alone does not determine its uncertainty. For example, a change of +.004 in 1,000 draws can mean four gains and zero losses, or 24 gains and 20 losses. The corresponding paired standard errors are about .0020 and .0066. The 99% half-widths are approximately .0051 and .0171 before incorporating the committed coverage uncertainty.

The latter can change the acceptance decision. The probe also needs to account for the overlap between the committed draws and the refitted subset. Study D's two-sided primary gate needs its own check.

The new diagnostic CSV covers a different experiment. Its tests cannot establish these registered-study conclusions.

**Confidence:** High that the acceptance decision cannot be reconstructed from the supplied change. I cannot determine whether any individual cell actually fails.

**Smallest fix:** Commit the per-cell old/new paired counts, denominators, original coverage, interval calculation and gate result. Add a test that recomputes every acceptance decision, including Study D's primary phase, and records the required conditional escalation.

### 5. Major — The rare-outcome diagnostic counts draws for which the package withholds inference

`tests/diagnostics/x326_moved_mean_limits/run.py:111–144,154–166,171–181`  
`src/cleverly/sensitivity/omitted_variable.py:3987–3990`

**Input.** A draw of the rarest law in which the arm being estimated has zero observed outcomes.

The package marks a constant arm with `constant_arm_cell_plugin` and excludes it from the moved-mean branch. Its diagnostic limits follow the identity-scale fallback, and the inferential accessor refuses them.

The diagnostic instead calls `bound_limits()` for the mean distance and then unconditionally constructs the joined MOVER distance. It records coverage for that synthetic limit in the same denominator as reported limits. Recording `support.label` does not distinguish or remove these draws.

With approximately six events in an arm, a zero count is plausible. A Poisson approximation gives \(e^{-6}\approx.0025\), or roughly nine such draws in 3,680. That is material relative to some of the reported differences between rules.

**Confidence:** High for the differing code paths. Medium for the effect on the committed coverage numbers.

**Smallest fix:** Record refusal and inference status separately. Compare the diagnostic rule with the actual reported outer limit on every eligible draw. Publish coverage conditional on availability alongside the refusal rate, and update the table accordingly.

### 6. Minor — The inference page states the zero-strength equality without its level condition

`docs/technical-reference/inference.md:174–176,186–201`  
`src/cleverly/sensitivity/omitted_variable.py:3643,3939–3943`

**Input.** An ordinary estimate with a two-sided 95% `ci` and a default omitted-variable bound at zero strength.

The bound uses one-sided .95, with normal critical value 1.64485. The estimate's `ci` uses 1.95996. They differ even when the bias is exactly zero.

The new display also omits the stopping-margin adjustment and the repeated-split center qualification. The implementation and the private docstring already distinguish these cases.

**Confidence:** High.

**Smallest fix:** State that equality with `ci` requires one draw and `level=1-alpha/2`. Identify the displayed formula as the single-draw, zero-margin case and describe the two adjustments.

### 7. Minor — The rare-outcome documentation hides a material same-cell regression

`docs/technical-reference/inference.md:203–215`  
`tests/diagnostics/x326_moved_mean_limits/reading.csv:64,76`  
`plan.md:133–135`

**Input.** The rarest law, lower limit of `ey1` at multiplier .2739, or lower limit of `ey0` at .1054.

| Case | Old coverage | Repaired coverage |
|---|---:|---:|
| `ey1`, .2739 | .9378 | .9052 |
| `ey0`, .1054 | .9647 | .9250 |

The table correctly compares minima, but those minima occur in different cells. The plan specifically says the documentation will disclose that the repair can reduce coverage in the same cell. The new page omits that qualification.

**Confidence:** High.

**Smallest fix:** Add one sentence with these paired examples and state that the table compares minima across different cells.

## Checked and found sound

- **Estimand and signs — no finding.** The two signed endpoints, covariance sign reversal, and inner versus outer bias distances agree with the proposed construction.
- **Regular-case asymptotics — no finding.** For an interior mean, positive fixed bias scale, regular joint influence expansion and convergent critical value, the leading variance reduces to the signed endpoint variance.
- **Critical values and degrees of freedom — no finding.** Both components use the estimate's reference, including its curve and leverage degrees of freedom.
- **Variance plumbing — no finding.** The three errors use the same variance operator and leverage multiplier. The fold-evaluated path retains its existing scaling, centring and cluster handling.
- **Stopping margin and point-end clamp — no finding.** The implementation places the incremental margin outside the root and applies the clamp afterward.
- **Unchanged paths — no finding.** The binary difference, continuous outcome, clustered identity-reference and marginal-bound paths retain their previous interval constructions.
- **Support routing — no finding beyond the evidence issues above.** I found no new registry expansion or separate bypass in the inspected stored readings, derived contrasts, repeated-split handling, summaries or confidence-limit robustness-value routing. The confounding contour displays point bounds.
- **Part B — no finding.** The change does not prematurely introduce plain-bound licenses.

## Could not check

- The actual paired-probe results, their claim that every 99% interval clears its gate, or the required 20-draw replay of `ovb-limit-coverage`.
- The numerical reproducibility of the committed diagnostic draws or the frequency of the counterexamples in fitted data.
- Runtime behavior of the test suite, serialization and rendered plots. This was a read-only review by inspection and hand calculation, as requested.
