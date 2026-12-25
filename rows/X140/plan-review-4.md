**Verdict: amend then implement.**

# X140 plan review 4

Plan: `rows/X140/plan.md` rev 4 (plans commit `39385be2`, compared with rev 3 at `a6519d74`). Code: cleverly-tmle `eccc61e2`. Scope: the exact trial score (B1, B2), the pass-at-a-time path, the self-check, and the numbers, tests and limits of part B. Part A and B3 were cleared before and were not reviewed again.

**Counts:** blocker 0, major 1, minor 3, nit 1.

The bit-equality claim holds. I found no wrong bit by reading or by running. B1, B2, B3 and the path may be built as written. Finding 1 must be settled before the acceptance runs, because it can drop a correct part B. The other findings are edits to the text and the test table.

## Findings of review 3

| finding | state |
| --- | --- |
| 1, the reduced solve can end at another solution | closed. The approximate score and the band are gone, and the trial risk is today's in every run below |
| 2, an aliased move and another column's status | moot. No score is shared |
| 3, two test edits missing | closed. Both are named |
| 4, two rule details | moot. The band is gone, and a rescoring skips the trial already built |
| 5, the margin of the limits | closed for the cells with an estimate. B-wide has none (finding 1) |
| 6 and 7, comments and warning scopes of B3 | closed |

## Checks

### By reading, operation by operation

| operation | result |
| --- | --- |
| Score mean and scale mean | equal. Both run over n numbers in the shipped shape |
| Rows left out of the score | exact zeros in both. The one exception needs a survival below about 1e-308, where the shipped score is NaN. The self-check would then see two different risks. Not run |
| Scale row over nodes | equal with the padding. The shipped array was C-ordered in all 8,619 blocks I recorded |
| Row blocks over a subset of rows | equal. All work inside a block is per row, so other block borders change nothing |
| Largest covariate of the difference step | equal. The other level and the later nodes have a zero step, and every row stays |
| Running products and sums over nodes | equal. They run in node order, so a cut at t changes no earlier term |
| Censoring design | equal. Each node gives the product the same matrix, with the same shape and column order |
| Loss | equal. It is one sum over the shipped `(n, T)` array, in the clipped or the plain form |
| Penalty | equal. The shipped sum already stops at t |

### By running

I compared the risk, the iteration count and `converged` of every trial with `position()`. In all, 15,653 trials ran and none differed. The table lists the designs. 180 of the trials needed the fallback.

| design | trials | not equal |
| --- | ---: | ---: |
| heavy tail, near copies, T 16 with horizon 9 and T 8 with horizon 5 | 2,859 | 0 |
| heavy tail, no copies, T 17, horizon 16 | 2,958 | 0 |
| affine copy, n 4,097 (one row past a block), T 17, horizon 8, coefficients times 6 | 366 | 0 |
| nobody censored at nodes 1 to 5, 8 and 9; T 17; near copies at 1e-6 | 2,161 | 0 |
| nearly everyone censored at the last node | 1,511 | 0 |
| n 8,193 and T 9, all scored on one thread | 184 | 0 |
| lognormal weights (sigma 4), 30% of them zero | 162 | 0 |
| 3% treated, with the same weights | 479 | 0 |
| three outer folds, T 16 | 903 | 0 |
| T 120, horizons 60 and 100 | 352 | 0 |
| a selection fold with no training row in one arm | 1,014 | 0 |
| three of these designs without the AVX-512 code of NumPy and with the Haswell BLAS kernels | 2,443 | 0 |
| n 8,193 and 4,096 on 4 BLAS threads | 261 | 0 |

| other check | result |
| --- | --- |
| Mutation: no node padding | breaks the test: 10 of 1,072 trials on one design, 62 of 793 on another |
| Mutation: the baseline product shared between nodes | breaks the test: 186 of 1,103 trials |
| The other four mutations | not run. By reading, each one changes the risk. Review 3 measured the dropped rows |
| A pass-at-a-time path written from the plan text, against the shipped path, 6 whole fits | same moves, restarts, `cv_risk`, training risks, selection, counts and estimates, bit for bit |
| The same, with every trial risk moved up by one unit in the last place | same result. The rescoring works |
| `test_survival_ctmle.py` and `test_survival_ctmle_blocked.py` on that path, unedited | pass |
| `test_survival_ctmle_memory_guard.py` on that path, unedited | passes |
| `test_survival_ctmle_retention.py`, unedited | 3 tests fail: 2 are edits the plan names, one is not (finding 3) |
| `test_survival_ctmle_planned_work.py`, unedited | the build bound fails in 6 cases, as the plan says |
| `exact_big.py`, n 50,000, horizon 10, 31 terms, rerun | 2.19 s shipped, 0.26 s and 0.22 s exact. The plan says 2.24, 0.25 and 0.20 |
| `exact_cost.py`, rerun | B-uncensored 0.36, B-overlap 0.41, B-small 0.63. The plan says 0.36, 0.42 and 0.60 |
| Total of 2,800 to 3,600 core-hours at w 100 | supported by the stated ratios |

## Findings

### 1. Major: the B-wide limit is not defined, and a correct build can fail it

