# X274 Check arm evidence for fold-targeted CV-TMLE

Priority audit row · S1 · [EFA-091, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit-findings.md#L4073) · fix

## Evidence

T04 grants both individual means the support of a study that evaluates only their difference. The nonlinear ratio request is explicitly refused. The separate T03 citation issue has its own remedy.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-arm-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/D-arm-results.md)
- [`CD-reproduction.md`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/CD-reproduction.md)
- [`runs/evidence/arm-scope.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/runs/evidence/arm-scope.jsonl)
- [`reviews/D-few-review.md`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/reviews/D-few-review.md)
- [`runs/evidence/few-review.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/runs/evidence/few-review.jsonl)

## First step

Inspect the target in tests/studies/fold_targeted_cvtmle.py and trace T04 on two-fold targeting and evaluation. Compare single requests, jointly requested levels and the joint fit with ATE.

## Acceptance criteria

- Separate T04 arm and contrast eligibility under the measured targeting scheme. Keep eligible ATE support and require matching interval evidence for any supported arm.
- Exercise both arm spellings, separate and joint requests and the named RR refusal. Check that the pooled control keeps its own evidence. Verify numerics, labels and documentation.
