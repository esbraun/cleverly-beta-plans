# X218 full CI remediation

Run 51063236661 on 1ad20d9507b. No library PR. All failures must clear before opening.

## Grid construction

Jobs 157666799956, 157666800121, 157666800184 and 157666800207 failed on exact-law density fits. A local single-worker run of test_hazard_mtp.py, test_mtp_atoms.py and test_longitudinal_mtp_censored.py with -k "density and (wrong_hazard or mixed_law or censored_continuous)" had nine failures, eight passes and 144 deselected. The longitudinal influence derivative tests also failed on CI.

The new _grid call to _refined_grid bypassed bin_edges. tests/longitudinal_mtp.py:161–185 supplies the exact law that way. tests/studies/mtp_density_tails_fits.py:421–422 uses the same replacement for the pre-fix histogram control, including the oracle construction at line 519. The old study records predate this unmerged regression. No study was run with it. Restore the shared replacement behavior and verify it on a law where the default refinement changes the grid. Require a known surviving core only from the standard builder, leave replacement provenance unknown and preserve the single quantile calculation. Restore the existing public builder mutation. Do not change a threshold, artifact, declaration or study.

## Parallel worker observation

Job 157666800121 on Python 3.13 failed test_threads_per_fit.py:272 for loky. The exact thread count assertion passed, but the three small folds logged a single worker. A bounded wait at the parallel test spy makes two distinct workers observable while keeping the count and concurrency requirements. Verify the serial control still fails the concurrency requirement.

## Gates

Run focused before and after checks. Repeat independent implementation review on the diff against 1ad20d9507b. Recheck docs, static gates, local fast suite and full CI on the corrected branch.
