# X139 PR B: exploration of the continuous-time longitudinal engine

Working tree `/home/user/cleverly-tmle`, branch `claude/project-thread-fq426a`, HEAD `564c2de8`
(PR A in tree). Facts, file:line references and measurements only. Scratch scripts and raw
output are in `/tmp/claude-0/x139-pr-b/` (`prof.py`, `sizes.py`, `steps.py`, `time.jsonl`,
`mem.jsonl`). Abbreviations: `L` = `src/cleverly/survival/longitudinal.py`, `T` =
`_longitudinal_targeting.py`, `N` = `_longitudinal_nuisance.py`, `M` = `_memory.py` (all in
`src/cleverly/survival/`).

Symbols: n units; V visit rows in `data` (about 2.9 n here); R segment rows (`Segments`, at most
V); c node rows; M grid size; U visit-grid size; J causes; E = J + 1 exits (J at the last node,
which has no visit exit); B bins (one per target time); P = J B targets; d design columns
(`nuisance.design`: `[A(s_k), W (p baseline), L, A(s_{k-1}), k, s_k]`, so d = p + 5 with one
time-varying covariate); K* the visit cap (nodes 0..K*).

## 0. Findings that bear on the design

1. Time and memory are both quadratic in n because M and U grow linearly with n. On the test law
   (`simulate_ct`, horizons 10 and 20), M = 1.9 to 2.0 n and U = 1.5 n (n = 500: M 963, U 728;
   1,000: 1,963 / 1,503; 2,000: 3,948 / 3,024; 4,000: 7,757 / 5,871; 100,000: 194,186 / 147,802).
   Every node-0 array of shape `(c, M)` is n x M cells.
2. At every size measured the memory peak is in `_continuation_input` (section 2.4): the
   `(cU, d)` repeat and the stacked `(cU B_live, d + 1 + B)` features it feeds. At n = 1,000,
   p = 50 that call peaks at 2,991 MB of a 3,562 MB fit peak. The walk's own dense arrays are
   about an order of magnitude smaller at these sizes.
3. Wall time at n = 2,000, p = 20 splits about 60% in `walk_node` (`_evaluate` 29%, `_direction`
   17%, the rest tilt and score) and 35% in `_continuation_input`; nuisance fits are about 0.5%.
4. On the current tree the reported n = 4,000 failure is a guard refusal on this 15 GiB box
   (budget 13.07 GiB, "memory available now"): p = 2 predicts 20.17 GiB, p = 20 35.92 GiB, p = 50
   62.17 GiB (checked: `prof.py 4000 2` raises `ContinuousSurvivalMemoryError` before any
   learner). n = 2,000, p = 50 is also refused (15.99 GiB predicted).
5. The walk's rows are independent given a handful of small global quantities (section 3); the
   one cross-row dependence inside node construction is `scheduled_visits` (an `(M,)` any over
   rows).

## 1. Data flow of one fit

`fit` (L:639) builds the container (`ContinuousLongitudinalData.from_frame`,
`_longitudinal_data.py`), then `fit_data` (L:760) calls `_Fit(self, data).run()` (L:1531).

