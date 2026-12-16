# X143 part 2 plan: X181-F4, balance over time at 100k (rev 7)

**Finding X181-F4 (major).** The cell is an LTMLE always/never fit with `n_folds=2` and L0
learners, on the harness `longitudinal` law: 5 nodes, 100 baseline covariates plus 10
time-varying per node, n = 100k. On it, `covariate_balance(result)` takes 141 s and +3.4 GB, and
`plotting.balance(result)` takes 162 s (audit run, 4 cloud cores, default threads).

**Closes when:** that cell runs in under 30 s and under 1 GB above the pre-call level
(`external-review/library-audit-2026-12-06/evidence/X143/audit-evidence-X181.md` and the probe `rows/X181/probes/p03_scale.py`, both at plans
commit `46326dd6`, plans #1426), judged as section 4 states. The 37,145 table rows stay, and so does every
value in them, bitwise. The one exception is a crash fix (section 2.3): rows that used to raise
`ZeroDivisionError` now read NaN.

Rev 7 follows the code on cleverly-tmle branch `claude/x143-part2` at `590cdf76`. That code
exists and passes the oracle of section 3. Reviews 4, 5 and 6 are answered in the remediation
tables of `plan-part2-review-4.md`, `plan-part2-review-5.md` and `plan-part2-review-6.md`. The
bitwise baseline is `c2677cb7` (the #1046 head, frozen in the oracle); the speed baseline is the
audit's commit `4e57880a` (section 4).

## 0. Base, profile, budget

This builds on X177's cleverly-tmle #1046, branch `claude/x177-f4`. #1046 changes the redraw
path (per-arm GEMMs) and moves `_WORK_CAP`, `_WORK_PER_DRAW` and `_WORK_RATE` into
`_balance_time_bands.py`. Branch `claude/x143-part2` starts at `c2677cb7`, the #1046 head. The PR
opens against main after #1046 merges, and its branch is updated by merging main.

### Where the time went (20k, `c2677cb7`, one BLAS thread, cProfile, 24 s)

| part | s at 20k | what |
| --- | ---: | --- |
| `balance_time._cells` | 11.3 | full-length boolean masks per stratum, group and covariate (about 149k), 148,580 `_weighted_moments` calls |
| `null_form`, 93 layers | 6.2 to 6.5 | `_influence_at` twice per arm and block, n x block temporaries out of cache |
| `_sources` | 1.6 to 2.2 | per-stratum gathers for finite masks, every layer's `column_stack` and `layout` |
| `_moments`, `_centre` | about 0.5 | |

All layer matrices stayed alive until the bands finished: about 3.0 GB at 100k.

### Where the time went at `09de6309` (100k, default threads, cProfile)

A profile from before the last speed commits, kept for where the time sits; the timing that
decides is section 4's gate, on which the head's medians are 21.6 s (`covariate_balance`) and 22.3 s (the plot) on this machine.
`covariate_balance` took 21.3 s without the profiler in that run. Under cProfile (22.2 s):

| part | s |
| --- | ---: |
| `null_form`, 93 layers: chunked influence (`_influence_rows` 5.5 s), `_moments` (2.0 s), sums | 7.7 |
| `_cells`, 20 exposures: in-place gathers, block moments | 5.5 |
| row gathers (`np.take`): layouts from the exposure matrix, and `_cells`' gathers | 3.8 of the above |
| `_sources` (records, range checks) | 2.4 |
| exposure matrices for the layouts, 10 copies | 1.4 |
| `TimeBalanceRow` construction and the rest | about 2 |

The time grows linearly in n, except for building the 37,145 table rows.

## 1. `_cells`: index once, read the columns in place, reduce in blocks

For each exposure:

1. **Columns in place** (`ExposureColumns`). The exposure's covariates are views: the data's
   baseline block is a `(355, n)` C-ordered array whose rows are the columns, and each node's
   time-varying block is an `(n, 10)` C-ordered array. Runs of adjacent columns of one owner are
   recognised by their strides and offsets (`_column_of`, either orientation); a run extends only through the same view of its owner, so a
   square owner read both ways is two runs. A gather of a
   group's rows reads each run in place: `np.take(run, rows, axis=1)` for a run whose columns
   are contiguous, and plain indexing for a strided run, since `np.take` would first copy a
   strided source whole. The result is F-ordered `(rows, columns)`. No `(n, C)` matrix is built
   for the cells. A per-column "finite on every row" flag comes from the runs once.
2. **Strata.** `read`'s row indices are sorted once by stratum code with a stable sort (in 16
   bits when the codes fit, which gives the same permutation). Each stratum is then a contiguous
   run in ascending row order. `run[g == code]`, `run[g == reference]` and
   `run[(g == code) | (g == reference)]` are the group, reference and `both` index arrays, in
   the old order.
3. **Products.** `base * weight` and `base * stabilized` are formed once per exposure.
4. **Complete columns.** For each group, blocks of `max(1, 2^18 // rows)` columns (2 MB when the
   group has at most 2^18 rows, one column otherwise, so the reduction passes stay in cache) are
   gathered F-ordered. A column finite on every row of the group goes
   through `_block_moments`, which allocates its products in F order with `out=`, raises unless
   the block is F-contiguous, and follows `_weighted_moments`' order of operations. An axis-0
   sum of an F-ordered block equals the 1-D `np.sum` of each column bitwise (review 1 checked
   this from 1 to 100,000 rows and 1 to 365 columns), so the block width does not matter. The
   `spread <= 0` guard is applied per block, as `_weighted_moments` applies it.
5. **Columns with missing values.** A column with a non-finite value on the group's rows (`±inf`
   counts as missing, as today) keeps its finite values and weights (`_Pending`), and its moments
   are computed by `_weighted_moments` on that subset only once both groups of the pair have a
   finite row: today's call, at today's point. So a column finite only on zero-weight rows of a
   group whose pair has no finite reference row returns, as today, instead of dividing by zero.
   When a group's weight total is zero, every column waits the same way. A column with no
   finite row is skipped for that pair, as today. A block that holds an infinity is reduced and
   then discarded for that column; its invalid-value warnings are silenced (`np.errstate`,
   `invalid` only), since the old per-column path never met them.
