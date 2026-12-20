# X227 Distinguish adjacent dose support thresholds in reasons

Priority audit row · S4 · [EFA-044, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit-findings.md#L2047) · fix

## Evidence

The eligibility test distinguishes these inputs, but the displayed comparison claims that 60 is below 60. X215 addresses the description of evidence, a separate issue.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`R-policy-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit/R-policy-results.md)
- [`runs/R-policy/floor.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit/runs/R-policy/floor.jsonl)

## First step

Compare the formatting and numerical branch in estimators/dose_response.py lines 1260–1265 and the band reasons at 1767–1776.

## Acceptance criteria

- Show enough precision for a true, readable comparison in both pair and band reasons.
- Test the adjacent floats on each side, equality and an ordinary smaller value. Preserve eligibility, thresholds, estimates and interval values.
