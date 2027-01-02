# X420 · Transforming an estimate once

## Open questions

None for the two refusals. Severity stays S4. No built-in caller passes either input.
The exported callback helper can accept an arbitrary callback. A caller that returns a pooled or transformed object violates its one-draw contract. Its existing ValueError handler reports a transform-domain error for that invalid callback.

## Scope and departures

- Library BASE d7144018272e94b2e3b11f8b80809d610d34777d and plans b7ddf4598ff954e889cd19cef9e33a597d5c3d94. Used scope.md and the three row logs. The X352 directory was absent at this plans revision, so I reconstructed the controls from the current policy pair and a level of 0.435.
- A private pooling flag was necessary. At BASE a plain level median has both _split_added=None and _split_withheld=False, just like one original level. A test with unequal split points shows the variance differs. Testing either marker alone would allow the late transform. The new field changes private serialized state, so comparisons use the reported results after round-trip. The comparison excludes pickle bytes.
- Three shared tests explicitly required the unsafe operation. All three now require refusal and check the valid split-first alternative. No status, threshold, support rule, floor, law or seed changed.
- Release notes are assembled for a release from merged changes. The draft is in evidence/build/release-note.md. No release or pull request was created.

## Anchor and caller audit

- Relative to aa07f609, X385 changed transform_estimate to read the derived status. X384/X396 changed split variance handling, X385 kept restored-level restrictions and X395 carried static risk-ratio information in median_estimates. X420's earlier interval_reference guard is present at BASE influence.py:5725. None changes the decision in scope.md.
- X413 part 3 has **no function overlap in results.py**. It changes smooth_contrast, ratio_contrast, _finalize_bootstrap, derived_bootstrap and attach_bootstrap. In influence.py both change median_estimates, ParameterEstimate fields and its displayed signature.
- BASE results.py:1809,1925–1927,2081 replace the old anchors. Only median_derived calls transform_estimate. Point estimators/base.py:1350, longitudinal/estimator.py:3070 and longitudinal/structural.py:5093 pass fresh per-draw contrasts. The structural callback suppresses its own transform for repeats. The point and longitudinal ratios at :1548 and :3263 and longitudinal linear functions at :3710 pass no transform.
- Single draws use smooth_contrast or ratio_contrast. Mediation, blip, adaptive trial and survival results have separate contrast builders. Sensitivity reads the tilt decision at sensitivity/missingness.py:861. Plotting, interval replay, saving and loading never call the helper. Repeat means do not call it. See search.txt, routes.py and options.py in evidence/build.
- No study or registered cell moves. No new estimator, variance formula, reported quantity or pairing meets the owner's study or screen criteria. No study, smoke or runner brief was needed.

## Changes and regressions

- src/cleverly/inference/influence.py:2867,4743,6860 records pooling privately and excludes it from comparison, repr and the displayed constructor. One draw still returns its input.
- src/cleverly/inference/results.py:1814,1848–1856 documents and rejects both inputs before any slope or cluster handling. Removed the obsolete post-pooling variance rescale.
- docs/technical-reference/inference.md:3504 and docs/user-guide/results-assessment.md:53 explain how to change scale.
- All six regression cases failed with DID NOT RAISE on unchanged BASE code and passed on the build. Each mutation was applied in memory and removed before the passing rerun.

| Test in tests/unit | Witness | Mutation caught |
| --- | --- | --- |
| test_policy_ratio_interval.py:814 test_complete_transform | Split additions of 0.01, split-first variance differs from the late delta calculation | Disable pooling guard or omit pooled stamp |
| :843 test_transform_refuses_a_plain_median | Unequal levels, variance above a single draw | Either pooling mutation or check only _split_added |
| :853 test_transform_refuses_a_withheld_tilt | split_hidden_variance and tilt withholding survive refusal | Both pooling mutations |
| :867 test_transform_refuses_log_then_logit | Direct logit has the analytic variance | Disable second-transform guard |
| test_constant_level.py:2379 test_level_pair_median | Split-first route keeps constant_arm_cell_plugin | Both pooling mutations |
| test_level_bound.py:425 test_mixed_adaptive_median | Original and saved adaptive medians in both draw orders keep the restored split restriction on the split-first route | Disable pooling guard |

