# X212 Attach the three-arm efficiency caveat to the correct cross-fitted row

Priority audit row · S3 · [EFA-029, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/aac4f3f64307e99de1f1e85c84f4922d36c56edf/external-review/external-follow-up-audit-findings.md#L1332) · fix

## Evidence

G17.survival quotes an empirical efficiency interval of 1.0101–1.1085 from the three-arm cross-fitted case. The binary case passed with 0.9816–1.0207. The efficiency criterion failed. Coverage passed.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-reconciliation.md`](https://github.com/esbraun/cleverly-beta-plans/blob/aac4f3f64307e99de1f1e85c84f4922d36c56edf/external-review/external-follow-up-audit/D-reconciliation.md)
- [`reviews/D2.md`](https://github.com/esbraun/cleverly-beta-plans/blob/aac4f3f64307e99de1f1e85c84f4922d36c56edf/external-review/external-follow-up-audit/reviews/D2.md)
- [`runs/D/grid_rows.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/aac4f3f64307e99de1f1e85c84f4922d36c56edf/external-review/external-follow-up-audit/runs/D/grid_rows.jsonl)

## First step

Follow the three_arm_t3 disposition at tests/studies/evidence/support_dispositions.py lines 595–603 and the limits attached to the two distinct G17 rows.

## Acceptance criteria

- Associate all four intervals and the disposition with G17.three_arm and preserve its X13 owner. Require matching treatment arity, visit and study cell. Test swapped row identities as a negative control.
- Inspect printed and exported limits for both designs and preserve their distinct verdicts. Coordinate adjacent table edits with X211. No threshold changes.
