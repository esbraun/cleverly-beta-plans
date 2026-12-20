# R-122 · Independent challenge of the parallel worker equation

**Retain as new, S3 confirmed, scale documentation.** The displayed equation understates the model’s fold-worker term for families and fold counts with a positive fixed allowance. This is an inaccurate quantitative account of the guard under §9. The code includes the allowance. No failed admission, observed memory error or statistical error follows.

## Could the table supply the missing term?

The [technical reference, What the prediction counts](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L4031-L4056) gives an equality. Its worker row ends after the parent and worker draw multiples, 240 MiB per started worker and 64 MiB for helpers. The [later table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L4154-L4183) explicitly describes a fixed term c and its interpolation. That helps a reader detect the omission, but leaves no place in the equality to insert it or determine its multiplicity. The draw intercept is already in the draw, and the process baselines have their own stated values.

[share](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/_memory_guard.py#L1480-L1513) returns c in bytes. [predict](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/_memory_guard.py#L2075-L2113) adds “+ c + started” **once** for multiple jobs and multiple folds, before comparison with replicate work and before the 1.35 margin. Add c(F) there in the displayed worker row, converting the table’s MiB to bytes. Leave the bootstrap row alone.

## Numerical check and limits

At plans 6350b9854a0 the [15 GB](../runs/R-res-early/g15j4small.jsonl) and [30 GB](../runs/R-res-early/g30j4small.jsonl) preview notes both report 2,965,049,359 bytes for 10,000 units, ten folds and four jobs. The [archived route](https://github.com/esbraun/cleverly-beta-plans/blob/91ae30153a9cf41ca9b97fb9d60c9f5478e7baa7/rows/X157/probes/ipsi_route.py) requests ordinary IPSI without bootstrap or replicate refits. The notes flag extrapolation for width and censoring. That limits calibration claims but does not change the equation used.

The [IPSI tuple](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/_memory_guard.py#L649-L675) gives w = 0.7, m = 1 and c = 475,004,928 bytes (453 MiB). Both expressions include 2.8 draws and 1,024 MiB of process overhead. Removing only c lowers the pre-rounding total by 1.35 × 453 = **611.55 MiB** (641,256,652.8 bytes), leaving about 2.324 billion bytes. This isolates the omitted term with all other coefficients held fixed. The rounded published draw coefficients need not reproduce an exact byte total. Neither total measures RSS.

The affected families include ipsi, sdr and sdr_continuous_tablefree where c is positive. Serial, single-fold and zero-c cases are unaffected. A larger bootstrap or replicate term can hide some or all of the discrepancy in the whole call, as can a dominant joint phase. Check a positive-c example against the rendered equation and a zero-c control.

[X157-F7](../../library-audit-2026-12-06/findings/X157-F7.md) challenged an older overprediction and refusal at 100,000 units. Its recalibration introduced the fixed component now missing from the equation. These smaller receipts do not settle that historical comparison. Review by source and deposited records only.
