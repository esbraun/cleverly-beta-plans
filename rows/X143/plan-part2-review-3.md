REVISE

# Review 3 of `plan-part2.md` rev 3 (X181-F4, balance over time at 100k)

Reviewed against `claude/x143-part2` at `c2677cb7`, numpy 2.5.4, one BLAS thread
(`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`), 4 cores and 15 GB, with no other heavy process
running (checked with `ps` before each timing). I ran the prototypes as the plan says. My own
scripts are in the session scratchpad (`rev4/`) and are not committed:
- `recs.py`: the record build and `layout_of` as section 2.1 specifies them;
- `recs2.py`: the same, broken down by step;
- `recs3.py`: a leaner variant of the same;
- `fill.py` and `fillshare.py`: the cost of filling the exposure matrix;
- `nf100.py` and `cells100.py`: bitwise checks at 100k;
- `rowsb.py`: the cost of building the table rows.

## Review 1 and review 2, finding by finding

| review, # | resolved? | note |
| --- | --- | --- |
| 1.1 | no | Folded into 2.1. See finding 1. |
| 1.2 | yes | `_blocks` is unchanged, and a width-1 block runs unchunked. The cell has no width-1 layer at either 20k or 100k (`rbench.py` reports 0). |
| 1.3 | mostly | The in-place centring, the in-place square and the `_cells` cap are in. The peak prediction lists the wrong parts. See finding 4. |
| 1.4 | partly | The work guard was redesigned, but its zero-call control cannot fail against the frozen copy. See finding 2. |
| 1.5 | yes | |
| 1.6 to 1.11 | yes | |
| 2.1 | no | `null_form` now meets its budget. `_cells` does not, and the record and layout line was never measured. See finding 1. |
| 2.2 | yes | The hand-off is gone, and the records come from every stratum as they do today. |
| 2.3 | yes | `ptp` is taken over the layer's own rows, and the witness and mutation control are added. |
| 2.4 | mostly | The call graph is frozen. The list and the import rule do not match. See finding 5. |
| 2.5 | yes | `layout_of` preallocates the matrix and fills it. |
| 2.6 | partly | The counter now sees full-length `__getitem__`. It still covers `_cells` only, not the record build. Its seam control is broken (finding 2). |
| 2.7 to 2.9 | yes | |

## What I checked and found sound

- **`nf5.py` is bitwise at 20k.** On all 93 real layers, `se` and `centre` are equal to today's
  `null_form`: `rbench.py 1 32768` reports 0 mismatched layers.
- **`nf5.py` is bitwise at 100k.** The plan's prototype checks only 20k. At 100k a block is 41
  columns wide instead of 209, so the chunks have a different geometry. I checked the 2 largest,
  2 median and 2 smallest layers, tiled to 100k (`nf100.py`), and all 6 are equal. The sizes ran
  from n = 1,350 to 100,000.
- **`nf5.py` reproduces today's arithmetic.** I read `_at` against `_influence_at` line by line.
  Every product and quotient keeps its operands and its association: `coef * (x - m)` is
  written as `(x - m) * coef`, which is the same IEEE result, and `denom` is
  `(2 * spread) * K`. `value` starts from `+0.0` as before. Skipping `np.where` is exact when
  every score is positive. An all-positive check over the whole layer is conservative, and a NaN
  score falls back to `np.where`. No `-0.0` can reach the continued sum, because the summed
  values are `weight * square`, with `weight > 0`, or `0.0`.
- **`cells3.py` is bitwise.**
  - At 20k it matches all 37,145 rows: `cbench.py 1` reports 0 mismatched rows.
  - At 100k I tiled A0 (365 rows) and "censoring at 5" (12,960 rows) and compared both against
    today's `_cells` (`cells100.py`). Both have 0 mismatches. At 100k the 2^22 cap splits A0's
    groups into blocks of about 83 columns, so this check covers more than one block per group.
  - The block reducer keeps `_weighted_moments`' operand order. It handles `total == 0`
    (spread NaN, so `spread <= 0` is False) the same way.
- **`null_form` meets its budget.** At 100k, `rbench.py 5 32768` took 11.27, 10.37 and 11.95 s,
  against the 12.5 s budget. At 20k it took 2.14 s, against 6.95 s for today's code.
- **`layout_of` as specified is bitwise.** Filling a preallocated C-ordered matrix column by
  column, then centring in place, gives the same array as `np.column_stack` followed by `layout`
  on all 93 layers (`recs.py 1`).
- **Building the rows is cheap.** 37,145 `TimeBalanceRow`s take 0.09 s to construct and 0.2 s to
  `replace`, so the 1 s line holds.
- **`longitudinal_exposures` is cheap.** It takes 0.23 to 0.27 s at 20k, so the 2 s line for
  everything else is credible.

## Findings

### 1. blocker: section 0, the budget. The record and layout line was never measured and is 4x over, and `_cells` is over its line, so the cell projects to 33 to 38 s at 100k

