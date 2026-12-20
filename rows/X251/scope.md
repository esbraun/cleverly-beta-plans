# X251 Give workable advice for a missing adjustment

Priority audit row · S3 · [EFA-068, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit-findings.md#L3017) · fix

## Evidence

The validator offers an indicator as an alternative remedy when age_z contains a gap. The matrix builder copies each numeric column and the validator still checks the original extrema separately. This follows from the pinned source. The indicator-only retry was not a worker cell. X160-F4 concerned a candidate exposure reaching this message.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`C-crossings-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/C-crossings-results.md)
- [`briefs/C-crossings.md`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/briefs/C-crossings.md)
- [`reviews/C-crossings-preflight.md`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/reviews/C-crossings-preflight.md)
- [`probes/C/crossings_data.py`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/probes/C/crossings_data.py)
- [`runs/C/crossings-data.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/runs/C/crossings-data.jsonl)

## First step

Trace the numeric column copy in data/causal_data.py lines 3362–3367 through data/validate.py lines 675–686.

## Acceptance criteria

- Require finite retained numeric adjustments in the explanation. Avoid promising a strategy for missing confounders or implying an indicator fills a missing value.
- Check one gap with and without a new indicator in the adjustment set. Both refusals must name the original column. Retain the complete-data control and avoid silent imputation.
- Preserve the separate rules for declared outcome and treatment missingness.
