Needs another review

0 blockers, 1 major, 1 minor, 0 nits

Reviewed X296 plan rev 2 and scope against 6a08da3da...c5ab5374ce15e0b22b11b43e04c5025cf2d09f62. Also inspected the additive shared test changes through a4ebd8a405d44b5c04aabfaaa9673a78485e0e00. This is a source review. The row thread reported a passing docs impact check. Cloud runtime, mutation, provenance, plot and sweep checks remain pending.

## Verified, no finding

- Fold indices from Folds are ascending, so using them directly preserves the old mask order. Node indices retain only training rows at risk. Missing outcomes still affect the cell. Policies bind the observed dose. Joint levels, right-continuous ties, support classification, R-D4 precedence and stage order are preserved.
- Theorem fits of declared bases skip all sorted support. Default solves and replay use all continuous columns. Appendix prefix counts include the cell. Solve, evaluation and two-pass diagnostic scopes release working dictionaries between folds. The memory guard adds one fold's support, one bounded digest chunk and resident digests, with cache decisions per candidate and horizon multiplicities per included node.
- Private rows and observed history share references. Shape, dtype, index and requested-column checks protect reconstruction. Loading restores index flags without replacing digests. The persistence validator is unchanged.
- Direct tests measure distinct buffers and check live support, including the declared sieve case. Persistence tests check alias edits, both serialization paths, eager parity and actual calls. Guard tests isolate the support increment and preserve refusal and calibration assertions. These shared edits are necessary and add no exemptions, lowered thresholds, red-cell acceptance or altered labels.
- No new nuisance tracking or learner implementation, plot kind, assessment path, public method, study gate or evidence change. The two documentation waivers match the capability and refusal pages. The four study classifications are reasonable conditional on numerical verification. The registered direct appendix comparison is a point arm. The identified policy issue below does not by itself imply a study rerun.

## Findings

### Major M1. Weighted policy appendix reduction is unverified after a stride change

At src/cleverly/riesz/direct.py:517–519 and src/cleverly/riesz/_moments.py:453 a policy passes the sliced intervention start directly to the weighted reduction. With a declared Linear basis on dose and an intercept-only start, the old helper produced a strided column of ones from a wider matrix. The new helper produces contiguous ones. This changes the stride entering the numerical kernel and can change summation order with nonuniform weights. Arm and node paths multiply by the scalar cell and already produce a fresh array. The policy fixture at tests/unit/test_riesz_persistence.py:508–522 uses unit weights and a wider start. It cannot establish the promised reduction identity here. No numerical discrepancy has yet been measured.

Add a nonuniform weighted shifted policy with a one-column start and compare the accumulated low moment, loading path and final fit to the eager full helper. Include a block long enough for vectorized summation and weights spanning several magnitudes. Check the compact and reference strides as a control. If the sums differ, preserve the prior reduction path for the narrow policy start without sorting unused supports, and account for any extra live workspace. For the intercept-only case, a shared block of ones sliced at the old leading dimension can replace the intervention history gather entirely. Price its backing store if used. Recheck the wider weighted prefix as well.

### Minor m1. Column classification wording

At src/cleverly/riesz/dictionary.py:10–13 and 398–399 a column with three eligible values but only two in one fold is described as categorical in that fold. Both planners keep it continuous. Describe classification on the whole point sample or the node's eligible rows and distinguish the outer training rows used for ECDFs and categorical levels.

## Cloud mutation checks

Use an isolated checkout for each mutation. Require a clean baseline and an assertion failure attributable to the mutation, then restore the original code.

1. Make _Knots._column sort the whole observed column in place of the indexed gather, using a detached copy. The declared payload test must fail its sorted training-vector equality and the paired regimen case must detect the excluded extreme.
2. Omit the observed-column digest comparison while keeping the row check. Both variants of test_support_round_trip_and_mutation must fail on changed training values, including edits made before serialization.
3. Return zero support bytes in fold_size while leaving digests intact. The binding point preview difference must fall from 51,840 to zero and the repeated preview checks must fail for positive support.


## Remediation through 8bdf35b659df364c51fd4b440340cf785a7e6fbe

| Finding | Decision | Change | Verification |
| --- | --- | --- | --- |
| M1 | Adopted | Preserve the intervention start row stride for every truncated policy prefix. Share a read-only intercept across policies. Price the underlying arrays for the two disjoint blocks that can overlap, including the synthetic maximum. | Added two weighted policy comparisons for block strides, low moments, fitted records and work counts. Guard tests pin the backing allocation. GCP checks pending. |
| m1 | Adopted | Describe whole-sample and at-risk classification separately from the outer training support in dictionary.py. | Inspect the module and field descriptions against both planners. |