The 3 s line for "layer records and layouts" cites review 2's 1.8 s for `layout`. That figure
was measured on matrices that were already gathered. Section 2.1 adds the following steps:
- rebuilding the exposure matrix, column by column;
- a stratum gather and `isfinite`;
- a per-column `tobytes` grouping;
- a second gather for `ptp`;
- the `layout_of` fill, column by column.

I implemented exactly that (`recs.py`) and ran it on the 10 banded exposures tiled to 100k:

| step, 100k | measured s | plan line |
| --- | ---: | ---: |
| records (matrix fill, gather and `isfinite`, grouping, `ptp`) | 6.78, 7.84 | 3 (records and layouts together) |
| `layout_of`, 93 layers | 4.50, 4.93, 4.99 | |
| `_cells` (`cbench.py 5`) | 8.84, 10.44, 9.94 | 8.5 (plan's measurement: 7.95) |
| `null_form` (`rbench.py 5`) | 10.37 to 11.95 | 12.5 |

`recs2.py` breaks down where the time goes, with each step timed separately at 100k:

| step | s |
| --- | ---: |
| filling the exposure matrix column by column | 4.04 |
| stratum gather and `isfinite` | 1.10 |
| per-column `tobytes` grouping | 2.27 |
| `ptp` on an `np.ix_` gather | 2.22 |

`_cells` also measured 1.38 to 2.07 s at 20k, against the plan's 1.15 s. The column-by-column
fill of the matrix is about 3.75 s of `cells3`'s 9 to 10 s at 100k (`fillshare.py`).

Adding up the measured parts:

| part | s at 100k |
| --- | ---: |
| `null_form` | 10.4 to 12 |
| `_cells` | 8.8 to 10.4 |
| records and layouts | 11.3 to 12.8 |
| building the rows | 1 |
| everything else | 2 |
| total | 33.5 to 38 |

That is over 30 s on this machine, before the plot cell and with no margin. The plan's "27 s,
3 s margin" does not hold.

Bitwise levers exist. I measured them:
- **Fill the matrix in row blocks of 4,096 rows**, rather than column by column. It is 2.3x
  faster: 0.22 s against 0.5 s for a 100k x 405 matrix, and 2.29 s against 3.75 s for all 20
  exposures. It produces the same array.
- **Group the columns that are finite on every row without computing a per-column mask.**
  They all share the stratum's all-True pattern. Only columns with missing values need
  `isfinite` and `tobytes`.
- **Take `ptp`, and the layout itself, from row gathers of the matrix**:
  `np.take(M, chosen, axis=0)`, plus a column subset only when the pattern is partial. The
  result is a C-ordered array with the same values as `column_stack`. In `recs3.py` the
  patterns, positions, constant flags and centred matrices equal today's on all 93 layers at
  20k.

With these, the 10 banded exposures cost 2.7 s for the fill, 2.0 s for the records and 1.5 s for
the layouts at 100k: 6.2 s in all. If `_cells` and the record pass share one matrix per
exposure, the cost falls to about 3.5 s, and the fill saves about 1.5 s more inside `_cells`.
That would bring the total to about 27 to 30 s, which is tight.

These levers interact with memory. Gathering a layout from the matrix requires the matrix to be
alive, and finding 4 shows the cost: the matrix (324 MB), the layout (292 MB) and `_moments`'
`d` (292 MB) alive at once, plus the exposures and rows, exceed 1 GB. Whatever order is chosen
has to keep these three apart. One example is three passes per exposure:
1. records;
2. layouts gathered while the matrix is alive (one exposure's layouts together are about the
   size of the matrix, since its strata partition the rows);
3. free the matrix, then run `null_form` over those layouts.

`e_min` needs the candidates of every exposure first, so the records come in a first pass, and
the matrix is either rebuilt in the second pass or ordered around that.

Wanted:
- Prototype the record and layout path at 100k as it will be implemented, and put it in the
  budget table with measured numbers.
- Re-measure `_cells` with repeats and state a range, not the best run.
- Better still, time one end-to-end prototype of the whole call at 100k, with the peak measured
  by `tracemalloc` or by RSS.
- Name the levers above (or others) and the phase order that keeps the peak under 1 GB.
- If the measured total still misses 30 s, take the numbers to the X181 owner before coding, as
  section 0 already provides.

### 2. minor: section 3, work guard. The zero-call control cannot fail against the frozen copy

The counter sits "on the seam that today's code and the new code share, `_weighted_moments`".
The plan also says that the frozen `_cells` "calls it four times per (pair, covariate) and
fails". But section 3 freezes `_weighted_moments` and `balance_time._moments` into
`_balance_time_frozen.py`, and forbids that module from importing them. The frozen old `_cells`
therefore calls its own copy. A counter patched on `cleverly.sensitivity.balance._weighted_moments`
sees zero calls from it, so the negative control passes when it should fail. The two parts of
section 3 contradict each other.

Wanted: count the calls on both seams, the package function for the new code and the frozen
module's copy for the old. Alternatively, run the guard's negative control against `c2677cb7`'s
`_cells` monkeypatched to resolve the package seam. State which, so the control can actually
fail.

### 3. minor: sections 1 and 3. `DroppedStrata` is not mentioned, prototyped or compared

Today `_cells` returns `(rows, DroppedStrata)`, and the table carries it as `dropped`
(`balance_time.py:305`). It counts the strata in which no code had both group and reference rows,
together with their units. A stratum counts as compared even when no covariate emitted a row.
`cells3.py` returns rows only. Section 1 says nothing about the count, and section 3's oracle
compares "the table rows", not `dropped`.

Wanted: state in section 1 that `dropped` is computed with today's rule. Make the oracle compare
the whole table positionally: `rows`, `dropped`, the notes, `family`, `e_min` and the reference.
The no-reference-stratum witness then checks `dropped` too.

### 4. minor: section 4, the predicted peak. The parts are wrong, although the total is about right

The list includes "one exposure matrix (324 MB)" and "the largest layer's layout (292 MB)", then
says that only one of the two is alive at a time. It leaves out `_moments`' `d` from section 2.3,
which is a second 292 MB array alive alongside the layout.

I measured the layout and `_moments` phase for A0 at 100k (`recs.py 5 mem`, `tracemalloc`). It
peaked at 604 MB above the exposure's starting level, which is the layout plus the `d`
temporary. The other exposures peaked at 328 to 460 MB.

The true peak is therefore about this:

| part | MB |
| --- | ---: |
| layout | 292 |
| `d` | 292 |
| exposures | about 95 |
| table rows, held twice across `replace` | about 100 |
| `null_form` chunk buffers | a few |
| total | about 0.8 GB |

The `_cells` phase is smaller: the matrix (324 MB), `isfinite(M)` (40 MB) and the gather and
F-copy blocks (up to about 128 MB).

Wanted: restate the prediction with `d` included, and say which phase sets the peak. Note that
any lever for finding 1 which keeps the matrix alive during `_moments` breaks the 1 GB line.

### 5. nit: section 3, the frozen module. The list does not match the import rule

The import rule allows "only the dataclasses and constants that this PR does not edit". The
oracle compares `candidates`, `e_min`, `family` and the `NullForm`s, and these unedited functions
are needed for that:
- `_blocks`, which review 2 finding 4 named;
- `minimum_expected`, `_row_key`, `normal_p` and `critical_value`;
- `longitudinal_exposures`, for building the inputs.

None of them is in the frozen list, so either the rule or the list is wrong.

Wanted: copy every function the oracle executes, or change the rule to "no function that this PR
edits", with an explicit allowlist of the unedited functions it may import.

### 6. nit: section 3, memory guard. "Once per layer in `_normal`" should be once per eligible layer

`_normal` skips any layer with no eligible row before it calls `null_form`
(`_balance_time_bands.py:487`). If `layout_of` is built "per layer", ineligible layers get a
layout they never use. The guard as written would then pass an implementation that wastes that
work.

Wanted: call `layout_of` only after the eligibility check. The guard should assert once per
eligible layer and zero times for the others, with a fixture that has a fully ineligible layer.

### 7. nit: section 0 and section 4. The closure evidence and the probe are not in this checkout

`audit-evidence-X181.md` and `rows/X181/probes/p03_scale.py` exist only in commit `46326dd6`
(plans #1426). They are on neither `main` nor `claude/x143-plan-rev2`.

Wanted: cite them by commit or PR, so that whoever runs the acceptance finds the probe.

## Summary

The bitwise side of the plan is in good shape. Both prototypes are exact at 20k and at 100k, and
the oracle, the mutation controls and the witnesses cover what reviews 1 and 2 asked for. The
budget is not: section 2.1's record and layout construction costs about 11 to 13 s at 100k
against a 3 s line, and `_cells` runs 0.3 to 1.9 s over its line. The cell therefore projects to
over 30 s. Measured bitwise levers exist and bring it to about 27 to 30 s, but they interact with
the 1 GB peak, so the phase order has to be designed and prototyped before coding.

## Remediation (plan rev 4)

| # | Severity | Decision | Change |
| --- | --- | --- | --- |
| 1 | blocker | adopted | The budget is restated from measured ranges, with the record and layout path included. Review 3's three levers are adopted: row-block fill, no mask for complete columns, and `ptp` and layouts from row gathers. The matrix is shared between `_cells` and the records. A pass order (section 2.1) keeps the matrix, the largest layout and `d` apart, for a peak of about 0.7 to 0.8 GB. The total projects to 27 to 30 s, which is tight. The gate is now the end-to-end 100k measurement on the implementation, taken before the PR. If it misses, the numbers go to the X181 owner. |
| 2 | minor | adopted | The counter is installed on each implementation's own `_weighted_moments`. |
| 3 | minor | adopted | The oracle compares the whole table, `dropped` included. |
| 4 | minor | adopted | The peak prediction names the layout and `d` as the parts that set it. |
| 5 | nit | adopted | The frozen-module boundary now covers the called package functions, with a source-hash pin. |
| 6 | nit | adopted | `layout_of` is checked once per eligible layer. |
| 7 | nit | adopted | The evidence and the probe are cited by plans #1426 and commit `46326dd6`. |
