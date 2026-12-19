# X142 part I-b: the table-free longitudinal families (grid design, rev 3.1)

Plan: `../plan.md` rev 2.1, "Guards" (longitudinal guard) and "Mode and order" item 2. Builds
on part H (cleverly-tmle #1228, branch `claude/x142-h`), whose `pB` term and refit it keeps.

## Why

On main, a longitudinal MTP fit whose treatment learner is `PooledHazardLogistic` is counted
by the table-backed families (`ltmle_continuous`, `sdr_continuous` and their `_index` routes),
with `table_free_density=True` adding a refusal sentence. The table those families count is
not built, so the prediction over-counts by a wide margin and refuses large fits this learner
exists for. Pilot on main 25cf70e27f (`pilot/`, n 20,000, T 2, R 2, 3 folds, width 100, B 93):

| est | route | traced peak | seconds | table-backed peak (part H pilot) |
| --- | --- | --- | --- | --- |
| mtp | tablefree | 308 MiB | 16.5 | 1.96 GiB (157 s) |
| mtp | tablefree_index | 308 MiB | 15.5 | |
| sdr_mtp | tablefree | 716 MiB | 45.3 | 2.35 GiB (378 s) |
| sdr_mtp | tablefree_index | 716 MiB | 41.1 | |

At n 100,000, width 17, B 40 (`pilot100k/`): `LTMLE` 597 MiB (45 s), `SDR` 1,773 MiB (138 s).
At X106's heaviest bins shape (T 8, 10 folds, B 320, `tablefree_index`, `pilotbig/`): 438 MiB
(52 s) at n 5,000 and 1,636 / 1,657 MiB (220 s) at n 20,000 with R 1 / 4. The two bin designs read
the same peak at width 100, B 93, where the density is not the peak; at B 320 the bins are.

## Code (cleverly-tmle, one PR on part H's branch)

1. `density_route` (its Returns gains `"_tablefree"`) returns `"_tablefree"` when the treatment learner, template and seeded
   clone, is a bare `PooledHazardLogistic`, for either bin design, ahead of the `_index` test.
   A table-free learner behind a wrapper (`_TrainingShare`, `ScreenedLearner`; each adds a
   covariate copy and the screen its own fit, none measured here) keeps the table-backed count
   and its refusal sentence (review finding 6). Families `ltmle_continuous_tablefree` and
   `sdr_continuous_tablefree` join `CONSTANTS`, `FITTED`, `EXTENSIONS`, `J2D_RELATIVE`, the
   ceiling list if the refit needs it, and `WORKER_SHARE` (`worker-share.json`, fitted from the
   `jobs` cells, X157-F7 style). A test pins `set(WORKER_SHARE) >= set(CONSTANTS)`, since
   `share()` raises `KeyError` for a family it lacks (review finding 1).
2. The flag splits in two, with `FitCounts`' docstring: the remedy wording keys on a table-free
   learner (the new families, or a wrapped one on the table-backed families), and the
   "counts a table this learner does not build" sentence keys on the wrapped case only. The
   classifier remedy's family tuple (`_memory_guard.py` near 2450, today `ltmle_continuous` and
   `sdr_continuous` only) gains the two new families explicitly, so their refusal keeps
   `ratio="classifier" with another treatment learner`; tests read the refusal text on both bin
   designs (review 1 finding 5, review 2 finding 8). `share()`'s docstring names the new keys.
