# X314 solver checks operations repeat

**Clean within scope.** No blocker or should-fix remains from the [first review and response](solver-checks-review.md). Static inspection of the [brief](solver-checks.md) from plans `5a6c81e88e6f` to `dad441cd3400` only, including the library pin change. The [hold](row.md) remains in force. No launch clearance.

- The filtered fetch now uses a persistent named origin and still checks FETCH_HEAD against the assignment. All three paths are nonempty regular blobs at the reviewed plans commit. The shell checks each extraction for nonzero size and compares its Git object ID with the pinned tree entry before use.
- The new full library pin matches `7cc6d29ab1d`. Only `_bounded_root.py` and `test_bounded_mechanism.py` changed since `dca3edab1cd`. Both remain in the nine-file line-ending and Ruff checks. The solver remains in mypy scope and both new regression cases are included in the three interpreter runs.

No tests, VM operations or remote checks performed. Runtime and remote availability remain unverified.
