# X137 remaining parts: sequential baselines, g-formula, panel ingestion, hazard walk

Rev 5, 2026-12-24. Code cited at cleverly-tmle eccc61e2 (0.2.12). Scope: [scope.md](scope.md).

**This row is not statistical.** No part adds or changes an estimator, variance, interval,
critical value, support label or decision rule, and none needs a study. Every part computes the
same quantity with less memory or time, equal to the current value up to floating-point rounding.
The memory guard of part D is a refusal by predicted bytes, not a support rule. So the row takes
no early-challenge number. If the implementation finds a result that moves by more than the
tolerances of section 4, that part stops and the row joins the trial before going on.

## 1. What is left, measured on current main

The review of 2026-12-03 (`external-review/scaling-review-2026-12-03/longitudinal.md`) is partly
out of date. Measurements: 4 cloud cores, one BLAS thread, X145 harness or the scripts in
[remaining/](remaining/). A design is `8 n (history width + 1)` bytes on the harness and
`8 n x width` in the `tracemalloc` rows. The harness cells ran beside other work, so their times
are upper readings and only their memory is used as a baseline.

| chokepoint | now | verdict |
| --- | --- | --- |
| C1 histories, `LTMLE` with 2 and 8 regimens (10k x 100, traced) | 3.6 and 5.9 designs, 0.38 per extra regimen | under the 8-design line. Nothing to do |
| C1, `SDR` and `IPSI` (100k x 100) | 3.4 and 7.2 designs (`part4/evidence-part4.md`) | under the line |
| C1, regimen MSM over 8 regimens (20k x 200, 3 nodes, traced) | 4.4 designs, against 4.2 without the MSM | under the line |
| C1, learned regimens (100k x 100) | 3.0 designs ([X165's evidence](audit-evidence-X165.md)) | under the line |
| Survival C-7, hazard `LTMLE` (100k and 300k x 100) | 5.1 and 4.6 designs (`evidence-2bc.md`) | under the line |
| Survival C-7, `SurvivalDRTMLE` (8k x 200, 4 nodes, traced) | 3.4 designs | under the line; X168-F7 (#1085) fixed its n x T part and gave it a guard |
| C2 `gcomp`, 100k x 100 | 5.7 designs, 1.87 GB, 473 s | memory line met, but no guard; time over the 2-minute overhead line (every model is the library's own `GLM`) |
| C2 `ipw`, 100k x 100 | 4.6 designs, 1.51 GB, 466 s (21.9 designs before X166-F9) | as `gcomp` |
| C3 g-formula projections | not held any more (X166-F1, `gformula.py:928`) | memory closed; time open: two thirds of a 2,000 x 20 fit is `GLM.design` building copies |
| C7 pooled stacks | closed by parts 1, 2b and 2c | nothing to do |
| C8 `from_long_panel` | 0.42 s per baseline column at 500k rows (`panel.py:387`) | linear: about 25 s per million rows for 30 columns, 13 min at 3M rows x 300 columns. The review's 2 h was about ten times too high. Still a Python loop with an exact replacement |
| C9 Deep LTMLE | X167-F1 | not this row |
| C10 hazard one-step walk, 8,000 units, later covariates | T = 3, 5, 8, 12: 1.7, 9.0, 46.5, 240.8 s | grows as about T^3.2 to T^4.1 |

The walk's growth has three factors: one walk per node and regimen (T), more steps per walk (83,
152, 311 and 673 score calls, about T^1.2 to T^1.9), and more work per call. Only the last one can
change without changing the analysis. Fewer steps means another `step_size`, which is the user's
choice and stays so.

## 2. Parts

### A. `GLM` works on row blocks (`src/cleverly/learners/glm.py`)

`GLM.fit` (`glm.py:211-233`) holds four copies of the design and spends most of its time in a
column-by-column Gram-Schmidt loop over n rows (`_gram_schmidt_keep`), a second least-squares
solve for the aliased columns (`_alias_relation`) and `column_stack` over a list of columns.

1. `full_design` with `interactions=1` fills one preallocated array. Higher orders keep the
   present code, applied to a block.
2. A private iterator yields `(rows, active design)` for blocks of `max(P, min(4096, 2^23 // P))`
   rows. A block takes at most 64 MiB, or the size of the `P x P` information where that is larger
   (`interactions=2` on 155 columns has P = 12,091, and both are 1.17 GB). The size
   depends on P only, so it does not vary with the machine or the budget.
3. **Aliasing.** The `R` factor of `sqrt(w) X` over rows of positive weight comes from a
   tall-skinny QR, as the existing `_active_columns_blocked` does, and `_gram_schmidt_keep` runs
   on `R`. The order, tolerance and rule stay. `_active_columns` and `_active_columns_blocked`
   keep their names and signatures: `collaborative.py:79` imports both, and X140 is planning in
   that file.
4. **Alias relation and Gaussian fit** are read from the same `R`. For the Gaussian fit the
   weighted target is the last column of the QR. `lstsq(rcond=None)` cuts singular values at
   `eps * max(M, N)`, and `R` has far fewer rows than the design, so `rcond` is passed as
   `eps * max(rows of today's call, active columns)`. Without this the rank rule would change
   silently. Today's call has the rows of positive weight for the alias relation (`glm.py:586`) and
   all rows for the Gaussian fit (`glm.py:222`).
5. **Newton** (binomial and multinomial) sums score and information over blocks. Start, step rule,
   separation check and errors stay.
6. `linear_predictor`, `information` and `outside_span` run by block.
7. Three block-wise methods replace whole `(n, P)` arrays at the callers. `score_residual(x, y, w)`
   gives the row factor of the score: `(n,)` for binomial and Gaussian, `(n, K - 1)` for
   multinomial, in the order of `coef_`. `design_dot(x, V)` takes `(p,)` or `(p, k)`, and
   `design_tdot(x, U)` takes `(n,)` or `(n, k)`.
   `score_contributions` and `mean_jacobian` stay for callers that need the rows.

### B. The baselines' curves without `(n, P)` arrays

Below, `X` is a node's active design, `w` the observation weights, `w_fit` the node's fit weights
(zero off its fit rows), and `r` a residual without weights.

- `stacked_gcomp_curve` (`baselines.py:254`), label and rule nodes. With row slope `s` (the
  derivative of the mean, zero off risk and where the clip moved the prediction), the first chain is
  `X'(w s)/n`. At each node `v = solve(I, chain)`, the curve gains `w_fit * r * (X v)`, and the next
  chain is `X_later'(w_fit f s_later (X v))/n`, with `f` the present factor `1 - Y_t`. A policy node
  sums the same products over its levels, one at a time. A node with a constant target still ends
  the chain.
- `_factor` and `_Means.__call__` (`baselines.py:504, 557`). A treatment node with K levels has
  K - 1 residual columns `R`, and a binomial factor has one. The slope is
  `-vec((R * m)'X)/n` in the order of `coef_.reshape(-1)`. With `C` the solution reshaped to
  `(K - 1, p)`, the term is `w_fit * sum_k R_k (X c_k)`. The score-sum check of `_factor` stays, with
  its mass summed by block. `_Factor.unit_scores` goes; the test that calls it
  (`test_sequential_baselines.py:1143`) reads the rows from `score_contributions`.
- `fit_ipw_cell` builds the factors once per regimen, cause and horizon (`baselines.py:618`),
  though they depend on the mechanism alone. `_run_baseline` (`estimator.py:5018`) builds them
  once and passes them in.
- g-formula `curve_blocks` (`gformula.py:928`) and `draw_score` use the block methods when the
  response is binomial or Gaussian; the multinomial path keeps its rows.

### C. `from_long_panel` without a Python loop

`_unit_level` (`panel.py:387`) handles a numeric column with array operations: sort once per call
of `from_long_panel`, take each unit's first recorded value, and flag a unit whose later
recorded value differs. Object columns keep the loop, because their equality can be user-defined
(`_same`), but reuse the sort. Values, error texts and the unit each error names stay the same.

### D. Memory guards

**D1. Guards already fitted with `GLM` learners.** Part A lowers the true peak under predictions that
count `GLM.fit`'s present copies. On the binned density route the `LTMLE` guard goes from 1.4 times
the peak to 5.0 (5k units) and 5.8 (10k), against the 3.5 its refusal promises. After part A:

- Rerun the `GLM` cells of `tests/diagnostics/x106_j2d_memory/glm/` and refit `GLM_FIXED`,
  `GLM_ALLOWANCE` and `GLM_FACTOR` (`_memory_guard.py:171-189`) by the same linear program.
- Rerun the grids of `tests/diagnostics/x141_p3_memory/` and refit `_structural_memory.py` and
  `_blip_memory.py`, whose constants came from `GLM` learners. Each grid gains one cell with
  scikit-learn logistic and linear learners at its largest size. If a refit puts that cell under its
  peak, the larger constant stays. A guard may refuse too early; it must not admit a fit that dies.
- Each refit holds out cells it never reads, listed in the case file before any run: for each of
  the structural and blip grids, four new cells between the fitted sizes and one above them; for the
  `GLM` density allowance, the two sealed `final` cells of `glm/allowance-h.jsonl` and one new
  configuration each for `LTMLE` and `SDR`, because the sealed cells repeat fitted configurations.
- `SurvivalCTMLE`'s selection guard (`SELECTION`) and the base `LTMLE` and `SDR` constants were also
  fitted with a `GLM` outcome learner. The selection guard does not move at 2,000 units, 7
  covariates and 5 nodes (11.10 MB now, 11.11 MB with the prototype). Read one more selection cell at
  20 covariates and the largest base cell of each estimator on both commits. A guard outside
  section 4's band joins the refit.
- Correct the comment there and `longitudinal-tmle.md:4781`, which say that `GLM.fit` holds several
  copies.

**D2. A guard for the three estimators.** `SequentialGComputation`, `SequentialIPW` and
`ParametricGFormula` have none, so at 1M rows a fit can be killed rather than refused. They get one
in a new module `longitudinal/_baseline_memory.py`, on the pattern of `_structural_memory.py`, fitted
after parts A and B: the same default budget, `max_memory_bytes=` and `LongitudinalMemoryError`, and
the same refusal and predicted bytes from `planned_fits`.

- **Phases**, the peak being the largest: a model fit (the panel, the widest history, its fold copy,
  the block buffers and the `P x P` information); a cell's curve (the designs read at once and its
  n-vectors); the g-formula's simulation (its table, chunk tables and copies); the band. Records
  kept from earlier cells are resident in each.
- **Counts:** n, nodes, widest history, P after `interactions`, treatment and policy levels, causes,
  horizons, regimens, mechanism factors, `n_draws`, `n_derivative_draws` and stacked models of the
  g-formula, clusters, bootstrap replicates and `n_jobs`, multiplier draws, panel bytes.
- **Learners.** All three accept a learner other than `GLM`. As in the structural guard, the
  prediction covers the design it is handed and its predictions, not its own working memory, and
  the message and docs say so.
- **Peaks.** Each cell is read twice, as `structural_run.py` does. The traced peak of each phase, in
  one process, fits that phase's constants. A single whole-fit peak cannot: at 20k rows the band
  is the largest phase up to 50 covariates (69 MB, against 44 to 56 MB with the band off) and would
  hide the survival, cause, level and policy terms. The resident peak, summed over the parent and
  its workers, fits the worker term and checks the margin and section 4's gate.
- **Identification.** Every phase constant must be set by a fit cell's reading of its own phase, and
  the worker term by a worker cell's resident peak. The fit script lists the cell that sets each
  one. A term that the program puts at zero is dropped and the fit run again.
- **Grid**, for each estimator that has the setting. The split is by cell, declared here.

  | varied | fit cells | check cells |
  | --- | --- | --- |
  | n x p, 5 nodes, 2 regimens | 5k x 20, 20k x 20, 20k x 100, 60k x 100 | 10k x 50, 60k x 20 |
  | nodes, at 20k x 100 | 2 | 3 |
  | regimens, at 20k x 100 | 6 | 4 |
  | survival horizons, at 20k x 50 | 5 | 3 |
  | causes, at 20k x 50, 5 horizons | 2 | 3 |
  | treatment levels, at 20k x 50 | 4 | 3 |
  | policy node levels, at 20k x 50 | 4 | 2 |
  | `interactions=2`, at 20k rows | p 20 | p 10 |
  | clusters, at 20k x 50 | 200 | 2,000 |
  | bootstrap replicates, one worker, at 20k x 20 | 20 | 10 |
  | bootstrap with 20 replicates, workers | 4 | 2 |
  | multiplier draws, at 20k x 20 (0 is no band) | 0, 20,000 | 5,000 |
  | g-formula `n_draws`, at 20k x 20 | 5, 40 | 20 |
  | g-formula `n_derivative_draws`, at 20k x 20 | half and twice the default | the default |
  | scikit-learn logistic and linear learners | none | 20k x 100, 60k x 100 |

  A setting that an estimator refuses has no cell, and the case file says so.
- **Keyword.** The text and refusals that say these engines have no guard change:
  `methods.py:1207-1217`, `1559-1582`, `1670`, `1699`, `3560`, and
  `test_method_engine_options.py:604`.

### E. The hazard walk's score scale in one pass (`hazard.py:2952`, `_score_block`)

At each step the scale of target `(j, t)` is a fresh sum over nodes `k <= t` of
`m_k (|1 - c| + (J - 1)|c|)`, with `c = (F_j(t) - F_j(k)) / S(k)` and `m_k` the inverse weight on
the risk set: work of order T for each horizon. The hazards at a node sum to at most one, so
`0 <= c <= 1` and the summand is `m_k (1 + (J - 2) c)`:

- J = 1: `1 - c = S(t) / S(k)`, so the sum is `S(t) * cumsum(m / S)` plus the sum of `m_k` over
  nodes with `S(k) = 0`, where the present code sets `c = 0`.
- J = 2: the sum is `cumsum(m)`.
- J >= 3 keeps the loop. The closed form there subtracts two large sums when `S` is small.

It applies on a held design without node bounds (`node_bounds` inactive, `weight is None`, not
`multinode`). Other states keep the loop, which stays as its own function. The scale
only enters the relative score that stops the walk.

The two forms differ where survival is so small that the loop's subtraction of nearly equal incidences
is rounding noise: 6e-7 relative at S = 6e-15 and 0.76 at S = 4e-24, on synthetic hazards near 0.9.
The closed form is the accurate one there.

**Kept only if it earns its place:** section 4 gives the floor, and the part is dropped,
with its numbers recorded, below it.

### Tried and rejected

| idea | result |
| --- | --- |
| run the walk's row blocks on 4 threads | 44.8 s against 31.3 s at 60,000 units: slower, the blocks are too small for NumPy to run in parallel |
| compute the walk loss inside the score pass | 16.5 s against 16.8 s at T = 6: no gain |
| fewer or longer walk steps | another analysis, already offered as `step_size=` |

## 3. Prototype results (scratch code, not library code)

| check | before | after |
| --- | --- | --- |
| `gcomp`, 20k x 100 | 14.3 s, 6.2 designs | 8.1 s, 3.2 designs |
| `ipw`, 20k x 100 | 17.3 s, 5.0 designs | 9.8 s, 3.0 designs |
| g-formula, 2k x 20 | 7.5 s | 2.2 s |
| one Gaussian `GLM.fit`, 100k x 150 | 4.6 s, 4.0 copies | 0.8 s, 0.7 copies |
| one binomial `GLM.fit`, 30k x 150 | 1.0 s, 3.6 copies | 0.5 s, 2.3 copies (16,384-row blocks) |
| panel, one numeric column, 500k rows | 0.42 s | 0.02 s, same bytes |
| walk, 8,000 units, T = 3 and T = 6, later covariates | 2.2 s, 16.8 s | 2.1 s, 13.3 s |
| walk, 8,000 units, T = 12, baseline covariates only | 101.6 s | 74.0 s |
| walk, 4,000 units, T = 12, later covariates | 99.8 s | 61.7 s |

The walk rows time the formula of part E. Estimates and standard errors agreed to 14 significant
digits or more in every pair, and each pair of walks made the same number of score calls. There is
no prototype of multinomial or `interactions > 1` fits; section 5's tests cover them.

Stress checks:

- 3,000 random Gaussian designs with column scales from 1e-6 to 1e6, exact and near collinearity
  (relative noise 1e-5 to 1e-14), constant and zero columns, and zero weights: no aliasing
  decision differed (`fuzz.py`).
- On near-collinear designs the fitted values differ from the present ones by at most 2.2e-3
  (median 1.2e-8). The present code differs from itself by as much, 3.2e-3 (median 1.5e-8), when the rows are put
  in another order. So such a fit has no more accurate digits to keep.
- The closed-form scale against the loop: relative difference of the mean 1e-15 on ordinary
  hazards, 2e-9 with `S` down to 1e-12, 5e-11 with cells of hazard one. Without the
  `S(k) = 0` term the last case is wrong by 93%, so that term needs its own test (`scale.py`).

## 4. Acceptance, fixed before the implementation

Baseline eccc61e2 against the candidate, alternating, one BLAS thread, an idle machine, three warm
fits per timed cell. Harness route: X166's `baseline_route.py`.

| part | cells | must hold |
| --- | --- | --- |
| A, B | `gcomp`, `ipw` at 100k x 100; ladder 10k, 30k, 300k | at most 4 designs at 100k and 300k; wall at 100k at most 0.7 of baseline; at 10k and 30k peak at most 1.05 and wall at most 1.0 of baseline |
| A, B | g-formula 20k x 20 and 5k x 100 | wall at most 0.6 of baseline; peak at most 1.05 of baseline |
| A | binomial and Gaussian `GLM` at 1,000 x 10 | one fit no slower than 1.2 of baseline or 1 ms, whichever is larger |
| C | 100k units x 5 nodes x 100 numeric columns | `from_long_panel` at most 0.4 of baseline; result bytes equal |
| D1 | every fitted, held-out and scikit-learn cell of the three guards | predicted over peak from 1.0 to 3.5; the factor the refusal states is the largest reading, rounded up to a quarter, and at most 3.5 |
| D2 | every fit and check cell | predicted over resident peak from 1.0 to 3.5 with the shared margin of 1.35. The upper limit applies to cells whose peak is above 64 MB, where allocator noise no longer sets the ratio. In every check cell 1.35 times each phase's prediction is also at least that phase's traced peak. `gcomp` and `ipw` at 300k x 100 run at `max_memory_bytes=15e9` |
| E | T = 12, both designs of section 3; T = 3 | T = 12 walk at most 0.8 of baseline on both; T = 3 no slower than 1.05 |

The implementation cannot move these numbers. A missed line is reported and goes to a plan
revision, except part E's, which drops part E.

**Agreement.** On every fixture, estimates and standard errors agree within 1e-9 relative and
influence curves within 1e-9 of their standard deviation. Aliasing, convergence flags, step counts,
support labels and refusals are equal.

- One numerical exemption, read from the baseline alone: when a fit's active weighted design,
  columns scaled to unit length, has a condition number above 1e3, its numbers agree within the
  larger of 1e-9 and ten times the baseline's own largest change over five row permutations with
  seeds 0 to 4. The permutation is of the rows inside each `GLM.fit` call. Folds, draws and every
  other step keep their units, because permuting a whole data set changes the split and moves a fit
  by far more than rounding. The curves solve normal equations, so the baseline misses 1e-9 against itself from
  about 2e3. Decisions get no exemption. The report lists every fixture that used it, with both
  numbers.
- One exemption for part E, for the mean scale of a target `(j, t)`: where the smallest survival on
  the risk set is under 1e-12, the closed form is compared with the same mean in 50-digit
  arithmetic, and must be at least as close as the loop. Step counts still have to be equal there. A
  count that differs stops part E and goes to a plan revision.

At 1M x 100 the widest history has about 411 one-hot columns, so one design is 3.3 GB and 3.2
designs are about 10.5 GB, over the audit's 8 GB line and within its 8-design line. X164-F6 closed
on the same reading for `SDR` (3.4 designs). The guard then turns the rest into a refusal.

## 5. Tests

- `test_glm.py`: `fit` against a dense reference written in the test (Gram-Schmidt, `lstsq`,
  Newton on the whole design) for the three families, weights with zeros, fewer rows than columns,
  aliased, constant and zero columns, `interactions=2`, and row counts of one block, one block plus
  one row and several blocks. Mutation controls that must fail: a dropped last block, `rcond` left
  at `None` on a design built to sit between the two cut-offs, a zero-weight row kept in the QR.
- Separation: the same designs still raise `DataError`. Which of the three messages appears can
  depend on rounding, so the test accepts any of them.
- `design_dot`, `design_tdot` and `score_residual` against the dense products, multinomial included.
- `test_sequential_baselines.py`: curves against the dense formula on exact laws, for a label, a
  clipped Gaussian, a policy, a survival, a competing-risk and a three-level node, with unequal
  weights. Mutations that must fail: observation weights for `w_fit` in the node score, no clip
  mask, the chain stopped after the first node, one policy level left out, one multinomial residual
  column left out. The factor `1 - Y_t` and `w_fit` inside the chain cannot be tested this way: the
  later slope is already zero on the rows they remove (`baselines.py:307-309`), so dropping them
  changes nothing.
- A count test: IPW with two regimens and three horizons builds its factors once.
- A traced-peak test: a 20k x 50 `gcomp` and `ipw` fit under 4 designs.
- `test_long_panel.py`: array path against the loop on shuffled rows, missing cells, `-0.0` and
  `0.0`, integer and boolean columns, two clashing units, and a value first recorded late.
- Walk: closed-form scale against the loop for J = 1 and 2, on ordinary and hazard-one cells, and
  against the 50-digit sum at near-zero survival. Mutation: drop the `S(k) = 0` term. J = 3,
  trimmed, bounded and multinode states still reach the loop.
- The golden walk (`test_hazard_walk_blocks.py`) pins the bits of the loop, and part E moves ten of
  its records. The golden file is not re-recorded. The golden comparisons run with the loop selected
  by a monkeypatch, so they keep pinning everything else in the walk. A new test runs every
  golden fixture both ways and asks for section 4's agreement. It needs no particular CPU, so it runs
  in CI, where the golden test may skip.
- Guard: the pattern of `test_structural_memory_guard.py`, preview parity included.

## 6. Studies, plots, assessment, docs

- **Studies.** None is added and none reruns: rounding is no reason under
  [When a study reruns](https://github.com/esbraun/cleverly-tmle/blob/main/docs/development/method-benchmarking.md#when-a-study-reruns).
  Before the PR, ten replicates of each study on a changed path run on both commits, as `eq-2bc/` did.
  The replicates run in every phase of the study, primary or property, whose count below is above
  zero, and the report gives each phase's count: `few_cluster_floor_tmle` and
  `refuter_calibration_band`, for example, call `GLM` in their property phase only. The gate is
  section 4's agreement on each replicate, not a verdict.
  - **Which studies.** The implementer runs one replicate of every registered study, property
    modules included, and counts `GLM.fit` calls and `_score_block` calls that take the closed form.
    A study with either count above zero is on the path. The next two points hold the list so far.
  - Part A: `sequential_baselines_study`, `parametric_gformula_study`,
    `structural_nested_mean_study`, `structural_nested_mean_repeated`, `snmm_clustered_thin`,
    `snmm_near_floor`, `blip_projection`, `blip_projection_ladder`, `survival_ctmle`,
    `clustered_in_sample_tmle`, `few_cluster_floor_tmle`, `few_cluster_floor_ltmle`,
    `few_cluster_floor_stacked`, `few_cluster_point_estimands`, `in_sample_design_width`,
    `in_sample_design_width_events`, `in_sample_design_width_longitudinal`,
    `inverse_weight_calibration_longitudinal`, `refuter_calibration_band`,
    `refuter_calibration_longitudinal`, `replicate_weight_ltmle`.
  - Part E, if it stays: `point_survival_hazard`, `point_survival_curve`,
    `point_survival_curve_crossfit`, `hazard_msm`, `hazard_mtp`, `hazard_time_varying`,
    `hazard_time_varying_multinode`, `survival_dr_tmle`, `survival_ctmle`,
    `eliminated_competing_events`. `hazard_multinode` keeps the loop, so it is the control: it
    runs its ten primary replicates whatever its counts, and must be bitwise equal.
  - **Class.** A study with both counts at zero is *unaffected*. Every other one *stands*: its last
    digits can move, and the paired agreement is the judgement. Each takes a row in
    `tests/canonical/recorded-before.md` and a **Recorded before** note in its method-evidence
    section, and the PR body lists it. A study that already has a row gets this change added to it. A
    study in `reruns-pending.md` (now `few_cluster_point_estimands`) takes no row, because the two
    ledgers exclude each other. A study that does not agree stops the part.
- **Plots, refutation, sensitivity.** Unchanged: no new estimator, engine, target, option or
  result field. The one new keyword, `max_memory_bytes=` on the three estimators, reaches refits
  the way it does for `LTMLE`; the sweep tests cover it.
- **Docs.** `sequential-baselines.md` (line 153 and "Assessment and run size"),
  `parametric-gformula.md` (the `TypeError` row at line 358 and "Assessment and run size"),
  `longitudinal-tmle.md` ("Memory", and line 4781), `scope-and-refusals.md:866`,
  `nuisance-learners.md` (`GLM` works by row blocks), `user-guide/settings.md:161`,
  `user-guide/longitudinal.md:284`, the method-evidence page of every
  study that stands, the run-time and memory guide, the structural and blip memory
  sections if their factors move, and `tests/docs_map.py` for the new module.

## 7. Order and shared files

One cleverly-tmle branch and one PR, a commit per part: A, B, C, E, then D1 and D2, whose constants
need the final peaks. Then the acceptance runs, implementation review, equivalence runs, docs review, PR.

- X140 (planned at the same time) works in `collaborative.py`, which imports two helpers from
  `glm.py`. This row keeps their names, signatures and decisions, and does not edit
  `collaborative.py`. If X140 also edits `methods.py` (the text on which engines have a guard) or
  `_memory_guard.py`, whoever merges second resolves it.
- The machine needs 16 GB and four cores. The 300k cells take about 25 minutes each on the
  baseline.

After the merge the row closes. Every memory chokepoint of `scope.md` is then under its line or owned
by another row (Deep LTMLE by X167). Two times stay long, and the close records them as residuals:

- `gcomp` and `ipw` at 100k x 100 should take about 270 s, over the audit's 2-minute overhead line.
  That time is the method's own model fits, which the audit counts as library time because the
  models are the library's. X166 judged 400 s usable.
- The hazard walk still grows as about T^3 to T^4. What is left is the number of walks and steps,
  which the method and the user's `step_size` set.

## 8. Open questions

None for Eric. Part E is decided by its floor.
