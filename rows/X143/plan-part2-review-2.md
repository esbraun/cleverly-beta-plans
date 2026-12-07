REVISE

# Review 2 of `plan-part2.md` rev 2 (X181-F4, balance over time at 100k)

Reviewed against `claude/x143-part2` at `c2677cb7`, numpy 2.5.4, one BLAS thread
(`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`), on the same machine as review 1. The plan's
`bench.py` reproduces here (one synthetic 365-column layer: 20k 1.01 s to 0.32 s, 100k 5.96 s to
1.52 s), so the timings below are comparable with the plan's. The scripts are in the session
scratchpad (`rev3/`), not committed.

## Review 1, finding by finding

| # | resolved? | note |
| --- | --- | --- |
| 1 | no | The budget table exists, but the go/no-go prototype was run on one layer, and the cell has about ten. See finding 1. |
| 2 | yes | `_blocks` is kept, and a width-1 block runs unchunked. I confirmed that a width-1 block reduces differently from a continued sum (pairwise), so this is needed. |
| 3 | mostly | The in-place centring and square and the `_cells` cap are in. The per-part peak prediction is missing, and one full copy is left. See finding 5. |
| 4 | partly | The ufunc counter catches the old `_cells`, but it does not see indexing, and it does not cover the record build. See finding 6. |
| 5 | mostly | The fixtures are listed. The oracle is not frozen deeply enough to see the helpers the PR edits (finding 4), and two witnesses are missing (finding 7). |
| 6 | yes | |
| 7 | adopted, with new risks | The hand-off as written loses strata and can compute the constant flag wrongly. See findings 2 and 3. |
| 8 to 11 | yes | |

## What I checked and found sound

- **Continued sum.** `np.add.reduce(np.concatenate([acc[None], chunk]), axis=0)` equals one
  `np.sum(axis=0)` of the C-ordered `(n, b)` array bitwise in all 1,736 cases I tried:
  - n from 1 to 100,003 and b from 2 to 209;
  - chunks of 1, 2, 3, 511, 512, 513 and 4,096 rows, so including 1-row tails;
  - values spanning e^-20 to e^20, plus NaN, inf and all `-0.0` columns.

  The reason: for b ≥ 2 the iterator puts axis 1 (stride 8) innermost. The inner loop is then an
  elementwise add of one row into the accumulator, which is exact under any SIMD width, so the
  column sums run sequentially by row. Buffering is not engaged for aligned native float64.
  numpy starts the reduction from the identity `+0.0`, so the extra `0 + acc` step cannot flip a
  signed zero. A 1-row chunk only makes the concatenated array `(2, b)`, which is still
  sequential. For b = 1 the sum is pairwise and differs, which confirms that width-1 blocks must
  stay unchunked.
- **Clustered chunking.** I wrote a chunked clustered `null_form` (`rev3/nf4.py`), with
  per-chunk `observed`, `np.add.at(sums, codes[rows], residual)` in row order, and a continued
  sum of `residual**2`. It is bitwise equal to today's `null_form` in `centre`, `se` and
  `not_psd` on every case I tried:
  - K = 2 and 3 arms; contrasts with no focal arm, focal 0 and focal 1; two contrasts;
  - 5% of rows with a zero score, so `np.where` is kept;
  - a width-1 final block (n = 20k, 210 columns);
  - chunks of 1, 7, 512 and 1,000 rows;
  - 20 to 20,000 clusters.

  The same holds unclustered. `np.add.at` applies its updates in index order, so chunks in row
  order give the same sums.
- **Skipping `np.where` on an all-positive arm** is value-identical, in the mean and in the
  squares.
- **The 93 real layers of the 20k fit.** The prototype is bitwise equal to today's `null_form`
  on all of them.

## Findings

### 1. blocker: section 0, the budget and the go/no-go. The prototype covers one layer, and the cell has ten

The prototype times one synthetic layer of n x 365. The cell's 93 layers hold
sum(n_l x C_l) = 73.9M elements at 20k, which is 10.1 such layers: 10 banded exposures, each
spanning most of n. Measured on the real layers:

