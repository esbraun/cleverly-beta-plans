# X262 Reconcile the longitudinal placebo rejection count

Priority audit row · S3 · [EFA-079, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/3e9ee49be14efca23d0c07f0091c4d9234b552f4/external-review/external-follow-up-audit-findings.md#L3498) · docs

## Evidence

The generated table reports twelve rejections out of 200. The narrative reports eleven, which matches the prior version. Both pass the existing rule. The discrepancy changes the observed rate from 5.5% to 6%.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/G-band-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3e9ee49be14efca23d0c07f0091c4d9234b552f4/external-review/external-follow-up-audit/reviews/G-band-challenge.md)
- [`G-band-plan.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3e9ee49be14efca23d0c07f0091c4d9234b552f4/external-review/external-follow-up-audit/G-band-plan.md)

## First step

Read refuter-calibration-band.md lines 68–84 beside the LJ1 size record in the current and pre-589f2dfb60 properties.csv.

## Acceptance criteria

- Use the keyed null size count and its correct denominator for the reported version. Keep the 50-trial stale-row results separate.
- Verify both PJ1 and LJ1 prose against the generated cells during regeneration. Preserve the existing decision criteria and observed outcomes.
