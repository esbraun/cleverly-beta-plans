# F core estimator checks and variance reconciliation

Auditor Codex, 2026-12-19. Pinned library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, 0.2.11. [GCP record](runs/wave-core-check.txt) · [5.90 s, exit 0](runs/F-core/check.time) · [Original brief](briefs/F-core.md) · [Probe](probes/F/core_check.py) · [Unmodified output](runs/F-core/check.jsonl) at plans commit `d9b5b7793b2`. Debian 12 x86-64, 8 vCPUs, 31 GiB, Python 3.13.18, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1 and scikit-learn 1.9.1, one native thread. See [F core estimator equations](F-core.md) for first-hand paper displays, derivations and code paths.

## Summary

Of 37 numerical comparisons in the original probe, 35 passed the declared 1e−10 tolerance. Both failures came from my variance comparison. I omitted the library's second adjustment for concentration of the arm weights. The [cluster calculation in F core](F-core.md#point-ate-and-risk-ratio-with-given-weights-and-clusters) gives the **base** linearized variance. This note completes the calculation of the reported variance. All 40 deliberate controls moved beyond tolerance. The survival line `initial ... inside False` is the intended starting condition. The four named point and longitudinal estimates all read `experimental`. The survival engine was called directly and has no support label.

## Point treatment with weights and 90 clusters

| Quantity | Observed | Original expected | Absolute difference |
| --- | ---: | ---: | ---: |
| ATE | .042857142857140 | 3/70 by stratum arithmetic | < 3e−15 |
| RR | 1.096774193548380 | 34/31 by stratum arithmetic | < 8e−15 |
| ATE variance | .022280029476829 | .017002689538108 | .005277339938721 |
| Log RR variance | .106410795243899 | .081205894135680 | .025204901108219 |

The logged point checks compared reported values with weighted averages of targeted predictions and gave zero difference. The separate empirical stratum calculation above uses weights 2/7 and 5/7 with control risks .30 and .50, treatment risks .70 and .40. Removing those weights gives .15 and 1.375. The maximum absolute influence errors were 4.45e−16 or less for ATE and 2.67e−15 or less for log RR. The starting score reached .04099. The final normalized arm scores were 2.35e−15 and 5.12e−16 in magnitude. Dropping a weight changed a row by at least .0064 in every tested component. Reversing the reference changed a row by at least 5.26. Forcing equal cluster shares changed the two base variances by .00018939 and .00091156.

### Why the two variance comparisons failed

Both observed-to-base ratios are approximately **1.31038**. [Arm leverage correction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#arm-leverage-correction), lines 223–285, describes two separate operations. The ordinary clustered influence variance takes a weight-share adjustment for deleting one cluster. Then point TMLE applies an arm leverage multiplier to that variance. The exception for a cluster jackknife refers to an actual refit. This probe used the default linearized calculation.

Let V be the weighted delete-one result in the table, h_i = w_i / g_a(W_i) on arm a and U_ja = sum of h_i² over that arm in cluster j. On this fit the technical reference implies

```text
c_a = (sum_j U_ja)² / sum_j U_ja²
c   = min(c_0, c_1)
m   = 1 + (2 + κ) / max(c, 1.01)
reported variance = m V
```

Both contrasts use both arms. The same m therefore applies to the variance of the ATE and the variance of log RR. Only the standard error takes the square root of m. The treatment varies within at least one cluster, so κ is (z²+1)/2 at the .975 normal quantile, approximately 2.42073. The adjustment is a library convention. The derivation of the base influence curve alone does not establish calibration of this factor.

The implementation first computes the unequal-weight cluster variance in `src/cleverly/inference/cluster.py:245–256` with its centering supplied at `inference/influence.py:753–767,849–870` (remaining code paths relative to `src/cleverly/`). It calls the correction at `estimators/tmle.py:4833,4911–4936`. The per-arm weights and contrast membership come from `estimators/_arm_leverage.py:203–211,228–243`. Lines 295–321 take the minimum of the cluster counts computed in `inference/influence.py:1202–1212`. Lines 130–149 and 399–415 of `estimators/_arm_leverage.py` detect variation and apply the allowance in `_inference_status.py:188–215`. Finally `inference/influence.py:1466–1469,3082–3098` updates the variance with `float(estimate.variance) * factor` and leaves the influence values alone.

### Independent arithmetic

The [separate arithmetic check](probes/F/core_variance.py) reads the two recorded pairs of variances. It uses no estimator or nuisance output to obtain the multiplier. In row order the four (stratum, arm) cells contain 700, 300, 300 and 700 rows. Multiplying every h by 21 gives integers 30, 70, 175 and 75, without changing c. Row i belongs to the largest j with j⁵ 2000⁴ ≤ 90⁵ i⁴. The [arithmetic brief](briefs/F-core-variance.md) keeps the original discrepancies, fixes the comparison tolerance at 1e−10, and tests dropping κ, using row counts and selecting the other arm. No refit or new study is required.

The [GCP transcript](runs/F-core/variance.jsonl) at 66c813a7840 locates mixed assignments in clusters 38, 51 and 63. The two effective cluster counts are 14.24284 and 38.98814. Using the smaller count and the mixed-cluster allowance gives a variance multiplier of 1.31038265604349. The ATE error falls to 3.47e-17 and the log risk ratio error to 5.55e-17. All six controls miss by at least .00288. Both original discrepancies are explained. This verifies arithmetic on one fixed input and gives no calibration verdict.

## Longitudinal fit

On the two-visit, two-fold input with 2,000 rows, the always and never plug-ins agreed with the first regression means at .620233211193 and .308540615255. The largest row discrepancy over both influence functions and all four follower weights was 1.78e−15 or less. The four initial relative scores calculated against the carried responses had magnitudes .00449 to .00816. All four final magnitudes were below 6e−17. Changing the baseline contribution, either residual sign, the retention denominator, prior adherence or terminal censoring gave maximum row changes of .219 or more.

Flipping observed outcomes in each held-out fold left all eight corresponding sets of initial predictions unchanged, across two folds, two regimens and two visits. The opposite fold's predictions moved by maxima of .383 to .883. The check concerns the initial regression recursion under known mechanisms. It cannot exclude leakage in a different learner or intervention. It does not require the pooled targeted updates to remain fixed.

## Tied survival jumps

The internal walk used 240 rows, two arms, two causes and two horizons on four jump times. The independently reconstructed maximum absolute standardized score fell from .323253 to .006830, below .011778. Both walks converged. Compared with a single resident block, three unequal blocks retaining one produced zero difference in plug-ins, scores and influence values after five accepted steps and 20 replayed block steps. Leaving the last block at its initial values would change its influence values by up to .76847. Direct calculations from the initial and final jumps agreed with all eight incidence, influence and score columns within 1.78e−15. Omitting the other cause, using pre-jump survival in the tail or shifting the censoring factor changed at least one row by more than .11 for each mutation at each stage.

## Coverage

These are deterministic checks conditional on fixed records and the fitted regressions or supplied hazards. No Monte Carlo inference is involved. The test covers the survival walk's internal memory path, with no test of the public memory planner or nuisance fitting. The panel tests static terminal means. Held baseline treatment and discrete survival in [F core](F-core.md#longitudinal-tmle-and-discrete-survival) remain code comparisons. No new estimator defect is established.