6. **Unit counts and person-time** are computed once per (stratum, group) for columns finite
   everywhere and cached by finite pattern for the others, each sum in `both` order.
7. **Row order** is today's: stratum, then group code, then `exposure.covariates` order.
   The stratum codes (`_stratum_codes`, built with the exposures) come from one mixed-radix
   int64 key per row, the first history column most significant, so their sorted order is the
   lexicographic order `np.unique(axis=0)` gives and the codes are its codes. The spans and
   their product are computed in float first; a product of `2^62` or more (or a single column
   whose range passes int64) keeps `np.unique(axis=0)`. Treatment histories hold level codes
   from -1 to K-1, so the key branch is the one that runs.
8. **Dropped strata.** A stratum is compared when some code has both group and reference rows,
   whether or not any covariate emits a row. Otherwise it is dropped, and its units are the size
   of the stratum. This is today's rule, kept.

The other callers of `_cells` are `_longitudinal` and `continuous_cells`. Both pass
`(exposure, base)` and get the same values.

## 2. The time bands

### 2.1 Records, then bands, as today

The call order is today's. `_longitudinal` builds the table with `_cells`. `_with_time_bands`
then applies the whole-call refusals, the `draws == 0` return and `omitted`, and only then calls
`time_bands`, whose `_sources` builds the records of the banded exposures. Records are therefore
never built for an omitted or refused exposure, and keys come from the full table index, as
today.

`_sources`, per banded exposure:
- reads the columns in place (`ExposureColumns`), with no matrix;
- groups the columns of each stratum by finite pattern, in first-seen order. Columns finite on
  every row share the stratum's all-True pattern without a mask. Only the others get
  `isfinite` and `tobytes`;
- flags constant columns as `np.ptp` over each layer's rows does: 64 spread-out rows of the
  layer first, where any difference marks the column varying (exact), then `np.ptp` over every
  row for the columns not yet decided, read in F-ordered blocks of `max(1, 2^18 // rows)`
  columns. Max and min are exact, so the flags are today's;
