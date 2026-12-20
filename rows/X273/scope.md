# X273 Match derivative C-TMLE support to each target

Priority audit row · S1 · [EFA-090, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit-findings.md#L4016) · fix

## Evidence

C10 uses binary ATEs and one prespecified multi-arm difference. The returned labels credit the same measurements for absolute risks across five designs and for direct multi-arm risk and odds ratios. F44 disqualifies different arms on the two examples.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-arm-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/D-arm-results.md)
- [`CD-reproduction.md`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/CD-reproduction.md)
- [`runs/evidence/arm-scope.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/runs/evidence/arm-scope.jsonl)
- [`reviews/D-derivative-review.md`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/reviews/D-derivative-review.md)
- [`runs/D-derivative-review/recheck.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/runs/D-derivative-review/recheck.jsonl)

## First step

Compare the public C10 kinds in _support_rows.py with the named estimand in tests/studies/ctmle_derivative_properties.py. Keep constructor requests distinct from X271’s post-fit transformations.

## Acceptance criteria

- Match the support claim to a measured target and inference method. Require evidence before supporting arm means and direct RR and OR. Check both contrast arms with a reference of zero and preserve the distinct F44 gate.
- Retain the measured ATEs where eligible. Test ordinary, stacked, missing-outcome, multi-arm and clustered paths and both public and lower-level calls. Verify summary and frame labels and any propagated support.
