<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqGd2jQapuH2sDvTx6zAq4R3)_

## What this changes

Closes audit row X200 (EFA-017). With seeded learners and a `random_state` on the
estimator, the order of `candidates=` no longer moves any number in `rank_exposures`.

By default each candidate's fit adjusts for the other candidates, and they joined the design in the
order the call listed them. A learner that reads column positions (a tree with a random feature
subset, a gradient booster) then gave other estimates and p-values when the list was reordered. On
the audit's law with seeded trees, n = 600, the largest move of any reported number across the six
orders was 1.04. It is now exactly 0.

- The other candidates join after `covariates=`, sorted by name with digit runs read as numbers
  (`X2` before `X10`): the order the max-T draws already use. The caller's order of `covariates=`
  is kept.
- Rows with equal adjusted p-values are sorted by their own p-value, then by candidate name.
  They used to keep the listing order.

The adjustment sets, the estimand and the inference are unchanged. Read
`src/cleverly/exposure_ranking.py` first.

## Evidence

- `TestTheListingOrder` compares the whole table and the correlation matrix exactly over every
  order, under max-T at two seeds, BH, a fixed covariate order and no mutual adjustment. Removing
  any of the three parts of the change fails at least one test.
- The existing draw-order test keeps its bounds, but now permutes the rows given to
  `_canonical_step_down`: rows reach it sorted, so its whole-call control could no longer fail.

| record on the changed path | class | reason |
| --- | --- | --- |
| `variable_importance` | unaffected | it lists `X1` to `X10`, then `Z`, which is already the sorted order. 8 replays at n = 4,000 (2 laws, both configurations) give identical estimates, standard errors, p-values and adjusted p-values on base and head |
| `ranking-exposures` tutorial sweep | stands | logistic regressions; base against head moves at most 8e-16 on four of its draws |

No other registered study calls `rank_exposures`, so none is rerun.

Gate: the four `test_rank_exposures*` modules and `test_variable_importance_design.py`, 233 passed.
CI runs the full suite.

## Docs

Updated: `docs/user-guide/rank-exposures.md`, `docs/technical-reference/validation-methods.md`, and
the re-executed `docs/examples/ranking-exposures.ipynb`, where two tied rows swap and no number
changes.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes on the changed module
- [ ] `pytest -q -n auto --dist loadgroup` passes (left to CI)
- [x] `python -m tests.docs_impact` passes
- [x] `python -m tests.prose` findings are fixed or judged
- [x] the documentation builds with `-W`

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4bNTLfKffgADx23nbY
