# X256 Include exact-time results in the identified-effect return type

Priority audit row · S4 · [EFA-073, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit-findings.md#L3263) · fix

## Evidence

Both installations return a ContinuousSurvivalResult with a twelve-row curve. Only the direct study annotation includes this type. X148-F1 left the delegated surface incomplete.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`A-narration-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/A-narration-results.md)
- [`briefs/A-narration.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/briefs/A-narration.md)
- [`reviews/A-narration-preflight.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/reviews/A-narration-preflight.md)
- [`probes/A/narration.py`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/probes/A/narration.py)
- [`runs/A-narration/source.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/runs/A-narration/source.jsonl)
- [`runs/A-narration/wheel.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/runs/A-narration/wheel.jsonl)

## First step

Trace the estimate overloads, return docs and continuous dispatch in study.py from lines 7320 and 8780.

## Acceptance criteria

- Check that the direct and identified-effect signatures and generated reference include the actual continuous survival return.
- Check the Returns prose for the existing mediation branch too. Keep overloads for other documented designs intact.
- Repeat the two-cause, two-horizon example and check curve retrieval on the returned object.
