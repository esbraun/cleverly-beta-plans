# X137 part 2c: node-wise hazard walk memory (X168-F5 residual a)

Rev 2, 2026-12-09. Eric 07:19Z (card): restructure the walk, and judge node-wise hazard
cells at 8 designs + the result's retained records + 4 arrays of `n x T x L x J` (the
walk's floor: current and trial hazards, mechanism, events). Rev 2 folds in plan review 1
(`plan-f5-walk-review-1.md`, NOT READY: findings 1-4, 7 blocking).

## 1. Evidence

R0 cell, node-wise hazard, cross-fitted, n = 300,000, p = 20 (T = 20 nodes, L = 2 levels,
J = 1 cause), traced on part 2b head 55f03a8b (`part2b/retained-hazard-300k-20.json`):
peak 47.9 designs, retained records 15.4, excess 32.5. Line under Eric's 12-09 amendment:
8 + 15.4 = 23.4 designs. RSS is judged and runs about 4 designs above the traced peak.

One design is 21 n-vectors. One `(n, T, L, J)` array is 40 n-vectors = 1.9 designs, so
the 8-design allowance holds about 4 such arrays.

Attribution at the peak, 30k x 20 (`part2b/attribution-hazard-30k-20.txt`), 1,010
n-vectors in all (48.1 designs):

| group | sites | n-vec | designs | retained |
| --- | --- | ---: | ---: | --- |
| two walk states: hazards, survival, incidence, logits, x2 | hazard.py:1070, 1092, 1099, 1156 | 320 | 15.2 | no |
| score temporaries of the candidate (`_observed`, `_per_survivor`, the per-horizon scale loop) | hazard.py:731, 855, 2658, 2683, 2688, 2735, 2743, 2751, 2753 | 220 | 10.5 | no |
| cumulative mechanism, raw and bounded columns | sequential.py:538 | 80 | 3.8 | no |
| inverse mechanism stacked | hazard.py:1824 | 40 | 1.9 | no |
| level plans, writeable, copied by `_resolve_plan` | hazard.py:1321 | 40 | 1.9 | no (the copy at estimator.py:1644 is) |
| events, initial hazards, encoded data, other records | hazard.py:1383, 1472, data.py:4188, estimator.py:1644, 4528-9, _nuisance.py:1587, ... | about 310 | about 14.8 | mostly yes |

The peak is the candidate's `_walk_scores` inside `walk_curve`: the accepted state and the
candidate are both fully materialised, and `_score_parts` builds its `(n, T)` and
`(n, T, J)` temporaries over every row at once.

## 2. Changes

All results stay bit-identical. Every operation over units in the walk is row-local
(element-wise arithmetic, and running sums or products along the node axis); the only
cross-unit operations are the final reductions (`mean(axis=-1)` over `(R, J, H, n)`,
`np.sum` over `(n, T)` in `walk_loss`, `np.average` in `levels`). The changes compute the
row-local parts in row blocks into full-size per-row outputs of the same shape and
layout, then run the existing reduction once on the full array. Element-wise IEEE results
do not depend on the block, `cumsum`/`cumprod` along axis 1 run in the same order per row,
and the reduced array is the same bytes, so the reduction gives the same bits.

W1. `HazardState` keeps `logits` (and `full`, `node_bounds`). `hazards`, `survival` and
`incidence` become cached properties, computed by the existing `__post_init__` arithmetic
on first read (`functools.cached_property`; works on a frozen dataclass without slots).
Nothing in the walk may read them (review 3): `levels`, `mixture`, `_walk_terms`,
`_classify` and `influence` go through `block()`; `mixture` writes per block into a full
`(n, T)` buffer and keeps the one `np.average(axis=0)`. A new `state.block(start, stop)` returns the three arrays for a row slice,
by the same arithmetic on `logits[start:stop]`, slicing a per-unit `full` (`(n, T, L)` on
slot states) and leaving a `(T, L)` `full` whole (review 4). Readers outside the walk (drift,
collaborative, separable, summaries, plots, `levels`, `_classify`, MSM `project`) read the
properties as before. The reported state materialises once, after the trial state is gone.

W2. `_score_parts` and `_path_score_parts` loop over row blocks: `_observed`, the inverse,
`q` and trimmed weight at the observed level, `ratio`, the running sums and the
per-horizon scale terms are taken on the block and written into preallocated `terms` and
`rows` of shape `(R, J, H, n)`. `terms` is allocated in the memory order base produces
in each branch (review 1): base's `terms` is a transposed view (held design
`np.empty((R, H, n, J)).transpose(0, 3, 1, 2)`-like; trimmed `np.stack` of transposes;
multinode einsum output order), and `scores` reduces `mean(axis=-1)` over that strided
axis, which changes bits at J >= 2 if the layout changes. Each branch asserts
`terms.strides` against a base-shaped reference in tests. `rows` stays C-order, which
matches base's per-`(j, h)` `row.mean(axis=1)`. `scale = rows.mean(axis=-1)` stays one call on the full
array. `scores`, `influence`, `_rule_state` and `_walk_scores` keep their reductions.
`influence` computes `plug` (via `mixture`) per block into its `(R, J, H, n)` output.

