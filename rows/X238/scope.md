# X238 Protect population ATE inference when few sites respond

Priority audit row · S1 · [EFA-055, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/a47660fd6e62b20189223073414177dce0fcf9cc/external-review/external-follow-up-audit-findings.md#L782) · fix

## Evidence

The supported nominal 95% interval covered 4,502/5,000 population effects at 26 unequal sites. Treatment was independently randomized within sites. In 350 samples with no responsive site, only 61 intervals covered. The root mean square SE exceeded empirical SD. The current limits describe smaller sites and a pending rerun. Neither the average SE nor the nominal cluster floor settles this calibration problem.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`E-stress-plus.md`](https://github.com/esbraun/cleverly-beta-plans/blob/a47660fd6e62b20189223073414177dce0fcf9cc/external-review/external-follow-up-audit/E-stress-plus.md)
- [`E-stress-plus-main-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/a47660fd6e62b20189223073414177dce0fcf9cc/external-review/external-follow-up-audit/E-stress-plus-main-results.md)
- [`reviews/E-plus-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/a47660fd6e62b20189223073414177dce0fcf9cc/external-review/external-follow-up-audit/reviews/E-plus-challenge.md)
- [`briefs/E-stress-plus-main.md`](https://github.com/esbraun/cleverly-beta-plans/blob/a47660fd6e62b20189223073414177dce0fcf9cc/external-review/external-follow-up-audit/briefs/E-stress-plus-main.md)
- [`runs/E-plus-main/read.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/a47660fd6e62b20189223073414177dce0fcf9cc/external-review/external-follow-up-audit/runs/E-plus-main/read.jsonl)
- [`runs/E-plus-main/recount.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/a47660fd6e62b20189223073414177dce0fcf9cc/external-review/external-follow-up-audit/runs/E-plus-main/recount.jsonl)
- [`runs/E-plus-display/display.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/a47660fd6e62b20189223073414177dce0fcf9cc/external-review/external-follow-up-audit/runs/E-plus-display/display.jsonl)

## First step

Trace T11.in_sample through src/cleverly/_support_rows.py lines 483–503 and 3344–3390, _inference_status.py lines 707–749 and inference/cluster.py lines 1221–1259. Preserve the patient-average population target and the distinction between sampled sites and a population of sites.

## Acceptance criteria

- Qualify support where site composition can make uncertainty unreliable. Explain what a user can conclude about a population of sites, including when response types are absent. Keep the existing size and study qualifications.
- Independently validate the population interval under unequal and equal sizes, varying counts, rare and common response patterns and a constant-effect control. Track issuance, support, failed fits and warnings alongside conditional and overall results.
- Preserve the 13-site convergence holds. Retain distinct checks for cluster assignment, arm concentration and imbalance. Do not rely on a change to the numerical count floor alone.
