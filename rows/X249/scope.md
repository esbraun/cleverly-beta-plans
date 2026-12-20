# X249 Place the settings indicator in the correct methods table

Priority audit row · S4 · [EFA-066, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/92fe604701ccc607b61669f1312a78d8a6aa480d/external-review/external-follow-up-audit-findings.md#L2958) · docs

## Evidence

The reading guide attributes the fits column to the identified effect summary. On the quickstart both installations show the method names and a settings note. The separate availability table supplies the fits column.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`A-narration.md`](https://github.com/esbraun/cleverly-beta-plans/blob/92fe604701ccc607b61669f1312a78d8a6aa480d/external-review/external-follow-up-audit/A-narration.md)
- [`reviews/A-narration-preflight.md`](https://github.com/esbraun/cleverly-beta-plans/blob/92fe604701ccc607b61669f1312a78d8a6aa480d/external-review/external-follow-up-audit/reviews/A-narration-preflight.md)
- [`runs/A/source.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/92fe604701ccc607b61669f1312a78d8a6aa480d/external-review/external-follow-up-audit/runs/A/source.jsonl)
- [`runs/A/wheel.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/92fe604701ccc607b61669f1312a78d8a6aa480d/external-review/external-follow-up-audit/runs/A/wheel.jsonl)

## First step

Read docs/user-guide/reading-output.md lines 72–90 alongside study.py and _summary/_setup.py at the pinned locations in EFA-066.

## Acceptance criteria

- Show the call that prints the summary after identification. Match the documented headings and settings note to the quickstart.
- Show how to read the indicator from effect.available_methods().summary() and verify the corresponding settings advice.
- Check the short and full summaries on the documented fixture. Preserve the corrected note from X150-F7.
