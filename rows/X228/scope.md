# X228 Standardize repeated multiplier draws consistently

Priority audit row · S3 · [EFA-045, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/f566821c7347a2c3a6b1b12002b1e45d69ade60c/external-review/external-follow-up-audit-findings.md#L2049) · fix

## Evidence

The critical value falls from 2.28412 to 2.20146 when passing duplicate inputs to median_bands. Removing only the variance adjustment restores equality. The result is experimental and the documented helper is outside the indexed API.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`Band-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/f566821c7347a2c3a6b1b12002b1e45d69ade60c/external-review/external-follow-up-audit/Band-results.md)
- [`reviews/band-repeat.py`](https://github.com/esbraun/cleverly-beta-plans/blob/f566821c7347a2c3a6b1b12002b1e45d69ade60c/external-review/external-follow-up-audit/reviews/band-repeat.py)
- [`runs/R-verify/repeat-band.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/f566821c7347a2c3a6b1b12002b1e45d69ade60c/external-review/external-follow-up-audit/runs/R-verify/repeat-band.jsonl)

## First step

Compare the variance used to standardize multipliers in inference/multiplier.py lines 935–937, 1295–1315 and 1691–1699 with the variance used to form endpoints.

## Acceptance criteria

- Apply each leverage adjustment at the intended step. Test both critical values and final widths under duplication and removal of the adjustment.
- Preserve genuinely different splits, replicate designs and cluster-code guards. Verify that the comparison says nothing about sampling coverage.
