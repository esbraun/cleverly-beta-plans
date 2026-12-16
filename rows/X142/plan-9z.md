# X142 9z plan: the dose-response curve and the continuous-dose MSM at 100k rows (X158-F9)

Rev 2, 2026-12-16. Fix-table entry 9z, finding
[X158-F9](../../external-review/library-audit-2026-12-06/findings/X158-F9.md), evidence
`audit-evidence-X158.md`, re-baseline `9z-pilot/README.md` (cleverly-tmle main 7deec9b9, after
part 2's table fill and part 3's guard). Rev 2 answers the rev 1 review: the MSM's targeting
becomes a row-tiled node pass (Part B), the curve's budget covers the density table (Part C), the
17-bin ladder gets its own cells, and the plan carries the 100k x 17-bin re-baseline and peak
sites. That re-baseline shows the density's hazard table is the curve's peak at R0 (cause 6), so
the peak line's reading at R0 is a decision for Eric (section 3).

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
     (`msm.py:1201-1217`).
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
BLAS thread each row's prediction is the same bytes; the contract in `cleverly.learners._threads`
already says a multi-threaded library can differ in the last digit.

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
  in the other.
- **B3. Every reader moves to the tile or the block.** Each site and its replacement:

  | site | today | replacement |
  | --- | --- | --- |
  | `MSMSet.gram` (`msm.py:1391`, rank check) | einsum over `(n, K, p)` | per tile, or `sum_k w_k phi_k phi_k'` on the block |
  | `weighted_design` (`msm.py:1424`) | `(n, K, p)` product | removed for the continuous MSM; its readers below take tiles; the arm MSM keeps its arrays |
  | `coarse_design`, `fine_design`, `arm_column` | slices of the full array | tile reads |
  | `fitted` (`msm.py:1460`) | `(n, K)` einsum | per tile, inside the projection and influence passes |
  | `continuous_clever_design` (`msm.py:1466`) | `(n, K, p)` grid | removed; the observed numerator stays `(n, p)`, the grid is formed per tile in the node pass |
  | `subset` (`msm.py:1491`) | fancy-indexes every array | indexes the by-row arrays only |
  | the `allclose(design, design[:1])` refusal (`msm.py:2144`) | reads the full design | reads `design_by_row` |
  | `build_submodel`, continuous branch (`targeting.py:434-497`) | grid density, clever grid and `K` scoring covariates `h phi / g` | the observed fitting form only (observed numerator and `1/g` at the observed dose); the node pass reads `g` at the nodes per tile, with the same zero-density refusals |
  | `solve_projection` and `_projection_state` (`msm.py:1720-1900`) | `(n, K, p)` einsums | Gram, moment, score and Jacobian accumulated over row tiles |
  | `msm_coefficients` (`influence.py:4954-5100`) | `phi h`, `(n, K)` predictions and fitted | the plug-in `sum_k h phi_k (Q*_k - m_k)` per tile into the `(n, p)` influence |
  | quadrature shift (`tmle.py:4990-5040`, `quadrature_shift` at `msm.py:1538`) | `column_stack` of the targeted arms | the coarse and fine projections from the same tile passes |
  | `sensitivity/omitted_variable.py:2743, 2902-2975`; `validation/_simulated_confounding_fixed.py:365`; `sensitivity/missingness.py:1155` | read `msm.design` or the targeted arms | the implementation reads each: a reader that reaches a continuous MSM moves to tiles, and a reader that refuses one is pinned by a test that it still refuses |

- **B4. The node pass.** The fluctuation is solved on the observed rows only, along the fitting
  form (the observed numerator `h phi`, weights `1/g(A | W)`), as today. The targeted node
  predictions are not held per arm. A `TargetedNodes` object holds the per-fold initial
  `NodePredictions` and the solver's recorded steps, and forms the targeted values of a row tile
  by applying the same steps in the same order to the same initial values. Each targeted entry
  is the same sequence of floating-point operations as today, so the node values are the same
  bytes. It keeps one targeted `(n, K)` copy only where a Newton projection under a non-identity
  link rereads it on every step, and the count says so.
  - The solver's arm updates (`solve_fluctuation`, `fluctuation/iterative.py:566`) for this group
    are skipped during the solve: the arms enter only through `TargetedNodes`. Carried fits, the
    bounded walk's best-iterate snapshot and fold-wise targeting record their steps the same way.
    The implementation lists each solver branch the group can reach, and a test fits each one.
  - Tiles follow the curve's `_tiles` (fold order, the data's last rows last) and
    `TILE_BYTES` (`dose_response.py:105`).
