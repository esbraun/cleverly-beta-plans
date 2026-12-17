# X142 9z plan: the dose-response curve and the continuous-dose MSM at 100k rows (X158-F9)

Rev 4.6, 2026-12-17. Fix-table entry 9z, finding
[X158-F9](../../external-review/library-audit-2026-12-06/findings/X158-F9.md), evidence
`audit-evidence-X158.md`, re-baseline `9z-pilot/README.md` (cleverly-tmle main 7deec9b9, after
part 2's table fill and part 3's guard). Rev 4 answers the reviews of revs 1 to 3: the MSM's targeting
becomes a row-tiled node pass (Part B), the curve's budget covers the density table (Part C), the
17-bin ladder gets its own cells, and the plan carries the 100k x 17-bin re-baseline and peak
sites. That re-baseline shows the density's hazard table is the curve's peak at R0 (cause 6), so
how the peak lines count the table and the node predictions is a decision for Eric (section 3).

## 1. What is wrong, on today's main

The finding closes when "the curve and the MSM fit at R0 at the default settings, or the default
refuses only what truly would not fit; overhead and peak are under the section 4 lines at 17
bins; R1 is confirmed". The section 4 lines are: overhead at most max(2 min, 0.5 x learner time),
peak at most 3 GB and 8 designs above the data, growth exponent at most 1.3. At R0 (100k x 100,
356 design columns) one design is 284.8 MB, so 8 designs is 2.28 GB.

Re-baseline at R0, 17 bins, main 7deec9b9 (`9z-pilot/README.md`, harness RSS, L0, one thread):

| route | wall s | peak above the prepared data | designs |
| --- | ---: | ---: | ---: |
| MSM (`dose_routes.py:msm`) | 260 | 7.92 GB | 27.8 |
| curve (`dose_routes.py:curve_direct`) | 1,155 (learner 17) | 6.39 GB | 22.4 |

Peak sites (`9z-pilot/peak2.py`, a sampler that snapshots traced memory at each new maximum):
the curve's peak at R0 is the density's hazard table, 5.9 GB, 10.8 s into the fit (cause 6). At
30k the curve's largest site during prediction is the stacked chunk (538 MB plus 434 MB of
blocks), and the MSM's traced peak (2.2 GB) comes after the predictions, in targeting. The curve at
R0 has 1,824 nodes (1,216 and 608 in its two rules), so its held node predictions are 1.46 GB, 5.1
designs.

The re-baseline names these causes:

1. **Node predictions re-gather the covariates once per node.** The curve and the MSM predict
   the outcome regression at every quadrature node. `cross_fit_companion.predict_all`
   (`_nuisance.py:1523`) asks each node's `RowDesign` for the fold's held-out rows, and each
   call gathers the same covariates again (`RowDesign._gather`, `causal_data.py:377`): 37,460
   gathers for the curve at 10k (83 of 132 s), 10,090 for the MSM (16.6 of 34 s). The curve then
   `np.vstack`s the gathered blocks (27 s). The MSM predicts each node in its own learner call
   (5.7 s of per-call cost), because only the curve's nodes take the stacked path.
2. **The stacked chunk is fixed in rows and held twice.** `_STACKED_ROWS = 200,000` rows per
   stacked call is 570 MB at 356 columns, and `np.vstack` holds it beside its list of blocks.
3. **The MSM holds about `13 + 4p` doubles at every row and node.** At 17 bins `msm_rule` gives
   `K` = 168 coarse + 336 fine = 504 nodes, so one `(n, K)` array at 100k is 403 MB (1.4
   designs), and `continuous_msm_memory`'s count for `MSM.linear` (`p = 2`), 21 per cell, is
   8.5 GB, which matches the measured 7.9 GB. The count, item by item against the code:
   - `p` each: the design `(n, K, p)` (`MSMSet.evaluate`, `msm.py:1319-1337`, built from a list
     of `K` node designs and held beside it while stacking); the clever grid `h phi`
     (`continuous_clever_design`, `msm.py:1466`, read at `targeting.py:449`); the scoring grid
     `h phi / g`, one `(n, p)` per node (`targeting.py:487-497`); the projection's and the
     influence curve's `phi h` (`msm.py:1817`, `influence.py:5096`, not alive at once);
   - 1 each: the projection weights, the clever weights, the fine weights (on the fine nodes),
     the grid density `g(a_k | W)` (`targeting.py:451`), the initial node predictions (`K`
     vectors in `InitialFit.arms`), their scaled copy, the targeted node predictions, their
     `column_stack` (`influence.py:4951`, `tmle.py:5011`), the fitted means, and their
     residual; plus the `isfinite` and `< 0` temporaries of `MSMSet.__post_init__`
     (`msm.py:1201-1217`). That names 12 of the 13; a traced pilot before B5 fixes the split.
   - With strata, `10 (S - 1) p` more: the stratified scoring and fitting covariates
     (`stratify`, `fluctuation/submodel.py:1875-1927`) and their stacked copies; fold-wise,
     `4 p` more: each fold's copy of the fitting covariate.
   For `MSM.linear` without modifiers and without a weight function, every row of the design and
   the weights is the same, so `2 + p` of these are row-constant. Storing only those once (rev 1's
   Part B) leaves about 17 per cell, 24 designs. The `(n, K)` node arrays themselves are the
   rest: the fix has to hold the node predictions once and form everything else a row tile at a
   time, as the curve's `_node_pass` already does (`dose_response.py:219`).

