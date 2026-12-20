# X206 Attribute dose band evidence to the joint calibration cell

Priority audit row · S3 · [EFA-023, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/81ea74adeb7cc9c7a3a51f7fce987ef0c9678045/external-review/external-follow-up-audit-findings.md#L1094) · fix

## Evidence

The simultaneous band reason credits the tail scenario and quotes the full study size range. Only the binary 15-pair cell at n = 4,000 measured joint coverage. The tail cell measured a pointwise interval. The mismatch persists at n = 4,000 and does not establish miscoverage.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/B6-band.py`](https://github.com/esbraun/cleverly-beta-plans/blob/81ea74adeb7cc9c7a3a51f7fce987ef0c9678045/external-review/external-follow-up-audit/reviews/B6-band.py)
- [`runs/review1/band.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/81ea74adeb7cc9c7a3a51f7fce987ef0c9678045/external-review/external-follow-up-audit/runs/review1/band.jsonl)
- [`B6-review.md`](https://github.com/esbraun/cleverly-beta-plans/blob/81ea74adeb7cc9c7a3a51f7fce987ef0c9678045/external-review/external-follow-up-audit/B6-review.md)

## First step

Trace the dose-specific support reason back to the property driver and committed results. Distinguish joint coverage from pointwise and stratified evidence.

## Acceptance criteria

- Name the measured binary law, sample size and family of pairs for joint inference. Check the in-study and smaller-sample witnesses. Preserve disclosed extrapolations and keep pointwise citations accurate.
- Pin attribution to the actual joint property and verify that the tail-only cell cannot supply band evidence. Reconcile technical and user guidance without altering historical artifacts.
