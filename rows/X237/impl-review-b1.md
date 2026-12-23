# X237 Part B: implementation review 1

**Verdict: merge after fixes.** Another review of the fixes is needed, because there are major findings.
Diff `0852d185...89ed7d21`, plan-b rev 7. Fresh context, read only, in a lean checkout. The new study, its pilot, the final counts and the docs review are outside this review.

| blocker | major | minor | nit |
| --- | --- | --- | --- |
| 0 | 5 | 5 | 2 |

## Verified, no finding

- **Fit paths (9a).** Every in-sample fit function reports: `_fit_node_regression` (LTMLE, SDR, IPSI, sequential g-computation), `fit_hazards`, `_fit_pooled_hazards`, `fit_continuation` and the four model kinds of the parametric g-formula. In fits of the designs `msm`, `ipsi`, `gcomp`, `gformula`, `marker`, `shift`, `pooled`, `continuation`, `competing` and `products`, and of LTMLE and SDR with `n_jobs=2`, every reported estimate reads at least one regression. Bootstrap replicates and refits run after the log's scope closes, so they cannot overwrite the counts of the fit. Repeats and folds build no log. No recorded count was larger than the effective one.
- **What an estimate reads (9b).** Plan, cause and horizon match the plan. Hazards are read at visits up to h and continuations up to h-1. Contrasts, bands, restricted means and total risk read the union. Working-model coefficients do too in code, but no test holds them (M4).
- **Unknown widths (9c).** A reader error gives the unread sentence on every estimate. A learner outside the Donsker classes keeps its own reason. A Donsker learner that declares no width is counted at its input columns as a lower bound, which stays supported when inside the limit. That is Part A's rule. A lower bound past the limit never meets a design.
- **The rule (9d).** .02, .20 and 12.5 agree in code, reasons and docs. The user guide's quoted sentence is the text the code writes.
- **Derivation (9e).** The floor of one event per column holds twice (`candidates` and `StudiedDesign`). A design keeps the exact column count of the group it came from, so none has a width that no cell ran. All 24 band cells and the restricted calibrations used are passing today.
- **Theory.** The signs, masks and Kish sizes match section 2. Events are read before the node bound. An SDR node before the last counts none, and removing that rule turns a test red.
- **Study law (9g).** The truths are quadrature, and the design test checks them by draws. For designs it leaves out I ran 150 draws each: `continuation_8k` z = -1.0, `rare_hazard_10k` z = .4, `msm_4k` z = -.4. Fits of `msm_4k` (25) and `gformula_2k` (15) centre on the truth. The calibration, narrow, share and early gates each have a mutation test that turns them red.
- **Nuisance standard.** The diff adds no library learner. The code reads only the Donsker class and the width, as the standard allows.
- **Compatibility.** No migration code or alias. Ruff is clean on `src` and the two files I checked, and mypy on the three support modules.
- **Neighbouring tests.** I ran 45 further modules. Apart from M1, the two failures come from study files absent here.

## Major

**M1. Three existing tests fail because the width moves their fits.**
`tests/unit/test_support_reason_text.py:499` (`test_a_method_with_a_held_out_report_keeps_the_prompt`, `StopIteration`: no estimate of `sweep.fit_ltmle()` is supported) and `tests/unit/test_option_markov_order_witness.py::TestTheSupportRow::test_a_windowed_fit_reads_g57[lf1_order1]` and `[lf1_order2]` (`experimental`, not `supported`). All three pass with `open_regressions` patched to return nothing. They are not in the list of known failures.
*Fix:* give each panel enough rows, as `test_truncation_label.py` does. Use `without_longitudinal_width` only where the size is fixed. Then search again: I ran 45 of the 98 modules that name a longitudinal fit and a label, plus the four modules checked separately.

**M2. The count leaves out the coefficients of every working-model row, and G19 is past the limit.**
`tests/studies/longitudinal_width_counts.py:98` `scored()` takes its targets from the target inventory. `G19`, `G60.competing`, `G62.msm` and `G46.tmle.binary_k5_msm` have `targets=None`, so they have no scored cell, and `G60.survival` has only its band. No test or table shows this: `test_every_counted_cell_passed_and_keeps_its_draws` compares the table with the same `scored()`. I ran 5 draws of each cell:

