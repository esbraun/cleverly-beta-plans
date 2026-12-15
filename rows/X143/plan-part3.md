# X143 part 3 plan: point `covariate_balance` at wide p (rev 2)

**Scope chokepoint** (`scope.md`): point `covariate_balance` makes three copies of X and runs four
masked moment passes per covariate. The audit measured it (X181 evidence, `audit-evidence-X181.md`)
at 11.7 s and +0.88 GB at 100k x 100 (under the 30 s / 1 GB plot thresholds), and 36.5 s and
+2.6 GB at 100k x 300 (above the memory threshold, so not a finding at the reference size, but
X143's to fix). On main `5535a74b` (after part 2's shared `null_form` work) it is 16.4 to 17.7 s
and +2,609 MB at 100k x 300 (L0, harness `point` law, binary outcome, about 1,090 table columns,
0.87 GB per copy): **3.0 copies of the table above the input.**

**Closes when:** section 5's gate passes: at 100k x 300, in a two-arm and a three-arm cell, the
call holds at most **1.25 copies** of the table above the input, its median time is no longer
than main's in the same cell, and **every value is bitwise unchanged** (at the same BLAS thread
setting; section 3). Rev 2 sets this mark, after review 1 showed a one-copy route; no head has
been measured against it yet.

Code: cleverly-tmle branch `claude/x143-part3`. Prototype history: `93ed4090` (items 1-3 below)
measured 12.1 s and +1,746 MB (2.0 copies) once, which is why rev 1 called two copies the floor;
`16289576` adds item 5. Both give the same tables, bit for bit, as main on 16 fits (ATE/ATT/ATC,
two and three arms, data weights, a categorical covariate, clusters, with and without bands).

"Copies" here are copies of the table (recorded rows x table columns x 8 bytes, 0.87 GB at
100k x 300) above the RSS before the call. X177 read main at "about 2.1 copies of the 842 MB
design" at p = 300 against a later, higher baseline (the plan-stage RSS, which already holds
transients of the fit); the two readings are not on one yardstick, and this plan uses its own,
on both commits.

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
   today's. The moments now run before `smd`'s checks, so a call that `smd` refuses does the
   moment pass first; the error raised is the same.
5. **One copy through the spread pass.** `BalanceLayout` gains `refill`, a callable that writes
   the centred table again into a given array from the data's columns, by the same operations
   that built it (`_fill_table`, then `out -= centre`, with the `centre` the layout used). With a
   `refill`, `_moments` squares each arm's deviations in the layout's own array (`np.subtract` and
   `np.square` with `out=`: the same elementwise steps as `matrix - mean`), runs the same
   whole-matrix product, and then refills it (in a `finally`). No second `(n, p)` array is held.
   The over-time layouts pass no `refill` and keep today's path. Cost: one fill per arm in each
   contrast's spread per `null_form` call (two for a binary ATE, nine for a three-arm ATE);
   about 0.8 s each at 100k x 300.
6. **The representer (direct Riesz) path** uses `_group_moments` too: the same bitwise lever.

## 3. The floor, and what "bitwise" means here

