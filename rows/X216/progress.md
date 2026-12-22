# X216

## Current state

State: All pre-PR gates resolved. After #1249, 3,244 targeted tests passed and all static checks, strict docs build and docs impact passed. No studies required.
Branches: TMLE `audit/x216` @ 62ae6e3fb06 pushed. Plans audit/x216.
Open PRs: cleverly-tmle #1256 mergeable, head 62ae6e3fb06, CI pending.
Running jobs: GitHub Actions for cleverly-tmle #1256. No local jobs.
Scratch: Windows Projects/cleverly-tmle-x216 and cleverly-beta-plans-x216 worktrees. Private temporary root $HOME/x216-fast-tmp on suite start.
Open decisions: None pending Eric.
Next step: Monitor #1256. Admin merge once all required checks finish green and main is healthy, then verify the push and close.

## After the repair through #1249

On 62ae6e3fb06, ruff check ., ruff format --check ., mypy (367 files), python -m tests.prose, nox -s docs and python -m tests.docs_impact --worktree --body-file ../cleverly-beta-plans-x216/rows/X216/pr-body.md passed. The waiver matches the unchanged persistence and export behavior. The five rendered pages include the fixes. Logs in .venv/x216-check.

With one native thread and private temp, .venv/Scripts/python.exe -m pytest -q -n 0 --tb=short -rfE --durations=15 on tests/unit/test_{policy_map_label,point_shift_learned_density_design,point_tuned_cap_support,bootstrap_percentile_support,outcome_tail_grid,support_key,support_label,support_rows,support_surfaces,mtp_declared_support,point_density_learner_support,shift_fit,support_classify_cache,support_review_fixes,bootstrap_resolved_estimands,bootstrap_intervals,observed_law_natural_course,band_exports,sweep_coverage,plotting_result_matrix}.py and tests/unit/test_summary_contract.py::test_submodel_alpha_survives_translation_of_the_saved_reason passed 3,244 with 177 warnings in 905.57 s.

## Local fast gate

The Windows fast suite at 8c56abdf06c had 81,727 passes, 2,827 skips, 11 expected failures and one failure. The T21 page listed seven limitations while the grid required eight. Restoring the targeting limitation and naming the oracle SE ratio brought both pages into agreement with the grid. The two studies' method-evidence tests then passed (125 passed, 21 skipped). The count test and thresholds are unchanged.

Windows .venv/Scripts/python.exe -m pytest -q -n auto --dist loadgroup --tb=short -rfE with four workers took 18,660.79 s. See .venv/x216-fast.log. The count failure reproduced before the correction. Retested test_method_evidence.py -k "shift-policies or point-shift-learned-density". See claims-review.md and evidence-fix-review.md.

## Integrated verification

At bc61228c6f7 with only a subsequent docs edit to 8c56abdf06c. Run .venv/Scripts/python.exe -m pytest -q -n 0 --tb=short -rfE --durations=12 on these paths (brace notation, native pools set to one).

- tests/unit/test_{point_density_learner_support,support_rows,shift_fit,sweep_coverage,plotting_result_matrix}.py passed 2,372 with 84 warnings in 560.63 s.
- tests/unit/test_{support_key,support_review_fixes,support_surfaces,support_label,support_classify_cache,support_row_citations,mtp_declared_support,serialization,band_defaults,test_tiers}.py and tests/unit/test_band_reference.py::TestTheSupport passed 319 with 78 warnings in 60.74 s.
- Logs in .venv/x216-integration. No tier or timing exemptions needed.
- ruff check . and ruff format --check . passed. mypy passed 367 source files. python -m tests.prose matched the ledger, 24 unrelated accepted findings. nox -s docs and nox -R -s docs passed, corrected constructors present in rendered HTML. python -m tests.docs_impact --worktree --body-file ../cleverly-beta-plans-x216/rows/X216/pr-body.md passed. See .venv/x216-check.

## Review

See implementation-review.md and its remediation. Examples constructed with distinct names after 8c56abdf06c. No theory, statistical claim, study or executable code changed in remediation. Docs impact passed again on that head. Ruff and mypy passed before the minor edit.

## Implementation

7be23843e5d public failures, 0c75a4b4f44 shared tests, 9577221bbc0 code, bc61228c6f7 docs. The resolved estimands travel through three reclassification calls because the key stores only the family. See pr-body.md for study classifications, shared tests and the docs waiver.

Run .venv/Scripts/python.exe -m pytest -q -n 3 tests/unit/test_policy_map_label.py tests/unit/test_point_shift_learned_density_design.py tests/unit/test_point_tuned_cap_support.py --tb=short -rfE. All 151 passed in 139.45 s. Docs impact --worktree --body-file ../cleverly-beta-plans-x216/rows/X216/pr-body.md passed.
Scratch: .venv/x216-impl/mypy automatic deletion denial. Do not retry.

## Regression baseline

At 7be23843e5d (unchanged library e016075d85e) run
`.venv/Scripts/python.exe -m pytest -q -n 3 tests/unit/test_policy_map_label.py -k "density_shift_and_cap or coverage_follows_each_emitted_comparison or known_shift_mixed" --tb=short -rfE`.
All 17 failed as intended in 85.67 s. Nine failed at the label and eight at the limits. See .venv/x216-tests/red.log.

## Reproduction at e016075d85e

Thirteen single fits, no study runs. Use continuous A, Y, the law's covariates and Shift(0, cap=None) as reference. Each changed policy below retained support for its mean and difference with intervals, unchanged reason and limits, unless noted. These checks concern labels only.

- canonical_shift_policies.shift_dgp at PRIMARY_CURVATURE, pandas sample 1400, seed 248899, QuadraticShiftOutcome and OracleShiftDensity with 320 bins, in-sample, simultaneous=False, max_iter=100, tol=1e-10, random_state=0. Mean and difference at +0.5 cap 3 were 3.140254 and 0.311313. At +1 cap 3 they were 3.306344 [3.190511, 3.423002] and 0.477403 [0.435179, 0.519513]. At +0.5 cap 1.5 they were 2.892164 and 0.063223. No warnings. Uncapped +0.25 and +0.5 warned about 0.1% and 0.2% above maximum. Adding Scale(1.2, cap=None) to the measured capped fit made all five outputs experimental with intervals and warnings. The three-bin control belongs to X218.
- _point_shift_learned_density_law.draw(3000, 248899), estimator('crossfit_learned', frame, 42, policies=...), three folds, 40 bins. At +0.5 cap 5 mean and difference were 4.178642 and 0.784360. At cap 1.5 they were 3.482753 [3.380724, 3.585665] and 0.088470 [0.076296, 0.100762]. Neither fit warned. Uncapped +0.5, +1, -0.5 and +3 warned respectively about 0.5%, 1.3%, 0.2% and 27.1% outside observed dose bounds.
- Scratch: %TEMP%/X216-repro (probe.py and cloudpickle, automatic cleanup denial, do not retry). Row-local .venv now installed from the lock with dev and docs.
