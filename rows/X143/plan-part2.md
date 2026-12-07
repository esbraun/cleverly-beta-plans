# X143 part 2 plan: X181-F4, balance over time at 100k (rev 2)

**Finding X181-F4 (major).** The cell is an LTMLE always/never fit with `n_folds=2` and L0
learners, on the harness `longitudinal` law: 5 nodes, 100 baseline covariates plus 10
time-varying per node, n = 100k. On it, `covariate_balance(result)` takes 141 s and +3.4 GB, and
`plotting.balance(result)` takes 162 s.

**Closes when:** that cell runs in under 30 s and under 1 GB above the pre-call level
(`audit-evidence-X181.md`). The 37,145 table rows stay, and so does every value in them, bitwise.

## 0. Base, profile, budget

This builds on X177's cleverly-tmle #1046, branch `claude/x177-f4`. #1046 changes the redraw
path (per-arm GEMMs) and moves `_WORK_CAP`, `_WORK_PER_DRAW` and `_WORK_RATE` into
`_balance_time_bands.py`. Branch `claude/x143-part2` starts at `c2677cb7`. The PR opens against
main after #1046 merges, and its branch is updated by merging main.

### Profile at n = 20k

On `c2677cb7`, one BLAS thread, cProfile: 24 s in all. Plan review 1 measured the parts again
without the profiler.

| part | s at 20k | what |
| --- | ---: | --- |
| `balance_time._cells` | 11.3 | full-length boolean masks (`inside`, `group`, `first`, `rest`, `both`, `finite`) built per stratum, group and covariate, about 149k times. 148,580 `_weighted_moments` calls. An n-length `base * stabilized` built for every row |
| `null_form`, 93 layers | 6.2 to 6.5 | `_influence_at` is called twice per arm and block; n x block temporaries that are mostly out of cache |
| `_sources` | 1.6 to 2.2 | per-stratum gathers to group finite masks, the `column_stack` and `layout` of every layer |
| `_moments`, `_centre` | about 0.5 | |

The time grows linearly in n, except for building the 37,145 table rows, which costs the same
at any n.

### Memory at 20k

Measured in review 1. There are 10 banded exposures: 5 confounding and 5 censoring. The 10
feedback exposures have no law and build no layer. Each banded exposure has 365 to 405 columns,
because the 100 baseline covariates encode to 355 columns. All the layer matrices stay alive in
`every` until the bands finish: 591 MB of the 605 MB live after `_sources`, so about 3.0 GB at
100k. `time_bands` peaks at about 877 MB at 20k.

### Budget per part

Measured at 20k on the acceptance machine, one BLAS thread. The linear parts are then checked
at 100k.

| part | 20k budget | 100k budget |
| --- | ---: | ---: |
| `_cells`, with the table rows | 2.0 s | 7 s |
| `null_form` over all layers | 1.8 s | 9 s |
| layer builds (`_sources` records and layouts) | 1.0 s | 5 s |
| everything else | 1.0 s | 4 s |
| total | 5.8 s | 25 s (5 s margin) |
| peak above the pre-call level | | 0.8 GB |

### Go/no-go prototype

The prototype is in `evidence/part2/prototype/`. It is a row-chunked `null_form` on one
synthetic 365-column layer with two arms, weighted, with uncentred columns of mixed scale. It
is bitwise equal to the current `null_form`, `se` and `centre`, at every chunk size tried:

| n | current | prototype, 512-row chunks |
| ---: | ---: | ---: |
| 20k | 1.0 to 1.2 s | 0.39 s |
| 100k | 5.7 to 5.9 s | 1.4 to 1.5 s |

Review 1's `_cells` prototype reproduced all 37,145 rows of the 20k fit bitwise in 1.78 s,
against 11.3 s now. Both parts are inside their budgets.

### If the 100k measurement misses 30 s

If every bitwise lever is in and the 100k cell still misses 30 s, I report the measured
numbers to the X181 thread, the audit owner. I then propose one of two options:
- a revised threshold;
- a closed-form null-form SE. `IF_i(a)` is quadratic in `x_ij`, so the variance reduces to
  weighted power sums. That gives up bitwise equality, so it needs a stated tolerance and a
  regeneration check of the study in section 5.

I do not adopt the closed form silently.

## 1. `_cells`: index once, reduce over covariates in blocks

For each exposure:

1. **Strata.** Take `read`'s row indices once and sort them by stratum code with a stable sort.
   Each stratum is then a contiguous run of row indices in ascending row order. In a stratum,
   `run[g == code]` and `run[g == reference]` are the group index arrays, and
   `run[(g == code) | (g == reference)]` is `both` in the old order. No full-length mask is
   built per stratum, group or covariate.
