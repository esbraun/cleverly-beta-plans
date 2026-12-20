# X281 Correct missingness tilt interval guidance

Priority audit row · S3 · [EFA-098, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/b3aa1ab116fd62aebbbdff149ef343ff9557c993/external-review/external-follow-up-audit-findings.md#L4285) · docs

## Evidence

The public docstring still describes the interim CDR-001 behavior. The measured nonzero hospital contrast reports a targeted interval and standard error. Other routes can still use a diagnostic spread.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`C-journey-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/b3aa1ab116fd62aebbbdff149ef343ff9557c993/external-review/external-follow-up-audit/C-journey-results.md)
- [`reviews/C-tilt-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/b3aa1ab116fd62aebbbdff149ef343ff9557c993/external-review/external-follow-up-audit/reviews/C-tilt-challenge.md)
- [`runs/C/journey-hospital.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/b3aa1ab116fd62aebbbdff149ef343ff9557c993/external-review/external-follow-up-audit/runs/C/journey-hospital.jsonl)

## First step

Read sensitivity/missingness.py:52–64,523–530,758–780 and the assessment facade together with the guide.

## Acceptance criteria

- Distinguish the original fit at zero, the targeted off-zero interval and the diagnostic plug-in fallback. Explain the separate validation status.
- Check the public function, generated reference and facade against the observed three-arm contrast, a zero row and a diagnostic spread. Keep CDR-001 computations intact.
