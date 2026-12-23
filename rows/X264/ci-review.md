merge

Blocker 0, major 0, minor 0, nit 0

## Verified, no finding

Static review of tests/unit/test_check_summaries.py against 75fbf84b9e6, including staged edits. No tests or studies run.

- The registered classifier scopes emit a density ratio method mismatch even for the default missing route. Both prefix lookups previously had no matching entry. The new prefix supplies the missing mapping and keeps unknown axes fatal.
- The classifier and density cases exercise agreement and disagreement across registered scopes. Both valid mismatch descriptions contain density. The isolated test pins the exact technical and plain outputs for density, missing and unknown routes and requires no mismatch for classifier. Swapping the two descriptions would fail.
- The unchanged every-axis witness will fail if the new mapping goes stale. No exemption, relaxed assertion, threshold change or production change.

## Findings

None.
