# X255 Reject an incompatible Riesz targeting group by name

Priority audit row · S3 · [EFA-072, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit-findings.md#L3207) · fix

## Evidence

The settings guide says all method objects take the five common groups. A generic Targeting object gets through construction and raises a raw AttributeError on submodel during Riesz cost planning on source and wheel. The typed group and keyword work.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`A-narration-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/A-narration-results.md)
- [`briefs/A-narration.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/briefs/A-narration.md)
- [`reviews/A-narration-preflight.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/reviews/A-narration-preflight.md)
- [`probes/A/narration.py`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/probes/A/narration.py)
- [`runs/A-narration/source.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/runs/A-narration/source.jsonl)
- [`runs/A-narration/wheel.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/runs/A-narration/wheel.jsonl)

## First step

Compare the generalization at settings.md lines 166–171 with methods.py lines 4083–4172 and the access in riesz/adapters.py line 474.

## Acceptance criteria

- Describe the Riesz-specific targeting group and representer options. Show a correct object and the matching keyword.
- Check generic Targeting(max_iter=23) on the same binary ATE. Refuse incompatible objects through the named configuration error before the untyped attribute access.
- Preserve agreement between the RieszTargeting and flat max_iter plans. Check both planning and estimation entry points.
