# X179-F1 fix plan: state the learner checks' cost before they run

Rev 3, 2026-12-15 (plan review 1: 1 blocker, 4 major, 4 minor; review 2 of rev 2: 1 major,
3 minor; all taken, see the review tables at the end). Finding:
[X179-F1](../../../../external-review/library-audit-2026-12-06/findings/X179-F1.md) (major, time;
fix table 9u). Code at cleverly-tmle `0452affd` (main after #1157):
`src/cleverly/validation/_learner_assessment.py` (`learner_assessment` line 2746, the check order
and dispatch near lines 92 and 3125, `_default_alternatives` 1747, `_swaps_check` 1849,
`_drift_check` 1420, `_refit` 688), `_learner_families.py` (mediation and continuous-time
survival default sets, 1291 to 1326), `src/cleverly/_cost_check.py` (`check`, `best_wall_hours`,
`_plan_quietly`, `LINE_HOURS = 1.0`, `nested`), `src/cleverly/_planned_fits.py` (`PlannedFits`,
`refit_plan` 1925, `plan_trial_effect`), `src/cleverly/learners/_cost.py` (`warning_text`,
`cost_lines`), `src/cleverly/assessment.py` (`_learners_item` 5641).

The finding breaks two audit rules. The usability rule: the default call's cost is not stated
before it runs, and no cheaper option is named. The refit rule: each default-library swap refit
costs about 365 to 650 times the fit. A swap to a flexible library costs what a fit with that
library costs. The fix makes that cost visible before any refit, and avoidable. It keeps the
check.

Scale evidence so far (runner B, 100k x 100, at `5535a74b`): with a CatBoost fit of 155 s,
`learners(alternatives={"glm": GLM()})` took 8,853 s (2.46 h, 1,662 learner fits; plan: 1 + 80
+ 6 refits), about 102 s per refit, and the plan printed refit counts only. That is under the
4 h line, but it is the same promise broken at a smaller size: the plan states counts, not time.
Runner A's `R1-default` (default swaps) is still running.

## 1. One priced plan for the whole call, before the first check

- **Where.** `learner_assessment`, after the requested checks are resolved and before the first
  check runs (calibration, overfit_gap, drift, swaps, ... in that order). A warning inside
  `_swaps_check` would arrive after drift had already run.
- **What is priced, per refitting check.** Each check already knows its refit count before it
  runs. The new step turns each count into one learner-fit record:
  - `overfit_gap`: its refit flips `cross_fit` (an in-sample fit gets a cross-fitted refit, and
    the reverse), so it is priced from the gap's own configured estimator, the one
    `_overfit_gap_check` builds, with its `_planned_refit` and the fit's `frozen_seeds`.
  - `drift`: refits of the fit's own estimator, one priced with `refit_plan(result)` and
    counted at the check's upper bound (`DRIFT_MAX_DRAWS` per share, plus 1 when the fit set no
    `random_state`), stated as "at most". Drift refits train on half or a quarter of the rows,
    so the full-data price is a further upper bound, and the text says so.
  - `swaps`: each set (the baseline and each alternative) is priced from its own estimator's
    preview, at the swap's first seed (`random_state=seeds[0]`, which the survival preview
    requires; the swaps pass no frozen folds), counted `SWAP_SEEDS` times.
  - `subsample`, `reassignment` (opt-in): `planned_refits(...)` already prices them; the step
    reads its record.
  - Augmented trial fits refit through `ATMLERefitter`, which has no `_planned_refit`. Their
    swaps are priced through `plan_trial_effect` with the swapped learners, as `refit_plan`
    does for the fit itself.
- **Combining.** `PlannedFits` has no addition. A new `combined(records_with_counts)` in
  `_planned_fits.py` builds one record with `dataclasses.replace(first, rows=<every record's
  rows, each repeated its count>, serial_work=<the same>, notes=<union>)`. Every rows-based
  property (`priced_fits`, `default_core_hours`, `member_hours`, `unpriced_members`) then sums
  exactly, and `best_wall_hours`, `check` and `warning_text` are reused unchanged.
- **A preview that fails.** Any exception from a preview is read as "not priced" for that set,
  never as a failure of the call. `_plan_quietly` catches only `CleverlyError`, so the new step
  wraps each preview itself. The statement names each set not priced, and why.
- **What only the library prices.** Only default-library members carry a price
  (`default_core_hours`). A user learner is not priced, and the statement says so: its refits
  cost about what the user's own fit cost. With `total_suppressed` (a member that cannot be
  priced, such as gradient boosting at an unmeasured size) no total is stated, as `warning_text`
  already does, and the `values` keys below are absent.

## 2. Where the cost is stated

