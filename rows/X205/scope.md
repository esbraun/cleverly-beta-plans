# X205 Keep dose band support with exported bounds

Priority audit row · S3 · [EFA-022, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/81ea74adeb7cc9c7a3a51f7fce987ef0c9678045/external-review/external-follow-up-audit-findings.md#L1056) · fix

## Evidence

The dose table exports simultaneous limits next to a supported pointwise label, even when the band is experimental. X148-F2 added pointwise support. The missing distinction survives export independently of plot notes.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/B6-band.py`](https://github.com/esbraun/cleverly-beta-plans/blob/81ea74adeb7cc9c7a3a51f7fce987ef0c9678045/external-review/external-follow-up-audit/reviews/B6-band.py)
- [`runs/review1/band.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/81ea74adeb7cc9c7a3a51f7fce987ef0c9678045/external-review/external-follow-up-audit/runs/review1/band.jsonl)

## First step

Follow the band fields through the dose result frame builder and documented export examples. Keep pointwise support semantics intact.

## Acceptance criteria

- Whenever joint bounds are exported, preserve separately named band support. Test mixed and concordant labels against the fit and summary, including the absence of a band. After a standalone table round trip, require the band label, reason and limits to match `result.band.support`, including the draw-count caveat. Verify the numerical bounds against the fitted band and update the schema documentation.