The tilt control tests the flag used by missingness_tilt. A generic .ci alone does not apply that decision. BASE's late log dropped the split source and withholding. At 0.435, log then logit multiplied variance by 5.284713964856652 relative to direct logit. Both calls now raise ValueError with one sentence giving the correct call.

## Comparisons

- routes.py logged 24 clean log or logit inputs across the three callers, including a reloaded fit. It also checked ratio, plotting, tilt, reference replay, restricted mean and total incidence. Byte-identical records include hexadecimal points and variances, curve digests, limits, exported fields, statuses, labels and warnings.
- options.py crossed plain, strata, cluster and weight designs with complete or missing outcomes and one or two draws. Each of the 16 fits used two bootstrap replicates. Original, loaded, retargeted and replayed results agreed byte for byte on valid calls. The script separately checks the changed exceptions.
- wrappers.py checks a mediation contrast and ratio, an adaptive trial, a blip projection, a continuous survival risk and a repeated longitudinal fit from CausalStudy. All three additional traced inputs on that last route were untransformed splits.

## Commands and last lines

Run Python in the relevant library root with src and the root on its import path. The scripts and outputs are in evidence/build. Both library imports were verified. Numerical libraries used one thread.

| Command or script | Last line or result |
| --- | --- |
| git clone --filter=blob:none --no-checkout for both repositories, sparse checkout and detached worktree | Both library HEADs at d71440182, plans at b7ddf4598 |
| uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project | + wcwidth==0.9.4 |
| bash search.sh and anchors.sh | One production call site, results.py:2081 on BASE |
| python -m pytest -q on the first five regression cases | 5 failed on unchanged code, then 5 passed, 267 deselected, 1 warning in 1.15s |
| python mutations.py and python repair.py | 10 restored checks passed, then Restored mixed adaptive case passed |
| bash compare.sh | cmp equal for routes, options and wrappers, expected differences only for control |
| python -m tests.docs_impact --base BASE --worktree --body-file release-note.md | PASS |
| python -m tests.prose --path on each changed page | No finding on either addition |
| python -m ruff check --no-cache . | All checks passed! |
| python -m ruff format --check --no-cache . | 4148 files already formatted |
| python -m mypy with a fresh cache | Success: no issues found in 418 source files |
| CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit | 2 failed, 12424 passed, 1 skipped in 282.62s |
| bash direct.sh with targets.txt | 1 failed, 1606 passed, 1 skipped, 3 deselected, 540 warnings in 739.09s |
| bash recheck.sh on BASE, only those three failed IDs | 2 failed, 1 passed, 1 warning in 29.37s |
| python -m pytest -q tests/unit/test_level_bound.py after repair | 18 passed, 11 warnings in 4.53s |
| Ruff lint and format on that last file | All checks passed! / 1 file already formatted |

The updated adaptive test failed on unchanged BASE code in red-mixed.py. The original adaptive test passed on BASE and failed here because it required a late transform of a stored median. The replacement keeps its original status check via median_derived and tests the refusal before and after reload. The changed file alone was rerun after this test-only edit. No new module, tier or CI budget entry was needed.

## Limits

- Both static failures are in test_red_cell_ledger.py. Both revisions lack continuous_time_longitudinal/longitudinal-rows.csv.gz, marked S by Git. The lean size check skipped. The joint memory module skipped for missing torch.
- The search found 295 candidates. selected.txt lists 45 nearest files and targets.txt names the run, including the reviewed-function scans. deferred.txt names the remaining candidates outside this focused selection. Broader files ran selected cases. Excluded test_level_pair_whole_family and both test_shared_follower_difference cases to avoid study keys. No full suite, full-data verification or installed-package checks.
- Offline Sphinx stopped at missing myst_nb. The normal nox docs session would install the project and access external inventories, outside the permitted setup.
