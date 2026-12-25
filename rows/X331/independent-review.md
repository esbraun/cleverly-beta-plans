_Independent review, 2026-12-25 (UTC). Row X331, cleverly-tmle 102bf605...9b09bc6b. The text below is unedited._

**Verdict — Changes requested.** The core regret calculation looks sound, but an optimal contrast can still acquire a supported label, one mutation control passes for the wrong reason, and several statistical claims exceed their evidence.

**4 blockers · 3 major · 2 minor**

## Blockers

### 1. A contrast-only retarget can acquire the learned-rule support label

`src/cleverly/_support.py:2511` · `src/cleverly/estimators/tmle.py:9157` · `src/cleverly/interventions/learned.py:2458`

**Input — natural.** Fit the optimal value beside `Static(1)` with an estimated treatment mechanism, using the ordinary fold-evaluated plug-in configuration. Then call `retarget` with `estimands=("ate_optimal_rule",)`.

The retarget accepts this request because the original estimator declared the optimal family and has a comparator. Classification, however, recognizes P12 only when the requested names contain `ey_optimal_rule`. The contrast alone falls through to P11.

The resulting configuration can match `T44.fold_evaluated` at `_support_rows.py:1717`, which licenses learned-rule contrasts. The estimate can therefore carry the new regret allowance and a `supported` label simultaneously.

The new retarget test at `tests/unit/test_optimal_rule_regret.py:698` requests only the value, so it misses this route.

**Confidence — high.** Static trace through the public retarget, target registry and support classifier.

**Smallest fix.** Recognize either optimal target name in `_point_families`. Test contrast-only retargeting with estimated and known mechanisms, including the reversed reference.

### 2. The double-addition mutation control passes without its mutation

`tests/unit/test_optimal_rule_regret.py:901–916`

**Input — ordinary.** The test's own `_of("contrast")` fixture.

The test expects an assertion to fail after inserting a second allowance into `interval_reference`. But its assertion compares the default **one-sided 95%** omitted-variable limit against the upper endpoint of a **two-sided 95%** confidence interval.

`inference/influence.py:4063` converts the former to `alpha=0.10`. The fixture uses `alpha_sig=0.05`. Even for a simple normal interval, the two critical values are 1.645 and 1.960.

Consequently, replacing the mutation with a no-op still generally makes `_rejected(check)` pass. The control cannot establish that double counting was detected.

The separate direct comparisons at lines 886–899 are useful and mitigate the implementation risk.

**Confidence — high.**

**Smallest fix.** Pass `level=0.975`, run `check()` successfully before monkeypatching, then require it to fail after the mutation.

### 3. The evidence pages assert that unmeasured coverage gates still pass

`docs/technical-reference/method-evidence/learned-rule-ep.md:13–18` · `learned-rule-ep-declared.md:5–10` · `ovb-limit-default-level.md:14–19` · `tests/canonical/recorded-before.md:53–54,60,144`

**Input — the actual registered configurations.**

The EP diagnostic measures 100 draws at **n = 2,000**. The registered calibration gate concerns **n = 16,000**. The diagnostic records the following paired coverages.

| Cell | Without allowance | With allowance |
|---|---:|---:|
| Default EP | .92 | .96 |
| Declared sieve | .94 | .97 |
| Declared learner | .94 | .94 |

The pages transfer the mean allowance in SE units to the larger sample, approximate the coverage gain, and conclude that the gated cell stays below .98. Neither the transfer nor the gate follows from those readings. Even the three observed changes differ substantially.

The gate also compares a **confidence bound** on coverage against .98. The argument compares an approximate coverage point estimate.

The omitted-variable pages go further. `tests/diagnostics/x331_regret_allowance/run.py:89–119` contains no omitted-variable limit cell. Its output cannot establish that the .85-level negative control remains below .92.

Nonnegative widening protects the coverage floor where containment holds. It provides no protection against an upper coverage ceiling or a negative control becoming too successful.

