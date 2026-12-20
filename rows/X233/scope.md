# X233 Give structural model users accurate learner guidance

Priority audit row · S3 · [EFA-050, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/1f99fa71f551c401708311d358c95d78aa92973f/external-review/external-follow-up-audit-findings.md#L2242) · fix

## Evidence

The supported SNMM interval directs a GLM user to check learner fits with result.assess(). That assessment marks the nuisance report unavailable. Its suggested alternatives consist of no learner risks and a count of constant classifications in the fixed GLM example. The redirect is intentional and the omission explicit. Treatment predictions remain accessible.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`R-sn-assess-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/1f99fa71f551c401708311d358c95d78aa92973f/external-review/external-follow-up-audit/R-sn-assess-results.md)
- [`briefs/R-sn-assess.md`](https://github.com/esbraun/cleverly-beta-plans/blob/1f99fa71f551c401708311d358c95d78aa92973f/external-review/external-follow-up-audit/briefs/R-sn-assess.md)
- [`runs/R-sn-assess/assess.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/1f99fa71f551c401708311d358c95d78aa92973f/external-review/external-follow-up-audit/runs/R-sn-assess/assess.jsonl)

## First step

Read src/cleverly/_support.py lines 1550–1555 and assessment.py lines 680–716 alongside docs/technical-reference/structural-dynamic-effects.md lines 562–570. Use the three fixed examples in the audit to compare what users can check.

## Acceptance criteria

- Keep the rate caveat and give structural-specific guidance for plain GLMs and wrapped learners. Distinguish the stored inner risk from held-out checks and explain what the analyst must evaluate separately.
- Verify the guidance against actual assessment statuses and retained information on both SNMM fits. Preserve the LTMLE positive control and useful assessment prompts for methods with held-out reports. No predictive diagnostic can certify a convergence rate.
