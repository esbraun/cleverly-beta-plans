# X258 Refresh measurements for still-failing DR-TMLE properties

Priority audit row · S3 · [EFA-075, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit-findings.md#L3341) · fix

## Evidence

The public limit and its retained disposition repeat earlier values. Current properties still fail, sometimes for a different reason. Comparing only the copies misses this error.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-limits-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/D-limits-results.md)
- [`D-residual-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/D-residual-results.md)
- [`reviews/D-limits-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/reviews/D-limits-challenge.md)
- [`briefs/D-limits.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/briefs/D-limits.md)
- [`probes/D/limits.py`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/probes/D/limits.py)
- [`runs/evidence/limits.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/runs/evidence/limits.jsonl)

## First step

Map each listed pooled DR-TMLE decision to its canonical implementation, target, setting and property in the EFA-075 table.

## Acceptance criteria

- Check all eleven live decisions against the current source measurements, including the D03 empirical efficiency failure. Retain the failure and correct its explanation.
- Verify the actual limits on the public D01, D02 and D03 calls and keep the foldwise D13 control separate.
- Check for stale duplicate values even when the disposition and the row agree. Preserve historical diagnostics with explicit provenance.
