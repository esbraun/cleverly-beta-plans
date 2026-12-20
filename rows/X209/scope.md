# X209 Correct unused calibration claims on four survival pages

Priority audit row · S3 · [EFA-026, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/6095ab54f62b6495d5ed5f57d0209c906aa49a5c/external-review/external-follow-up-audit-findings.md#L1225) · docs

## Evidence

Four pages describe calibration bands as unused even though the verdict checks them. The ordinary weighted row fails solely on the upper standard-error ratio endpoint. Its separate statistical issue already has an owner.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`F-continuation.md`](https://github.com/esbraun/cleverly-beta-plans/blob/6095ab54f62b6495d5ed5f57d0209c906aa49a5c/external-review/external-follow-up-audit/F-continuation.md)
- [`reviews/F-evidence.md`](https://github.com/esbraun/cleverly-beta-plans/blob/6095ab54f62b6495d5ed5f57d0209c906aa49a5c/external-review/external-follow-up-audit/reviews/F-evidence.md)

## First step

Trace the preserved source text in tests/studies/evidence/document.py and derive threshold use from each actual declared rule.

## Acceptance criteria

- Correct ordinary, cross-fitted, policy and hazard pages. Check all four endpoints on each, including a genuine unused-rule negative control.
- Preserve the 1.076249 versus 1.07 failure and its owner. Verify regenerated prose agrees with the verdict path and does not revert after refresh.
