# X141 part 3 plan: blip projection and SNMM memory

Rev 3.1, 2026-12-18. Code cited at cleverly-tmle main `aafe5f1d`. The files cited don't differ from
`f1be1d38`. Scope comes from two places:

- `../scope.md` chokepoint 3: the blip projection's stacked design.
- `../audit-evidence-X165.md`: SNMM and `BlipProjection` run no outer memory guard.

X165-F11 (history-design copies) was fixed by X137 (#1140) and is not in scope. Eric
2026-12-17: exact speedups only, and the docs state what remains. This is a comparison plan under
`external-review/scaling-assessment-2026-11-14/review-procedure.md`.

- Owner: the X141 thread.
- Reviews: Opus medium review agents of that thread.
- Plan review 1: `plan-review-1.md` (REVISE), answered in rev 2.
- Plan review 2: `plan-review-2.md` (REVISE), answered in rev 3.
- Plan review 3: `plan-review-3.md` (REVISE, text fixes only), answered in rev 3.1.
- The tables at the end map each finding to its section.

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

R0 on main `f1be1d38` (X145 harness, `external-review/library-audit-2026-12-06/evidence/X165/probes/x165_routes.py`, 100,000 x 100, the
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

`mask` stays `(n,)`. A masked `(r, n_obs)` array, ravelled, is the kron path's masked stacked
vector in the same order: plan review 2 checked it.

NumPy reduces a 2-D array row by row, so a 2-D sum is not the flat sum. Plan review 2 found
mismatches in 15 of 50 trials for `quasi_loglik` and 18 of 50 for `total_weight`. So every
reduction that the kron path takes over the flat masked vector runs on the same flat vector:

- `quasi_loglik` gets the ravelled C-contiguous views of `y` and `p`.
- `quasi_loglik` and the inner Newton weights get a materialized flat weight
  `np.tile(loss[mask], r)`, which is O(n r).
- `total_weight` is the sum of that flat weight, not `r * sum(loss[mask])`.

The kron path's `score_columns` and `score_scale` are sequential reductions over the stacked
rows. On the `(r, n)` layout, `np.cumsum(c, axis=1)[:, -1]` reproduces each component's
sequential sum bit for bit (plan review 2: 0 mismatches in 50). The mean then divides by
`N = n r`, as the kron path does.

### Exactness

These parts are identical code paths on identical inputs:

- The step uses `_solve_step` itself, on the `r x r` matrix `np.diag(h)`. Its `pinv` fallback on
  an exact zero pivot (`iterative.py:1496-1504`) and its non-finite exits behave the same.
- `NewtonDetail.observe` is called on the same `r x r` Hessian. So `hessian_condition`,
  `epsilon_std_error` and the sticky `singular_hessian` failure (`:170-186`) come from the same
  code.
- The line search's trial point `offset + eps[j]` equals `offset + x @ eps` exactly on the
  indicator design.
- `quasi_loglik`, `total_weight`, `score_columns` and `score_scale` reduce the same doubles in the
  same order, as the Layout section sets out.

Only one piece of arithmetic differs: the per-component sums of the gradient and of the Hessian
diagonal, `np.sum(axis=1)` in place of BLAS `x' v`. They agree to rounding. Iteration counts,
convergence flags and failure labels match except on a near tie (section 5).

### Branches the mirror must reproduce

Each is a test fixture in section 4:

- inner `max_iter` 50 and `tol=min(tol, 1e-12)`;
- `total_weight`, the sum of the flat masked weight (section 2, Layout);
- the early return on `total_weight <= 0`. The all-zero design return cannot be reached:
  `target_prefix` solves only under `if active` and `solve_fluctuation` requires `mask.any()`
  (`_prefix.py:614`, `iterative.py:701`). So the mirror asserts both preconditions instead;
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

#### `BlipProjection`: its own family, built phase by phase

Rev 2 composed the prediction from the shipped `ltmle` constants. Plan review 2 (B1) showed that
stage A lies outside the `ltmle` calibration:

- it is censored at every prefixed node;
- the last node's sub-panel has one node;
- it may have three levels;
- it runs `_fold_first=True` (`blip.py:1429`), which keeps per-slot fold-first arrays
  (`msm.py:837-840`, `sequential.py:6231-6270`).

The `ltmle` draw underpredicts stage A there by a factor of 1.18 to 1.67. So `BlipProjection`
gets its own family. The `ltmle` draw enters only as a covariate (`D_t`, below), and the fit sets
its multiplier.

**Counts.** These are read before any learner, by one helper that the guard and `planned_fits`
share:

- `n`, the units, and `n_t`, the rows at node `t`;
- `T`, the panel nodes;
- `K`, the folds;
- `J`, the workers;
- `L_t`, the levels;
- `H_t`, the slots (curve horizons times causes, 1 at the end of the study);
- `k_t`, the features;
- `q_t`, the components;
- the width;
- the causes;
- whether the fit is censored and whether it eliminates;
- `D_t = draw_bytes(fit_counts(stage-A estimator of t, sub-panel of t)) / 8n`, the shipped
  `ltmle` draw of node `t`'s stage A. It is taken as a count, so its family range does not apply.

**Phases.** The fit is a sequence of phases (`blip.py:1132-1225`). The peak is the largest phase
plus what is resident when it runs. Each array the code holds maps to one term, in units of
`8 n`; `r_s` is taken as `q_s` before the learners. The terms below were measured by plan review
2's probe (`p3r2/prefprobe.py`).

Entry, resident throughout:

| term | count | arrays |
| --- | --- | --- |
| `E_phi` | `sum over t of (n_t / n) (L_t H_t k_t + 1)` | `phis`, `node_weights` (`_evaluate`) |
| `E_ret` | `(t_max - 1)(1 + causes)` when prefixed | the retention factors |

Resident from earlier nodes `s < t`, written `R_t`:

| term | count | arrays |
| --- | --- | --- |
| `R_slim` | `sum over s < t of D_s` | each slim fit: the whole stage-A result minus `data` (`msm_fits`, steps, mechanism, replay recipe, MSM design, curves). Measured 0.55 to 0.77 of `D_s`. |
| `R_pref` | `sum over prefixed s < t of ((K + 2)(s - 1) + 2) q_s + (s - 1) r_s` | each `PrefixFit`: `fold_initial`, `initial`, `targeted`, `target`, `curve`, and each kept `Fluctuation.targeted` (`(s - 1) r_s`). `outcomes`, `pool` and `jobs` are locals of `target_prefix`, freed when it returns. With B1's `None` there is no `absolute_score_weights`. Plan review 3 reconciled this with the probe's 81 units. |
| `R_piece` | `sum over s < t of (n_s / n)(2 + H_s C_s k_s)` (C the contrasts) | each `_NodePieces`: the curve, kappa and coefficients |

Phase A_t, the stage-A fit of node `t`:

| term | count | arrays |
| --- | --- | --- |
| `A_draw` | `D_t` | the stage-A recursion and its learners' predictions |
| `A_ff` | `(n_t / n) K L_t H_t` | the fold-first arrays per slot and fold |
| `A_msm` | `(n_t / n) L_t^2 k_t H_t^2` | `_node_design`'s `L_t H_t` cells, each `(n_t, L_t k_t H_t)` (`blip.py:486-507`) |

Phase P_t, the pre-node stage of node `t` (prefixed nodes only). Its entry-resident part `P_res`:

| term | count | arrays |
| --- | --- | --- |
| `P_cur` | `D_t` | the current node's un-slimmed stage-A result: it is slimmed only after `_read_node` (`blip.py:1176-1191`) |
| `P_slot` | `(n_t / n)(K + 2) L_t H_t` | `_slot_values`: raw, residual and fold-first values (`blip.py:650-690`) |
| `P_tgt` | `(n_t / n)(K + 1) q_t` | `targeted` and `fold_targets` |

The part `target_prefix` builds, `P_run`:

| term | count | arrays |
| --- | --- | --- |
| `P_pool` | `(K + 1) q_t` | `pool` (`_prefix.py:547-549`) |
| `P_jobs` | `K q_t` | the K `(n, q)` targets of `jobs`, all built before `map_parallel` (`:566-571`) |
| `P_fold` | `2 K (t - 1) q_t` | `outcomes` and the stacked `fold_initial`, both alive (`:572-580`) |
| `P_node` | `2 (t - 1) q_t` | `initial` and `targeted` |
| `P_stack` | `13 q_t` | one stacked solve's peak above its inputs, about 13 `(r, n)` vectors (implementation review 1, minor 3) |
| `P_flu` | `(t - 1) q_t` | each earlier node's `Fluctuation.targeted`, held while the stage runs |
| `P_tmp` | `q_t` | the per-node `np.where` temporaries and the curve loop's (`_prefix.py:597-660`) |

The retention phase (`fit_prefix_retention`, before node 1) is its own phase: `E` plus `ret_fit` per
retention node and fold, a fitted term in `(t_max - 1) K`.

Final phase F: `_estimates`, `NodeFits` and the result.

| term | count | arrays |
| --- | --- | --- |
| `F_curve` | `sum over t of H_t C_t k_t` | the estimates' curves |
| `F_band` | `band_bytes` of the joint covariance, as J2d (`_memory_guard.py:1805-1826`) | the simultaneous band. `simultaneous=True` is the default (`blip.py:944`). |

**The call.**

    MARGIN * ( E + max( max_t [R_t + max(A_t, P_res,t + P_run,t)], R_T+1 + F ) + workers )

Two parts are added outside the phases:

- `workers`: at `J > 1`, the fold workers of `target_prefix` and of stage A. The phases run one
  after another, so `workers` is the largest over phases (not a sum) of `min(J, K)` times that
  phase's fitted per-worker share, plus the shared baseline (`WORKER_BYTES`, `HELPER_BYTES`), as
  `WORKER_SHARE` does.
- `MARGIN`: re-measured on these cells. If their worst resident-set over traced-prediction ratio
  exceeds 1.35, the family uses its own measured margin.

Each term has a fitted non-negative constant. A term the linear program sets to 0 is recorded
with its phase measurement.

**In range.** The predicate is `BLIP_RANGE` alone: the fitted bounds of every count above
(`n`, `T`, `K`, `J`, width, `L`, `H`, `k`, causes, censored, eliminate), derived by `fit.py` from
the records. `ltmle`'s `FITTED` is not consulted.

#### `StructuralNestedMean`: its own small family

Modelled on `SELECTION` (`_memory_guard.py:2783`). One draw is `8 n * sum of c_j x_j + c0` over
these counts:

| term | count | arrays |
| --- | --- | --- |
| `T` | nodes | per-node vectors |
| `p` | the widest history design | one design copy |
| `MZ` | the `m` and `z_res` columns that `_build_stage` builds over the pairs `t <= j` (`structural.py:552-604`, `:643-648`) | read from the node layout before any learner |
| `KT` | folds x nodes | the fold predictions |
| `levels` | treatment levels | |
| `Rg` | declared static regimens `R` (up to `2^T`) | each regimen's level curve and two estimate curves (`structural.py:2620-2634`) |
| `Rp` | `sum over t of p_t` | `_regimen_inputs`' `n x p_t` per node, for one regimen at a time (`structural.py:768-806`, `:2619-2622`) |

The whole call is

    MARGIN * (repeats * draw_resident + draw + band + workers)

where:

- `draw_resident` is what a kept `StructuralRepeat` holds (`structural.py:1662-1690`);
- `band` is `band_bytes`, because `simultaneous=True` is the default (`structural.py:1469`);
- `workers` is a fitted per-worker share plus the shared baseline at `n_jobs > 1`.

`keep_learners=True` keeps the fitted fold learners. Their own memory is a learner's working
memory, so it is not counted, as in J2d. The calibration has a `keep_learners` cell with the L0
learners, and the docs say so.

A continuous treatment (a dose, `continuous_treatment=`) gets one calibration cell. If its terms
do not cover that cell, the dose is reported outside the range. `STRUCTURAL_RANGE` is the fitted
bounds of every count.

#### Where each guard runs (plan review M2)

**`BlipProjection.fit`**, in this order:

1. `_declare`, `_evaluate`, folds, `classify_blip_fit`.
2. A new pre-pass. For each declared node, one at a time, it does three things:
   - builds that node's stage-A estimator and sub-panel (`_node_estimator`);
   - runs the stage-A `_preflight` with `preview=False`, inside `_at_node`, so each refusal's
     message names its node as it does today;
   - records the node's counts through the shared count helper, because with the inner check off
     `_preflight` computes no counts (`estimator.py:8582-8597`).

   That fires every declaration refusal that today fires inside `_fit_node`. The pre-pass reads
   the declared weight without kappa, as `_plan_prepared` does (`blip.py:1888-1891`). Kappa is
   finite and positive and reaches only the working model's loss weight, so no declaration
   refusal reads it. The sub-panel is freed before the next node's is built.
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

**Cost of the pre-pass.** With the default learners, each node's sub-panel is built three times:
in the cost check's preview (`_cost_check.py:373-382`), in the pre-pass and in the fit. The blip's
`planned_fits` skips its memory prediction under a preview inside a fit, as `estimator.py:8583`
does. The sub-panel build is one history design per node. C2's R0 pairs measure the total time
the guard adds.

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
| `run.py` | runs one cell in a fresh process, in one of three modes. **Traced:** `tracemalloc`, with a per-phase peak above the entry current, recorded at the phase boundaries named in section 3, as `p3r2/prefprobe.py` does. **Resident-set:** `VmHWM`. **Process tree, for J > 1:** the container's cgroup `memory.peak`, reset before the cell; if the cgroup file is not writable, psutil sampling of the parent and every child each 50 ms. |
| `fit.py` | the linear program. The unmargined prediction covers every traced phase and whole-call peak, and the margined prediction covers every resident-set and process-tree peak. It also writes the per-worker shares and the range bounds. |
| `ratios.py` | prints prediction over peak for every cell and phase |

The records are committed as `blip.jsonl` and `structural.jsonl`. They become the `RECORDS` of two
new guard test modules, which refit and pin the constants.

The calibration runs on the candidate commit, after the stacked solver lands. The learners are
L0: logistic and linear.

**Pilot first.** The pilot is the centre of each estimator at 20k, phase-traced. Each phase's
measured increment is reconciled against its terms before the grid runs: every array above
`8 n` that the phase holds must map to a term. If one is missing, the term list is amended and the
plan's table updated before any further cell.

**`BlipProjection` centre.** 3 nodes, all declared, binary treatment, history width 10, k = 4,
one slot and one contrast, K = 10 (the default), censoring, J = 1.

| set | cells | count |
| --- | --- | --- |
| fitted grid | `n` in {5k, 20k, 100k} x k in {2, 4, 8} x censoring {no, yes} | 18 |
| one at a time, each at the three `n` | T = 2; T = 4; width 100; K = 2; K = 5; three treatment levels (two contrasts); a survival outcome with horizons {2, 3} (two slots); a competing outcome with two causes; `eliminate=` one competing cause with no censoring column; J = 2; J = 4 | 33 |
| resident-set reruns | centre and k = 8 at the three `n`; J = 2 and J = 4 at 20k and 100k (process tree) | 10 |
| checked extensions (not fitted; must meet `peak <= prediction <= FACTOR * peak`) | T = 5 at 20k; k = 8 with width 100 at 100k; centre with k = 8 at 300k | 3 |

**`StructuralNestedMean` centre.** 3 nodes, width 10, one feature per node, binary, repeats 1,
K = 10 (the default), no regimens, J = 1.

| set | cells | count |
| --- | --- | --- |
| fitted, each at `n` in {5k, 20k, 100k} | centre; T = 5; width 100; 4 features per node; three levels; repeats 3; K = 2; K = 5; 4 static regimens; `keep_learners=True`; a dose at node 1; J = 2; J = 4 | 39 |
| resident-set reruns | centre and repeats 3 at the three `n`; J = 4 at 20k and 100k (process tree) | 8 |
| checked | centre at 300k; T = 8 at 20k; 8 regimens at 20k (T = 3) | 3 |

**The range.** `fit.py` derives `BLIP_RANGE` and `STRUCTURAL_RANGE` from the fitted bounds of
every count, as `FITTED` is derived. A fit is reported as an extrapolation when any count lies
outside its fitted bound or a checked extension. That covers, for instance:

- `n` past 100k;
- K outside {2, 10};
- T past 4 (blip) or 5 (SNMM);
- width past 100;
- k past 8;
- more than three levels, two slots, two causes, four regimens, or three repeats;
- J past 4.

**Cost and placement.** Main's R0 timings, scaled by 2 to 3 for tracing and by K = 10 against
K = 5, put the 114 cells at about 9 CPU-hours. That is above the 8 CPU-hours a thread runs
itself, so the cells go to a Sonnet medium runner brief. The pilot (2 cells) and the
reconciliation stay in this thread.

- The runner runs cells 3 at a time with one BLAS thread each. The J = 4 and process-tree cells
  run alone.
- The machine is the 4-core, 15 GB container that `../p2/evidence/environment.md` describes.
- The runner pushes each record as it lands, per the brief rules.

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
- no observed row (the `ValueError`);
- bitwise equality with the kron path where the inputs are identical: `score_initial`,
  `score_scale`, the initial `quasi_loglik` and `total_weight`, at `max_iter=0` and through the
  reduction helpers. After a Newton step the BLAS gradient differs by rounding (plan review 3,
  30 of 30 trials), so later fields are held to the rounding bound.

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
  `peak <= prediction <= FACTOR * peak`, and every traced phase is covered by its phase's
  prediction.
- The count helper gives the same counts in the guard and in `planned_fits`.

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
of the ladder's primary rung. Each replicate is fitted twice: once with the kron path and once
with the stacked one. That doubles the cost. The kron path stays out of `src/`: the C1 runner
patches `_prefix.solve_stacked` with a test-side reference
(`tests/unit/_prefix_kron.py`, which builds the kron design and calls `solve_fluctuation`, and
which the section 4 tests also use).

Within the stacked fit, a hook also runs the kron solve beside every stacked solve on the same
inputs. It records the solve-level gaps and tie statistics.

**Solve level.** `epsilon` and the targeted values are compared under a calibrated rule: 4 times
the larger of the kron path's gap against itself with the component order permuted, and `1e-12`
relative, as in part 2's C1. `n_iter`, `converged` and `failure` must match exactly, except on a
near tie.

A near tie is a decision whose statistic, on the kron path, lies within its band of the
threshold. The band is 4 times the gap between the two paths' values of that statistic at that
iteration, and never less than `1e-12` relative. The statistics:

- the relative score against `tol`, and `max|step|` against `tol` (`iterative.py:741`);
- the inner gradient test against `min(tol, 1e-12) * total_weight`;
- the inner step test (`:1490`);
- the line search's acceptance margin (`:1478-1487`);
- the Hessian condition against `1 / _ILL_CONDITIONED` (`:176-181`). Its `singular_hessian` is
  sticky;
- `_classify`'s thresholds: the pinned share of 0.01 and the separation test (`:1346-1356`).

Every solve records these statistics and its band. A near tie is a decision that actually
differed between the two paths and whose statistic lay within its band; a statistic inside its
band with the same decision on both paths is not a tie.

**Fit level.** For each replicate, the two fits' estimates, standard errors and intervals are
compared under the same calibrated rule. A replicate with no near tie must meet it. A replicate
with a recorded near tie is reported with its estimate gap and is not held to the rule. If more
than 1% of replicates carry a near tie, that is reported as a finding.

Any other mismatch fails C1, and the PR waits for a fix.

**As run (C1 design reviews 1-3, 2026-12-18).** The harness is
`tests/diagnostics/x141_p3_c1/run.py`; its module docstring states the rules as implemented, and
`brief-c1.md` the run. Where it departs from the text above:

- The near-tie band is the kron path's own rounding, not the gap between the two paths (that band
  would call every differing decision a tie: review 1, blocker 1). A calibration solve, the kron
  path on a fixed permutation of the units, gives each statistic's self gap; a differing decision
  is a near tie when the kron statistic is within `max(4 * self, 1e-12 * scale)` of its threshold
  and the stacked one within the same band of the kron one. The same calibration bounds every
  field (`4 * max(self, floor)`).
- Every numeric field of the fluctuation is compared, not only `epsilon` and the targeted values;
  the scores and the trace on the relative-score scale with a `1e-15` floor (review 2, blocker 1).
- Three deliberate defects (`score`, `final-score`, `weights`) are run as controls, and each must
  be caught on every key; synthetic witnesses in `tests/unit/test_x141_p3_traced.py` reach the
  unconverged, multi-iteration and separation branches the real keys do not.
- A near-tie share above 1% fails the run rather than being reported only.
- Replicates: q_cf and n_sl 200, d_pi, d_r and l_1000 500 (more than 100 where a key costs
  seconds, so the tie share reads finer); about 12 core-hours.

The cost comes from `smoke_keys` timings in the C1 brief, doubled for the two fits; expected under
20 CPU-hours. A Sonnet medium runner runs it under the C1 design review.

## 6. C2: measurements

**Machine.** The 4-core, 15 GB cloud container. One BLAS thread, fresh process per run, `VmHWM`.

**Time protocol.**

1. A pilot: 1 pair at 30k, k = 4.
2. Then 5 pairs per paired cell, alternating which commit runs first.
3. Summary: median ratio (candidate over main) and the range.

**Prefix-phase peak.** The C2 script reads `tracemalloc`'s current value at the entry of each
`target_prefix` call, resets the peak, and records the increment: the peak above that entry
value. It records the largest per node, on both commits.

Before the runs, `c2-predictions.md` records each commit's predicted increment from the
section 3 `P_run` terms:

- main adds the kron part: about `3.75 D` during the solve and `0.85 D` retained, per earlier
  node. Its constants come from one probe, so main's bar is a band: measured within 0.7 to 1.3
  times the prediction;
- the candidate uses the terms as they stand, and its bar is `<=` the prediction.

Resident-set peaks are measured as RSS above the RSS at the start of the fit. Cgroup
`memory.peak` readings exclude page cache (`memory.stat` `file` subtracted). Main's k = 8, 100k
cell (about 10-11 GB) runs alone.

The censored layout is the centre of section 3: 3 nodes, width 10, K = 10.

| cell | runs | bar |
| --- | --- | --- |
| censored, k = 4 and 8, `n` 30k and 100k | paired | median time ratio <= 1.0 with every pair <= 1.15; whole-fit `VmHWM` candidate <= main + max(1%, 20 MB); prefix-phase increment within its prediction on both commits, and the candidate's below main's at every node, its ratio reported beside the predicted one (`c2-predictions.md`: the 50% and 25% figures predated the fitted `P_run` constants) |
| censored, k = 8, 300k | candidate only; main's allocation bound recorded (4.6 GB per design copy) | completes; `peak <= prediction <= FACTOR * peak` |
| censored, k = 8, 1M | candidate only. It runs only if the guard predicts at most 13 GB **and** the measured 300k peak, scaled by 10/3, is at most 13 GB; otherwise K = 2, then k = 4, chosen before the run and recorded. It runs in a cgroup with `MemoryMax` 14 GB (`systemd-run --scope -p MemoryMax=14G`, or a child cgroup where systemd is absent), so an out-of-memory kill can't take the shared container down. `prlimit --as` is not used: it caps virtual memory and can raise `MemoryError` well below the resident limit. | completes; `peak <= prediction <= FACTOR * peak`, with the extrapolation clause expected (`n` past 100k); main's allocation bound recorded (15.5 GB per copy) |
| R0 blip and SNMM (100k x 100, no censoring) | paired | median time ratio within `[0.9, 1.1]`; `VmHWM` within 5% (guard only) |
| SNMM R0 | once each on main `f1be1d38` and on `7f92b9e2` | settles nit n3 before a time is quoted |

## 7. Docs

- `docs/technical-reference/longitudinal-tmle.md` ("Memory"): the blip's phase-by-phase family and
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

1. Plan reviews 1-3 (Opus medium); rev 3.1 makes review 3's text fixes.
2. Stacked solver, its tests and mutations; implementation review.
3. Guard code and its tests, with placeholder constants; the phase-traced pilot and its
   reconciliation; the runner brief and the cells; the fit; constants pinned; implementation
   review.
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

## Plan review 2: where each finding is answered

| finding | section |
| --- | --- |
| B1 | 3, "`BlipProjection`: its own family"; in range is `BLIP_RANGE` alone |
| B2 | 3, the phase tables and the call; Calibration, the pilot reconciliation |
| M1 | 3, Calibration: K = 10 centre, K = 2 and 5 cells, the range from every fitted bound |
| M2 | 3, SNMM terms `Rg`, `Rp`, the band, per-worker share, the dose cell |
| M3 | 2, Layout and Exactness: flat reductions, flat weight, cumsum scores; 4, bitwise test |
| M4 | 5: the band from the paths' gap, the full statistic list, two fits per replicate |
| M5 | 6: the increment above entry; predictions from the `P_run` terms |
| m1 | 3, the pre-pass: the shared count helper, `_at_node`, `preview=False`, kappa |
| m2 | 3, "Cost of the pre-pass" |
| m3 | 3, Calibration, `run.py` process-tree mode |
| m4 | 2, Branches: an assertion in place of the fixture |
| m5 | 6, the 1M row |
| m6 | 6, the `VmHWM` tolerance |

## Plan review 3: where each finding is answered

| finding | section |
| --- | --- |
| M1 | 3, `R_pref` |
| M2 | 4, the bitwise test limited to identical inputs |
| m1 | 3, `E_phi`, `R_piece`, `F_curve` in features |
| m2 | 3, SNMM `Rp` |
| m3 | 2, Branches; 7 |
| m4 | 3, `P_flu`, `P_tmp`, the retention phase, `workers` as a maximum |
| m5 | 5, the kron reference in tests; the near-tie definition |
| m6 | 6, the cgroup cap; main's 100k k = 8 cell alone |
| m7 | 6, RSS above start; page cache excluded |
| m8 | 6, main's band |
