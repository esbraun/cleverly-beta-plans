# X224 Match interventional mediation ratios to the confounder design

Priority audit row · S1 · [EFA-041, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit-findings.md#L608) · fix

## Evidence

Three risk ratios on the no-Z law have the same estimates, standard errors and intervals under natural and interventional mediation. Only the latter says supported. The cited study measured ratios with Z. It measured blocks and differences without Z.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`R-policy-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit/R-policy-results.md)
- [`reviews/R-mediation.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit/reviews/R-mediation.md)
- [`runs/R-policy/medscope.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit/runs/R-policy/medscope.jsonl)
- [`runs/R-policy/medreview.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit/runs/R-policy/medreview.jsonl)

## First step

Check estimators/mediation.py lines 127–134, 584–596 and 1411–1424 against tests/studies/mediation_static.py lines 517–525.

## Acceptance criteria

- Check design, effect and scale on every indexed route. Avoid unqualified support for unmeasured no-Z ratios pending appropriate evidence. Keep evidenced blocks and differences.
- Test all three ratios, the natural comparator, the measured Z case and wrong pairing control. Align result reasons and technical guidance. Preserve point and influence-curve identities.
