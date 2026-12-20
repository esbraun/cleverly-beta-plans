# X268 Specify the common null for log-contrast tests

Priority audit row · S4 · [EFA-085, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit-findings.md#L3746) · docs

## Evidence

The two constructions agree at a common null of 1. With no null specified the transformed contrast defaults to zero and refuses the test because zero lies outside the log domain. The default refusal and advice are correct.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`C-postfit-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit/C-postfit-results.md)
- [`reviews/C-postfit-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit/reviews/C-postfit-challenge.md)
- [`probes/C/postfit_scalar.py`](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit/probes/C/postfit_scalar.py)
- [`runs/C/postfit-scalar.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit/runs/C/postfit-scalar.jsonl)

## First step

Read technical-reference/inference.md lines 1238–1255 beside test_contrast_conveniences.py lines 614–622 and the user guide example.

## Acceptance criteria

- State the common null and derivative choices needed for the p-value comparison in both the technical reference and the `smooth_contrast` docstring at `src/cleverly/inference/results.py:829–832`. Demonstrate an explicit null of 1 with the same quotient and analytic gradient.
- Check a second valid null and retain the existing refusal and unavailable table entry when the implicit null falls outside the domain.