**Confidence — high.**

**Smallest fix.** Keep the historical verdicts explicitly historical. State the measured diagnostic results and describe the extrapolations as estimates with unverified gates. Remove the assertions that these particular gates still pass unless matched evidence establishes them. This does not require undertaking the excluded section 5 study.

### 4. The published accuracy claim lacks a necessary condition

`docs/technical-reference/point-treatment-tmle.md:2805–2808`

**Input — plausible.** A correct, approximately normal learner with effects concentrated in a narrow interval around one fold-estimation standard deviation.

The page claims that a bounded density at zero and approximately normal fitted effects make the mean estimated regret close to the mean regret. A bounded density at zero does not ensure local flatness over the noise scale.

For example, take true effects uniformly distributed on `[0.99s, 1.01s]`. The density is bounded and zero near zero. Under the normal approximation used in the plan, the actual mean regret is approximately `.159s`, while the plug-in expectation is approximately `.103s`. The latter is about 35% low.

The change's own quadrature test at `tests/unit/test_optimal_rule_regret.py:265–277` supplies the latter number. The simulation at lines 214–246 instead uses a broad, flat distribution.

**Confidence — high.**

**Smallest fix.** Restore the plan's condition that the effect density be approximately flat over several noise standard deviations around zero, and distinguish the idealized fixed-spread quadrature from the finite-fold estimator.

## Major

### 5. Shared regret survives an exact algebraic cancellation

`src/cleverly/inference/regret.py:191–202` · `src/cleverly/inference/results.py:1051`

**Input — natural.** Fit both static comparators and form the difference between the two optimal contrasts.

\[
(\hat V_{\rm opt}-\hat V_1)-(\hat V_{\rm opt}-\hat V_0)
=\hat V_0-\hat V_1.
\]

Both inputs carry the same upper allowance \(r\). `combined_regret` treats them separately and returns `below=r, above=r`. The identical direct comparison of the two fixed regimes carries no allowance.

For \(r=.01\), the derived interval gains .02 in width and its p-value changes, although the optimal value has disappeared from the estimand.

The implementation follows the plan's componentwise gradient formula, and the new reference page acknowledges this limitation at line 2827. I classify it as major because it is a conservative, disclosed defect in the proposed rule. It is also exactly the cancellation case requested in this review.

There is no cancellation witness in the new tests.

**Confidence — high.**

**Smallest fix.** Preserve the identity of a shared regret contribution and combine its signed coefficients before splitting them into lower and upper amounts. Keep distinct stratum contributions separate. Test the identity above against the direct fixed-regime contrast.

### 6. The documentation promises unconditional p-value inversion despite the checked counterexample

`docs/technical-reference/inference.md:154–157` · `docs/technical-reference/point-treatment-tmle.md:2820–2822` · `tests/unit/test_optimal_rule_regret.py:536–550`

**Input — unusual, but constructible.** The independently checked MOVER example with means .7 and .7, SEs .10 and .07, correlation .995, and upper allowance .005.

Its extended 95% upper endpoint is approximately .02091. The null .022 is outside that interval, yet its p-value is approximately .364. The underlying MOVER endpoints are non-nested.

The plan explicitly retained the nesting qualification after the independent check. The changed documentation drops it. The new grid test also never establishes the planned nesting prerequisite.

There is a second missing qualification. A null outside the parameter bounds is assigned zero only when a positive allowance activates `_allowed_test`. A zero allowance preserves the old identity-scale behavior.

**Confidence — high.** The supplied checked finding establishes the numerical example. The source confirms the inversion method remains unchanged.

**Smallest fix.** Qualify the equivalence by nesting, domain, positive allowance and available inference. Assert nesting on the real MOVER witnesses before using them to check inversion.

### 7. The summary suppresses the most informative zero-allowance diagnostic

`src/cleverly/_summary/_estimates.py:760–779` · `tests/unit/test_optimal_rule_regret.py:196–210` · `docs/user-guide/reading-output.md:189–192`

