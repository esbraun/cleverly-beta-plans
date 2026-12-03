# Scalability review: longitudinal estimators and interventions at n = 1e6, p = 300-500

Scope: `src/cleverly/longitudinal/` and `src/cleverly/interventions/`. Repo HEAD 628f4134. Scripts and raw outputs are in
the review session's scratchpad (not kept) (`run.py`, `haz.py`, `hazL.py`, `mtp.py`, `blip.py`, `learned.py`, `msm.py`, `long.py`, `ingest.py`, `glm_iso.py`, `*_grid.jsonl`).

Conventions. `H` = width of the widest history design (baseline p0 plus all earlier time-varying blocks plus arm columns; grows as p0 + t*pl). "1 X-copy" = n x H x 8 bytes = 4.0 GB at n = 1e6, H = 500. `T` nodes, `R` regimens, `F` outer folds. "Measured" = tracemalloc peak or wall time from my runs (n up to 50k, H up to 250, one thread, sklearn `LinearRegression`/`LogisticRegression` or `cleverly.learners.GLM`, so the library's own overhead is visible). "Source" = arithmetic from code, not run. Projections to 1e6 x 500 are linear extrapolations of measured copy counts, and say so.

## Verdicts

| family | verdict |
| --- | --- |
| LTMLE iterated mean (estimator.py, sequential.py, data.py history), cross-fitted | CHOKEPOINTS C1 (memory: R+2 live full-width designs, about 7 to 14 X-copies; time: designs rebuilt F*R*T times) |
| SDR (sdr.py), IPSI (ipsi.py, interventions/incremental.py) | same as LTMLE (measured 7.1 X-copies at R=2); C1 |
| Regimen MSM (msm.py) | CLEAN PASS beyond C1 (8.3 X-copies measured; design is baseline-only, q small) |
| LearnedRegimen (learned.py) | CLEAN PASS beyond C1 (7-8 X-copies, flat in K); exponential in K nodes by design (see minor notes) |
| SequentialGComputation, SequentialIPW (baselines.py) with GLM | CHOKEPOINTS C2 (about 10.5 X-copies; IPW retains 2*sum_t H_t columns, rebuilt per regimen; no memory guard) |
| ParametricGFormula (gformula.py) | CHOKEPOINT C3 (all stacked-model projections held at once: n x sum_m P_m) |
| StructuralNestedMean (structural.py) | CLEAN PASS on memory (5.0 X-copies measured); learner-fit count is O(T^2 K d F) (minor note) |
| Hazard LTMLE, node pooling, baseline-only covariates | CLEAN PASS on memory (about 8-9 X-copies of n x p0, flat in T); time exceeds linear in T (C10) |
| Hazard LTMLE with covariates after baseline (hazard_backward.py) | C1-like (7-8 X-copies) plus C10 (one-step walk time) |
| `hazard_pooling="pooled"` / pooled censoring (pooled_hazards.py) | CHOKEPOINT C7 (n*T-row stacked designs, (R+1) of them) |
| SurvivalCTMLE (collaborative.py) | BLOCKER C4 (all 2p+1 covariate moves are scored greedily: about 2p^2 targeting solves per arm, horizon and selection fold) |
| SurvivalDRTMLE (drift.py, _kernel.py) | CLEAN PASS in p and n (memory flat in p; time sublinear in n); time grows about T^2.7 to T^3 (minor, p-independent) |
| BlipProjection (blip.py, _prefix.py) with censoring | BLOCKER C5 (dense n*q x q indicator design; q = d(d+1)/2 + d) |
| Continuous treatment / MTP, binned density route (learners/density.py via regimen.py, joint_density.py) | BLOCKER C6 (n^(5/3) pooled table x (p+B) columns; refuses safely). Classifier-ratio route: CLEAN PASS (5.8 X-copies) |
| Deep LTMLE joint learner (joint.py, learners/torch) | BLOCKER C9 on source arithmetic (torch not installed, not run) |
| Long-panel ingestion (`from_long_panel`, panel.py) | CHOKEPOINT C8 (Python loop per row per baseline column) |
| Wide-frame ingestion (`from_frame`, data.py `_build`) | CLEAN PASS (1 retained copy, 2.05 peak copies + the caller's frame) |
| policy.py, weights.py, interventions/learned.py (point learned rules), _rule_learners.py | not benchmarked; source read only (minor notes) |
| separable.py, `_memory_guard.py` | guard checked (finding in C1 notes); separable not benchmarked |

Default learner stack (all families): `LTMLE(...)` with unmodified default `SuperLearner` library took 27.7 s at n = 600, H = 15, T = 2, F = 2 (measured), and a H = 100 variant did not finish in 90 s. The library cost per fit (200 boosting iterations, 300 trees, 5-fold lasso, times F outer folds times R*T nodes) dwarfs everything below at 1e6 rows; no row-linear extrapolation applies.

## Chokepoints

### C1. History designs: R+2 live full-width copies per mechanism node, and a full rebuild per (fold, regimen, node)
Severity: **blocker on a 16 GB box, major on 64 GB** at 1e6 x 500. Applies to LTMLE, SDR, IPSI, hazard-with-covariates, MSM, learned (they share the recursion).

Location and mechanism.
- Mechanism nodes: `sequential.py:2633` (`_categorical_node`) builds `data.history_design(time, treatment=plan.values)` for every plan (R dense n x H_t matrices, `:2633`), one observed design (`:2635`), and a third call for the fit design (`:2653`); the same pattern is in the censoring node `sequential.py:2131-2144` and in the hazard route `hazard.py:1456-1458`. All live together during `cross_fit_predictions`. Static plans differ from the observed design only in a few arm-indicator columns, yet each is a full copy of W and L_1..L_t.
- Each `history_design` call is `window_covariates` -> `covariate_history` (`data.py:3373-3389`: `np.hstack` then `np.nan_to_num`, default `copy=True`, so two n x H_t allocations plus three bool masks), then another `np.hstack` (`data.py:3734`, a third copy). Nothing is cached across calls.
- Outcome nodes: `_fit_node_regression` calls `outcome_design` (`sequential.py:3505`, `:3690`) once per (outer fold x regimen x node) on all n rows although the design is regimen-independent when the plan has no policy node. Measured call counts at T=3, R=2, F=3: 30 `covariate_history` calls, 12 from `history_design`; 72 at F=10.
- Per fold, `fit_on_rows` (`estimators/_nuisance.py:1654-1690`) takes `design[rows]` (another (F-1)/F copy) before the learner makes its own.

Evidence (measured, tracemalloc peak over X-copy; n=20k..50k):

| config | peak X-copies |
| --- | --- |
| LTMLE R=2, F=3, H=250, T=3 | 6.5 (261 MiB at 40 MiB/copy) |
| LTMLE R=2, H=40..250, T=2..8 | 6.5-8.3, flat in T |
| LTMLE R=2 / 4 / 8, H=120 | 7.2 / 9.4 / 13.7 (about 1.1 copies per extra regimen) |
| SDR, IPSI R=2 | 7.1 each |
| learned, MSM | 7-8, 8.3 |
| snapshot at node-3 mechanism fit | 154 MiB live = 4 designs of 38.5 MiB (R+2) before the fit allocates anything |

The documented guard (`_memory_guard.py`, family `ltmle` constants p=4.61, Rp=0.76 in units of 8n per column) predicts 247 MiB for the n=20k, H=250 run against 261 MiB measured, so its width extrapolation holds at p = 250; it also stays accurate as a refusal rule. It is calibrated only for width 5..43, and the preview note names that as outside the calibrated range.

Time: with cheap learners the history rebuild is 1.6 s of 3.85 s (42%) at n=20k, H=250, F=3, and 4.4 of 11.6 s (38%) at F=10 (measured; `hist_time.py`). Extrapolated at 1e6 x 500, F=10, R=2, T=3: about 72 rebuilds of about 2.8 GB, about 6 min of pure `hstack`/`nan_to_num`.

Projection at 1e6 x 500 (H = 500 at the last node): R=2 about 29 GB, R=4 about 38 GB, R=8 about 56 GB, plus the caller's frame (4 GB) and the `LongitudinalData` copy (4 GB). `n_jobs>1` adds worker copies on top (guard term `min(j,F) * w * draw`).

Fix directions (all exact):
1. Build the finite-filled covariate history once per node (fill NaN per block when the container is built, or memoize `covariate_history(time)` per `LongitudinalData`) and reuse it for every fold and regimen; use `nan_to_num(copy=False)` on the fresh hstack in the meantime.
2. For static plans, do not materialize R+1 designs: keep the shared [W, L] block and predict per plan on row chunks with only the arm-indicator columns swapped, or reuse the existing `RowDesign` lazy design (`estimators/_nuisance.py:1619`), which already exists for the point route.
3. Predict `cross_fit_companion` held-out rows in row chunks so `design[rows]` and `_design_rows(matrix, test)` do not add 0.7 and 0.3 copies.

### C2. SequentialGComputation / SequentialIPW: about 10.5 X-copies, T^2 retained score matrices, GLM at 4.1 copies, no memory guard
Severity: **blocker at 16 GB; major at 64 GB** (these routes are in-sample GLM by construction, so no cross-fit escape). The documented guard excludes them (`docs/technical-reference/longitudinal-tmle.md`, "Memory").

Location and mechanism.
- `baselines.py:253-312` (`stacked_gcomp_curve`): per node and plan, `model.information` (`glm.py:524`), `model.score_contributions` (`glm.py:478`, n x P), `_carried_derivative` -> `mean_jacobian` (n x P), `weights[:, None] * derivative` (n x P), each re-deriving `GLM.design` (a column_stack of all columns, then `[:, active_]`, two more copies).
- `baselines.py:440-523` (`_mechanism_factors`/`_factor`): for IPW every GLM mechanism factor retains `projected` and `log_derivative`, two n x H_t arrays per node and per mechanism (treatment, censoring, competing), all held in a list. Retained columns about 2 * sum_t H_t (+ censoring). This list depends only on the mechanism, but `fit_ipw_cell` recomputes it for every (regimen, horizon) cell: `baselines.py:597` (measured: 2 calls for 2 regimens).
- `GLM.fit` (`glm.py:211-216`): `full_design` copy, `[:, active_]` copy, then `_active_columns` (`glm.py:592-615`) does `design[rows] * root[:, None]` (2 copies) and stores a length-n vector per kept column (`basis`, another n x p) in a Python loop of p^2/2 BLAS-1 dot products, and `_alias_relation` slices again.

Evidence (measured): isolated `GLM(binomial).fit` 4.0-4.2 X-copies at p = 50..400 (`glm_iso.py`); gcomp and IPW whole-fit peak 10.5-10.7 X-copies (n=5k..10k, H=40..250). IPW peak columns by T (n=8000, p0=10, pl=15): 475, 820, 1380, 2070 columns for T=2,4,6,8, i.e. proportional to sum_t H_t (retention of the factor list). GLM time n=20k: p=100 0.40 s, p=200 1.17 s (about p^1.5); n=5k: p=400 1.25 s.
Projection at 1e6 x 500: one GLM fit about 16 GB peak and about 230 s (linear in n, p^1.5); gcomp/IPW about 42 GB; IPW with T=8, pl=50, p0=100 retains about 2 * 2600 columns * 8 MB = 42 GB of factor arrays before the end-of-study means.

Fix directions: (1) hoist `_mechanism_factors` out of `fit_ipw_cell` (once per fit, same numbers); (2) compute the curve term `projected @ slope` by row blocks (the `slope` vector needs only sums over rows, so n x P never has to exist: accumulate `score.T @ ...` block by block, then apply `information^-1`); (3) make `GLM.design`/`_active_columns` take blocks of rows (Gram via `X.T @ X` accumulated over row chunks, aliasing by Cholesky/pivoted QR of the p x p Gram) so the GLM is about 1 X-copy and BLAS-3. Keep the aliasing tolerance semantics the same.

### C3. ParametricGFormula holds every stacked model's n x P_m projection at once
Severity: **blocker** at wide time-varying p (also the number of models is T*pl).

Location: `gformula.py:2545` (`projections = {model.key: book.projection(model) for model in book.stacked}`), `ModelBook._projection` cache `gformula.py:1324-1330`, `FittedModel.projection` `gformula.py:840-855` (scores, information, solve: 3 further n x P temporaries per model). Every covariate model of every node (pl * T of them) is stacked and has P_m = its design prefix width (cumulative history), so retained memory is n * 8 * sum_m P_m. Each one is used only once, in `curve + projections[key] @ derivative[index]` (`gformula.py:2569`), so it need not be retained.

Evidence (measured, n=3000, p0=5, T=3, 5 simulation draws, GLM per covariate): pl = 5 / 15 / 30 gives peak 39 / 99 / 223 MiB (about 300 n-vectors per time-varying covariate) and wall 1.2 / 6.9 / 20.5 s; n 3000 -> 6000 at pl=15 doubles memory and time. Projection at 1e6: with p0=50, pl=50, T=5 there are 250 covariate models with mean prefix width about 175: about 44,000 columns = 350 GB. Time is also one GLM per covariate per node on the cumulative history.
Fix: compute each model's projection, contract with its derivative into the curve, and drop it (peak one model's n x P_m plus temporaries); do the scores/Gram in row blocks as in C2. Results identical.

### C4. SurvivalCTMLE greedy path scores every covariate move: O(p^2) targeting solves
Severity: **blocker** for any p beyond about 20 (infeasible at p = 300-500 at any n).

Location: `collaborative.py:1153-1155` (pools = all baseline covariates for g1, treatment term plus all covariates for g2, no option to restrict), `greedy_rule` `collaborative.py:1069-1117` (`remaining` shrinks by one per accepted move and is rescored in full each pass, so the loop scores (2p+1)(2p+2)/2 candidate positions), `_HazardSelector.path` `:1247` (each score builds the candidate cumulative products over n x T x L and runs `solve_per_horizon`), run for every arm, horizon and each of `selection_folds + 1` = 6 branches; every new term set also triggers a fresh in-house Newton logistic with `_active_columns` on k columns (`collaborative.py:607-640`).

Evidence (measured, n=2000, T=2, one arm pair, F=1): p = 5 took 20.1 s, p = 10 took 57.2 s (x2.85, consistent with the (2p+1)^2 move-score count); p = 20 did not finish in 120 s (stopped). Extrapolation: scores per path ~ 2p^2 = 5e5 at p=500, versus 60 at p=5, so about 8,000x the 20 s at n=2000, i.e. about 45 hours at n=2000 before n scaling (each solve is O(n T)).
Fix directions: not an exact speed-up of the same search; exact options are caching per-move incremental targeting state across passes (a move's risk after unchanged accepted terms is unchanged until the next acceptance, so most of the (2p)^2 rescoring repeats work), and batching candidate risks. Restricting the candidate pool or capping moves changes the analysis (user choice).

### C5. BlipProjection with censoring: dense n*q x q indicator design, q = d(d+1)/2 + d
Severity: **blocker** beyond d about 8 to 12 effect modifiers at 1e6, independent of p. Applies when a node has censoring before it.

Location: `_prefix.py:621` `design = np.kron(np.eye(width), np.ones((data.n, 1))).astype(np.float64)`, passed to `Submodel` twice (`:625-628`), with stacked outcome/initial/loss arrays of n * width each (`:610-632`). `width` = number of active components q, with q = (levels)*d + d(d+1)/2 (`blip.py:510-543`, vech of w*phi*phi'). The design is a block-diagonal indicator, so memory is n * q^2 * 8 and each Newton iteration costs n * q^2; the fluctuation is separable per component.
Also, `_fit_prefix_fold` (`_prefix.py:420-470`) fits one cross-fit regression per component per earlier node per fold: q * (time-1) * F learner fits per declared node.

Evidence (measured, n=3000, T=3, censoring, 2 folds): d=2 / 4 / 8 / 10 peaks 35 / 75 / 375 / 726 MiB; d=16 raised `ArrayMemoryError` for a (467,623 x 169) float64 array (603 MiB) at n = 3000. n=6000: d=4 137 MiB, d=8 737 MiB (about linear in n). Projection at 1e6: d=8 about 125 GB, d=16 hundreds of GB; at d=p=300, q=45,000 is not representable.
Fix (exact): the fluctuation with component-indicator design is q independent one-dimensional logistic problems; solve them separately or with a sparse design (`scipy.sparse` block structure or an index vector), so memory is O(n*q) and time O(n*q). The number of component regressions q*T*F is inherent unless features are reduced (user choice).

### C6. Continuous-treatment (MTP) binned-density route: n^(5/3) pooled table times (p + B) columns
Severity: **blocker** at 1e6 for any p (a safe refusal, not an OOM); wide p makes it bite from n of about 100k.

Location: `learners/density.py:184-211` (`hazard_design_bytes`: n*(B+1)/2 records x (p + B-1 or p+1) columns x 8 bytes, B = max(20, ceil(2 n^(1/3))) = 200 at 1e6), `_long_expansion` `:1544-1585`, `_hazard_matrix` `:1588-1603` (B predict calls over n rows, each rebuilding n x (p + B) with `np.column_stack`), used by the longitudinal route (regimen.py continuous policy nodes, `joint_density.py`) when `ratio` is the default. `_sparse_route` (`:1448-1466`) only applies to sklearn `LogisticRegression(solver="liblinear")` and only while records*(p+2) <= 2^31, which fails for wide p.
Evidence: measured at n=4000 -> 8000 (H=75, T=2): 5.05 -> 14.9 s (n^1.56) and 66 -> 191 MiB (n^1.5); `index` bin design 14.9 -> 5.4 s, 191 -> 138 MiB. Source arithmetic at 1e6, B=200: 1e8 records x (500+200) x 8 B = 560 GB dense (400 GB even with `bin_design="index"`); at n=100k, B=93: 4.7e6 x 593 x 8 B = 22 GB. The fit refuses via `_refuse_unaffordable` (`density.py:214`) from available memory, so the failure is clean. The longitudinal guard (`_memory_guard.py`, families `ltmle_continuous*`) has BB, TB and TBB terms but no p*B term (it was fitted over width <= 43, so p*B was confounded with TB), so it under-predicts at p=500; the density refusal catches it later.
Fix: `ratio="classifier"` is the existing escape: measured 5.8 X-copies and linear time (16k x H=75: 56 MiB, 1.5 s). For the density route, a matrix-free pooled-hazard fit (expand covariates by row index rather than copying them; the bin enters only through the index) would remove the p factor; the n^(5/3) growth in B is inherent to the declared default bin rule, and fewer bins is a user choice.

### C7. `hazard_pooling="pooled"` / pooled censoring stacks (R+1) designs of n*T rows
Severity: **blocker** at wide p, grows linearly in T.

Location: `pooled_hazards.py:177-206` (`stacked_design`: per node a `history_design` plus a `column_stack` with the grid time, then `np.vstack`), `fit_pooled_censoring` `:209-286` (`designs = {plan.label: stacked_design(...)}` for every plan plus the observed design, then `cross_fit_predictions`); also `np.tile` of folds/weights/groups. Each (R+1) stack is n*T x (H+1), built with two transient copies.
Evidence (measured, n=16k, p=100 baseline, R=2): hazard route node pooling 99-117 MiB at T=2..12 (8-9 X-copies, flat in T); pooled pooling 317 MiB at T=4 (26 X-copies) and 620 MiB at T=8 (51 X-copies), i.e. about 6.4 X-copies per node. Projection at 1e6 x 500, T=8: about 200 GB.
Fix (exact): the plan stacks differ only in arm columns; share the covariate block and predict plan by plan in row chunks, and fit on a chunked/streamed design.

### C8. `from_long_panel`: a Python loop over every row, once per baseline column
Severity: **major** (ingestion time, one-off but about hours at 1e6 users).

Location: `panel.py:385-413` (`_unit_level`): `order = np.lexsort(...)` and `for row in order:` per baseline column with scalar comparisons `_same(out[code], value)`. Measured 0.123 s per baseline column at 15,000 rows (8 us per row-column), 49 s at n=20k, T=3, 200 columns. Projection: 3e6 rows x 8 us = 24 s per baseline column, so about 2 h at p0=300, T=3 and more with longer T. Memory peak measured 4.3-4.8 X-copies plus the long frame (1.5 X-copies).
Fix (exact): sort once outside the column loop, then `np.minimum.reduceat`/`np.maximum.reduceat` over unit blocks to get first value and a clash test in vectorised form.

### C9. Deep LTMLE joint learner pads every token to the widest block (source arithmetic; torch not installed here)
Severity: **blocker** on arithmetic.

Location: `joint.py:204-290` (`panel_tokens`): `values = np.zeros((n, 1+4T, width))` with `width = max block width` (the baseline block, p0), float64, then `values = np.where(visible[..., None], values, 0.0)` (a second full copy). Only the baseline and the covariate tokens use more than one column; the treatment, censoring and outcome tokens (3T+... of 4T+1) pad to the same width. `TDTransformer._fit_tensors` (`learners/torch/transformer.py:848-863`) then standardizes `values` in NumPy and stacks `R` counterfactual copies (`np.stack([... for r in range(arms.shape[0])], axis=1)`) to float32; `PanelTokens.subset` (`:396`) copies per fold.
Source arithmetic: n=1e6, T=2 (S=9 tokens), width=500: one float64 token array is 36 GB, two transient copies 72 GB, then (1+R) float32 tensors on (0.9n) rows: for R=2 about 48 GB, plus the float64 standardized temporaries. At T=4, S=17: 68 GB per float64 copy.
Fix (exact): store the baseline and each node's covariates as separate (n, width_t) blocks (ragged tokens) rather than padding to the maximum, build `visible`-masked values in place, and share the observed token block across the R counterfactual blocks (only the treatment column changes).

### C10. Hazard one-step walk: n-linear score evaluations times a step count that grows steeply in T
Severity: **minor to major** (time only, p-independent).

Location: `hazard.py:3807` `walk_curve` (step_size 0.001, `LTMLE(targeting="one_step")`, required when covariates after baseline are on the hazard path), `hazard_backward.py:936-977`. Each of about 1,400 steps per walk evaluates `scores` over n x T x R arrays.
Evidence (measured, n=8000, p0=10, pl=5, hazard + time-varying covariates): T=3/4/5/6 took 2.9 / 8.0 / 27.9 / 44.8 s (about T^3.9); profile at T=5: 13,829 `scores` calls, 17.9 of 34.4 s inside `_score_parts`. At 1e6 rows each call is about 125x slower (about 0.16 s), so about 37 min at T=5, more for larger T.
Fix: fewer steps (larger `step_size`) changes the analysis; the exact option is to make each step cheaper (incremental updates of the at-risk-rescaled scores, avoid `flip`/`cumsum` reallocations).

## Minor / lower-severity observations
- `data/validate.py:627-710` `check_covariates` (called for each baseline and time-varying block by `LongitudinalData._build`, `data.py:1959-2010`): `matrix[:, keep]` always copies even when nothing is dropped, plus an n x p bool `isfinite` mask. Measured ingestion peak 2.05 X-copies, 1.02 retained, plus the caller's frame, so about 3 X-copies of 4 GB (12 GB) peak at 1e6 x 500. Clean pass otherwise (linear time). Return the input when `keep.all()`.
- `SurvivalDRTMLE` time grows about T^2.7 to T^3 (T=4 / 8 / 12 at n=16k: 4.4 / about 18 / 67 s; measured), memory about 80 n-vectors per node; p-independent and sublinear in n (n=8000 -> 32000: 14.6 -> 22.7 s at T=8). The smoother (`_kernel.py:111-165`) repeats `lexsort` + 21-bandwidth leave-one-out scans in about 1,000 `smooth` calls.
- `StructuralNestedMean` fits T + sum_t sum_{j>=t} (distinct feature factors) * d cross-fitted regressions (`structural.py:415-465`, `n_jobs=1` hard-wired in `_regress`), O(T^2 K d F) learner fits; memory 5.0 X-copies measured (clean).
- `LearnedRegimen` fits 2^(K+1)-2 regressions per outer fold and keeps `(n, 2^(k-1))` arrays per node (`learned.py:739-745`): exponential in K (measured memory flat across K=2..4 at about 8 X-copies, so only the count of fits and `n*2^K` arrays grow).
- Classifier ratio route (`learners/density_ratio.py:225-233`) stacks two (or more with a randomiser) copies of the training design and vstacks them: measured 5.8 X-copies, linear, clean.
- `interventions/_rule_learners.py` (`fit_fold_rule`, `data.subset(rows)` per outer fold, `INNER_FOLDS = 5`, EP size-selection with a further inner cross-fit): source only, multiplier V x 5 x (inner) nuisance refits, one extra X-copy per outer fold.
- Simultaneous bands (`n_multiplier=10000`, default on): already tiled by `_block_size`; time is still n x 10,000 multiplier draws per fit (about 1e10 at 1e6), not p-dependent.

## What I checked and found fine (do not re-investigate)
- Row-linear time: LTMLE n=5k/20k/50k at H=40: 0.48 / 0.96 / 2.16 s; linear in F (F=3 -> 10: 3.85 -> 11.6 s at H=250) and about linear in H with cheap sklearn learners (H=40/120/250 at n=20k: 0.96 / 1.8 / 3.0 s).
- Memory flat in T (about 8 X-copies at T=2..8) and in F (RSS 505 MiB at F=3, 512 MiB at F=10).
- No retained per-node designs in LTMLE/SDR/IPSI (the guard has no `Tp` term for them and my measurements agree: designs are freed per node). Result arrays are n-vectors of count about 3.8*R*T + 2*R*S, p-independent (X106 guard terms), small at 1e6.
- `_memory_guard.py` predicted 247 MiB against 261 MiB measured at H=250 (width extrapolation holds at 5x the calibrated width) and refuses at the available-memory budget.
- No p^2 interaction expansion anywhere in scope (no `PolynomialFeatures`/`combinations` on covariates; `GLM(interactions=1)` default). The only O(d^2) expansion is the blip projection vech in C5.
- Hazard route with baseline-only covariates, node pooling: about 8-9 X-copies of n x p0, flat in T; MSM 8.3; learned 7-8; SNMM 5.0; SurvivalDRTMLE memory flat in p.
- Per-row Python loops: none in the estimators' hot paths beyond C4, C8. `observed_labels` loops over rows only for mixed nodes.

## Not covered
- `n_jobs > 1` process-pool memory (not measured; guard models it), separable.py, weights.py, the 10,000-draw band at 1e6, torch route (not installed), point-treatment learned rules in `interventions/learned.py`, and the exact (n up to 1e6) timing of any route (all extrapolated from n <= 50k).