| phase | where | what it does |
| --- | --- | --- |
| preflight | `_preflight` L:1386: `_levels`, `_causes`, `unit_folds`, `_regime_values` (per regime, per visit, `(V,)`), `_checks`, `_caps` | treatment coding, outer folds per unit `(n,)`, `values[r]`/`followed[r]` `(V,)` per regime, visit cap K*_r per regime (`N.visit_cap`) |
| grid and guard | L:1536-1569 | `grid` = sorted unique of event times <= last, visit times of kept later visits, horizons; `visit_grid` = grid positions of visit times; `longitudinal_peak_bytes(...)` then `check_longitudinal_memory` before any learner |
| nuisance | `_fit_cap(cap)` L:976, once per distinct cap (L:1570) | `N.segments` (R rows), `N.design` X `(R, d)`, treatment design TX `(V, d-1)`, then per outer fold (one fold in sample): J cause hazards, visit hazard (cap > 0), censoring hazard (`N.fit_hazard` on `X[train]` copies, `select_hazard` over the library, delayed entry), treatment (`N.fit_treatment`; `p1` `(V,)` per fold). A serial loop over folds and fits: `n_jobs` is not used here |
| continuation folds | L:1573 | `(n,)` unit folds for the continuation selection |
| per regime r (L:1582) | | |
| - cross-fit only | L:1584-1593 | for each outer fold: `_pass(..., units_mask=train, fixed=position, "fit", walk=False)` (L:1588); only the fitted continuation models of each node survive (`stitched`) |
| - bases | `_prefix` L:1097, then `_node_base` for k = 0..K* (L:1596-1597) | all nodes' dense inputs, built before any node is walked |
| - initial pass | `_pass(walk=False, bases=bases)` L:1598, `_influence` L:1599 | backward walk with no step: one evaluation per node; gives `start` `(n, P)`, `psi0`, `curve0` |
| - metric | L:1600-1604 | `covariance = (centred * w).T @ centred` `(P, P)`, `sigma`, from `curve0` (needs every node of the initial pass) |
| - targeted pass | `_pass(walk=True, sigma, covariance, cutoff / N)` L:1605-1616 | backward walk with steps |
| - influence, estimates | `_influence(targeted)` L:1617; `total` L:1618 | `psi` `(P,)`, `curve` `(n, P)`, standardized scores |
| after the regimes | `_past_cap` L:1701, `_followers_at_last` L:1681, record, `build_result` (L:1673; `longitudinal_result.py:961`) | `_past_cap` calls `_prefix` again per regime and builds `(chosen, M)` temporaries per target time |

In sample the continuation of node k is refit in the initial pass and again in the targeted pass
(`continuation == "fit"`, L:1329). Under cross-fitting the stitched per-fold models are reused by
both passes (`source`, L:1591), and the fit makes `n_folds` extra `_pass` calls per regime
(measured at n = 300, p = 20, `cross_fit=True`, default 10 folds: `_pass` 24 calls, 16.4 s total;
`_fit_continuation` 7.3 s of the 14.7 s in `_pass`).

### The node walk, `_pass` (L:1289-1372)

`bases` is built if not given (L:1306-1307: `_prefix` then `_node_base` for every k), then for
k = cap down to 0:

