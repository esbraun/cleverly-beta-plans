# X200 Stabilize mutual adjustment in exposure ranking

Priority audit row · S3 · [EFA-017, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/9ca15ba0d0e0826ac69bd1fe54384a9a8423e772/external-review/external-follow-up-audit-findings.md#L753) · fix

## Evidence

For arm 1 versus 0, reversing candidates moved the CatBoost estimate from 0.537413 to 0.510951 and the adjusted p-value from 0.0275 to 0.0353. Explicit covariates in a fixed order restored equality. X160-F1 fixed the multiplier order. The learners see different columns first.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`probes/B2/native_uplift.py`](https://github.com/esbraun/cleverly-beta-plans/blob/9ca15ba0d0e0826ac69bd1fe54384a9a8423e772/external-review/external-follow-up-audit/probes/B2/native_uplift.py)
- [`runs/B2/native_uplift.txt`](https://github.com/esbraun/cleverly-beta-plans/blob/9ca15ba0d0e0826ac69bd1fe54384a9a8423e772/external-review/external-follow-up-audit/runs/B2/native_uplift.txt)

## First step

Trace `exposure_ranking.py:1373–1383` through preparation and fitting. Stabilize the appended adjustment order while preserving user-specified covariates and the original statistical adjustment sets.

## Acceptance criteria

- Verify estimates, SEs, intervals, raw and adjusted p-values keyed by candidate and parameter after permutation. Include multi-arm and binary candidates and the fixed-order control.
- Preserve the no-mutual-adjustment option and the X160-F1 draw regression. Check the public ordering promise against both the seed and the entire fit.
