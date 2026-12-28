# X348 — Point calibration targets

## Part 1 built

The family key can cover several targets. Adding P4 to T52 admits PAR.
Replacing T55.stacked’s ATC citation with in-sample ATT stays inside P3.
Both now fail, as do dropping a pass, placing one twice and a stale exception.

In `tests/point_targets.py`, take registered studies cited by point rows.
Read positive passing `interval_calibration` records from `properties.csv`,
keeping the point legs of mixed studies. Join by study, property and exact
cell to `declared_cells().estimand`. Of 615 passes, 241 have a declaration.
All can be read in a lean checkout.

`test_point_placements` in `tests/unit/test_measured_target_inventory.py`
checks 236 placements against study settings, citations, classified support
cases and row families. Five exact keys in `UNLICENSED` cover two stacked
fits with only in-sample rows, a classifier with a density row and two
arm-mean comparisons with known-score rows. None remains unresolved.

Four fits check individual labels both ways. Extra labels are pinned as
“own row” and reported for separate review. Coverage and SE ratio below
belong only to the measured target.

| Row | Cell | Measured | Example extra label |
| --- | --- | --- | --- |
| T52.scaled_var.one_step.binary | binary_sv_one_step__widened | ATE .9545 / 1.0058 | EY0 |
| T13 | v0_par__correctly_specified | PAR .9492 / .9810 | PAF[V=0] |
| T14 | v0_ate_crossfit__correctly_specified | stratum ATE .9546 / .9940 | pooled ATE |
| T35.strata | point_stratified_t_a_v1__correctly_specified | T_a vs natural in V=1 .9489 / .9984 | T_b mean in V=0 |

## Part 2 pending

The helper returns the other 374 keys separately. Across 45 studies they
need scorer maps, study settings and truth checks on the scored scale.
Separate folds, comparisons, interventions, strata, terms and intervals.
Use exact reasons where no row applies. The first combined prototype
exceeded 600 lines before completing those checks. Size this work by
study group. Keep labels and study results unchanged.
