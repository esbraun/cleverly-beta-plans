# X287 Check the target of percentile bootstrap support

Priority audit row · S1 · [EFA-104, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/2d6b6ff0f75a9ab272b2b5080f71f7362f269d7b/external-review/external-follow-up-audit-findings.md#L4553) · fix

## Evidence

Both arm risks receive the point ATE study’s support. The difference is measured, and the risk ratio correctly remains experimental. All requests had 200 usable draws. EFA-024 addresses a different defect at low draw counts.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-targets-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2d6b6ff0f75a9ab272b2b5080f71f7362f269d7b/external-review/external-follow-up-audit/D-targets-results.md)
- [`reviews/D-targets-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2d6b6ff0f75a9ab272b2b5080f71f7362f269d7b/external-review/external-follow-up-audit/reviews/D-targets-challenge.md)
- [`DG-reproduction.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2d6b6ff0f75a9ab272b2b5080f71f7362f269d7b/external-review/external-follow-up-audit/DG-reproduction.md)
- [`runs/evidence/boot-targets.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/2d6b6ff0f75a9ab272b2b5080f71f7362f269d7b/external-review/external-follow-up-audit/runs/evidence/boot-targets.jsonl)
- [`runs/target-review/boot.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/2d6b6ff0f75a9ab272b2b5080f71f7362f269d7b/external-review/external-follow-up-audit/runs/target-review/boot.jsonl)

## First step

Trace inference/results.py:2001–2037 through the T01.binary row to the full-refit scorer. Distinguish marginal arm calibration from a calibration of the difference.

## Acceptance criteria

- Test separate ey0, ey1, ATE and RR requests at 200 usable draws. Preserve the measured difference, RR exclusion and analytic readings. Withhold unsupported attribution to levels absent matching evidence.
- Check joint requests, public labels, interval reasons and export consistency. Preserve the separate draw-count gate and avoid changing estimates or numerical intervals to fix metadata.