6. **The density's hazard table at R0.** With `density_bins=17` the grid has 40 bins (39
   hazards), each row gives 20.8 records on average, and each record carries the 356 design
   columns and 39 indicators: 5.9 GB per fold, 20.7 designs, fitted one fold at a time. Part 2's
   reviewed plan (`plan-part2.md` section 3) found no result-preserving change that shrinks the
   table a general learner reads (float32 changes the fit; feeding records in chunks needs an
   out-of-core learner, and nuisance learners are the user's). It is the method's cost, counted
   by `density_fit_memory` and guarded. It bounds both routes' peak at R0 from below, so the 8-
   design line cannot hold there for the whole fit. At moderate width the order flips: at 100k x
   20 (72 design columns) the table is about 2,300 doubles per row and the MSM's arrays at 17
   bins about 10,600, so the MSM's arrays are the peak by a factor of 4.6, and Part B is what
   moves it.

Two refusals are separate from those causes:

4. **The curve's default node budget is a fixed 4 GiB.** With `max_memory_bytes=None`,
   `DoseResponseTMLE._preflight_memory` (`dose_response.py:1775`) refuses a request whose
   prediction passes `NODE_MEMORY_BUDGET`, whatever the machine has. Every other guard reads the
   available memory. The preflight also counts only `node_memory`: the density's table check
   (`learners/density.py:251`) reads `available_memory()` on its own, so a declared
   `max_memory_bytes` does not bound the table (X136's note on 9z).
5. **The study route refuses `runtime.max_memory_bytes`.** `DOSE_RESPONSE_GAP_FIELDS`
   (`methods.py:3025`) lists it under X95 part (e). X95 is an on-demand row with no thread. The
   curve's estimator already takes the keyword, so this slice is routing plus the budget's
   scope (Part C), and the row rule ("fix within the row") puts it here. X95 keeps the rest of
   part (e).

At default bins the same table is the default's refusal: at 100k x 100 its 167-bin table needs
16 GB per fold, and the density's own check refuses it with a bin count that fits. That refusal
is true, so the finding's "refuses only what truly would not fit" holds for it.

## 2. The change

### Part A: one gather per fold, filled in place (both routes)

- **`predict_all`, stacked path.** Group a fold's node designs by their covariate source: a
  `RowDesign` with the same `covariates` object. The level column is written per design, so it
  does not split a group (the observed design with its array level joins the node designs).
  Any design that is not a `RowDesign` keeps the current path. For each group:
  - gather the fold's held-out covariates once, `base = covariates[rows]` (row-chunked as
    `_gather` does, C order);
  - allocate the stacked chunk once and fill it in place: per design, the treatment columns from
    its own treatment block, the covariate columns copied from `base` (a contiguous copy, no
    fancy indexing), and the level column;
  - predict the chunk, scatter the predictions as today.
  A new `RowDesign.fill_rows(out, base, rows)` writes each design's rows, and `rows()` uses the
  same code, so the two cannot drift.
- **Chunk size in bytes.** `_STACKED_ROWS` becomes `_STACKED_BYTES = 64 MiB`. A chunk holds
  `max(1, cap // (8 width size))` whole designs of a fold of `size` held-out rows. When one
  design's block alone is above the cap (an in-sample fit at 100k x 356 is 285 MB), its rows are
  split across calls of at most the cap, as `predict_block` splits rows today. No call is above
  the cap, and `node_memory` counts the cap.
- **The MSM's nodes take the stacked path** and return per-fold `(n_f, K)` matrices
  (`NodePredictions`), as the curve's do. Today they are predicted one call per design and
  scattered into `K` vectors.
- **`node_memory`** replaces the 200,000-row chunk term by the cap, drops the list copy, and
  adds the gathered base `8 r_test p` once per fold job.

Each row's design bytes are the same, and the learner sees the same rows, so the predictions
are the same. Only the grouping of rows into calls changes, as it already does with `n`. At one
BLAS thread each row's prediction is expected to be the same bytes; the contract in
`cleverly.learners._threads` already says a multi-threaded library can differ in the last digit.
A BLAS kernel can treat a chunk's remainder rows differently, so a row's position inside a chunk
could change its last bit: exact equality is checked, and if a last bit differs, relative 1e-12
(absolute floor 1e-14) governs and the PR says so.

### Part B: the continuous MSM targeted a row tile at a time

The continuous MSM gets the curve's structure: the node predictions are held once, per fold, and
every per-node quantity is formed a row tile at a time and reduced.

- **B1. One layout rule.** `msm_layout(msm) -> (design_by_row, weights_by_row)` is a static
  rule read from the declaration, before any data: the design is row-constant when
  `type(msm.design) is _LinearDesign` and it has no modifiers; the weights are row-constant
  when `msm.weights is None`. A callable weight can read `V` even with a row-constant design, so
  the two are decided apart. `MSMSet.evaluate` and `continuous_msm_term` (the point guard's
  preflight, `tmle.py:5519`) both call it, so the guard and the stored arrays cannot disagree.
  There is no row-equality check on the data (no signed-zero question).
- **B2. Compact storage, not broadcast views.** `MSMSet` stores a row-constant design as its
  `(K, p)` block and row-constant weights (projection, clever, fine) as `(K,)` rows; other
  cases keep `(n, K, p)` and `(n, K)`. It reads them through methods: `design_tile(rows)`,
  `weights_tile(rows)` and the block itself where a reduction can contract it. Compact arrays
  pickle at their own size for `n_jobs > 1` workers and `result.save()`, and load back the
  same, so a retarget after `loads()` sees the same layout. `__post_init__`'s checks run on the
  stored arrays, so they allocate nothing at `(n, K, p)` in the row-constant case, and per tile
  in the other. `MSMSet` stores `n` itself: `n` and `n_arms` read `design.shape` today
  (`msm.py:1359-1365`), which a `(K, p)` block would answer wrongly. `check_stratified_msm_design`
  (`_strata.py:504-510`), which evaluates and then subsets per stratum before the fit, reads the
  compact arrays through `subset`.
- **B3. Lazy node arms.** For this group the outcome's arms and the submodel's arms stop being
  `K` full-length vectors:
  - `nuisance.outcome` is an `InitialFit` whose `arms` is a `NodeArms` (a read-only
    `Mapping[float, FloatArray]` keyed by the same arm codes) over the per-fold initial
    `NodePredictions` and a list of pending operations. The operations are named, never
    opaque functions: `shrink(alpha)`, `stepped` (a logistic or linear step along the fitting
    form's covariate source and an `epsilon`), `restrict(rows)` (rows of the data, mapped to
    positions when a tile is read) and `stitch`. Each appends in O(1) and holds no array.
    `NodeArms` is persistent: an operation returns a new object that shares the earlier prefix,
    so a rejected one-step candidate or a best iterate keeps exactly the steps it was formed by.
  - The submodel's grid covariates are a `NodeCovariates` mapping of the same kind: `h phi` per
    node from the layout (the `(K, p)` block times the `(K,)` weight row, or a by-row tile), and
    the scoring `h phi / g` from the density at the nodes, per tile. It supports `restrict`,
    `stitch` and `stratify` (the zero blocks of `fluctuation/submodel.py:1875-1927`) as pending
    operations too.
  - Reads: `tile(rows)` returns the `(len(rows), K)` values of a row tile, formed by applying
    the pending operations in order to the stored values of those rows. `materialize()` runs one
    tile pass after the solve and stores the targeted values once, per fold, as a
    `NodePredictions`; every later reader reads that copy. Indexing one arm (`arms[level]`) or
    iterating `.values()` raises `TypeError` naming the reader, so a reader this plan missed
    fails loudly in the tests instead of building the `(n, K)` matrix silently. The
    `check_arms` and `check_matching_arms` checks read the mapping's declared shape and keys.
  - The sites that iterate arms today, and how each dispatches on a `NodeArms` or
    `NodeCovariates`:
    - `InitialFit.map_arms` (`iterative.py:213-228`): `shrunk(alpha)` appends `shrink`; any other
      function on a lazy mapping raises `TypeError`. Every logistic solver reaches `shrunk` before
      its first step (`iterative.py:692`, `697`, `844`, `846`, `1183`, `1185`; `one_step.py:132`,
      `244`) and after each step (`iterative.py:1385`).
    - `_slice_fit` (`tmle.py:10586-10588`) and `_slice` (`targeting.py:988-990`) call
      `map_arms(lambda values: values[index])` today; they call `restrict(index)` instead, so a
      tile is never indexed with full-length row numbers.
    - `check_arms` (`submodel.py:172-191`, from `InitialFit.__post_init__` and `Submodel`) and
      `check_matching_arms` take the declared keys and row count from the mapping.
    - `restrict`, `stitch`, `stratify` (`submodel.py:1670-1745`, `1875-1927`) dispatch to the
      lazy operations.
    - The two step functions (`iterative.py:1381-1386`, logistic; `1519-1521`, linear) call
      `stepped` instead of looping over the arms.
    - The linear escape warning (`iterative.py:1528`): `materialize()` takes the solve's method
      and, under `"linear"`, scans the targeted values (not carried fits) tile by tile and warns
      once per solve, as today (once per fold under fold-wise targeting).
    - `materialize()` returns a new object and never writes into the initial
      `NodePredictions`, so a retarget (`_retarget_detailed` solves again from
      `nuisance.outcome`) and a re-truncation (which rebuilds the `NodeCovariates`) start from
      the untouched initial values.
    No branch reads the arms for its step, score or classification (`iterative.py:700-735`,
    `870-900`, `1200-1240`, `one_step.py:144-165`, `_classify` at `iterative.py:1312`;
    `_rule_state` reads arms only for the `"mean"` group, `iterative.py:780-785`). The best
    iterate is a prefix of the recorded steps, and one-step targeting records only accepted
    candidates, so the pending list is the path the fit took.
  - The zero-density refusals (`targeting.py:454-472`) run as a tile pass over `g` at the nodes
    before the solve, as today, and hold nothing. The tile reads `g` on a row subset through
    `ConditionalDensity._density_on` (`density.py:1176`); `MixedDensity` (`density.py:1298-1390`)
    gains the same method, or a test pins that a continuous MSM with `dose_atoms` is refused,
    whichever the code shows is reached.
- **B4. Every reader of the arrays or the arms, and its replacement.**

  | site | today | replacement |
  | --- | --- | --- |
  | `MSMSet.gram` (`msm.py:1391`, rank check) | einsum over `(n, K, p)` | per tile, or `sum_k w_k phi_k phi_k'` on the block |
  | `weighted_design` (`msm.py:1424`) | `(n, K, p)` product | not built for the continuous MSM; the arm MSM keeps it |
  | `coarse_design`, `fine_design`, `arm_column` | slices of the full array | tile reads |
  | `fitted` (`msm.py:1460`) | `(n, K)` einsum | per tile, inside the projection and influence passes |
  | `continuous_clever_design` (`msm.py:1466`) | `(n, K, p)` grid | the observed numerator stays `(n, p)`; the grid is `NodeCovariates` |
  | `subset` (`msm.py:1491`) | fancy-indexes every array | indexes the by-row arrays only |
  | `build_submodel`, continuous branch (`targeting.py:434-497`) | grid density, clever grid and `K` scoring covariates | the observed fitting form, plus `NodeCovariates` for the grid |
  | `solve_projection`, `_projection_state` (`msm.py:1720-1900`) | `(n, K, p)` einsums | Gram, moment, score and Jacobian accumulated over tiles of the targeted copy |
  | `msm_coefficients`, `_raw_predictions` (`influence.py:4947-5100`) | `phi h`, `column_stack` of the arms | the plug-in per tile into the `(n, p)` influence |
  | quadrature shift (`tmle.py:4990-5040`, `quadrature_shift` at `msm.py:1538`) | `column_stack` of the targeted arms | the coarse and fine projections from tile passes |
  | `_coefficients_on_constant_cells` via `_modifier_cells` (`tmle.py:10101`, `10146-10185`, `10835-10905`) | reshapes `msm.design` to `(n, K p)`, joins the weights, calls `subset` | the cells read the layout: one cell for a row-constant design and weights, by-row tiles otherwise |
  | exponentiated view (`estimators/base.py:1637`) | `_is_intercept(msm.design[:, :, column])` | the block's column, or a tile scan for a by-row design |
  | `sensitivity/omitted_variable.py:2743, 2894-2975, 4445-4446` | read `msm.design`, `msm.weights`, `submodel.arms[level]` | none reached: `omitted_variable.py:559-565` refuses a continuous MSM; a test pins that refusal |
  | per-stratum estimates (`_stratum_estimates`, `tmle.py:10216-10234`, called for every group under strata at `tmle.py:8812-8816`) | builds each stratum's conditional submodel from `unscale_block(values[:, block], probability)` over every grid arm, then `_estimates_for(index=stratum rows)` slices the targeted fit and the submodel (`tmle.py:9947-9950`) | `msm_coefficients` reads only the submodel's observed block (`influence.py:5074-5098`), so the conditional submodel's grid arms become a pending `block(columns, scale)` operation on `NodeCovariates` that is never formed; the stratum's targeted values are a pending `restrict` read tile by tile, inside the tile set B5 counts |
  | `validation/_simulated_confounding_fixed.py:315-330, 365` | compares `fine_weights`, copies the design, `replace(state)` | compares and copies the compact arrays |
  | `nuisance.outcome.shrunk(alpha)` to read `.observed` (`tmle.py:9938-9946`) | shrinks every arm | a pending `shrink`; only `.observed` is computed |
  | fold-wise targeting (`tmle.py:9365-9380`, `9700-9720`) | `_slice_fit`, `restrict`, then reassembles full arms | pending `restrict` and `stitch` |
  | fold evaluation (`tmle.py:9947-9960`) | `_slice_fit(targeted, index)`, `restrict(submodel, index)` | the same pending operations |
  | strata (`tmle.py:8755-8768`, `9300-9345`; `submodel.py:1670`, `1690`, `1875-1927`) | `S + 1` submodels, `stratify` stacks `K` blocks of `S p` columns | `NodeCovariates.stratify`, formed per tile |
  | missingness tilt (`sensitivity/_tilt_targeting.py:515-528`, through `missingness.py:1155`) | reads every targeted level | a test pins that it refuses a continuous MSM, or it reads tiles if it reaches one |

  Not sites: the `allclose` refusal at `msm.py:2144` (`working_model_means` refuses a continuous
  MSM at `msm.py:2137`); `_fold_evaluated_strata` (`tmle.py:10340`) and `_stratum_natural_course`
  (`tmle.py:10430`), because an MSM refuses fold evaluation
  (`tests/unit/test_fold_evaluated_strata_refusals.py:150`); bootstrap replicates and repeats,
  which refit through the same fit path (`msm.py:1640-1645`) and so reach only the listed sites;
  the simultaneous band, which reads influence curves only; and the placebo reference
  (`validation/refute.py:1888`, `_msm_reference`), which returns before the arms when
  `dose_values` is set. A test pins each refusal.
- **B5. The count.** `continuous_msm_memory(n, K, p, strata, fold, layout)` is rewritten from
  the itemization in cause 3, checked by a traced pilot before the rewrite:
  - held: the per-fold initial predictions (1 per cell) and the targeted copy (1);
  - only where `msm_layout` says so: the by-row design (`p`) and weights (up to 3);
  - strata: today's `10 (S - 1) p` is the stacked scoring and fitting covariates and their
    stratified copies; with `NodeCovariates` they are formed per tile, so the term moves into
    the tile's working set; fold-wise: today's `4 p` is the fold copies of the fitting covariate,
    which become pending `restrict`s, and the same;
  - above them, one tile's working set, counted as the curve's `node_memory` counts its tile
    (`TILE_BYTES`, `dose_response.py:105`), times the arrays a tile holds at once (`q`, `g`, the
    covariates, the targeted values; the pilot fixes the number).
  At R0 with 17 bins and `MSM.linear`: 2 x 403 MB held, plus a 64 MiB tile set, the outcome
  stage's training copies (`2 n 8 (w + 1)`, 573 MB) and the kept density (96 MB): about 1.5 to
  1.7 GB in all, 0.7 to 0.9 GB above the node allowance (section 3). The curve's post-density
  prediction with the cap is about 2.4 to 2.5 GB (`node_memory`, margin 1.25), 1.0 GB above its
  1.46 GB node allowance. If the measured post-density peak less the allowance exceeds the line,
  the results PR reports it as a miss and the plan returns to review; no line is moved.

**What moves.** Each targeted node value is computed by the same operations in the same order on
the same stored value as today; whether the per-row `x @ epsilon` product gives the same bytes at
every tile height (BLAS kernels can differ by the number of rows) is checked, not assumed. The
reductions over rows (the Gram, the moment, the Newton score, the influence plug-in and the
quadrature shift's projections) are summed a tile at a time, so their last digits can move. No
estimand, rule, seed or threshold changes.
- Fixtures: a test compares estimates, standard errors and the influence curve against a frozen
  copy of the current path at relative 1e-12 with an absolute floor of 1e-14 (for coefficients
  near zero), on the MSM unit fixtures (identity and logit links, strata, fold-wise, a modifier
  design, a weight function, in-sample and cross-fitted, the iterative, one-step and bounded
  solvers), at n = 20,000 so that sums cross numpy's pairwise block. Node values are compared
  for byte identity; if they differ in the last bit at some tile height, the 1e-12 comparison
  governs and the PR says so.
- Registered evidence: no study is regenerated (`docs/development/testing-strategy.md`: a
  rounding-level change does not regenerate). The check is base against head in one environment,
  as `tests/canonical/python_phase_identity.py` does, with the tolerance declared here before the
  run: relative 1e-10, absolute 1e-13. The script `rows/X142/9z-measurements/msm_tile_identity.py`
  fits every continuous-dose cell of the stratified incremental MSM study
  (`tests/studies/stratified_incremental_msm_properties.py`) on its declared seeds, at one BLAS
  thread, once on main (7deec9b9 or the PR's base) and once on the PR head, and compares every
  coefficient, standard error and influence-curve norm:
  `python rows/X142/9z-measurements/msm_tile_identity.py --base <base worktree>/src --head <head worktree>/src --out rows/X142/9z-measurements/identity.json`.
  The PR body records the largest difference. A miss stops the PR and returns to review.
- Implementation-review rulings (revs 4.2 and 4.3, 2026-12-17):
  - The first identity run missed only on the identity-link `quadrature_shift` record (the
    largest coarse-against-doubled-rule coefficient change over its standard error): its base
    values are themselves rounding noise (1e-11 to 7e-10), so a relative tolerance means nothing
    there. That column is read at an absolute 1e-8 standard errors, seven orders below the
    study's own 0.05 reading; every other column keeps relative 1e-10, absolute 1e-13.
  - The "frozen copy" fixture comparison runs in the same script, base worktree against head:
    the unit fixtures above at n = 20,000 (plus the bounded-step solver; the three-stratum fixture at
    10,000, since main's guard predicts 13.8 GiB for it at 20,000, above the cloud machine;
    main raises on the weight-function fixture (its observed weights were masked in place on a
    read-only array, a defect Part B fixes), so that one fixture is recorded as a base raise and
    checked only by the many-tiles test; any other raise on either side is a miss), compared at relative
    1e-12 with an absolute floor of 1e-14 on every coefficient, variance and influence-curve
    norm. The frozen copy is the head run as one tile, so its reductions keep the eager order;
    the head at its default 64 MiB tile meets the fixtures at the study tolerance instead. (Rev
    4.3, an implementation-review ruling after the first fixture run: 12 values missed 1e-12, the
    intercept's estimate and influence norm on 6 fixtures, by up to 7e-12 relative and 9e-14
    absolute beside a 0.42 slope, from sums reordered by the tiles; with the head at one tile
    (asserted to hold every row) all 96 fixture values matched main bit for bit.) The unit test `tests/unit/test_msm_node_tiles.py` compares many tiles with one tile
    within the head (influence curves at 1e-12 of their scale, since their entries can cancel
    to zero).
  - Arm-coded MSMs keep their `(n, K, p)` layout (B2 covers the continuous dose only).
  - The count is `8 n K (2 + p_row + 3 w_row)`, plus 9 bytes per value of the largest stratum's
    and the largest fold's (fold-wise targeting) by-row arrays (a subset and its finiteness
    mask), plus one tile. `MSM_FACTOR` (1.7) leaves the point guard: the term exceeds the
    held arrays' traced growth by at most 7% (a weight function's fine weights) and adds one
    64 MiB tile.
- Tests that pin bytes of a continuous MSM fit move to the same fixture tolerance, each named in
  the PR body (shared-test edits); the implementation review checks that none loosens anything
  else.

### Part C: the curve's budget covers the fit, and the study route passes it

- The curve's memory check moves out of `_quadrature` (`dose_response.py:1653`, before any
  fold exists) to just after `_fit_prepared` draws the folds (`dose_response.py:1665`), and
  compares `node_memory` plus `density_fit_memory` (`density.py:1765`, the composition the point
  guard uses since part 3, with the draws and the screened treatment learner obtained as
  `_mechanism_memory` obtains them, `tmle.py:5596-5625`) against `max_memory_bytes`, or against
  `available_memory()` when it is `None` (`tmle.py:5667` and the longitudinal guards read it the
  same way). Where the platform reports none, nothing is checked. The density's own table check
  stays as it is for direct density fits. `NODE_MEMORY_BUDGET` and the untiled `old` count are
  removed.
