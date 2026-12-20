# X225 Preserve mediation support through contrast helpers

Priority audit row · S3 · [EFA-042, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit-findings.md#L1923) · fix

## Evidence

The documented lower-level functions bypass an eligibility check when records lack a row identifier. They can upgrade an unmeasured mediation quantity even when the corresponding result method correctly returns experimental. These helpers are outside the indexed public API.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`R-policy-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit/R-policy-results.md)
- [`reviews/R-mediation.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit/reviews/R-mediation.md)
- [`runs/R-policy/medscope.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit/runs/R-policy/medscope.jsonl)

## First step

Follow combine_support in inference/results.py and _support.py lines 294–311 for derived inputs with no row.

## Acceptance criteria

- Carry enough context to preserve the support decision or fall back to experimental when evidence cannot be established.
- Test natural ratios without Z, odds, smooth transforms and the measured interventional ratio control. Compare numbers and reasons with result methods.
