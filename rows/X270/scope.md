# X270 Export longitudinal simultaneous limits

Priority audit row · S3 · [EFA-087, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit-findings.md#L3817) · fix

## Evidence

The always plan has individual limits [0.572349, 0.706380] and simultaneous limits [0.556340, 0.719702]. The summary and band retain the latter but the frame omits both joint columns.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`C-postfit-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit/C-postfit-results.md)
- [`reviews/C-postfit-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit/reviews/C-postfit-challenge.md)
- [`probes/C/postfit_scalar.py`](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit/probes/C/postfit_scalar.py)
- [`runs/C/postfit-scalar.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit/runs/C/postfit-scalar.jsonl)

## First step

Compare longitudinal/estimator.py lines 4041–4080 and estimators/base.py lines 1497–1533 on the two-visit example.

## Acceptance criteria

- Keep individual and simultaneous bounds separate and key the latter by estimand. Distinguish experimental band support from row support.
- Test ordered, reordered, absent and partially eligible families and the restored result. Check both numerical columns against the band and preserve pointwise values. Document the export contract.