- `("runtime", "max_memory_bytes")` leaves `DOSE_RESPONSE_GAP_FIELDS` and joins
  `DOSE_RESPONSE_FIELDS` (`methods.py:3002`); the study route passes it to
  `DoseResponseTMLE(max_memory_bytes=...)`. The X95 roadmap entry loses that field from part (e).
- The refusal message names which term is over (nodes or density table) and the memory it
  compared against, and keeps its ways out.

### Part D (rev 4.4): the counts the recalibration grid found short

The recalibration grid on merged main 62208b6f (`9z-ladder/recalibration.json`,
`9z-ladder/recalibrate.py`) read three kinds of cell above, or far below, their predictions.
Every other cell read 0.53 to 0.96.

**D1. The MSM's by-row arrays sit beside the hazard table.** Two cells at n = 20,000 with
default bins:

| layout | traced peak | prediction | ratio |
| --- | ---: | ---: | ---: |
| `MSM.linear` with a modifier | 1,255 MB | 939 MB | 1.34 |
| with a weight function | 1,076 MB | 889 MB | 1.21 |

The peak-site probe (`scratchpad` `wfpeak.py`, under tracemalloc, 140 s against the grid's
111 s) puts the weight-function cell's peak 8.8 s in, inside the density's fold loop. The
hazard table is 626 MB there. Beside it sit the `MSMSet`'s by-row arrays, 358 MB: the clever
weights `(n, K)` (`msm.py:1408`), their massed copy (`msm.py:1424`) and the fine weights
(`msm.py:1433`). The modifier cell holds a 538 MB `(n, K, 4)` design (`msm.py:1399`) there.