| row | calibration cells | primary |
| --- | --- | --- |
| `G19` (`longitudinal-msm`, n = 2,000) | **past in 5 of 5 draws**, up to 1.8 times the limit over its n = 2,000 cells (3 columns on about 83 to 101 followers of "always") | inside, .64 of the limit |
| `G60.survival`, `G60.competing` | inside, .46 and .72 | inside |
| `G46.tmle.binary_k5_msm` | inside, .40 | inside |
| `G62.msm` | no wide draw in any cell that ran | |

So the label of `G19` moves at the design of the cell that licenses it, and nobody is told. Plan section 4 asks for "every cell that every in-sample longitudinal row names".
*Fix:* add the coefficients of the rows without declared targets to `scored()`, each reading every plan and horizon of its cause. Derive a design for `G19`, or list it as moved. Add a test that each in-sample row that licenses an interval kind is counted for it, or is named in a short exemption with its reason.
`G15`, `G40.tau2` and `G40.tau3` are also uncounted. Their only calibration cells are red, so they give no design, but the exemption should name them.

**M3. Designs are registered for an interval kind that their rows never show.**
`longitudinal_width_counts.py:109` sets `wald_t` only when `row == "G06"`. `G16`, `G31.clustered` and `G31.clustered_per_horizon` license `wald_t` and not `wald`, and their study fits have a `reference_df` near 20, so `_shown_kind` (`estimator.py:5432`) returns `wald_t`. Their designs in `_studied_widths.py` are all `wald` and answer nothing: in 4 of 4 fits a row the scored level `risk_regimen[arm0 @ t=5]` carries the width sentence, while `longitudinal_width_cells.csv` records it as kept. No label moves today, because these fits already read experimental for want of an interval floor. The test passes for the wrong reason: `designs_of(*shown)` looks designs up by the kind the count assumed.
*Fix:* take the kind from the estimate that the fit reports. In `test_a_replicate_of_each_longitudinal_primary_keeps_its_targets`, also assert on the real record that no scored estimate states a wide design. I checked the kinds of the other rows with Wald designs and they agree. The long-horizon categorical and SDR rows and the bootstrap rows I did not refit. The four `G67` rows license both kinds and showed `wald`; check them when their count lands, since they are past the limit in 3 to 4 of 5 draws.

**M4. Five rules can be broken with `test_design_width_longitudinal.py` still green.**
I patched each at run time, and all 94 tests passed each time:

| mutation | place |
| --- | --- |
| a continuation counts one column too many (the repeated intercept) | `_node_widths.py:323` |
| a continuation weighs each person by `w` per later visit, without the remaining risk | `_node_widths.py:297` `continuation` |
| a pooled fit counts a person's non-events once a visit, not once a person | `_node_widths.py:154` `event_units` |
| the cluster gate of a hazard fit always fires | `_node_widths.py:399` `_level_arms` |
| a working-model coefficient reads its first plan only | `estimator.py` `_FitWidths.ratios` |

The plan asks for tests of the continuation, of clusters and of what a coefficient reads. `test_hazards_match_the_learners_inputs` compares the hazards with the spy, and for continuations only their visits.
*Fix:* compare the continuation's columns, people and events with the spy's stacked call. Assert the events of the pooled fit. Add a clustered hazard fit with equal shares and one with unequal shares. Add a working model with one rare plan.

**M5. A scored estimate that reads no regression counts as inside.**
`longitudinal_width_counts.py:396` `past()` returns nothing for an empty read, so `kept` is 1.0. The primary of `longitudinal-repeated-sdr` (`G38.in_sample`) passes this way for all 13 scored targets: its learner `CellMeansOnOutcomes` has no family marker, `donsker` is false, and nothing is logged. Plan section 5 says that no study can pass by reading nothing.
*Fix:* make `collect` raise on an empty read, except for `SequentialIPW` rows and learners that fit no column, named in a list. Give `CellMeansOnOutcomes` its marker and width, or put it in that list with the reason.

## Minor

