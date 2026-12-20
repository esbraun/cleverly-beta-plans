# X294 Match dose memory advice to the failing phase

Priority audit row · S3 · [EFA-111, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/ac1e7a9098077d2637ef1cb5c579b0aea9de6885/external-review/external-follow-up-audit-findings.md#L4927) · fix

## Evidence

At 100,000 rows the binned density alone needs a predicted 40.41 GiB, exceeding an explicit 12.11 GiB. Dropping pairs or quadrature nodes only affects a later calculation. Both suggestions appear in the refusal. The 17-bin control reaches learner entry. The evidence concerns the message, with no full-fit guarantee.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/R-res-density-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/ac1e7a9098077d2637ef1cb5c579b0aea9de6885/external-review/external-follow-up-audit/reviews/R-res-density-challenge.md)
- [`reviews/R-res-early-dosecheck.md`](https://github.com/esbraun/cleverly-beta-plans/blob/ac1e7a9098077d2637ef1cb5c579b0aea9de6885/external-review/external-follow-up-audit/reviews/R-res-early-dosecheck.md)
- [`runs/R-res-early/curvememgate.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/ac1e7a9098077d2637ef1cb5c579b0aea9de6885/external-review/external-follow-up-audit/runs/R-res-early/curvememgate.jsonl)
- [`runs/R-res-early/curve17memgate.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/ac1e7a9098077d2637ef1cb5c579b0aea9de6885/external-review/external-follow-up-audit/runs/R-res-early/curve17memgate.jsonl)

## First step

Trace estimators/dose_response.py:1847–1893 through the direct fit and the study preview. Hold folds, budget, classifier and density bins fixed while varying pair count and nodes_per_piece.

## Acceptance criteria

- Identify every phase that exceeds the budget. Offer remedies that address that phase, preserving the workspace warning and the distinction between an explicit budget and available RAM. Explain the modeling consequence of changing density bins.
- Exercise density-only, node-only, simultaneous and passing cases in both entry points with fixed and automatic budgets. Verify the failing term and the message, pre-learner stop, and unchanged fit accounting for admitted controls.
