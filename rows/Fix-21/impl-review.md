# Fix-21 implementation review

Reviewed 2026-12-07: diff `b6eec15a..8d08724e` (src and tests), against plan rev 2.1.
Scratch scripts are in `/tmp/claude-0/-home-user/1737229f-7d5f-5e10-99be-c4999ac72ccc/scratchpad/impl-review/`.

## Verdict: ready

There is no blocker or major finding. Fix the four minors in this row before the PR: findings 2 and 3
are docstrings, finding 4 is one test, and finding 1 can instead be recorded as part of Part A's
redesign. The nits are optional.

## Findings

| # | severity | finding |
| --- | --- | --- |
| 1 | minor | Plan item 3 says Part A's fit path passes `last`. It does not: `tests/studies/survival_calibration_continuous.py:565-575` (`read_fit`) and the oracle path `:601-610` still call `pit_reading` without `last`. Part A's study therefore reads the old rule, while `diagnostics._reading` reads the new one. No test compares the two. Land it with Part A's redesign (plan section 5) and say so in the row, or add it here. |
| 2 | minor | Some user-facing texts still state the old censoring-run rule. (a) `_pit.py:9-10`, the module docstring: "censored there in both runs, at [0, G(u_M)]". (b) `_pit.py:85-91`, `PITReading.events_per_bin`/`observed`: "at or before u_M". (c) `diagnostics.py:803`, the public `censored_pit` docstring: "A row followed past the grid's end is read as censored there", which leaves out the censoring at `last`. (d) `validation/_interpretation.py:212-214`, `FitConfiguration.observed_share`: "occurrences at or before the grid's end ... the censorings in the censoring run". |
| 3 | minor | The plan section 3 bullet on the record docstrings was not done. `engine.py:343-370` (`retention_at_time`, `retention_through_time`) never says that the censoring hazard is fitted on [0, τ) or that Ŝc(τ) = Ŝc(τ-) for the shipped learners. The public `hazard_library`/`censoring_library` parameters (`engine.py:517-520`, `longitudinal.py:578-584`) do not say that every nuisance fit now reads only follow-up up to τ. That is a behaviour change a user learner sees. |
| 4 | minor | No test covers the restricted horizons entering τ. All three sites use `max((*horizons, *restricted_horizons))`: `engine.py:1574`, `diagnostics._last` and `_interpretation.py:680`. None of the new tests uses `restricted_horizons`, so a mutation that drops them from the max would pass all of them. Suggested fix: a T1-style case with horizons [10], a restricted horizon at 30 and end 30, where the censoring slope must sit in the band, plus a control fit cut at 10. |
| 5 | nit | `pit_reading`'s `last` docstring says "``None`` reads only rows past ``grid_end`` so". With `None`, those rows read at G(u_M), not G(τ-), and a censoring at `grid_end` stays an occurrence, so "so" misstates the default. |
| 6 | nit | Some mutations do nothing once `last` is given. `past_before` in the censoring run does nothing when grid_end < last, because `wrong == at_cut == through` (measured deviation 7.6e-16 with last=4.5). It also does nothing on any curve flat at τ, which includes every shipped learner (7.9e-16 on the flat curve). `past_as_event` in the censoring run does nothing when grid_end == last (deviation 0.0). Nothing breaks: Part A uses only `no_spreading`, and (e) is declared for the survival run only. The `Mutation` comment at `_pit.py:59-65` could say this. |
| 7 | nit | T1's controls are direct Cox fits rather than the monkeypatched engine mutation the plan named. This is acceptable. The engine's censoring slope equals the direct strict window fit to 3 decimals on seeds 1-5 at both τ, so the direct fits that read through follow-up or cut inclusively are the engine under those mutations. |

## Checks

### 1. Items 1-4 and section 3: no finding

Survival engine (`engine.py:1568-1578`, `fit_job` `:1641-1656`). For `beyond = T > last`:
- cause fits on `(min(T, last), D==j & ~beyond)`;
- censoring on `(where(beyond, last, where(D>0, T-shift, T)), D==0 & T<last)`.

Longitudinal engine (`longitudinal.py:1355-1424`):
- `_NO_EXIT` segments stop at `last` with no event in any of the three fits;
- censoring status is `exit==0 & stop<last`;
- `_NO_EXIT` rows are not shifted.

