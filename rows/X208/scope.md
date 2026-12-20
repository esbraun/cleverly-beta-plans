# X208 Show effect size and absolute tolerance beside the survival verdict

Priority audit row · S3 · [EFA-025, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/6095ab54f62b6495d5ed5f57d0209c906aa49a5c/external-review/external-follow-up-audit-findings.md#L1180) · docs

## Evidence

The published table omits the effect +0.003378 and bias margin ±0.005129. A shift of −0.0028 preserves all nine checks while moving the sample mean just below zero. The actual mean is positive. The standardized rules work as documented and do not promise relative accuracy.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`F-continuation.md`](https://github.com/esbraun/cleverly-beta-plans/blob/6095ab54f62b6495d5ed5f57d0209c906aa49a5c/external-review/external-follow-up-audit/F-continuation.md)
- [`reviews/F-evidence.md`](https://github.com/esbraun/cleverly-beta-plans/blob/6095ab54f62b6495d5ed5f57d0209c906aa49a5c/external-review/external-follow-up-audit/reviews/F-evidence.md)
- [`probes/F/evidence_replay.py`](https://github.com/esbraun/cleverly-beta-plans/blob/6095ab54f62b6495d5ed5f57d0209c906aa49a5c/external-review/external-follow-up-audit/probes/F/evidence_replay.py)
- [`runs/evidence/verdicts.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/6095ab54f62b6495d5ed5f57d0209c906aa49a5c/external-review/external-follow-up-audit/runs/evidence/verdicts.jsonl)

## First step

Find the generator for the ordinary point survival accuracy and agreement tables. Identify the inference scale for each estimand, including transformed ratios.

## Acceptance criteria

- Display the target and absolute accuracy and paired margins with units and flag when the bias tolerance spans the null. Distinguish Monte Carlo uncertainty from the chosen equivalence tolerance.
- Verify the original contrast, small-shift pass and large-shift failure on fixed records. Check a transformed target and a large relative effect. Preserve registered verdicts and avoid claims of a population sign error.
