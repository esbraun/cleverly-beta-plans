REVISE

# Review 5 of `plan-part2.md` rev 5 (X181-F4, balance over time at 100k)

Reviewed against `c2677cb7` (the #1046 head) and the branch `claude/x143-part2` at `41886e5d`, with
numpy from the cleverly-tmle venv and OpenBLAS. My scripts are in the session scratchpad
(`review5/`) and are not committed:
- `orient.py`: run detection on a square owner whose columns are taken in both orientations;
- `zerow.py`: `_cells` with zero data weights on a partially missing column, frozen against new;
- `keyless.py`: eligible layer rows that have no table key, on the empty-arm witnesses;
- `pointnf.py`: `null_form` on point-style contrasts, frozen against new (288 cases);
- `cover.py`: which oracle paths the witness panel reaches under the test's shrunk sizes.

`tests/unit/test_balance_time_scale.py` and `tests/unit/test_balance_time_bands.py` pass (106
tests), and so do `test_docs_map.py` and `test_test_tiers.py`. The three frozen modules differ
from `c2677cb7` only in their import lines and the header (checked with `diff`).

## Review 4, finding by finding

| # | resolved? | note |
| --- | --- | --- |
| 1 | yes (design), partly (gate) | The cells and records read columns in place, so there is no refill. One `exposure_matrix` is built per banded exposure, in `_normal` or `_redraws`. The plot cell is in the gate. The plan gives no projection for the plot cell, and the plot's pass rule is the one the gate can fail (finding 1). |
| 2 | partly | The baseline and the head run in one session with RSS as the gate, as asked. The scaling rule mixes up the machine with the code version and with the probe variant. It does not say how the two repeats are combined, and it does not require a quiet machine. See findings 1 and 2. |
| 3 | mostly | Partial layouts go through `np.ascontiguousarray` (`_Layer.layout`). The witnesses include column-subset layouts. The `flags.c_contiguous` assertion that was asked for is not there. The F-order control builds an F-ordered layout by hand and does not mutate the production gather (finding 7). |
| 4 | yes | Not adopted, and that is fine. The diff leaves `_longitudinal` and `_with_time_bands` untouched, so the call order is today's. Records are built in `_sources` after the omissions, and keys come from the full table index. The oracle passes a non-empty `omitted`. |
| 5 | yes | All three modules are frozen whole, so the band and table assembly is frozen too. |
| 6 | yes | `_redraws` builds M only when a stratum is banded, and deletes it after the last banded stratum's layouts. Section 2.4 states that this peak falls outside the acceptance cell. |
| 7 | yes | `_reassociated` swaps `(n * omega) / total` for `n * (omega / total)`, and the oracle fails on it. |
| 8 | yes | Section 1, item 8. |
| 9 | yes | The `ptp` range check reads blocks. The disjoint-cells bound is stated. The gate's RSS peak (659 MB) agrees with section 2.4. |

## What I checked and found sound

- **Bitwise arguments in `null_form`.** `_influence_rows` performs `_influence_at`'s operations in
  the same order. The only reorderings are commutative products (`scratch *= f[:, None]` for
  `f[:, None] * scratch`, and `np.multiply(weight, s)` for `weight * s`), and commutation leaves
  the bits unchanged. `**2` and `np.square` give the same values. `np.add.at` per chunk in row
  order is the same unbuffered sequence of additions as one call. The per-arm totals are added
  in arm order, as before. Width-1 blocks keep the whole-array code.
- **`_cells`.** `_block_moments` follows `_weighted_moments` (with `spread <= 0` per block).
  Weights are formed as `(base * weight)[index]`, which gives the same elementwise products. The
  person-time and unit sums run over the same ascending index arrays. The stable sort gives
  ascending strata with ascending rows inside each, which is `np.unique` plus `flatnonzero`. In
  `_sources`, a non-complete column that is finite on every row of the stratum gets the same key
  bytes as the shared all-True key, so the groups match today's.
- **The crash fix.** Data weights are finite and non-negative (`check_weights`), so the guard
  `any((treatment == arm) & (base > 0))` fails exactly when the arm's total is 0. That is exactly
  when `square / total` raised `ZeroDivisionError` in today's `_moments`. A contrast whose arms
  all have a weighted row is unchanged. When an arm is empty, its rows have no table key: the
  cells need a finite row on both sides, and the layer holds exactly the stratum's finite rows.
  So the NaN rows replace a raise and never replace a printed value. This is the right fix, not
  a convenient approximation.
- **Memory.** The gate's rep 1 RSS peaks are 659 MB (`covariate_balance`) and 658 MB (plot),
  against 3,382 and 3,371 MB at baseline.

## Findings

### 1. major: section 4. The pass rule measures the machine against mismatched references, and as written it fails the plot cell on the denominator alone

The rule scales 30 s by "baseline here / audit", with 141 s for the table and 162 s for the plot.
Three things make the factor wrong:

- **The plot's 162 s is not the same cell as the plot measured here.** The audit's `long` block
  ran `overlap` and `weights` before `balance`. The gate's probe is a modified `p03_scale.py`:
  with `X143_ONLY=balance` it runs `balance` alone (a three-line diff against `46326dd6`). The
  audit's 162 s is 21 s above its own `covariate_balance` (141 s), although the plot adds only
  the 1.8 s draw. Here the order flips. Gate rep 1 has the baseline `covariate_balance` at
  120.8 s and the baseline plot at 115.5 s. The table and the plot therefore get factors of
  0.857 and 0.713, and thresholds of 25.7 s and 21.4 s. The plot does strictly more work than
  the table (`_balance_object` calls `covariate_balance`, then draws), so on a quiet machine it
  passes only if the new `covariate_balance` is under about 20 s. The plan itself measures
  21.3 s.
- **The baseline commit is not the audit's commit.** The audit measured `4e57880a`, and the
  baseline here is `c2677cb7`. Between the two, `_balance_bands.py` changed by 366 lines (#1046).
  The ratio then also carries any change in speed between those commits on this cell. If
  `c2677cb7` is slower than `4e57880a`, the threshold loosens. Review 2 estimated this machine
  at about 1.4x faster than the audit's (factor about 0.71), and the rep 1 table factor is
  0.857.
- **The repeats and the noise.** The plan does not say how the two repeats combine: both under
  the line, the median, or the worse one. The two baseline `covariate_balance` repeats so far
  are 120.8 s and 133.4 s, a 10% spread (see finding 2).

Wanted:
- Use one machine factor for both cells: `f = baseline covariate_balance here / 141`. Accept the
  table under `30 f` and the plot under `30 f`. The other way is to rerun the audit's exact `long`
  block (overlap and weights first, unmodified probe) for the plot baseline here, so that 162
  compares like with like.
- Take the factor from `4e57880a`, run once in the same session. Otherwise show that
  `c2677cb7` and `4e57880a` time the same on this cell.
- State the aggregation: for example, every repeat of the head under the line, with the factor
  taken from the median baseline.
- Name the probe change (`X143_ONLY`) in section 4.

### 2. major: the gate run in progress is contaminated by concurrent load

During the gate (`p2proto/gate100.sh`), other processes ran `pytest -n 4` on the same 4-core
machine:
- a fast-suite subset (PID started 14:34: `test_balance_over_time.py`, `test_plotting_balance_time.py`,
  and others);
- my own oracle run (`pytest -n 4 tests/unit/test_balance_time_scale.py ...`, about 25 s around
  14:33), for which I apologise.

At 14:40 the load average was 3.6 to 4.9. The symptoms in `gate100.out`:
- the baseline `covariate_balance` went from 120.8 s to 133.4 s between repeats;
- the new plot took 41.3 s, against the new `covariate_balance` at 26.65 s plus a 1.5 s draw.

Wanted:
- Discard the contaminated repeats, and rerun with nothing else on the machine.
- Record `uptime` (the load average) before and after each run in the evidence.
- State the quiet-machine condition in section 4.

### 3. major: sections 3 and 5. `null_form` and `layout` are shared with the point `covariate_balance`, which neither the oracle nor the study list covers

`compute_bands` (`_balance_bands.py:1410`) calls `null_form` on every point call. The point table
builds its layout with the edited `layout` (`balance.py:870`). Point contrasts take shapes that
over-time layers never have:
- "vs the rest", where `rest` holds several arms and `spread` covers every arm;
- ATT and ATC, with `focal` set and `spread = (focal,)`, so the group arm is not a spread arm;
- point scores that can be exactly zero, where `np.where` is used.

The oracle builds only over-time contrasts (`focal=None`, one reference arm, two spread arms).
`tests/studies/inverse_weight_calibration.py` calls `_balance_bands.null_form` directly (line
757), and it reaches the clustered normal form through `covariate_balance` (the `balc` cells).
Section 5 does not name that study.

I compared the frozen and the new `null_form` on such layouts (`pointnf.py`):
- K = 2 and 3, n = 257 and 700, p = 2, 7 and 40;
- scores with and without zero entries, C- and F-ordered inputs;
- clustered and not, block widths 1, 3 and all, `_NULL_CHUNK = 200`.

All 288 cases are bitwise equal, so I expect "moved: none" to hold. The plan has to say so and
test it.

Wanted:
- Add point-style layouts to the oracle: frozen against new `null_form`, and a whole
  `compute_bands` comparison on the randomization and clustered paths (`_balance_bands` is
  already frozen).
- Name `inverse_weight_calibration` in section 5, with its cells on the normal form, and cite
  the oracle.
- Section 2.3: the empty-arm guard also runs on the point path. Say whether a point call can
  reach it. I believe the point table's own `_weighted_moments` raises first, but the plan
  should state it.

### 4. minor: section 1, item 5. `_cells` raises where `c2677cb7` returns, with zero data weights

Data weights of zero are legal (`check_weights`). `_group_moments` reduces each group on its own
before the pairs are matched, so it calls the fallback `_moments` for every column that has a
finite row in the group, whether or not the other side has one. Take a column that is finite
only on zero-weight rows of one group and on no reference row of the stratum. Today the pair is
skipped (`not rest.any()`). The rewrite raises `ZeroDivisionError` from `_weighted_moments`
(`zerow.py`: the frozen copy returns 36 rows, the new code raises).

There is a second case of the same kind. `_block_moments` raises when a whole group's weight is
0, even when no column of that group is ever compared. Today it raises only if some column is
compared.

The witnesses draw `base` from `uniform(0.5, 2.0)`, so no zero weight is ever exercised. That
also leaves the crash-fix guard's `base > 0` term untested, and the test's `_empty` helper copies
that guard word for word.

Wanted:
- Decide which columns are compared (a finite row on both sides) before the fallback moments are
  computed.
- Raise a group's zero-total error only when a compared column reads it.
- Add a zero-data-weight witness to the panel, covering a partial column and an arm whose rows
  all have weight 0.

### 5. minor: section 3. The oracle never reaches the `np.where` branch of the chunked null form

`_chunked_block_total` skips `np.where` when an arm's score is positive on every row. The panel's
laws are expit and softmax values, so 0 of the 76 layer-arms have a non-positive score
(`cover.py`). The other branch, which is today's guarded form, is never compared. A declared law
can be exactly 0 or 1, for example at a node that is deterministic given its history.
`pointnf.py` covers the branch for point contrasts, and it matches.

Wanted: add a witness whose law has zero entries for one group on some rows.

### 6. minor: section 1, item 1 and section 6. Run detection ignores orientation, so "any layout gives the same values" is not true

`_column_of` tries `owner` and then `owner.T`. When a run is extended, the code checks only that
the next column has the same owner and the next index. It does not check that the next column
matched in the same orientation. Take a square owner (n == k) with column `owner[:, 0]` followed
by row `owner[1, :]`. The two form one run, so `exposure_matrix` and `ExposureColumns.fortran`
return `owner[:, 1]` in place of `owner[1, :]` (`orient.py`: both unequal to the column stack).
`LongitudinalData` probably never builds this, but section 6 says that another layout "can only
be slower".

Wanted:
- Extend a run only when the next column matches through the same view (compare the
  orientation or `view.strides`).
- Add the square mixed-orientation case to `test_runs_of_a_matrix_are_copied_as_one_view`.

### 7. minor: section 3, the F-order control and guard

Review 4.3 asked for a `flags.c_contiguous` assertion on every layout, which would hold on any
BLAS. Instead, `test_an_f_ordered_partial_layout_is_seen` builds an F-ordered layout by hand and
asserts that its bits move (`moved > 0`). On a BLAS whose GEMV gives the same bits for F and C
input, that test fails without a defect. CLAUDE.md asks tests to tolerate library changes. The
test also does not mutate `_Layer.layout`, so it does not show that the oracle sees the
production gather go wrong.

Wanted:
- Assert `matrix.flags.c_contiguous` in `layout(owned=True)` or in `_Layer.layout`, and assert
  the same in the layers test.
- Turn the control into a monkeypatch of `_Layer.layout` that drops `ascontiguousarray`, and
  skip it, rather than fail it, when the BLAS gives equal bits.

### 8. nit: section 2.3. The family counts rows that have no table key

`_sources` marks a layer row eligible when its covariate is not constant, whether or not it has
a key. The PR leaves this unchanged. On the empty-arm witnesses, 9 and 17 of 97 candidates have
no key (`keyless.py`), and they enter `e_min` and, on the gated and randomization paths, the
family. The crash fix now lets the gated normal path return with these rows counted. This keeps
the values bitwise, but the statement that "the table changes only in that the call returns"
should add that `family_size` and `min_expected_count` count these rows, as they already do on
the randomization path. If that is unintended, open a follow-up row.

### 9. nit: section 1, item 5. The warning suppression is wider than stated

`np.errstate(invalid="ignore", over="ignore")` covers the whole block. Today's per-column path
reports an overflow on a finite column with huge values, and the rewrite silences it. The values
do not change. Either narrow the suppression or say so in the plan.

### 10. nit: text

- Section 0 calls `09de6309` "branch head". The head is `41886e5d`, which has three later
  commits (the redraw matrix free and the tests).
- Section 1, item 4 says "blocks of at most 2^18 elements". A group of more than 262,144 rows
  gives one-column blocks larger than that.
- The closure line cites `rows/X143/audit-evidence-X181.md` and `rows/X181/probes/p03_scale.py`.
  Neither is on this plans branch (`claude/x143-plan-rev2` does not contain `46326dd6`), so cite
  them by commit.
- The plan does not mention `python -m tests.docs_impact` for the handoff. The crash fix (a
  raise becomes NaN rows) is a user-visible change that the docs or the PR body should state.

## Summary

The implementation does what the plan says, and the bitwise arguments hold. I re-derived the
null-form operation order, the `_cells` reductions and the crash fix, and the crash fix is
correct and changes no printed value.

Two things stand between this and closure:
- **The pass rule.** Its plot threshold comes from a differently run audit cell, and its factor
  mixes up the machine with the commit. The running gate is also contaminated by concurrent
  tests, so its numbers cannot decide anything yet.
- **The shared point path.** `null_form` and `layout` also serve the point `covariate_balance`
  and the `inverse_weight_calibration` study, which neither the oracle nor section 5 covers. My
  288-case check found no difference.

The minors are real but narrow:
- a raise against today's return on zero data weights;
- an untested `np.where` branch;
- an orientation hole in run detection;
- a BLAS-dependent control in place of a contiguity assertion.

## Remediation (plan rev 6)

Code: cleverly-tmle `claude/x143-part2` at `1b3b9b77`.

| # | finding | change | where |
| --- | --- | --- | --- |
| 1 | pass rule unsound | The reference is the audit's own commit `4e57880a`, run here on the audit's exact blocks (`long_balance_split` for 141 s, the unmodified `long` block for the plot's 162.2 s). One factor per cell from its own block; `f` is the mean of two `4e57880a` repeats over the audit's time; the head's worse repeat must be under `30 f`. | section 4 |
| 2 | gate contaminated | That run is discarded. The gate reruns with nothing else running; the load average is logged before each process, and a process started above 1.5 is rerun. | section 4 |
| 3 | point path not covered | A point-style oracle test (binary contrast, multi-arm rest, focal arms, zero scores, C and F, clustered, widths 1, 3, 40); the point study is named in section 5. | sections 2.3, 3, 5 |
| 4 | zero-weight `ZeroDivisionError` in `_cells` | Columns with missing values, and every column when a weight total is zero, wait (`_Pending`) until their pair is read, as the per-column pass did. A test covers your case and a zero-total group (both copies raise). | section 1, item 5; section 3 |
| 5 | `np.where` branch unreached | The witnesses carry a zero score on 25 reference rows of every banded exposure: 9 of 34 layers have a non-positive arm. | section 3 |
| 6 | orientation-blind runs | A run extends only when the next column matches through the same view (equal strides); a square owner read both ways is tested. | section 1, item 1; section 6 |
| 7 | no C-order assertion | The oracle asserts C order on every layout; the control now replaces the production gather with one that leaves out the copy, and fails that assertion. | section 3 |
| 8 | keyless rows in the family | Stated as unchanged behaviour; recorded for X132 in `progress.md`. | section 2.3 |
| 9 | `over` silenced | `np.errstate` is `invalid` only. | section 1, item 5 |
| 10 | text | Head commit, the block-size wording, the evidence commit and the docs-impact step are fixed. | sections 0, 1, 6 |
