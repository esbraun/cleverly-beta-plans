# X204 Report dose band status in plot notes

Priority audit row · S3 · [EFA-021, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/81ea74adeb7cc9c7a3a51f7fce987ef0c9678045/external-review/external-follow-up-audit-findings.md#L1021) · fix

## Evidence

With supported points and an experimental band, plot notes omit the band caveat. Suppressing the band can leave advice to use it. The fitted result distinguishes the two.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/B6-band.py`](https://github.com/esbraun/cleverly-beta-plans/blob/81ea74adeb7cc9c7a3a51f7fce987ef0c9678045/external-review/external-follow-up-audit/reviews/B6-band.py)
- [`runs/review1/band.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/81ea74adeb7cc9c7a3a51f7fce987ef0c9678045/external-review/external-follow-up-audit/runs/review1/band.jsonl)

## First step

Trace the dose plot notes separately from the frame exporter in X205. Compare each plotted layer with its own inference status.

## Acceptance criteria

- Cover supported and experimental points and bands independently. With bands shown, identify experimental joint inference and preserve pointwise qualifications. With bands hidden, avoid directing the reader to a displayed band. Check notes after rendering and persistence.
