# X301 Verify Riesz sieve growth

Priority audit row · S3 · [EFA-118, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/f90d060db027464970a986ca9edc2da1ee8de954/external-review/external-follow-up-audit-findings.md#L5345) · fix

## Evidence

A callable returning three up to 1,023 and four thereafter and an equivalent mapping pass different gates for interval display. The callable passes the two-size check despite its fixed upper bound. This is an exact source derivation. No capped fit or coverage failure is claimed.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.

- [reviews/R-sieve-growth-challenge.md](https://github.com/esbraun/cleverly-beta-plans/blob/f90d060db027464970a986ca9edc2da1ee8de954/external-review/external-follow-up-audit/reviews/R-sieve-growth-challenge.md)
- [R-recovered-effects-results.md](https://github.com/esbraun/cleverly-beta-plans/blob/f90d060db027464970a986ca9edc2da1ee8de954/external-review/external-follow-up-audit/R-recovered-effects-results.md)
- [runs/R-recovered/point.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/f90d060db027464970a986ca9edc2da1ee8de954/external-review/external-follow-up-audit/runs/R-recovered/point.jsonl)
- [runs/R-recovered/keys.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/f90d060db027464970a986ca9edc2da1ee8de954/external-review/external-follow-up-audit/runs/R-recovered/keys.jsonl)

## First step

Trace riesz/dictionary.py:201–251 and the fixed-span withholding rule. Separate dictionary density from the study support key.

## Acceptance criteria

- Avoid inferring unbounded growth from two evaluations. Document callable assumptions, effective basis caps and the rule for unverified schedules.
- Compare equivalent bounded declarations, slow growth, defaults and fixed tensors. Check dictionary kind, available intervals, diagnostic spreads and experimental labels in point and regimen fits.
