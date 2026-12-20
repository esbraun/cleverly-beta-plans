# X239 Limit composite TMLE support to measured targets

Priority audit row · S1 · [EFA-056, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit-findings.md#L843) · fix

## Evidence

The fixed replay matched all 33 records. Both ordinary D10 fits supported every output, although only the binary ATE and mid versus high comparison were scored on these fits. The remaining 12 outputs span arm means, ratios and one difference. The guarded study scores distinct estimators. This establishes an evidence gap without estimating coverage.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [D-new-targets-results.md](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit/D-new-targets-results.md)
- [reviews/D-new-targets-challenge.md](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit/reviews/D-new-targets-challenge.md)
- [probes/D/new_targets.py](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit/probes/D/new_targets.py)
- [runs/evidence/new-targets.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit/runs/evidence/new-targets.jsonl)
- [runs/review-D-new-targets/targets.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit/runs/review-D-new-targets/targets.jsonl)

## First step

Trace the ordinary targets from canonical_composite_drtmle.py lines 227–275 through _support_rows.py lines 2248–2262 and _support.py lines 1902–1909. Inspect the actual arm pair in each returned estimate.

## Acceptance criteria

- Keep the two scored ordinary contrasts and guarded evidence distinct. Bind validation to estimator, functional and arm indices, including multiple estimates from a single request.
- Check every target in binary and three-arm fits with and without the guard. Verify labels, reasons, declared rows, limitations and exports. Require separate matched interval evidence to expand support.
- Keep the high-arm warning correction in X235 and the separate D08 evidence work intact.
