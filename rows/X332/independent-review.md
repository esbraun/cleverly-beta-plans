_Independent review, 2026-12-25 (UTC). Row X332, cleverly-tmle 9d282be4...78037984. The text below is unedited._

# Verdict — Changes required

**5 blockers · 3 majors · 1 minor**

The main covariance calculation agrees with rev 6. I found defects in pair-fit isolation, fallback handling, zero-variance handling, and the propagation of the correction through derived estimates. I also found a counterexample to a containment claim that the new tests purport to establish.

## Blockers

### B1. Continuous-outcome pair fits can read the outcomes of both excluded folds

`src/cleverly/estimators/tmle.py:6669,8857,8922`  
`src/cleverly/estimators/_nuisance.py:4611`  
`src/cleverly/interventions/_rule_learners.py:423–426`

**Input.** A continuous outcome, default `q_bounds=None`, three or more folds, and an outcome or rule learner sensitive to the scale of its training targets. Put the largest outcome in one excluded fold.

**Reasoning.** The scaler is derived from the full sample's extrema and passed into the pair fits. `utils/bounds.py:353–358` widens the observed outcome range by 10% at either end. A pair whose training outcomes range from 0 to 1 therefore sees different training targets if an excluded outcome changes from 1 to 100.

For example, a training outcome of 1 scales to approximately .917 in the first case and .092 in the second. A learner with an absolute regularization or splitting threshold can consequently produce a different pair rule without any change to its training rows.

The ordinary fold fits already share this preprocessing convention. Its use in the new pair fits defeats the stated independence property. The tests checking training indices cannot detect it.

**Confidence.** High.

**Smallest fix.** Derive the pair's training scaler from its complement when bounds are inferred. Use that scaler consistently throughout its inner fits and pseudo-outcomes. Keep the original fold's scale for evaluating the transfer. Add a test that changes only excluded outcomes and checks the pair's predictions with a scale-sensitive learner.

### B2. A valid ordinary fit can crash during pair preflight

`src/cleverly/interventions/_rule_learners.py:847–855,878–880`  
`src/cleverly/data/causal_data.py:2001–2002`  
`src/cleverly/estimators/tmle.py:3682–3683`

**Input.** A three-fold blip-rule fit with 24 rows, eight per fold, and sufficient treatment and outcome support in the ordinary training and inner folds.

**Reasoning.** Each ordinary rule trains on 16 observations. Each pair rule trains on eight. `CausalData.subset()` requires at least ten observations and raises `DataError` for the pair.

The preflight calls `data.subset()` outside `pair_errors`. Its handler only wraps the subsequent explicit refusal. `learned_rule_pairs()` catches `PairFitError`, so the original `DataError` escapes and aborts the fit.

There is a second uncovered stage. `rule.treat()` runs after the pair error handler exits. A pair-specific `DataError` or `CapabilityError` during prediction similarly escapes.

A stacked three-fold fit with three clusters also exposes the inner-partition problem. The pair complement has one cluster, and `random_partition()` raises `ValueError` at `learners/crossfit.py:1208`. The planning path makes the same partition.

**Confidence.** High on the uncovered exception paths.

**Smallest fix.** Put complement construction, partitioning, support checks, fitting and prediction inside the pair-specific handler. Explicitly preflight the minimum number of observations and independent units in both planning and fitting. Continue propagating unrelated exceptions.

### B3. A zero curve incorrectly suppresses a positive correction for a learned **value**

`src/cleverly/inference/fold_covariance.py:89–100`

**Input.** A learned value with zero empirical influence variance and positive reciprocal transfers. For example, consider the stored transfer matrix

\[
T=\begin{pmatrix}
0&.1&0\\
.1&0&0\\
0&0&0
\end{pmatrix}.
\]

**Reasoning.** The covariance is .02. The learned value has `reference_variance=0` by default. With `influence_variance=0`, `dropped` evaluates `0 <= 1e-12 * 0`, which is true. The reported variance is then zero instead of .02.

This can arise when the selected arm has constant fitted contribution and zero residual, while a pair rule selects a different arm with a different contribution. The special exception in section 3.6 applies to cancelling contrasts. A standalone value has no comparator to cancel.

The same predicate is used by the joint covariance calculation.

**Confidence.** High. The record-level counterexample follows directly from the implementation.

**Smallest fix.** Store explicitly whether the record represents a contrast eligible for cancellation. Apply the tolerance only to eligible records. Test a learned value with a zero curve and positive transfer covariance alongside a copied-rule contrast.

### B4. A dropped contrast can regain its covariance in another contrast

`src/cleverly/inference/fold_covariance.py:278–298,357`  
`src/cleverly/inference/results.py:1044–1050`