- keeps a light record (`_Layer`): `local`, the treatment and cluster codes, `keys`, `eligible`,
  the chosen rows, the column positions, the score, the clipped score, the base weights, the
  contrasts and the exposure's covariate list. It holds no matrix.

`_expected_counts` reads the stratum law, the column count and the contrasts. The `per_draw`
estimate and #1046's batch rule read `n`, `rows` and `gemm_width(arms, columns, contrasts)`.

### 2.2 Layouts at the point of use

`_normal` and `_redraws` build one C-ordered `(n, C)` exposure matrix per banded exposure
(`exposure_matrix`). It is copied a block of 512 rows at a time, every run of columns writing
its part of the block, so a transposed source is read in short strides and the output block is
in cache. Each layer's layout is gathered from it: `np.take(M, chosen, axis=0)`, then, for a
partial pattern, `np.ascontiguousarray(g[:, positions])`, so the layout is always C-ordered.
`layout(..., owned=True)` centres it in place with today's arithmetic. `base @ matrix` and every
later GEMV depend on the memory layout, so C order is required: review 4 measured that an
F-ordered partial gather moves the last bits in 12 of 12 shapes.

- `_normal` gathers each layer that has an eligible row, runs `null_form`, and drops the layout,
  with the largest layer last (section 2.4). Keys are distinct, so the order moves no value.
- `_redraws` gathers the layouts of each stratum that passes today's skip rule
  (`any(layer.eligible.any())`), once per stratum, before its batch loop. Strata and draws keep
  today's order, and the stream is per exposure (`exposure_stream`), so the rng stream is
  unchanged. Results are written by key, and the row keys are distinct.

### 2.3 `null_form`: row chunks, influence once, same reduction order, and an empty-arm fix

- `_blocks(columns, n)` stays as it is. A width-1 block reduces pairwise and a wider block row by
  row, so resizing blocks would move last bits.