**Where.** Section 5, row B-wide: "seconds per trial, Newton and one shipped solve included, at most 0.35".

**Evidence.** The cell does not say how many of the 40 trials are censoring moves. It does not say whether the 40 trials are per horizon, or whether the three horizons share their Newton fits. The ratio depends on both, because B3 saves only about a fifth of a Newton fit. I measured the parts at n 100,000, T 20 and 31 censoring terms:

- a shipped trial takes 4.6 to 4.9 s and an exact one 0.30 to 0.86 s;
- a censoring fit with 50 columns takes 10.9 s today. One sweep a step takes 6.6 s plus the aliasing pass, about 0.82 of today;
- a treatment fit takes 0.05 to 0.27 s.

These parts give:

| reading of the cell | ratio |
| --- | ---: |
| 20 censoring and 20 treatment trials, fits shared by three horizons | 0.33 |
| the same, one horizon at a time | 0.51 |
| 40 censoring trials, fits shared by three horizons | 0.44 |
| 40 censoring trials, one horizon at a time | 0.61 |

So three of the four readings fail the limit with a build that does all the plan promises. The best one passes by 6%. Section 5 also says that a failed primary limit drops the part and that limits do not move. Section 2 has no estimate for this cell, so the sentence "plus 28 to 39%" does not cover it.

**Fix.** Before any candidate run, state the mix of moves, the trials per horizon, the accepted treatment terms and the sharing of fits. Set the limit from the ratio of that reading plus the usual margin. For 20 and 20 with shared fits that is about 0.45. A simpler choice is to put the limit on build, solve and score alone, for example 0.25, and to report the Newton ratio beside it.

### 2. Minor: the memory test cannot pass as written

**Where.** Section 4, the test on a trial's traced peak at T 40 and horizon 5.

**Evidence.** The limit is the ratio of cells, 5 of 80, within a factor of two. I measured n-vectors at n 20,000 and 100,000 with 3 terms:

| call | peak |
| --- | ---: |
| `position()` | 883 |
| limit of the test | 110 |
| first trial of a pass | 306 |
| later treatment move | 37 to 48 |
| later censoring move | 131 |

The censoring design has one column per fitted node of the whole panel, 39 here, and the shipped steps copy it. B2 needs that shape for the bits, so the design does not shrink with the horizon.

**Fix.** Ask for a later trial below a quarter of `position()`, and for the first trial of a pass below half. Keep the statement that no `(n, T, L)` array is made. Name the design in the memory paragraph under "Records", beside the loss cells.

### 3. Minor: one retention assertion fails by design and is not named

**Where.** Section 4, row `test_survival_ctmle_retention.py`.

**Evidence.** `test_a_rule_the_retention_does_not_follow_gets_rebuilt_positions` collects the keys that reach `position()` twice, and asserts `any(n_steps > 0 for _, n_steps in twice)`. On the new path a losing trial never reaches `position()` in its pass, so `twice` is empty and the assertion fails. It also contradicts the new assertion of the same row, that no key reaches `position()` twice in a pass. The assertion `rebuilt > 0` still holds, but such a position is now built for the first time.

**Fix.** Name the edit: assert that some accepted key with a restart was not its pass's first minimum and was built by `position()` when the rule asked for it. Say in the docstring of `rebuilt` that it counts the positions built at acceptance because the pass had not kept them.

### 4. Minor: a fallback trial that wins its pass

**Where.** Section 3, B1 (last sentence) and "Winner and self-check".

**Evidence.** A trial that needs the fallback is scored by `position()`. If it is also the best of the pass, the text then builds the best trial by `position()` a second time. That breaks the new test "no key reaches `position()` twice in a pass". The result would still be right.

**Fix.** State that the best fallback position so far is kept until the pass ends, and that the winner is not built again when it is that one. The bound on live positions still holds; I ran that test with this rule.

### 5. Nit: small details for the implementer

- When a node indicator is not an active column, overwriting must skip it, and the other columns' positions must follow the active flags.
- The cut inputs also need `observed` set to zero, and `q`, `empty` and `full` cut to level a.
- Copy the cut logits into a C-ordered array. A view with strides may take another code path in NumPy on some machines. On this one it gave the same bits.
- `_PathCounts` needs a default for `full`, because a retention test builds it from three numbers.

## Not checked

- No acceptance cell was run end to end. The ratios of finding 1 are sums of measured parts, not a run of B-wide.
- B-main, B-large and B-redundant were not priced again.
- No platform other than x86-64 was tried. A run without AVX-512 on the same machine stands in for an older processor.
- Part A, B3 and the documentation list were not read again.
- The memory guard's grid was not run on the new path beyond its unit tests.

## Remediation (plan rev 5)

| finding | answer |
| --- | --- |
| 1 | Accepted, by the simpler choice: B-wide limits build, solve and score to 0.25 and a censoring fit to 0.90, each with its mix, terms and horizons stated |
| 2 | Accepted: the limits are a quarter and a half, and the memory paragraph names the design |
| 3 | Accepted: the edit is named and `rebuilt` is defined |
| 4 | Accepted: the best fallback position is kept and not built again |
| 5 | Accepted: all four details are in section 3 |