2. **Products.** Form `base * weight` and `base * stabilized` once per exposure, then gather
   them.
3. **Finite groups.** Gather each block of the exposure's covariate columns for a group's rows.
   Split the block's columns by finite pattern on those rows, using `np.isfinite`, so `±inf`
   counts as missing, as it does today.
4. **Complete columns.** The columns finite on every row of the group go through the block
   reducer:
   - The reducer reads an F-ordered gather (`np.asfortranarray`), capped at 2^22 elements per
     block.
   - It computes total, mean, divisor and variance with column reductions, in the same order of
     operations as `_weighted_moments`.
   - Review 1 checked that an axis-0 sum of an F-ordered block equals the 1-D `np.sum` of each
     column bitwise, from 1 to 100,000 rows and 1 to 365 columns.
   - The `spread <= 0` guard returns NaN for the variance per block, as `_weighted_moments`
     does. The spread depends only on the weights, which every column of the block shares.
5. **Other columns.** A column with a non-finite value on the group's rows takes the
   per-column path on its finite subset, which is today's `_moments` on a shorter index array.
   A column with no finite row is skipped for that pair, as today.
6. **Unit counts and person-time.** `n_units` and both person-time sums are cached by
   (stratum, group, finite pattern), so the covariates that share a pattern share one sum. Each
   sum is taken in `both` order.
7. **Row order.** Rows are emitted in today's order: stratum, then group code, then
   `exposure.covariates` order.
8. **Hand-off.** `_cells` hands the bands, per stratum, the covariate positions grouped by finite
   pattern on the stratum's rows, and a constant flag per column. The flag is `ptp == 0`,
   computed from the gathered block. The bands then never gather a column just to group it.

## 2. The time bands

### 2.1 Light layer records and layouts built at the point of use

`_sources` keeps a record per layer, not a `BalanceLayout`. Each record holds:
- `keys`, `eligible`, `local`, the treatment codes and the cluster codes;
- the stratum's row indices and the covariate positions;
- the column count and the contrasts.

`_expected_counts` reads the stratum law, the column count and the contrasts. The `per_draw`
work estimate and #1046's batch rule read `n`, `rows` and the GEMM column count, so `gemm_columns`
and `_columns` get a form that takes (arms, columns, contrasts) and not a layout. That is a
small signature change in #1046's code. It is made after #1046 merges, by merging main.

A helper `layout_of(record, exposure, base)` builds the layout with today's construction:
`np.column_stack` (C order), then `layout`. The layout must stay C-ordered, since `base @
matrix` and every later GEMV depend on the memory layout. The helper builds each layout once:
- in `_normal`, per layer, dropped after `null_form`;
- in `stratum_null_draws`, for the stratum's layers before the batch loop, dropped after the
  stratum.

Today's `layout` holds the stacked input and `matrix - centre` at once. Since `layout_of` owns
the fresh stack, it centres in place (`matrix -= centre`), which is elementwise and bitwise
equal.

### 2.2 `null_form`: row chunks, influence once, same reduction order

- `_blocks(columns, n)` stays exactly as it is. Review 1 found that a width-1 block reduces
  pairwise and a wider block row by row. Resizing blocks would therefore change which layers
  end in a width-1 block, and move their last bits.
- Within a block of width 2 or more, the rows are processed in chunks of 512. Per chunk, each
  arm's influence is computed once (`_influence_at` restricted to the chunk's rows: the same
  elementwise operations, with `_arm_weight`'s `rows=` from #1046). Both the mean and the
  squared deviations are taken from it.
- Each arm's column sums continue across chunks in row order:
  `np.add.reduce(np.concatenate([acc[None], chunk]), axis=0)`. That is the same sequential
  order as today's single `np.sum(axis=0)`. The arms are then added to `total` in arm order, as
  today.
- A width-1 block runs unchunked, with today's code.
- When an arm's score is positive on every row, `np.where(weight > 0, ...)` is skipped. Its
  values are then identical.
- The clustered path follows the same pattern:
  - The per-row residuals of each chunk go to `np.add.at(sums, codes[rows], residual)` in row
    order, which gives the same sums.
  - `residual**2` is summed with the same continuation.
  - `observed` is filled per chunk.
  - `not_psd` is unchanged.

### 2.3 `_moments`

`weighted @ (matrix - mean) ** 2` becomes `d = matrix - mean; np.square(d, out=d)`, then
`weighted @ d`. The values are identical, and it saves one full temporary.

