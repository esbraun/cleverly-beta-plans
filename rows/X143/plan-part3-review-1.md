# X143 part 3 plan review, round 1 (adversarial)

Plan: `rows/X143/plan-part3.md` rev 1. Prototype: cleverly-tmle `claude/x143-part3` @ 93ed4090,
diffed against `5535a74b`. Read-only review; targeted probes in
`scratchpad/review3/` (`gemv2.py`, `sums.py`, `refill.py`, `count.py`), all at n <= 100k on
micro-arrays or n = 3,000 fits.

**Verdict: REVISE** (4 major, 7 minor, 3 nit).

## (1) Is each change bitwise?

Yes, in every case I could construct. Checked line by line against `5535a74b`:

- `_block_moments` vs `_weighted_moments`: same `total`, same `weights**2` sum, products
  commute (`w * x == x * w`), `np.square` equals `** 2` (numpy's scalar-power fast path, and
  `pow(x, 2)` is correctly rounded anyway), `values - mean_array` equals `values - float(mean)`.
  The axis-0 sum of an F-ordered block equals the 1-D sum of each column: 0 of 143 columns differ
  for n in {5, 9, 127, 129, 8191, 8192, 8193, 20000, 65537, 100000, 300001}, widths 1 to 7, on
  numpy 2.5.3 and the venv's 2.5.4 (`sums.py`), so numpy's 8,192-element buffer does not chunk it
  today.
- Ascending `flatnonzero` rows = boolean-mask order; `np.take` copies exactly.
- Degenerate cases: zero total raises `ZeroDivisionError` at the same python-float expression;
  `spread <= 0` gives NaN per column; NaN/inf propagate per column only (all ops elementwise);
  empty group with zero columns raises nothing in either version; empty group with columns
  raises the same `ZeroDivisionError`.
- `_table_columns`: same column values (restored level still computed on all rows, then
  subset), C-ordered like `column_stack(...)[recorded]`, float64; an F- or C-ordered
  `data.covariates` (from_frame vs from_arrays) only changes which per-column temporaries exist.
- In-place `matrix -= centre` equals `matrix - centre` elementwise; the `centre` gemv sees the
  same C-ordered operand of the same shape. Nothing reads the uncentred table after the layout
  (`del matrix` makes a stray read a `NameError`). `_band_omission`, `compute_bands`, `smd`,
  `null_form` read the same centred values as before.
- Prototype at n = 3,000 (2 and 3 arms): two calls give equal rows and `data.covariates` is
  unchanged (`count.py`).

Only behavioural difference found: see n2 (exception order).

## Major

**M1. "Two copies is the floor" is wrong: a bitwise one-copy route exists, and the section 3
evidence misreads the gemv experiment.**

- A bitwise alternative: in `_moments`, for each spread arm, form the deviation *in place* in
  `lay.matrix` (`-= mean`, `np.square(out=)`), take the same whole-matrix gemv
  `weighted @ lay.matrix`, then refill the centred table from its source (`column[rows]` per
  column, then `-= centre`). The refill repeats the exact elementwise operations that built the
  table, so the restored bytes are identical, and the gemv call is the same whole-matrix call as
  today, so its bits are untouched. Peak: one copy plus blocks.
- Cost, measured: refill of 20k x 1,090 takes 0.15 s (`refill.py`), about 0.8 s at 100k x 1,090.
  `_moments` runs once per contrast with `|spread|` arms: 2 refills for a binary ATE, 9 for a
  three-arm ATE (`count.py`). So about +1.5 s on a binary call. That still beats main's 16.4 to
  17.7 s by a wide margin from the prototype's 12.1 s. A three-arm call needs measuring.
- It matters for the row: 2 copies at p = 300 is +1.75 GB, still above X181's 1 GB plot line
  that the plan's own motivation cites. About 1 copy (0.87 GB) would sit under it.
