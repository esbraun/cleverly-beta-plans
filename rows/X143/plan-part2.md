# X143 part 2 plan: X181-F4, balance over time at 100k (rev 3)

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

### Budget per part, measured on prototypes

The prototypes are in `evidence/part2/prototype/`. They were measured on the 93 real layers and
20 real exposures of the pickled 20k fit, and on the same data tiled 5x to 100k. The runs used
one BLAS thread, on this machine, with nothing else running. Every prototype is bitwise equal
to today's code: `nf5.py` on all 93 layers' `se` and `centre`, and `cells3.py` on all 37,145
rows.

| part | today, 20k | prototype, 20k | prototype, 100k | 100k budget |
| --- | ---: | ---: | ---: | ---: |
| `null_form`, 93 layers (`nf5.py`) | 5.5 to 7.3 s | 2.0 s | 12.0 s | 12.5 s |
| `_cells`, no `TimeBalanceRow` built (`cells3.py`) | 11.3 s | 1.15 s | 7.95 s | 8.5 s |
| building the 37,145 `TimeBalanceRow`s | about 1 s | same | same, does not grow with n | 1 s |
| layer records and layouts | 1.5 s | | review 2 measured `layout` at 1.8 s | 3 s |
| everything else | 0.5 s | | | 2 s |
| total | 20 s | | | 27 s |
| peak above the pre-call level | | | | 0.8 GB |

The levers in `nf5.py`:
- rows in chunks of about 32k elements (`max(64, 2**15 // width)` rows);
- the influence computed once per arm and chunk, with `out=` buffers reused across chunks;
- the per-arm column constants hoisted per block;
- `np.where` skipped when an arm's score is positive on every row;
- continued sums.

The lever in `cells3.py` is one C-ordered (n, C) matrix per exposure, filled column by column.
Each group's rows are gathered from it into F order, and the moments are reduced per block.

That leaves a 3 s margin under 30 s on this machine. The plot cell gets its own measurement in
section 4.

### If the 100k measurement misses 30 s

If every bitwise lever is in and the 100k cell still misses 30 s, I'll report the measured
numbers to the X181 thread, which owns the audit. The two options I'll put to it:
- a revised threshold;
- a closed-form null-form SE. `IF_i(a)` is quadratic in `x_ij`, so the variance reduces to
  weighted power sums. That gives up bitwise equality, so it needs a stated tolerance and a
  regeneration check of the study in section 5.

I won't adopt the closed form silently.

## 1. `_cells`: one matrix per exposure, index once, reduce over covariates in blocks

For each exposure:

1. **Exposure matrix.** Allocate one C-ordered (n, C) float64 matrix and fill it column by
   column from `exposure.covariates`. It is freed when the exposure is done, so at most one is
   alive at a time: 100k x 405 x 8 B = 324 MB. A per-column "finite on every row" flag is taken
   from it once.
2. **Strata.** Take `read`'s row indices once and sort them by stratum code with a stable sort,
   so each stratum is a contiguous run of row indices in ascending row order. In a stratum,
   `run[g == code]` and `run[g == reference]` are the group index arrays, and
   `run[(g == code) | (g == reference)]` is `both`, in the old order. No full-length mask is
   built per stratum, group or covariate.
3. **Products.** Form `base * weight` and `base * stabilized` once per exposure, then gather
   them.
4. **Complete columns.** For each group and each block of at most 2^22 elements, gather the
   group's rows from the matrix. The gather goes into an F-ordered array: `np.take` into a
   preallocated F-ordered output. A column finite on every row of the group goes through the
   block reducer, which:
   - allocates its products and squared deviations in F order, with `out=` (`w * X`, then
     `X - mean` squared in place, times `w`), and asserts that every array it sums is
     F-contiguous;
   - computes total, mean, divisor and variance with axis-0 reductions, in the same order of
     operations as `_weighted_moments`. Review 1 checked that an axis-0 sum of an F-ordered
     block equals the 1-D `np.sum` of each column bitwise, from 1 to 100,000 rows and 1 to 365
     columns.
   - applies the `spread <= 0` guard per block, returning a NaN variance as
     `_weighted_moments` does. The spread depends only on the weights, which every column of the
     block shares.