- **B5. The count.** `continuous_msm_memory(n, K, p, strata, fold, layout)` is rewritten from
  the new itemization: held, the per-fold initial predictions (1 per cell) and, under a
  non-identity link, one targeted copy (1); the by-row design (`p`) and weights (up to 3) only
  where `msm_layout` says so; strata and fold terms re-derived the same way; above them, one
  tile's working set, counted as the curve's `node_memory` counts its tile. At R0 with 17 bins and
  `MSM.linear` this is about 2 x 403 MB plus a tile, which leaves the 8-design line room for the
  outcome stage. `continuous_msm_term` and the point guard read the same function.

**What moves.** The node values are byte-identical (B4). The reductions over rows (the Gram, the
moment, the Newton score, the influence plug-in and the quadrature shift's projections) are summed
a tile at a time, so their last digits can move. No estimand, rule, seed or threshold changes.
- Fixtures: a test compares estimates, standard errors and the influence curve against a frozen
  copy of the current untiled path, at relative 1e-12, on the MSM unit fixtures (identity and
  logit links, strata, fold-wise, a modifier design, a weight function, in-sample and
  cross-fitted), with `n` large enough to cross numpy's pairwise-summation block (n = 20,000).
- Registered evidence: the continuous-dose rows of the stratified incremental MSM study
  (`tests/studies/stratified_incremental_msm_properties.py`) are replayed on their committed seeds
  at one BLAS thread by a script in `rows/X142/9z-measurements/`. Every estimate and standard
  error must agree with the committed artifact at relative 1e-9. The verdicts, recomputed from the
  committed artifacts, cannot move, so the study is not regenerated, and a line in
  `tests/canonical/provenance-revisions.md` declares the change result-neutral. A replay miss
  above the tolerance stops the PR and comes back to review.
- Tests that pin bytes of a continuous MSM fit move to relative 1e-12, each named in the PR body
  (shared-test edits); the implementation review checks that none loosens anything else.

### Part C: the curve's budget covers the fit, and the study route passes it

- `_preflight_memory` compares `node_memory` plus `density_fit_memory` (`density.py:1765`, the
  composition the point guard uses since part 3) against `max_memory_bytes`, or against
  `available_memory()` when it is `None` (`tmle.py:5667` and the longitudinal guards read it the
  same way). Where the platform reports none, nothing is checked. The density's own table check
  stays as it is for direct density fits. `NODE_MEMORY_BUDGET` and the untiled `old` count are
  removed.
- `("runtime", "max_memory_bytes")` leaves `DOSE_RESPONSE_GAP_FIELDS` and joins
  `DOSE_RESPONSE_FIELDS` (`methods.py:3002`); the study route passes it to
  `DoseResponseTMLE(max_memory_bytes=...)`. The X95 roadmap entry loses that field from part (e).
- The refusal message names which term is over (nodes or density table) and the memory it
  compared against, and keeps its ways out.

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
- **Peak, R0, 17 bins (subject to Eric's decision on the card of 2026-12-16):** the whole fit
  cannot be under 8 designs, because the density's table alone is 20.7 (cause 6). The
  recommended reading: every phase after the density fit (outcome fits, node predictions,
  targeting, band) reads under 3 GB and 8 designs above the data, measured by a probe that resets
  the traced peak when the density fit returns (`tracemalloc.reset_peak`), and the whole fit's
  peak is the table's phase (within 10% of the table's `density_fit_memory` term). The table
  stays counted by the guard and bounded by the budget (Part C).
- **Peak, 100k x 20, 17 bins:** the whole fit under 3 GB and 8 designs, both routes.
- **Defaults at R0:** each route either fits, or is refused by a guard whose prediction exceeds
  the memory it compares against and names a way out (the density's 167-bin table is the
  expected one for the curve).
- **Values:** Part A is byte-identical at one BLAS thread; Part B's node values are
  byte-identical and its reductions within the stated tolerances (fixtures 1e-12, study replay
  1e-9).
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
    iterate, carry, fold-wise) fits through `TargetedNodes` and matches the frozen path;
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
  fits move to 1e-12 (Part B). The PRs note each edit.

## 6. Studies and docs

**Studies.** Part A moves nothing. Part C changes which fits are admitted, not what an admitted
fit returns. Part B moves last digits of the continuous MSM's reductions; the replay in section 2
shows the registered continuous-dose rows within 1e-9, and the provenance revision declares it
result-neutral. No study is regenerated.

**Docs:** `dose-response.md` (memory and the default budget); `msm-projections.md` (the layout
and the memory term); `run-time-and-memory.md` (the curve's and the MSM's rows of the memory
table); `settings.md` (`max_memory_bytes` on the curve and the study route); the X95 roadmap line.

## 7. Order

1. Part A, with its 10k pilot and a 100k x 17-bin peak probe, then its PR.
2. Part C (small; its own PR, which can open beside Part A's).
3. Part B, with the fixture comparison and the study replay, then its PR.
4. The ladder on the merged code, R1 last, then the results PR, which closes 9z.

Each PR is measured before it opens.
