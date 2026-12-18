<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqBSrVdU4HYs9cMEMQV8kbgD)_

## What this changes

Fixes audit finding X179-F1 (major, time). `result.diagnostics.learners()` with its defaults refits the default learner library three times in the swaps, about 365 to 650 times the user's fit, but its plan counted only "9 refits". Plan: cleverly-beta-plans `external-review/library-audit-2026-12-06/evidence/X179/fixes/F1/plan.md` rev 3, after two plan reviews. Read `src/cleverly/validation/_learner_cost.py` first.

- **Every refitting check is priced before the first check runs** (`_learner_cost.price_checks`), from the refit preview of the estimator that check refits:
  - the overfit gap's other-mode estimator, once;
  - drift's estimator at its upper bound (2 × 40 draws, plus 1 when unseeded);
  - each swap set at the swaps' first seed, × 3;
  - subsample and reassignment from `planned_refits`.
  - A preview that raises leaves its set "not priced" and never stops the checks.
- **Where the cost appears:**
  - A plan states each check's default-library candidate fits against one fit's learner fits, and their time where the cost model prices them. Those numbers are also in `LearnerCheck.values` (`default_library_fits`, `fit_learner_fits`, `default_library_wall_hours`, `default_library_wall_hours_low`).
  - `LearnerAssessment.cost` holds the whole request's statement, which the summary prints as a note and the `assess()` row repeats.
  - A run whose default-library refits pass X138's one-hour line at best raises one `CostWarning` before any check. It names `alternatives=`, `checks=` and `plan_only=True`.
- **`_planned_fits.combined()`** sums per-refit records, so the existing `best_wall_hours`, `cost_lines` and line apply unchanged.
- **Default swap sets:**
  - Mediation adds the default library beside the GLM. It had been left out for cost alone, and that cost is now stated.
  - Continuous-time survival keeps main-terms Cox. Its reading and `cannot_show` now say no flexible hazard learner exists to swap in.
  - Point fits keep the default library. By the Super Learner oracle inequality it is no worse than a single boosting member, so a cheaper single learner would be poorer.
- **Bug fixed (found by the new pricing test):**
  - On an augmented trial fit, default swaps crashed with `AttributeError` (`result.estimator`).
  - The trial refitter dropped a `None` learner, so the "default library" swap refitted the fit's own learners.
  - Both are fixed. `_base_estimator` is read. `ATMLERefitter._learners` passes `None` for every role the fit has, and `refit_trial_effect` resolves a `None` role to the default library, as a fit does. The trial refit also gains a preview through `plan_trial_effect`, which prices the gap's other mode.

**Time pricing is inert until X138's cost model lands.** `learners._cost.COSTS` is empty on main (X138 part A merged its machinery with no calibrated constants), so today the plan states fit counts and "Their time is not priced", and the warning cannot fire. The tests price with a fake cost model, as `test_cost_warning.py` does.

study moved: none. Every `learners()` call in `tests/studies/*_cells.py` passes explicit `checks=` without swaps, and the prices change no number.

## Evidence

- New `tests/unit/test_learner_check_cost.py` (7 tests):
  - Swap pricing matches an independent count, the engine's fit preview of a library copy × 3. Pricing the baseline in its place gives 0 and fails.
  - Drift is priced at its upper bound.
  - The warning comes before any check runs: a patched calibration step and refit record no call.
  - No warning and no library numbers with `alternatives={"glm": GLM()}`.
  - A priced plan states a wall time.
  - The summary and the `assess()` row carry the cost.
  - A broken preview reads "not priced".
- Hand mutation: with the `warn_if_long` call removed, the warning-order test fails (1 failed, 6 passed).
- Family tests in `test_learner_assessment_families.py`:
  - every family (mediation, survival, trial) prices its refits or says why;
  - the mediation default set includes the library;
  - survival swaps carry the no-flexible-hazard sentence;
  - the trial library swap really refits through the library resolution, with a main-terms stand-in for the library, and the baseline resolves nothing. As a mutation control, with the resolution removed the test fails.
- A longitudinal plan prices the library swap (`test_learner_assessment_longitudinal.py`).
- Implementation review (a fresh reviewer) found:
  - the trial library swap failing every refit;
  - `combined()` dropping thread settings;
  - the trial gap priced in the wrong mode;
  - family ladders priced as `refute()` requests;
  - a tautological family test.
  All are fixed, and each fix has a test.
- Targeted runs: 4,852 passed. The run covered the learner_assessment modules (point, dose, families, longitudinal, point design), the new cost tests, flags, cost_warning, planned_fits and planned_fits_refit, summary contract and coverage, and the atmle workflow and engine tests. mypy is clean on the changed modules.

Shared-test edits (pre-approved). Each is needed for the new default set, and none relaxes a check:
- `test_learner_assessment_families.py::test_mediation_refit_checks_run_end_to_end` now passes `alternatives={"GLM": GLM()}`, so it does not refit the library in the fast tier. It drops the assert on the removed `MEDIATION_DEFAULT_SWAPS_LINE`. The default set is now asserted by the new `test_mediation_default_swaps_add_the_default_library`.
- `tests/docs_map.py`: `validation/_learner_cost.py` joins the "learner assessment" area.
- `tests/unit/test_planned_fits_refit.py`: `COST_VOCABULARY` gains `validation/_learner_cost.py`, whose user-facing text names sets it does not price. The exemption is pinned: the test now asserts each exempt module still uses the phrase.
- `tests/unit/test_learner_check_flags.py::test_the_default_swaps_read_the_fit_route`: the default set is now read twice (once by the plan, once by the check), so the test asserts every read sees the classifier route. Its mutation, passing `None` at the call site, still fails it.

## Docs

Updated:
- `docs/user-guide/methods-learners.md`: the plan's priced count, the warning, the swaps' cheaper route, and why the library is the flexible swap. One paragraph is split.
- `docs/user-guide/run-time-and-memory.md`, `docs/user-guide/mediation.md`, `docs/technical-reference/validation-methods.md`: the library fits the plan counts, and mediation's new default.
- `docs/technical-reference/nuisance-learners.md`: the pricing rule, and the default sets in the swaps row.
- The `learners()` docstrings.

Docs-waiver: docs/user-guide/assessment.md: it names learners() only for its calibration and history tests, never its refit plan or swaps
Docs-waiver: docs/user-guide/refutation.md: it describes refutation tests and only links to the learner checks, whose cost it never states
Docs-waiver: docs/technical-reference/adaptive-tmle.md: its learner-check paragraph says the refits hold the working model, which still holds; it never names the swap set
Docs-waiver: docs/user-guide/trial-with-external-data.md: it says each refit keeps the working model and the row shares, still true; it names no swap or cost

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes on the changed modules
- [ ] `pytest -q -n auto --dist loadgroup` passes (CI; only targeted tests ran locally)
- [x] `python -m tests.docs_impact` passes
- [x] `python -m tests.prose` findings are fixed
- [ ] `nox -s docs` passes (CI)

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4afKaVBKzA1vF7sAv7
