# X199 Refuse unidentified blips under equivalent binary coding

Priority audit row · S1 · [EFA-016, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/9ca15ba0d0e0826ac69bd1fe54384a9a8423e772/external-review/external-follow-up-audit-findings.md#L228) · fix

## Evidence

For a subgroup of 1,947 with no untreated observations, coding the modifier 0/1 causes refusal. Coding it 1/2 yields a supported slope of 53.17 without a positivity warning. Adding h B (A2 − 1) changes the slope by h and leaves all observed outcomes unchanged. Three untreated observations also bypass the information floor. This extends X165-F1 and F10.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/R/recoding.py`](https://github.com/esbraun/cleverly-beta-plans/blob/9ca15ba0d0e0826ac69bd1fe54384a9a8423e772/external-review/external-follow-up-audit/reviews/R/recoding.py)
- [`reviews/R/recoding.txt`](https://github.com/esbraun/cleverly-beta-plans/blob/9ca15ba0d0e0826ac69bd1fe54384a9a8423e772/external-review/external-follow-up-audit/reviews/R/recoding.txt)
- [`runs/R-cloud/results.txt`](https://github.com/esbraun/cleverly-beta-plans/blob/9ca15ba0d0e0826ac69bd1fe54384a9a8423e772/external-review/external-follow-up-audit/runs/R-cloud/results.txt)

## First step

Trace the nonzero-row filter, discrete factors, rank test and per-column warnings in `longitudinal/structural.py`. Check the span of the intercept and modifier against the supported contrasts before fitting nuisances.

## Acceptance criteria

- For both codings refuse the unidentified case and reject three minority rows under the same effective-information rule. Check loss of support confined to a training fold.
- Preserve coefficient meanings. At 200 minority rows compare the slopes, SEs and mapped blips across codings. Keep identifiable additive designs estimable and test a weighted example.
- Reconcile the G42 support explanation and the claimed protection from the ratio warning. Keep the sparse-cell observation distinct from a coverage claim.