The one copy left is the centred table that `smd` and `null_form` read. Item 5 removes the
transient deviation without changing a bit: the product reads an array of the same shape, order
and values as before. A column-blocked product would not (rev 1's `gemv.py`): with one OpenBLAS
thread, aligned blocks of width 4 or more match the whole product, but widths 1, 2, 3 and 5 do
not, and with several threads OpenBLAS splits the output across threads in a way no block call
reproduces. So main's own values already depend on the BLAS thread count; "bitwise" in this plan
means bitwise at the same thread setting, which is how the oracle and the gate compare.

## 4. Tests

- **Oracle** (`tests/unit/test_balance_point_scale.py`): a new frozen folder,
  `tests/unit/_balance_frozen_point/`, holds `balance.py`, `_balance_bands.py` and
  `balance_time.py` copied whole from main `5535a74b`, imports rewritten to one another (part 2's
  `_balance_frozen/` is the pre-part-2 copy and cannot serve: it lacks `BandDesign` and the
  `design=` argument). Bitwise comparison (floats as bytes, NaN equal) of the whole
  `CovariateBalance` (rows, bands, notes) between the new and frozen `covariate_balance` on fitted
  point results: ATE, ATT, ATC; two and three arms; data weights; a categorical covariate with a
  restored level; declared functions; a cluster column; missing treatment rows (`recorded` not
  all True); the direct (representer) path; `draws=0` and default draws. Sizes include fits above
  8,192 rows (numpy's reduction buffer), and `_GROUP_ELEMENTS` is shrunk in one run so every group
  splits into several blocks with a short last one.
- **Witnesses**, compared with the frozen copy: a constant covariate (zero spread), a group with
  one row (nonpositive spread), zero weights on one arm (both copies raise `ZeroDivisionError`),
  and a direct `_group_moments` test with NaN and inf columns. `result.data.covariates` is
  byte-identical before and after a call (the in-place centring and the refill never touch it),
  and a second call returns the same table.
- **Refill**: after `null_form`, `lay.matrix` is byte-identical to a freshly built centred
  table; an exception raised inside the product still leaves it refilled.
- **Mutation controls**, each through a patched twin that runs (not a refused input): a C-ordered
  block reduction in `_group_moments` (row-by-row sums), the group rows in a permuted order, the
  moments read after the centring, a refill that skips `- centre`. Each must fail the oracle.
- **Guards**: `_group_moments` equals `_weighted_moments` per column for random row subsets up to
  20,000 rows, widths 1 to 300; `_table_columns` equals the old stack-and-index.
- The longitudinal oracle (`test_balance_time_scale.py`) keeps passing with `_block_moments` moved.
- The new module imports no study code, so it runs on every interpreter (`tests/tiers.py`), within
  `tests/ci-budget.json`; `balance.py` stays in its `tests/docs_map.py` area; the PR runs
  `tests.docs_impact` and `nox -s docs`.

## 5. Measurement (the gate, fixed before any head is measured against it)

The X181 probe (`rows/X143/evidence/part2/p03_scale.py`, `balance_split` block, extended to print
the table digest and to take an arm count) at n = 100k, default threads, on main `5535a74b` and
the head, both pinned detached checkouts, interleaved, five repeats each, medians, nothing else
running. Cells: p = 300 two-arm (binary ATE) and p = 300 three-arm (ATE); p = 100 two-arm reported
against the plot thresholds (30 s, 1 GB).

Pass, per p = 300 cell: the head's median RSS peak above the pre-call level is at most 1.25 table
copies; its median time is at most main's median; the digests agree between the commits in every
run. A miss is reported and fixed before the PR, not re-read under a new rule.

## 6. Studies

Point `covariate_balance` is called by `tests/studies/inverse_weight_calibration.py` (and
`null_form` directly), `inverse_weight_calibration_designs_pilot.py` (with `functions=`),
`_families.py` and `_families_pilot.py`. Every value is bitwise unchanged at the same thread
setting, so "study moved: none", citing the oracle.

## 6b. Risks

- **Reduction order.** If a numpy version changes how an `axis=0` sum of an F-ordered block is
  ordered, the oracle fails on CI; a float-order contract would then need its own plan, as in
  part 2.
- **Refill cost.** Nine refills for a three-arm ATE; the gate's three-arm cell measures it.

## 7. The rest of the scope

| chokepoint (scaling review) | evidence | disposition |
| --- | --- | --- |
| C1 benchmark covariates, separation LP | X175-F2 | fixed, part 1 (#1048) |
| C3 continuous `marginal_bounds` quantile LP | X176-F2 | fixed, part 1 (#1048) |
| C10 balance over time | X181-F4 | fixed, part 2 (#1068) |
| point `covariate_balance` | X181, X177 | this part |
| C2 `omitted_confounding(nu2_estimator="plugin")` | X175 at p = 100 (P = 356): 2.6-3.1 s, 3-3.4 copies, 1.64 GB. Measured here on main at 100k x 300 (`evidence/part3/plugin300.out`, LogisticRegression treatment model as X175): 7.0-8.7 s, **+3.1 GB, 3.6 copies**. Linear in n, the p = 100 cell reads about 16 GB at 1M, over the audit's 8 GB line | **part 4 of this row**: its own plan (stream the plug-in stack in row blocks), with its own bitwise or contract decision |
| refute noise and subset draws | X172: one extra copy per noise draw, all cells pass | no change |
| C9 plasmode | X173: 2.37 designs at R0, 5.7 GB at 1M, passes | no change |
| C11 pre-treatment negative-control checks | not measured by any audit | a 100k x 300 cell before the row closes |
| C12 policy refuters rebuild a frame per draw | not measured by any audit | a 100k x 300 cell before the row closes |
| C14 `plotting.balance` height | X181: readability only, `page=` caps it | no change (display) |
| `tipping_gamma` | X176-F4 | X176's (fixed there) |

The row closes when this part and part 4 (C2) merge and the C11 and C12 cells read under the
audit's thresholds (or their fixes merge in this row).
