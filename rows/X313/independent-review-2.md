_Independent review, repeat on the fixes, 2026-12-25 (UTC). Row X313, cleverly-tmle 13ec54f54, 726e3575e, 10f2349c4 and 3bdec25ce. The text below is unedited._

# Verdict — changes requested

**2 blockers · 3 major · 1 minor**

The fitted PAF correction and the repeated-estimate label fix are substantially right. A shared-arm contrast can still lose a nonzero fold contribution, and the study’s mutation gate can fire for the wrong reason.

## Findings

### 1. Blocker — cancellation of the average slope discards nonzero fold gradients

`src/cleverly/inference/influence.py:3847,3862`  
`tests/unit/test_clustered_leverage.py:294–296`

**Input.** Two folds with natural-course risks 0.2 and 0.8. Form the contrast `paf + 3.125 * ey0`.

The reference-arm slopes are

| | Fold 1 | Fold 2 | Mean |
|---|---:|---:|---:|
| PAF | −5 | −1.25 | −3.125 |
| Contrast | −1.875 | 1.875 | 0 |

`_merged_arm` loses the fold contributions when the scalar gradient sums to zero. `_shared_clustered` then removes the arm altogether. Its residual variation enters the plug-in remainder, changing the working covariance and potentially the degrees of freedom and interval.

The dense test repeats the same mistake by skipping an arm whenever its mean slope vanishes. A third input can also expose the loss because the intermediate merge has already discarded information.

**Confidence:** High.

**Smallest fix.** Accumulate signed fold gradients before normalizing. Drop an arm only when every fold cancels within tolerance. Provide a representation for a nonzero vector with zero mean, and add the example above to an independently constructed dense test.

### 2. Blocker — the count-floor mutation can pass for the wrong reason

`tests/studies/sparse_arm_support.py:1892–1894,2248–2258`

**Input.** For each of the four estimands, let the mutant add one erroneous label above both floors while retaining every label that the count floor should remove.

`label_exact` counts mismatches in either direction. The mutation fires whenever every estimand has at least one mismatch. This input passes despite removing no count-floor label. A missing mutant reading also compares unequal to an expected positive label.

The revised replay itself disables the intended comparison correctly. The gate does not establish that this caused the observed failures.

**Confidence:** High.

**Smallest fix.** Require finite binary mutant readings, verify the mutant against the row-floor rule alone, and require at least one shipped-positive to mutant-negative transition attributable solely to the count floor for each estimand.

### 3. Major — undefined fold slopes have no explicit handling

`src/cleverly/inference/cluster.py:994–999`  
`src/cleverly/inference/influence.py:3742–3762`

**Input.** A positive-mass validation fold with no event, or an unoccupied intermediate fold number.

The first gives an infinite reciprocal risk followed by `inf / inf`. The second gives `0 / 0`, contaminating the mean slope. A trailing empty fold is invisible to `bincount` and changes the implied fold count.

The unread-total fallback still uses these nonfinite residual scales when computing deciding-cluster degrees of freedom. `deciding_clusters_df` rejects nonfinite shares at `cluster.py:2541–2542`.

The reviewed functions therefore provide no reliable fallback for these inputs. I could not establish whether earlier public-fit validation excludes each case.

**Confidence:** High on the arithmetic, medium on public reachability.

**Smallest fix.** Explicitly validate fold occupancy, mass and positive finite risk before normalization. Route undefined fractions through the library’s unavailable-inference handling. Test zero-event and empty folds separately.

### 4. Major — unread and undefined gradients are insufficiently distinguished

`src/cleverly/inference/influence.py:3742–3767,3813–3816,3845–3848`  
`tests/unit/test_clustered_leverage.py:692–703`

**Input.** A finite stored curve with a nonfinite arm gradient, as constructed by the new test. Also consider an infinite gradient.

Keeping an unread arm is correct when only the correction’s decomposition is unavailable. The curve can still support inference in that case.

However, the NaN example produces a finite correction without establishing that the underlying estimand has a defined derivative. The cancellation predicate also drops an infinite gradient because `inf <= 1e-8 * inf` is true. Nonfinite gradients can contaminate the weighted centring calculation before the fallback runs.

The new test verifies the record’s multiplier and degrees of freedom. It does not verify whether a mathematically undefined gradient can reach a printed interval.

