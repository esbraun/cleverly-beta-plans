# X285 Correct the two clustered evidence captions

Priority audit row · S3 · [EFA-102, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/1cf74d377ae03676b728c61bbbae41751b0ffdc0/external-review/external-follow-up-audit-findings.md#L4455) · docs

## Evidence

The G16 and G34.clustered pages call the scored levels five-fold point-treatment TMLE effects. G16 checks an in-sample arm-0 risk. G34 checks a five-fold longitudinal IPSI mean under doubled treatment odds.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-survival-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/1cf74d377ae03676b728c61bbbae41751b0ffdc0/external-review/external-follow-up-audit/D-survival-results.md)
- [`reviews/D-survival-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/1cf74d377ae03676b728c61bbbae41751b0ffdc0/external-review/external-follow-up-audit/reviews/D-survival-challenge.md)
- [`briefs/D-survival-scope.md`](https://github.com/esbraun/cleverly-beta-plans/blob/1cf74d377ae03676b728c61bbbae41751b0ffdc0/external-review/external-follow-up-audit/briefs/D-survival-scope.md)

## First step

Compare tests/studies/evidence/descriptions.py:3206–3209,5559–5568,5622–5628 with the selectors and committed property tables.

## Acceptance criteria

- Identify the method, estimand and fold count in each registry entry and regenerate the two affected descriptions.
- Test the generated captions against their selectors. Include a genuine five-fold point-treatment ATE and the existing G31 override as controls. Keep the recorded measurements unchanged.
