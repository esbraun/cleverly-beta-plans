# X155-F5 fix progress

- Branch: cleverly-tmle `claude/x155-f5` (from main bcf54f01), commit "Hold a Riesz fold's joint
  levels as an array, and only for the default dictionary".
- Change: default dictionary's joint levels are an (L, k) array (np.unique axis=0), `_codes`
  vectorized; a declared dictionary holds none; new `column_values` for the appendix start.
- R0 harness cell: 11.47 GB / 95 s before, 1.63 GB / 60 s after (rows/X141/audit-evidence-X155.md).
- Tests: two new in test_riesz_direct.py, both fail on main. docs_impact PASS with pr-body.md.
- Riesz tests 663 passed. Review 1: merge (review-impl-1.md); minors: test now bounds pickled size, field order and docstring fixed; knots copy and pre-R-D4 unique left as is (in PR body). PR #1051. Next: merge after green CI. Merge before or with #1035: #1035 planned_fits builds every fold dictionary, 11.9 GB at R0 on main levels (review-findings-1).