- A width-1 block runs unchunked, with today's code (`_whole_block_total`).
- A block of width 2 or more (`_chunked_block_total`) is processed in row chunks of
  `max(64, 2**15 // width)`. Per chunk, each arm's influence is computed once into a reused
  `out=` buffer (`_influence_rows`: `_influence_at`'s elementwise operations in the same order),
  with each arm's column constants hoisted (`_ArmTerms`). Each arm's column sums continue across
  chunks in row order (`_continue_sum`: `np.add.reduce(np.concatenate([acc[None], chunk]),
  axis=0)`), the same sequential order as one `np.sum(axis=0)`; review 2 checked 1,736 cases.
  `_continue_sum` raises unless the chunk is 2-D with at least two columns.
- `np.where(weight > 0, ...)` is skipped when an arm's score is positive on every row; the values
  are then identical.
- Clustered: per chunk, residuals go to `np.add.at(sums, codes[rows], residual)` in row order,
  `residual**2` is summed with the same continuation, `observed` is filled per chunk, and
  `not_psd` is unchanged.
- `_moments`: `d = matrix - mean; np.square(d, out=d)`, then `weighted @ d`. Same values, one
  temporary fewer.
- **Crash fix.** Today `_moments` divides by an arm's weighted total as a Python float, so a
  layer with no weighted row in an arm that a contrast reads raises `ZeroDivisionError`. This
  happens on the normal reference (a clustered fit, or a call above the work cap) when a
  covariate is missing on every row of one group in a stratum (its layer then holds the other
  group alone), or when a stratum's law expects rows of a group the data does not hold. The
  oracle's witnesses found it. Now such a contrast's rows are left NaN (`centre`, `se`; `not_psd`
  False) before `_moments` runs, and no other row moves. Those rows have no table key in the
  first case, and in the second the stratum is dropped from the table, so the table changes only
  in that the call returns. A 100k call over the work cap takes `normal_large`, so the old crash
  hit exactly the sizes this row targets. #1046's redraw pass already gives such an arm NaN, so
  the two references now agree. Counting the keyless rows in the family (below) can only widen
  the bands, which is conservative.
- **Keyless rows in the family (unchanged).** A layer row with no table key (its pair had no
  finite row on one side, or its stratum was dropped) still counts toward the candidates, `e_min`
  and the family, as today (9 and 17 of 97 candidates on the witnesses). With the crash fix, the
  normal reference now returns on such calls with them counted, where it used to raise. Whether
  keyless rows belong in the family is a question of the band design (X132), not of this PR,
  which keeps every value; it is recorded for X132 in `progress.md`.
- **Shared with the point report.** `null_form` and `layout` also serve point
  `covariate_balance` (`compute_bands`) and `tests/studies/inverse_weight_calibration.py`. The
  edits there are the chunked form, the positive-score skip, the `_moments` temporary and the
  empty-arm guard, all bitwise on the point contrasts (section 3).

### 2.4 Peak memory at 100k (A0: one stratum, 405 columns, every row)

- `_cells`: the exposures and rows (about 95 MB and 50 MB), plus one group block (2 MB) and its
  products. No matrix.
- `_sources`: the same, plus one block of the range check.
- `_normal`: the exposure's layers run in today's order except the largest, which runs last. M
  (324 MB) is alive with each smaller layer's layout; review 4 bounded that by 2|M|, because the
  layers of one exposure cover disjoint cells of M and every layer but the largest holds at most
  half of it. The largest layout (A0: 292 MB) is gathered while M is alive, then M is freed
  before its `null_form`, whose `_moments` holds `d` (292 MB). So about 0.6 GB, plus the
  exposures and rows (about 0.15 GB).
- `_redraws` (outside the acceptance cell, which takes the normal path at 100k): M is built only
  for an exposure with a banded stratum and freed once the last banded stratum's layouts are
  gathered. Before that, M, the stratum's layouts and #1046's 256 MB batch budget are alive
  together: about 0.9 GB for A0 with forced draws, before the exposures.

The gate measures RSS (section 4); `tracemalloc` is used only to attribute the peak.

## 3. Tests

### The oracle (`tests/unit/test_balance_time_scale.py`)

`tests/unit/_balance_frozen/` holds the three modules this PR edits (`balance_time.py`,
`_balance_time_bands.py`, `_balance_bands.py`) copied whole from `c2677cb7`. Only their imports
are rewritten: the three import one another there, and everything else comes from the package.
So the frozen call graph reaches the band assembly (`time_bands`, `_normal`, `_redraws`,
`stratum_null_draws`, `_finish`, `smd`, `batch_size`, the draw and band helpers) and the table
assembly (`_longitudinal`, `_with_time_bands`). They carry `# ruff: noqa`, `# mypy:
ignore-errors` and `# fmt: off`, and are never edited.

Every comparison is bitwise, with NaN equal to NaN (floats compared as their bytes):
- the cells of every exposure, and the `DroppedStrata` records;
- `_sources`: the candidate total, each layer's count, keys, eligible flags, `local`, treatment
  and cluster codes, the stratum law, and the layout (score, clipped, base, the centred matrix,
  the contrasts), gathered both from the columns and from the exposure matrix;
- `null_form` (`centre`, `se`, `not_psd`) of every layer, with and without clusters, at block
  widths 1, 3 and all columns (the same `_BLOCK` patched in both copies);
- whole calls: the randomization reference (at the fewest accepted draws, `40 m`), the
  clustered normal form in both `_NORMAL_FORM` settings, and the large normal form (`_WORK_CAP`
  patched in both copies);
- a fitted LTMLE table (`make_longitudinal`, n = 600, `n_folds=2`): rows, `band_note`, `draws`,
  `seed`, `family_size`, `min_expected_count`, `dropped`;
- `longitudinal_exposures` on the three-node panel, with and without feedback: every field of
  every exposure, the stratum codes included (two-treatment histories, one three-level);
- `_stratum_codes` against `np.unique(axis=0)` on random histories, wide values, and one
  column whose range passes int64; `_constant_columns` against `np.ptp` on all rows and on a
  spread-out subset with a column constant only there.

On the crash-fix cases, the frozen copy raises; the test checks that the new rows of the empty
contrast are NaN and that every other contrast equals the frozen form of a layout without the
empty ones, and that the frozen whole call raises `ZeroDivisionError` while the new one returns.

### Witness panels

A three-node panel with declared laws and data weights: binary first and last nodes and a
three-level middle node, 900 rows, 4 baseline and 3 + 2 time-varying covariates. Witnesses:
- a covariate NaN on 30% of one group's rows (a partial finite pattern, so a column-subset
  layout);