5. **Columns with missing values.** A column with a non-finite value on the group's rows
   (`np.isfinite`, so `±inf` counts as missing, as today) is passed to `_weighted_moments` on its
   finite subset. That is today's call on a shorter index array. A column with no finite row is
   skipped for that pair, as today.
6. **Unit counts and person-time.** `n_units` and both person-time sums are computed once per
   (stratum, group) for the columns finite everywhere. For the other columns they are cached by
   finite pattern. Each sum is taken in `both` order.
7. **Row order.** Rows are emitted in today's order: stratum, then group code, then
   `exposure.covariates` order.

`_cells` hands nothing to the bands. Review 2 showed that a hand-off misses strata with no
reference rows, which still build layers, and that a per-group constant flag is wrong.

## 2. The time bands

### 2.1 Light layer records, and layouts built at the point of use

`_sources` builds its records exactly as today, from the same strata, the same finite patterns
and the same constant flags. That includes every stratum and every finite pattern with at least
two finite rows, whether or not `_cells` compared it. The only change is that a record keeps no
`BalanceLayout`. Today's per-stratum gathers come from the exposure matrix of section 1.1, which
is rebuilt for the exposure and freed after it:
- the finite pattern: `np.isfinite(M[inside])`, grouped by the same `tobytes()` keys in the same
  first-seen order;
- the constant flag: `np.ptp` over the layer's own rows and columns, as today. It is computed
  on that layer's gather, which is then released.

Each record holds:
- `keys`, `eligible`, `local`, the treatment codes and the cluster codes;
- the stratum's row indices, the chosen row indices and the covariate positions;
- the column count and the contrasts.

`_expected_counts` reads the stratum law, the column count and the contrasts. `candidates`,
`e_min`, `family`, the draw count and the rng stream therefore come from the same inputs as
today. A test compares them directly (section 3).

The `per_draw` estimate and #1046's batch rule read `n`, `rows` and the GEMM column count. So
`gemm_columns` and `_columns` get a form that takes (arms, columns, contrasts) and not a
layout. That is a small signature change in #1046's code. It is made after #1046 merges, by
merging main.

A helper `layout_of(record, exposure, base)` builds the layout. It allocates the C-ordered
`(rows, columns)` matrix and fills it column by column with today's values. This is bitwise the
same array `np.column_stack` gives, without holding a second copy. It then centres in place
with `layout`'s arithmetic. The layout stays C-ordered, because `base @ matrix` and every later
GEMV depend on the memory layout. The helper builds each layout once:
- in `_normal`, per layer, dropped after `null_form`;
- in `stratum_null_draws`, for the stratum's layers before the batch loop, dropped after the
  stratum.

### 2.2 `null_form`: row chunks, influence once, same reduction order

- `_blocks(columns, n)` stays exactly as it is. Review 1 found that a width-1 block reduces
  pairwise and a wider block row by row. Resizing blocks would therefore change which layers
  end in a width-1 block, and move their last bits.
- Within a block of width 2 or more, the rows are processed in chunks of
  `max(64, 2**15 // width)` rows. Per chunk, each
  arm's influence is computed once (`_influence_at` restricted to the chunk's rows: the same
  elementwise operations, with `_arm_weight`'s `rows=` from #1046). Both the mean and the
  squared deviations are taken from it.
- Each arm's per-block column constants are hoisted (means, variances, `smd`, spread, the
  spread divisor), and `out=` buffers are reused across chunks. Every elementwise operation
  stays the one `_influence_at` performs, in the same order.