- The plan must evaluate this route (a refill hook on `BalanceLayout`, with the over-time
  layout keeping today's copy since its table is not refillable the same way). Then adopt it,
  or reject it with measured reasons. "Theoretically best, not cheap" points to adopting it
  unless the three-arm time breaks the "no longer than main" bar.
- The gemv evidence (`evidence/part3/gemv.py`) is not what section 3 says. With
  `OPENBLAS_NUM_THREADS=1`, column blocks whose width is a multiple of 4 at aligned offsets are
  bitwise equal to the whole product in every case tested (0 differences, `gemv2.py`). The
  10,130 of 15,719 differences single-threaded come from widths 1, 2, 3 and 5. At default
  threads, aligned blocks also differ: 2 blocks for every width at 1,000 x 1,090, and every
  width-8 block at 100k x 300. That is OpenBLAS's thread partition of the output, which a block
  call cannot reproduce.
- Restate the reason that way. Also record the corollary: main's own `layout` centre and
  `_moments` variances depend on the OpenBLAS thread count. So "bitwise unchanged" holds at a
  fixed thread setting, which is fine for an in-process oracle and for the measurement (both
  commits at default threads), and should be said.

**M2. The target was fixed after measuring the prototype, and it inherits M1.**

- "At most 2.1 copies" was set beside a prototype measured at 2.0 copies, and its only
  justification is the section 3 floor. With M1 the target should be re-derived from the best
  bitwise design, about 1 copy plus blocks: for example at most 1.2 copies at p = 300, and time
  no longer than main for two and three arms.
- Fix the target before the head is measured.
- Also reconcile the baseline: X177 measured main's point balance at p = 300 as +1.8 GB, "about
  2.1 copies" of the 842 MB design. By X177's yardstick main already meets this plan's pass mark.
  The plan's yardstick (X181 p03: RSS above the pre-call level, in process, after the fit) must
  be named as the one that counts, with a sentence on why X177's reading is lower.

**M3. The oracle as specified cannot import, and the plan does not say what it proves.**

- `tests/unit/_balance_frozen/_balance_bands.py` is the pre-part-2 copy. It has no
  `BandDesign`, no `DESIGN_BAND_FORMS`, no `design_form`, and its `compute_bands` takes no
  `design=`. It also lacks part 2's empty-arm NaN guard in `null_form`.
- `balance.py` at `5535a74b` imports `BandDesign` and `DESIGN_BAND_FORMS` from `_balance_bands`
  and passes `design=` to `compute_bands`. So "imports rewritten as part 2's are (it imports the
  frozen `_balance_bands`)" fails at import. Rewired only where it imports, it would still fail
  on designs, and differ on empty-arm contrasts.
- Specify that the frozen `balance.py` imports the live `_balance_bands`. Part 3 does not change
  it, and part 2 verified it bitwise, so a failure isolates part 3. Point its over-time dispatch
  at the live `balance_time` or leave it unexercised, since the oracle covers point fits.
- If the refill route of M1 is adopted, `_balance_bands` does change. The frozen point copy then
  needs a frozen `_balance_bands@5535a74b` (a second frozen file, named for its commit) so the
  oracle still compares against code that ran on main.

**M4. Section 7 does not support closing the row.**

- (a) `omitted_confounding(nu2_estimator="plugin")` was measured only at p = 100 (P = 356, X175).
  The row is "at wide p". This plan fixes point balance on its p = 300 reading even though X181
  calls that "not a finding at the reference size", yet it waives the plugin because it is
  "under every threshold at the audit size". That is two criteria for one row.
- The plugin's cost grows in P more than linearly: it materializes (n, P), takes a `jvp` per
  column, and runs an eigen loop of up to P directional derivatives. At p = 300 (P about 1,091
  at X175's F(K-1) = 1), 3 to 3.4 designs is 2.6 to 3.0 GB, at the 3 GB line, and the time is
  unknown.
- Closing needs either a p = 300 cell for the plugin (one single-run probe on the X175 route) or
  a source-arithmetic bound on its P exponent, read against the same criterion used for point
  balance.
- (b) `refute()`: the scope's "policy refuters rebuild a dataframe per draw" has no evidence in
  any audit file (no X172/X173/X174 cell covers a policy refuter). The plasmode and reassignment
  items are X173's (plasmode one design copy, 2.37 vs 1.07 designs; reassignment X173-F5 fixed in
  #1121). X173 is not cited. The disposition row should cite X172 (noise, subset,
  `sample_limit`, negative control), X173 (plasmode, reassignment) and X174 (longitudinal), and
  either measure the policy refuters or give their per-draw cost from the source.
- (c) The per-draw hstack disposition is fine under the audit thresholds at the reference size.
  Say it with the same criterion as (a), and note that at the row's motivating 1M x 500 size it
  is one 4 GB copy per draw, removable by the scope's own candidate fix. Then the decision to
  leave it is explicit rather than implied.
- The remaining rows are supported: benchmark LP and quantile LP fixed in part 1, over time in
  part 2, plot height a display choice per X181 and the scope, `tipping_gamma` not in scope.

## Minor

- **m1. The representer path keeps the per-covariate masked loop.** `_representer_balance`
  gets only the one-copy table. Its `_weighted_moments` loop per covariate, arm and mask is the
  same cost the plan removes from the IPW path (about 9 s at p = 300). `_group_moments` applies
  there bitwise by the same argument. Use it, or state why direct fits are out of scope.