1. `problem = base.problem` (a `NodeProblem`, T:75).
2. If the node has a visit exit (`problem.has_visit`, k < cap):
   - no later node reached: `lam = zeros (J, c, U, B)` (L:1319).
   - otherwise `_fit_continuation(following, soft, base)` (L:1269) fits node k's continuation on
     node k+1's rows (`X` `(c', d)` at the earlier visit, observed visit time `u`, `soft`
     `(c', B, J)`), and `_continuation_input` (L:1240) evaluates it at every visit-grid time for
     every row of node k: `(J, c, U, B)`. With `continuation` a list (cross-fit stitched models)
     the same function is called without the fit.
   - `next_value` `(c, P)`: a Python dict lookup of each follower's next visit in `following`
     (L:1332-1340), filled from `following_start` (node k+1's `start`).
3. `state = NodeState(base.exits.copy(), lam)` (L:1344).
4. `targeting.walk_node(problem, state, ...)` (T:568).
5. `soft = targeting.soft_outcome(problem, record.state)` (L:1358): `(c, B, J)`, the earlier
   node's labels; `following, following_start = base, record.start`.
6. After the loop, `start[base0.units] = walk0.start` `(n, P)` (L:1364-1368).

`_PassResult` keeps `walks` (each node's `NodeWalk`: final `state`, `parts`, `start`), `bases`,
`continuation` models and `start` (L:1366-1372). After a pass the readers are `walk.parts`,
`walk.start`, `walk.steps/converged/standardized`, and `base.units`, `base.problem` (for `score_of`),
`base.visits`, `base.death_bounded`, `base.visit_bounded` (`_influence` L:1374; `run`
L:1622-1628). `walk.state` is read only inside the pass by `soft_outcome` (L:1358; grep).

### The walk, `walk_node` (T:568)

- `_evaluate(problem, state, n_jobs)` (T:510): `_blocks` (T:461) cuts the node's rows into blocks of
  `NODE_CELLS // max(P M E, P U B J)` rows (`NODE_CELLS = 2**21`, T:63), runs `node_rows`
  (`node_curves` T:230 + `node_scores` T:273; `node_rows` T:442) per block through `for_blocks`
  (`_chunked.py:80`), and commits `parts` and `start` `(c, P)` in block order. The block cuts the
  compute, not the inputs: `problem.take(lo, hi)` (T:135) and `_block_state` (T:471) are views of
  full-node arrays.
- `score = score_of(problem, parts)` (T:550) = `unit_weight @ parts / total_weight`.
- `_direction(problem, state, v, n_jobs)` (T:528): blocked `node_direction` (T:317), writing into
  `np.empty_like(state.exits)` and `np.empty_like(state.continuation)`.
- `tilt(state, exits_dir, lam_dir, step)` (T:377): `tilt_jumps` on whole node arrays
  (`_targeting.py:520`): `step * exits[None]`, `np.exp`, the tilted result.
- accept if `sqrt(trial @ metric @ trial) < length`, else `step /= 2`.

Measured at n = 500 (`steps.py`): accepted steps per node 2 to 8, rejected (halved) trials 2 to 10;
`_evaluate` is called 105 to 211 times per fit, `_direction` 38 to 79.

## 2. Arrays that scale with n, M, c, U, d

Bytes per cell use J = 2 (E = 3 at nodes with a visit exit). `f8` = float64.

### 2.1 Persistent per node (built once per regime, all nodes alive together)

| array | made at | shape, dtype | bytes | lifetime | read by |
| --- | --- | --- | --- | --- | --- |
| `base.exits` | L:1166 | `(E, c, M)` f8 | 8 E c M | the regime iteration (`bases` list, L:1597) | `NodeState(base.exits.copy())` L:1344 |
| `problem.at_risk` | L:1167 | `(c, M)` bool | c M | same | `node_scores` |
| `problem.events` | L:1169 | `(E, c, M)` bool | E c M | same | `node_scores` (cast to f8: a transient `(E, c, M)`) |
| `problem.slot_weight` | L:1214 | `(c, M)` f8 | 8 c M | same | `node_scores`, `node_direction` |
| `next_value`, `follow`, `visit_at`, `rows`, `unit_weight`, `death_bounded`, `visit_bounded`, `slot`, `segment`, `visits`, `units` | L:1157-1236 | `(c, P)` or `(c,)` | small | same | scores, designs, counts at L:1625-1628 |

Persistent per cell of (c, M): 8E + E + 1 + 8 = 36 B (E = 3), 27 B (E = 2). Summed over nodes the
cell count is sum_k c_k M, with c_k the units that followed the regime through visit k - 1 (node 0
is every unit).

### 2.2 Per node, live during that node's walk, or kept after it

| array | made at | shape | bytes | lifetime | read by |
| --- | --- | --- | --- | --- | --- |
| `state.exits` (initial copy) | L:1344 | `(E, c, M)` f8 | 8 E c M | kept as `walks[k].state` for every node until the `_PassResult` is dropped (2.4a) | walk, `soft_outcome` |
| `lam` = `state.continuation` | L:1255-1265 | `(J, c, U, B)` f8 | 8 J c U B | same | `node_curves`, `node_direction`, `soft_outcome` |
| `exits_dir` | T:528 | `(E, c, M)` | 8 E c M | one accepted-step iteration | tilt |
| `lam_dir` | T:528 | `(J, c, U, B)` | 8 J c U B | same | tilt |
| `candidate` | T:377 | `(E, c, M)` + `(J, c, U, B)` | 8(E c M + J c U B) | one trial; replaces `state` on accept | `_evaluate` |
| tilt temporaries | `_targeting.py:520-549` | `step * exits[None]` and `np.exp`: 2 `(E, c, M)` (same for `lam`) | 16 E c M | inside `tilt` | |
| `parts`, `start` per trial | T:510 | `(c, P)` | 16 c P | the accepted trial's kept in `NodeWalk` | `score_of`, `_influence` |
| block temporaries | `node_curves`, `node_scores`, `node_direction` | about 6 arrays of `NODE_CELLS` cells (guard: `F8 * 6 * block_cells` = 100 MiB), `values`/`visit_value` `(P, c_blk, M)`, `residual` `(E, c_blk, M)`, `dN` f8 cast | bounded by the block | per block | |
| `soft` | T:406 | `(c, B, J)` | 8 c B J | until the earlier node's `_fit_continuation` | continuation fit |

Peak of a walking node 0 beyond the persistent part: state + exits_dir + 2 tilt temporaries +
candidate, about 5 `(E, c, M)` f8 arrays, plus about 4 `(J, c, U, B)` arrays (`lam`, `lam_dir`,
candidate, temporaries). The guard counts 3 of each (`states = F8 * 3 * (exits + continuation)`,
M:811).

2.4a Retention not counted by the guard (facts from the code): in `run`, `initial` (L:1598) is
named through the targeted pass (L:1605), so every node's initial-pass `walks[k].state` copy
(`(E, c, M)` f8 plus `lam`) is alive then; `targeted.walks[k].state` of nodes already walked stay
until the pass result is dropped; at a second regime, the first regime's `bases`, `initial`,
`targeted` are still named while the new `bases` list is built (L:1597), because a name is
rebound only after the new value exists.

### 2.3 Transient while building (`_node_base` L:1130-1239, `_prefix` L:1097-1128), per node

`_node_base`: about 14 `(c, M)` f8 equivalents at the peak. In order: `deaths` `(J, c, M)` (L:1160)
plus the `_cumulative` result `(c, M)` and `_jumps` temporaries (concatenate, diff, mask;
L:1081-1095) for each cause; `bound_jumps(deaths[None])` (`_chunked.py:1214`: `total`, `over`);
the at-risk comparisons (bool temporaries); for a visit exit `cum`, `dV`, `factual = dV.copy()`
(L:1181), `factual[others]` for rows not following the slot (L:1186-1192), `over`, `keep`, `clip`,
two nested `np.where` (L:1198), `visit_exit(deaths, dV)`; for the weight, censoring `cum`, `dC`,
`retention` (`cumprod`), `censoring_before` (concatenate), `product`, `weight` (L:1207-1215). All
are freed on return, leaving 2.1. Measured `_node_base` peak at n = 1,000: 227 MB for one
1,000 x 1,963 f8 array of 15.7 MB (14.4 equivalents).

`_prefix` runs on every segment row of the units in the mask (R about 3 n: all visits up to the
cap, not one node): `cum` `(R, M)`, `dC` `(R, M)` (+ `_jumps` temporaries), `inside` bool, an
`np.where` `(R, M)`, `np.prod(axis=1)` to `(R,)`; output `prefix` `(V,)`. About 3.3 `(R, M)` f8
arrays at the peak (152 MB measured at n = 1,000: R = 2,957, 46.4 MB each). It runs once per pass
in a cross-fit fit and once per regime otherwise (L:1596), and again in `_past_cap` (L:1701). A
Python loop over R scalars follows (L:1123). The guard has no R x M term for it.

### 2.4 `_continuation_input` (L:1240-1267): the largest temporaries

Per fold-model group m (one group in sample; a node's rows split by outer fold under
cross-fitting), with c_m rows and S = number of live (row, time, bin) triples = c_m U B_live
(`stack`: `bins[None, :] > u[:, None]`, N:582):

| array | shape | bytes |
| --- | --- | --- |
| `X = nuisance.design(base.visits, slot)` | `(c, d)` | 8 c d |
| `Xr = np.repeat(X[rows], U, axis=0)` (L:1262) | `(c_m U, d)` | 8 c_m U d |
| `ur = np.tile(u, c_m)` | `(c_m U,)` | 8 c_m U |
| `ContinuationModel.hazards` (N:662) calls `stack`: `x[rows]`, the `column_stack` features, `onehot`, `rows`, `cols` | `(S, d)`, `(S, d + 1 + B)`, `(S, B)`, 2 x int64 `(S,)` | 8 S (2 d + 1 + 2B) + 16 S |
| the learner's `predict`: the default `Pipeline(StandardScaler, LogisticRegression)` (N:504) makes a scaled copy | `(S, d + 1 + B)` | 8 S (d + 1 + B) |
| `fraction`, `value`, `taken` per cause (N:662-) | `(S,)` | about 3 x 8 S |
| `out` in `hazards`, then `lam` `.reshape(J, c_m, U, B)` | `(J, c_m, B)` per call, `(J, c_m, U, B)` | 8 J c_m U B |
| `out = np.zeros((J, c, U, B))` (L:1255) | `(J, c, U, B)` | 8 J c U B |

At n = 4,000, p = 50 (d = 55), node 0 of the first regime (c = 4,000, U = 5,871, B = 2, S about
47 M): `Xr` 9.62 GiB; stacked features 20.30 GiB; `x[rows]` about 19.5 GiB; scaler copy 20.3 GiB;
output 0.70 GiB. At p = 2 (d = 7): `Xr` 1.2 GiB, features 3.4 GiB. At n = 100,000, p = 50: `Xr`
6,057 GiB, features 12,774 GiB, output `(J, c, U, B)` 440 GiB.

The default continuation learner is `_DefaultContinuation` (N:519): two members,
`_SoftLogistic(C=inf)` and `_SoftLogistic(C=0.1)` (L1, saga) (N:461), each
`Pipeline(StandardScaler, LogisticRegression)`, so the predicted probability is a logistic of a
linear function of the features `[x, u, e_b]`. A member can also be a constant (`constant_`,
N:499-506), a float 0.0 or 1.0 (`ContinuationModel.fit`, N:594), or, for a fold whose node had no
follower, `_ZeroContinuation` (L:1758). A user `continuation_learner` is any `fit/predict`
regressor, called on the stacked features. The J causes are evaluated in sequence in `hazards`
(`taken` carries the earlier causes' sub-hazards).

### 2.5 Fit-wide arrays (no M axis)

| array | shape | note |
| --- | --- | --- |
| `data.baseline` | `(n, p)` | `design()` gathers `baseline[unit[visits]]`, `(R, p)` copies |
| `data.covariates` | `(V, q)` | |
| `X`, `TX` (`_fit_cap`) | `(R, d)`, `(V, d - 1)` | per cap; `X[train]` copies per fold per hazard fit; `by_baseline(TX)` `(V, 2d - 1)` (V = 292k, p = 50: 0.26 GB) |
| `p1` | `(V,)` per fold | |
| `start`, `curve`, `curve0`, `centred` | `(n, P)` | per regime |
| `prefix` | `(V,)` | |
| `soft`, `next_value` | `(c, B, J)`, `(c, P)` | |
| continuation fit | `(c' B_live, d + 1 + B)` stacked, twice (`np.vstack([X, X])`, N:494), over inner folds | no M or U; c' <= followers of node k+1 |

### 2.6 Largest arrays (p = 50, J = 2, B = 2, P = 4, horizons 10 and 20), GiB

From `sizes.py`. Followers per node, n = 4,000: regime 0 (cap 6) `[4000, 1499, 720, 263, 80, 25, 5]`,
regime 1 (cap 5) `[4000, 1293, 490, 152, 41, 11]`; n = 100,000: `[100000, 37788, 17641, 6739, 2118, 571,
128, 17]` and `[100000, 32500, 12217, 3860, 1095, 268, 58, 9]`.

| quantity | n = 4,000 | n = 100,000 |
| --- | --- | --- |
| M, U | 7,757, 5,871 | 194,186, 147,802 |
| `(c, M)` f8, node 0 | 0.23 | 144.7 |
| `(c, M)` f8 summed over nodes, one regime | 0.38 | 238.7 |
| `exits` `(E, c, M)` summed over nodes, one regime | 1.14 | 716 |
| persistent base (36 B per cell), one regime | about 1.7 | about 1,070 |
| node-0 `(J, c, U, B)` | 0.70 | 440 |
| node-0 `Xr` `(cU, d)`, d = 55 | 9.62 | 6,057 |
| node-0 stacked features `(c U B, d + 1 + B)` | 20.30 | 12,774 |
| `_prefix`, one `(R, M)` f8 (R = V) | 0.68 | 422 |
| guard prediction (`longitudinal_peak_bytes`) | 62.2 | 39,110 |

At n = 4,000 the `(cU, d)` repeat and its stacked descendants are about 50 GiB of the 62 GiB
prediction; at n = 100,000 every dense `(rows x M)` and `(rows x U ...)` array is hundreds of GiB
to TiB.

Dense (rows x M): `exits`, `at_risk`, `events`, `slot_weight`, `deaths`, the `_node_base` and
`_prefix` temporaries, `state`/`candidate`/direction exits. Dense (rows x U): `lam`, `lam_dir`,
candidate `lam`, `Xr`, `ur`, the stacked features and their scaler copy. `(cU, d)` repeats: `Xr`
only (L:1262); its descendants are `(cU B_live, d + 1 + B)`.

## 3. Per-row independence and coupling

### 3.1 Row-independent (a block of rows can do them given the fitted models and the small globals)

- `_cumulative`/`_jumps` for any set of rows. `CoxHazard.cumulative_hazard` is
  `scale[:, None] * base[None, :]` (`cox.py:599-615`); `hazard_factors` (`cox.py:617`) returns the
  `(n,)` scale and the `(m,)` baseline separately; `StratifiedNelsonAalen.hazard_cells` returns
  cell index and per-cell curves. The `(c, M)` jumps are one `np.diff` along time.
- `_prefix`: every `(R, M)` operation is row-wise and reduces over M to `(R,)`; the per-unit
  running product (L:1121-1128) is a Python loop over R scalars.
- `_node_base`: deaths, `bound_jumps` (per cell, in place, per-row `bounded` flags), exits,
  at-risk, events, `follow`, `dV` and `factual`, retention, `before`, product, `floored_weight`,
  `death_bounded`, `visit_bounded`, `visit_at`.
- `_continuation_input`: row i's `(J, U, B)` depends on `X[i]`, the grid times and the fitted
  model only.
- `node_curves`, `node_scores`, `node_direction`, `tilt`, `soft_outcome`, `node_rows`: no
  cross-row term. `_evaluate` and `_direction` already run them over row blocks of the dense
  arrays.
- Replay: `node_direction(problem_block, state_block, v)` reads only the block's rows and the
  `(P,)` vector `v`; `tilt` is elementwise per row. A row's state after T accepted steps is thus a
  function of its base row and the list of `(v_t, step_t)`, the structure of the C2 engine
  (`_chunked.py:570-610`, `_Walker.state`: `accepted` list and replay).

### 3.2 Cross-row terms

| where | quantity | summary a blocked version would accumulate |
| --- | --- | --- |
| `scheduled_visits` L:282 (called L:1190) | `(M,)` bool `reach.any(axis=0) & ~(reach & ~exits).any(axis=0)`, with `reach = (factual >= 1) & at_risk` and `exits` = `exits_here` | two `(M,)` bool vectors, ORed over blocks. `dV`'s clipping (`keep`, `clip`, L:1196-1199) needs the finished vector, so a block's `dV` is formed after one sweep over all rows (or the block's `factual` recomputed) |
| `floor_cells` L:1218-1219 | two integer counts (`relevant`, `relevant & (product < floor)`) | integer sums |
| `death_bounded`, `visit_bounded` | `(c,)` bool per row | per-row; only their sums are used (L:1626-1627) |
| `score_of` T:550 | `unit_weight @ parts / total_weight` `(P,)` | the `(c, P)` `parts` array (no M axis) and the same product; the C2 engine takes "every mean over units on those arrays" for this reason (`_chunked.py` module docstring) |
| `walk_node` metric, `v`, trial length, statistic, accept/halve | functions of `score` `(P,)` and the held `(P, P)` metric | `score` only |
| `_influence` L:1374 | `np.add.at(curve, units, parts)`; `psi = weight @ start / total_weight` | `(n, P)` arrays only |
| covariance and sigma L:1600-1603 | `(centred * w).T @ centred` `(P, P)` | reads the whole initial-pass `curve0` `(n, P)`; the targeted pass starts after every node of the initial pass |
| `_fit_continuation` L:1269, `ContinuationModel.fit` N:594 | a learner fitted on all of node k+1's rows | no M or U: `(c', d)`, `u`, `soft` `(c', B, J)`; c' B (d + 1 + B) stacked |
| `next_value` L:1332-1340 | dict lookup into node k+1's `start` | `(c', P)` |
| cross-fit `stitched` | per-fold models | models only |

Between nodes, the earlier node reads `soft` `(c, B, J)`, `start` `(c, P)` and the visit mapping
`base.visits`, none with an M or U axis.

## 4. Measurements

Machine: 4 cores, 15 GiB, default BLAS threading, `n_jobs=1`. Fit: `simulate_ct(n, 1)`, horizons
(10, 20), regimes always/never, `cross_fit=False`, `CoxHazard("main")` for the three hazard
libraries, default treatment and continuation learners; p - 2 extra standard-normal baseline
covariates per unit added as in `test_the_memory_guard_bounds_the_measured_peak`
(`tests/unit/test_continuous_longitudinal.py:968`). Wall time from a run without `tracemalloc`;
peaks from a separate run with it. Phase times are inclusive and nest (`_pass` contains
`walk_node`, `_continuation_input`, `_fit_continuation`, `soft_outcome`; `walk_node` contains
`_evaluate`, `_direction`).

### 4.1 Time (seconds)

| n | p | M | U | caps | total | `_fit_cap` | `_prefix` (4 calls) | `_node_base` | `_pass` (4 calls) | `walk_node` | `_evaluate` | `_direction` | `_continuation_input` | `_fit_continuation` | `soft_outcome` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 500 | 20 | 963 | 728 | 4, 3 | 11.9 | 0.78 | 0.10 | 0.13 | 10.9 | 6.0 | 3.3 | 1.9 | 3.4 | 1.3 | 0.20 |
| 1,000 | 20 | 1,963 | 1,503 | 4, 4 | 48.1 | 0.36 | 0.44 | 0.54 | 46.7 | 27.7 | 15.2 | 8.2 | 16.4 | 1.5 | 0.97 |
| 2,000 | 20 | 3,948 | 3,024 | 5, 4 | 248.7 | 1.14 | 1.64 | 2.45 | 243.4 | 150.4 | 71.4 | 40.7 | 85.7 | 1.6 | 5.2 |
| 500 | 50 | 963 | 728 | 4, 3 | 12.7 | 1.38 | 0.10 | 0.13 | 11.1 | 4.7 | 2.7 | 1.4 | 4.7 | 1.5 | 0.22 |
| 1,000 | 50 | 1,963 | 1,503 | 4, 4 | 62.5 | 1.07 | 0.40 | 0.47 | 60.5 | 26.9 | 14.2 | 8.2 | 31.3 | 1.4 | 0.89 |

n = 2,000, p = 50: refused by the guard (15.99 GiB predicted against 13.06 GiB). n = 4,000: not
run (guard refusal; at the measured exponent the p = 20 fit would take about 20 to 25 minutes,
past the 5 minute limit set for these runs). Time exponent: 2.0 from n = 500 to 1,000, 2.4 from
1,000 to 2,000 (p = 20). Default cross-fit (10 folds), n = 300, p = 20: 16.4 s total, 24 `_pass`
calls, `_fit_continuation` 7.3 s, `_continuation_input` 4.5 s, `walk_node` 2.1 s.

`_node_base` is cheap because each cell is a product and a difference. The costs that grow as
n x M are the walk's `_evaluate` + `_direction` + tilt (about 60%) and the continuation evaluation
(about 35%; its share grows with p: 50% at n = 1,000, p = 50).

### 4.2 Peak memory (`tracemalloc`, MB) against the guard

| n | p | total peak | guard prediction | prediction / peak | largest phase peak (relative to its start) |
| --- | --- | --- | --- | --- | --- |
| 300 | 20 | 186 | 202 | 1.08 | `_continuation_input` 136 |
| 500 | 20 | 515 | 565 | 1.10 | `_continuation_input` 376 |
| 1,000 | 20 | 2,135 | 2,335 | 1.09 | `_continuation_input` 1,563 |
| 300 | 50 | 310 | 353 | 1.14 | `_continuation_input` 259 |
| 500 | 50 | 858 | 982 | 1.14 | `_continuation_input` 719 |
| 1,000 | 50 | 3,562 | 4,056 | 1.14 | `_continuation_input` 2,991 |
| 300 | 20, cross-fit | 191 | 202 | 1.06 | `_continuation_input` 123 |

Other phase peaks at n = 1,000, p = 50 (relative to phase start): `walk_node` 317, `_node_base` 227,
`_prefix` 152, `_direction` 135, `soft_outcome` 125, `_evaluate` 36, `_fit_cap` 11. A `maxrss` run at
n = 2,000, p = 20 (no `tracemalloc`): 8.80 GB against 9.45 GB predicted. The peak grows about x4.1
per doubling of n (515 to 2,135).

### 4.3 What the guard counts (`longitudinal_peak_bytes`, M:747; test at
`tests/unit/test_continuous_longitudinal.py:968` bounds it within 1.5x at n = 300, p = 2 and 50)

`node_rows` is the count of units that have visit k, not only followers.

- `base(rows)` summed over all nodes: `F8 (E + 2 + J + 2) c M + (E + 1) c M + F8 c (2P + d)`.
- `states = F8 * 3 * (E c M + J c U B)` for the largest node only (M:811).
- `max(working, stacked)`: `working = F8 * 6 * block_cells`;
  `stacked = F8 c U ((1 + 2B) d + 2B (B + 2)) + F8 J c U B`, largest node.
- `unit_rows = F8 * 4 * units * P`.

Breakdown at n = 4,000, p = 50: bases 6.37 GiB, states 4.18, stacked 51.62, working 0.09, total
62.17 GiB; at p = 2 stacked 9.62, total 20.17. At n = 100,000, p = 50: bases 4,001, states 2,624,
stacked 32,486; total 39,110 GiB. The base term counts about twice the follower rows at node 1
(2,978 against 1,499 at n = 4,000), which makes it an upper bound there. Not counted (see 2.4a and
2.3): the retained `initial` pass states and earlier nodes' final states, the previous regime's
objects while the next regime builds, `_prefix`'s `(R, M)` temporaries, and each cross-fit pass's own
bases. At the measured sizes the continuation temporaries dominate these, so the bound holds with a
ratio of 1.06 to 1.14.

### 4.4 Commands

```
cd /home/user/cleverly-tmle
.venv/bin/python /tmp/claude-0/x139-pr-b/prof.py N P [--mem] [--crossfit]   # phase time and peaks
.venv/bin/python /tmp/claude-0/x139-pr-b/sizes.py N P                        # M, U, followers, guard
.venv/bin/python /tmp/claude-0/x139-pr-b/steps.py N                          # steps and halvings per node
```

## 5. Blockable exactly, by step

| step | row-independent given | cross-row summary needed | note |
| --- | --- | --- | --- |
| `_prefix` | fitted censoring models, `p1` | none | reduction over M per row; per-unit scan over R scalars |
| node inputs (`_node_base`) | models | `(M,)` any-vectors for scheduled visits; two integer counters | two sweeps for the visit exit |
| continuation evaluation | `X[i]`, `u`, fitted model | none | default members are `StandardScaler` + logistic regression, linear in `[x, u, e_b]`; a user learner is not known to be |
| continuation fit | all rows of node k+1 | the whole `(c', B_live, d + 1 + B)` design | sklearn fit; no M or U axis |
| `node_curves`/`scores`/`direction`/`tilt`/`soft_outcome` | row inputs and `v` | `(c, P)` `parts`, `start`; `(c, B, J)` `soft` | already computed per block over dense arrays |
| walk accept/reject | the `(P,)` `score` | `unit_weight @ parts` | any row's state is replayable from `(v_t, step_t)` |
| `_influence`, covariance | `(n, P)` | `(P, P)` | no M axis |