- **m1. `docs/technical-reference/inference.md`, "matches the formula within .01".** At ratio .2 the exact value is .858 and the formula gives .846, a gap of .012, and the test allows .02 there. Say "within .01 up to .10 column per row, and .013 at .20".
- **m2. Plan tests that are missing.** The reported standard error against the matrix form on one draw; one event fewer than 12.5 per column moving the label; the label unchanged under three `q_bounds` and under three node bounds that start at 0; a BCa record. Without the first, the exact-loss test checks an algebra of its own and not the library.
- **m3. `scored()` does not read `passed` for bands and restricted means** (`longitudinal_width_counts.py:138` to `:148`), though its docstring says "the passed targets". All pass today. Read the column, so that a band that turns red loses its design.
- **m4. The new study's truth tests leave out** `msm_4k`, `continuation_8k`, `gformula_2k` and `products_8k`. `continuation_8k` and `msm_4k` have formulas of their own. My draws agree with both; add them to `TestTheLaws`.
- **m5. `mtp-tuning` and `mtp-tuning-extensions`** (`G41.ltmle`, `G41.sdr`, `G41.ltmle_atoms`) are recorded as inside on a lower bound, because their learners declare no width. Declare it, as the diff does for the other study learners.

## Nit

- `inference.md`: "An estimate at horizon h reads visits 1 to h" leaves out that it reads the continuations of visits 1 to h-1 only.
- `study.py` `_narrow_bands` and `_narrow_bootstrap_band`: a narrowed band takes the ratios of the full band, so its reason can name a regression that no remaining member reads. The band is experimental either way.

## Shared-test edits (checks 7 and 9f)

| edit | needed | games anything |
| --- | --- | --- |
| fixtures `without_longitudinal_width` and `module_without_longitudinal_width`, used by `test_measured_targets`, `test_gformula_rule_support`, `test_repeated_band_support`, `test_restricted_mean_estimand` | yes, small panels whose subject is another condition | no by themselves, but they hide M2 and M3: `test_measured_targets` was the one test that read real labels at registered cases. The fix of M3 restores that check |
| `without_width` in `test_bootstrap_intervals` and `test_ltmle_bootstrap` | yes, no study ran the width for those kinds | no, the controls still fail |
| `SLOW_LONGITUDINAL` (two primaries not refitted) | yes, for time | no once the count lands: the table must show both inside in every draw. Until then that `.all()` runs on no rows |
| `test_truncation_label` panel of 4,000 rows | yes | no |
| `interval=` added to `combine_support` calls | yes, a required argument | no |
| `tests/tiers.py`, `tests/docs_map.py` | yes | no |

## How it was checked

`test_design_width_longitudinal.py` and the design test: 197 passed, and the 4 errors are the missing pilot CSV. In `test_design_width_studies.py` I ran the seven design, recount and count tests: only the known `test_every_counted_cell_...` fails.

## Remediation (cleverly-tmle `8749840b` and the commit after it)

| finding | resolution |
| --- | --- |
| M1 | Fixed. The two fits have enough rows (`make_longitudinal` at 2,000, `LF1` at 8,000). Every other module of `tests/unit` that names a longitudinal fit and a label is being run one by one; a moved label found there is fixed the same way |
| M2 | Fixed. `COEFFICIENTS` in `longitudinal_width_counts.py` scores the coefficients of the five working-model rows. `G19` keeps its label by two designs. `test_every_licensed_interval_is_counted` compares every kind that a row licenses with the count, and `UNCOUNTED` names each exception with its reason. That test also found the studentized bootstrap band of `G46.tmle.categorical_k5`, which is now counted |
| M3 | Fixed. The kind comes from the row's licensed kinds, and the primary test compares it with the kind and the reason of the real record. `G67.*` license `wald_t` alone, and their designs are now `wald_t` too |
| M4 | Fixed. New tests for the continuation (columns, people, events against the learner's stacked call), the classes of a pooled fit, the levels of a clustered hazard, and a coefficient over a rare plan. Each of the five mutations turns its test red |
| M5 | Fixed. `collect` refuses a target that reads no regression. `CellMeansOnOutcomes` declares its family and width. `SequentialIPW` rows are left out of the count, because a weighted mean fits no regression |
| m1 | Fixed |
| m2 | Fixed: the library's standard error equals the maps', the edge of 50 against 49 events, the node bounds, the outcome bounds of a continuous outcome (a binary one takes none), and the BCa record |
| m3 | Fixed |
| m4 | Fixed: `msm_4k`, `gformula_2k`, `products_8k` and `continuation_8k` |
| m5 | Fixed: `SplineFirst` declares nine columns |
| nit, `inference.md` | Fixed |
| nit, narrowed band | Not changed. A narrowed band is experimental for its own reason, and its ratios are a superset, so no label or claim is wrong |
