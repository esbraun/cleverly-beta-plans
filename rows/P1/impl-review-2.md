# P1 PR 1 implementation review 2

Verdict: **merge**. All 11 findings of `impl-review.md` are fixed as its resolution table says, and
both mutation controls now fail. The new refusal is correct. The three shared edits are needed and
game no gate. Counts: blocker 0, major 0, minor 1, nit 0.

Reviewed: `c0fad5a` (review fixes) and the shared edits in `2dd2249`, `05698fa` and `01efafc`, at
branch head `01efafc`.

## Runs

- Mutations in a scratch worktree at `01efafc`, removed after the runs:
  - `check_stratified_projection_rank` call in `_fit_nuisances` replaced by `pass`: BT6 **fails**
    (`len(raised) == 1`).
  - `_withheld_projection_status` made to return `None`: both RP7 tests **fail**.
- `test_sweep_coverage.py` + `test_plotting_result_matrix.py`: 266 passed. Neither file changed
  after `347267b`, so no exemption was added.
- `test_projection_compositions.py`, `test_projection_composition_operations.py`,
  `test_learned_rule_ep.py`, both design tests, `test_evidence_framework.py`,
  `test_study_provenance.py`: 515 passed, 2 skipped (the pilot-gated design tests, skipped until the
  pilots run).
- `test_conditional_contrast.py` + `test_effect_modification_exact.py`: 126 passed.

## Findings of review 1, checked

| finding | check |
| --- | --- |
| B1 | BT6 spies on the fit's own `check_stratified_projection_rank` and asserts one raise with the stratum text on the replicate's rows. It fails under the mutation. |
| B2 | RP7 now uses `STACK_FAILURE_STATUS` on a draw, plus a real repeated fit whose draw 2 carries `CONSTANT_ARM_CELL_STATUS`, with one `raises` per call. It fails under the mutation. |
| B3 | The text now says the nuisances are fitted once on every row, with one score block per stratum. |
| M1 | The parametric-nuisance condition is stated and the unread theorem is removed. The data-adaptive case is said to be not shown, which is the condition the text needed. |
| M2 | The estimates table has a column "std. error without split spread" after the SE, and `to_frame()` has the same values. rp10 pins the column, its values and its absence on one split. |
| minor 1 | `test_assess_score_with_strata`: X98, no learner call. |
| minor 2 | Declared mechanism, `DRTMLEMethod(randomized=True)` and intermediate refusals added. Each asserts no learner call. |
| minor 3 | The reason now names the longitudinal arm mean and contrast, 1.17 to 1.33. This matches 1.1663 to 1.3336 over the two cells. |
| minor 4, minor 5, nit 1 | The wording is fixed. The EP strata row now gives the refusal's own alternative. |

## The new refusal

- `_withheld_projection_status` reads the reported estimate and that name's precedent status over
  the draws. It returns the first status that supplies no inference.
  - `covariance()` (repeated projection branch) and `heterogeneity_test()` raise
    `refuse_inference` with that status.
  - The curve stores it as `ProjectionCurve.inference`, and `std_error` and `band` refuse while
    `predict` keeps the points. This is what the docs say (`conditional-effects.md`, "A repeat
    that withholds inference in one coefficient ...").
  - The refusal text is `inference_refusal`'s "... is not defined here", which the tests match.
- On a single-draw fit, `heterogeneity_test()` behaves as before: the same statuses refuse. The
  curve now also refuses its SE and band when a reported coefficient withholds inference. Before
  this change it printed an interval there, so this is a correction, not a regression. The shown
  statuses (`working_model_projection`, `few_cluster_plugin`) still pass.
- `effect_curve` builds its covariance with `median_covariance` or `estimate_covariance` directly,
  not through `covariance()`. A withheld fit can therefore still return its points, and the
  refusal fires on the interval accessors.

## Shared edits

- **`tests/canonical/property_smoke.py`.** Needed: the shared driver skips the property phase on a
  smoke run, so without this a defect in summarize or failure accounting would first appear in the
  declared run.
  - It calls the driver's own `_property_artifacts` with a proxy module whose
    `generate_property_rows` draws on the smoke stream.
  - It injects one `DataError`, so the accounting runs on a real record.
  - It writes artifacts outside the repository, except a timings CSV that only the cost gate
    reads. No verdict, margin or manifest reads its output.
- **`calibration_verdicts` passing diagnostic rows.** Needed: both studies declare diagnostic
  calibration cells, and design review S4 accepted them (`boot_stacked_2k` reporting and
  `optimal__L`). The verdict code had no branch for the diagnostic role. The edit copies the
  convention of the joint-coverage and coverage readers (`property_verdicts.py:903`, `:2014`).
  - No registered verdict moves. Over every committed `properties.csv`, the only diagnostic
    `interval_calibration` rows are `hazard_mtp`'s two, and both already read `True`.
  - A gated arm cannot become diagnostic silently. The projection-compositions diagnostic arms
    come only from `group.reporting`, and the 45-row gated set is pinned in the design test.
- **`ep.final_stage` passing no weights when all are one.** It changes no fit:
  - `fit_learner` with `None` skips only the `sample_weight` keyword.
  - At unit weights the histogram booster's binning and its gradient and hessian sums are
    identical with and without weights. `test_unit_weights_change_no_histogram_booster_fit`
    asserts equal predictions.
  - `ep-cate`'s greedy learner is the same booster class (`early_stopping=False`). Weighted fits
    are unchanged, which `test_the_final_stage_passes_no_weights_only_when_they_are_unit` pins.
  - The declaration in `provenance-revisions.md` is the required form for a result-neutral edit of
    a recorded module (CLAUDE.md), and no recorded hash was rewritten.

## Minor

1. The new diagnostic branch of `calibration_verdicts` has no unit test.
   - Where: `tests/studies/evidence/property_verdicts.py:1270`; `test_evidence_framework.py` has no
     case with `role == "diagnostic"`.
   - Fix: add a case where a diagnostic row with failing intervals reads `passed=True`, while a
     positive row with the same intervals reads `False`.

## Resolution (implementer, 2026-11-14)

| finding | resolution |
| --- | --- |
| minor 1 diagnostic branch of `calibration_verdicts` untested | fixed, d2684149: `test_a_diagnostic_calibration_row_states_no_verdict` in `tests/unit/test_evidence_framework.py`; a diagnostic row with failing intervals passes, a positive row with the same intervals fails; fails with the branch removed |
