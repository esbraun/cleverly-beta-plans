## What this changes

Two release-audit residuals of X168-F5 (row X137, parts 2b and 2c) are fixed here. Neither changes a result: every output is bit-identical. The memory is lower.

- **Part 2b (residuals a and c).** The pooled hazard and pooled-stack predictions now run in preallocated row blocks (`_nuisance.py`, `pooled_hazards.py`). A resolved static plan's arms are held once and read-only (`regimen.py`, `estimator.py`). The hazard walk now holds two states instead of a chain of them, the logit clip is done in place, and held nodes share one ones-vector.
- **Part 2c (residual a, the walk).** Read `hazard.py` first. The node-wise hazard walk keeps only logits. Each state's hazards, survival and incidence are computed lazily. The candidate's scores run in row blocks of 4,096 (`_WALK_BLOCK`). Reductions over the full array stay in their original order, which keeps the result bitwise. This follows Eric's 07:19Z decision: restructure the walk bit-identically, and judge node-wise hazard cells at 8 designs + retained records + 4 `n x T x L x J` arrays.

Plans: `rows/X137/plan-f5-walk.md`, the implementation review in `rows/X137/implementation-review-2c-1.md`, and the ladder and equivalence brief in `rows/X137/brief-ladder-2bc.md`.

## Evidence

- **Golden witnesses.** Exact hex captured at base 55f03a8b (`tests/unit/golden/hazard_walk.json`). The new code matches it at block sizes 1, 7, one that does not divide n, and one above n. The cases are single and multinode, bounded, full and empty cells, trimmed and loss weights, MSM, stopping rules, `iterate="best"`, and competing risks. Two mutation controls (a block-offset bug, and a C-order `terms` at J = 2) fail the witness (`tests/unit/test_hazard_walk_blocks.py`).
- **Equivalence.** 10 canonical hazard and point-survival studies (10 replicates each) and 7 properties modules (budget 3) were run on base 9bd704f0 and candidate be451029. In `compare.json`, all 17 are bitwise and none regenerates (plans branch `claude/x137-ladder-2bc`, `rows/X137/eq-2bc`). No study is regenerated.
- **Memory ladder.** RSS peak above the plan stage, in designs of 8·n·(p+1) bytes, base -> candidate:

  | cell | base | cand | records | line (8 + records) |
  | --- | ---: | ---: | ---: | ---: |
  | hazard 100k x 100 | 11.36 | 5.14 | 3.21 | 11.21 |
  | hazard 300k x 100 | 10.95 | 4.60 | 3.21 | 11.21 |
  | hazard 100k x 20 | 55.64 | 22.25 | 15.43 | 23.43 |
  | hazard 300k x 20 | 52.22 | 21.39 | 15.43 | 23.43 |
  | iterated mean 100k x 100 | 9.82 | 9.22 | 6.82 | 14.82 |
  | iterated mean 300k x 100 | 9.08 | 8.27 | 6.82 | 14.82 |
  | iterated mean 100k x 20 | 39.33 | 35.78 | 32.78 | 40.78 |
  | iterated mean 300k x 20 | 36.92 | 33.14 | 32.78 | 40.78 |

  Every node-wise cell is within even the stricter 8 + records line. Hazard cells have 4 `n x T x L x J` arrays more room on top of that. The 10 pooled cells (hazard and iterated mean, cross-fitted and not, 10k to 100k) are at or below base.
- **Targeted tests.** `test_survival_memory`, `test_hazard_walk_blocks`, `test_hazard_full_cells`, `test_hazard_survival_mutations`, and the hazard and longitudinal-survival modules. CI runs the full suite.

**Shared-test edits.** `tests/unit/test_survival_memory.py`: `POOLED_BOUND` for hazard is re-baselined to (1) 1.0 and (3) 0.8, against measured 0.88 and 0.63. The bounds measure pooled memory as a fraction of the node-wise reference. The node-wise reference fell by 0.345 stacks under 2c, so the fraction rose without the pooled path using more memory. The controls (4.75 and 4.67, and vstack 1.79) still fail the bounds. No validation floor is changed. `test_hazard_survival_mutations.py` and `test_hazard_full_cells.py` read the walk's lazy state instead of its stored arrays.

Part 2a (#1097) has merged; main is merged in.

## Docs

`docs/technical-reference/longitudinal-tmle.md` has an updated memory note for the walk.

Docs-waiver: docs/technical-reference/cv-tmle.md: pooled predictions are bit-identical, only blocked
Docs-waiver: docs/user-guide/longitudinal-estimators.md: no user-facing behaviour or option changed here
Docs-waiver: docs/user-guide/longitudinal-plans.md: plans resolve and behave exactly as before
Docs-waiver: docs/user-guide/longitudinal.md: no user-facing behaviour or option changed here
Docs-waiver: docs/user-guide/survival-competing-events.md: hazard fits return bit-identical results
Docs-waiver: docs/user-guide/survival-fitting.md: hazard fits return bit-identical results
Docs-waiver: docs/user-guide/survival.md: hazard fits return bit-identical results
Docs-waiver: plan_designs: internal helper of LongitudinalData, documented in its docstring and the reference

## Checks

- [x] `ruff check .` and `ruff format --check .` pass on the changed files
- [x] `mypy` passes on the changed modules
- [ ] `pytest -q -n auto --dist loadgroup` (CI; only targeted tests run in the cloud)
- [x] `python -m tests.docs_impact` passes
- [x] `nox -s docs` passes
- [x] no regenerated artifacts: equivalence is bitwise

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015s36CntgJUrMw9RZfsVpFj
