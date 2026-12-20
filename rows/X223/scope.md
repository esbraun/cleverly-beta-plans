# X223 Resolve the remaining G30 iterative hazard citation

Priority audit row · S3 · [EFA-040, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit-findings.md#L1887) · fix

## Evidence

X182-F2 named the missing per-horizon case. A broader stem now matches a one-step fit. The primary hazard study covers the iterative configuration.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-verified.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit/D-verified.md)
- [`runs/D-3/cases.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit/runs/D-3/cases.md)

## First step

Inspect the two study slugs in _support_rows.py lines 5652–5669 and the algorithm selection in point_survival_curve_properties.py.

## Acceptance criteria

- Retain valid primary support. Remove the secondary citation and stale case or link matching evidence.
- Verify each claimed source separately for the relevant target and algorithm. Distinguish weighted, clustered and one-step controls. Preserve the primary band citation.