`TMLE._fit_nuisances` evaluates the `MSMSet` (`tmle.py:7784`) before `fit_nuisances` fits
the mechanism. The guard's mechanism phase, `MARGIN * mechanism + (R - 1) msm_one`
(`_memory.py:8-9`), states that "the phase holds no array of the current draw's MSM". That
has never been true. Before Part B every layout held its arrays at that point. Since Part B
only by-row layouts do, so the miss now shows only on them.

The fix brings the code in line with the count, and lowers the peak instead of raising the
prediction:

- `fit_nuisances` takes `msm` as an `MSMSet` or a zero-argument callable that returns one.
  It reads the MSM only from the outcome stage on (`_nuisance.py:3412-3565`; stored at
  `3630`). A callable is resolved once, just before the `if not fit_outcome` branch
  (`3371`), after every mechanism has returned, so that every path stores an `MSMSet`.
- `TMLE._fit_nuisances` passes `partial(MSMSet.evaluate, self.msm, data, density_bins=...,
  rule=rule)` on a continuous dose. It reads `estimates.msm` afterwards wherever it read the
  local: `check_density_breaks` (`tmle.py:7883-7884`) and the `replace(..., msm=...)` at
  `7891`. The discrete branch of the same method keeps passing the evaluated set, and no
  other caller passes `msm` (`_inner_rule_nuisances` and the curve pass none). The comment
  at `tmle.py:7883` and the docstring at `msm.py:1666` are corrected.
