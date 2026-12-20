# X302 Explain missing Riesz arm counts

Priority audit row · S3 · [EFA-119, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/f90d060db027464970a986ca9edc2da1ee8de954/external-review/external-follow-up-audit-findings.md#L5393) · fix

## Evidence

The direct risk ratio was experimental. Its reason describes a measured shortfall, even though no propensity count was available. The appended unavailability note follows from source. No change in variance or incorrect support label is established.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.

- [reviews/R-unknown-arm-reason.md](https://github.com/esbraun/cleverly-beta-plans/blob/f90d060db027464970a986ca9edc2da1ee8de954/external-review/external-follow-up-audit/reviews/R-unknown-arm-reason.md)
- [R-recovered-effects-results.md](https://github.com/esbraun/cleverly-beta-plans/blob/f90d060db027464970a986ca9edc2da1ee8de954/external-review/external-follow-up-audit/R-recovered-effects-results.md)
- [runs/R-recovered/point.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/f90d060db027464970a986ca9edc2da1ee8de954/external-review/external-follow-up-audit/runs/R-recovered/point.jsonl)

## First step

Trace estimators/_arm_leverage.py:288–398 to _inference_status.py:1635–1673 and _support.py:3486–3494. EFA-007 addresses separate guide claims.

## Acceptance criteria

- Explain unavailable counts without claiming measured sparsity or an applied adjustment. Preserve other option mismatches and the conservative status.
- Check direct ATE and RR against measured below-floor, boundary and above-floor cases. Verify rendered and exported reasons, labels and unchanged variance.
