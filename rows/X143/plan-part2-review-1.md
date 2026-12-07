REVISE

# Review 1 of `plan-part2.md` (X181-F4, balance over time at 100k)

Reviewed against `claude/x143-part2` at `c2677cb7`, with numpy 2.5.4, one BLAS thread. The
experiments below ran on an LTMLE fit of the harness `longitudinal` law at n = 20k, p = 100
(the X181 probe's fit settings), plus synthetic layers at 100k. The scripts are in the session
scratchpad (`rev2/`), not committed.

What the plan gets right: the `_cells` rewrite works, and the bitwise claim for it holds. A
prototype of section 1 (stable sort by stratum, index sets per group, Fortran-ordered column
blocks capped at 2^22 elements, a per-column fallback for non-finite columns, person-time sums
over the sorted union) reproduced all 37,145 rows of the 20k fit. Every one of `mean_*`,
`spread`, `n_units` and both person-time sums matched bitwise, NaN-bearing time-varying
covariates included. It ran in 1.78 s, against 11.27 s for the current `_cells`. The axis-0 sum
of an F-ordered block equals the 1-D `np.sum` of each column bitwise at every size tested, from
1 to 100,000 rows and 1 to 365 columns, which includes sizes above numpy's 8,192-element buffer.
The memory hypothesis is right in substance. Finding 3 corrects its arithmetic and what sets the
peak afterwards.

## Findings

### 1. blocker: sections 2 and 4. The bands work, as planned, cannot get under 30 s at 100k

Measured at 20k, with `time_bands` on the normal_large reference that this fit takes:

| part | now | after 2.1 and 2.2 (prototype) |
| --- | ---: | ---: |
| `null_form` over the 93 layers | 6.2 to 6.5 s | 3.8 to 4.2 s (computing `at` once per arm), 3.1 to 3.5 s (also skipping `np.where` when an arm's score is positive on every row) |
| `_sources` (gathers, `column_stack`, `layout`) | 1.6 to 2.2 s | moved to the point of use, not removed |
| `_moments`, `_centre` | about 0.5 s | unchanged |

Both prototypes are bitwise equal to the current `null_form` (`se` and `centre`, every layer).
Cost grows linearly in n. One synthetic 365-column layer takes 1.11 s at 20k and 5.49 s at 100k
with the current code, and 0.67 s and 3.59 s with `at` computed once. The bands alone are
therefore about 5 to 6 s at 20k after 2.1 and 2.2, which is 25 to 30 s at 100k on this machine.
The new `_cells` adds about 9 s. The total is about 35 to 40 s, roughly 0.4 of the baseline. On
the audit's machine, where the baseline is 141 s, that is about 55 s.

Item 2.3, hoisting `n * omega / total` and `factor`, saves only O(n) work per block against the
O(n x block) elementwise passes, a few per cent. It is not the lever the plan's "if 1 and 2
leave the bands above a third of the budget" clause assumes. Allocation churn is not the
lever either: with glibc's mmap threshold raised, the current `null_form` gains only about 15%.

Wanted:
- Before coding, set a budget per part, measured at 20k on the acceptance machine, for
  example: cells ≤ 1.5 s, bands ≤ 2.5 s, everything else ≤ 1 s. Add a go/no-go prototype of
  the bands against that budget.
- Name a lever for `null_form` that is big enough to meet it. The bitwise-safe levers (finding
  2 keeps them safe) are: compute `at` once per arm; skip the `np.where` when every score is
  positive; write `_influence_at` with `out=` buffers reused per block; and share the gathers
  with `_cells` (finding 7). Together these are probably still short of 30 s at 100k. The lever
  that is large enough is a closed form for `sum_a s_a (IF(a) - c)^2`. `IF_i(a)` is a quadratic
  in `x_ij` with per-row coefficients, so the variance reduces to a few weighted power sums
  (GEMVs of `x^k`, k ≤ 4, per arm; cluster sums of the same for the cross term). That gives up
  bitwise equality. It needs a stated tolerance on `smd_weighted_se` and a check for
  cancellation, since the columns are centred only at the base-weighted mean. Because the
  study in finding 10 reads the gated, clustered form, it also needs that study re-checked.
- Decide this in the plan, not as a fallback found during implementation. Otherwise, say plainly
  that the target is not reached and propose a revised threshold to the audit owner.

### 2. major: section 2.2. Resizing the null-form blocks breaks the bitwise claim

`null_form` reduces C-ordered `(n, b)` arrays with `np.sum(..., axis=0)`, and the cluster term
does the same with `sums**2`. For b ≥ 2 numpy accumulates each column sequentially by row. For
b = 1 the array is contiguous and numpy uses pairwise summation. I checked this: summing the
same 50 columns in blocks of width 2, 3, 4, 5, 8, 16 and 41 gives identical results, while width
1 differs in 49 of 50 columns, at n = 1k, 20k and 100k.

The plan sizes blocks "so that the arms together stay within today's `_BLOCK` budget". That
changes the width from `_BLOCK // n` to about `_BLOCK // (K n)`, so different layers end with a
width-1 final block before and after the change. Those layers' `se` (and the clustered
`not_psd`) move in the last bits. That is not a change in "arithmetic", but it is a change in
the order of the reduction.

Wanted: keep `_blocks(columns, n)` exactly as it is. Holding K arms' `at` per block costs
K x 32 MiB, which is negligible against 1 GB. If the width must change, give an oracle fixture a
layer whose column count leaves a width-1 block under exactly one of the two schemes.

### 3. major: sections 0 and 2.1. The memory arithmetic is wrong, and the plan does not budget the new peak

Measured at 20k: the layer matrices held by `every` total 591 MB, out of 605 MB live after
`_sources`. Scaled to 100k that is about 3.0 GB, so the hypothesis is right. The arithmetic is
not. There are 10 banded exposures (5 confounding, 5 censoring; the 10 feedback exposures have
no law and build no layer), not 20. Each has 365 to 405 columns, not about 150, because the 100
baseline covariates encode to 355 columns. The 37,145-row count confirms this: confounding gives
12,295 rows, censoring 24,590 and feedback 260.

After 2.1, the peak is set by the largest single layer: A0's one stratum, 100k x 365 x 8 B =
292 MB. Its transients stack on top of it.
- `layout` holds the `column_stack` input and `matrix - centre` at the same time, which is
  2 x 292 MB.
- `_balance_bands._moments` computes `weighted @ (matrix - mean) ** 2` with two full `(n, C)`
  temporaries, which is 292 MB of layout plus 584 MB.
- `null_form`'s block temporaries are about 270 MB. This is measured: `time_bands` itself peaks
  at about 877 MB at 20k, which is 605 MB of layers plus temporaries. These temporaries are a
  constant cost, because blocks are sized by elements.
- On top of all this come the exposures (about 19 MB at 20k, so about 95 MB at 100k) and the
  table rows, held twice across the `replace` in `_with_time_bands`.

That adds up to about 1.0 to 1.1 GB, at the 1 GB line.

Wanted:
- Restate the hypothesis with the measured numbers.
- In `_moments`, take `d = matrix - mean; np.square(d, out=d)`. In `layout`, centre in place on
  the freshly stacked array. Both are elementwise, so both are bitwise-safe.
- Cap the `_cells` column blocks, for example at 2^22 elements. Without a cap, A0's groups of
  about 50k rows gather 146 MB blocks, and their moment temporaries take about 0.6 GB. Capping
  is bitwise-safe in F order, because each column reduces on its own whatever the width.
- Predict the post-fix peak per part and check it with the `tracemalloc` snapshot the plan
  already promises.

### 4. major: section 3, work guard. The `np.flatnonzero` recorder cannot fail on the mutation it guards against

The masks the guard targets are made by ufuncs and operators: `read & (strata == stratum)`,
`np.isfinite(column)`, `group & finite`. None of them goes through `np.flatnonzero`, or through
any function a monkeypatch on the stratum split would see. A per-covariate `np.isfinite(column)`
reintroduced into the new code passes the guard.

Wanted: wrap the exposure's covariate columns, `strata`, `group` and `rows` in an `ndarray`
subclass whose `__array_ufunc__` counts calls that take a full-length (n) operand. Assert that
the count per exposure does not grow with the number of covariates or strata: compare two
fixtures that differ only in covariate count. The old `_cells` must fail it. Run that as the
deliberate-mutation control, against the frozen copy. A seam counter would also do: count calls
to the per-column fallback and the block reducer, require zero fallback calls on a NaN-free
fixture, and require exactly the NaN columns on the missing-value fixture.

### 5. major: section 3, oracle fixtures. As specified, they cannot catch the likely regressions

- C-order gathers. A C-ordered block reduces to the same values as the 1-D sum whenever a
  group has fewer than 8 rows or the block has one column, as tested. `X[np.ix_(idx, cols)]`
  returns C order. So small fixtures pass a wrong-layout implementation. The fixtures need
  groups with 8 to 128 rows and more than 128 rows, and blocks of at least 2 columns. Add a
  direct assertion that the reducer's input is F-contiguous.
- The NaN path needs nonzero witnesses, per the scientific-changes rule in CLAUDE.md:
  - a covariate whose finite mask differs from its node-mates on one group only, so `n_units`
    and both person-time sums differ between covariates of one node (a shared per-node mask
    fails this);
  - a covariate that is non-finite on every row of one group in a stratum (no row, stratum
    still compared);
  - a `±inf` value (the old code tests `isfinite`, not `isnan`);
  - a singleton group, which takes the `spread <= 0` branch of `_weighted_moments` (the block
    form must return NaN there, not `0/0`, `inf` or a negative variance).
- The descriptive normal form throws away `centre`, `low`, `high`, `p` and `finding`. A
  `centre` regression is invisible in the table. Compare `NullForm` (`centre`, `se`, `not_psd`)
  directly. Also run the clustered fixture with `_NORMAL_FORM = "gated"`, as the study does
  (finding 10).
- Include a layer with a width-1 final block (finding 2), and compare row order positionally,
  not by key.

### 6. minor: section 1. The person-time sums are a hot spot the plan does not name

`_cells` computes `(base * exposure.stabilized)[both].sum()` for each of the 37,145 rows, an
n-length multiply and allocation every time.

Wanted: form `base * stabilized` and `base * weight` once per exposure, then gather. This is
bitwise-safe; the prototype does it. Cache `n_units` and both person-time sums by the
(stratum, group, finite-mask) key, so the 395 covariates of one node share one sum.

The stratum's run is already in ascending row order, so `run[(g == code) | (g == ref)]` gives
the `both` order with no merge.

Make three things explicit:
- `np.isfinite`, not `np.isnan`;
- the `spread <= 0` guard, applied per block (the spread is shared across the block's columns);
- rows emitted in `exposure.covariates` order.

### 7. minor: missed hot spot. The same columns are gathered three or four times

Today `_sources` gathers every covariate per stratum (`values[inside]`) only to group finite
masks, then gathers the layer again for `column_stack`. With 2.1, `np.ptp` still needs that
gather, and the lazy layout gathers a third time. The new `_cells` already reads the same
columns. At 100k each pass moves about 3 GB of data, part of it from the strided time-varying
columns (`data.time_varying[t]` is C-ordered `(n, 10)`).

Wanted: let `_cells` hand each stratum's finite-mask grouping and the per-column min/max, or the
constant flags, to the light records. That leaves only the layout build gathering. Keep the
layout itself a C-ordered `np.column_stack`: `base @ matrix` and every later GEMV depend on the
memory layout, so an F-ordered matrix would move `centre`, and with it every band.

### 8. minor: section 3 says "the existing tests pass unchanged", but they cannot

`tests/unit/test_balance_time_bands.py` reads `layer.lay` from `_sources` output (lines 96 to
247: `.lay.n`, `.score`, `.clipped`, `.matrix`, `smd(layer.lay, ...)`, `replace(layer.lay, ...)`)
and passes a `_Stratum` to `stratum_null_draws`. Those tests must change.

The light record also needs more than the plan lists:
- the layer's covariate `positions`, to rebuild the matrix;
- its column count, which `_expected_counts` reads as `lay.matrix.shape[1]` and `per_draw`
  reads as `lay.rows`;
- the cluster codes.

`gemm_columns` and `_columns` take a `BalanceLayout` and read `lay.matrix.shape[1]`, `lay.arms`
and `lay.contrasts`. They need a form that does not take the matrix, and that edits #1046's
code.

Wanted: list the test updates, and add a `layout_of(record)` helper that the tests use.

### 9. minor: section 2.1, the redraw path and #1046

`stratum_null_draws` calls `smd(layer.lay, ...)` for every layer in every batch, and sizes the
batch from every layer's `(n, gemm_columns)` before the loop.

Wanted:
- Build the stratum's layouts once, before the batch loop, never per batch, and drop them
  after the stratum.
- Build them with exactly today's construction (`np.column_stack`, then `layout`), so the
  randomization bands are unchanged with a fixed seed.
- Change only the construction site, so the rebase onto #1046 is mechanical. Re-run
  `test_balance_redraw_pass.py` after the rebase.

#1046 is still in review. If its review moves `batch_size` or `stratum_null_draws` again, the
signature change in finding 8 conflicts with it.

### 10. minor: section 5. The premise that no study reads this path is false

`tests/studies/inverse_weight_calibration_longitudinal.py` calls `covariate_balance` on
longitudinal fits (cells B-LB0, B-LB3, B-F-LB0, B-LB1 and the LBC law). For LBC it patches
`_NORMAL_FORM` to `"gated"`, so its findings come from `null_form` with the cluster cross term.
Other cells take the redraw reference. Under bitwise equality nothing moves.

Wanted: name this study, and build the oracle fixtures from its configurations: gated
normal_clustered, and randomization with a recorded seed. If finding 1 leads to a tolerance
contract, the study must be regenerated, or shown not to move, and the PR must say which.

### 11. nit: sections 1(b), 4 and the profile

- The fallback contract ("1e-12 times the column's scale, no change in any finding") is vague.
  Name the fields and give a relative tolerance with an absolute floor. Note also that under the
  descriptive reference no row has a finding, so "no finding flips" checks nothing at 100k.
- The audit's plotting cell (162 s) is about 19 s more than `covariate_balance` (141 s) plus
  `balance(table)` (1.8 s), from single runs. Measure both cells before claiming headroom for
  the plot.
- The acceptance pins one BLAS thread, while the audit ran with default threads. That is
  conservative, which is fine, but say so.

## Remediation (plan rev 2)

| # | Severity | Decision | Change |
| --- | --- | --- | --- |
| 1 | blocker | adopted | Section 0 now gives a budget per part, at 20k and at 100k. A go/no-go prototype (`evidence/part2/prototype/`) adds row-chunked `null_form` with the influence computed once and continued sequential sums. It is bitwise equal at 20k and 100k, and 4x faster (100k: 5.7 s to 1.4 s per 365-column layer). If the 100k cell still misses 30 s, I report to the audit owner and propose a threshold or the closed form, not a silent tolerance. |
| 2 | major | adopted | `_blocks` stays as it is. Chunking is over rows within a block, and a width-1 block runs unchunked. |
| 3 | major | adopted | The memory numbers are restated as measured. In-place centring in `layout_of` and the in-place square in `_moments` are added, along with capped F-ordered gathers in `_cells` and a 0.8 GB budget checked by `tracemalloc`. |
| 4 | major | adopted | The work guard is now a seam counter plus an `ndarray` subclass counting full-length ufunc operands, and the frozen old `_cells` must fail it. |
| 5 | major | adopted | The fixtures now cover group sizes, widths, width-1 blocks and chunk counts, plus the NaN and inf witnesses, a singleton group, a positional comparison, a direct `NullForm` comparison, and the gated clustered form. Mutation controls are listed. |
| 6 | minor | adopted | Products are formed once per exposure, sums are cached per (stratum, group, finite pattern), and `isfinite`, `spread <= 0` and row order are stated. |
| 7 | minor | adopted | `_cells` hands the finite-pattern groups and constant flags to the bands. The layouts stay C-ordered `column_stack`. |
| 8 | minor | adopted | The test updates are listed, along with the `layout_of` helper, the record fields and the `gemm_columns` form change after #1046 merges. |
| 9 | minor | adopted | The redraw path builds the layouts per stratum, before the batch loop, with today's construction. `test_balance_redraw_pass.py` is rerun. |
| 10 | minor | adopted | The study is named, and its configurations are oracle fixtures. |
| 11 | nit | adopted | The fallback contract is removed, since everything is bitwise. The plot cell is measured in parts, and the one-thread acceptance is called conservative. |