- **m2. Large-n reductions are guarded by one digest only.** Every oracle fit is under a few
  thousand rows, below numpy's 8,192-element buffer. Give the `_group_moments` guard row counts
  above it (for example 20,000 and an odd size such as 8,193 + 4,097) so that a numpy release
  that chunks 2-D reductions fails the fast suite, not only a manual measurement.
- **m3. The C-order mutation control is stopped by the guard.** `_block_moments` raises
  `ValueError` on a non-F block, so "a C-ordered block must fail the oracle" tests the guard.
  Monkeypatch a C-summing twin as part 2 did (`_c_order_block_moments` in
  `test_balance_time_scale.py`). Groups need at least 9 rows for the orders to differ; the fits
  have hundreds. Add a row-permutation mutation (descending rows) as a second order control.
- **m4. Add an in-place-centring witness.** Assert `result.data.covariates` (and a declared
  function's input) are byte-identical after a call, and that a second call gives the same table.
  `owndata` does not prove nobody else holds the array. A future `_table_columns` that returned a
  view (all rows recorded, no categoricals, no functions) would silently corrupt the fit. The
  prototype passes this today (`count.py`).
- **m5. Section 6 is incomplete.** `covariate_balance` is also called by
  `inverse_weight_calibration_designs_pilot.py` (with `functions=`, the declared path),
  `inverse_weight_calibration_families.py` and `_families_pilot.py`. List every study whose call
  reaches the point path, each "moved: none" citing the oracle. Notebooks need no refit for the
  same reason; say so.
- **m6. No risks section.** Carry part 2's section 6 "reduction order" risk: the oracle is
  bitwise against a frozen copy on the same numpy. A numpy change to 2-D reduction order fails CI
  with no real defect, and the response is a float-order contract plan, not a tolerance.
- **m7. Measurement mechanics.**
  - The p03 `balance_split` (point) block prints no table digest; only the `long_balance_split`
    path does. Section 5 needs that edit named, and the digest must cover bands and notes.
  - The 0.05 s RSS sampler is fine for a 0.4 s gemv transient, but the refill route makes
    transients shorter. Add `tracemalloc`'s peak (numpy reports to it) or `ru_maxrss` in a fresh
    subprocess as the second reading.
  - Add a three-arm cell (M1's time risk).

## Nits

- **n1.** `_declared_columns` still calls `_covariate_columns(data)[0]`, stacking a whole table
  copy only for its names. Use the list helper's names.
- **n2.** Moments now run before `smd`'s `_checked_clip`.
  - A call with a zero clipped probability now spends the moment pass before raising the same
    `ValueError`.
  - A call with both a zero-total arm and a bad clip now raises `ZeroDivisionError` where main
    raised `ValueError`.
  - Unreachable in practice as far as I can see. Either state it or run `_checked_clip` first.
- **n3.** Name the tier entry (`tests/tiers.py`), the `ci-budget.json` group, the `docs_map` area
  for the new test module, and the `docs_impact` step.

## What to change for round 2

1. Evaluate the refill route (M1): numbers for 2 and 3 arms, and the decision.
2. Rewrite section 3 with the correct gemv reading, and the thread-count corollary.
3. Re-derive and fix the target before measuring.
4. Fix the frozen-oracle imports (M3).
5. Add the plugin p = 300 reading or bound and the policy-refuter evidence before claiming
   closure (M4).
6. Fold in m1 to m7.

## Remediation (rev 2; code `16289576`)

| # | change |
| --- | --- |
| M1 | One-copy route adopted (item 5: `refill` on the layout, in-place squared deviations, `finally` refill); section 3 rewritten, with the BLAS thread-setting meaning of "bitwise". |
| M2 | Target 1.25 table copies, two- and three-arm cells, time no worse, fixed in rev 2 before any head is measured against it; the yardstick and X177's reading reconciled in the header. |
| M3 | New frozen folder `_balance_frozen_point/` from `5535a74b` (three modules). |
| M4 | C2 measured at p = 300 (3.1 GB, 3.6 copies; 16 GB extrapolated at 1M from p = 100) and made part 4; C9 cites X173; C11 and C12 get cells before close. |
| m1 | Representer path uses `_group_moments` (item 6). |
| m2 | Oracle fits above 8,192 rows; guard up to 20,000 rows. |
| m3 | Mutation controls through patched twins, plus a row-permutation mutant. |
| m4 | `data.covariates` byte-identity witness and a repeat-call witness. |
| m5 | Section 6 lists every study caller. |
| m6 | Risks section (6b). |
| m7 | Probe prints the digest and takes an arm count; three-arm cell. |
| n1-n3 | n2 stated in item 4; n3 in section 4; n1 left (names only, small). |
