# X314 independent review of the provisional probe map

Reviewed [probe-design.md](probe-design.md) at plans `210fcde22383` against cleverly-tmle `613d6582743`. **No blocker or major finding for the source map.** The [hold](row.md) remains. This static review grants no clearance for implementation, study design or launch. No tests, fits or probes ran.

## Checks

- The A to C diff leaves the study readers unchanged. The complete-data stall path in `estimators/targeting.py` can consume the changed objective. The MAR loop records the objective and checks scores for exit. Recovery can still change those scores. Separating A to B from B to C helps locate differences. Direct A to C and the later warning comparison on one solver preserve attribution.
- The named study entry points exist. In `tests/canonical/drtmle_foldwise/properties.csv`, the Benkeser upper endpoint is 0.00209191 against 0.00473662. The locality displacement is 0.26638029 against the 0.10 threshold in `drtmle_foldwise_properties.LEAK`. The two locality rows share a draw. The multi-arm batch uses a separate reader.
- In `drtmle_mar/properties.csv` the closed upper endpoint is 2.32297e-7 against 0.01 times 0.00334551. The calibration SE-ratio interval is [0.962277, 1.033425]. In `stratified_drtmle_foldwise/performance-tests.csv` the small-stratum coverage lower endpoint is 0.929399 against 0.90. The SE-ratio upper endpoint 0.937259 remains below one despite the passing reading, as distinguished in `tests/unit/test_drtmle_foldwise_fix6_results.py`.
- `drtmle_foldwise_n1500.pooled_displacement` defaults to committed pooled rows. Passing each revision's matched rows explicitly is necessary. The same results test checks both primary and property gates for RM18 and D12.
- The [rerun rule](../../guide/studies.md#when-a-study-reruns) and library benchmarking guide support the proposed distinction between a changed fit and a failed projection. The aggregate ceiling, treatment of inconclusive cases and separate full-budget projection are consistent with that distinction.

## Details for a later design

If selected, pair `clustered_unequal_properties._draw_pair` with `_pair_rows`, which calls `_informative_fit` for the DR-TMLE pair and derives the iid control. In `mar_drtmle_properties.summarize_properties` the initial lower endpoint must independently reach 0.001. Positive corrected MAR inference also requires coverage and SE sanity. Preserve these clauses explicitly when freezing the readers.

A separate design still needs to specify the selected groups, loss accounting and projection for each nonlinear reading. Keeping the full requested count in the key must never count unattempted suffix draws as failures. Review those choices before any dispatch.