- a covariate NaN on every row of one group (no row for that pair; an empty arm in its layer);
- `+inf` and `-inf` in one group;
- a covariate constant within each group and different between them;
- a covariate constant on the rows of one stratum and varying elsewhere, so that stratum leaves
  it out (`eligible` False) and the others keep it;
- a singleton group (the `spread <= 0` branch, and an empty arm in a partial layer);
- a stratum with no reference rows (dropped by the cells; an empty arm in the bands);
- a zero score on 25 reference rows of every banded exposure, so the null form's guarded
  (`np.where`) branch runs on 9 of the 34 layers.

Each runs on four column layouts: views of one F-ordered `(n, C)` matrix, of one C-ordered
matrix, rows of one `(C, n)` matrix (the data's baseline block), and separate arrays. Chunks are
shrunk (`_NULL_CHUNK` 200, `_GATHER_ELEMENTS` 291, `_FILL_ROWS` 128) so that every chunked path
splits, with a short last chunk.

### Mutation controls

Each must make the oracle fail:
- a row-ordered (C-ordered) block sum in `_block_moments`;
- a continued sum restarted per chunk;
- a re-associated product in `_influence_rows` (`n * (omega / total)` for `(n * omega) /
  total`), which moves last bits only.
- a partial-pattern layout left F-ordered (the column subset without `ascontiguousarray`);
- the constant-column sample read from the first rows of the data instead of the layer's rows;
- the stratum key built with the column significance reversed.

### Guards

- On NaN-free data, `_cells` calls the per-column `_moments` fallback zero times.
- `_Layer` has no matrix field; under redraws each layer's layout is gathered once, from the
  exposure matrix.
- `_continue_sum` equals `np.sum(axis=0)` over 16 chunks of lognormal values and refuses a
  one-column chunk.
- `ExposureColumns` gathers equal the column stack for any rows and positions, and
  `exposure_matrix` equals it; run detection rejects a view at a row offset.

- Every layout the oracle compares is asserted C-ordered; a control gathers a partial-pattern
  layout without the C copy and fails that assertion, on any BLAS.
- Zero data weights: a column finite only on zero-weight rows of one group returns as before,
  and a group of zero total weight raises `ZeroDivisionError` in both copies.

### The point report's null form

`null_form` is compared bitwise with the frozen copy on point-style layouts: a binary contrast, a
multi-arm rest with a spread of three arms, treated and control focal arms, zero scores on a
fifth of the rows, C and F matrices, clustered and not, block widths 1, 3 and 40.

`tests/unit/test_balance_time_bands.py` moves from `layer.lay` to `layer.layout()`.

## 4. Measurement (acceptance)

The X181 probe `p03_scale.py` (plans `46326dd6`) runs at n = 100k, p = 100, default threads, on
the audit's own commit **`4e57880a`** (to measure this machine against the audit's) and on the
**branch head**, in the same session, interleaved. Blocks exactly as the audit ran them:
`long_balance_split` (`covariate_balance(result)` alone, then the plot from the table; the
audit's 141 s) and `long` (overlap, weights, then `balance(result)` and the rest; the audit's
162.2 s). `c2677cb7` (#1046) is not the speed reference: it is not what the audit measured.

### Gate 3 (rev 6 rule): a miss

Rev 6's rule (two repeats, the worse head repeat under `30 f`, `f` from the mean of two
`4e57880a` `covariate_balance` repeats over 141 s) gave, at `958323b8`: `f` = 0.819, limit
24.56 s; `covariate_balance` 23.69 and 23.49 s (pass); the `balance(result)` plot 24.35 and
24.79 s, a **miss** by 0.23 s, on the cell the audit filed. Memory passed (0.66 to 0.68 GB). The
worktree under measurement was edited during that run, so it is also not clean evidence. It is
recorded as a miss in `evidence/part2/README.md`.

