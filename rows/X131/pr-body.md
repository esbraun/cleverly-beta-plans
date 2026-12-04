<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_01SGEzGjUnRawkmyRzYxJfL9?thread=cmsg_01SGEzGjUnRawkmyRzYxJfL9Pf6VZTcRz1RuYVdsS9fkNr)_

## Add the censored PIT of the continuous-time survival and censoring curves (X131 Part A)

**Claim.** `result.diagnostics.nuisance_models()` on a `ContinuousSurvivalTMLE` fit now reports a
censored probability integral transform (PIT) of the fitted all-cause survival curve and of the
censoring curve, with a null-centred Wald test of the bin masses, and a descriptive time-t table of
predicted against IPCW observed risk. `cleverly.plotting.calibration(result)` draws both; it
refused a continuous-time fit before. No verdict is licensed yet: every reading prints its p-value
with `passed=None` until the registered study `survival-calibration-continuous` lands
(**studies pending**, a later stage of this PR).

Read first: `src/cleverly/survival/_pit.py`, then `tests/unit/test_censored_pit.py`.

**What changed.**

- `ContinuousSurvivalRecord` gains `survival_before_time`, `survival_through_time`,
  `retention_through_time` (each row's curves just before and through its own time capped at the
  grid's end, at its received arm, out of fold on a cross-fitted fit), `risk_at_targets` `(J, n, K)`
  and `grid_end`, filled in the existing initial block pass. No estimate reads them.
- `survival/_pit.py` (new leaf module): the interval contributions (an event over the curve's own
  jump, a censored row from 0 to the curve; roles swapped for the censoring run; a row past the
  grid's end censored there in both runs), the upward bin merge at `MERGE_EVENTS = 10` observed
  occurrences (provisional, fixed by the study's pilot), the Wald test with the covariance centred
  at the null, and the IPCW risk table.
- `CensoredPIT`, `RiskCalibration`, `ContinuousSurvivalNuisances.calibration` and
  `.risk_calibration`, and `cleverly.survival.diagnostics.censored_pit(result, bins=10)`. The test
  is withheld on an in-sample fit and with fewer than two merged groups; another bin count prints
  no verdict. `censored_pit` refuses longitudinal and continuous-time longitudinal fits
  (`IMPLEMENTATION_GAP`, X131 Part C) and every other family (`INVALID_DECLARATION`).
- Verdict machinery (`validation/_interpretation.py`): `FitConfiguration.observed_share`,
  `CalibrationScope.observed_share_range` (mismatch, plain mismatch, and size-cell containment),
  `CalibrationCell.observed_shares`, `censored_pit_configuration`, instrument `"censored_pit"`;
  `_share_axis_problems` requires `observed_share_range` on censored-PIT rows and still requires
  `event_share_range` on estimator rows; `describe` and `plain_scope` drop the "no missing or
  censored data" clause for the continuous-time family. No `VERDICT_EVIDENCE` row is added.
- `assess()`: the `nuisance_models` row adds both p-values and warns only on a licensed rejection.
- `plotting.calibration`: PIT panels (bins against the uniform line, merged groups shaded, p-value
  in the subtitle); `horizon=k` draws the risk table; `regimen=` and a bad `horizon=` refuse with
  `INVALID_DECLARATION`. The `_refuse_unread` refusal is removed and the matrix entries flip to
  `draws`.
- Docs: the roadmap X131 section (Parts A to C, Part A shipped with evidence pending), the
  technical reference's new "Calibration of the fitted curves", the nuisance-learner and
  validation-method pointers, the plotting reference and user guide, the exact-event-times
  tutorial's assessment paragraph.

**Evidence.** Exact-law witnesses in `tests/unit/test_censored_pit.py`: on an enumerated finite law
with steps, ties, an administrative cut and mass past it, every bin mean equals its width to 1e-12
in both runs, and each of mutations (a) to (g) moves a bin mean by more than 1e-3. The record
arrays equal a direct recomputation from the replayed hazards on a lattice-time Cox fit; a
cross-fitted row's four arrays stay bit-identical when its fold-mates' outcomes and its own status
change, while an in-sample row's move. Hand-computed Wald, rank deficiency, merge rule, IPCW
enumeration with two mutations, registry containment with stand-in cells (and a mutation that
reads the burden from the event share), report, refusal, plot and round-trip tests. Source
mutations of the engine and the registry checks were each caught (recorded in the plans repo).

**What did not move.** No estimate, standard error, support label or study artifact: the new
arrays are read by no estimator path. No registered study evaluates the changed path's results;
the new study is pending.

**Studies.** `survival-calibration-continuous` (pending: pilot P0, declaration, runs and
registration follow the implementation review).

pytest (targeted, no full suite): tests/unit/test_censored_pit.py 55 passed; continuous-survival, plotting matrix, sweep coverage, docs-map, tiers 1912 passed; registry, serialization, refutation gate, refusals, documentation API 1367 passed with 5 memory and product-limit failures, fixed in 0e892686 and rerun (90 passed); documentation links, prose, notebook freshness 6882 passed; exact-event-times slow notebook 1 passed. ruff, mypy and nox -s docs clean.

Docs-waiver: docs/user-guide/assessment.md: the page states no continuous-time row's detail; the continuous-time technical reference's Assessment table holds it and is updated
Docs-waiver: docs/user-guide/refutation.md: no refutation reading changes; the dropped censored-data clause is quoted on no page
Docs-waiver: censoring_through: a mutation option of the private _mutation keyword, for tests and the study only
Docs-waiver: no_spreading: a mutation option of the private _mutation keyword, for tests and the study only
Docs-waiver: past_as_event: a mutation option of the private _mutation keyword, for tests and the study only
Docs-waiver: past_before: a mutation option of the private _mutation keyword, for tests and the study only
Docs-waiver: point_event: a mutation option of the private _mutation keyword, for tests and the study only

🤖 Generated with [Claude Code](https://claude.com/claude-code)
https://claude.ai/code/session_015s36Cjgw2fWw4kBSEtCUVq
