# X131 Part C implementation review (claude/x131c, 4e179ed7..HEAD)

Reviewed: `_pit.py` (path_intervals, null_wald/pit_reading groups+weights, step_test),
`_path_calibration.py`, `survival/longitudinal.py` (`_clock_rows`), `diagnostics.py` dispatch,
plotting/assessment callers, tests, docs. Targeted run: `tests/unit/test_path_calibration.py`
12 passed (48 s). Probes in /tmp/claude-0/x131c/review/ (probe1-4.py).

Verified correct (no finding): longitudinal at-risk sets and node order (`data.event` and
`data.uncensored` are cumulative, so `passed`/`free` give "uncensored through t, event-free before t"
for the event clock and "uncensored before t, event-free before t" for censoring; this matches
`sequential.py:1537` and `HazardInputs.at_risk`); declared nodes skipped (tilted ones read as
fitted, since they are not in `known_censoring_nodes`); all-cause sum over causes at the observed
level, or `.observed` on multi-node/MTP fits; first draw via `repeats[0]`, with its note; history
leak (later blocks and treatments set to 0; A_t and L_t are observed for a unit censored at t);
the `with_markov_order` arrays keep the full history. Continuous pass: tie rules match
`_fit_cap`'s δ-shifts (death (entry, stop]; visit stops before a death; censoring [entry, stop]
less a death or visit at the stop, so a visit-time jump is read in the post-visit window);
`_model_index` maps each unit to the fold model that excluded it; visit gaps restricted to k < cap;
the residual includes the firing jump. Unit and cluster sums and weights enter `null_wald` and
`step_test` as the plan states. No path reading sets `passed` or `scope_sentence`. Clusters, weights
and `repeats=2` run end to end on LTMLE (probe1). The clock pass costs 0.09 s of a 23.6 s fit
(n = 600, probe2).

| # | sev | file:line | defect | failure scenario | fix |
|---|---|---|---|---|---|
| 1 | should-fix (user-facing crash; docs say it works) | src/cleverly/plotting/_continuous.py:525, :794-799 | Plotting was not adapted to the new readings. `_CURVE_WORDS` has no `"visit"`. `_local_panel` reads the `predicted_k` bin columns, which a `per_step` "where" table does not have, so `bins = 0` | probe3/probe4: `plotting.calibration(local_calibration(ltmle_fit))` raises `ZeroDivisionError`. `plotting.calibration(censored_pit(continuous_longitudinal_fit))` raises `KeyError: 'visit'`. `continuous-time-longitudinal.md:289` and its plot-table row say `calibration(censored_pit(result))` draws the clocks | Add `"visit"` (and wording for the event clock) to `_CURVE_WORDS`. Give `form == "per_step"` its own panel (predicted against observed residual by group), or refuse it explicitly. Add a plot smoke test per family |
| 2 | should-fix | src/cleverly/survival/longitudinal.py:2120-2241; src/cleverly/survival/_memory.py:986-990 (unchanged) | Plan §4 requires the memory check to add the clock pass. `longitudinal_memory` has no term for it. The pass rebuilds the segment design (`nuisance.design`, rows×d), copies `X[visit_rows]`, and builds J+2 `GridHazards`. Each block holds about 5 grid-sized float copies at once (dD stays alive while dC, its concat/diff and the `log1p`/`where` temporaries exist), but the `prefix` phase budgets `REDUCE_COPIES = 3` | A fit near `max_memory_bytes` passes `check_longitudinal_memory`, then peaks above the prediction in `_clock_rows`, after all the targeting work is done | Add a `clock` phase to `longitudinal_memory`: standing + 2·rows·d + (J+2)·rows·16 + about 6·REDUCE_CELLS·8. Or `del dD` before the censoring block and reuse the fit's X |
| 3 | should-fix (test gap, plan §5 mutation) | tests/unit/test_path_calibration.py:204-236, :266-282 | Nothing can detect the survival clock being read at a regime's level instead of the observed level. The node-order test builds its expected arrays with `_observed_hazards` itself (circular). The witness halves every level | Changing `_observed_hazards` to index level 0 (or the `"always"` plan) passes every test | Add the M1 mutation: on the fixture, compare the clock's survival hazards with `initial.hazards[i, :, A_i, :].sum(-1)` computed in the test from `frame["A"]`. Assert that it differs from the level-0 read on treated units (the nonzero witness: the law has an A effect) |
| 4 | should-fix (test gap) | tests/unit/test_path_calibration.py:319-386 | The constant-jump tie test cannot tell which window a visit-time censoring jump is read from (plan §5: "censoring window off by one segment"). Nothing checks that each fold model predicts only its own held-out units. The non-follower test only spies `slot is None`. It never shows that the product differs from the slot design | Reading the censoring jump at s_{k+1} in segment k's pre-visit window (risk incl. stop on a visit exit, `closed=False` in k+1), or `index = zeros`, passes every test | Use a jump function that depends on the window (for example ε·(1+x_k[L])) and compare one unit's product with a hand computation from `fits.censoring[fold]`. Add a fold-index witness: patch fold m's model to return 0 and check that only fold-m units change |
| 5 | should-fix (test gap) | src/cleverly/survival/_pit.py:262-270, :894-905; tests | `groups=` and `weights=` in `null_wald`/`pit_reading` and `step_test`'s unit sums, weights and `same_half`/`permute_x` have no test that can fail. The only `groups=` call is `np.arange(n)` (the identity) | Ignoring `groups` (row-level covariance on visit gaps or clusters), or dropping `weights`, leaves every test green | Unit tests: duplicate each row twice under one group and check that the statistic equals the single-row statistic, and that `groups=None` differs. Multiply the weights by a constant: no change. Check that one unit's weight changes the statistic. For `step_test`, a hand two-unit sum, plus a `same_half` mutation that rejects on correct residuals |
| 6 | should-fix (plan §5 witnesses missing) | tests/unit/test_path_calibration.py | Plan §5 lists refusal and withhold tests and per-path witnesses that are absent: eliminated competing event (`ELIMINATED_PIT_REFUSAL`); a declared retention node (mutation: retention 0.7 against a declared 1); no censored unit; `SurvivalCTMLE` note; `n_repeats > 1` note; `cap = 0` visit withhold; clusters; weights; competing risks; `TimeToEvent` grid; repeated outcome; `markov_order`; SDR/IPSI; pooled hazards and pooled censoring; `joint_learner`; multi-node `observed`; `msm=` | Each of those branches (for example `modelled` skipping `known_censoring_nodes`, or `data.eliminated`) could be deleted with no test failing | Add the cheap ones at least: eliminated refusal, declared node with its mutation, the no-censoring and cap-0 withholds, multi-node `observed`, competing risks, clusters with weights (n ≥ 200 clusters, or assert the too-few reason), and the repeats note |
| 7 | should-fix (docs) | docs/technical-reference/longitudinal-tmle.md:1633-1635; docs/roadmap.md:153, :1616-1617 | The longitudinal page says the test file checks "each withhold and refusal". It does not (finding 6). The roadmap still says `censored_pit()` on a longitudinal fit "refuses with this item's id until Part C" and "Part C has no plan yet" | A reader trusts refusals that no test covers. The roadmap contradicts the code | Narrow the sentence to what is tested (or add the tests). Update roadmap rows 153 and 1616-1617. Plan §7 also lists `nuisance-learners.md`, `validation-methods.md` and the user-guide diagnostics section, which were not touched |
| 8 | nit | src/cleverly/survival/longitudinal.py:2221 | The visit jumps are clipped to [0, 1]. The fit bounds an unscheduled jump of 1 or more to 1 − JUMP_BOUND (`_grid_block`). So a survived jump of 1 gives `log1p(-1) = -inf`, which reaches 0 under `errstate(divide="ignore")`. The docs say the jumps are "bounded as the fit bounds them" | Only on extrapolated jumps of at least 1. Numerically it is 1e-8 against 0 | Apply the fit's rule, or say "clipped to [0, 1]" in the docs |
| 9 | nit | src/cleverly/survival/_pit.py:812-815 | `path_intervals` builds `own` (dead code) and wraps a plain product in `errstate` | none | Delete both |
| 10 | nit | src/cleverly/survival/_pit.py:879-882 | The per-step test's minimum counts units or clusters, but the reason text says "too few rows to split: ... at least 200" | Probe1: 100 clusters gives "too few rows". The rows number in the thousands | Say "units (clusters under id=)" on the per-step form |
| 11 | nit | src/cleverly/survival/_path_calibration.py:434 | The continuous censoring withhold tests `event == 0` over all time, including censorings after the last target time | Every censoring after τ: the clock is read with 0 fires and prints `TOO_FEW` instead of "no unit is censored" | Test `(event == 0) & (time <= horizons[-1])` |

