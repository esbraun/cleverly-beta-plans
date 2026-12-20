# X248 Include the deferred learner check in the assessment walkthrough

Priority audit row · S4 · [EFA-065, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/92fe604701ccc607b61669f1312a78d8a6aa480d/external-review/external-follow-up-audit-findings.md#L2923) · docs

## Evidence

The saved source and wheel reports both run eight checks and skip nine. The walkthrough skips eight and omits the suggested learner call. The extended example also needs verification.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`A-narration.md`](https://github.com/esbraun/cleverly-beta-plans/blob/92fe604701ccc607b61669f1312a78d8a6aa480d/external-review/external-follow-up-audit/A-narration.md)
- [`reviews/A-narration-preflight.md`](https://github.com/esbraun/cleverly-beta-plans/blob/92fe604701ccc607b61669f1312a78d8a6aa480d/external-review/external-follow-up-audit/reviews/A-narration-preflight.md)
- [`runs/A/source.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/92fe604701ccc607b61669f1312a78d8a6aa480d/external-review/external-follow-up-audit/runs/A/source.jsonl)
- [`runs/A/wheel.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/92fe604701ccc607b61669f1312a78d8a6aa480d/external-review/external-follow-up-audit/runs/A/wheel.jsonl)

## First step

Compare docs/user-guide/assessment.md lines 32–124 and 159–182 against the learner capability in assessment.py and the two saved quickstart reports.

## Acceptance criteria

- Align the default transcript, counts and next steps with the saved output. Preserve the distinction between a deferred check and a warning.
- Verify the extended example separately with its actual options. Show how to supply the learner checks and when they remain deferred.
- Check both examples for consistency between the prose, the displayed rows and the summary totals.