### After the miss: the X181 owner's rule, fixed before the rerun

Section 0's escalation went to the X181 row's owner, who decided (X181 thread, 2026-12-07
15:58Z, before any rerun):
- at least **five interleaved repeats** of both commits; every judgement on **medians**, the
  machine factor included: `f` = median of the five `4e57880a` `covariate_balance` times / 141 s;
- the gate cell is the `balance(result)` plot in the `long` block (the audit's F4 row); it passes
  when its head **median** is at or under `30 f`. `covariate_balance` alone is reported against
  the same limit;
- on a pass, ship as the F4 fix and record the medians and the spread; on a miss, the
  ~1.1 s of drawing is the X181 row's to trim in the plot, not this row's to take from the
  bitwise sums;
- the PR body quotes the numbers.

This answers review 6's M1 in the owner's terms (the median of five is the noise band); it is
not loosened again after the run.

### How it runs (`evidence/part2/gate5.sh`)

- Both commits are **pinned detached checkouts** (`p2gate` at the head, `p2audit` at
  `4e57880a`). The script logs each one's commit, a dirty count before and after, and the
  sha256 of the three modules and of the probe. Nothing is edited and nothing else runs in the
  session meanwhile: no tests, reviews, benchmarks or other jobs. A run that anything overlaps
  is discarded and rerun under this rule.
- The memory gate is the probe's RSS peak above the pre-call level (psutil, 0.05 s), the
  largest of the repeats, under 1 GB.
- **Bitwise at 100k.** The probe prints a sha256 of every float's bytes in the table (rows,
  `band_note`, `draws`, `seed`, `family_size`, `min_expected_count`, `dropped`) after each
  `covariate_balance` call. The digests at the head and at `4e57880a` must be equal: the
  normal-path functions are identical between `4e57880a` and `c2677cb7` (review 6 checked;
  `_moments` differs only in formatting), so this is an end-to-end check of the oracle's claim.
  (At n = 3,000, p = 20 the two digests already agree.)

| cell | audit at `4e57880a` | acceptance |
| --- | ---: | --- |
| `plotting.balance(result)` in the `long` block | 162.2 s, 3,401 MB | head median at or under `30 f` s; RSS under 1 GB |
| `covariate_balance(result)`, LTMLE 100k x 100 | 141 s, 3,371 MB | reported against `30 f` s; RSS under 1 GB; digest equal |
| point `covariate_balance`, 100k x 100 | 11.7 s, 876 MB | not slower than `4e57880a` here (gate 3: 5.84 s vs 10.89 s) |

The results go to `external-review/library-audit-2026-12-06/evidence/X143/evidence/part2/`.

## 5. Studies

`tests/studies/inverse_weight_calibration.py` calls `null_form` directly and through the
clustered `balc` cells; the point-style oracle covers those contrasts bitwise.

`tests/studies/inverse_weight_calibration_longitudinal.py` calls `covariate_balance` over time:
- in cells B-LB0, B-LB3, B-F-LB0 and B-LB1, on the randomization reference;
- on the LBC law, with `_NORMAL_FORM = "gated"` and the clustered normal form.

Every value is bitwise unchanged (the oracle covers both references), and the crash fix only
turns a raise into a return, which no registered run met. So the PR says "study moved: none" and
cites the oracle test.

## 6. Risks

- **#1046.** If its review moves `batch_size` or `stratum_null_draws` again, merging main keeps
  section 2's changes mechanical; the oracle reruns.
- **Reduction order.** If a numpy version changes the order of a reduction, the oracle fails on
  CI. A float-order contract would then need its own plan revision, not a quiet tolerance.
- **Column layouts.** A run is formed only from columns that are views of one float64 owner,
  read through the same view, at consecutive indices with the owner's exact strides and
  offsets; anything else is a one-column run. Every gather is a copy. So another data layout
  gives the same values and can only be slower.
- **Docs.** The PR runs `python -m tests.docs_impact` and fixes or waives each listed page. The
  crash fix is user-visible (a call that raised now returns), so the PR body says so.
