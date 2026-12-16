# X142 part 2 plan: the binned density's hazard table, filled in row blocks

Rev 1, 2026-12-16. Comparison plan under the scaling
[review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md).
Owner: X142 thread. Baseline: cleverly-tmle main `69c0b783` (after part 1, #1184).
Evidence: [audit-evidence-X156.md](audit-evidence-X156.md),
[audit-evidence-X136.md](audit-evidence-X136.md).

## 1. What is slow and what is large

Every density-route fit (a continuous treatment's binned density: point shifts, dose curves, MSMs,
`ratio="density"`) builds, per fold, the pooled hazard table of `_long_expansion`
(`src/cleverly/learners/density.py:1545`): one record per unit and bin up to its own,
`R = sum_i (min(b_i, K - 1) + 1)` records by `p + K` columns (dense route).

- **Time.** The covariate block is filled column by column,
  `np.take(covariates[:, j], rows, out=design[:, j])`. Each write is strided by the row width of a
  C-order table, so it touches a new cache line per element. Measured on main (cProfile,
  harness point law, `ratio="density"`, L0): at 10k x 100 (355 encoded columns), default bins,
  32.1 of 35.7 s are in `_long_expansion` (X156); at 30k, `density_bins=17`, 45.3 of 51.0 s
  (this plan's pilot, `part2-pilot/`). At R0 (100k, 17 bins) X156 measured 204 s of overhead in a
  210 s fit.
- **Memory.** The table is held once (the comment at line 1573: stacking held it twice, fixed
  earlier). Measured with tracemalloc around each fold (pilot, 20k x 100, 10 bins, logistic):
  the table is +11.4 designs of X, the learner fit adds 0.5, and the fit's peak is 13.8. So the
  peak is the table itself: `8 R (p + K)` bytes, about `n (K + 1) / 2 (p + K) 8` per fold.

## 2. The change (bitwise-preserving)

`_long_expansion`'s dense branch fills the table in row blocks of
`m = max(1024, floor(2^22 / (p + width)))` records (32 MB per block at most):

```
design[s:e, :p] = covariates[rows[s:e]]          # contiguous row writes
design[s:e, p] = index[s:e]
design[s:e, p + 1 :] = index[s:e, None] == arange(1, width)   # bool to float: 0.0 / 1.0
```

Every entry gets the value it gets now (`np.take` and fancy indexing copy the same float64s;
`np.equal(..., casting="unsafe")` into float writes 0.0 and 1.0, as the bool assignment does),
so the table is `np.array_equal` to the current one, and every fit and estimate is unchanged
bit for bit. The block temporary is `m x p` floats (at most 32 MB), freed per block. The sparse
branch (`_long_sparse`) and `index_only` keep their paths; `index_only` takes the same row-block
fill with `width = 1`.

## 3. What stays large, and why

The table is the method: a pooled hazard regression is fitted on `R` records, and a learner
needs them as one matrix. At R0 the largest bin count the existing guard admits (17) holds 6.9 GB,
21 designs (X156), over the audit's 3 GB / 8-designs memory line. No result-preserving change
shrinks it: float32 changes the fit; feeding records in chunks needs an out-of-core learner,
which the library does not ship (nuisance learners are the user's, Eric 11-29). The density route
is not the default for a dose policy (the classifier route is, and passes R0 at 3.2 designs,
X156), and the guard refuses a table over the available memory before any learner and names the
largest affordable `density_bins`. This plan therefore leaves the memory as stated, and records
it in the fix table as the route's inherent cost. Letting a user's `max_memory_bytes` budget
cover the table (X136's note: X136 B3 refuses a budget on continuous treatments because the table
is not modelled) is a feature that shares 9z's dependency on X95 (the curve's study route refuses
`max_memory_bytes`); it is planned with 9z, not here.

## 4. Alternatives considered

- `covariates[rows]` in one call: a second table-sized temporary (the reason the column loop
  exists).
- `np.take(covariates, rows, axis=0, out=design[:, :p])`: `out` must be contiguous; a column slice
  of the table is not.
- Building the table in F order: changes the learner's input layout (sklearn copies or not
  depending on the solver), so results could move at rounding; rejected.

## 5. Fixtures and acceptance

Same machine (4 cores), seeds and dependency versions; baseline `69c0b783` against the candidate;
paired, alternating (A B B A) where a cell is under 2 minutes, else one each.

| cell | entry | n | p | bins | measure |
| --- | --- | --- | --- | --- | --- |
| E-30 | `_long_expansion` alone on the pilot's arrays (66k training rows, 355 columns, 34 hazards) | | | | wall, peak |
| D-30 | point MTP, `ratio="density"`, harness point law, L0 (X156's profile script) | 30k | 100 | 17 | wall, `_long_expansion` share |
| D-R0 | X156's R0-den17 harness cell (`rows/X142/X156-scale/specs/`) | 100k | 100 | 17 | wall, overhead, peak |

Acceptance, fixed now:

- **Equivalence:** `np.array_equal` of the table, target and source rows against the current code
  on every unit fixture; the D-30 estimate, SE and every reported value equal the baseline
  exactly.
- **Time:** `_long_expansion` at least 4x faster on E-30 (pilot: 12.0 to 1.7 s); D-R0 overhead at
  most 0.5x the baseline's (X156: 204 s).
- **Memory:** D-R0 peak at most the baseline's plus 64 MB (the block temporary).

## 6. Tests

- Equality with a reference copy of the column-wise fill: dense with `index_only` false and true,
  a block boundary inside a unit's records, fewer records than one block, a unit in the last bin
  (`min(b_i, K - 1)` capping), and an empty fold.
- A mutation control: an off-by-one block end (`s:e - 1`) fails the equality test.
- Memory: tracemalloc peak of `_long_expansion` at most the table plus the bound on one block plus
  the index arrays (the `rows`, `offsets`, `index` int64 arrays), at a fixture of about 200 MB.

## 7. Studies

The table is bitwise identical, so nothing a study reads moves: study moved: none.

## 8. Rollback

If equality fails on any fixture, keep the column loop. The time target missing alone ships the
change (it is exact) and records the measured gain.
