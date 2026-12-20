# X232 Match CV-TMLE citations to the targeting scheme

Priority audit row · S3 · [EFA-049, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/2f95ca56298f0fa45a5a09c3cb995155829dc485/external-review/external-follow-up-audit-findings.md#L2210) · fix

## Evidence

The secondary source for T03.binary compares two fold-targeted estimators. Its binary scenario matches by name alone. The pooled construction still has its first study. This is a remaining citation problem from X182-F2. No incorrect estimate or coverage defect was established.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-fold-citation.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2f95ca56298f0fa45a5a09c3cb995155829dc485/external-review/external-follow-up-audit/D-fold-citation.md)
- [`runs/D-2/links.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/2f95ca56298f0fa45a5a09c3cb995155829dc485/external-review/external-follow-up-audit/runs/D-2/links.jsonl)

## First step

Compare src/cleverly/_support_rows.py lines 376–390 with tests/studies/support_cases.py lines 508–527. Trace both cases through the actual targeting_scheme and cv_evaluation values in the registered fit and property adapter.

## Acceptance criteria

- Cite the pooled fold-evaluated construction on T03.binary. Remove the mismatched case and comment unless supported with actual evidence for that implementation. Keep T04 and its correct zEpid comparison.
- Check the public support evidence and the case mapping against the actual positive constructions. Include a swapped citation with the same scenario name and wrong targeting scheme. Verify the correct combinations still resolve.