- The refusals stay before any learner. A new `MSMSet.precheck(msm, data, density_bins)`
  runs everything `evaluate` checks before it fills arrays, and returns the rule:
  - `refuse_msm_functions`, the data-bound functions' `check_data` and `_check_support`;
  - the dose-range refusal and `msm_rule`;
  - the design and the weights at the observed dose and at every coarse node, one node at a
    time. These run `_arm_design`'s and `_arm_weights`' shape checks, plus the refusals that
    `MSMSet.__post_init__` makes on the arrays (`msm.py:1271-1284`): a non-finite design, and
    a non-finite or negative weight;
  - the rank of the projection (`_check_rank`, `msm.py:1321-1325`), from a Gram matrix
    summed over the coarse nodes as they are evaluated, as `MSMSet.gram` sums it.

  `_fit_nuisances` calls it eagerly and hands its rule to the deferred `evaluate`.
  `evaluate` keeps its own checks, so a direct call is unchanged. A user function that fails
  only at a fine (doubled-rule) node still raises after the mechanism fit, and the
  docstring says so. `precheck` evaluates the user's functions once more per coarse node,
  `(n, p)` at a time, which is small beside the fit.
- `_plan_draw` (`tmle.py:3103`) calls `precheck` in place of `evaluate`. Today
  `planned_fits()`, which the memory guard never checks, builds every by-row array for a
  moment:
  - with a weight function, the clever weights, their massed copy and the fine weights:
    358 MB at 20,000 rows with `K` = 840, about 2.1 GB at 100,000 rows with `K` = 1,000;
  - with a modifier design, `(n, K, p)` more: about 3.2 GB at `p` = 4.

  `precheck` holds four `(n, p)` arrays at most.
- Prototype: a scratch copy with the deferral, built by the reviewer. Under tracemalloc at
  n = 20,000 with default bins, the weight-function cell read 743 MB against 889 (0.84) and
  the modifier cell 924 MB against 939 (0.98). Each peak moved to targeting and inference,
  where the nuisance phase's unmargined `msm` term governs. 0.98 is under the 1.0 a bound
  needs. The `msm` term is an upper bound of its own (Part B's count measured 0.93 to 1.003
  of its held part), so a ratio near 1 where it dominates is expected and accepted.

**D2. The curve's density phase has no margin.** Two in-sample curve cells at n = 20,000 read
above their density phase:

| cell | traced peak | density phase | ratio |
| --- | ---: | ---: | ---: |
| default bins, `p` = 10 | 880 MB | 828 MB | 1.06 |
| 17 bins, `p` = 500 (a design above the chunk cap) | 1,813 MB | 1,732 MB | 1.05 |

The second cell's sites near the peak (the same probe with `p` = 500 and 17 bins): the table
1,608 MB; the covariate gather, 80.2 MB (counted); the prepared data, 80.0 MB (`tmle.py:4064`
via `causal_data.py`, which the guards leave out by definition, "above the prepared data");
the target vector, 31.4 MB; the probability matrix, 5.8 MB; and no learner frames. Less the
prepared data, it reads 1,734 MB against 1,732, so this cell's miss is mostly the
recalibration's own reading (it traces from before the data is prepared). What remains is the
probability matrix.


The probe of the first (`scratchpad` `curvepeak.py`, re-run by the reviewer: true peak 881 MB)
finds, at a sampled point near the peak:

- the table, 792 MB, and its four record vectors (`density.py:1582` source, `1609` target,
  `2216` weights, `2219` units, 7.7 MB each), all counted;
- the fit's output probability matrix `(n, n_total)`, 15 MB (`density.py:2255`). It is
  allocated before the fold loop and is not counted in `mechanism`;
- the learner's working arrays, 24 to 32 MB between runs: LogisticRegression's input
  validation and lbfgs's vectors, each about `R` doubles.

The point guard multiplies its mechanism phase by `MARGIN` (1.35, `_memory.py:534`), which
covers a learner's working memory. The curve's composition, `max(k M, reading + 2 kept)`
(`dose_response.py:1852`), has none, though its docstring says it is "composed as the point
guard composes them". The curve's refusal also never says that learner memory is left out:
the `LEARNERS` sentence (`_memory.py:125`) is in the point guard's message only. Part C now
compares this phase against `available_memory()`, so an under-prediction there is an
out-of-memory crash instead of a refusal.

The fix:

- the curve's density phase is `MARGIN * max(k M, reading + 2 kept)`, as the point guard's;
- `density_fit_memory`'s `mechanism` adds `8 n n_total` for the probability matrix, and its
  docstring lists it. It is held once but sits inside `M`, which the guards multiply by the
  `k` concurrent folds. That over-counts by at most `(k - 1) 8 n n_total`, which is
  accepted;
- the curve's refusal carries the `LEARNERS` sentence.

The node phase keeps its own 1.25 margin (`_MEMORY_MARGIN`, `dose_response.py:346`). Its
measured ratios are 0.80 to 0.96, the same as Part A's. The margin moves Part C's admission
point: the 100k x 17-bin table, about 5.9 GB, is predicted at about 8 GB, still under the 15 GB
machine. Section 3's defaults cells are read on the margined figure.

**D3. The curve's node count charges workers to an in-sample fit.** `node_memory`
(`dose_response.py:337`) adds the parallel jobs' term whenever `n_jobs > 1`. In sample
(`n_folds` = 1) no worker runs. The in-sample cells at `n_jobs` = 2 predicted 2.7 to 2.9 times
the same cells at `n_jobs` = 1 (997 against 374 MB at 20,000 rows and 17 bins), and their
traced peaks and wall times were the same. Under Part C's default budget that refuses fits
that would fit. The term gets an explicit `n_folds > 1` guard (`min(n_jobs, n_folds)` is already
1 in sample, but the term is still added once), and a golden pins it.

**How the grid is read.** On the raw traced peak, which includes the prepared data and the
learner's working memory: the guards are upper bounds of the whole fit, learner memory
included through the margin. `recalibrate.py` reports the raw ratio. The cross-fitted
`n_jobs` = 2 curve cells run their folds in loky workers, which tracemalloc cannot see, so they
are reported but bound nothing. The grid's bound claims rest on the `n_jobs` = 1 cells. With
the margin, both D2 cells read about 0.77 raw (880 against 1.35 x 842.6 MB, and 1,813 against
1.35 x 1,737.6 MB).

**Tests:**

- An ordering spy: on a continuous MSM fit, `MSMSet.evaluate` is entered only after
  `fit_conditional_density` returns, and `precheck` before it is called. It is fast, and the
  eager mutant breaks it.
- A traced bound cell, sized from a measurement taken before the PR: a modifier design with
  several terms and a wide `W`, many density bins, n of at most 5,000. It reads above 1.0
  with the eager order and below with the deferred one. The PR records both readings, and if
  no cell that size separates them, the ordering spy stands alone and the PR says so.
- `precheck` raises every refusal `evaluate` raises before its arrays: a logit link with an
  outcome outside [0, 1], a missing dose range, a weight function returning the wrong shape,
  a non-finite value or a negative weight, a non-finite design, a rank-deficient design, a
  refused function declaration. Each one is raised before any learner fits. `_plan_draw` makes no `(n, K)`
  array: a spy on `MSMSet.evaluate` sees no call from `planned_fits`.