Not findings (checked): no verdict is printed (registry rows absent; `passed` stays None);
blip/structural results are other families; `result.data` is never None on the longitudinal
family; continuous-time data has no clusters, so unit grouping is correct there; the
`censoring_observed` used is out of fold on every fitted path (`cross_fit_predictions`, with
`groups=data.cluster`).

## Remediation (cleverly-tmle `claude/x131c` c10889f8)

| # | done |
|---|---|
| 1 | `_CURVE_WORDS` holds `"visit"`; a `per_step` reading draws `_step_panel` (predicted and observed mean residual by group, zero line) with its own note and heading; figure width scales with the clock count; `test_the_plot_draws_each_familys_readings` draws both functions on both families |
| 2 | `_memory.longitudinal_memory` adds a `clock` phase (segment design and its visit copy, per-row scales, `CLOCK_COPIES = 5` grid copies per reduce block); `_clock_rows` sums cause jumps into one accumulator and frees each block's arrays. The traced-peak guard test (`test_the_memory_guard_bounds_the_measured_peak`), which failed without the phase, passes |
| 3 | The node-order test reads the expected hazards from `initial.hazards` at each unit's own arm, with a witness that the regime-0 level differs on treated units (M1) |
| 4 | The tie test's jumps are ε in the baseline window and 2ε after the first visit, so a visit-time jump read in the wrong window fails it; the observed-design test checks every segment is read by its own unit's fold model (two or more folds) |
| 5 | `test_the_wald_test_sums_the_rows_of_a_unit` (duplicated rows: unit sums equal the single-row statistic, rows double it; constant and uneven weights); `test_the_per_step_test_weights_units_and_its_same_half_control_rejects` |
| 6 | Added: eliminated-event refusal, declared node with its control, no censored unit, several draws' note, clusters and weights wired into both readings. Competing risks, the `TimeToEvent` grid, SDR, IPSI, pooled hazards and censoring, `joint_learner` and `msm=` are read through the same stored arrays the witnesses cover and run end to end in the study cells (LF5, LF6, LF7); not added as unit fits |
| 7 | Doc sentence narrowed to what is tested; roadmap rows updated; `nuisance-learners.md`, `validation-methods.md`, `user-guide/plots.md` cross-reference the new section |
| 8 | Docs say the censoring and visit jumps are clipped to [0, 1]; the death jumps bounded as the fit bounds them |
| 9 | Dead code removed |
| 10 | `TOO_FEW_UNITS_TEXT` on the per-step form |
| 11 | The continuous censoring withhold reads the clock's own fires (censorings by the last target time) |
