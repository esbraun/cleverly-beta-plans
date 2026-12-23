# X237 Part B: implementation review 2

**Verdict: merge after fixes.** The four minors are cheap and need no further review.
Diff `89ed7d21...df37b5f9`, plan-b rev 7. Fresh context, read only, in a lean checkout. The new study, its pilot, the final counts and the rare-event branch for point fits are outside this review.

| blocker | major | minor | nit |
| --- | --- | --- | --- |
| 0 | 0 | 4 | 1 |

## Verified, no finding

- **M1.** Both fits read `supported` at the new sizes. Each test still checks its own subject: the prompt sentence, and row `G57` with its `order_necessity` limit. `fit_ltmle` keeps 400 as its default, so no other caller moves.
- **M2.** Every passed coefficient cell of the five rows is scored, and no control is. The count reads all of them in one draw of `longitudinal-msm`, `hazard-msm` and `hazard-multinode`.
- **M3.** Giving `G16` and `G31.clustered` the kind `wald` again turns `test_every_licensed_interval_is_counted` red. The library asks for a studentized band as `bootstrap_band` with `wald`, which is how the count files it.
- **M4.** All five mutations turn a test red: the repeated intercept, the missing remaining risk, one count a visit (two forms), the gate always on, and the first plan only. The gate always off is red too.
- **M5.** An empty read is refused. No scored iterated mean or hazard in the parent's audit draws lacks a visit it should read, apart from `ParametricGFormula`, whose outcome model is fitted at the last visit only.
- **Widths of study learners.** In one replicate of each primary, `CellMeansOnOutcomes` fits 0, 1 and 3 columns beside the intercept at 1, 3 and 5 inputs, and `SplineFirst` fits rank 9. Both equal the declaration. `AdditiveLogistic`, the one other learner without a width in the audit draws, already declares its own.
- **`UNCOUNTED`.** The cells of `G15`, `G40.tau2` and `G40.tau3` are red, the Wald targets of `G11.nodes4` are ratios, and both `G55` rows score a reported difference.
- **Red cells.** Primaries, cells, repeated cells, coefficients, bands and restricted means all read `passed`.
- **`masked` with a band.** The band reads six plans. In 4 draws the rule plan held 240 to 281 followers and 280 or more event units, against 181 to 223 and 116 to 164 for `high` and `switch`. So the static plans and the switch are the fewest, as the docstring says.
- **m1, m3, m4, m5** and the `inference.md` nit are fixed as stated. The narrowed band that was left unchanged is acceptable.
- **Docs.** The added lines of `docs/technical-reference/inference.md`, `parametric-gformula.md`, `survival-fitting.md`, `longitudinal.md` and `methods-learners.md` agree with the code. `user-guide/inference.md` is minor 2.

## Minor

**1. The node-bound test cannot fail for the rule it names (fix of m2).**
`tests/unit/test_design_width_longitudinal.py`, `test_no_node_bound_moves_the_label`. Its docstring says "The events are read before any bound". I made `_fit_node_regression` report the scaled target (`sequential.py:4179`, `fitted_target` for `next_outcome`), and the test stayed green. The outcome at the last visit is 0 or 1, so scaling and clipping change no count there. The count that does change is at visit 1, which the test leaves out: 1,999 becomes 665 under the bound (0, .6). In the shipped code it moves only from 1,999.45 to 1,998.95.
*Fix:* also compare the event units of visit 1 across the three bounds, within 1%.

**2. The BCa sentence in the user guide is false.**
`docs/user-guide/inference.md:466`: "Of the learners it checks only that an in-sample outcome model has enough rows and events". A learner outside the Donsker classes, such as a forest, also makes a BCa interval experimental in sample (`_support.py:4476`, for every kind but `point`). I read `experimental` for `G46.tmle.binary_k3` with that qualifier, and BCa needs a single-fold fit, so the case is always in sample.
*Fix:* say that it checks two things about the learners of an in-sample fit: that each is a simple enough model, not a forest or boosted trees, and that the outcome model has enough rows and events.

**3. `G05.in_sample` has designs for an interval it does not license.**
The row licenses `point` alone, and its two designs in `src/cleverly/_studied_widths.py:63` are for `bootstrap`. They answer nothing, because its percentile interval reads experimental with "licenses no bootstrap interval". They also add a sentence to the row's limits, "A fit reads supported past those limits only with ...", which does not apply to a row whose intervals are never supported. This is the pattern of M3. The new test compares in one direction only (`licensed - seen`). It is the only such row.
*Fix:* leave a kind that the row does not license out of `scored()`, and assert `seen <= licensed` for the kinds other than `point` in `test_every_licensed_interval_is_counted`.

**4. `collect` keeps the last fit when one draw fits a target twice.**
`tests/studies/longitudinal_width_counts.py`, `place[line["draw"]] = past(...)`. In `option-stopping-ltmle`, `interval_calibration/l4_sv_one_step__widened`, three fits of one draw share the row `G55.scaled_var.survival` and the target. The first fits 3 columns. The last two fit a learner of no columns, and they are what the count records. `primary/longitudinal_vector_ordered_classifier` of `vector-mtp` also has two fits with different regressions for one target. Both cells are inside the limit in every fit I read (at most .30 and .18 of it), so no design or label is wrong today. A wide scored fit could be hidden this way, or a control could give a design. The code predates this diff. My search covered the parent's audit draws and one draw of the three working-model studies.
*Fix:* raise when two fits of one draw give one target different ratios, and name the fit that is scored for these two cells.

## Nit

- `test_a_coefficient_reads_every_plan` says "wherever it stands among the plans", but the rare plan always stands second. A coefficient that read only its last plan would pass. Run it with the plans in both orders.

## How it was checked

- `test_design_width_longitudinal.py`, `test_support_reason_text.py`, `test_option_markov_order_witness.py` and the design test: 299 passed. The 4 errors are the missing pilot CSV.
- `test_design_width_studies.py`, the count tests and part of the primaries (`longitudinal-repeated-sdr`, the tuning, working-model, clustered, replicate-weight, stopping, point-survival and full-refit studies): 18 passed, and only the known `test_every_counted_cell_...` failed. I did not run the other primaries.
- Documentation links pass. Ruff is clean on the files I checked.
- I did not repeat the search of M1 through the other test modules, which the parent is running.

## Remediation (cleverly-tmle `7d719ca0`)

| finding | resolution |
| --- | --- |
| 1 | Fixed. The test compares the events of visit 1 across the bounds, within 1% |
| 2 | Fixed. The page names both checks of the learners |
| 3 | Fixed. `scored()` drops a kind that the row does not license, and the test compares both directions |
| 4 | Fixed. `collect` raises when two fits of one draw give a target different ratios past a limit |
| nit | Fixed. The coefficient test runs both orders of the plans |

The search of M1 found three more small panels, in `test_hazard_time_varying_study_design.py`, `test_hazard_time_varying_multinode_study_design.py` and `test_option_support.py`. Their subject is another part of the label, and they now take the `without_longitudinal_width` fixture. `test_design_width_studies.py` reads the real labels of those studies at their own size.
