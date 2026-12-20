# X226 Correct the switched-variance contrast references

Priority audit row · S3 · [EFA-043, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit-findings.md#L2004) · docs

## Evidence

The switched variance section names two functions as attributes of cleverly.inference. Both exist in its results module and neither appears in the indexed public API.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`R-policy-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit/R-policy-results.md)
- [`runs/R-policy/imports.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/2b5193422aac59075c59189510da6573c653176d/external-review/external-follow-up-audit/runs/R-policy/imports.jsonl)

## First step

Check docs/technical-reference/continuous-time-survival.md lines 352–356 against the package exports.

## Acceptance criteria

- Use available result methods or accurately describe the lower-level path and scope. Retain the switched-variance restriction.
- Test the documented names from a clean import and reconcile the object index. Do not expand the API solely to repair this reference.