| part | plan budget, 20k | measured, 20k | plan budget, 100k | measured, 100k (layers and exposures tiled x5) |
| --- | ---: | ---: | ---: | ---: |
| `null_form`, 93 layers, `nf3.py` with 512-row chunks (bitwise) | 1.8 s | 2.6 to 4.1 s (today: 6.3 s) | 9 s | 17.8 s |
| `_cells`, review 1 prototype, no `TimeBalanceRow` built | 2.0 s with the rows | 2.7 s (review 1: 1.78 s) | 7 s | 11.3 s; 8.8 s without the person-time sums |
| `layout` of every layer | (in 1.0 s) | | (in 5 s) | 1.8 s, without the gathers |

On today's code, `covariate_balance` takes 20.0 s at 20k on this machine:

| part | s |
| --- | ---: |
| `_cells` | 11.5 |
| `_sources` | 1.5 |
| `_normal` | 6.45 |
| `longitudinal_exposures` and `_with_time_bands` overhead | 0.5 |

So "everything else" is credible. The two large parts are not. The projected total at 100k is:

| part | s |
| --- | ---: |
| cells | 9 to 11 |
| null form | 15 to 18 |
| layer builds | 2 to 5 |
| other | about 2 |
| total | 30 to 36 |

That is on this machine, which runs today's code about 1.4x faster than the audit's (its 20k
time extrapolates to about 100 s against the audit's 141 s). The plot cell, which must also come
in under 30 s, has no headroom left at all. The plan's sentence "Both parts are inside their
budgets" is therefore wrong for the bands at both sizes and for `_cells` at 100k. Review 1
finding 1 asked for this decision to be made in the plan, not found during implementation. It
is still open.

Wanted:
- Rerun the go/no-go on the real layer set: the pickled 20k fit's 93 layers, and the same
  tiled to 100k (`rev3/real2.py` and `rev3/scale100.py` do both). Rerun the `_cells` prototype
  at 100k the same way (`rev3/cells100.py`), including the row construction.
- Then do one of two things.
  - Name further bitwise levers and prototype them to `null_form` ≤ 9 s and `_cells` ≤ 7 s at
    100k. Candidates:
    - chunk size: 256 rows measured 2.6 to 3.4 s at 20k, against 3.7 to 4.1 s for 512;
    - `out=` buffers reused across chunks in `_influence_at`;
    - sharing `x - mean` terms within an arm;
    - for `_cells`, fewer passes per block (one `w * X` product reused per weight vector).

    Running independent layers on threads is bitwise, but it changes what "one thread"
    measures, so it needs an explicit decision.
  - Otherwise, take the numbers to the X181 owner now, before coding, with the threshold or
    closed-form choice the plan already describes.

### 2. major: sections 1.8 and 2.1. The hand-off from `_cells` misses strata that `_sources` builds layers for, and that changes values

`_cells` gathers a stratum only when it has a reference row and a row of the code
(`if not group.any() or not reference.any(): continue`). Otherwise it counts the stratum in
`DroppedStrata`.

`_sources` builds layers for every stratum of `read`, with no such test. A stratum with no
reference rows gets layers whose keys are all `None`, but whose non-constant columns are still
`eligible`. They count in `candidates`, which sets `e_min`. `e_min` in turn decides:
- the eligibility of every row of the call;
- whether a layer is skipped in `_normal`, and so whether its rows get an `se` even under the
  descriptive form;
- `family`, which sets the default draws `800 m`, `z`, and the finding threshold.

Under redraws, such a stratum also consumes the exposure's stream if it stays eligible, which
shifts every later band of that exposure.

The same applies to a column skipped for a pair because it has no finite row in one group: it
emits no table row, but its layer column still exists.

The 20k harness fit has no such stratum (every stratum holds every group), so the study
fixtures or small strata are where this shows. That is exactly where the randomization cells
run.

Wanted:
- The records cover every stratum of `read` and every column with at least 2 finite rows in
  the stratum, today's `finite.sum() < 2` rule. Strata and columns `_cells` did not gather fall
  back to today's per-stratum grouping.
- Add a witness fixture: a stratum with no reference rows and at least 2 rows with a
  non-constant covariate, under both `"randomization"` and the gated normal form.
- Make the oracle compare `candidates`, `e_min`, `family`, and each record's `keys`, `eligible`,
  `local` and covariate positions directly, not only through the table.

### 3. major: section 1.8. "`ptp == 0`, computed from the gathered block" gives the wrong constant flag

`_sources` flags a column as constant when `np.ptp` over the layer's rows is zero. Those rows
are the whole stratum's finite rows, across all groups. `_cells` gathers per group. A covariate
that is constant within each group but differs between groups (a covariate that determines the
treatment at that node, which happens in longitudinal data) has `ptp == 0` in every group block.
It is not constant in the stratum, so it must stay eligible. ANDing per-group flags drops it
from `candidates` and moves `e_min` and the family, as in finding 2.

The plan also does not say that positions within a layer keep ascending covariate order. The
column order matters: `base @ matrix` (the centre) and every GEMV can round per column
differently depending on the column's place in the BLAS kernel.

Wanted:
- Carry each group's min and max over its finite rows, and combine them over all groups of the
  stratum: the flag is `max == min`.
- Build each layer's positions in covariate order, and the layers in first-occurrence order of
  their pattern, as `_sources` does.
- Add a witness: a covariate that is constant within each group and different between groups.
  Add a mutation control: per-group flags ANDed. The oracle must fail it.

### 4. major: section 3, the oracle. The frozen copy shares the helpers the PR edits, so it compares new code with new code

The frozen `_sources` and `null_form` would call the live `layout`, `_moments`, `_centre`,
`_influence_at` and `_arm_weight`, and the frozen `_cells` the live `_weighted_moments`. The PR
edits `_moments` (2.3) and `_influence_at` (row restriction), and adds `layout_of`. A
re-association in those helpers would move both sides of the oracle equally and pass. An
example is `n * (omega / total)` for `n * omega / total`, or a hoisted `factor`. That is the very
class of error that the "bitwise" claim depends on catching.

Wanted:
- Freeze the whole call graph as of `c2677cb7` in the support module: copies of `layout`,
  `_moments`, `_centre`, `_influence_at`, `_arm_weight`, `_own_score`, `_weights`, `_blocks`
  and `_weighted_moments`.
- Add a test asserting that the frozen module imports no function from the modules the PR
  edits. Dataclasses and constants are allowed.
- Alternatively, compare against golden arrays recorded from `c2677cb7`.
- Add one mutation control inside `_influence_at`: a re-associated product. The oracle must
  fail it.

### 5. minor: sections 0 and 2.1, memory. `column_stack` doubles the largest layer, and the peak has no per-part prediction

`layout_of` as described calls `np.column_stack([col[chosen] for ...])`. The list of gathered
columns is alive beside the stack: 292 MB each for A0 at 100k. Centring in place removes the
other copy, but not this one.

The peak then sits in `_moments`, where the layout and `d` each take 292 MB, alongside:
- the exposures, about 95 MB;
- the table rows, held twice across the `replace` in `_with_time_bands`.

That comes to about 0.75 to 0.8 GB, against the plan's 0.8 GB budget.

Wanted:
- Preallocate `np.empty((rows, C))`, which is C order, and fill it column by column. That is a
  copy, so it is bitwise.
- Write down the predicted peak per part (layout, `_moments`, `null_form` chunks, `_cells`
  blocks, rows), as review 1 finding 3 asked, and check it against the `tracemalloc` snapshot.

### 6. minor: section 3, the work guard. It does not see indexing, and it does not cover the record build

`__array_ufunc__` counts ufuncs only. A per-covariate full-length boolean gather, `values[inside]`
or `column[mask]`, goes through `__getitem__` and is not counted. That is exactly what
`_sources` does today, and what section 1.8 removes, but the guard covers `_cells` only.

The seam counter for the fallback also needs a named seam. If it counts a new private
function, the frozen old `_cells` never calls it, so the old code passes the "zero fallback
calls" check.

Wanted:
- Count `__getitem__` calls with a full-length index array as well.
- Run the same covariate-count comparison on the record build.
- Put the fallback counter on `balance_time._moments`/`_weighted_moments`, which the old code
  calls four times per row.

### 7. minor: section 3, fixtures. Two witnesses are missing

- No fixture is named with a clustered layer where `not_psd` is True. On every fixture I built,
  `not_psd` was all False, so a mutation of the flag or of the cross term's sign within the
  chunks could pass.
- No fixture is named where an arm's score is zero on some rows while the influence there is
  non-finite. Without it, a positive-score skip applied when a score is zero (`0 * inf = nan`
  against `np.where`'s `0.0`) is invisible.

Wanted: add both witnesses, plus the corresponding mutation controls.

### 8. minor: section 1.4. The F-contiguity check is on the wrong arrays

The pairwise-per-column property holds for the arrays passed to `np.sum(axis=0)`: `w[:, None] *
X` and `w[:, None] * (X - mean)**2`. It does not hold just because the gather is F-ordered. Those
products are F-ordered today only because numpy's `order="K"` follows the F operand. A change to
`out=` buffers allocated in C order would break that silently on groups of 8 rows or more.

Wanted: allocate the reducer's buffers with `order="F"` (or pass `out=` buffers in F order), and
assert F-contiguity on the arrays actually reduced.

### 9. nit: section 2.2. The continued sum needs its precondition stated and its own unit test

The trick is correct (see "What I checked"), but it rests on three things:
- b ≥ 2;
- `acc` and the chunk being C-contiguous float64;
- numpy putting the stride-8 axis innermost.

Wanted:
- Name the helper and state its precondition in its docstring.
- Add a direct unit test against `np.sum(axis=0)`, over 1-row tails and widths 2 and 41.
- Assert `width >= 2` at the call.

That way a numpy change shows up in a 1-second test, not only in the oracle.

## Remediation (plan rev 3)

| # | Severity | Decision | Change |
| --- | --- | --- | --- |
| 1 | blocker | adopted | The go/no-go was rerun on the 93 real layers and 20 real exposures, at 20k and tiled to 100k. `nf5.py` (chunks sized by elements, influence once with `out=` buffers, hoisted constants, `np.where` skipped, continued sums) gives `null_form` in 2.0 s at 20k and 12.0 s at 100k, bitwise on all 93 layers. `cells3.py` (one C matrix per exposure, F gathers) gives 1.15 s and 7.95 s, bitwise on all 37,145 rows. The budget is restated from these: 27 s at 100k on this machine. The escalation path, which comes before any tolerance, is kept. |
| 2 | major | adopted | The hand-off is removed. `_sources` builds records from the same strata and finite patterns as today, every stratum included. A test compares `candidates`, `e_min`, `family` and the records directly. A no-reference-stratum witness is added. |
| 3 | major | adopted | The constant flag is `np.ptp` over the layer's own rows, as today. A between-group-only constant witness and a per-group-flag mutation control are added. |
| 4 | major | adopted | The frozen module copies the whole call graph from `c2677cb7`, and an import test forbids package functions that the PR edits. A sign-flip mutation inside the chunked influence is added. |
| 5 | minor | adopted | `layout_of` preallocates and fills column by column, with no `column_stack` second copy. A peak prediction per part is given (about 0.75 GB). |
| 6 | minor | adopted | The fallback counter is on `_weighted_moments`, which the old code calls, so it fails the zero-fallback check. The ufunc counter also counts full-length `__getitem__`. |
| 7 | minor | adopted | `not_psd` True and zero-score non-finite influence witnesses are added. |
| 8 | minor | adopted | The reducer allocates its summed arrays in F order with `out=` and asserts F-contiguity on them. |
| 9 | nit | adopted | The continued-sum helper states its precondition, asserts `width >= 2` at the call, and has its own unit test. |