**Input.** Use the existing copied-comparator fixture in `tests/unit/test_learned_rule_fold_covariance.py:543–564`. Select the stored zero difference \(D=L-K\) and the known mean \(K\). Form `result.contrast(lambda p: p[0] + p[1], [DIRECT, KNOWN])`.

**Reasoning.** The fixture deliberately gives \(D\) a zero curve and a positive raw covariance. Its reported correction is dropped. The joint covariance code excludes that record entirely.

`combine_folds()`, however, includes the raw transfers of every non-`None` record, including dropped records. The new contrast has the curve of \(K\), which has positive variance, so it no longer satisfies the drop tolerance. Its positive correction reappears.

For example, with \(V_K=.01\) and raw \(C_D=.02\), the joint matrix gives .01 for the sum and the derived contrast gives .03. This reverses the planned guarantee that a variance read from the joint matrix is at least the variance reported by `contrast()`.

**Confidence.** High.

**Smallest fix.** Give dropped records a consistently zero effective transfer when combining already reported estimates. Preserve raw transfers separately for diagnostics. Test the derived contrast against the corresponding quadratic form of the joint matrix.

### B5. The common-outcome MOVER containment test excludes a counterexample

`tests/unit/test_learned_rule_fold_covariance_readers.py:213–241`  
`src/cleverly/inference/influence.py:2629–2649`

**Input.** Two means of .12, initial SEs .05 and .10, correlation −.5, and an added variance of .0011 for the learned mean alone.

**Reasoning.** Applying the test's logit and correlated-MOVER formulas gives the following lower limits.

| Quantity | Original | Corrected |
|---|---:|---:|
| Learned SE | .050 | .060 |
| Comparator SE | .100 | .100 |
| Difference variance | .0175 | .0186 |
| Implied correlation | −.5000 | −.4167 |
| Lower limit | −.385020 | −.384542 |

The corrected lower limit moves inward by .000478. Both means are inside the claimed common-outcome range.

The test draws correlations exclusively from `[0, .95]` and restricts the variances to a narrow range associated with roughly 1,000 observations. It cannot establish containment over the stated range of means. The rare-outcome test also accepts a method that **never** shortens either side because it asserts only an upper bound on shortening.

I independently calculated these endpoints using standard-library arithmetic.

**Confidence.** High for the interval arithmetic. This is a counterexample to the general numerical claim, without asserting how frequently it occurs in fitted data.

**Smallest fix.** Limit the containment claim to symmetric scales and the variance itself. Add the explicit MOVER counterexample and require an actual inward movement in the rare-outcome witness if that behavior is being pinned.

## Majors

### M1. Repeated stacked differences retain the first split's MOVER components

`src/cleverly/interventions/learned.py:1930–1942`  
`src/cleverly/estimators/tmle.py:6655–6658,12155`  
`src/cleverly/inference/influence.py:2565–2588`

**Input.** A binary learned-rule risk difference with `cv_evaluation=False`, `repeats=3`, and a known comparator. Choose splits with different learned means.

**Reasoning.** `_with_arm_components()` now correctly gives the learned arm its full variance within each split. `mean_over_splits()` subsequently replaces the first split's point, curve, variance and fold record, leaving its `components` unchanged.

The stored arms therefore describe split one. Usually their difference fails the \(10^{-9}\) consistency check and the direct estimate silently falls back to the identity interval. If the differences coincide, MOVER can instead use the first split's arm variances. Neither outcome gives MOVER the intended split-averaged arm records.

The existing repeated-split test checks the variance of the direct difference, while the new direct-MOVER tests exercise single splits.

**Confidence.** High on the stale components. This aggregation behavior predates the change, but it prevents the new arm correction from reaching this reader.

**Smallest fix.** Aggregate corresponding components with the same split-mean operation and rebuild the difference's components. Compare its interval and p-value with a contrast of the two aggregated reported means.

### M2. Pair preflight can miss an entirely absent treatment arm

`src/cleverly/interventions/_rule_learners.py:325–332,847–855`  
`src/cleverly/estimators/_nuisance.py:4534–4548`

**Input.** A binary pseudo-outcome rule with treated observations in exactly two outer folds, sufficiently numerous that every ordinary training complement passes its inner checks. Leave those two folds out together.

**Reasoning.** The plug-in preflight checks against `data.arm_codes`. The rule-learner preflight constructs its required treatment support using `np.unique(treatment)` **after** subsetting to the complement. When the complement contains only controls, the required treatment support becomes `{0}`.

The preflight therefore misses the absent arm. It also does not independently restrict support to positive-weight observations. A later learner may refuse, but the promised preflight has already failed, and the behavior depends on the nuisance learner.

**Confidence.** High for the preflight defect. The ultimate failure mode depends on the fitted learner.