Rows past τ are treated the same in both engines: they carry time `last` with no event, a censoring at τ is a non-event at τ, and a cause at τ is shifted by δ in both. `last` includes the restricted horizons in the survival engine (the longitudinal engine has none).

`test_reduces_to_the_baseline_engine[30.0, 20.0]` passes. The end=20 case asserts the censoring mass at τ, so it would catch strict/inclusive drift between the engines. The tie shift is unchanged in form.

### 2. Edge cases: no finding

- **No censoring before τ.** All censorings were set at end = τ = 20, with zero censoring events in the window. The survival engine ran with `CoxHazard` and `StratifiedNelsonAalen`, `cross_fit` False and True, and horizons [10,20] and [5,10]: all ok, retention 1. The longitudinal engine ran with cross_fit False/True, horizons [10,20] and [5]: all ok. Scripts: `edge.py`, `long0.py`.
- **Kept units and frozen plans.** `censored`, `fit_time` and `beyond` are indexed by the same `train` mask after the `_training_units`/plan restriction (`engine.py:1590-1628`). Inner folds are still stratified on the full `D`, so the generator draws are unchanged.
- **Weights.** `row_weight[train]` is unchanged.
- **Refit paths.** Bootstrap, the truncation curve (`diagnostics.py:982`) and the refutations reach `_initial` with the estimator's own horizons. The targeting reads (`_prefix`, `_NodeSource`) still use the raw segments, as intended.

### 3. `_pit._intervals` with `last`: no finding beyond nits 5 and 6

- `past = (T > grid_end) | (T >= last)` in the censoring run only.
- `at_cut` is `before` (G(T-) capped at u_M, which is G(last-)) when grid_end == last, and `through` (G(u_M) = G(last-)) otherwise. Both readings are correct (`engine.py:1711-1714, 1817-1818`).
- The survival run is unchanged.
- On the finite law with `last = CUT`: exact (0.0). (c) moves 0.225, (d) 0.0175, the inclusive `past_before` 0.04, and the tie mutation 0.015.
- `observed` drops exactly the censorings at τ, which the test asserts.
- `diagnostics._reading` passes `_last(result)`.
- `_interpretation.py:674-681` uses the same rule, `grid_end >= T & last > T`.
- The wiring is guarded: `test_a_cross_fitted_fit_reports_both_readings` and `test_the_configuration_records_the_reading` assert that the lattice has censorings at `last`.

### 4. Replay: no finding

- `fit_replay_models` fits on `code==0 & T<max T`. The Breslow model then has no censoring atom at E, so `_on_jump` sends units censored at E to `_after` (`:416-423`). `end` in `observed_levels` is the same `max(time)` (`:548`).
- `check_models` skips the rows at E.
- If every censoring is at E, `censoring is None`, the preflight reproduces the data, `replay_cell` runs, and `censoring_redrawn_share is None` (tested).

### 5. Tests: no finding

Main's src was exported to scratch and the test functions were called directly (`onmain.py`).
- On main, the replay (a) and (c), the cause and τ=15 censoring tests fail on assertions, and the 4 new PIT tests fail on the `last` TypeError.
- On this branch, the PIT/T3 subset passes (17 passed).

Seed margins:

| test | seeds | values | band |
| --- | --- | --- | --- |
| T1 survival | 1-5 | 0.52-0.63 | [0.48, 0.72] |
| T1 longitudinal | 1-3 | 0.517-0.598 | [0.48, 0.72] |
| T1 controls | | ≈ 0.3 | < 0.42 |
| T2 window fit | 1-5 | 0.664-0.726 | log 2 ± 0.12 = [0.573, 0.813] |
| T2 control (through all follow-up) | 1-5 | 0.475-0.515 | < 0.573 |

Seed 1 is the worst case: 0.044 and 0.037 above the band's lower end. The seed is fixed, so that margin is enough.

Shared-test edits:
- `test_censored_pit` (configuration and both-readings) now asserts the witness, censorings at `last`, and the counts follow the new rule.
- The baseline-engine test gains a case.

Nothing was loosened.

### 6. Docstrings and texts

These pass:
- the numpydoc form;
- the `CensoredPIT` `grid_end`/`censored_share`/`events` fields, `PIT_CAVEATS` and the plot note;
- the `censored_pit_configuration` docstring.

Findings 2, 3 and 5 list the rest.

### Tooling

`ruff check`, `ruff format --check` and `mypy` on the 11 changed files are all clean.