**Input — common with variable selection.** The outcome learner drops treatment in every fold.

The regret record is correctly `(below=0, above=0, unsettled=1)`. The summary filters out every record whose total is zero. Thus the user sees neither the estimated amount nor the 100% unsettled share. This is precisely the case where interpreting zero regret as reassuring would be particularly misleading.

The test explicitly requires the allowance note to be absent. Its separate `regret_copied` note requires a zero estimate and zero SE, so a value-only fit receives no corresponding diagnostic.

This contradicts the plan's requirement to print both diagnostics and the user guide's description of the output.

**Confidence — high.**

**Smallest fix.** Print the unsettled share whenever an eligible estimate carries a record, including a zero amount. Retain the comparator-specific note separately. Require the existing covariates-only fixture to display 100%.

## Minor

### 8. A zero-SE endpoint can reject itself through floating-point subtraction

`src/cleverly/inference/influence.py:3015–3020`

**Input — uncommon.** A zero-SE identity-scale derived estimate with `psi=.1`, upper allowance `.05`, and a caller testing the reported upper endpoint.

Standard-library arithmetic gives:

```text
upper                  0.15000000000000002
upper - allowance      0.10000000000000002
```

The nearest-null calculation places that value strictly above `.1`. The zero-SE branch compares it with the unextended point interval and returns p = 0, although the tested null is exactly the returned upper endpoint.

The existing test uses `psi=0` and tests half and twice the allowance. It cannot expose this rounding discrepancy.

**Confidence — high** for the arithmetic, moderate for its frequency in actual fits.

**Smallest fix.** For zero SE, compare the original null directly with the finished extended endpoints. Test both returned endpoints and the adjacent representable values outside them.

### 9. The reversed contrast is described with the wrong sign

`src/cleverly/interventions/learned.py:1645–1650`

**Input — natural.** Set `reference="learned rule"` beside a static regime or the natural course.

The numerical builder correctly reverses the contrast and puts the allowance below. The learned-rule record still says each contrast targets the optimal value minus its comparator. The reported contrast in this case is comparator minus optimal value.

This inconsistency predates the change, but it now directly conflicts with the new explanation of which endpoint receives the allowance.

**Confidence — high.**

**Smallest fix.** Carry the reference direction into the record's composition text or describe the comparison without specifying a direction. Check the full summary in the existing reversed-reference fixtures.

## What I checked and found sound

| Check | Result |
|---|---|
| Fold mean, unnormalized sum of squares, Gaussian tail, zero-spread conventions | No finding |
| Observation weighting, fold-evaluated averaging, stacked weighting, stratum mixture and embedding | No finding |
| Plug-in, by-arm, blip and EP outcome-scale conversion | No finding |
| Mean over repeated draws, including the unsettled share | No finding |
| Static and natural-course comparison directions, including the learned-rule reference | No numerical finding |
| Ratio and odds-ratio gradients, including the reported-ratio factor and denominator reversal | No finding |
| Ordinary transformed intervals and allowance propagation | No finding |
| Positive-allowance clipping, interior nulls and withheld interval ordering | No finding beyond the endpoint issue above |
| Multiplier band endpoint adjustment | No finding |
| `_clamped_limit`, including the early clamp return, and robustness-value use of the same limit | No implementation finding |
| Intermediate-level selection, ordinary same-target retargeting and serialization | No finding |
| Removal of P12 support rows and preservation of ordinary learned-rule rows | No finding beyond the contrast-only retarget escape |

## What I could not check

I reviewed the specified diff and the three permitted planning files, traced the implementation and tests, and used standard-library arithmetic for numerical checks. I did not run a suite, study, library fit or third-party numerical package, or change any files.

Consequently, I could not verify runtime behavior across learner backends, execute serialization round trips, reproduce the recorded simulation results, or establish coverage of the new interval. The section 5 study and final small-effect wording remain outside this review.