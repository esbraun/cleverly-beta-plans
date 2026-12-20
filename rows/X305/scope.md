# X305 Show distinct support bounds

Priority audit row · S4 · [EFA-122, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/b258b30e40d123282fd835535af6b22f1448bfaf/external-review/external-follow-up-audit-findings.md#L5501) · fix

## Evidence

At nuisance_bound 0.010001 both splitting choices describe 0.01 as above 0.01. The experimental decision stands. An analogous propensity pair follows by source alone.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.

- [reviews/R-threshold-rendering.md](https://github.com/esbraun/cleverly-beta-plans/blob/b258b30e40d123282fd835535af6b22f1448bfaf/external-review/external-follow-up-audit/reviews/R-threshold-rendering.md)
- [R-final-slice-results.md](https://github.com/esbraun/cleverly-beta-plans/blob/b258b30e40d123282fd835535af6b22f1448bfaf/external-review/external-follow-up-audit/R-final-slice-results.md)
- [probes/R/final_slice.py](https://github.com/esbraun/cleverly-beta-plans/blob/b258b30e40d123282fd835535af6b22f1448bfaf/external-review/external-follow-up-audit/probes/R/final_slice.py)
- [runs/R-final-slice/missing.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/b258b30e40d123282fd835535af6b22f1448bfaf/external-review/external-follow-up-audit/runs/R-final-slice/missing.jsonl)
- [runs/R-final-slice/propensity.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/b258b30e40d123282fd835535af6b22f1448bfaf/external-review/external-follow-up-audit/runs/R-final-slice/propensity.jsonl)

## First step

Trace the separate formatters and comparison tolerances at _support.py:3581–3593,3643–3659,4045–4055. Keep EFA-044 separate.

## Acceptance criteria

- Distinguish a configured value from a floor whenever they trigger different decisions. Cover propensity pairs as well as missingness.
- Test exact, inside-tolerance and just-outside values under both splitting choices. Preserve all thresholds, support reasons unrelated to rounding and estimates.
