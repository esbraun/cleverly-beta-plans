# X272 Keep point band status beside exported bounds

Priority audit row · S3 · [EFA-089, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/a4034f5d74e3c76c79337ff6429478297f1b847e/external-review/external-follow-up-audit-findings.md#L3967) · fix

## Evidence

Both risks are supported while the identity-scale simultaneous band is experimental. The frame carries the bounds with only individual support. A different multiplier on an in-sample fit reproduces the omission. The dose export in X205 and missing longitudinal endpoints in X270 use separate builders.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`C-contrast-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/a4034f5d74e3c76c79337ff6429478297f1b847e/external-review/external-follow-up-audit/C-contrast-results.md)
- [`reviews/C-derived-review.md`](https://github.com/esbraun/cleverly-beta-plans/blob/a4034f5d74e3c76c79337ff6429478297f1b847e/external-review/external-follow-up-audit/reviews/C-derived-review.md)
- [`probes/C/contrast_review.py`](https://github.com/esbraun/cleverly-beta-plans/blob/a4034f5d74e3c76c79337ff6429478297f1b847e/external-review/external-follow-up-audit/probes/C/contrast_review.py)
- [`runs/C/contrast-review.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/a4034f5d74e3c76c79337ff6429478297f1b847e/external-review/external-follow-up-audit/runs/C/contrast-review.jsonl)
- [`runs/C-derived-review/probe.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/a4034f5d74e3c76c79337ff6429478297f1b847e/external-review/external-follow-up-audit/runs/C-derived-review/probe.jsonl)

## First step

Compare the payload from estimators/base.py lines 1514–1533 with the fitted simultaneous object. Coordinate the field names with X205 and X270.

## Acceptance criteria

- Preserve individual eligibility and export separate band status, evidence, limitations and reason when joint limits are included. Match bounds by name and distinguish excluded rows and absent bands.
- Check the default, identity, Rademacher and truncated cases on the fitted and restored results and in standalone exported tables. Document the fields and preserve the numerical endpoints.
