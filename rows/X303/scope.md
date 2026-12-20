# X303 Name invalid survival baselines

Priority audit row · S3 · [EFA-120, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/b258b30e40d123282fd835535af6b22f1448bfaf/external-review/external-follow-up-audit-findings.md#L5427) · fix

## Evidence

ContinuousSurvivalTMLE.fit with a text x3 raised plain ValueError naming 'hi'. The technical reference promises a DataError naming the column. The numeric control omitted x3. No estimate was returned for the text input.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.

- [reviews/R-cts-input-review.md](https://github.com/esbraun/cleverly-beta-plans/blob/b258b30e40d123282fd835535af6b22f1448bfaf/external-review/external-follow-up-audit/reviews/R-cts-input-review.md)
- [R-long-panel-results.md](https://github.com/esbraun/cleverly-beta-plans/blob/b258b30e40d123282fd835535af6b22f1448bfaf/external-review/external-follow-up-audit/R-long-panel-results.md)
- [runs/R-long/views.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/b258b30e40d123282fd835535af6b22f1448bfaf/external-review/external-follow-up-audit/runs/R-long/views.jsonl)
- [probes/R/long.py](https://github.com/esbraun/cleverly-beta-plans/blob/b258b30e40d123282fd835535af6b22f1448bfaf/external-review/external-follow-up-audit/probes/R/long.py)

## First step

Compare survival/engine.py:1093–1107 with the guarded survival/data.py path. Check X163-F1 and reconcile the continuous-time exception list with its table.

## Acceptance criteria

- Check covariate types before conversion across direct and study routes. Preserve the documented named refusal and indicator remedy.
- Exercise text, numeric-looking labels and categories in fitting and planning where available. Keep numeric estimates, other error types and discrete-time encoding intact.
