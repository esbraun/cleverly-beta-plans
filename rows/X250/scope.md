# X250 Qualify the method default for trials with external data

Priority audit row · S4 · [EFA-067, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/92fe604701ccc607b61669f1312a78d8a6aa480d/external-review/external-follow-up-audit-findings.md#L2983) · docs

## Evidence

The methods introduction says every design defaults to tmle. On the trial axis the dispatcher chooses atmle when the method is omitted and refuses explicit tmle. The trial-specific guide gives the right method.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`A-narration.md`](https://github.com/esbraun/cleverly-beta-plans/blob/92fe604701ccc607b61669f1312a78d8a6aa480d/external-review/external-follow-up-audit/A-narration.md)
- [`reviews/A-narration-preflight.md`](https://github.com/esbraun/cleverly-beta-plans/blob/92fe604701ccc607b61669f1312a78d8a6aa480d/external-review/external-follow-up-audit/reviews/A-narration-preflight.md)
- [`probes/A/narration.py`](https://github.com/esbraun/cleverly-beta-plans/blob/92fe604701ccc607b61669f1312a78d8a6aa480d/external-review/external-follow-up-audit/probes/A/narration.py)

## First step

Compare docs/user-guide/methods-learners.md lines 3–5 and 326–335 with trial-with-external-data.md lines 83–84 and trial dispatch in study.py.

## Acceptance criteria

- State the exception where the general default is introduced. Keep both trial descriptions consistent with the supported method.
- Check the omitted, explicit atmle and explicit tmle planned-fit calls on the same identified trial. Retain the refusal for unsupported methods.
- Check that the general advice still describes the default on a conventional point-treatment example.
