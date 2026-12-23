Merge after fixes. The vector comparison fix is complete, subject to green CI.

Blockers 0 · Majors 0 · Minors 0 · Nits 0

## Verified, no finding

Reviewed b3ea1bc8d4b..2709488f488 against the previous implementation review and remediation table. Static review with shard 3 failure output. No tests rerun.

- The only edit is in tests/unit/test_point_vector_treatment.py at lines 825–842. The old numeric comparison failed on one of twelve entries for classifier and two for density. Both differences follow from the fixture. The vector adjusts for W alone and the scalar for F and W, so assessment.py:6616 gives widths 1 and 2.
- Both fits count the outcome slope. Only the vector density fit adds a joint cell model. The two binary F cells give one distinct slope (validation/nuisance.py:1093–1117). With no inverse-weight tests here, assessment.py:6635 yields families 1 and 1 for classifier, 2 and 1 for density. No implementation defect found.
- The test requires the reader on both sides and both calls must succeed. Removing or renaming it, dropping either pinned key, or changing any expected count fails the test. Exact equality of the remaining dictionaries covers new keys and nonnumeric values as well as all shared numbers. The comparison counts once after all assertions. The 30-reader floor, tolerances and all other checks remain intact. No skip, allow-list entry or stale exemption.
- The earlier cache snapshot and documentation fixes are untouched. No change to theory, scope, study or statistical claims.

## Findings

None.
