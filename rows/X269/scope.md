# X269 Describe the target of transformed trial intervals

Priority audit row · S3 · [EFA-086, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit-findings.md#L3779) · fix

## Evidence

Both pooled and CV trial contrasts correctly double the estimate and interval. The derived support reason and forest note still attribute that interval to the original projection and conditionally the original effect.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`C-postfit-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit/C-postfit-results.md)
- [`reviews/C-postfit-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit/reviews/C-postfit-challenge.md)
- [`probes/C/postfit_scalar.py`](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit/probes/C/postfit_scalar.py)
- [`runs/C/postfit-scalar.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit/runs/C/postfit-scalar.jsonl)

## First step

Compare estimators/atmle_result.py lines 491–532 and 826–842 with the support record carried through inference/results.py and _support.py.

## Acceptance criteria

- Describe the function of the projection, including the same transformation in any approximation claim. Retain the experimental label, working-model status and caution.
- Check identity, doubling and sign reversal for both forms. Verify table and plot notes including an explicit alias. Preserve numerical scaling, influence and variance.
