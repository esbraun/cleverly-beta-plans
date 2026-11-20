# Dropping glmstar: default path digest check

Eric chose "Drop glmstar" (2026-11-20, 22:23Z) after K2d left glmstar no faster than the built-in
solver. The code PR is cleverly-tmle #739 (branch head `441967c84`).

`run.sh` runs the K2d acceptance child (`../k2d-accept/child.py`) on base main `7b4d0f08a` and on
the branch, with every BLAS and OpenMP thread count set to 1. The child hashes each estimate (psi,
variance, influence curve, inference), the C-TMLE record without the L1 solver fields, and the
nuisances. All 9 cells give the same digest on both arms (`digests.jsonl`):

| case | n | digest (first 16) |
| --- | --- | --- |
| `lasso_default` | 100,000 | 09642a2ab2b68497 |
| `lasso_default:p=20` | 20,000 | f75cf23e0197f38f |
| `derivative_cv` | 20,000 | 863ab906d358a5b2 |
| `lasso_default:arms=3` | 20,000 | 2e5269d3b6d7ab5b |
| `lasso_default:weighted` | 20,000 | 5ec73f0c11753856 |
| `derivative` | 20,000 | 657646bbaee3e938 |
| `lasso` | 20,000 | 08636be87e0878dc |
| `lasso_default:patience` | 20,000 | 847f65246e99f993 |
| `lasso_default:weights_missing` | 20,000 | d18afac2caac056f |
