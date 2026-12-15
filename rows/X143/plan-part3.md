# X143 part 3 plan: point `covariate_balance` at wide p (rev 1)

**Scope chokepoint** (`scope.md`): point `covariate_balance` makes three copies of X and runs four
masked moment passes per covariate. The audit measured it (X181 evidence, `audit-evidence-X181.md`)
at 11.7 s and +0.88 GB at 100k x 100 (under the 30 s / 1 GB plot thresholds), and 36.5 s and
+2.6 GB at 100k x 300 (above the memory threshold, so not a finding at the reference size, but
X143's to fix). On main `5535a74b` (after part 2's shared `null_form` work) it is 16.4 to 17.7 s
and +2,609 MB at 100k x 300 (L0, harness `point` law, binary outcome, about 1,090 table columns,
0.87 GB per copy): **3.0 copies of the table above the input.**

**Closes when:** at 100k x 300 the call holds at most about **2 copies** of the table above the
input, takes no longer than main, and **every value is bitwise unchanged**. Section 3 says why
two copies is the floor while values stay bitwise.

Code: cleverly-tmle branch `claude/x143-part3` (prototype `93ed4090`: 12.1 s, +1,746 MB, 2.0
copies; the same tables, bit for bit, on 16 fits covering ATE/ATT/ATC, two and three arms, data
weights, a categorical covariate, clusters, with and without bands).

## 1. Where the copies and the time are (main, 100k x 300, cProfile 17.1 s)

| part | s | copies |
| --- | ---: | --- |
| per-covariate loop: four boolean-mask gathers and `_weighted_moments` per covariate and contrast, plus one per arm for the spreads | 9.4 (own time) + 1.1 | small per column |
| `_table_columns`: `_covariate_columns` stacks the columns, then stacks them again with the declared functions; then `matrix[recorded]` | 1.3 | 1 kept, up to 2 transient |
| `layout`: centres a copy of the matrix | 0.3 | 1 |
| `null_form` and `smd` (part 2's chunked code) | 5.2 | `_moments`' deviation, 1 transient |

## 2. Changes

1. **One table copy.** `_table_columns(data, declared, rows)` allocates one C-ordered
   `(recorded rows, columns)` array and fills it a column at a time from the data's columns read
   in place (a categorical covariate's restored reference level is computed as today, on all
   rows, then copied). The covariate path and the representer path both call it.
   `_covariate_columns` keeps its signature for `_declared_columns` and the over-time helper.
2. **Group moments in blocks.** For each arm (the spreads) and each contrast's inside and outside
   rows, plain and weighted, `_group_moments(matrix, rows, weights)` gathers the rows of
   `max(1, 2^18 // rows)` columns at a time into an F-ordered block (`np.take(..., out=)`) and
   reduces it with `_block_moments`, part 2's F-ordered twin of `_weighted_moments` (moved into
   `balance.py`; `balance_time` imports it). An F-ordered block's `axis=0` sums are the 1-D sums of
   each column, and every product is the same elementwise product, so each mean and variance is
   bitwise today's. The row order inside a group is ascending, as the boolean mask gave. Degenerate
   cases behave as today: a zero total raises `ZeroDivisionError` at the same expression; a
   nonpositive spread gives NaN variances; NaN propagates per column.
3. **Moments before the layout; the layout centres the table in place.** The moments are read
   from the uncentred table first, then `layout(..., owned=True)` centres the same array in place
   (`owned` exists since part 2) and the function drops its own reference. The centred values are
   `matrix - centre` either way.
4. Row construction reads the precomputed means; the row values, order and SMD formulas are
   today's.

## 3. Why two copies is the floor

The kept copy is the centred table that `smd` and `null_form` read. `_moments` (shared with the
over-time bands) forms `deviation = matrix - mean` and reduces it with a BLAS matrix-vector
product. Reading it in column blocks would hold a fraction of a copy, but a BLAS `gemv` does not
give the same bits for a column block as for the whole matrix: on this machine's OpenBLAS,
10,247 of 15,719 (n, columns, block width) cases differed (`evidence/part3/gemv.py`). Row
chunks change the summation order. So the transient deviation stays, and the peak is the table
plus one deviation, about 2 copies. A later, non-bitwise change (a float-order contract) would be
its own plan, as part 2's section 6 says.

## 4. Tests

- **Oracle** (`tests/unit/test_balance_point_scale.py`): `tests/unit/_balance_frozen/` gains
  `balance.py` copied whole from main `5535a74b`, imports rewritten as part 2's are (it imports the
  frozen `_balance_bands` and `balance_time`). Bitwise comparison (floats as bytes, NaN equal) of
  the whole `CovariateBalance` (rows, bands, notes) between the new and frozen
  `covariate_balance` on fitted point results: ATE, ATT, ATC; two and three arms; data weights; a
  categorical covariate with a restored level; declared functions; a cluster column (bands
  omitted or clustered normal form); missing treatment rows (`recorded` not all True); the direct
  (representer) path; `draws=0` and default draws. `_GROUP_ELEMENTS` is shrunk in one run so every
  group splits into several blocks with a short last one.
- **Witnesses** for the degenerate paths, compared with the frozen copy: a constant covariate (zero
  spread), a covariate with NaN (if the data layer can hold one; otherwise a direct
  `_group_moments` test), a group with one row (nonpositive spread), zero weights on one arm (both
  copies raise `ZeroDivisionError`).
- **Mutation controls**: a C-ordered block in `_group_moments` (sums row by row) and a layout
  copied before the moments are read in the wrong order (moments read from the centred table)
  must each fail the oracle.
- **Guards**: `_group_moments` equals `_weighted_moments` per column for random row subsets,
  widths 1 to 300, F and C sources; `_table_columns` equals the old stack-and-index.
- The longitudinal oracle (`test_balance_time_scale.py`) keeps passing with `_block_moments` moved.

## 5. Measurement

The X181 probe (`rows/X143/evidence/part2/p03_scale.py`, `balance_split` block) at 100k x 300
and 100k x 100, default threads, on main `5535a74b` and the head, both pinned detached
checkouts, interleaved, five repeats, medians, nothing else running; the table digest (as part
2's) must agree between the commits. Pass: the head's median peak is at most 2.1 copies of the
table above the input at p = 300, and its median time is no longer than main's. The p = 100 cell
is reported against the plot thresholds (30 s, 1 GB).

## 6. Studies

`tests/studies/inverse_weight_calibration.py` calls point `covariate_balance` (and `null_form`
directly). Every value is bitwise unchanged, so "study moved: none", citing the oracle.

## 7. The rest of the scope

| chokepoint | audit reading | disposition |
| --- | --- | --- |
| benchmark covariates, separation LP | X175-F2 | fixed, part 1 (#1048) |
| continuous `marginal_bounds` quantile LP | X176-F2 | fixed, part 1 (#1048) |
| balance over time | X181-F4 | fixed, part 2 (#1068) |
| point `covariate_balance` | above the memory bar at p = 300 | this part |
| `omitted_confounding(nu2_estimator="plugin")` | X175: 2.6 to 3.1 s, 3 to 3.4 copies at P = 356, not reproduced | no change: under every threshold at the audit size; recorded |
| `refute()` per-draw copies | X172: one extra copy per noise draw, all cells pass; X174: default R1 run is long but stated up front | no change: passes; the per-draw hstack is one copy, not a multiple |
| `plotting.balance` height | X181: readability only, `page=` caps it | no change (a display default is a user-facing choice, not a fix) |
| `tipping_gamma` | X176-F4 | X176's (fixed there) |

With this part merged, X143's scope is done and the row can close.
