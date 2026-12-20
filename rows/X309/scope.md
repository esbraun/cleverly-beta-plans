# X309 Explain the BRR fold cap

Priority audit row · S3 · [EFA-126, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/023255edcaa11f8acd65132bd2d1354fea97a3d9/external-review/external-follow-up-audit-findings.md#L5868) · fix

## Evidence

The paired-PSU BRR design permits only two outer folds. Foldwise DR correctly refuses, but the error recommends more observations at a rare level. More observations within the same units cannot supply a third fold. A different paired design reached a pooled plan only.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.

- [reviews/A-BRR-adjudication.md](https://github.com/esbraun/cleverly-beta-plans/blob/023255edcaa11f8acd65132bd2d1354fea97a3d9/external-review/external-follow-up-audit/reviews/A-BRR-adjudication.md)
- [A-availability-supplement-results.md](https://github.com/esbraun/cleverly-beta-plans/blob/023255edcaa11f8acd65132bd2d1354fea97a3d9/external-review/external-follow-up-audit/A-availability-supplement-results.md)
- [runs/A-availability-resume/map-source.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/023255edcaa11f8acd65132bd2d1354fea97a3d9/external-review/external-follow-up-audit/runs/A-availability-resume/map-source.jsonl)
- [runs/A-availability-supplement/wheel.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/023255edcaa11f8acd65132bd2d1354fea97a3d9/external-review/external-follow-up-audit/runs/A-availability-supplement/wheel.jsonl)

## First step

Trace the foldwise refusal through estimators/_strata.py:421–438 and the generic remedy in learners/crossfit.py. X278 covers the separate method catalog.

## Acceptance criteria

- Explain the structural two-fold limitation. Omit rare-level collection advice when only two folds can be realized. Retain it where genuine arm sparsity can be remedied. Preserve the refusal and the warning against selecting seeds. Explain how pooled reduction changes the training relationship.
- Test the paired design, additional rows in the same PSUs, a feasible three-fold design and genuine rare-arm failures independently. Verify error text and structured guidance. Keep valid pooled alternatives distinct from inference guarantees.
