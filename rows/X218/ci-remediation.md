# X218 full CI remediation

Run 51063236661 on 1ad20d9507b. No library PR. All failures must clear before opening.

## Grid construction

Jobs 157666799956, 157666800121, 157666800184 and 157666800207 failed on exact-law density fits. A local single-worker run of test_hazard_mtp.py, test_mtp_atoms.py and test_longitudinal_mtp_censored.py with -k "density and (wrong_hazard or mixed_law or censored_continuous)" had nine failures, eight passes and 144 deselected. The longitudinal influence derivative tests also failed on CI.

The new _grid call to _refined_grid bypassed bin_edges. tests/longitudinal_mtp.py:161–185 supplies the exact law that way. tests/studies/mtp_density_tails_fits.py:421–422 uses the same replacement for the pre-fix histogram control, including the oracle construction at line 519. The old study records predate this unmerged regression. No study was run with it. Restore the shared replacement behavior and verify it on a law where the default refinement changes the grid. Require a known surviving core only from the standard builder, leave replacement provenance unknown and preserve the single quantile calculation. Restore the existing public builder mutation. Do not change a threshold, artifact, declaration or study.

## Parallel worker observation

Job 157666800121 on Python 3.13 failed test_threads_per_fit.py:272 for loky. The exact thread count assertion passed, but the three small folds logged a single worker. A bounded wait at the parallel test spy makes two distinct workers observable while keeping the count and concurrency requirements. Verify the serial control still fails the concurrency requirement.

## Gates

Run focused before and after checks. Repeat independent implementation review on the diff against 1ad20d9507b. Recheck docs, static gates, local fast suite and full CI on the corrected branch.

## Results

- d4808a3e535 and 90669682cfb restore override behavior and document the provenance limit. On the broken code the two new tests and restored W1 control failed. 84 density cases across the three modules above plus test_influence_gateaux_longitudinal_mtp.py passed after the fix. The pre-fix study design control and density_reconstruction, density, density_bins_consistency and density_long_design modules passed all 232 tests. Six Liblinear convergence warnings. No study regeneration.
- 0d2feb1f2b7 keeps both original assertions. With a 12-second second-worker delay all 18 calls originally ran on one worker. After the fix both loky workers ran with the requested count of 3. The forced serialization control failed after 30.23 seconds as expected. All three focused cases and all 53 module tests passed.
- Independent review in ci-review.md passed. Ruff lint and formatting, mypy on 367 files, prose, docs impact and strict site build passed.

- The additional 14 modules that use exact_bins passed 583 tests. Final archive and clean installs passed after the grid correction.

## Fresh worker size

Job 157666800227 also failed test_the_worker_base_is_at_least_a_fresh_worker on Linux Python 3.13, 381984768 bytes against the 335544320-byte base. Independent Windows probes reproduced reuse of already busy workers. Commit dfc67c7f42a uses the existing _pool_pids(2) shutdown and rendezvous to get two fresh workers and read resident size for each after import. Both original inequalities and the transient peak tests are unchanged. Windows ran 14 cases and skipped four Linux checks. Verify real /proc measurements in full CI.