3. A fit outside the fitted box takes the usual extrapolation clause.
4. `generate.py` gets an `ib/` directory (cells, fit output, constants, readings) as part H's
   `part_h/`, quoted by phrases, joined to `tests/docs_map.py`'s area as `part_h/` is. Docs:
   the reference's Memory section (a paragraph and the two families' table rows);
   `docs/technical-reference/nuisance-learners.md` ("has no family for this learner yet ...
   over-counts") and `docs/user-guide/run-time-and-memory.md` ("both checks count its smaller
   fit"), which become true for the longitudinal guard (finding 11).
5. Tests: the records hold every declared set; every fitted and checked cell reads at least
   `MARGIN`; finals read against the shipped constants; for each nonzero constant of each new
   family, zeroing it alone drops some fitted cell below `MARGIN` (finding 9). A constant held
   up only by the ceiling or the extension box, whose zeroing moves no fitted cell below
   `MARGIN`, is a term the data do not need: drop it from that family and refit, so every
   shipped constant has its witness (review 2 finding 6). A routing
   mutation (the table-free fit counted by the table-backed family) reads above the ceiling on
   the scale cells.

## Grid (`cells.py`, run through `run.py` / `child.py` as part H's runner)

Traced unless stated. Pinned to cleverly-tmle part H head `872c295fa9` (or #1228's merge
commit); `run.py` exits unless the checkout is at `EXPECT_COMMIT`. `run.sh` runs the order:
`heavy` alone, smallest first (`ORDER=ascending`), then `mid` on two drivers, then the rest on
three, each with a single-driver retry pass. Cells are tiered by expected peak apart from their set: above 6 GiB in `heavy` (one
driver alone), 3 to 6 GiB in `mid` (two drivers), the rest three drivers. A sealed cell carries
`seal: "final"` and is recorded with `set: "final"` whatever tier runs it; `origin` is recorded.

| set | cells | what |
| --- | --- | --- |
| rerun | 728 | every X106 part D `mtp`/`sdr_mtp` case with an X106 ok record, less the two default-library cells and 20 exact duplicates (one fit under two X106 family labels): binned cases as `tablefree`, index cases as `tablefree_index` |
| width | 87 | part H's width grid on both routes (width 30, 60, 100 x B 20, 40, 93 at n 20,000; T 4 pair; folds 1 and 10, R 1 and 4, T 8 at width 100; an n 5,000 slice) and the B 320 corner (T 8, 10 folds, R 1 and 4, n 20,000; `SDR` on both designs, `LTMLE` binned, its index corner being rerun cells r-n20000-024/027) |
| scale | 16 | n 100,000 at width 17, 60, 100; n 300,000 at width 17 (both) and 60; `SDR` at 500,000 and `LTMLE` at 1,000,000, width 17; and off T 2 / B 40: `LTMLE` n 300,000 at T 4 B 160, T 4 10 folds, T 2 B 93 10 folds, an index cell at T 4 width 60, and `SDR` n 200,000 at T 4 |
| rss | 16 | resident rise: width 17 and 100 at n 20,000 and 100,000; the B 320 corner on both designs; `LTMLE` 1,000,000 and `SDR` 500,000; one cell per estimator with BLAS threads unpinned |
| jobs | 24 | cold parallel fits, resident: jobs 2 and 4, folds 3 and 10, both estimators, at n 20,000 (width 17 and 100) and n 100,000 (width 17), so `fitshare.py`'s growth constraint sees two sizes per shape |
| final | 2 | sealed, off the fitted lattice: `c-sdr_mtp-tablefree-T6-R3-F5-B240-n30000` (T, R, B and n are values no fitted cell has; 5 folds is fitted in the rerun) and `s-mtp-tablefree_index-T4-F3-w60-B40-n300000` (its nearest fitted cell is the same shape at n 20,000: a 15x step in n, read as an extrapolation test) |

About 870 cells (871; the two sealed cells are counted in width and scale). The cost model (`cells.py`) is the larger of a width part and a refined-bins
part (27 bytes per unit, node and counted bin, from `pilotbig/`), with no R factor, `SDR` x 1.5:
on the high side of every pilot. Expected time about 16 CPU-hours on three drivers plus the ten
14 heavy cells alone (about 4 hours; the largest, `SDR` n 100,000 at 4 workers and 10 folds, is costed at 16 GiB on the high side and expected near 9 GiB), so about 9 hours.

## Fit (thread's work after the run)

- Relabel by `density.startswith("tablefree")` to `<estimator family>_tablefree`, never by
  appending the density (finding 10); `fitted()` counts `ib_*`; part D's table-backed rows stay.
- Records are selected by `origin` (and `set: "final"` for the sealed cells), never by the
  tier list they ran from, since heavy and mid cells record `set` as their tier.
- Draw constants: `fit.py` / `fit_families.py`, same program, objective, `J2D_MARGIN` 1.35 and
  `J2D_CEILING` 3.5, every term available. Fitted: rerun, width, scale. Checked: rss (resident
  over traced against 1.35, as `packet10.py`). Sealed: final.
- Worker share, after the draw constants: X157-F7's `fitshare.py` on an adapter of the `jobs`
  records. `rss_gap.py` writes `rise` (parent plus children resident above the pre-fit
  baseline), not X157's `adjusted` and `pss_rise_peak`, so the adapter sets G = P = `rise` and
  d = `draw_bytes` under the new I-b constants, `band` and `family` from the record's counts
  (X157's archived and drift rows, `archived/draw.json` and `november`, are left out), and checks that the baseline is like-for-like
  with `WORKER_BYTES` (both above the process before the fit). Part H's fork-artifact rule
  (`fold/allow.py`) applies to one-worker cells only; at two or more workers children are real
  worker memory and are kept. The family takes points at 3 and 10 folds.
- The relabel reads `density` from each record's case (`row["case"]` for rss and jobs rows).
- `extbox.py` for `FITTED` and `EXTENSIONS`. The box reaches n 1,000,000 for `LTMLE` and
  500,000 for `SDR` only on the shapes measured there; other large-n corners are extensions or
  extrapolate.
- Learner allowances: none; the learner's own arrays are in the traced peak.

## Design review 1 (Opus medium, 2026-12-19): NOT READY, all findings taken

1 jobs cells and `WORKER_SHARE`; 2 cost model with bins, no R factor, tiers by cost; 3 seal
recorded apart from the tier, finals with no twin; 4 the B 320 corner on both designs; 5 the
refusal remedy and flag; 6 wrapped learners keep the table-backed count; 7 large-n shapes off
T 2 / B 40; 8 resident corners and an unpinned-threads cell; 9 per-constant mutations; 10 fold
relabelling, default-library rerun cells dropped, commit pinned; 11 two more docs pages;
12 docstrings.

## Design review 2 (Opus medium, 2026-12-19): NOT READY, all findings taken

1 jobs cells at a second n (100,000); 2 the `fitshare.py` adapter stated; 3 the sealed corner
moved off the fitted lattice; 4 duplicate fits dropped; 5 `run.sh` order, heavy smallest first,
commit check; 6 a constant without a witness is dropped and refitted; 7 docstrings (`cells.py`,
`run.py`, the guard's); 8 the remedy tuple and the split flag.

## Confirmation review (Opus medium, 2026-12-19): READY WITH MINORS, minors taken (rev 3.1)
