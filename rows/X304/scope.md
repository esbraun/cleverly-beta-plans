# X304 Distinguish gamma values in summaries

Priority audit row · S3 · [EFA-121, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/b258b30e40d123282fd835535af6b22f1448bfaf/external-review/external-follow-up-audit-findings.md#L5467) · fix

## Evidence

At 1.5 and 1.500001 the summary prints 1.5 twice for different licensing decisions. The interpretation calls 1.5 above 1.5. The warning and frame preserve sufficient precision. Both decisions are correct.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.

- [reviews/R-threshold-rendering.md](https://github.com/esbraun/cleverly-beta-plans/blob/b258b30e40d123282fd835535af6b22f1448bfaf/external-review/external-follow-up-audit/reviews/R-threshold-rendering.md)
- [R-final-slice-results.md](https://github.com/esbraun/cleverly-beta-plans/blob/b258b30e40d123282fd835535af6b22f1448bfaf/external-review/external-follow-up-audit/R-final-slice-results.md)
- [probes/R/final_slice.py](https://github.com/esbraun/cleverly-beta-plans/blob/b258b30e40d123282fd835535af6b22f1448bfaf/external-review/external-follow-up-audit/probes/R/final_slice.py)
- [runs/R-final-slice/gamma.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/b258b30e40d123282fd835535af6b22f1448bfaf/external-review/external-follow-up-audit/runs/R-final-slice/gamma.jsonl)

## First step

Trace validation/_interpretation.py:1136–1143 and sensitivity/_summaries.py:1123–1167 across the licensed and descriptive rows.

## Acceptance criteria

- Display enough precision to distinguish adjacent strengths and explain which threshold was crossed. Keep ordinary tables readable.
- Check the observed pair, reversed order, singletons and ordinary grids. Preserve warning detail, licensing, estimates and endpoints.