**Confidence:** High on the local behavior. Public interval reachability remains unverified.

**Smallest fix.** Separate unavailable decomposition metadata from an undefined estimand derivative. Apply cancellation only to finite gradients. Add an interval-level refusal test for the latter case and retain the existing fallback test for the former.

### 5. Major — repeated-label regression coverage stops short of contrasts and stored copies

`src/cleverly/inference/influence.py:3656,3966–3982`  
`tests/unit/test_clustered_leverage.py:629–689`

**Input.** A three-draw estimate whose concentrated arm occurs only in a losing draw. Build a contrast using that arm, then save and reload the result.

`combined_leverage` preserves the minimum count, but `shared_leverage` constructs fresh records without copying `draw_leverage_count`. Consequently, applying it directly to combined records can lose the information. Building contrasts separately within every draw could avoid that loss, but the new tests do not establish the entire path.

The clustered test is a good losing-draw witness. The independent-row test changes an arbitrary draw and checks only the recorded count. It does not establish that the changed draw loses, or that the final status and note survive.

**Confidence:** High on the evidence gap. I did not establish a public contrast or serialization failure.

**Smallest fix.** Extend the losing-draw witness through a contrast and serialization round trip. Include a negative control with no concentrated draw and a contrast that cancels the concentrated arm. For independent rows, ensure the mutated draw actually loses.

### 6. Minor — the documentation overstates the concentration condition

`docs/technical-reference/inference.md:475–477`

**Input.** Unit-weight cluster variance shares of `(0.6, 0.2, 0.2)`.

Here \(A=B=0.44\), so \(1-2A+B=0.56\). One cluster holds more than half the variance share, yet the count-floor rule does not label the estimate.

The revised roadmap gets the implication right. The new study paragraph can still be read as making majority weight sufficient, and it does not distinguish weight from variance share.

**Confidence:** High.

**Smallest fix.** Describe the selected fits as those satisfying \(1-2A+B<1/2\) while passing the row floor.

## Checks with no finding

- **Fitted PAF gradient, for occupied folds with positive risks.** Writing \(r_v=E_v[Y]\) and \(\mu_v=E_v[Q_0]\), I obtain
  \[
  d\Psi=\frac1V\sum_v
  \left(-\frac{d\mu_v}{r_v}
  +\frac{\mu_v}{r_v^2}\,dr_v\right).
  \]
  With fold mass share \(S_v\), the residual coefficient is \(-1/(VS_vr_v)\). The revised mean gradient times the normalized fold scale reproduces it, including unequal fold masses and observation weights.
- **Working covariance and degrees of freedom.** For the fitted PAF, the same residual scale enters the totals, both sides of the working covariance, the variance reconstruction and deciding-cluster shares. The plug-in covariance carries the common reciprocal-risk factor under the stated working approximation. The natural-course derivative still contains the additional \(\mu_v/r_v\) term.
- **Repeated fitted estimates.** The minimum leverage count is independent of the winning multiplier. The strict comparison preserves the boundary at two. The `exact` guard avoids introducing the count-floor label on first-order records.
- **Known-score covariance.** Keeping the residual scale separate from centring fixes the identified inconsistency.
- **Study control implementation.** The two patched constants disable the respective comparisons. The new committed-record assertions also require full clustered label-check participation, closing the previously identified outranking loophole for that record.
- **Regression sensitivity.** The fitted PAF dense comparison, clustered losing-draw test and NaN-arm retention test exercise their respective old failures. The additional regime and scaling tests check identities that could already hold before the fixes.
- **Documentation arithmetic.** Independent exact-binomial calculations reproduce the quoted intervals for 748/800, 765/800 and 333/381. The new limitations concerning the unbounded moment match and linear-fluctuation covariance are appropriate.

## Verification limits

I reviewed the four specified diffs and the relevant final function bodies, using only the permitted review-context file. I ran no library imports, tests or studies and changed no files.

The scope excluded the complete public validation, interval rendering, serialization and repeated-contrast call paths, and the canonical study artifacts. I therefore cannot certify public reachability of undefined-gradient intervals, saved-result label preservation, the adaptive-IPTW covariance implementation, or the empirical study claims beyond the arithmetic and checks described above.