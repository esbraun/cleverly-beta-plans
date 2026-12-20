# X283 Describe noise added at each visit

Priority audit row · S4 · [EFA-100, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/b3aa1ab116fd62aebbbdff149ef343ff9557c993/external-review/external-follow-up-audit-findings.md#L4366) · fix

## Evidence

The noise_nodes option adds two visit columns here as well as a baseline column. The same summary text describes the baseline addition only. Direct reconstructions matched both draws on each route and rejected a baseline-only reconstruction.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`C-journey-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/b3aa1ab116fd62aebbbdff149ef343ff9557c993/external-review/external-follow-up-audit/C-journey-results.md)
- [`reviews/C-tilt-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/b3aa1ab116fd62aebbbdff149ef343ff9557c993/external-review/external-follow-up-audit/reviews/C-tilt-challenge.md)
- [`runs/C/journey-visits.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/b3aa1ab116fd62aebbbdff149ef343ff9557c993/external-review/external-follow-up-audit/runs/C/journey-visits.jsonl)

## First step

Trace the option from validation/refute.py:7266–7321 through the test record and summary vocabulary.

## Acceptance criteria

- Describe the chosen perturbation on SDR and MSM summaries, preserving the baseline-only description when appropriate.
- Verify the fixed two-draw comparisons at seed 48304. Keep results, seeds and descriptive verdicts unchanged. Handle older saved tests with unknown settings explicitly.
