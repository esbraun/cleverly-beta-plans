# X312 implementation review

Commit `75c3075c7`, fresh context, 2026-12-24: no blocker or major. About 55 dtypes compared with
main on both `from_frame` routes: no numeric column changed or newly refused. 20 of 23 mutations caught.

| finding | severity | answer (`5ac6005a3`) |
| --- | --- | --- |
| 1. `decision=` docs stale in `fit` and the reference page | minor | fixed; docs-impact passes |
| 2. a missing mark refused on a row dropped at a death | minor | fixed: accepted there, tested |
| 3. two untested branches | nit | `np.bool_` tested, the unreachable test removed |
| 4. "is stored as Unknown" | nit | fixed: the backend's own dtype is named |
| 5. `column_array` parses `bytearray` | nit | fixed |
