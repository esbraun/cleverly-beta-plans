# X237 Protect in-sample ATE inference with many covariates

Priority audit row · S1 · [EFA-054, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/a47660fd6e62b20189223073414177dce0fcf9cc/external-review/external-follow-up-audit-findings.md#L750) · fix

## Evidence

All 5,000 intervals were issued and supported. Only 3,719 covered on the light-tailed randomized law. The root mean square reported SE was .5752 times empirical SD. Other direct alarms include 125 predictors and a larger sample. Printed summaries warn, while the estimates table lacks that warning. The suggested cross-fitting route requires known outcome bounds. X185 (EFA-001) concerns rare costs. This row concerns width and in-sample learner flexibility.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`E-stress-plus.md`](https://github.com/esbraun/cleverly-beta-plans/blob/a47660fd6e62b20189223073414177dce0fcf9cc/external-review/external-follow-up-audit/E-stress-plus.md)
- [`E-stress-plus-main-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/a47660fd6e62b20189223073414177dce0fcf9cc/external-review/external-follow-up-audit/E-stress-plus-main-results.md)
- [`reviews/E-plus-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/a47660fd6e62b20189223073414177dce0fcf9cc/external-review/external-follow-up-audit/reviews/E-plus-challenge.md)
- [`briefs/E-stress-plus-main.md`](https://github.com/esbraun/cleverly-beta-plans/blob/a47660fd6e62b20189223073414177dce0fcf9cc/external-review/external-follow-up-audit/briefs/E-stress-plus-main.md)
- [`runs/E-plus-main/read.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/a47660fd6e62b20189223073414177dce0fcf9cc/external-review/external-follow-up-audit/runs/E-plus-main/read.jsonl)
- [`runs/E-plus-main/recount.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/a47660fd6e62b20189223073414177dce0fcf9cc/external-review/external-follow-up-audit/runs/E-plus-main/recount.jsonl)
- [`runs/E-plus-display/display.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/a47660fd6e62b20189223073414177dce0fcf9cc/external-review/external-follow-up-audit/runs/E-plus-display/display.jsonl)

## First step

Read src/cleverly/_support.py lines 1317–1415 and 1696–1711, the T01.continuous key and the summary learner classification together. Compare the paired cells and assess effective model complexity and training residuals. The separate w25 confirmation may inform that comparison only.

## Acceptance criteria

- Provide a defensible support and inference rule for the in-sample continuous ATE, including learner complexity relative to available data. Avoid deriving a universal cutoff from one spectrum.
- Check label, reason, limits, exported rows and both summaries together. Preserve useful warnings and give guidance available on the unbounded route.
- Validate supported intervals, signed bias and eligibility on independent designs with simple low-dimensional controls, the width and penalty contrasts and a sample-size ladder. Preserve direct alarms and original seeds as separate regression evidence.
