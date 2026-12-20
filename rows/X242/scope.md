# X242 State case and control weights on one scale

Priority audit row · S3 · [EFA-059, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit-findings.md#L2595) · fix

## Evidence

At case weight q the printed recipe can imply case shares 9/19 and 1/9 instead of 1/10 and 1/5. The implementation and point-treatment reference agree with the cited paper. A common multiplier cannot change shares. The discrepancy concerns the study introduction.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [reviews/case-control-docs.md](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit/reviews/case-control-docs.md)
- [D-new-targets-results.md](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit/D-new-targets-results.md)

## First step

Compare case-control-known-prevalence.md lines 3–9 with van der Laan (2008), Definition 1, the linked technical reference and estimators/two_phase.py lines 594–628.

## Acceptance criteria

- State the case, per-control and set weights for independent and matched designs. Define prevalence and stratum prevalence separately and explain the mean-one normalization.
- Verify the worked ratios for one and three independent controls and two matched controls. Preserve the implemented weighting and restrictions on additional user weights.
