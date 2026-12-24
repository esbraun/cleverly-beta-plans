# X312 plan review

Rev 1 at plans `b7d455a1`, fresh context, 2026-12-24: sound, no blocker, one major. The findings
table of the plan was confirmed by probes, except the `decision=` nulls.

| finding | severity | answer |
| --- | --- | --- |
| 1. `refuse_non_numeric` on longitudinal covariates refuses object and sparse numbers, against criterion 2 | major | adopted: the covariates read through `numeric_column` |
| 2. a `None` in `decision=` reads False today, and a null on a unit's first row is harmless | minor | adopted: accepted on first rows, refused after; finding corrected |
| 3. `column_array` also parses sparse text and binary | minor | adopted: `_refuse_text` judges both |
| 4. a failed read or cast raises many classes | minor | adopted: one guarded block, each case tested |
| 5. object complex, `np.timedelta64` and `bytearray` slip through | nit | adopted: only real numbers, decimals and booleans pass |
| 6. the old cast is no oracle for a nullable boolean with a null | minor | adopted: literal expected arrays |
| 7. null and range tests cover only covariates | minor | adopted: every survival role |
| 8. the covariate text test must assert the role | nit | adopted |

The major's fix reuses the reader the review had already judged, so the implementation review checks
it, with no separate repeat.
