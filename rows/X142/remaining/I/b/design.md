# X142 part I-b: the table-free longitudinal families (grid design, rev 1)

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

1. `density_route` returns `"_tablefree"` when the treatment learner (template and seeded
   clone) is table-free, for either bin design, ahead of the `_index` test. Families
   `ltmle_continuous_tablefree` and `sdr_continuous_tablefree` join `CONSTANTS`, `FITTED`,
   `EXTENSIONS`, `TERMS` routing, `J2D_RELATIVE` (relative margin, as the other continuous
   families) and the ceiling list if the refit needs it.
2. `table_free_density` stays as the flag the refusal text reads, but its "counts a table this
   learner does not build" sentence goes: the new families count what the fit holds. The
   remedy `ratio="classifier" with another treatment learner` stays.
3. A fit outside the fitted box takes the usual extrapolation clause.
4. `generate.py` gets an `ib/` directory (cells, fit output, constants, readings) as part H's
   `part_h/`, quoted by phrases; the reference's Memory section gains a paragraph and the two
   families' rows in the constants, ranges and extensions tables.
5. Tests: the new families' records hold every declared set; every fitted and checked cell reads
   at least `MARGIN`; finals read against the shipped constants; a mutation (route the learner
   to the table-backed family) reads above the ceiling on the scale cells, and a mutation
   dropping the bins terms reads under the margin on the B 320 cells (witness that the bins
   count is live, since the pilot shows the density is not the peak at small B).

## Grid (`cells.py`, run through `run.py` / `child.py` as part H's runner)

All traced unless stated. One driver per core; memory tiers as part H.

| set | cells | what |
| --- | --- | --- |
| rerun | 750 | every X106 part D `mtp`/`sdr_mtp` case with an X106 ok record (n 2,000 to 100,000; T 2 to 8; R 1 to 4; 1 to 10 folds; B up to 320), binned cases as `tablefree`, index cases as `tablefree_index` |
| width | 78 | part H's width grid on the two routes: width 30, 60, 100 x B 20, 40, 93 at n 20,000; the T 4 pair; folds 1 and 10, R 1 and 4, T 8 at width 100; an n 5,000 slice |
| scale | 11 (incl. heavy/mid) | n 100,000 at width 17, 60, 100; n 300,000 at width 17 (both) and 60 (`LTMLE`, sealed); `SDR` n 500,000 and `LTMLE` n 1,000,000 at width 17 |
| rss | 8 | resident rise at width 17 and 100, n 20,000 and 100,000, both estimators |
| final | 3 | sealed: `x-sdr_mtp-tablefree-w100-B93-n5000`, `x-mtp-tablefree_index-w100-B40-R4`, `s-mtp-tablefree-w60-B40-n300000` |

Expected cost: about 850 cells at 15 to 220 s, so about 14 CPU-hours (about 5 hours) on three drivers plus the
heavy pair (one driver alone, about 9 GiB each). Rerun cells reuse the X106 case keys, so each
table-free reading pairs with its table-backed X106 and part H record.

## Fit (thread's work after the run)

- `fit.py` / `fit_families.py` with the families `*_tablefree`: same program, objective,
  `J2D_MARGIN` 1.35 and `J2D_CEILING` 3.5, every TERM available (the LP may zero the table
  terms). Fitted: rerun, width, scale; checked: rss (resident over traced, as `packet10.py`);
  sealed: final.
- `extbox.py` for `FITTED` and `EXTENSIONS`; the box reaches n 1,000,000 for `LTMLE` and
  500,000 for `SDR`.
- Learner allowances: none. The default library and `GLM` are not table-free; the learner's own
  arrays are in the traced peak these families are fitted to.

## Open questions for the review

1. Is one family per estimator right for both bin designs, given equal peaks in the pilot, or
   should `_tablefree_index` be its own family?
2. Is the scale slice enough to state a box up to 1,000,000 units, or should more shapes run at
   n 300,000 and above (machine limit about 15 GiB)?
3. Should the rss set be larger (part D's resident check was `packet10.py`, 1.35 margin)?
