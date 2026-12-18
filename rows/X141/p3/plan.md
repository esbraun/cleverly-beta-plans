# X141 part 3 plan: blip projection and SNMM memory

Rev 2, 2026-12-18. Code cited at cleverly-tmle main `aafe5f1d`. The files cited don't differ from
`f1be1d38`. Scope comes from two places:

- `../scope.md` chokepoint 3: the blip projection's stacked design.
- `../audit-evidence-X165.md`: SNMM and `BlipProjection` run no outer memory guard.

X165-F11 (history-design copies) was fixed by X137 (#1140) and is not in scope. Eric
2026-12-17: exact speedups only, and the docs state what remains. This is a comparison plan under
`external-review/scaling-assessment-2026-11-14/review-procedure.md`.

- Owner: the X141 thread.
- Reviews: Opus medium review agents of that thread.
- Plan review 1: `plan-review-1.md` (REVISE). This revision answers it; the table at the end maps
  each finding to its section.

Symbols:

| symbol | meaning |
| --- | --- |
| `n` | units |
| `T` | panel nodes |
| `k` | blip features of a node |
| `q_t` | components of node `t`'s pre-node stage: `slots * contrasts * k + k(k+1)/2` (`blip.py:534-545`) |
| `r_t <= q_t` | the components that are not constant (`active`, `_prefix.py:553`) |
| `K` | outer folds |
| `J` | workers |

The working model's cell weight is written `w_cell`, never `w`.

## 1. The problem, measured

### Routes without censoring

R0 on main `f1be1d38` (X145 harness, `rows/X165/probes/x165_routes.py`, 100,000 x 100, the
longitudinal family without censoring, L0 learners, 4 cores; tables in `evidence/`):

| route | wall | peak | peak above data, in designs | fits |
| --- | --- | --- | --- | --- |
| `BlipProjection` | 96 s | 1.73 GB | 2.80 | 450 |
| `StructuralNestedMean` | 69 s | 1.15 GB | 0.91 | 200 |

Without censoring, `BlipProjection` never runs the pre-node stage (`_prefixed`,
`blip.py:1433-1443`). The exceptions are `eliminate=`, whose eliminated events join the composite
`uncensored` (`data.py:3288-3310`), and the test-only `_prefix_always`.

The SNMM R0 time of 68.6 s differs from the 33 s in X165's table, which was measured at
`7f92b9e2`. Until C2 measures both commits on the same machine (section 6), this plan quotes
neither as a remaining time.

### Gap 1: no guard, or only a partial one

`StructuralNestedMean` predicts nothing before its learners (`structural.py:1552`).

`BlipProjection` has a partial guard. Each node's stage-A `LTMLE` (`blip.py:1392-1416`) has no
`max_memory_bytes`, so its own J2d check runs against the memory available
(`estimator.py:8584-8597`), node by node and mid-fit. By then the retention learners and the
earlier nodes' learners have already run. `BlipProjection.planned_fits` absorbs each node's
memory note (`blip.py:1905-1908`).

Three things are missing:

- no check of the blip's own arrays;
- no check before the first learner;
- no `max_memory_bytes`.

At 300k x 100, X165 saw `BlipProjection` pass 9.6 GB before X137's fix. The harness stopped it,
not the library.

### Gap 2: the stacked design (`_prefix.py:622`)

With censoring before node `t`, each earlier node `s` solves one logistic fluctuation over the
`r_t` active components. The design is `np.kron(I_r, 1_n)`: `D = 8 n r^2` bytes, an indicator
block per component.

`solve_fluctuation` (`iterative.py:715-778`) adds these on top of the design:

- the masked copy `fit_submodel.observed[mask]` (`:727`);
- `x * variance[:, None]` on every Newton iteration (`:1463`);
- `np.allclose(x, 0.0)` on the masked design (`:1445`);
- the `(N, r)` temporaries of `score_scale` and `score_columns` (`_score.py:148-156`,
  `iterative.py:719`, `:739`, `:744`);
- `absolute_score_weights`, which builds and keeps an `(n r, r)` array (`:777`,
  `_score.py:110-121`).

Probe `p3/copies.py` (n = 20,000, r = 20, D = 64 MB) measured:

- peak 2.75 D above the call's start, so 3.75 D counting the design;
- 0.85 D retained after the call: `absolute_score_weights`, which every `PrefixFit` keeps
  (`_prefix.py:641`, `:663`; `blip.py:1215`; `save()` at `blip.py:2698`).

This is an allocation bound and was not run at scale on main. At k = 8 (r up to 44) and 1M rows,
one copy is 15.5 GB. At 100k it is 1.55 GB, so about 5.8 GB per solve.

C2's paired censored cells measure it on main at 30k and 100k (section 6). The stacked inputs
`np.tile(loss)` and `np.tile(observed)` (`_prefix.py:624-634`) are O(n r) and become views
under the layout of section 2.

## 2. Theory of the stacked fluctuation

### Why the design is not needed

Row `(j, i)` of the stack carries component `j` of unit `i`, and its design row is `e_j`. So:

- `x @ eps` is `eps[j]`;
- `x' v` is the vector of per-component sums of `v`;
- the Hessian `x' diag(v) x` is diagonal, with the per-component sums of `v` on the diagonal.

Its off-diagonal products are exact zeros.

The joint Newton of `_newton_logistic` (`iterative.py:1426`) therefore needs no design. The
mirror keeps every joint rule:

- the gradient and Hessian sums;
- the joint backtracking line search on the summed quasi-likelihood;
- the inner gradient test against `total_weight`;
- `solve_fluctuation`'s outer loop: the relative score over all components, `score_scale`,
  `max_iter`, the break on `trace[-1] <= tol or (step_converged and max|step| <= tol)` (`:741`),
  `_classify` and `_warn`.

Separate per-component solves would not do. The line search and the stopping rules are joint, so
iteration counts and the reported failure can differ.

### Layout

The stack is held as C-ordered `(r, n)` arrays:

- outcome and current value;
- their masked forms `(r, n_obs)`, taken once per solve with `[:, mask]`.

`loss` and `mask` stay `(n,)` and broadcast. There is no `np.tile` and no index of each row's
component. A masked `(r, n_obs)` array, ravelled, is the kron path's masked stacked vector in the
same order. So `quasi_loglik`, and any other reduction the kron path takes over that flat vector,
runs on the same doubles in the same order.

### Exactness

These parts are identical code paths on identical inputs:

- The step uses `_solve_step` itself, on the `r x r` matrix `np.diag(h)`. Its `pinv` fallback on
  an exact zero pivot (`iterative.py:1496-1504`) and its non-finite exits behave the same.
- `NewtonDetail.observe` is called on the same `r x r` Hessian. So `hessian_condition`,
  `epsilon_std_error` and the sticky `singular_hessian` failure (`:170-186`) come from the same
  code.
- The line search's trial point `offset + eps[j]` equals `offset + x @ eps` exactly on the
  indicator design.

The only arithmetic that differs is in two places:

- the per-component sums of the gradient and the Hessian diagonal (`np.sum(axis=1)` in place of
  BLAS `x' v`);
- the per-component sums that `score_columns` and `score_scale` reduce.

Those agree to rounding. Iteration counts, convergence flags and failure labels match except on a
near tie (section 5).

### Branches the mirror must reproduce

Each is a test fixture in section 4:

- inner `max_iter` 50 and `tol=min(tol, 1e-12)`;
- `total_weight = sum over stacked observed rows of loss`, which is `r * sum(loss[mask])`;
- the early returns on an all-zero design (`np.allclose`) and on `total_weight <= 0`;
- the `ValueError` when no row is observed;
- every stacked row moves, observed or not. `apply_logistic` moves all `n r` values, and rows
  censored but at risk read the moved values (`_prefix.py:638-640`);
- the score is a mean over `N = n r` stacked rows, as `score_columns` computes it;
- the `ConvergenceWarning` text, through the same `_warn`.

### The retained field (plan review B1)

The stacked solve returns its `Fluctuation` with `absolute_score_weights=None`.

No consumer reads the field on a pre-node fluctuation:

- `score_report` reads `.score` and `.converged` (`blip.py:2616-2626`).
- `assessment.py:4232` and `positivity.py:1177` read point fits' `result.fluctuations`, with
  `getattr(..., None)`.
- `validate_score_loads` handles `None`.

The `iterative.py:503-509` docstring changes from "`None` only on a fluctuation built by hand" to
"also on the pre-node stage's stacked solves, whose loads no report reads". Every other field is
kept and equal. A test checks that a `PrefixFit`'s retained bytes have no `r^2` term (section 4).
`save()` then writes a smaller object, which the release notes say.

### Alternatives considered

- **A `scipy.sparse` design through `solve_fluctuation`.** It fails on `np.allclose(x, 0.0)` and
  on the dense broadcasts (`x * variance[:, None]`). It would also still hold the `(N, r)` score
  temporaries.
- **statsmodels or scikit-learn logistic fits per component.** These are separate solves, with the
  problems above, and their stopping differs from the library's.
- **A `solve_fluctuation` that takes a design object.** It would touch every fluctuation route for
  one caller. The mirror is local to the one reachable route: `target_prefix` passes only `alpha`,
  `max_iter` and `tol`, and `BlipProjection` exposes no other fluctuation setting
  (`blip.py:921-952`).

## 3. Code

### Stacked fluctuation

New module `fluctuation/_stacked.py`; it joins `tests/docs_map.py`.

It provides `solve_stacked(outcome, initial, loss, observed, names, *, alpha, max_iter, tol)`:

- `outcome` and `initial` are `(r, n)`;
- `loss` and `observed` are `(n,)`;
- it returns a `Fluctuation` whose `targeted` and `carried` hold the stacked `(r n,)` values, as
  the kron path's do. The `np.split` in `target_prefix` is then unchanged.

`target_prefix` calls it in place of the kron design. Nothing else changes.

### Guards

`BlipProjection` and `StructuralNestedMean` gain `max_memory_bytes: int | None = None`. It has
LTMLE's meaning: `None` reads the memory available. It is checked by `check_max_memory_bytes` and
copied by `_template`, so a refit inherits it.

Each gets a preflight that refuses with `LongitudinalMemoryError` when the prediction exceeds the
budget. `planned_fits` reports the same figure as a note.

#### `BlipProjection`: a composed prediction

The blip's prediction is composed from parts, not fitted as a new end-to-end family. This answers
plan review M1.

Stage A of node `t` is predicted by the shipped `ltmle` family. The guard calls
`_memory_guard.fit_counts` on node `t`'s stage-A estimator and sub-panel, with the counts its
`_preflight` resolves (plans = the node's levels, its horizons, msm on). It takes the draw and
worker parts before `MARGIN`, written `A_t`. Those constants are already calibrated and pinned.

Only the blip's own arrays get new constants, in units of `8 n`.

`R_t`, what is resident while node `t` fits:

| term | count | what it holds |
| --- | --- | --- |
| `ret` | `(t_max - 1) * (1 + causes)` | the retention factors |
| `kept` | over earlier prefixed nodes `s < t`: `(K (s - 1) + 2 (s - 1) + 2) q_s` | each earlier `PrefixFit`: `fold_initial`, `initial`, `targeted`, `curve`, `target` |
| `pieces` | `sum over s < t of q_s` | each earlier node's `phi`, `curve` and pieces |
| `slim` | `sum over s < t of levels_s * horizons_s` | each earlier node's slim fit |

The `kept` term is the one that grows: about 3.5 GB per earlier node at K = 10, 1M rows,
q = 44.

`P_t`, the pre-node stage of node `t` (0 when `t` is not prefixed):

| term | count | what it holds |
| --- | --- | --- |
| `fold` | `(K + 2)(t - 1) q_t` | `fold_initial`, `initial` and `targeted` while they are built |
| `stack` | `r_t`, with `r_t` taken as `q_t` before the learners | the stacked vectors of one solve |
| `jobs` | `min(J, K) q_t` | each fold worker's target copy |
| `msm` | `levels_t * horizons_t * q_t` | the stage-A projection design, which the `ltmle` constants measured only at few terms |

At `J > 1` the fold workers add the shared worker baseline (`WORKER_BYTES`, `HELPER_BYTES`, as
`map_parallel` spawns) and one panel copy each. The call is

    MARGIN * ( max over t of [ max(A_t + 8 n c_msm msm_t, 8 n P_t) + 8 n R_t ] + workers )

Two choices are fixed before the calibration runs:

- `MARGIN` is re-measured on these cells (section 3, calibration). If their worst resident-set
  over traced-prediction ratio exceeds 1.35, the blip family uses its own measured margin.
- The in-range predicate is the conjunction of two parts:
  - the `ltmle` predicate on every node's stage-A counts;
  - the blip's own `BLIP_RANGE` over `n`, `T`, `k`, `K`, `J`, levels, horizons, causes, censored,
    eliminate.

  A fit outside it is refused or admitted with the extrapolation clause, as J2d does
  (`outside_range`).

#### `StructuralNestedMean`: its own small family

Modelled on `SELECTION` (`_memory_guard.py:2783`), with one draw being
`8 n * sum of c_j x_j + c0` over these counts:

| term | count |
| --- | --- |
| `T` | per node |
| `p` | the widest history design |
| `MZ` | the `m` and `z_res` columns `_build_stage` builds over the pairs `t <= j` (`structural.py:552-604`, `:643-648`), read from the node layout before any learner |
| `KT` | per fold and node, the fold predictions |
| `levels` | treatment levels |

The whole call is

    MARGIN * (repeats * draw_resident + draw + workers)

where:

- `draw_resident` is the part a kept `StructuralRepeat` holds (`structural.py:1662-1690`);
- `workers` is the shared worker baseline at `n_jobs > 1`.

`keep_learners=True` keeps the fitted fold learners. Their own memory is a learner's working
memory, so it is not counted, as in J2d. The calibration has a `keep_learners` cell with the L0
learners, and the docs say so. Its range is `STRUCTURAL_RANGE`.

#### Where each guard runs (plan review M2)

**`BlipProjection.fit`**, in this order:

1. `_declare`, `_evaluate`, folds, `classify_blip_fit`.
2. A new pre-pass. For each declared node, one at a time, it builds that node's stage-A estimator
   and sub-panel (`_node_estimator`) and runs the stage-A `_preflight`. That fires every
   declaration refusal that today fires inside `_fit_node`, and resolves the counts for `A_t`. The
   sub-panel is freed before the next node's is built, as `_plan_prepared` already does.
3. The guard.
4. `fit_prefix_retention`.

The one refusal that fires inside a backward pass (a cell whose followers all hold one outcome
value) stays where it is.

The inner LTMLE's own check is turned off: `inner._check_memory = False` in `_node_estimator`,
the precedent at `estimator.py:10269`. Two consequences:

- An explicit `max_memory_bytes` on `BlipProjection` governs the whole call, and no node is
  refused mid-fit against the memory available.
- `planned_fits` reports one blip note in place of the per-node notes. With the check off, the
  inner preview carries no memory note (`estimator.py:8962`); a test checks this.

**`StructuralNestedMean.fit`**: after `classify_structural_fit` (`structural.py:1651`), and so
after the design refusals and `_draws` (the fold floors). The guard comes before the first
`_fit_draw` (`:1670`).

**Nested refits.** `refit`, `truncation_report` and `assess` run a full fit of the same size, so
the guard runs there too, with the budget `_template` copied. SNMM's repeats are draws inside one
fit, and the `repeats` term counts them. Neither estimator has a bootstrap.

### Calibration (plan review M3)

Programs live in a new directory, `tests/diagnostics/x141_p3_memory/`, following X169-F2
(`tests/diagnostics/x169_f2_memory/`). The constants are fitted, not copied, and J2d's
`generate.py` is not involved.

| file | role |
| --- | --- |
| `cases.py` | the cell lists below |
| `run.py` | runs one cell in a fresh process, traced or resident-set, and writes a record |
| `fit.py` | the linear program: the unmargined prediction covers every traced peak, and the margined prediction covers every resident-set peak |
| `ratios.py` | prints prediction over peak for every cell |

The records are committed as `blip.jsonl` and `structural.jsonl`. They become the `RECORDS` of two
new guard test modules, which refit and pin the constants.

The calibration runs on the candidate commit, after the stacked solver lands. The learners are
L0: logistic and linear.

**`BlipProjection` centre.** 3 nodes, all declared, binary treatment, history width 10, k = 4,
one slot and one contrast, K = 5, censoring, J = 1.

| set | cells | count |
| --- | --- | --- |
| fitted grid | `n` in {5k, 20k, 100k} x k in {2, 4, 8} x censoring {no, yes} | 18 |
| one at a time, each at the three `n` | T = 2; width 100; K = 2; three treatment levels (two contrasts); a survival outcome with horizons {2, 3} (two slots); `eliminate=` one competing cause with no censoring column; J = 2; J = 4 | 24 |
| resident-set reruns | centre and k = 8 at the three `n`; J = 4 at 20k and 100k | 8 |
| checked extensions (not fitted; must meet `peak <= prediction <= FACTOR * peak`) | T = 5 at 20k; k = 8 with width 100 at 100k; centre with k = 8 at 300k | 3 |

**`StructuralNestedMean` centre.** 3 nodes, width 10, one feature per node, binary, repeats 1,
K = 5, J = 1.

| set | cells | count |
| --- | --- | --- |
| fitted, each at `n` in {5k, 20k, 100k} | centre; T = 5; width 100; 4 features per node; three levels; repeats 3; K = 2; `keep_learners=True`; J = 2; J = 4 | 30 |
| resident-set reruns | centre and repeats 3 at the three `n` | 6 |
| checked | centre at 300k; T = 8 at 20k | 2 |

**What the range reports outside the grid.** For blip: k > 8, more than three levels, more than
two curve slots, more than three causes, J > 4, `n` > 100k. For SNMM: J > 4, more than four
features per node, repeats > 3. Each is reported as an extrapolation.

**Cost and placement.** Main's R0 timings, scaled by 2 to 3 for tracing, put the 113 cells at
about 6 CPU-hours. Placement:

- The pilot runs first: the centre at 20k for each estimator, traced and resident-set.
- Cells run 3 at a time with one BLAS thread each, and the J = 4 cells alone, on the 4-core,
  15 GB container that `../p2/evidence/environment.md` describes.
- These are diagnostic records, not a validation study, so this thread runs them, as X137 part 3
  ran its 101 refit cells.
- If the pilot puts the total above 8 CPU-hours, the cells go to a runner brief instead.

## 4. Tests

### Stacked solver (`tests/unit/test_prefix_stacked.py`)

Against `solve_fluctuation` on the kron design, at small `n`:

- `epsilon`, the targeted values, the trace, `score`, `score_initial`, `score_scale`, `loglik`,
  `hessian_condition` and `epsilon_std_error`, within a stated rounding bound;
- exactly equal: `names`, `method`, `n_iter`, `failure`, `converged`, `n_solver_calls`;
- `absolute_score_weights` is `None`.

The fixtures cover every branch:

- unequal weights and unobserved rows;
- a constant component, which is dropped;
- outcomes at 0 and 1;
- a backtracking step;
- each `_classify` label, with the warning text: separation, bounds pinned, line search exhausted,
  maximum iterations, singular Hessian. The last comes from a component whose variance
  underflows;
- an exact zero pivot (the `pinv` route);
- `total_weight` 0;
- no observed row (the `ValueError`).

### Mutations

Each mutation has a fixture where it changes the answer:

- separate per-component line searches;
- a per-component stopping rule;
- the Hessian's diagonal from another component;
- a dropped weight;
- the observed mask ignored;
- only observed rows moved;
- the score divided by `n` in place of `n r`. This leaves the stopping unchanged but moves
  `score_report`.

### Memory witnesses

- The stacked solver's traced peak at two `r` values (10, 40) on one fixture is linear in `r`;
  the kron path's is quadratic. The increment is bounded, under the per-test limit.
- A `PrefixFit`'s retained bytes have no `r^2` term.

### Guards (`tests/unit/test_blip_memory_guard.py`, `tests/unit/test_structural_memory_guard.py`)

- Refuse before any learner above the prediction (a spy on the first learner fit); admit below.
- The refusal names `max_memory_bytes=`, and its count clause names features, components and
  nodes (`_described`).
- `planned_fits` agrees with the guard.
- A fit that is both over budget and refused at the last node's stage-A preflight raises the
  capability refusal, not the memory one.
- The inner LTMLE check is off: an explicit budget above the memory available is not refused
  mid-fit.
- The refit of `RECORDS` reproduces the pinned constants. Every fitted and checked cell meets
  `peak <= prediction <= FACTOR * peak`.

### Tiers

The new modules join `tests/tiers.py` (library tier) and stay within `tests/ci-budget.json`. The
witnesses run under the per-test memory gate (`tests/memory_budget.py`).

## 5. C1: equivalence

These studies run the censored pre-node stage:

- `blip_projection` scenes `q_cf` (law Q, n 16,000), `d_pi` and `d_r` (law Q, n 4,000), and
  `n_sl` (law N, n 4,000). The reporting scenes `l_1000` and `l_2000` read `n_sl`'s fit.
- `blip_projection_ladder` (law N).

These do not reach it, and need no C1:

- `c_pre`, which patches `_censored_before`;
- laws P, K and V, which censor only from node 2 with nodes 1-2 declared;
- S and P0, which have no censoring;
- the four SNMM studies, which see only the guard. The guard is a refusal before computation and
  moves no result.

**The run.** One pin. The first 100 replicates of each of `q_cf`, `d_pi`, `d_r` and `n_sl`, and
of the ladder's primary rung.

A hook runs the kron path beside the stacked one on every `target_prefix` solve. It compares
`epsilon`, the targeted values, estimates, standard errors and intervals under a calibrated
rule: 4 times the larger of the kron path's gap against itself with the component order permuted,
and `1e-12` relative, as in part 2's C1.

`n_iter`, `converged` and `failure` must match exactly, except on a near tie. A near tie is one
of these, at the kron path's stopping iteration:

- the relative score within a factor `1 +/- 1e-8` of `tol`;
- `max|step|` within that band of `tol`;
- the inner gradient test within `1e-8` relative of `min(tol, 1e-12) * total_weight`.

A near tie is recorded with its statistic. Any other mismatch fails C1, and the PR waits for a
fix.

The cost comes from `smoke_keys` timings in the C1 brief, expected under 10 CPU-hours. A Sonnet
medium runner runs it under the C1 design review.

## 6. C2: measurements

**Machine.** The 4-core, 15 GB cloud container. One BLAS thread, fresh process per run, `VmHWM`.

**Time protocol.**

1. A pilot: 1 pair at 30k, k = 4.
2. Then 5 pairs per paired cell, alternating which commit runs first.
3. Summary: median ratio (candidate over main) and the range.

**Prefix-phase peak.** The C2 script resets `tracemalloc`'s peak before each `target_prefix` call
and reads it after. It records the largest per node, on both commits.

Before the runs, `c2-predictions.md` records:

- main's phase peak, from the copy count (about `3.75 D + 0.85 D` at the widest node);
- the candidate's, as `c * 8 n r` with `c` read from the section 4 witness.

The censored layout is the centre of section 3: 3 nodes, width 10, K = 5.

| cell | runs | bar |
| --- | --- | --- |
| censored, k = 4 and 8, `n` 30k and 100k | paired | median time ratio <= 1.0 with every pair <= 1.15; whole-fit `VmHWM` candidate <= main; prefix-phase peak <= 50% of main's at k = 4 and <= 25% at k = 8 |
| censored, k = 8, 300k | candidate only; main's allocation bound recorded (4.6 GB per design copy) | completes; `peak <= prediction <= FACTOR * peak` |
| censored, k = 8, 1M | candidate only, if the guard predicts at most 13 GB; otherwise K = 2, then k = 4, chosen before the run from the prediction and recorded | completes; `peak <= prediction <= FACTOR * peak`, with the extrapolation clause expected (`n` past 100k); main's allocation bound recorded (15.5 GB per copy) |
| R0 blip and SNMM (100k x 100, no censoring) | paired | median time ratio within `[0.9, 1.1]`; `VmHWM` within 5% (guard only) |
| SNMM R0 | once each on main `f1be1d38` and on `7f92b9e2` | settles nit n3 before a time is quoted |

## 7. Docs

- `docs/technical-reference/longitudinal-tmle.md` ("Memory"): the blip's composed prediction and
  the SNMM family, with their counts, ranges and evidence.
- `docs/technical-reference/scope-and-refusals.md`: "The longitudinal memory guard"
  (l.802-811: the message template and its count list) and l.840 (every estimator that takes a
  budget).
- `methods.py:1554`, the text of `memory_budget_refusal`.
- The `_memory_guard.py` module docstring.
- `docs/technical-reference/blip-projections.md` (the memory paragraph near l.128) and
  `structural-dynamic-effects.md`.
- `docs/user-guide/longitudinal.md:283`.
- `run-time-and-memory.md` and `settings.md`: the keyword for both estimators and the C2 times.
- Release notes, including that `prefix_fits` no longer hold `absolute_score_weights`.

Study `modules=` lists change only if a study regenerates. C1 expects none. If one does, it adds
`fluctuation/_stacked.py`. `src/` modules are not gated.

## 8. Order

1. Plan review 2 (Opus medium).
2. Stacked solver, its tests and mutations; implementation review.
3. Guard code and its tests, with placeholder constants; calibration pilot, then the cells; the
   fit; constants pinned; implementation review.
4. Docs; C2 predictions, then C2; C1 design review, brief and runs; PR.

Rollback: revert the PR. No study artifact changes unless C1 shows a moved key.

## Plan review 1: where each finding is answered

| finding | section |
| --- | --- |
| B1 | 2, "The retained field"; 4 |
| M1 | 1, Gap 1; 3, composed prediction and the inner check off |
| M2 | 3, "Where each guard runs"; 4, guard tests |
| M3 | 3, Calibration |
| M4 | 1, Gap 2; 6 |
| M5 | 5 |
| m1 | 1, Gap 2 |
| m2 | symbols |
| m3 | 2, branches; 4 |
| m4 | 2, Exactness, where the claim is dropped |
| m5 | 2, Layout and Alternatives |
| m6 | 7 |
| m7 | 3, Nested refits |
| m8 | 4, Tiers; the header names the owner |
| n1 | `w_cell` |
| n2 | 1, "allocation bound" |
| n3 | 1; 6 |
| n4 | 7 |
| n5 | 2, B1; 7 |
