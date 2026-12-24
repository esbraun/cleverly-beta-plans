# X319 implementation review 4: check of the review-3 fixes

Opus 5.6 medium, fresh context, 2026-12-24. Read: `7afc3a49..060d1e8a` and the changed `test_projection_wald.py`. Verdict: 0 blockers, 0 majors, 1 minor. Findings 1 to 6 and 8 of review 3 are fixed; it did not check finding 7, the width gate. With the source files put back, every new test fails.

| # | severity | finding | answer |
| --- | --- | --- | --- |
| 1 | minor | With `targeting_scheme="fold"`, one random fold that lacks an arm of the feature withheld the coefficient. The withheld intervals cover: 0.963 (356 of 639 fits, 60 rows, 10 folds) and 0.985 (479 of 1,439, 30 rows, 5 folds). | Fixed in `d36fd988`: empty cells are looked for in the strata, not in the folds. The new test fails with the old argument. |
| 2 | not from this diff | With fold targeting, a fold that holds no row of the feature raises a raw `LinAlgError: Singular matrix` from `model.project`, not a library refusal (60 rows with 10 folds). | Not a change of this row: `main` raises it too. To be filed as a finding at the close. |

Paths it checked with fits: strata on both scales with rows, clusters, one and three splits; controlled direct effects; working models with strata and with an intermediate.
