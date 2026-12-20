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

At 25 covariates and 500 rows the first sample gave 4,704/5,000. The prespecified [fresh sample](https://github.com/esbraun/cleverly-beta-plans/blob/1f533b338d2362c178fbc279e51e5350539390d2/external-review/external-follow-up-audit/runs/E-plus-confirm/read.jsonl) gave 18,798/20,000 supported intervals covering the target (93.99%, MCSE 0.168 percentage points, exact 99% interval 93.54%–94.41%). The [independent review](https://github.com/esbraun/cleverly-beta-plans/blob/1f533b338d2362c178fbc279e51e5350539390d2/external-review/external-follow-up-audit/reviews/E-plus-confirm-challenge.md) and [no-fit recount](https://github.com/esbraun/cleverly-beta-plans/blob/1f533b338d2362c178fbc279e51e5350539390d2/external-review/external-follow-up-audit/runs/E-plus-confirm/recount.jsonl) confirmed the coverage decision. Keep stages separate. Only stage one determined the bias verdict. Stage two reported bias descriptively. See the [updated finding](https://github.com/esbraun/cleverly-beta-plans/blob/1f533b338d2362c178fbc279e51e5350539390d2/external-review/external-follow-up-audit-findings.md#L784).

## First step

Read src/cleverly/_support.py lines 1317–1415 and 1696–1711, the T01.continuous key and the summary learner classification together. Compare the paired cells and assess effective model complexity and training residuals. Treat the 25-variable shortfall as a separate confirmation under the same eligibility rule. Preserve its smaller magnitude and avoid a universal cutoff.

## Acceptance criteria

- Provide a defensible support and inference rule for the in-sample continuous ATE, including learner complexity relative to available data. Avoid deriving a universal cutoff from one spectrum.
- Check label, reason, limits, exported rows and both summaries together. Preserve useful warnings and give guidance available on the unbounded route.
- Validate supported intervals, signed bias and eligibility on independent designs with simple low-dimensional controls, the width and penalty contrasts and a sample-size ladder. Preserve direct alarms and original seeds as separate regression evidence.
