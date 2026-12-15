# X179-F1 fix plan: state the swap set's cost before it runs

Rev 1, 2026-12-15. Finding:
[X179-F1](../../../../external-review/library-audit-2026-12-06/findings/X179-F1.md) (major, time;
fix table 9u). Code at cleverly-tmle `0452affd` (main after #1157):
`src/cleverly/validation/_learner_assessment.py` (`_default_alternatives` line 1747,
`_swaps_check` line 1849, `_refit` line 688), `src/cleverly/_cost_check.py` (`check`,
`best_wall_hours`, `LINE_HOURS = 1.0`, `nested`), `src/cleverly/_planned_fits.py` (`refit_plan`
line 1925, each engine's `_planned_refit`), `src/cleverly/learners/_cost.py` (`warning_text`).

The finding breaks two plan rules. One is the usability rule: the default call's cost is not
stated before it runs, and no cheaper option is named. The other is the refit rule: each
default-library swap refit costs about 365 to 650 times the fit. The refit rule's line is a
severity line, not a design target: a swap to a flexible library costs what a fit with that
library costs. The fix makes the cost visible and avoidable. It does not hide the check.

## 1. Price the swap set

- **What is priced.** `_swaps_check` builds its learner sets (`sets`: the baseline and each
  alternative) before any refit, as now. It moves the pricing ahead of `plan_only`. For each set
  it prices one refit with the engine's own refit preview, `estimator._planned_refit(result.data,
  **_intermediate_option(result))`, the preview `refit_plan` uses. That covers point, mediation,
  longitudinal and continuous-time engines alike. Each set's record counts `SWAP_SEEDS` times.
- **The unit priced.** The library prices only default-library members
  (`PlannedFits.default_core_hours`, `member_hours`). A user learner is not priced, and the
  statement says so. Its refits are the fit's own, which the user has already timed.
- **The statement.** The `plan_only` reading becomes, for example: "Plans 9 refits (default
  library, GLM). The 3 default-library refits make 2,430 candidate fits, estimated at
  <cpu range>; at least <wall> on 4 cores. The other sets' learners are not priced: each of
  their refits costs about one fit." The text comes from `learners._cost`'s helpers
  (`cost_lines`, `duration_text`), not new arithmetic. `LearnerCheck.values` gains
  `default_library_fits` and `default_library_wall_hours` (point, low), on the plan and the run
  alike.
- **A preview that raises or is missing** (`CapabilityError` from an engine with no
  `_planned_refit`): the statement says the set could not be priced, and why. The check still
  runs, as now. A preview never stops the check.

## 2. Warn before a long swap set

- Before its first refit, when the default-library refits' best wall time exceeds `LINE_HOURS`
  (1 h, the library's line from X138, `best_wall_hours` on the fit's thread settings),
  `_swaps_check` raises a `CostWarning` (`record=False`, the user's stack level). It goes
  through `_cost_check`'s machinery, so the line and the arithmetic stay in one place: a new
  `check_refits(estimator, records, times)` beside `check` sums the per-set records.
- **The warning names the cheaper routes, for swaps:** `alternatives=` with one flexible learner
  of a family the fit does not use (named by example: a gradient-boosting learner when the fit
  uses forests or GLMs, a random forest when it uses boosting), `checks=` without `"swaps"`, and
  `plan_only=True` to price a choice first. It reuses `warning_text`'s lead sentence (the priced
  fits, CPU and wall range), and adds a swap-specific options sentence in place of the fit's.
- The refits themselves run inside `nested` (engines' `refit`), so no per-refit warning fires.
  The user sees one warning per call.
- The warning changes no number. Under `pytest -W error`, tests that run default swaps on cheap
  data stay under the line, and the new tests set the line through a monkeypatched
  `LINE_HOURS`.

## 3. The default flexible alternative: keep the default library

The finding offered a single histogram gradient-boosting learner as a cheaper default. The plan
keeps the default library, on merits:

- **What the swap is for.** A move under a learner from another family is the one single-data
  sign of an inconsistent learner. The default library is a cross-validated ensemble of three
  families (random forest, gradient boosting, penalized logistic or linear). By the Super
  Learner's oracle property it does about as well as its best member. So it differs from the
  user's learner in family whatever that learner is.
- **One boosting learner fails exactly at scale.** At 100k rows the realistic user learner is
  boosting (the audit's L1 is CatBoost). A histogram boosting swap shares that family's
  inductive bias, so it cannot show the family-level inconsistency the check exists for. Picking
  the family per fit would need a family classifier for arbitrary user learners, which is not
  reliable.
- **Cheaper with poorer results is ruled out** by the project's "Choices" rule. The cost becomes
  visible (section 1), avoidable (section 2), and the same as a default-library fit, which the
  library already states the same way.
- **Mediation is different and stays as is.** Mediation's default set is GLM only, with the
  library through `alternatives=` (`MEDIATION_DEFAULT_SWAPS_LINE`). Its six roles make a
  library swap cost six library fits per refit. The plan does not change it, but its swap set
  is priced too (section 1).

Plan review should confirm or overturn this choice. If it is overturned, the pricing and the
warning still apply, unchanged.

## 4. Docs

- `docs/user-guide/methods-learners.md`, the checks paragraph and table: the plan states the
  swaps' priced time, not only their refits. A swap to the default library costs as much as
  three fits with it, and `alternatives=` with one learner is the cheaper route. The `swaps`
  row's refit cell says so.
- `docs/technical-reference/nuisance-learners.md`: the swaps entry states the pricing (engine
  refit preview, default-library members only) and the 1 h line, with a link to the cost
  check's page.
- The API docstring of `learners()` (`plan_only`, `alternatives`) says the plan prices the
  default-library refits.

## 5. Tests (`tests/unit/test_learner_swap_cost.py`, new)

1. On a point fit with cheap learners, `learners(plan_only=True)` states the swaps'
   default-library fits and a wall range, and `values["default_library_fits"]` equals
   `SWAP_SEEDS` times `refit_plan` of the swapped estimator's priced fits.
2. With `LINE_HOURS` monkeypatched to a tiny value, a default `learners(checks=("swaps",))`
   raises a `CostWarning` before the first refit. A patched `_refit` that fails the test on
   first call proves the order. The message names `alternatives=` and `checks=`.
3. With `alternatives={"glm": GLM()}`, no warning: no default-library member is priced.
4. Mutation control: with the warning call removed (monkeypatched to a no-op), test 2 fails.
   This is run by hand and recorded in the PR body.
5. The same statement on a longitudinal fit (LTMLE, logistic learners) and on a mediation fit
   with `alternatives={"default library": None}`.

No estimate, check value or reading changes beyond the new sentences and `values` keys. Study
moved: none. No registered study runs `learners()` swaps with defaults (check
`tests/studies` before the PR).

## 6. Scale evidence

- Runner A's `R1-default` cell (100k x 100, CatBoost fit, default `learners()`) measures the
  swap set at scale. Section 1's priced wall range for that cell is printed in the same run
  (`plan_only` first, recorded in the cell's report stage). The fix is accepted when the
  measured swap time falls within the priced range, or the gap is explained by unpriced members.
- At R0 (logistic fit), the plan statement is checked against the 159 s GLM-swap measurement
  (GLM refits are not priced, so the statement says so).

## 7. Order

Plan review (Opus medium), then implementation on a cleverly-tmle branch from main, targeted
tests, implementation review, PR, merge on green. After the merge, fix table 9u closes when
runner A's R1-default record is read into coverage.md C6.
