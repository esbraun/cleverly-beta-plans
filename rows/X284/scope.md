# X284 Explain clustered survival evidence and degrees of freedom

Priority audit row · S3 · [EFA-101, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/1cf74d377ae03676b728c61bbbae41751b0ffdc0/external-review/external-follow-up-audit-findings.md#L4409) · fix

## Evidence

The G16 and both G31 clustered paths deny any measurement below 40 clusters. Three checks measured arm 0 at visit 5 with 25 clusters. The reason gives J minus two, or 23, while the estimates use 19.773599 or 21.270720. All 45 intervals remain experimental.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-survival-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/1cf74d377ae03676b728c61bbbae41751b0ffdc0/external-review/external-follow-up-audit/D-survival-results.md)
- [`reviews/D-survival-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/1cf74d377ae03676b728c61bbbae41751b0ffdc0/external-review/external-follow-up-audit/reviews/D-survival-challenge.md)
- [`runs/evidence/survival-scope.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/1cf74d377ae03676b728c61bbbae41751b0ffdc0/external-review/external-follow-up-audit/runs/evidence/survival-scope.jsonl)
- [`runs/evidence/survival-scope-review.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/1cf74d377ae03676b728c61bbbae41751b0ffdc0/external-review/external-follow-up-audit/runs/evidence/survival-scope-review.jsonl)

## First step

Trace _inference_status.py:1524–1563 and _support.py:3486–3502 against the measured target and actual effective degrees of freedom.

## Acceptance criteria

- Distinguish missing eligibility floors from absence of studies. Preserve the conservative status without inferring a new threshold from 25 clusters.
- Compare the reason to the effective degrees of freedom for each arm and contrast on all three paths. Include a measured arm-0 risk and an unmeasured target.
- Retain the existing intervals and test the displayed explanation wherever the reason appears.
