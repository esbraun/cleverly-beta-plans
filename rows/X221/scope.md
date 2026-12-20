# X221 Distinguish weighted arm risk from a weighted contrast

Priority audit row · S1 · [EFA-038, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit-findings.md#L565) · fix

## Evidence

The visit-5 fixed-weight evidence checks the contrast. A common error in the two arm risks can cancel in that contrast. The arm-0 risk also reports supported.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-verified.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/D-verified.md)
- [`reviews/D2.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/reviews/D2.md)
- [`runs/evidence/independent.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/runs/evidence/independent.jsonl)
- [`runs/D-3/cases.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/runs/D-3/cases.md)

- [D-new-targets-results.md](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit/D-new-targets-results.md)
- [reviews/D-new-targets-challenge.md](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit/reviews/D-new-targets-challenge.md)
- [probes/D/new_targets.py](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit/probes/D/new_targets.py)
- [runs/evidence/new-targets.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit/runs/evidence/new-targets.jsonl)
- [runs/review-D-new-targets/targets.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit/runs/review-D-new-targets/targets.jsonl)

The same support assignment reaches both G31.weighted and G31.weighted_per_horizon. Each method passed its own weighted visit-5 contrast. All ten levels and four earlier contrasts per method also received support. The [updated finding](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit-findings.md#L622) confirms these labels only. The G15 shortfall belongs to G15.

The [unweighted G32 extension](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit-findings.md#L678) reaches the same support assignment on cross-fitted per-horizon hazard LTMLE. Both [the original](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/runs/evidence/guard-scope.jsonl) and [independent example](https://github.com/esbraun/cleverly-beta-plans/blob/cc021842e8fb8061ee0b12133942bae51a49f9fe/external-review/external-follow-up-audit/runs/evidence/guard-review.jsonl) show supported arm risks. The iterative visit-five difference has its own calibration. The one-step arm measurements concern a different targeting method. X276 handles the independent empty-guard attribution issue.

[Four more rows](https://github.com/esbraun/cleverly-beta-plans/blob/1cf74d377ae03676b728c61bbbae41751b0ffdc0/external-review/external-follow-up-audit-findings.md#L687) have the same target-selection defect. [Seven fixed fits](https://github.com/esbraun/cleverly-beta-plans/blob/1cf74d377ae03676b728c61bbbae41751b0ffdc0/external-review/external-follow-up-audit/D-survival-results.md) and [independent reproduction](https://github.com/esbraun/cleverly-beta-plans/blob/1cf74d377ae03676b728c61bbbae41751b0ffdc0/external-review/external-follow-up-audit/reviews/D-survival-challenge.md) show 16 additional supported visit-4 Wald intervals beyond the scored endpoints. Earlier sparse warnings do not withdraw these claims. The separate clustered examples remained experimental. X284 addresses their explanation.

## First step

Inspect longitudinal/estimator.py lines 5614–5621 and 5927–5941 against weighted_t5 in point_survival_properties.py.

## Acceptance criteria

- Check the exact estimand and visit on each weighted G31 targeting method. Preserve the two measured contrasts and avoid transferring the G15 warning or the unweighted validation to these outputs.

- Separate weighted levels and differences in the support decision. Require arm-specific evidence before claiming calibration for individual risks.
- Check both weighted arms, the weighted contrast and the unweighted controls. Preserve the contrast disposition and its stated limit. X211 separately addresses the numerical attribution.
- On G32.survival_per_horizon, preserve the measured visit-five contrast and require matching arm evidence for the two unweighted absolute risks. Test iterative and one-step targeting separately.
- On G11.nodes4 and G12.nodes4, check the two risks and difference at visit 4 separately from both restricted means and any percentile interval.
- On G31.competing and G32.competing, retain the measured death difference and require matching evidence for all four incidences and the relapse difference. Exercise cause order and visit selection.
