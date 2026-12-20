# External follow-up audit findings

- Auditor: Codex, Astra 6.3 high
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: 0.2.11 in A. All other probes used the pinned 0.2.11 source.
- Machine: Windows 11 build 26300, 10 cores / 16 logical processors, 31.7 GiB RAM. Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, scikit-learn 1.10.0, CatBoost 1.2.10, LightGBM 4.7.0, PyArrow 26.0.1, polars 2.2.0, matplotlib 3.11.2. Native BLAS, MKL and OpenMP threads set to 1.
- Time spent: shared session, see consolidated report; workstreams run: F

## Summary

Independent algebra supports the point implementation in the checked two-stratum example. The evidence tables support narrower conclusions about the estimator than a universal assurance.

**Independent point check**

Run `python -B external-review/external-follow-up-audit/probes/F/point.py`. See the [observed output](runs/F/point.txt). The two strata are equally frequent. The observed proportions of treatment are 0.3 and 0.7, and the risks under control and treatment are (0.2, 0.5) and (0.4, 0.6). The ATE is 0.25. Apply [Kennedy, Example 2, final displayed influence function on page 15](https://arxiv.org/pdf/2203.06469#page=15) once per arm and subtract. For treated indicator A, propensity g and risk Q, this gives

`A(Y-Q1)/g − (1-A)(Y-Q0)/(1-g) + Q1-Q0 − 0.25`.

Both arm residuals are nonzero on their respective outcomes, and the last centered term takes both signs. The point fit gave 0.2500000000000001, mean influence 3.38e−17, maximum absolute row discrepancy 7.38e−8 or less. Reversing the control contribution gave maximum error 4.0 and dropping the centered term gave 0.05. In a second check, a unique continuous covariate allowed the logistic learner to count intersections between each training and prediction sample. None of the eight prediction calls with two folds intersected training. All four in-sample calls had 2,000 rows in common. This is one ordinary point route.

**Nine studies**

Run `python -B external-review/external-follow-up-audit/probes/F/evidence.py ../efa-src` from the plans checkout (substitute the pinned library path). Source paths in this paragraph are relative to `tests/studies/`. The draws in `canonical_tmle.py:162-194` use arm-specific means integrated over covariates. The stacked route compares by name in `canonical_cvtmle.py:285`. In `canonical_ltmle.py:238-239,314` the truth comes from the same panel generator, while `canonical_ltmle_survival.py:223-241` computes the risk contrast from separate static and dynamic integrations. `canonical_ltmle_competing.py:258-266` samples finite support and reads its target lookup. `canonical_clustered_tmle.py:39,123-124` restricts the sampler's truths to the two means and ATE. `canonical_weighted_tmle.py:141` sends the population law to `weighted_point_common.py:50-76`, which avoids comparing the weighted estimate to its selected-sample marginal. `canonical_point_survival.py:134,377` enumerates by scenario. `canonical_drtmle.py:244-257` uses the difference of two integrations over the uniform covariate.

Recomputed signed ATE, risk ratio, odds ratio and regimen difference identities wherever the summary reports both operands. All 33 nonzero identities agreed within 1e−9 and rejected deliberate sign reversal. This checks internal consistency and direction. It cannot exclude common errors in both operands. The last four columns summarize the committed property cells. The two control tests overlap. They illustrate detectability, without establishing every control works or every rule passes. The last column divides reported bias margins by absolute truth in positive cells with nonzero truth, including failed cells.

| study | identities | control rows | discriminate bias | upper coverage bound below .90 | largest margin / effect |
| --- | ---: | ---: | ---: | ---: | ---: |
| canonical-tmle | 4 | 1 | 1 | 1 | 3.3% |
| canonical-cvtmle | 4 | 2 | 2 | 2 | 3.7% |
| canonical-ltmle | 2 | 11 | 5 | 7 | 20.5% |
| canonical-ltmle-survival | 3 | 18 | 9 | 13 | 48.6% |
| canonical-ltmle-competing | 6 | 12 | 8 | 11 | 6.5% |
| clustered-tmle | 1 | 1 | 0 | 1 | 7.8% |
| weighted-tmle | 3 | 5 | 3 | 5 | 4.6% |
| point-treatment-survival | 7 | 18 | 2 | 17 | 10.4% |
| canonical-drtmle | 3 | 6 | 4 | 4 | 19.0% |

The longitudinal survival double-robustness cell `static_t2__both_correct` has truth −0.0234375 and a margin of 0.0113964. Passing the standardized bias criterion alone would allow substantial error relative to that small effect. This is a caveat to interpretation, not an observed error of that size. The DR-TMLE maximum is from a cell which explicitly reports false. No failing gate is being reclassified here.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |


## Confidence scorecard

| family or tool | high-stakes ready? (yes / with stated caveats / no) | validity | seams | scale envelope reached? | decisive findings |
| --- | --- | --- | --- | --- | --- |
| Ordinary point ATE | with stated caveats | exact binary check, rare costs fail | see D and E | see H1 | D-001, E-001 |

## Findings

No additional defect established in this slice.

## Scale-envelope table

No independent timing conclusion. See H1 and H2.

## Support-label scope table

See [workstream D](D.md).

## Journey reports

See B1 through B6.

## Regression of earlier fixes

See [workstream R](R.md).

## Coverage

| workstream | covered in depth | skimmed | not covered (and why) |
| --- | --- | --- | --- |
| F | Point EIF, two-fold learner separation and controls | Nine truth paths, signed identities, margins, committed controls | Independent full integration of all nine laws, every gate mutation, all recently changed paths. Registered runs excluded. |

## Areas that look sound

See the independent point and sign controls above.

## Open questions

None specific to this slice.
