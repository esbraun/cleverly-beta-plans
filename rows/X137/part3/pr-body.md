## Summary

X137 part 3 closes audit finding X165-F11: memory at 1,000,000 rows for `BlipProjection`, `StructuralNestedMean`, the learned regimen and separable effects. Every estimate is bit for bit what `main` gives.

- History designs become row sources (`HistoryRows`, `CovariateHistoryRows`, `covariate_rows`): a cross-fit builds the rows it asks for instead of holding one full design per regimen and node.
- `BlipProjection` slims node fits in the loop (`NodeFits`), keeps one node sub-panel alive, builds from-node baselines from parent rows, and the result rebuilds sub-panels on read.
- `StructuralNestedMean` builds H_t per regression inside one fit scope.
- The separable walk forms hazards, scores and steps one row block at a time (`_BLOCK_CELLS`); every sum over units runs on a full-length array, so the block size cannot move a result. Its `hazard_separable` guard constants are refitted on the same 98 fitted and 3 checked cells, retraced on the row-blocked walk.

## Evidence (plans PR #1534, `rows/X137/part3/evidence-part3.md`)

- Equivalence against base c68e26fb: 36/36 route cases bitwise at one and four BLAS threads. All 23 study slices are bitwise after ed08a3c1, which keeps the stacked history in the old memory order. Separable rerun at the row-blocked walk: `separable_effects` and `separable_effects_properties` bitwise, regenerate false, 10/10 route cases bitwise.
- Lines are Eric's decisions of 12-09: 8 GB plus one widest history design, and for blip 8 GB plus 2 designs plus records. 1M two-point extrapolations of the candidate peak above data:
  - blip 14.16 GB of 22.27
  - SNMM 2.98 of 11.29
  - learned regimen 4.03 of 11.02
  - separable 6.90 of 8.51 (23.0 before the row blocks)
- No study regenerates.

## Costs

- SNMM: a fit takes 1.5 to 1.8 times as long at 100,000 rows by 100 covariates, because rows are gathered from the baseline and time-varying blocks. Stated in the docstring and the technical reference.
- Separable: 1.29 times as long at 100,000 units and 0.67 times at 300,000. Stated in the reference.
- The learned regimen and blip gather each fold's regimen history rows per cross-fit. This adds time at small n and holds no full design.

## Shared-test edits (pre-approved; each is needed by the change and lowers no floor)

- `test_longitudinal_mixed_node(_mutations)`, `test_longitudinal_mtp_censored`, `test_longitudinal_markov_order`, `test_option_markov_order_{design,witness}`, `test_sequential_design`, `test_structural_nested_mean(_design)`: their patch points move from full designs to row sources. They assert the same values.
- `test_planned_fits_parity._SAME_GUARD`: the guard now reads the shared route.
- `test_longitudinal_design_rows`: the whole-design check freezes both `plan_designs` (hazard) and `HistoryRows` (iterated mean, SDR), and asserts each patch is reached.
- `test_history_rows`: pins the stacked layout (C order).
- `test_separable_effects_law`: `_factor_fit` reads the row-blocked walk. A new test splits the panel into many uneven blocks and checks the fit bit for bit.
- `test_longitudinal_memory_guard`:
  - the in-range count goes from 97 to 94, because the three hazard_separable checked cells move to `separable/`;
  - a new test checks that the reference quotes the refit and that the checked cells' bound is between 1 and 3.5;
  - the separable mutation control drops only `RSJ`, since `RT` is no longer a constant (1.36, then 0.23).
- Guard constants refit: `tests/diagnostics/x106_j2d_memory/separable/`, the one hazard_separable cell of `pooled/cells.jsonl` retraced, and the generated literals. The margin of 1.35 and the factor of 3.5 are unchanged. The fitted cells read 1.35 to 2.30 and the checked cells 1.38 to 1.39.

## Docs

The docstrings of `StructuralNestedMean` and `BlipProjection` gain cost notes. The structural-dynamic-effects reference states the SNMM cost. The longitudinal-tmle reference gains the separable row-block paragraph, its time cost and the refit readings.

Docs-waiver: docs/user-guide/longitudinal-estimators.md: no estimator option, default or result changes; the one memory figure on the page is the pooled hazard fit, which this change does not touch.
Docs-waiver: docs/user-guide/longitudinal-plans.md: plans and their routing are unchanged; only how the outcome design's rows are built changes, bit for bit.
Docs-waiver: docs/user-guide/longitudinal.md: the memory check and its options are unchanged.
Docs-waiver: docs/user-guide/methods-learners.md: the learner assessment reads the node fits' fold counts off the slim fits; what it reports is unchanged.
Docs-waiver: docs/user-guide/refutation.md: the blip history check reports the same statuses; only which fit object it reads changes.
Docs-waiver: docs/user-guide/survival-competing-events.md: separable estimands, options and results are unchanged; the page states no memory or time figure for them.
Docs-waiver: docs/user-guide/survival-fitting.md: the 2 GiB refusal and max_memory_bytes are unchanged; a separable fit is predicted lower, which the page does not quantify.
Docs-waiver: docs/user-guide/survival.md: no survival option, default or result changes.
Docs-waiver: covariate_rows: a row form of covariate_history for internal row sources, documented by its docstring; no page names covariate_history either.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015s36CntgJUrMw9RZfsVpFj
