# X306 Correct the LTMLE cost promise

Priority audit row · S3 · [EFA-123, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/1bcf10c90e615d7f2ff52c36f16a39be00e0c188/external-review/external-follow-up-audit-findings.md#L5749) · docs

## Evidence

The longitudinal guide promises a time estimate and a warning for an expensive default fit. In 0.2.11 the cost table is empty. The runtime guide explains why. The 100,000-row preflight stopped before training. This finding concerns the new documentation conflict. X163-F10 remains open separately.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.

- [reviews/R-price-adjudication.md](https://github.com/esbraun/cleverly-beta-plans/blob/1bcf10c90e615d7f2ff52c36f16a39be00e0c188/external-review/external-follow-up-audit/reviews/R-price-adjudication.md)
- [R-mid-cat-results.md](https://github.com/esbraun/cleverly-beta-plans/blob/1bcf10c90e615d7f2ff52c36f16a39be00e0c188/external-review/external-follow-up-audit/R-mid-cat-results.md)
- [runs/R-res-mid/default.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/1bcf10c90e615d7f2ff52c36f16a39be00e0c188/external-review/external-follow-up-audit/runs/R-res-mid/default.jsonl)
- [runs/R-res-mid/cheap.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/1bcf10c90e615d7f2ff52c36f16a39be00e0c188/external-review/external-follow-up-audit/runs/R-res-mid/cheap.jsonl)

## First step

Compare docs/user-guide/longitudinal-estimators.md:26–32 with run-time-and-memory.md:78–84 and the default learner cost gate. Check the X138 holdout decision.

## Acceptance criteria

- Retain the measured historical example. Explain candidate counts, unpriced learners and the lack of a guaranteed warning. Link to the runtime guide and keep the warning for collaborative selection distinct.
- Check both default and reduced learner examples against the shipped price table. Do not reinstate rejected calibration or infer a multicore threshold from the earlier one-thread timeout.
