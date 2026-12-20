# X211 Attach the weighted survival caveat to the fixed-weight row

Priority audit row · S3 · [EFA-028, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/aac4f3f64307e99de1f1e85c84f4922d36c56edf/external-review/external-follow-up-audit-findings.md#L1294) · fix

## Evidence

The SE-ratio interval 0.9807–1.0762 for the weighted five-visit case appears on the unweighted G14.survival row. G15 has only a generic warning. Its calibration failure remains owned by X13.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-reconciliation.md`](https://github.com/esbraun/cleverly-beta-plans/blob/aac4f3f64307e99de1f1e85c84f4922d36c56edf/external-review/external-follow-up-audit/D-reconciliation.md)
- [`reviews/D2.md`](https://github.com/esbraun/cleverly-beta-plans/blob/aac4f3f64307e99de1f1e85c84f4922d36c56edf/external-review/external-follow-up-audit/reviews/D2.md)
- [`runs/D/grid_rows.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/aac4f3f64307e99de1f1e85c84f4922d36c56edf/external-review/external-follow-up-audit/runs/D/grid_rows.jsonl)

## First step

Trace the weighted_t5 entry through tests/studies/evidence/support_dispositions.py lines 585–593 into _support_rows.py. Inspect the registered weights and intended population.

## Acceptance criteria

- Move the precise limits and disposition to G15. Compare all four intervals against the weighted artifact and verify their absence on the ordinary row. Keep any independently applicable unweighted caveats.
- Check the public summary, limits and export against the correct study and cell. Pin the mismatch using a substituted unweighted key. Keep verdicts and thresholds intact.
