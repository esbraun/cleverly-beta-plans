# X229 Check the reference distribution on repeated bands

Priority audit row · S3 · [EFA-046, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/f566821c7347a2c3a6b1b12002b1e45d69ade60c/external-review/external-follow-up-audit-findings.md#L2110) · fix

## Evidence

With identical endpoints, draws and five supported members, the fitted route reports experimental while the documented, non-indexed helper claims support. G44 measured the normal reference.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`Band-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/f566821c7347a2c3a6b1b12002b1e45d69ade60c/external-review/external-follow-up-audit/Band-results.md)
- [`reviews/band-repeat.py`](https://github.com/esbraun/cleverly-beta-plans/blob/f566821c7347a2c3a6b1b12002b1e45d69ade60c/external-review/external-follow-up-audit/reviews/band-repeat.py)
- [`runs/R-verify/repeat-band.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/f566821c7347a2c3a6b1b12002b1e45d69ade60c/external-review/external-follow-up-audit/runs/R-verify/repeat-band.jsonl)

## First step

Trace the final support decision in inference/multiplier.py and compare it with the fitted longitudinal route and the registered band settings.

## Acceptance criteria

- Check support for the family and the actual joint settings, including reference, scale and multiplier. If context is incomplete, avoid a stronger label than the evidence warrants.
- Check the t-reference mismatch and the measured normal reference on the same family. Preserve endpoints, split draws and the indexed path.
