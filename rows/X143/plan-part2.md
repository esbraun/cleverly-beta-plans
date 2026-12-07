# X143 part 2 plan: X181-F4, balance over time at 100k (rev 1)

Finding: X181-F4 (major). On a longitudinal fit (harness `longitudinal` law, 5 nodes, 100
baseline plus 10 time-varying covariates per node, n = 100k, L0 learners, LTMLE always/never,
`n_folds=2`), `covariate_balance(result)` takes 141 s and +3.4 GB, and `plotting.balance(result)`
162 s. The finding closes when that cell runs in under 30 s and under 1 GB above the
pre-call level (`audit-evidence-X181.md`). The 37,145 table rows and every value in them stay
as they are.

## 0. Base and profile

This work builds on X177's cleverly-tmle #1046 (branch `claude/x177-f4`). That PR changes the
time bands' redraw path (per-arm GEMMs) and moves `_WORK_CAP`, `_WORK_PER_DRAW` and `_WORK_RATE`
into `_balance_time_bands.py`. Branch `claude/x143-part2` starts at `c2677cb7`. The PR opens
against main after #1046 merges, rebased onto it if needed.

The cProfile at n = 20k on `c2677cb7` (one BLAS thread) shows 24 s in all, which grows about
linearly in n:

| part | s | what |
| --- | ---: | --- |
| `balance_time._cells` | 14.6 | 10.1 s own time: full-length boolean masks (`inside`, `group`, `first`, `rest`, `both`, `finite`) built per stratum, group and covariate, about 149k times; 2.9 s in 148,580 `_weighted_moments` calls |
| `time_bands` | 8.9 | `_normal` (the reference this fit takes, "normal_large") 7.4 s: `null_form` 7.4 s, of which `_influence_at` 5.0 s (248 calls) |
| `_sources` | 1.4 | per-layer `column_stack` and masks |

At 100k that is about 120 s. To get under 30 s, the whole call must be at least 5x faster, so
both `_cells` and the bands need work.

The memory hypothesis, to be confirmed by a `tracemalloc` snapshot at peak before coding:
`_sources` builds every layer's `matrix` (stratum rows x covariates sharing a finite mask) for
all exposures, and `every` keeps them all alive until the bands finish. Summed over strata that
is n x C floats per exposure, about 20 x 100k x 150 x 8 B = 2.4 GB at 100k. `null_form`'s blocks
add the rest: `mean`, `observed` and one `at` per arm, n x block each.

## 1. `_cells`: index once, reduce over covariates in blocks

For each exposure:

1. Compute `read`'s row indices once. Sort them by stratum code with a stable sort, so each
   stratum is a contiguous run of row indices in ascending row order. Then, within a stratum,
   take the reference and each compared group as index arrays (`np.flatnonzero` on the stratum's
   short group vector). There are no full-length masks per stratum, group or covariate any more.
2. Group the exposure's covariates by node, since they share most finite masks. For each
   (stratum, group) pair, gather the covariate block `X[idx, cols]` for the covariates finite on
   every one of its rows. Gather it in Fortran order, so each column is contiguous, and compute
   the four weighted moment sets per column with column reductions in the same operation order
   as `_weighted_moments`: total, mean, divisor and variance. A covariate with a missing value on
   that pair's rows takes the per-covariate path on its finite subset of the indices.
3. The person-time sums use the same index sets (`base[idx].sum()`), and the union of the two
   index arrays is merged sorted, so the order of terms matches `base[both]`.

Correctness contract: every row of the table is equal to the old one, and bitwise equality is
the aim. Two things can break it. (a) numpy's column reduction on a Fortran-ordered block must
sum each contiguous column the same way as the 1-D `np.sum`; a test pins that on the fixtures.
(b) If some platform changes the order of a reduction, the fallback contract is an absolute
difference of at most 1e-12 times the column's scale, with no change in any `finding`. The
frozen copy of the old `_cells` in the tests is the oracle, as `_dense_classes_separate` was in
part 1.

## 2. The time bands: build each layer when it is read, and compute the influence once

1. `_sources` keeps, per layer, only what the family count needs: `keys`, `eligible`
   (`constant` from `np.ptp` on the gathered block, which is then released), `local`, the
   treatment codes and the stratum's row indices. The layout (`BalanceLayout`, with its matrix)
   is built per layer at the point of use, in `_normal` and in `stratum_null_draws`, and dropped
   after the layer. `_expected_counts` reads the stratum law and the contrasts, not the matrix,
   and gets them from a light record. The `per_draw` work estimate reads `n` and `rows`, which
   the record keeps, so the work cap and the choice of reference do not change.
2. `null_form` calls `_influence_at` twice for each arm and block: once for the mean and once
   for the squared deviations. It will compute `at` once per arm and block, keep the arms' blocks
   (the arm count times block memory, with the block sized so that the arms together stay within
   today's `_BLOCK` budget), and run both passes from them. The arithmetic and the order of
   operations stay the same, so `se` and `centre` are bitwise unchanged.
3. If 1 and 2 leave the bands above about a third of the 30 s budget at 100k, `_influence_at`
   gets the hoisted per-arm terms (`n * omega / total`, `factor`) computed once per contrast
   instead of once per block. This changes no operation order.

The redraw path (`stratum_null_draws`) gets item 1 only. #1046 owns its arithmetic.

## 3. Tests

- A frozen copy of the old `_cells` and `null_form` in a test support module, compared field
  by field on: the longitudinal fixtures; a law with missing covariate values in some strata;
  a three-level node; a weighted fit; a clustered fit (the normal reference with cross terms);
  and a fit that takes the redraw reference. Bitwise per section 1.
- A work guard for `_cells`: the number of full-length (n) boolean arrays allocated per exposure
  is O(1), counted by a monkeypatched recorder on `np.flatnonzero` or the stratum split. A
  mutation (a per-covariate mask) must fail it.
- A memory guard for the bands: `_sources` keeps no layout matrix (checked on the records), and
  `_normal` builds each layout once.
- The existing balance-over-time and time-band tests and the X177 tests pass unchanged.

## 4. Measurement (acceptance)

The X181 probe `p03_scale.py long_balance_split` and `long`, on the same machine class, unloaded,
one BLAS thread, against `c2677cb7` (the #1046 head) as the baseline:

| cell | acceptance |
| --- | --- |
| `covariate_balance(result)`, LTMLE n = 100k, p = 100 | under 30 s; peak above the pre-call level under 1 GB |
| `plotting.balance(result)`, same | under 30 s; under 1 GB |
| same at n = 20k | not slower than baseline (reading, paired, 3 reps) |
| point `covariate_balance`, 100k x 100 (X181 reading 11.7 s, 0.88 GB) | not slower than baseline |

Results go to `rows/X143/evidence/part2/`.

## 5. Studies

No study reads the balance-over-time cost path, and the table values are unchanged. Before the
PR, I'll check whether any validation study's artifacts read `covariate_balance` over time (by
searching `tests/studies/` and the validation grid). If one does, the PR states "study moved:
none" backed by the bitwise test, or regenerates the study if anything moved.

## 6. Risks

- The redraw path's memory moves with item 2.1 too. #1046's batch rule reads `lay.n` and the
  GEMM columns, which the light record keeps.
- If the bitwise contract fails on the CI platform for the column reductions, use the fallback
  contract in section 1 (b). Findings must not flip on any fixture.
