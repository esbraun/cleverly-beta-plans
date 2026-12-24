# X137 remaining parts: sequential baselines, g-formula, panel ingestion, hazard walk

Rev 1, 2026-12-24. Code cited at cleverly-tmle eccc61e2 (0.2.12). Scope: [scope.md](scope.md).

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
| C1 histories, 2 and 8 regimens (LTMLE, 10k x 100, traced) | 3.6 and 5.9 designs, 0.38 per extra regimen | closed by parts 1 to 4; under the 8-design line. Nothing to do |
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
2. A private iterator yields `(rows, active design)` for blocks of `max(4096, 4 P)` rows. The size
   depends on P only, so it does not vary with the machine or the budget.
3. **Aliasing.** The `R` factor of `sqrt(w) X` over rows of positive weight comes from a
   tall-skinny QR, as the existing `_active_columns_blocked` does, and `_gram_schmidt_keep` runs
   on `R`. The order, tolerance and rule stay. `_active_columns` and `_active_columns_blocked`
   keep their names and signatures: `collaborative.py:79` imports both, and X140 is planning in
   that file.
4. **Alias relation and Gaussian fit** are read from the same `R`. For the Gaussian fit the
   weighted target is the last column of the QR. `lstsq(rcond=None)` cuts singular values at
   `eps * max(M, N)`, and `R` has far fewer rows than the design, so `rcond` is passed as
   `eps * max(rows of the original call, columns)`. Without this the rank rule would change
   silently: the alias relation counts rows of positive weight, the Gaussian fit counts all rows.
5. **Newton** (binomial and multinomial) sums score and information over blocks. Start, step rule,
   separation check and errors stay.
6. `linear_predictor`, `information` and `outside_span` run by block.
7. Three block-wise methods replace whole `(n, P)` arrays at the callers: `score_residual(x, y, w)`
   (the row factor of the score), `design_dot(x, v)` and `design_tdot(x, u)`.
   `score_contributions` and `mean_jacobian` stay for callers that need the rows.

### B. The baselines' curves without `(n, P)` arrays

- `stacked_gcomp_curve` (`baselines.py:254`), label and rule nodes: with row slope `s` (the
  derivative of the mean, zero off risk and where the clip moved the prediction), the chain is
  `X'(w s)` and `X_later'(w f s_later (X p))`, and each curve term is `residual * (X p)`. A policy node
  sums the same products over its levels, one at a time.
- `_factor` and `_Means.__call__` (`baselines.py:503, 557`): `slope = -X'(r m)/n` and the term is
  `fit_weights * r * (X solve(I, slope))`, with `r` the unit-weight residual. The score-sum check
  of `_factor` stays, with its mass summed by block.
- `fit_ipw_cell` builds the factors once per regimen, cause and horizon (`baselines.py:654`),
  though they depend on the mechanism alone. `_run_baseline` (`estimator.py:4993`) builds them
  once and passes them in.
- g-formula `curve_blocks` (`gformula.py:928`) and `draw_score` use the block methods when the
  response is binomial or Gaussian; the multinomial path keeps its rows.

### C. `from_long_panel` without a Python loop

`_unit_level` (`panel.py:387`) handles a numeric column with array operations: sort once per call
of `from_long_panel`, take each unit's first recorded value, and flag a unit whose later
recorded value differs. Object columns keep the loop, because their equality can be user-defined
(`_same`), but reuse the sort. Values, error texts and the unit each error names stay the same.

### D. A memory guard for the three estimators

`SequentialGComputation`, `SequentialIPW` and `ParametricGFormula` have no guard, so at 1M rows a
fit can be killed rather than refused. They get one in a new module
`longitudinal/_baseline_memory.py`, on the pattern of `_structural_memory.py`: counts known
before any learner (n, nodes, widest history, regimens, cells, factors, and for the g-formula its
chunk tables and copies), constants fitted on a traced grid, the same default budget,
`max_memory_bytes=` and `LongitudinalMemoryError`. `planned_fits` refuses the same call and carries
the predicted bytes. The constants are fitted after parts A and B. The refusal text and `TypeError`
for `max_memory_bytes=` on these engines go (`methods.py:1559-1582`, `1670`).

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
`multinode`). Other states keep the loop. The scale only enters the relative score that stops the
walk. **Kept only if it earns its place:** section 4 gives the floor, and the part is dropped,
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
| walk, 8,000 units, T = 6, later covariates | 16.8 s | 13.6 s |
| walk, 8,000 units, T = 12, baseline covariates only | 101.6 s | 70.7 s |
| walk, 4,000 units, T = 12, later covariates | 99.8 s | 57.2 s |

