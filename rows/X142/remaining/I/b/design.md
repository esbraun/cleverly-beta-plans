# X142 part I-b: the table-free longitudinal families (grid design, rev 2)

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

1. `density_route` returns `"_tablefree"` when the treatment learner, template and seeded
   clone, is a bare `PooledHazardLogistic`, for either bin design, ahead of the `_index` test.
   A table-free learner behind a wrapper (`_TrainingShare`, `ScreenedLearner`; each adds a
   covariate copy and the screen its own fit, none measured here) keeps the table-backed count
   and its refusal sentence (review finding 6). Families `ltmle_continuous_tablefree` and
   `sdr_continuous_tablefree` join `CONSTANTS`, `FITTED`, `EXTENSIONS`, `J2D_RELATIVE`, the
   ceiling list if the refit needs it, and `WORKER_SHARE` (`worker-share.json`, fitted from the
   `jobs` cells, X157-F7 style). A test pins `set(WORKER_SHARE) >= set(CONSTANTS)`, since
   `share()` raises `KeyError` for a family it lacks (review finding 1).
2. `table_free_density` becomes `family.endswith("_tablefree")` or a wrapped table-free
   learner on the table-backed families. The "counts a table this learner does not build"
   sentence stays only for the wrapped case. The classifier remedy (`_memory_guard.py` near
   2450) covers the two new families, so their refusal keeps `ratio="classifier" with another
   treatment learner`; tests read the refusal text on both bin designs (finding 5).
3. A fit outside the fitted box takes the usual extrapolation clause.
4. `generate.py` gets an `ib/` directory (cells, fit output, constants, readings) as part H's
   `part_h/`, quoted by phrases, joined to `tests/docs_map.py`'s area as `part_h/` is. Docs:
   the reference's Memory section (a paragraph and the two families' table rows);
   `docs/technical-reference/nuisance-learners.md` ("has no family for this learner yet ...
   over-counts") and `docs/user-guide/run-time-and-memory.md` ("both checks count its smaller
   fit"), which become true for the longitudinal guard (finding 11).
5. Tests: the records hold every declared set; every fitted and checked cell reads at least
   `MARGIN`; finals read against the shipped constants; for each nonzero constant of each new
   family, zeroing it alone drops some fitted cell below `MARGIN` (finding 9); a routing
   mutation (the table-free fit counted by the table-backed family) reads above the ceiling on
   the scale cells.

## Grid (`cells.py`, run through `run.py` / `child.py` as part H's runner)

Traced unless stated. Pinned to cleverly-tmle part H head `872c295fa9` (or #1228's merge
commit). Cells are tiered by expected peak apart from their set: above 6 GiB in `heavy` (one
driver alone), 3 to 6 GiB in `mid` (two drivers), the rest three drivers. A sealed cell carries
`seal: "final"` and is recorded with `set: "final"` whatever tier runs it; `origin` is recorded.

| set | cells | what |
| --- | --- | --- |
| rerun | 748 | every X106 part D `mtp`/`sdr_mtp` case with an X106 ok record, less the two default-library cells: binned cases as `tablefree`, index cases as `tablefree_index` |
| width | 85 | part H's width grid on both routes (width 30, 60, 100 x B 20, 40, 93 at n 20,000; T 4 pair; folds 1 and 10, R 1 and 4, T 8 at width 100; an n 5,000 slice) and the B 320 corner (T 8, 10 folds, R 1 and 4, n 20,000, both designs, including the shapes X106's table refused) |
| scale | 16 | n 100,000 at width 17, 60, 100; n 300,000 at width 17 (both) and 60; `SDR` at 500,000 and `LTMLE` at 1,000,000, width 17; and off T 2 / B 40: `LTMLE` n 300,000 at T 4 B 160, T 4 10 folds, T 2 B 93 10 folds, an index cell at T 4 width 60, and `SDR` n 200,000 at T 4 |
| rss | 16 | resident rise: width 17 and 100 at n 20,000 and 100,000; the B 320 corner on both designs; `LTMLE` 1,000,000 and `SDR` 500,000; one cell per estimator with BLAS threads unpinned |
| jobs | 16 | cold parallel fits, resident: jobs 2 and 4, folds 3 and 10, width 17 and 100, n 20,000, both estimators (the worker share) |
| final | 2 | sealed, no fitted twin: `c-sdr_mtp-tablefree-T8-R4-F10-B320`, `s-mtp-tablefree_index-T4-F3-w60-B40-n300000` |

About 880 cells. The cost model (`cells.py`) is the larger of a width part and a refined-bins
part (27 bytes per unit, node and counted bin, from `pilotbig/`), with no R factor, `SDR` x 1.5:
on the high side of every pilot. Expected time about 16 CPU-hours on three drivers plus the ten
heavy cells alone (about 3 hours), so about 9 hours.

## Fit (thread's work after the run)

- Relabel by `density.startswith("tablefree")` to `<estimator family>_tablefree`, never by
  appending the density (finding 10); `fitted()` counts `ib_*`; part D's table-backed rows stay.
- Draw constants: `fit.py` / `fit_families.py`, same program, objective, `J2D_MARGIN` 1.35 and
  `J2D_CEILING` 3.5, every term available. Fitted: rerun, width, scale. Checked: rss (resident
  over traced against 1.35, as `packet10.py`). Sealed: final.
- Worker share: from the `jobs` cells as X157-F7's `fitshare.py`, a forked child read at the
  parent's rise as in part H (`fold/allow.py`).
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

