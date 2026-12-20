# X222 Require positive evidence for G46 learned treatment rows

Priority audit row · S3 · [EFA-039, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit-findings.md#L1853) · fix

## Evidence

The two point rows cite a known-oracle mutation. Passing means that the control detected bias. A forced point-only status reads supported, while the ordinary interval status reads experimental. There is no demonstrated public-fit interval defect.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-verified.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit/D-verified.md)
- [`runs/D-3/cases.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit/runs/D-3/cases.md)
- [`runs/evidence/point-scope.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit/runs/evidence/point-scope.jsonl)

## First step

Compare the learned-treatment and known-censoring keys in _support_rows.py lines 7451–7503 with the long-horizon property roles and actual nuisance mechanisms.

## Acceptance criteria

- Keep the mutation as a necessity control. Require matching positive evidence to license the point configuration or leave it experimental.
- Check both TMLE and SDR, the supplied-mechanism positives and the ordinary interval classification. Reject negative controls as sole licensing evidence.