**Smallest fix.** Check the pair complement against the full data's required treatment codes and positive-weight support before checking its inner partitions. Reuse the same support logic in the planner.

### M3. Pair training indices consume quadratic memory in the fold count

`src/cleverly/interventions/_rule_learners.py:841–843`  
`src/cleverly/estimators/tmle.py:6258–6270,6301–6302`

**Input.** A blip or classification rule with 100,000 observations and 50 folds.

**Reasoning.** `trains` materializes the training indices of all 1,225 pairs simultaneously. With equal folds and 64-bit indices, that allocation alone is

\[
1,225 \times 96,000 \times 8
=940,800,000\text{ bytes}.
\]

That is approximately 897 MiB, before fitting any pair. The stored `int8` pair-rule matrix is only 5 MB.

The memory prediction still explicitly excludes learned-rule fits. The planned guard therefore does not cover the new allocation. The cost grows as \(O(nV^2)\) even though only one complement needs to be resident during each preflight or fit.

**Confidence.** High.

**Smallest fix.** Generate each complement on demand in both passes. Include the actual persistent matrices and peak temporary allocations in the memory prediction, or explicitly retain the unsupported-budget limitation in the specification.

## Minor

### m1. The purported rare-level EP test injects the failure before any EP curve fit

`tests/unit/test_learned_rule_fold_pairs.py:232–249`

**Input.** The test's own EP fixture.

**Reasoning.** The monkeypatch raises `DataError` immediately whenever `fold` is absent. Its message names `W2`, while the declared modifier is `W1`. No pair EP curve is actually fitted.

This is a useful exception-handler test. It gives no evidence that the real rare-level failure reaches that handler, which was the specific concern raised in the independent plan review.

**Confidence.** High.

**Smallest fix.** Keep the injected-error test and add a deterministic rare-level EP fixture that fails inside the real curve fit after passing preflight.

## Scope conflict — optimal-rule value

Check 6 asks for the optimal-rule value to remain unchanged. Rev 6 sections 1 and 3 explicitly include it in the correction.

The implementation follows **rev 6**. `src/cleverly/targets/builtin.py:799,867` passes the correction into both the optimal value and its contrasts. The benchmark test at `tests/unit/test_learned_rule_fold_covariance_readers.py:427–435` also expects the original optimal fit to perform pair refits.

I have excluded this conflict from the severity counts. If check 6 governs, changing optimal-rule inference is an additional blocker. If rev 6 governs, **no finding** on that route.

## What I checked and found sound

| Check | Assessment |
|---|---|
| Transfer algebra | **No finding.** The code uses the uncentred difference, retains the original fold's nuisance predictions, restores outcome units, and multiplies reciprocal transfers. |
| Fold and stratum weights | **No finding.** The stacked calculation uses observation mass, the equal-fold conversion divides out each fold's own mass share, and the stratum mixture uses its shares. |
| Repeated covariance | **No finding** in the scalar calculation. The split covariances are averaged before clipping. |
| Ordinary joint covariance | **No finding** for live records. The joint matrix averages before taking its positive spectral part and checks fold assignments. B4 concerns dropped inputs. |
| Single-split contrasts and ratios | **No finding** in the signs, reported-scale derivatives, ratio gradients or transformed transfer scaling. |
| `_with_arm_components` | **No finding** for a single stacked split, including embedded strata. The learned arm receives its own correction once. |
| Bands and critical values | **No finding.** The Sidak branch precedes the multiplier paths and uses the reported variance for endpoints. |
| Numerical tolerances | **No finding.** The score and stopping-rule readers use the curve's SE. |
| Sensitivity limits | **No finding.** The correction enters the estimate and combined endpoint variances and stays out of the bias-only variance. |
| Pair indexing and random streams | **No finding** in the exclusion masks, unordered pair reuse, canonical seed ordering or plug-in worker dispatch. B1 concerns preprocessing outside those masks. |
| Whole-result fallback | **No finding** once a failure becomes `PairFitError`. B2 and M2 identify gaps before that point. |
| Frozen replay and refutations | **No finding** in matching fold assignments, clearing pairs on unbinding, subset scatter, placebo SE selection, or point-only benchmark and drift refits. |
| Saved results | **No finding** in record retention or the saved-result contrast path. |
| Ordinary and in-sample fits | **No finding** in the pair-fit gating for these fits. |

## What I could not check

I performed a static review and short standard-library calculations only. I did not import the library, run tests, execute a study, measure peak memory, or independently reproduce worker behavior. The proposed failure inputs are consequently code-derived witnesses, except for the independently calculated numerical examples.

I could read the required intent files and the relevant source and test files. I did not open the implementation reviews or `progress.md`. The owner decisions, pending study, documentation and registration work were excluded as requested.