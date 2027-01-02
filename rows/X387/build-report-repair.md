# X387 repair

## Open questions

None. No study or registered draw was run. No registered cell is expected to move.

## Scope and departures

The repair request supersedes the original build checklist. Steps 0, 5 and 6 were skipped.
No estimator, threshold, seed, support label, warning, study file or gate changed.
The existing test in test_level_mean.py gained assertions. No assertion was weakened.
No compatibility code was added.

## Changes

- src/cleverly/inference/influence.py:2894,5548 records the frozen correction when applied to a restored mean.
- At 3309–3315 the estimate must retain that record, scale variance and match the private variance times its multiplier. An inconsistent replacement reverts to the original refusal. The existing loader revalidates it too.
- At 3277 and 5096 the original input and deliberate removal of leverage clear the expected record. Raw draws and retargets have no correction recorded.
- docs/technical-reference/inference.md:416 and docs/development/releases.md:13 explain the refusal. Existing docs routing and the every tier cover these files. No budget exception.

## Tests and mutations

BASE code with the first tests gave 7 failures and 5 passes. Each deletion below ran alone, failed at the intended assertion and was reversed. Lines refer to tests/unit/test_level_mean.py.

| Test | Deleted check or reset | Result |
| --- | --- | --- |
| test_point_keeps_arm_correction:441 | clear leverage | retained correction detected |
| same:442 | restore support | wrong support detected |
| test_private_mean_leverage:377 | reject leverage on private mean | improper restoration detected |
| test_restored_correction:328 | require recorded correction | removal with raw variance accepted and caught after load |
| test_unscaled_saved_correction:354 | require scaling | disabled scaling on the shared saved record caught |
| test_restored_correction:328 | check variance product | raw variance with correction caught |

Replacement tests cover both live and loaded estimates and independently altered saved results.
test_uncorrected_rule_mean:361 checks a saved draw, retarget, intentional removal and reapplication.

## Bit comparison

Against a4184d400, 28 fresh fits gave 166 snapshots, 414 estimate records and 82 warnings.
The two 188828-byte streams matched exactly, including 98 ordinary and 4 sparse restored mean records.
The comparison encoded estimates, variances, diagnostic and reported errors, additions and interval limits as float64 bytes. It compared statuses, support labels and reasons, band eligibility and warning categories and text.
It included point and one- and two-visit longitudinal fits, pairs, hit and no-hit rules, stochastic controls, weights, missingness, folds, strata, clusters, repeats, sparse arms, saved copies, draws, retargets and bound replays.
These are synthetic fixtures. Registered study results were not examined.

## Commands and results

Scripts and logs are in evidence/build-repair. Run checks.sh from the library root.
- `python mutate.py` gave 6 isolated failures, source restored.
- `python compare.py` on each checkout, then `python check.py` gave Identical 188828 f8b98b89f7998af76192c449b678534280c50bf6e669da7340e02cdebe87c208.
- `python -m tests.docs_impact --base HEAD --worktree` gave PASS. The default comparison included pre-existing changes back to main and flagged six unrelated pages.
- `python -m tests.prose --path` on both pages flagged no edited sentence.
- `ruff check` and `ruff format --check` on changed files gave All checks passed! and 4 files already formatted after fixing four dictionary literals.
- `python -m pytest -q tests/unit/test_level_mean.py` gave 43 passed, 77 warnings in 3.33s.
- `CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit` gave 2 failed, 12436 passed, 1 skipped in 153.13s.
- `checks.sh lean` on BASE gave 2 failed in 16.91s. Both red-cell ledger cases need the omitted continuous_time_longitudinal/longitudinal-rows.csv.gz. The skip measures full checkout size.
- `mypy` gave Success: no issues found in 418 source files.
- `git diff --check` gave no output.

The lean checkout cannot verify those two ledger cases. No full suite, study or documentation site build was run under the repair scope.