- D2: golden values of `density_fit_memory` move by the matrix term; the curve's refusal at a
  1-byte budget names the margined density phase and carries the `LEARNERS` sentence.
- D3: `node_memory` in sample is the same at `n_jobs` 1 and 2.
- Values: the fit's estimates are byte-identical to main 62208b6f on the identity script's
  modifier and weight-function fixtures, at one tile. Building later changes no arithmetic.

The grid is rerun whole on the fix, and every `n_jobs` = 1 cell must read under 1.0 on its
raw traced peak. The four cells that missed are probed again, with a snapshot taken whenever
the traced peak rises (not a sampled one), and the PR reports their sites.

### Part E (rev 4.5, revised in 4.6 after review): the curve's overhead at R0

The R0 ladder on main baa3424c (`9z-ladder/out/`, harness RSS, L0, one thread) passes every
line of section 3 but one: `Z-c100-b17`, the curve at 100k x 100 and 17 bins, ran 242.1 s with
23.0 s of learner time, so 219 s of overhead against the 2-minute line. The MSM at the same size
has 81 s. The growth exponents (wall, 17-bin series) are 1.18 and 1.07 for the curve and 1.05 and
1.00 for the MSM.

A cProfile of the same cell (`9z-ladder/profile-c100.txt`; 229 s under the profiler) puts the
time here:

| site | s | what it is |
| --- | ---: | --- |
| `RowDesign.fill_rows` (`causal_data.py:388`), from `_stacked_predictions.flush` | 96.2 | copying the fold's gathered covariates into the stacked chunk once per node design: 25,990 calls of 10,000 rows x 356 columns, about 740 GB written at the machine's ~7 GB/s (an in-situ probe at 30k timed the covariate copy alone at 26.5 of 27.7 s, 1.25 ms per 8.5 MB, i.e. memory bandwidth) |
| `_fluctuate` (`dose_response.py:599`), from `_node_pass` | 27.4 | `expit(logit(clip(q)) + eps h)` on each tile for each solved cell; the clip and the logit are the same for every cell of a tile |
| `_long_expansion` (`density.py:1564`) | 27.1 | the hazard table fill (part 2's; written once per fold) |
| `_read_at` and `take` (`density.py:915`, `720`) | 16.5 | the density read at the nodes in each tile |
| `predict_mean` | 16.5 | the learner's predictions (learner time) |

The covariate copy is the one cost that grows with `n K width` without doing arithmetic: the
covariate block of a row range is the same in every node design, and only the treatment column
(and the level column, where there is one) differs. Part E stops rewriting it.

Expected, from the profile: E1 removes about 94 of the 96 s (`_fill_edges`, 2.1 s, stays),
E2 about 13 s, E3 about 4 to 6 s: about 106 to 108 s of overhead at R0, against 120. A probe of `Z-c100-b17`
on the PR head reads it before the PR opens; the expectation after E1 alone is about 123 s, so
a shortfall shows at the probe and not at the ladder.

**E1. Write a row block's covariates once, then only the edges, node after node.**

- *Order.* `_stacked_predictions` first predicts the designs that are not `RowDesign`s (a
  matrix, a `StackedRows`) design by design, by today's fill and in today's chunks, each built
  and dropped as today; they never take a slot of the row-block loop. The `RowDesign`s follow,
  grouped by layout key `(id(covariates), k, level is None)` (`k` the treatment block's width),
  so two designs of one width whose covariates sit at different offsets never share a slot.
- *Slots.* With `size` the rows and `chunk_rows` as today, a group's rows are cut into
  `j = ceil(8 size / chunk_rows)` blocks of `B = ceil(size / j)` rows, and the buffer holds
  `m = chunk_rows // B` slots of `B` rows (`m >= 7`, so at least 7/8 of the buffer is used). At
  R0 (10,000 held-out rows, `chunk_rows` 23,563): `j = 4`, `B = 2,500`, `m = 9`, about 22,500
  rows per call, so the predict calls per fold stay at about today's 814 (`K` designs over 9
  slots in each of 4 blocks), not more. For each block, the slots are filled with the block's
  covariates when first used for that block (`RowDesign.fill_rows`), and then each group of `m`
  designs writes only its edges (`RowDesign._fill_edges`) before one `predict`. The base gather
  of the fold is today's (one per covariate source). `rows=None` (in sample) reads the base as
  today, the data's F-ordered covariates.
- *Read-only input on this route.* The chunk passed to `predict` is a read-only view, and a
  context variable set around that call (`_fitting.readonly_input()`) makes `owned` pass a
  read-only array through instead of copying it, for this call and every nested `predict_mean`
  or `predict_probabilities` (a `SuperLearner`'s candidates). Elsewhere `owned` keeps today's
  copy. The library's contract that a learner may write to its input holds on this route
  through a retry: any exception from `predict` on the read-only chunk (an `Exception`, except
  `MemoryError`, which is raised as it is) is followed by one retry
  on a writable copy of the chunk; if the retry succeeds, the rest of the call runs by today's
  fill (no slot reuse); if it raises, the retry's error is raised. There is no message match. A
  learner that writes through a C pointer ignores the read-only flag, so after each `predict`
  the slots' covariates are checked on a sample (every 64th row of each slot, all columns,
  compared as bytes, viewed as `uint64`, against the base cast to the buffer's dtype, so NaN and
  `-0.0` compare equal to themselves; about 1 to 2 s at R0, every 256th row if the probe reads
  more): a mismatch refills, repredicts that chunk and finishes the call by today's
  fill. This is best-effort for such a learner (a write confined to unsampled rows is missed);
  scikit-learn's estimators, CatBoost, LightGBM, HistGradientBoosting, a `StandardScaler(copy=
  False)` pipeline and the torch learners (which copy their input) read it without writing (the
  review's probes). The contract text in `owned`'s docstring and the learners page says so.
  The context variable does not reach joblib workers (a `SuperLearner` predicting with
  `n_jobs > 1`): a thread worker's `owned` copies again (slower, still correct), and a process
  worker receives a writable copy anyway.
- *Memory.* The buffer, the base gather and so `node_memory` are unchanged; with the context
  variable no chunk copy is made, and the sample check holds `size / 64` rows.
- *Workers.* At `n_jobs > 1` the fold's designs reach the worker in one pickle, whose memo keeps
  one `covariates` object for all of them, as Part A's grouping relies on; a test pins this.
- *What moves.* A row's prediction comes from the same bytes in a chunk of different
  neighbours, so, as Part A states, OpenBLAS can round it differently: node predictions equal
  today's to 1e-12 relative (fixtures), not byte-identical. Section 3's "Values" line says so.

**E2. One logit per tile.** In `_node_pass`, under `fluctuation="logistic"`, compute
`logit(clip(q_block, BOUND, 1 - BOUND))` once per tile and give each cell
`expit(lq + epsilon w)` (a new `_fluctuate_from_logit`, which `_fluctuate` also calls, so the
two share one expression). `scipy.special`'s logit and expit are elementwise, so each targeted
value is byte-identical. The linear fluctuation is unchanged. `lq` is held over the tile: a
tracemalloc reading of one tile with E2 checks `_TILE_ARRAYS` (20, measured 18.7 to 19.0); if
it passes 19.5 the constant goes up and the `node_memory` goldens move with it.

**E3. The density at the nodes read once per node, not once per entry.** `_density_on(rows,
values)` today builds `np.repeat(rows, K)` and `np.tile(values, n)` and reads every entry with
`_read_at`, whose bin search and edge reads are the same for every row of a node. It finds each
node's bin once (`searchsorted` over the `K` values) and reads the knots by broadcast
`(rows[:, None], index[None, :])` indexing; the closing-edge correction, the support clip and
the polygon or flat value stay entrywise, in the same order, so the reading is byte-identical.
Every transcendental (`np.exp`) runs on a freshly computed C-contiguous `(r, K)` array, never on
a broadcast `(1, K)` or `(r, 1)` view, so numpy takes the same loop as today (a test compares the
reading with `_read_at` at `K` = 37 and `r` = 129, so SIMD remainder lanes are exercised, on
supported and unsupported rows, rows whose support cuts a bin away (the closing path), edge
values and values outside the range). Expected 4 to 6 s: the six `(r, K)` gathers and the
`exp` stay.

**Acceptance for E.** On the PR head, before the PR: `Z-c100-b17` overhead under 120 s, read by
the harness, with the machine otherwise idle. After merge: the curve and MSM 17-bin series again
(E1 serves the MSM's node predictions too; every line still holds), and the Z-chunk cells
(per-call cost against the cap). If `Z-c100-b17` is still over 120 s, the plan comes back as a
revision with the next site (`_long_expansion`, 27 s); it is not waived.

**Replay (E).** E1 moves the curve's node predictions in their last bits, so the registered
dose-response curve cells are replayed base (main) against head, as `msm_tile_identity.py` does
for the MSM: point estimates and standard errors at 1e-10 relative with an absolute floor of
1e-12 times the column's scale, `quadrature_shift` read at 1e-8 standard errors (ruling 4.2),
stated before the run. The MSM replay of Part B runs again too.

**Tests (E).** In `tests/unit/test_stacked_node_predictions.py`: the row-block layout against
the per-design path, 1e-12 relative, on cases that each make one mutation fail: successive
designs in one slot with different levels (the observed design's array level beside scalar
levels, and two MSM levels); two `RowDesign`s of equal width over different covariate arrays;
a matrix design among `RowDesign`s with different covariate columns; layouts `k = 2` without a
level against `k = 1` with one; a fold size that does not divide the chunk; `rows=None` with
`node_column` (the in-sample curve); a block larger than a chunk. A spy pins one covariate copy
per slot and block, and zero `owned` copies on the route. A learner that records
`X.flags.writeable` and `np.shares_memory(X, buffer)` sees a read-only shared view at the top
level and inside a `SuperLearner` candidate. A learner that writes into `X` with numpy gets
today's predictions (the retry); one that writes through `np.ctypeslib` (ignoring the flag) gets
them too (the sample check); a learner whose `predict` raises on every input raises its own
error. A loky `n_jobs=2` fit shares one `covariates` object across a fold's designs in the
worker. In `tests/unit/test_dose_response*.py`: `_fluctuate_from_logit` against `_fluctuate`
byte for byte; a node pass with two tiles and two pairs equal to main's byte for byte; E3's
reading against `_read_at`.

**Docs (E).** `_stacked_predictions`' docstring (layout, read-only input, retry), `owned`'s
docstring (the route's exception), and a sentence on the learners page (on the stacked node
route the input is read-only, and a learner that writes to it is retried on a copy);
`tests.docs_impact` before the PR.

## 3. Measurements and acceptance

The cells run on the cloud machine (4 cores, 15 GB) through the X145 harness and the X158 routes,
with L0 learners, `n_jobs=1` and one BLAS thread, in this thread's foreground. Part A's pilot at
10k (both routes) and peak-site probes at 100k x 17 bins on each PR's head come before the
ladder.

| cell | route | n x p | bins | what it checks |
| --- | --- | --- | --- | --- |
| Z-c10-b17, Z-c30-b17, Z-c100-b17 | curve, study route, `max_memory_bytes` unset | 10k, 30k, 100k x 100 | 17 | overhead and peak lines; exponent on this series |
| Z-m10-b17, Z-m30-b17, Z-m100-b17 | MSM | 10k, 30k, 100k x 100 | 17 | as above |
| Z-c10, Z-c30, Z-c100 | curve, study route | 10k, 30k, 100k x 100 | default | defaults: fits, or a truthful refusal at 100k (the density table) |
| Z-m10, Z-m30, Z-m100 | MSM | 10k, 30k, 100k x 100 | default | as above |
| Z-c100-b17-R1, Z-m100-b17-R1 | both, L1 (CatBoost) | 100k x 100 | 17 | R1 confirmation (overhead line 0.5 x learner) |
| Z-m100-p20-b17, Z-c100-p20-b17 | MSM, curve | 100k x 20 | 17 | whole-fit peak where the table is small (the MSM's arrays were the peak) |
| Z-chunk | curve, 10k x 100, caps 16, 64, 256 MiB | | 17 | per-call cost against chunk size |

The growth exponents come from the 17-bin series only (10k to 30k, 30k to 100k): the default bin
count grows with `n`, so the default series measures a different workload at each size.

Recalibration grid for the counts (traced peak against prediction, the X106 D3 and X158-F2
probes' method):
- `continuous_msm_memory`: n 2,000 and 20,000; bins 8, 17 and default; `MSM.linear`, a modifier
  design, and a weight function; strata 1 and 3; fold-wise and not; identity and logit links;
  in-sample and cross-fitted.
- `node_memory` plus `density_fit_memory`: the curve at 5,000 and 20,000; bins 17 and default;
  in-sample and cross-fitted; `n_jobs` 1 and 2; and an in-sample cell whose one design is above
  the chunk cap.

Acceptance:

- **Curve and MSM at 17 bins, R0:** overhead under max(2 min, 0.5 x learner); growth exponent at
  most 1.3 on both steps of the 17-bin series; R1 on the same lines.
- **Peak (subject to Eric's decision, card of 2026-12-16):** the density's training table alone
  is 20.7 designs at R0 (cause 6) and about 59 GB per fold at 1M x 100, and the curve's held node
  predictions are 1.46 GB at R0 and about 14.6 GB at 1M. No line of the audit's section 4 (8
  designs, 3 GB at R0 and R1, 8 GB extrapolated at 1M x 100) can hold for the whole fit. The
  recommended amendment follows the X137 pooled-stack amendment (M_train counted once per
  concurrent fit) and Eric's X168-F5 amendment (8 designs plus the per-node records the fit must
  keep): each line counts, on top, the density's largest training table (once per fold fitted at
  the same time) and the fit's node predictions (the initial and, for the MSM, the targeted
  `(n, K)` values, one copy each). Every other copy is cut and judged. The allowance, as a number
  read from the fit, not from a prediction:
  - table: `8 x R x (c + h)` bytes, where `R` is the largest fold's record count
    (`sum(min(bin, h - 1) + 1)` over its training rows), `c` the design columns and `h` the
    hazard indicators (1 on the index-only route; on the sparse route, `_sparse_route` at
    `density.py:1455-1473`, the per-record width is `_record_columns(c, h, False, True)` as
    `density_fit_memory` counts it; the probe records which route L0's and L1's treatment
    learners took), plus `8 x R x 4` for the target, source,
    weight and unit vectors; times the folds fitted at once (1 at `n_jobs=1`). At R0, 17 bins:
    about 5.9 GB.
  - nodes: `8 n K` per copy; the curve one copy (`K` = 1,824 at R0, 1.46 GB), the MSM two
    (`K` = 504, 0.81 GB).
- **How the peak is measured:** one instrument, process RSS. The probe
  (`rows/X142/9z-measurements/phase_peak.py`), at `n_jobs=1`:
  1. at the start of the fit: `malloc_trim(0)`, write 5 to `/proc/self/clear_refs`, check that
     `VmHWM` now equals `VmRSS` (abort the probe otherwise), and take `VmRSS` as the baseline;
  2. when the density fit of every fold returns (before the outcome stage: `_nuisance.py:3020`
     then `3404`): read `VmHWM` (the density phase's peak), then `malloc_trim(0)` (so the heap
     glibc keeps after freeing the table is not charged to the next phase), reset and check the
     same way;
  3. at the end: read `VmHWM` (the post-density peak).
  Then:
  - the whole-fit peak minus the baseline, less the allowance, is under the lines (8 designs and
    3 GB at R0 and R1);
  - the post-density high-water mark minus the baseline, less the node allowance, is under the
    same lines; at R0 this is the part 9z's code moves;
  - the density phase's peak minus the baseline is at or under `density_fit_memory`'s
    prediction (the guard stays an upper bound);
  - the 1M line, per route: a log-log line through the 30k and 100k points of the 17-bin series
    (where `K` is fixed), of the post-density reading less the node allowance, extrapolated to
    1M, at most 8 GB.
  tracemalloc is used only to locate sites. RSS includes native learner memory, so R1 (CatBoost)
  is read the same way.
- **Peak, 100k x 20, 17 bins (72 columns, 8 designs is 461 MB):** the same reading; with the
  allowance the post-density phases are expected at about 0.3 GB for the MSM and 0.2 to 0.4 GB
  for the curve.
- **Defaults at R0:** each route either fits, or is refused by a guard whose prediction exceeds
  the memory it compares against and names a way out (the density's 167-bin table is the
  expected one for the curve).
- **Values:** Part A is byte-identical at one BLAS thread; Part B's node values are
  byte-identical and its reductions within the stated tolerances (fixtures 1e-12 relative,
  base against head 1e-10 relative). Part E's E1 node predictions are not byte-identical (1e-12
  relative, the curve and MSM replays at 1e-10); E2 and E3 are byte-identical.
- **Guards:** every recalibration cell reads under its prediction, at ratios like the earlier
  probes (0.6 to 0.94). A cell above 1.0 sends the plan back for review.

## 4. Alternatives considered

- **Broadcast views of the row-constant arrays (rev 1's Part B).** Leaves about 17 doubles per
  cell (24 designs at R0) and pickles at full size. Compact storage plus the tiled pass is the
  fix.
- **Waive the 8-design line for the MSM.** The tiled pass is how the curve already meets it; the
  MSM can too, so a waiver would accept a worse result than the code allows.
- **Recompute node predictions per tile instead of holding them.** Saves one `(n, K)` array but
  predicts every node twice or more (once per pass), which multiplies learner time under R1.
- **Raise `_STACKED_ROWS`, or keep a row count.** The chunk's bytes depend on width, so a row cap
  is wrong at either end.
- **Reduce the MSM's quadrature nodes.** That changes the estimand's numerical integral. It is
  not a scale fix.
- **Leave X95's slice to X95.** X95 has no thread, and the finding depends on it.

## 5. Tests

- **Part A** (`tests/unit/test_dose_response*.py`, `tests/unit/test_continuous_msm*.py`,
  `tests/unit/test_nuisance*.py`):
  - exact equality of node predictions and estimates against a frozen copy of the old
    `predict_all`, for L0, `LogisticRegression` and a small `SuperLearner`; designs: a curve with
    two pairs and strata, an MSM with a level column, cross-fitted and in-sample;
  - `RowDesign.fill_rows` equals `rows()` byte for byte, including a broadcast treatment block
    and a level array;
  - a spy on `RowDesign._gather` sees one gather per fold and covariate source (the witness that
    Part A is in force), and the observed design shares its group's gather;
  - a spy on the learner's `predict` sees no call above the cap, including the in-sample design
    above the cap, whose rows are split.
- **Part B:**
  - `msm_layout`: `MSM.linear` is row-constant in both; with modifiers the design is by row; a
    weight function makes the weights by row with a row-constant design; stored shapes match;
  - the frozen-path comparison above (1e-12), and the node values byte-identical;
  - a witness design that is row-constant except in the last row (a modifier that is zero
    everywhere but there) gives the by-row layout and the right estimate;
  - each solver branch the group reaches (iterative, one-step walk, bounded walk with the best
    iterate, carry, fold-wise, strata, fold evaluation) fits through `NodeArms` and matches the
    frozen path; a time probe on one-step targeting at 20k shows the pending-step replay costs
    no more than today's per-step arm updates;
  - every row of the B4 table has a test that reaches it with a continuous MSM (or pins its
    refusal), and indexing a `NodeArms` arm raises `TypeError`;
  - the zero-density refusal still fires before the solve;
  - pickling: a compact `MSMSet` pickles at its compact size, and `retarget` after `loads()`
    gives the same estimates;
  - mutants, each of which must break a test: the guard reads a row-constant layout while
    `evaluate` stores by-row arrays (breaks a traced bound); the node pass drops the last tile;
    the steps applied in a different order; the fine nodes read the coarse weights.
- **Counts:** golden values of `continuous_msm_memory` per layout and of `node_memory` with the
  cap; a traced bound cell for each, `peak <= predicted`; mutants (the base gather dropped, the
  chunk counted at 200,000 rows, the layout counted as row-constant when it is not, the density
  term dropped from the curve's preflight), each of which breaks a golden or a bound.
- **Part C:** the curve with `max_memory_bytes=None` reads `available_memory` (monkeypatched to 1
  byte it refuses, to `None` nothing is checked); a table above `max_memory_bytes` but under the
  machine is refused by the curve; the study route passes `runtime.max_memory_bytes`, and the
  `DOSE_RESPONSE_FIELDS` partition test (`tests/unit/test_dose_response_study.py:593-596`) and
  the `test_method_engine_options` row move from refused to routed.
- **Shared tests:** the gap-field pinning test changes by one entry; byte pins of continuous MSM
  fits move to the fixture tolerance (Part B). The PRs note each edit.

## 6. Studies and docs

**Studies.** Part A moves nothing. Part C changes which fits are admitted, not what an admitted
fit returns. Part B moves last digits of the continuous MSM's reductions; the base-against-head
check in section 2 shows the registered continuous-dose cells within its declared tolerance, and
the PR records it. No study is regenerated.

**Docs:** `dose-response.md` (memory and the default budget); `msm-projections.md` (the layout
and the memory term); `run-time-and-memory.md` (the curve's and the MSM's rows of the memory
table); `settings.md` (`max_memory_bytes` on the curve and the study route); the X95 roadmap line.

## 7. Order

1. Part A, with its 10k pilot and a 100k x 17-bin peak probe, then its PR.
2. Part C (small; its own PR, which can open beside Part A's).
3. Part B, with the fixture comparison and the study replay, then its PR.
4. Part D (rev 4.4), found by the recalibration grid, with its traced cell, then its PR.
5. The R0 ladder on the merged code (done on baa3424c: every line but the curve's overhead).
6. Part E (rev 4.6), with its tests, the probe on its head and the replays, then its PR.
7. The curve and MSM cells again on the merged code, then R1, then the results PR, which
   closes 9z.

Each PR is measured before it opens.