- Each arm's column sums continue across chunks in row order:
  `np.add.reduce(np.concatenate([acc[None], chunk]), axis=0)`. That is the same sequential
  order as today's single `np.sum(axis=0)`. Review 2 checked this in 1,736 cases: n from 1 to
  100,003, widths from 2 to 209, chunks from 1 to 4,096 rows, and NaN, inf and -0.0. The helper
  states its precondition (width of 2 or more, C-contiguous float64 chunks) and asserts
  `width >= 2` where it is called, and it has its own unit test against `np.sum`. The arms are then added to `total` in arm order, as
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

A frozen copy of today's whole call graph goes in `tests/unit/_balance_time_frozen.py`:
`_cells`, `_moments` from `balance_time`, `_weighted_moments`, `_sources`, `_expected_counts`,
`layout`, `_moments` from `_balance_bands`, `_arm_weight`, `_influence_at`, `null_form`,
`_centre`, `_own_score` and `_weights`, copied from `c2677cb7`. A test checks the frozen module's
imports: it may import only the dataclasses and constants that this PR does not edit, and none
of the functions above from the package.

The comparison is positional, row by row and field by field, bitwise, with `NaN` equal to `NaN`.
It covers:
- the table rows;
- `candidates`, `e_min` and `family`, and each record's keys, eligible flags and positions, set
  against the frozen `_sources` layers;
- the `NullForm` (`centre`, `se`, `not_psd`) of every layer, not only the descriptive table,
  which drops `centre`, `p` and `finding`.

It runs on these configurations:

- **The study's configurations** (section 5):
  - the clustered LBC law with `_NORMAL_FORM = "gated"`, so the clustered normal form runs with
    its cross term and `p`, `low`, `high` and `finding` are compared;
  - a randomization-reference cell with a fixed seed.
- **The longitudinal fixtures**, sized so the layout effects show:
  - groups of 8 to 128 rows and groups of over 128 rows;
  - column blocks of two or more columns;
  - one layer whose column count leaves a width-1 final block in `null_form` at the fixture's n;
  - at least three chunks in a block, with a last chunk shorter than the others.
- **Missing values and edge cases:**
  - a covariate whose finite mask differs from its node's on one group only;
  - a covariate non-finite on every row of one group in a compared stratum;
  - a `+inf` and a `-inf` value;
  - a singleton group, which takes the `spread <= 0` branch;
  - a stratum with no reference rows that still builds a layer;
  - a covariate constant within each group but different between groups;
  - a clustered layer with `not_psd` True;
  - an arm with a zero score on some rows where its influence is non-finite, which guards the
    `np.where` skip.
- **Other designs:** a three-level node and a weighted fit.

### Mutation controls

Each of these must make the oracle fail:
- a C-ordered gather into the reducer;
- a per-node finite mask in place of a per-covariate one;
- chunk sums restarted per chunk;
- block widths changed as in review 1 finding 2;
- the `ptp` flag taken per group;
- a sign flip inside the new chunked `_influence_at`.

### Work guard for `_cells`

A counter on the seam that today's code and the new code share, `_weighted_moments`, as
`_cells` calls it, checks two things:
- **No missing values.** On a NaN-free fixture the new `_cells` calls it zero times. The frozen
  old `_cells` calls it four times per (pair, covariate) and fails.
- **Missing values.** On the missing-value fixture it is called exactly four times per (pair,
  column with a non-finite value).

An `ndarray` subclass wrapping `strata`, `group`, `rows` and the columns counts calls in
`__array_ufunc__` that take a full-length operand, and counts full-length `__getitem__`
indexing. The count per exposure must be the same on two fixtures that differ only in covariate
count. The frozen old `_cells` fails this check.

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

Predicted peak above the pre-call level at 100k:
- one exposure matrix (324 MB);
- the largest layer's layout (292 MB), with its in-place centring;
- the `_cells` blocks (at most 2 x 32 MB);
- the `null_form` chunk buffers (a few MB);
- the exposures and rows (about 0.1 GB).

That is about 0.75 GB, with only one of the matrix and the layout alive at a time once
`_sources` frees the matrix before the layouts are built. A `tracemalloc` snapshot at the peak
names its owner. The results go to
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