The walk's T = 12 rows also include the loss change above, which adds nothing at T = 6. Estimates
and standard errors agreed to 14 significant digits or more in every pair, and each pair of walks
made the same number of score calls.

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
| A, B | `gcomp`, `ipw` at 100k x 100; ladder 10k, 30k, 300k | at most 4 designs at 100k and 300k; wall at 100k x 100 at most 0.7 of baseline |
| A, B | g-formula 20k x 20 and 5k x 100 | wall at most 0.6 of baseline; peak no higher than 1.05 of baseline |
| A | any `GLM` caller at 1,000 x 10 | one fit no slower than 1.2 of baseline or 1 ms, whichever is larger |
| C | 100k units x 5 nodes x 100 numeric columns | `from_long_panel` at most 0.4 of baseline; result bytes equal |
| D | traced grid, with a held-out half | predicted over peak between 1.2 and 3.5 on every cell; no cell that completes in 15 GB is refused at `max_memory_bytes=15e9` |
| E | T = 12, both designs, 8,000 units; T = 3 | T = 12 walk at most 0.8 of baseline on both; T = 3 no slower than 1.05 |

Numerical agreement on every fixture: estimates and standard errors within 1e-9 relative,
influence curves within 1e-9 of their standard deviation, and equal aliasing, convergence flags,
step counts, support labels and refusals. A fixture whose design is near collinear is compared with
ten times the baseline's own change under a row permutation instead.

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
- `design_dot`, `design_tdot` and `score_residual` against the dense products.
- `test_sequential_baselines.py`: curves against the dense formula on exact laws, for a label, a
  clipped Gaussian, a policy, a survival and a competing-risk node, unequal weights. Mutations:
  drop `fit_weights`, the clip mask, or the factor `1 - Y`.
- A count test: IPW with two regimens and three horizons builds its factors once.
- A traced-peak test: a 20k x 50 `gcomp` and `ipw` fit under 4 designs.
- `test_long_panel.py`: array path against the loop on shuffled rows, missing cells, `-0.0` and
  `0.0`, integer and boolean columns, two clashing units, and a value first recorded late.
- Walk: closed-form scale against the loop for J = 1 and 2, on ordinary, near-zero-survival and
  hazard-one cells; mutation: drop the `S(k) = 0` term. J = 3, trimmed, bounded and multinode
  states still reach the loop.
- Guard: the pattern of `test_structural_memory_guard.py`, preview parity included.

## 6. Studies, plots, assessment, docs

- **Studies.** None is added and none reruns. Before the PR, ten replicates of each registered
  study that fits a baseline, the g-formula or a one-step hazard walk run on both commits, as
  `eq-2bc/` did. Any verdict change, or a difference above section 4's tolerance, stops the part. A
  study with a difference within tolerance keeps its result.
- **Plots, refutation, sensitivity.** Unchanged: no new estimator, engine, target, option or
  result field. The one new keyword, `max_memory_bytes=` on the three estimators, reaches refits
  the way it does for `LTMLE`; the sweep tests cover it.
- **Docs.** `sequential-baselines.md` and `parametric-gformula.md` ("Assessment and run size": the
  guard and the peak), `longitudinal-tmle.md` ("Memory": which estimators are covered),
  `nuisance-learners.md` (`GLM` works by row blocks), the run-time and memory guide, and
  `tests/docs_map.py` for the new module. `docs/roadmap.md` if it lists X137.

## 7. Order and shared files

One cleverly-tmle branch and one PR, a commit per part: A, B, C, E, then D, whose constants need the
final peaks. Then the acceptance runs, implementation review, equivalence runs, docs review, PR.

- X140 (planned at the same time) works in `collaborative.py`, which imports two helpers from
  `glm.py`. This row keeps their names, signatures and decisions, and does not edit
  `collaborative.py`. If X140 also edits `methods.py` (the text on which engines have a guard) or
  `_memory_guard.py`, whoever merges second resolves it.
- The machine needs 16 GB and four cores. The 300k cells take about 25 minutes each on the
  baseline.

After the merge the row closes: every chokepoint of `scope.md` is then fixed, measured under its
line, or owned by another row.

## 8. Open questions

None for Eric. Part E is decided by its floor.
