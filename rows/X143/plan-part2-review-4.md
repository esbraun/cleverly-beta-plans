REVISE

# Review 4 of `plan-part2.md` rev 4 (X181-F4, balance over time at 100k)

Reviewed against `c2677cb7` (#1046 head), numpy 2.5.4, one BLAS thread, 4 cores. The 20k fit is
the pickled one from `rev2/`. My scripts are in the session scratchpad (`rev5/`) and are not
committed:
- `layers.py`: the layer shapes per exposure, and whether a partial-pattern gather is C-ordered;
- `dups.py`: the exposures and whether any row key repeats;
- `ford.py`: `base @ g` on an F-ordered and on a C-ordered copy of the same gather;
- `refill.py`: the row-block fill of the exposure matrices at 100k (tiled 5x).

## Reviews 1 to 3, finding by finding

| review, # | resolved? | note |
| --- | --- | --- |
| 1.1 | partly | It is now gated by measurement, but the projection leaves out measured costs. See findings 1 and 2. |
| 1.2 | yes | |
| 1.3 | yes | The peak names the layout and `d`. The pass 1 peak is not listed (finding 9). |
| 1.4 | yes | The counter is on each implementation's own `_weighted_moments` (review 3.2). |
| 1.5 | mostly | The fixtures do not cover a non-empty `omitted` (finding 4) or a partial-pattern layout (finding 3). |
| 1.6 to 1.11 | yes | |
| 2.1 | partly | See finding 1. |
| 2.2 | yes | The records cover every stratum. The omitted-exposure plumbing is new and unspecified (finding 4). |
| 2.3 | yes | |
| 2.4 | partly | The frozen list does not reach the band assembly that the oracle compares (finding 5). The control asked for, a re-associated product, became a sign flip (finding 7). |
| 2.5 to 2.9 | yes | |
| 3.1 | partly | The levers and the pass order are adopted, and the gate is measured. The budget leaves out the refill in pass 3 and the plot's draw. The gate does not fix the machine or the metric. See findings 1 and 2. |
| 3.2 | yes | |
| 3.3 | mostly | The oracle compares `dropped`. Section 1 still does not state the rule (finding 8). |
| 3.4 | yes | |
| 3.5 | partly | See finding 5. |
| 3.6 | yes | |
| 3.7 | yes | |

## The pass order (section 2.1): what I checked and found sound

- **Values on the normal path.** `_normal` writes each column by key. A covariate sits in exactly
  one layer per stratum, so no key belongs to two layers. In the 20k fit the 37,145 row keys are
  all distinct (`dups.py`). Taking the largest layer last therefore moves no value. Only the
  insertion order of `TimeBands`' dicts changes, and `_with_time_bands` reads them with `.get`.
- **The rng stream on the redraw path.** The stream is per exposure (`exposure_stream` hashes
  the diagnostic and the exposure name), so the order of the exposures does not matter. Within an
  exposure, the strata keep today's order and today's skip rule (`not any(layer.eligible.any())`),
  so the same strata consume the stream. `batch_size` only splits the draws, and
  `_drawn_treatments` draws the uniforms in contiguous `rng.random` blocks, so the stream does not
  depend on the split. Even a slightly different `gemm_columns` would move no value. The layers of
  a stratum read the same `labels` in any order. Unchanged, provided each layout is bitwise
  equal to today's (finding 3).
- **The peak on the normal path, acceptance cell.** Within one stratum the layers partition the
  columns, and the strata partition the rows. So the layers of one exposure cover disjoint cells
  of M, and every layer except the largest holds at most half of M. While the small layers run,
  M plus one layout plus its `d` is therefore at most 2|M| = 648 MB. Gathering the largest layer
  while M is alive costs 616 MB for A0, and its layout plus `d` costs 584 MB. Every banded
  layer of the cell has a full finite pattern (`layers.py`): A0 is one layer covering 100% of
  M, and the second largest elsewhere is 44% of M. Adding the exposures (about 95 MB) and the
  rows (about 50 MB, held once during `time_bands`) gives about 0.75 to 0.8 GB, measured with
  `tracemalloc`. See finding 2 on RSS.

## Findings

### 1. major: section 0, the budget, and section 4. The refill in pass 3 and the plot's draw are not budgeted, so the binding cell projects to 31 to 34 s

- **The refill.** Section 2.1 fills M for every banded exposure twice: once in pass 1 and again
  in pass 3 ("Refill M"). The budget has one fill line: 2.3 s for 20 exposures. The 10 banded
  exposures take nearly all of that, because each feedback exposure has 10 columns. I measured
  the second fill at 100k with 4,096-row blocks (`refill.py`): 1.76 and 1.84 s. The
  `covariate_balance` budget therefore becomes about 29.3 s, against the stated 27.5 s, and the
  measured range becomes 29 to 32 s, against 27 to 30 s.
- **The plot.** X181-F4 is filed against `balance(result)`: 162 s, with the 30 s threshold for
  a plot from a fitted result. Section 4 accepts that cell under 30 s. `plotting.balance(result)`
  is `covariate_balance(result)` plus the draw (`_balance_object`, `_weights.py:607`), and the
  audit measured the draw at 1.8 s. The plot cell therefore projects to about 31 to 34 s on this
  machine. Under the plan as written, escalation is the expected outcome, not the fallback.

Wanted:
- Add the refill line and a plot-cell line to the budget.
- Remove the refill with a bitwise lever. `null_form` reads only the layout, the treatment
  and the cluster codes. It does not read `e_min`, the family or the reference. So in pass 1,
  while M is alive (after `_cells` and the records), compute and keep the `NullForm` of every
  layer that has a non-constant column, taking the largest layer last after M is freed. Pass 3
  then applies today's `_normal` rules (skip a layer with no eligible row, write `se` for every
  key, bands only for eligible rows) to the stored forms, with no refill and no second gather.
  Do this when the normal path is possible: on a clustered fit, or when `draws` is None. The
  work is wasted only when redraws are chosen. Under `_WORK_CAP` that happens only when
  `800 m x per_draw <= 6e10`, so the waste is small. Then measure the pass-1 peak, which now
  includes `null_form`.
