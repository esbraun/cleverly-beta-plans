# X221 Distinguish weighted arm risk from a weighted contrast

Priority audit row · S1 · [EFA-038, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit-findings.md#L565) · fix

## Evidence

The visit-5 fixed-weight evidence checks the contrast. A common error in the two arm risks can cancel in that contrast. The arm-0 risk also reports supported.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-verified.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/D-verified.md)
- [`reviews/D2.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/reviews/D2.md)
- [`runs/evidence/independent.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/runs/evidence/independent.jsonl)
- [`runs/D-3/cases.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/runs/D-3/cases.md)

## First step

Inspect longitudinal/estimator.py lines 5614–5621 and 5927–5941 against weighted_t5 in point_survival_properties.py.

## Acceptance criteria

- Separate weighted levels and differences in the support decision. Require arm-specific evidence before claiming calibration for individual risks.
- Check both weighted arms, the weighted contrast and the unweighted controls. Preserve the contrast disposition and its stated limit. X211 separately addresses the numerical attribution.
