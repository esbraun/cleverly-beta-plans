# X275 Identify the arm-mean evidence for few clusters

Priority audit row · S3 · [EFA-092, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit-findings.md#L4110) · fix

## Evidence

The named study measures the ATE. Two separate studies measured both arms and inform the count floors. The risk here is an incomplete evidence trail, with direct secondary measurements available.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-arm-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/D-arm-results.md)
- [`CD-reproduction.md`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/CD-reproduction.md)
- [`runs/evidence/arm-scope.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/runs/evidence/arm-scope.jsonl)
- [`reviews/D-few-review.md`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/reviews/D-few-review.md)
- [`runs/evidence/few-review.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/runs/evidence/few-review.jsonl)

## First step

Start with _support_rows.py lines 483–505 and 8831–8849. Trace how the estimated-treatment arm cells at 30 clusters enter the reporting decision.

## Acceptance criteria

- Identify the relevant level-specific measurements, their settings and the role of the floor evidence alongside the primary ATE study. Preserve the distinction between an auxiliary study and a support row.
- Test in-sample, stacked and fold-evaluated means above and below their effective-count and cluster limits. Verify the public explanation without upgrading ineligible arms or regrading studies.