- Otherwise, take the corrected projection to the X181 owner before coding, as review 3.1
  asked.

### 2. major: section 4, the gate. It does not fix the machine or the metric that the closure is judged on

- **The machine.** The audit ran on "4 cloud cores" at `4e57880a` with default threads.
  Review 2 measured this sandbox as running today's code about 1.4x faster than the audit's run:
  20 s at 20k here, against the audit's 31 s under cProfile and 141 s at 100k. The plan's
  projection, 27 to 30 s (29 to 34 s after finding 1), sits inside that spread. "The same
  machine class" does not say which instance. A pass at 29 s on a fast instance would be about
  40 s on the audit's, and the audit owner closes against the audit's numbers.
- **The metric.** The probe measures the peak as process RSS above the pre-call level, sampled
  every 0.05 s by psutil (`p03_scale.py`, `measure`). The plan predicts with `tracemalloc`. RSS
  also counts allocator retention and fragmentation from many n-length and chunk-sized
  allocations, and BLAS buffers. With 0.75 to 0.8 GB predicted under `tracemalloc`, a 0.2 GB
  difference decides the 1 GB line.

Wanted:
- Run the baseline cell (`c2677cb7`, `covariate_balance` and `balance` at 100k) in the same
  session on the same machine as the new code, and report both.
- State the pass rule against the audit's numbers. Either require the new time to be under
  30 s scaled by this machine's baseline over 141 s (and 162 s for the plot), or agree the
  machine with the X181 owner before measuring.