- **The checks.** Each refitting `LearnerCheck` reading on a plan gains its priced line, for
  example "Plans 9 refits (default library, GLM): 3 default-library refits make 2,430 candidate
  fits, estimated at <cpu range>, at least <wall> on 4 cores; the other sets' learners are not
  priced." The text comes from `learners._cost` (`cost_lines`, `duration_text`). Every number
  printed is also in `LearnerCheck.values` (`default_library_fits`,
  `default_library_wall_hours`, `default_library_wall_hours_low`), so the summary fidelity
  fixture (`tests/unit/summary_fixtures/learners.py`, `planned()`) can read them back.
- **The report.** `LearnerAssessment` gains a `cost` field, the combined record's statement for
  the whole call. The summary headline prints it beside "N refits planned", and
  `assess()`'s `_learners_item` row prints it in place of "planned N refits; nothing was run".
- **The warning.** When the whole call's default-library best wall time exceeds `LINE_HOURS`
  (1 h, X138's line, from `best_wall_hours` on the fit's thread settings), `learner_assessment`
  raises one `CostWarning` (`record=False`, the user's stack level) before the first check, on
  a run and not on `plan_only`. It reuses `warning_text`'s lead (the priced fits, CPU and wall
  range) with an options sentence for the checks: `alternatives=` with one learner of a family
  the fit does not use, `checks=` without `"swaps"` (or without `"drift"` when the fit itself
  uses the default library), and `plan_only=True` to price a choice first. The refits run inside
  `nested`, so no per-refit warning fires.

The warning and the statements change no number.

## 3. The default flexible swap: the default library on point and mediation fits

- **Point fits keep the default library.** The swap's purpose is the one single-data sign of a
  learner that is inconsistent for its target: a move under a flexible learner. The default
  library is a cross-validated Super Learner over random forest, gradient boosting and penalized
  GLM members. Its risk is asymptotically at least as good as its best member's (the oracle
  inequality). A single histogram gradient-boosting learner is one of those members, so it is
  cheaper and no better as a flexible comparator. The project's "Choices" rule rules out the
  cheaper, poorer option. When the user's own learner is boosting, the library may lean on its
  boosting member, so the swap can still miss a boosting-specific error. That limit is stated in
  the check's `cannot_show` text.
- **Mediation gains the default library.** Its default set is a GLM in every role
  (`mediation_default_alternatives`), and the code says the library was left out for cost
  alone ("its refits take minutes where the GLM's take seconds"). With the cost now stated and
  warned, that reason no longer holds, and a parametric-only swap cannot show dependence on a
  flexible learner. Mediation cross-fits by default. The default set becomes {"GLM", "default
  library"}, the library dropped where every role already uses it, and
  `MEDIATION_DEFAULT_SWAPS_LINE` is removed. Unit tests that run mediation swaps pass explicit
  `alternatives=` to stay fast, and a `plan_only` test asserts the default set's composition
  (section 5), so the default stays tested.
- **Continuous-time survival keeps its set, and the gap is stated.** In that engine the
  "default library" is three Cox models and the treatment default is a main-terms and L1
  logistic selection (`survival/cox.py`, `engine.py`), so a library swap adds no flexible
  learner, and a single swapped learner sets only the treatment role. The library has no
  flexible hazard learner to swap in. The swaps' reading on a continuous-time fit says so ("no
  flexible hazard learner is available to swap in; the swap reads dependence on main-terms
  choices only"), and the check's `cannot_show` text names it. The set is priced like the
  others.

## 4. Docs

- `docs/user-guide/methods-learners.md`: the checks paragraph says the plan states each check's
  priced time, not only its refits. The `swaps` row's refit cell says a swap to the default
  library costs as much as three fits with it, and names `alternatives=` as the cheaper route.
- `docs/user-guide/run-time-and-memory.md` (near line 62) and `docs/user-guide/mediation.md`
  (near line 110): the learner checks' cost and the new mediation default.
- `docs/technical-reference/nuisance-learners.md` and `validation-methods.md` (near line 4651):
  the pricing (each engine's refit preview, default-library members only, drift as an upper
  bound), the 1 h line, and the default sets per family.
- `docs/examples/learner-choice.ipynb` (near cell output line 1162): refresh the stored
  `plan_only` output, then run `pytest -q tests/unit/test_documentation_runtime.py -k
  learner-choice -m slow`.
- The `learners()` docstring (`plan_only`, `alternatives`).

## 5. Tests (`tests/unit/test_learner_check_cost.py`, new)

1. **Independent swap price.** On a point fit with `LogisticRegression` learners,
   `learners(plan_only=True)["swaps"].values["default_library_fits"]` equals `SWAP_SEEDS` times
   the priced fits of a fresh estimator built with the fit's configuration (`n_folds`,
   `cross_fit`, seed) and `outcome_learner` and `treatment_learner` at `None`, priced with its
   own `_planned_fits(data)`, a path the implementation does not use. Pricing the baseline in
   place of the swapped set gives 0 here and fails the test.
