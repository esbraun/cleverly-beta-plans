## What this changes

Read src/cleverly/_support.py first. T21 matched a known density without checking its resolution. At +0.5 capped at 3, even three core bins gave the mean and contrast a supported label. X218 checks the fitted grid, original maps and actual reference when assigning support.

The #1263 sparse-arm explanations are retained in bootstrap and band results. After #1259, T21 and the per-arm check share the estimand keyword. Bootstrap stamping uses it too. Four direct calls in test_policy_map_label.py use that keyword with unchanged expectations.

The same branch fixes an ATMLE memory underestimate found by the full CI run. The cost plan and fitted route now count task indices, nuisance predictions and stacked copies that the parent retains during parallel selection. A tight budget may select fewer workers. The serial guard is unchanged.

## Evidence

The dedicated Linux fast suite on ad1c98f2e27 passed with 84,094 passes, 2,818 skips and 15 expected failures. Both Riesz modules passed all 222 tests. After integrating #1269 and #1283, 945 tests in 17 affected modules passed on 91fba57c472. The only textual conflict was the pair of imports in tmle.py. Independent review verified both sets of changes across all shared files. Integrating #1276 then required keeping both sets of test-tier entries. The full profile is required on the current PR head before merge.

[Full CI](https://github.com/esbraun/cleverly-tmle/actions/runs/51090125212) on adcc87b0008 passed all 47 applicable jobs, including all interpreter shards and the property differential. The independent review also passed 1,653 sweep and plot checks.

After integration with #1256, all 387 targeted checks and both shift limitation checks passed. At 45e778060d3 the policy module passed all 157 tests, including both fitted-route regressions. A focused rerun passed 12 cases. The new route witnesses had four failures before the fix.

After restoring the shared grid builder, 84 exact-law density tests, 232 density and study-design tests and 53 thread tests passed.

The primary shift-policies study covers five targets at 320 core bins. The 20-bin Python property evidence covers only the capped shift against natural course with both nuisances correct. Refinement preserves core boundaries. Lost quantiles, unavailable provenance and other grid sizes cannot establish these claims. The separate learned-density route retains its own grid and policies. On replay, changing a declaration cannot make a learned fit count as known or confer the 40-bin label on another resolution.

The shift-policies and point-shift-learned-density results stand. The density correction changes no numerical fitting, targeting or interval computation. Other density studies are unaffected because the extra diagnostic reports a count from existing quantiles. No artifact or study declaration was regenerated.

Shared test changes align the T21 positive in tests/studies/support_cases.py with the primary grid. The point density and tuned cap tests use a real matching oracle, retain the coarse negative and isolate the tuned-cap difference. Their entries in tests/tiers.py preserve every-interpreter coverage when importing that oracle. test_density_reconstruction.py checks replacement grids and the existing unrefined negative control. The original two-draw 0.05 gap threshold remains unchanged. In test_threads_per_fit.py a bounded wait for the second worker prevents the first worker from consuming every small fold at startup. Both original assertions remain. A forced serial run fails the new wait as intended. Main already includes the identical fresh-worker fixture repair from #1264. Both memory bounds are unchanged. No thresholds or floors changed.

Seven new ATMLE checks failed on the old estimate. The targeted Windows run passed 26 tests and skipped the four Linux RSS checks. test_atmle_parallel.py measures retained bytes independently for pooled and CV fits, checks the one-byte budget boundary and preserves the worker ladder. test_atmle_streamed.py supplies the missingness flag for its existing budget check and compares the plan with a two-worker fit. The ATMLE study uses serial selection so its numerical evidence stands.

The first completed Linux fast suite on adcc87b0008 found one Riesz sweep-count mismatch. The policy fixture has duplicate columns with equal penalties. Changing only the summation order on Linux reproduced a shift from three to four sweeps with the same tuning choice and convergence decisions. The new test pins the archive count, independently computes the first valid stop on the live inputs, checks the solution against the optimality conditions and replays both sides of the stopping boundary. All other sweep comparisons, scientific tolerances and the exact same-host isolation check remain. Seven mutations failed as intended, including a late finish that passed both capped replays. Both the original reduction and the 31-row reduction passed the revised controls. No production solver, golden archive or Riesz study changed.

## Docs

Updated the learned-density evidence page, the technical index, point-treatment TMLE, nuisance learners and the continuous modified treatment policy evidence page. Corrected the grid description in longitudinal TMLE and the policies and settings guides. The adaptive TMLE reference and planner note describe parallel memory use and exclusions. DensityDiagnostics distinguishes requested, surviving and refined bin counts.

Docs-waiver: docs/user-guide/trial-with-external-data.md: The fixed-thread example still uses up to four processes as memory allows and links to the updated accounting.
Docs-waiver: docs/development/pull-requests.md: The two oracle imports preserve the existing test tiers and change no CI jobs or PR requirements.
Docs-waiver: docs/development/testing-strategy.md: Two library tests using study fixtures join EVERY_WITH_STUDY_IMPORTS exactly as the existing tier rule requires.
Docs-waiver: docs/technical-reference/inference.md: Passing the estimate name to the support check leaves inference statuses, interval construction and standard errors unchanged.
Docs-waiver: docs/user-guide/estimands.md: The private policy record verifies cached arms without changing any policy definition, target or contrast.
Docs-waiver: docs/user-guide/methods-learners.md: The grid check changes no learner selection or validation advice and the examples make no T21 coverage claim.
Docs-waiver: docs/user-guide/results-assessment.md: Rebuilding support by estimate name preserves the existing per-estimate reason, result interface and saving instructions.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [x] `pytest -q -n auto --dist loadgroup` passes
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [x] `python -m build`, strict Twine validation, archive checks, and clean install checks pass
- No artifacts regenerated.
- X218 is an external audit correction with no roadmap entry.
