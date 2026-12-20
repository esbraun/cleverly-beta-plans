# X267 Label custom contrasts accurately on forests

Priority audit row · S3 · [EFA-084, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit-findings.md#L3704) · fix

## Evidence

The guide’s custom quotient and the built-in ratio both print 1.541. Only the custom plot calls this a difference, the same label as the actual 0.155 subtraction.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`C-postfit-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit/C-postfit-results.md)
- [`reviews/C-postfit-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit/reviews/C-postfit-challenge.md)
- [`probes/C/postfit_scalar.py`](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit/probes/C/postfit_scalar.py)
- [`runs/C/postfit-scalar.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/3d4520eafd028dace613a49491e4e5208f5e20ae/external-review/external-follow-up-audit/runs/C/postfit-scalar.jsonl)

## First step

Trace the default scale in estimators/base.py lines 1044–1100 and inference/results.py into plotting/_forest.py lines 47–63 and 127–144.

## Acceptance criteria

- Use a neutral label when the user function’s meaning is unknown. A log interval alone does not identify a ratio. Retain explicit difference and ratio semantics where known.
- Verify annotations, reference lines and reported values with the three controls in both live and restored results. Keep withheld intervals absent.