2. **Independent drift price.** On a fit whose own learners are the default library (small
   data, plan only), `drift`'s `default_library_fits` equals that fresh estimator's priced fits
   times `DRIFT_MAX_DRAWS` times the number of shares, plus one when no `random_state` was set.
   A wrong count or a missing share fails it.
3. **Warning order.** With `LINE_HOURS` monkeypatched to a tiny value, a default
   `learners()` raises one `CostWarning` before any check runs: a patched `_refit` and a patched
   calibration step that record calls show none ran before the warning. The message names
   `alternatives=` and `checks=`.
4. **No warning without library members.** With `alternatives={"glm": GLM()}` on a fit with
   cheap learners, no `CostWarning` and no `default_library_*` keys on `swaps`.
5. **Every family is priced or says why.** Point, mediation (default set), LTMLE, continuous-time
   survival (where the preview needs `random_state`) and an augmented trial each produce a plan
   whose swaps either carry `default_library_fits` or name the set not priced. None raises.
6. **Default sets.** `plan_only` on a mediation fit lists the swaps {"GLM", "default
   library"}; on a continuous-time fit it lists the main-terms set and carries the no-flexible-
   hazard sentence.
7. **Report and assess.** `LearnerAssessment.summary()` and the `assess()` row print the call's
   priced cost on a plan.
8. Hand-run extra, recorded in the PR body: with the warning call removed, test 3 fails.

Study moved: none. Every `learners()` call in `tests/studies/*_cells.py` passes explicit
`checks=`, and none includes swaps (review 1, item 9). The mediation default-set change moves no
registered study for the same reason.

## 6. Scale evidence

- Runner A's `R1-default` cell (CatBoost fit, default `learners()`) measures the default swaps
  at scale. After the fix, a `plan_only` call on the same cell prints the priced range, and the
  fix is accepted when the measured swap time falls inside it, or the gap is explained by
  members not priced. Runner B's `R1-glm` (2.46 h) checks the drift statement the same way.
- R0 (logistic fit): the statement says the GLM and own-learner refits are not priced, and the
  measured 159 s of GLM swaps stays out of the total.

## 7. Order

Implementation on a cleverly-tmle branch from main, targeted tests, implementation review, PR,
merge on green. Fix table 9u closes when the merge is in and runner A's record is read into
coverage.md C6.

## Review 1 (2026-12-15) and what changed

| # | finding | change |
| --- | --- | --- |
| 1 | blocker: the survival preview needs `random_state`; ATMLE has no `_planned_refit`; `_plan_quietly` lets a `TypeError` through | swaps priced at `seeds[0]`; ATMLE through `plan_trial_effect`; any preview error reads "not priced" (sec. 1) |
| 2 | major: a warning inside `_swaps_check` fires after drift ran | one plan and one warning in `learner_assessment` before the first check (sec. 1, 2) |
| 3 | major: only swaps priced; headline and `assess()` still print refit counts | every refitting check priced; report `cost` field, headline and `_learners_item` (sec. 1, 2) |
| 4 | major: `PlannedFits` has no addition | `combined()` by `dataclasses.replace` over rows (sec. 1) |
| 5 | major: test 1 not independent; mutation control by hand only | tests 1 and 2 use an independent path and an automated mutation (sec. 5) |
| 6 | minor: docs list incomplete; summary fidelity fixture | four pages and the notebook added; every printed number in `values` (sec. 2, 4) |
| 7 | minor: section 3's reason wrong; mediation and survival left without a flexible default | oracle-inequality reason; mediation and survival gain the library (sec. 3) |
| 8 | minor: `-W error` low risk | unit tests that run family default swaps pass explicit `alternatives=` (sec. 3) |
| 9 | confirmed: no study moves | kept (sec. 5) |

## Review 2 (2026-12-15, of rev 2) and what changed

| # | finding | change |
| --- | --- | --- |
| 1 | major: survival's "default library" is three Cox models; a single swap sets only the treatment role, so the change adds no flexible learner | survival change dropped; the missing flexible hazard learner is stated in the reading and `cannot_show` (sec. 3) |
| 2 | minor: mediation tests would stop testing the default set | `plan_only` composition test (sec. 5, test 6) |
| 3 | minor: `refit_plan(result)` misprices the overfit gap, whose refit flips `cross_fit` | gap priced from its own configured estimator (sec. 1) |
| 4 | minor: test 1 needs the fit's configuration; test 2 trivial and tautological | test 1 copies the configuration; test 2 checks drift against an independent price (sec. 5) |