### 2.4 The redraw path

Item 2.1 is the only change: layouts are built per stratum, before the batch loop, with today's
construction. #1046 owns the arithmetic. `test_balance_redraw_pass.py` is rerun after the merge
with main.

## 3. Tests

### The oracle

A frozen copy of today's `_cells`, `_sources` and `null_form` goes in a test support module. It
is compared positionally, row by row and field by field, bitwise, with `NaN` equal to `NaN`. The
comparison covers the table rows and the `NullForm` (`centre`, `se`, `not_psd`) of every layer,
not only the descriptive table, which drops `centre`, `p` and `finding`. It runs on:

- **The study's configurations** (section 5):
  - the clustered LBC law with `_NORMAL_FORM = "gated"`, so the clustered normal form runs with
    its cross term, and `p`, `low`, `high` and `finding` are compared;
  - a randomization-reference cell with a fixed seed.
- **The longitudinal fixtures**, sized so that the layout effects show:
  - groups of 8 to 128 rows and groups of over 128 rows;
  - column blocks of 2 columns or more;
  - one layer whose column count leaves a width-1 final block in `null_form`, at the fixture's
    n;
  - chunks: at least 3 chunks in a block, and a last chunk shorter than 512.
- **Missing-value witnesses:**
  - a covariate whose finite mask differs from its node's other covariates on one group only,
    so `n_units` and both person-time sums differ within the node;
  - a covariate non-finite on every row of one group in a compared stratum;
  - a `+inf` and a `-inf` value;
  - a singleton group, which takes the `spread <= 0` branch.
- **Other designs:** a three-level node, and a weighted fit.

### Mutation controls

The oracle must fail:
- on the reducer fed a C-ordered gather. A direct assertion also checks that the reducer's
  input is F-contiguous.
- on a per-node finite mask in place of a per-covariate one.
- on chunk sums restarted per chunk.
- on block widths changed as in review 1 finding 2.

### Work guard for `_cells`

A seam counter checks:
- the per-column fallback runs zero times on a NaN-free fixture, and exactly once per
  (pair, non-finite column) on the missing-value fixture;
- the count of full-length ufunc operands per exposure is the same on two fixtures that differ
  only in covariate count. An `ndarray` subclass wrapping `strata`, `group`, `rows` and the
  columns counts these in `__array_ufunc__`.

The frozen old `_cells` must fail both checks.

### Memory guard for the bands

- `_sources` records hold no matrix.
- `layout_of` is called once per layer in `_normal`, and once per layer per stratum in the
  redraw path, not per batch.

### Test updates

`tests/unit/test_balance_time_bands.py` reads `layer.lay` and passes `_Stratum` to
`stratum_null_draws`, so it moves to `layout_of(record, ...)`. The X177 tests and the
balance-over-time tests otherwise pass as they are.

## 4. Measurement (acceptance)

The X181 probe `p03_scale.py`, blocks `long_balance_split` and `long`, runs on the same machine
class, with nothing else running and one BLAS thread. That is conservative: the audit ran with
default threads. The baseline is `c2677cb7`, the #1046 head.

| cell | acceptance |
| --- | --- |
| `covariate_balance(result)`, LTMLE n = 100k, p = 100 | under 30 s; peak above the pre-call level under 1 GB |
| `plotting.balance(result)`, same | under 30 s; under 1 GB. The draw from the table is measured separately, since the audit's plot took about 19 s more than its parts |
| the same at n = 20k, 3 paired reps | per-part budget of section 0 |
| point `covariate_balance`, 100k x 100 (X181: 11.7 s, 0.88 GB) | not slower than the baseline |

A `tracemalloc` snapshot at the peak names its owner. The results go to
`rows/X143/evidence/part2/`.

## 5. Studies

`tests/studies/inverse_weight_calibration_longitudinal.py` calls `covariate_balance` over time:
- in cells B-LB0, B-LB3, B-F-LB0 and B-LB1, on the randomization reference;
- on the LBC law, with `_NORMAL_FORM = "gated"` and the clustered normal form.

Every value is bitwise unchanged (section 3, oracle on these configurations), so the PR says
"study moved: none" and cites the oracle test. If section 0's fallback ever brings in a tolerance
contract, this study is regenerated or shown not to move.

## 6. Risks

- **#1046.** If its review moves `batch_size` or `stratum_null_draws` again, section 2.1's
  signature change follows it. Merging main keeps that mechanical.
- **Reduction order.** If a numpy version changes the order of a reduction, the oracle fails on
  CI. A float-order contract would then need its own plan revision, not a quiet tolerance.
