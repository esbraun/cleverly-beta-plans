# X276 Match survival guard evidence to the fitted engine

Priority audit row · S1 · [EFA-093, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit-findings.md#L4161) · fix

## Evidence

With estimated mechanisms, disabling the correction yields ordinary hazard estimates and curves but retains G51.estimated. G51 scores the corrected intervals. Its hazard comparison is for point accuracy. The native visit-five difference has separate evidence.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-arm-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/D-arm-results.md)
- [`reviews/D-guard-review.md`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/reviews/D-guard-review.md)
- [`CD-reproduction.md`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/CD-reproduction.md)
- [`runs/evidence/guard-scope.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/runs/evidence/guard-scope.jsonl)
- [`runs/evidence/guard-review.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/runs/evidence/guard-review.jsonl)

## First step

Trace _support_engine and the guard=() branches in longitudinal/drift.py lines 1663, 1931 and 2001. Coordinate native arm eligibility with X221.

## Acceptance criteria

- Require support evidence for the algorithm actually used. Preserve the corrected engine’s evidence on its measured outputs. For empty guard with estimated mechanisms, check both arm intervals and the difference separately.
- Test the two sample sizes, native hazard and corrected controls, invalid guards and declared mechanisms. Preserve the documented equivalence where it applies. Check labels, limitations and attribution against the selected engine.