- Make the probe's RSS the memory gate, and use `tracemalloc` only to attribute the peak.
- Report the RSS peak of both passes: pass 1 (the M, `ptp` gather and `_cells` blocks, plus
  `null_form` if finding 1's lever is adopted) and the bands.

### 3. minor: section 0, the levers, and section 2.1, `layout_of`. A partial-pattern gather is F-ordered, and no prototype exercised one

Section 0 says that `np.take(M, chosen, axis=0)`, "plus a column subset only when the pattern is
partial", "gives a C-ordered array with the same values as `column_stack`". The column subset
`g[:, pos]` is F-contiguous, not C (`layers.py`). `base @ g` on that array differs bitwise from
the C copy in 12 of 12 shapes tried (`ford.py`, n from 50 to 20,000, p from 3 to 200). `layout`
and every GEMV in `_moments`, `_centre` and `smd` read the matrix this way. `recs3.py`'s "bitwise
on all 93 layers" covers no partial pattern: every layer of the 20k fit has a full finite pattern
(`layers.py`). The prototype casts with `np.ascontiguousarray`, but the plan text does not. That
cast also adds a third copy (row gather, subset, C copy) beside M.

Wanted:
- Specify the gather of a partial layer: the subset written into a preallocated C-ordered array,
  for example by row blocks of `M[r:r + B][:, pos]` taken over `chosen`. Assert
  `flags.c_contiguous` on every layout.
- Give the oracle a partial-pattern layer of at least about 8 columns and a few hundred rows in a
  banded exposure.
- Add a mutation control in which an F-ordered layout must fail.

### 4. minor: section 2.1, pass 1. The records are built inside the cells loop, but which exposures are banded is decided later

Today `_cells` runs in `_longitudinal`, and `_sources` runs only after `_with_time_bands` has:
- returned on a `whole` refusal (`_band_omissions`: selection, too few clusters, a weight-tools
  refusal);
- returned on `draws == 0`;
- built `omitted` (in-sample fits with undeclared nodes, and `NOT_ON_SIMPLEX`).

Pass 1 fuses the cells and the records, but the plan does not say how it learns any of these.
Records built for an omitted exposure would add its candidates and move `e_min`, the family and
every band. No oracle fixture has a non-empty `omitted`, so the oracle, which compares
`candidates` and `e_min`, would not see this. Three smaller gaps:
- The plan does not say how a record's `keys` are resolved in pass 1. Today they come from a
  global index that keeps the last position of each key.
- `longitudinal_cells` and `continuous_cells` also call `_cells`, which now reads M.
- The redraw path should gather layouts only for the strata that pass today's eligibility skip.

Wanted:
- Run `_band_omissions` and the `draws == 0` check before the cells loop.
- Build records only for exposures that have a law, are not in `omitted` and have no `whole`
  refusal.
- Resolve the keys from the full table index after pass 1, or from a per-exposure offset with an
  assertion that every key is unique.
- Add fixtures:
  - an in-sample fit in which one node is declared and one is not, so `omitted` is non-empty;
  - a `whole`-refusal call, on which the work guard checks that no record is built.
- Name the other `_cells` callers.

### 5. minor: section 3, the oracle. The frozen copy does not reach the band columns that it is said to compare

The oracle compares "the whole table", and on the randomization cell that includes `low`,
`high`, `p` and `finding`. The frozen list stops at `null_form` and its helpers. Computing the
frozen table also needs these functions:
- `time_bands`, `_normal`, `_redraws`, `stratum_null_draws` and `_finish`;
- `_columns`/`gemm_columns` and `batch_size`;
- `smd` and its helpers;
- `_drawn_treatments`, `tail_counts`, `band`, `band_rank`, `randomization_p` and `is_finding`;
- the assembly in `_longitudinal`/`_with_time_bands`.

The PR edits `time_bands`, `stratum_null_draws`, `gemm_columns` and `_columns`, so the module's
own import rule forbids them. The allowlist (`minimum_expected`, `_row_key`, `normal_p`,
`critical_value`) does not name the rest.

Wanted:
- Freeze the band assembly as well, or record golden band columns from `c2677cb7` for the
  randomization and gated-clustered cells.
- Extend the hash-pinned allowlist to every unedited package function that the frozen code
  calls.

### 6. nit: section 2.1, the redraw path's peak

The batch loop needs all of a stratum's layouts at once, so M stays alive during every stratum's
draws. That adds M, the stratum's layouts and the 256 MB batch budget, about 0.9 GB for A0 at
100k with forced draws, before the exposures. Section 2.1's "below 1 GB" is stated generally.

Wanted:
- Free M after gathering the last eligible stratum's layouts.
- State the redraw-path peak, and say that it lies outside the acceptance cell.

### 7. nit: section 3, mutation controls. A sign flip does not test bit-sensitivity

Review 2.4 asked for a re-associated product inside `_influence_at`, such as
`n * (omega / total)`. That is the class of change the bitwise claim depends on catching. A sign
flip fails under any tolerance, so it does not show that the oracle sees last-bit changes in the
chunked influence.

Wanted: add the re-association control. The sign flip can stay.

### 8. nit: section 1. The `dropped` rule is not stated

Review 3.3 asked for it in section 1.

Wanted: state that a stratum is compared when some code has both group and reference rows,
whether or not a covariate emits a row. Its units are the size of the stratum.

### 9. nit: section 2.1, the peak list

The list has three gaps:
- It leaves out pass 1. That phase holds M (324 MB) and the `ptp` row gather of A0 (292 MB, since
  A0 is one full-pattern layer), plus `isfinite` and the `_cells` blocks. That is about
  0.6 to 0.65 GB before the exposures and rows.
- It gives "about 0.1 GB" for the exposures and the rows together. Review 3 measured about
  95 MB for the exposures plus about 50 MB for the rows.
- It does not state the disjoint-cells bound from "What I checked", which is what keeps the small
  layers under 2|M|.

Wanted:
- List the pass 1 peak.
- Take `ptp` per row block, with max and min, which are exact, to avoid the 292 MB gather.
- State the bound.

## Summary

Is the pass order right? Its values and its rng stream are: the redraw stream is per exposure,
and the order of strata and the skip rule are kept. Its normal-path peak is about 0.75 to 0.8 GB
under `tracemalloc`. Two majors remain, both about whether the gate can be met and what it
measures:
- The budget leaves out the refill in pass 3 (about 1.8 s, measured) and the plot's draw
  (1.8 s). The binding cell, `balance(result)`, therefore projects to 31 to 34 s. A bitwise lever,
  the `NullForm` computed in pass 1, removes the refill.
- The gate names no machine and no baseline, although instances differ by about 1.4x, and it
  predicts with `tracemalloc` while the probe gates on RSS.

The new value risks are minor, and the oracle should catch each one once its fixtures and frozen
code are extended:
- F-ordered partial-pattern layouts;
- records built for omitted exposures;
- the band columns, which the frozen code does not reach.

## Remediation (plan rev 5)

The code now exists on cleverly-tmle `claude/x143-part2` (`41886e5d`), so rev 5 describes it.

| # | finding | change | where |
| --- | --- | --- | --- |
| 1 | refill and plot draw unbudgeted | The cells and the records no longer build an exposure matrix: they read the covariates in place (`ExposureColumns`; the data's baseline block is stored transposed). Only the layouts copy one per banded exposure, a 512-row block at a time. Group blocks are 2 MB. Measured at 100k on default threads: 21.3 s (31.8 s before these changes), so the refill question is moot. The plot cell is in the gate. | sections 0, 1, 2.2, 4 |
| 2 | gate fixes no machine or metric | Baseline and head run in the same session, interleaved, two repeats, default threads. The pass rule scales 30 s by the baseline here over the audit's 141 s (162 s for the plot). RSS is the gate; `tracemalloc` only attributes. | section 4 |
| 3 | partial-pattern gather F-ordered | Partial layouts go through `np.ascontiguousarray`; the witnesses carry partial-pattern layers; a control shows an F-ordered partial layout fails the oracle. | sections 2.2, 3 |
| 4 | records built before omissions are known | Not adopted: records are built in `_sources`, as today, after `_with_time_bands` applies the refusals, `draws == 0` and `omitted`; keys come from the full table index. The oracle passes an `omitted` exposure. | section 2.1 |
| 5 | the frozen copy does not reach the band columns | The three edited modules are frozen whole, so the band and table assembly is frozen too; no allowlist is needed, since every other import is a function this PR does not edit. | section 3 |
| 6 | redraw-path peak | The redraws build M only for an exposure with a banded stratum and free it after the last banded stratum's layouts; the peak is stated as outside the acceptance cell. | sections 2.2, 2.4 |
| 7 | sign flip is not a bit-level control | Replaced by a re-associated product in `_influence_rows`, which moves last bits only and fails the oracle. | section 3 |
| 8 | `dropped` rule unstated | Stated. | section 1, item 8 |
| 9 | peak list gaps | The cells and records hold no matrix; the range check reads 2 MB blocks; the disjoint-cells bound is stated. | section 2.4 |

New in rev 5: the oracle's witnesses found a crash on the normal reference (an arm with no
weighted row in a layer raised `ZeroDivisionError` in `_moments`). Its rows are now NaN
(section 2.3).
