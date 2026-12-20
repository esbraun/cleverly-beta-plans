# F public memory comparisons and discrete survival adjudication

**No new library finding.** The [original probe](probes/F/public_memory.py) exited 1, with [results](runs/F-public-memory/check.jsonl) of true, true, false at plans commit a3c43851228. The discrete failure came from the probe's unmasked comparison of future predictions. All three pairs agreed on the public results measured. Only continuous survival demonstrated a change in block retention. The [node diagnostic](probes/F/node_check.py) preserved at [15ad2be0fee](runs/F-node/check.jsonl) reproduced all four discrepancies on the default discrete fit and located every one on a nonfollower with zero weight.

## What the budgets changed

The [memory brief](briefs/F-public-memory.md) specified 1,200 fixed records, seed 6431, two folds and absolute tolerance 1e−10. Each estimator refused one byte with its own memory error, then admitted both its default and its predicted minimum. Fold assignments agreed row by row. All 26 parameters used influence-curve inference. Neither admitted call in any pair emitted a captured fit warning.

| Public estimator | Explicit bytes | Fold sizes | Parameters and support | Observed path |
| --- | ---: | --- | --- | --- |
| ContinuousSurvivalTMLE | 209,033,296 | 601 / 599 | 16 experimental | Seven blocks in both fits. Retained seven by default and one at the limit. Replayed block steps rose from 0 to 60. |
| TMLE | 505,441 | 600 / 600 | 4 supported | Admission guard. Initial and final scores differed and the solve converged in one iteration. |
| LTMLE, discrete survival | 2,146,005 | 600 / 600 | 6 experimental | Admission guard. The refusal labels the byte prediction an extrapolation. |

Every logged maximum absolute difference across budgets was zero for estimates, variances, standard errors, interval endpoints, p-values, influence curves and the selected scores. Parameter order, inference statuses and support labels agreed. The continuous walk observer forwarded the original arguments and return value at src/cleverly/survival/engine.py:2341. Both walks converged with four accepted steps and nine halvings. The largest of eight standardized scores was 0.000933 against 0.001. The discrete comparison also matched initial and targeted predictions, clever covariates and normalized scores before and after targeting at all 12 nodes.

The comparison detected a .01 change to the last entry of each numeric object, an altered status, an appended warning and a rotated fold vector in all three families. These mutations test the comparison logic. They do not establish how an actual warning-producing fit behaves. The discrete flag **paths=false** combines the independent equation check with path validation. Its numeric, statuses, folds and warnings comparisons all passed.

## Why the original response comparison failed

The [localization brief](briefs/F-node.md) retained the original tolerance and specified one additional default fit. For baseline arm a and visit t, the score uses rows assigned to a and event-free entering t. Their weight is the reciprocal of the **single** baseline arm probability. With no early censoring the next risk set requires assignment to a and survival past t. At visit one everyone has a baseline history, including people who do not follow a. Those nonfollowers still have zero score weight.

The original comparison included everyone event-free entering t and used the next targeted value directly. In the pinned implementation, the next prediction carried backward is 0.5 outside the next risk set and zero at the terminal boundary. Each response adds the indicator of the target cause by t to this continuation multiplied by the indicator of **no event of any cause** by t. The filler is an implementation convention for unused histories. It has no causal interpretation. See src/cleverly/longitudinal/data.py:4921–4950 and src/cleverly/longitudinal/sequential.py:257,1871–1882,3617–3635,5038–5053,5263–5269,6491–6547.

| Arm and cause | Original maximum response error, both budgets | Default mismatches at visits 1 / 2 / 3 | Mismatches on followers |
| --- | ---: | --- | ---: |
| Control, first | .00606082 | 345 / 220 / 0 | 0 |
| Control, other | .00382015 | 345 / 220 / 0 | 0 |
| Treated, first | .00327155 | 352 / 193 / 0 | 0 |
| Treated, other | .00740604 | 352 / 193 / 0 | 0 |

These are row-by-visit counts. The [18 diagnostic records](runs/F-node/check.jsonl) give zero distance to each archived error vector. All 12 node records show zero follower error, zero full response error after applying the carry rule and true for zero weight on mismatches. Both masks reconstructed from assignments and event times agreed everywhere. Each arm-by-cause plug-in mean, clever weight and row influence curve agreed exactly. The curve used the centered first prediction plus the sum of weighted node residuals. The earlier unmasked calculation also recovered those curves because the differing responses vanish under the weights.

Both substantive controls separated for **each** cause in **each** arm. Charging the baseline propensity again at later visits changed a weight by up to 32.2992 in control and 30.8433 in treatment. Allowing continuation after a competing event changed a follower response by up to .5 in all four fits. The latter control uses the off-risk filler to expose omission of the all-cause mask. Separately, adding .01 to a follower response moved a weighted residual by up to .02525 in control and .02043 in treatment. These controls check reconstructed terms conditional on fitted predictions.

## Remaining limits and disposition

The diagnostic localized only the default fit. The original constrained run preserved identical maxima, predictions, weights, scores and curves, but did not archive rowwise pseudo-outcomes or masks for a second localization. Exact identity of unused entries across budgets remains unverified. A discrepancy on an active follower, incorrect risk mask or denominator, or reproducible budget-dependent change in reported estimates, inference or support would warrant investigation as a library finding. None appears here. Retain the original failed status and the separate explanation.

The evidence covers these public estimator calls with simultaneous bands off. It does not verify study-layer forwarding, other memory paths, calibration, guard accuracy or a hard RSS ceiling. The [original process](runs/F-public-memory/check.time) took 10.18 s and peaked at 494,772 KiB across all calls, exit 1. The [diagnostic](runs/F-node/check.time) took 5.28 s and peaked at 271,520 KiB, exit 0. Neither peak isolates an individual fit.

[Memory environment](runs/wave-f-memory.txt) and [node environment](runs/wave-f-node.txt) both record library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e, cleverly 0.2.11, Debian 12 x86-64, 8 vCPUs, 31 GiB, one native thread, Python 3.13.18, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1 and scikit-learn 1.9.1. This adjudication used the archived logs and pinned source only.
