# X257 Reconcile the quickstart symmetric coverage count

Priority audit row · S4 · [EFA-074, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit-findings.md#L3302) · docs

## Evidence

The guide implies 1,517 covered draws among 1,600. Symmetric normal endpoints from the cited estimates give 1,518. Stored endpoints give 1,519. One changed membership separates those two calculations.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`A-narration-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/A-narration-results.md)
- [`briefs/A-narration.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/briefs/A-narration.md)
- [`reviews/A-narration-preflight.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/reviews/A-narration-preflight.md)
- [`probes/A/narration.py`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/probes/A/narration.py)
- [`runs/A-narration/source.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/runs/A-narration/source.jsonl)

## First step

Compare quickstart.md line 268 with the retained canonical probe and the linked tmle3 evidence.

## Acceptance criteria

- Regenerate the stated normal-interval count from the same Python continuous ATE rows or clearly label the separately stored interval.
- Check row count, keys, identity scale, recorded flags and the single changed membership. Retain a flipped-flag control.
- Do not change the study verdict or imply calibration on the unbounded example. Keep X198 (EFA-013) on the printed endpoint separate.