Every per-unit operand is sliced per block (review 4): `inputs.rows`, `observed`,
`observed_slot`, `observed_match`, `at_risk`, `events`, `inverse`, `q`, `weight[r]`,
`loss_weight`, per-unit MSM coefficients `(n, R, J, H)` (so `by_node`, `tail`), per-unit
`full`. `prefix_sum` gets block-local flat ids (rebased, `minlength` = block cells), with
an assertion that no prefix class spans two units, so the bincount order within a class
is unchanged.

W3. `direction` computes into a preallocated `(n, T, L, J)` output per row block (the
`inner`, `weighted` buffers become block-sized). The walk then forms the candidate's
logits in that same buffer: `step *= dx`, `step += state.logits`, clip in place, restore
the held `-inf` cells, which is element for element `moved`. A rejected candidate is
rebuilt by calling `direction` again, which is what base already does on every loop pass
(review 6), so the walk holds two `(n, T, L, J)` arrays: the state's logits and the
candidate buffer. The `-inf` restore takes its mask from `state.logits`.

W4. `walk_loss` and `_walk_terms` compute the `(n, T)` masked term per block into a full
`(n, T)` buffer, then the existing `np.sum` once.

W5. Inputs. `level_plans` makes its plan arrays read-only and owned, so `_resolve_plan`
keeps them without a copy (saves 40 n-vec; no writer found). In the shared-walk branch of
`_run_hazard` only, the estimator drops `pairs` and the `cumulative` argument once
`hazard_inputs` is built (`_cell_fits` reads only `observed_cumulative`); the MTP,
separable and MSM branches keep them, since they read `pair[1]` later (review 7). The fit
cache holds the columns weakly, so the release is real. `inverse` is built with
`np.divide(1.0, c, out=inverse[:, :, l])` (the cached columns are read-only).

Scope (review 9): the R0 cell runs `targeting="one_step"` (`walk_curve`). The library
default `"iterative"` (`solve_per_horizon`, which holds a `basis` of R·J x n·T·L·J) is
not changed here; its memory is not part of the F5 cells.

Block size: 65,536 rows, as E1, so the block temporaries are a fixed size and small
against n at R0.

## 3. Projection (traced, 300k x 20)

records 324 + inputs about 70 + state logits 40 + candidate buffer 40 + isneginf mask 5
+ per-row outputs about 32 (`terms`, `rows`, the walk's `curves`, `terms * weights`)
+ block temporaries about 0 = about 510 n-vectors = 24.3 designs traced. Line (Eric
07:19Z): 8 + 15.4 + 4 x 1.9 = 31.0 designs, so about 6.7 designs of margin traced and
about 2.7 in RSS. Projection only: section 5 measures it.

## 4. Tests

- Golden witnesses captured at base head 55f03a8b (review 2): walk outputs (estimates,
  scores, scales, traces, final logits) stored as exact hex in a test fixture, compared
  to the new code at block sizes 1, 7, one that does not divide n, and one above n, on: single treatment node; bounded
  nodes; full cells (held all-cause hazard of one); empty cells; multinode paths; trimmed
  weights; loss weights (`weighted`); MSM combination; declared stopping rules;
  `iterate="best"`; competing risks (J = 2, H > 1, R > 1); slot states with a per-unit
  `full`. Block size is a module constant the tests patch.
- Mutation controls: a block offset bug (block b written at b+1) and a C-order `terms` at
  J = 2 must each fail the witness.
- Laziness: after a walk, no intermediate state has `hazards`, `survival` or `incidence`
  in its `__dict__`.
- A memory pin in `tests/unit/test_survival_memory.py`: at a small n, the walk's traced
  working memory stays within a stated count of `(n, T, L, J)` arrays; module tier per
  `tests/tiers.py`.

## 5. Evidence and gates

- Targeted tests: test_survival_memory, test_hazard_full_cells, the hazard and
  longitudinal-survival unit modules; the fast suite runs in CI.
- A/B: the hazard studies' equivalence slices on base vs candidate (runner brief), expect
  byte-equal outputs; any difference is a bug, not a regeneration.
- R0 node-wise hazard re-probed (traced and RSS, warm repeats of 3) and judged against the
  line Eric picks; joins the part 2b ladder brief.
- `nox -s docs`; `python -m tests.docs_impact --worktree --body-file`.

## 6. Branch and PR

tmle `claude/x137-part2c` from `claude/x137-part2b`; merges as part of the part 2b PR if
both are ready together (natural group), otherwise right after it.
