# X210 Check that the joint band control can distinguish zero gain

Priority audit row · S3 · [EFA-027, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/6095ab54f62b6495d5ed5f57d0209c906aa49a5c/external-review/external-follow-up-audit-findings.md#L1257) · fix

## Evidence

The observed joint coverage improves from 0.72292 to 0.93083. Both predicates also accept the identical interval [0.92389, 0.93734], so they cannot by themselves demonstrate improvement.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`F-continuation.md`](https://github.com/esbraun/cleverly-beta-plans/blob/6095ab54f62b6495d5ed5f57d0209c906aa49a5c/external-review/external-follow-up-audit/F-continuation.md)
- [`reviews/F-evidence.md`](https://github.com/esbraun/cleverly-beta-plans/blob/6095ab54f62b6495d5ed5f57d0209c906aa49a5c/external-review/external-follow-up-audit/reviews/F-evidence.md)
- [`probes/F/evidence_laws.py`](https://github.com/esbraun/cleverly-beta-plans/blob/6095ab54f62b6495d5ed5f57d0209c906aa49a5c/external-review/external-follow-up-audit/probes/F/evidence_laws.py)
- [`runs/evidence/laws.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/6095ab54f62b6495d5ed5f57d0209c906aa49a5c/external-review/external-follow-up-audit/runs/evidence/laws.jsonl)

## First step

Compare the positive and control predicates in tests/studies/evidence/property_verdicts.py with the improvement claim and the actual paired fits.

## Acceptance criteria

- Test zero gain, reversed gain, and actual distinct coverage. Require paired evidence if claiming improvement or state exactly the two marginal conclusions. Account for different transformations before attributing any improvement to the critical value alone.
- Keep the measured shortfall from nominal coverage visible. Require independent design review for any changed statistical rule or new study before execution. Do not relax existing thresholds.
