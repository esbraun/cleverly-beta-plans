# X244 Describe the fitted six-level policy nuisance models accurately

Priority audit row · S3 · [EFA-061, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/49c40ce3c8f58a09fe9390bacbab8b8cb47f9409/external-review/external-follow-up-audit-findings.md#L2648) · fix

## Evidence

The page describes known generating probabilities and a correctly specified outcome model. The categorical study estimates saturated probabilities. The true conditional means violate the additive logit restriction at node 2 and the additive linear restriction at node 1. The later diagnostic explains the misspecification. This discrepancy survives a correction to G10 limit routing.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/D-g10-models.md`](https://github.com/esbraun/cleverly-beta-plans/blob/49c40ce3c8f58a09fe9390bacbab8b8cb47f9409/external-review/external-follow-up-audit/reviews/D-g10-models.md)
- [`reviews/D-g10-refute.md`](https://github.com/esbraun/cleverly-beta-plans/blob/49c40ce3c8f58a09fe9390bacbab8b8cb47f9409/external-review/external-follow-up-audit/reviews/D-g10-refute.md)

## First step

Trace the categorical property branch through canonical_longitudinal_mtp.py lines 373–379 and descriptions.py lines 5550–5584. Compare the generated table and method page with the actual regressions.

## Acceptance criteria

- Explain the fitted cell proportions, logistic and linear working regressions and separately computed bound. Keep the stream identifier distinct from a claim of correct specification.
- Check the method page and regenerated table against both exact witnesses. Preserve the measured efficiency verdict, diagnostic explanation and continuous-law descriptions.
