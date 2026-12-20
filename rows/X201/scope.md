# X201 Correct the selective trial outcome solver record

Priority audit row · S3 · [EFA-018, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/9ca15ba0d0e0826ac69bd1fe54384a9a8423e772/external-review/external-follow-up-audit-findings.md#L800) · docs

## Evidence

The S6 evidence and manifest name NNLS. At the recorded rerun commit `65a9ed7f`, the flexible outcome learner used `auto`, resolving to `cc_ls`. Constraining the weights during fitting and rescaling after NNLS give different predictions. This is separate from the trial status and numbers in X193.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`probes/B3/check_s6_weights_101.py`](https://github.com/esbraun/cleverly-beta-plans/blob/9ca15ba0d0e0826ac69bd1fe54384a9a8423e772/external-review/external-follow-up-audit/probes/B3/check_s6_weights_101.py)
- [`B3-continuation.md`](https://github.com/esbraun/cleverly-beta-plans/blob/9ca15ba0d0e0826ac69bd1fe54384a9a8423e772/external-review/external-follow-up-audit/B3-continuation.md)

## First step

Compare the historical constructors, cache key and solver at declaration and rerun. Trace both cells through `_atmle_laws.py:801–806`. Coordinate shared trial documentation with X193.

## Acceptance criteria

- Reconcile the method page, fixture replay note, study description and assertion of unchanged learners in the exception record. Preserve historical artifacts, exception ownership and the experimental designation. Link a correction for the manifest.
- Verify automatic versus explicit solvers on the identity design and check future provenance against the resolved setting. Do not infer a change in coverage or bias from this witness or regenerate registered results.
