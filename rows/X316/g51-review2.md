Merge after fixes. 0 blocker, 0 major, 0 minor, 0 nit.

# X316 G51 repeat implementation and statistical claims review

Reviewed Blocker 1 and its remediation in `rows/X316/g51-review.md` at plans `87e5f5c1f0cc1dfb5e49d66bea3c45eadbcf8fc5`. Scope is the single library commit `9c5b9cd11804e99434a8da2ec7d2a375c5ed17f8` against its parent.

## Verified, no finding

- Blocker 1 is closed. In `docs/examples/discharge-to-readmission.ipynb`, cell `estimate-reading`, the ordinary interval discussion now includes readmission model accuracy. It warns that correct treatment and dropout models can still leave an unreliable standard error. The correction can reduce bias, with no ranking or coverage guarantee. The guide explains how estimated probabilities can split a true level set. Raising a combined probability below 0.01 lowers its inverse weight, so the correction can leave residual bias. The limit matches the displayed summary.
- An independent comparison detected both old guarantees and the broken heading in the parent. Both claims are gone and all four notebook links into the survival fitting and reading output guides match headings at the fix. The new target is `#when-a-survival-model-is-wrong`.
- Parsed notebook JSON matched exactly after excluding only the source of that Markdown cell. Code, outputs, execution counts and metadata are unchanged, preserving both gated execution digests in `tests/notebooks.py`. No restamp is needed. No learner, estimator, gate, exemption or study changed.

## Findings

None. The row owner still needs to account for the targeted slow notebook check under `CLAUDE.md` lines 90?91. This focused review did not run refits, studies or the final row-wide documentation checks.
