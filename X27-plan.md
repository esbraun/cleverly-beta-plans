# X27 plan: cross-fitted longitudinal MSM targeting (rev 2)

Rev 2 adopts all 12 findings of `X27-plan-review.md` (none rejected) and records the
orchestrator's sign-off on the 2.9 ordering. "Review disposition" at the end maps each finding.

Row: X27 "Cross-fitted longitudinal MSM targeting". X25 adds the row (grid slot 1.6, right after
X25) and its section; the contract is `X25-plan.md` 2.8, as committed in `agent/beta-x25`
`ea4c608b` (`docs/roadmap.md` "### X27"). F1 (`F1-plan.md` rev 2, 2.11, R12, Q4) extends the
contract with "policy cells" for the cross-fitted remainder; section 2.9 below decides that
interaction.

Worktree: `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x27` (branch `agent/beta-x27`, at
origin/main `f71548ce`). In flight first: X8 -> X24 -> X25 (stacked). The implementer starts by
merging `origin/main` after X25 (with its studies) lands. Line numbers below are at `f71548ce`
unless marked `x25:`; re-grep after the merge.

---

## 1. Scope, contract, definition of done

### 1.1 What ships today, and what this row changes

| surface | today | after X27 |
| --- | --- | --- |
| `LTMLE(msm=..., n_folds>1)` | `ValueError` at construction (`longitudinal/estimator.py:2486-2492`; X25 adds "docs/roadmap.md X27 tracks this work") | the fit runs: untargeted fold recursions per cell, then one **pooled stacked** fluctuation per node over every follower of every live cell, then the projection of the stitched targeted fit |
| `LTMLE(msm=...)` with the default `n_folds=10` | refused | cross-fitted with 10 folds (default behaviour change; PR body states it) |
| `CausalStudy` + `MSMProjection(regimens=...)` with the default `CrossFitting` | reaches the refusal | runs |
| engine-only `fit_regimens_msm` above one fold (`longitudinal/msm.py:862-1050`, `_crossfit_msm`) | **fold-local**: each outer fold runs a complete targeted alternation (its own fluctuations and, under a link, its own `beta`) on its training rows; the pooled score is "sampling noise about zero", reported by `stitching` rows | deleted. Replaced by the pooled construction. No fold-local update survives anywhere in the longitudinal package |

The fold-local engine path is the construction the contract forbids (brief: "fold-local update
replacing pooled" needs a new proof). Its own docstring records that a saturated working model fitted
by it "does not reproduce the per-regimen report" above one fold (`msm.py:629-633`), because the
per-regimen cross-fit already moved to the pooled construction (RM18).

### 1.2 Contract

Roadmap section (X25 text, `x25: docs/roadmap.md` "### X27"), confirmed against the code:

| item | contract | confirmation |
| --- | --- | --- |
| base result | Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542), Section 5.2, journal page 852 (Steps 1-4), and Theorem 3, page 853, for each regimen-horizon cell under one random partition; the shipped in-sample longitudinal MSM projection (`msm-projections.md` "The longitudinal projection"; Neugebauer and van der Laan 2007; Petersen et al. 2014) | the shipped per-regimen cross-fit already implements Steps 1-4 (`sequential.py:50-64`, `_fit_regimen_crossfit` 1486-1653, `_pooled_targeting` 1655-1756) |
| steps | (a) fixed-dimension stack of the cross-fitted cell estimating equations over regimen × horizon (× cause) cells; (b) the projection is a smooth map of the stacked cells (identity: linear; log/logit: smooth, `M` from `solve_projection`), so the delta method gives the coefficient curve $M^{-1}\sum_c h\,(dm/d\eta)\varphi\,[\cdot]_c$; (c) targeting pools every follower per node | all three are Eligibility steps (fixed-dimension stack, delta method, chain rule). No data-adaptive selection, no growing dimension |
| pooled, not fold-local | each fold's initial nuisances are fixed given its training rows (Theorem 3's conditional-independence step). The fluctuation coefficient $\epsilon_t \in \mathbb R^p$ and $\beta$ are finite-dimensional full-sample quantities, which Theorem 3 permits ("the pooled coefficient still depends on the full sample", `sequential.py:61-63`) | **confirmed: no fold solves a fluctuation and no fold computes a `beta`** (design 2.2) |
| objection search | the refusal names an evidence gap, not a theory gap. No source records a defect | re-checked: Díaz et al. 2023 §5.2 and the RM18 record; no defect |
| inherited conditions | Theorem 3 rates and bounded density ratios in every cell; a fixed number of cells; full rank of the realized design (checked once, on the pooled projection); with `id=`, X25's clusters rules (whole-cluster folds, cluster-summed curve, X24's t(J-2)/few-cluster status and band rules); for a link, the existence of the alternation's fixed point (as in sample); Wang et al. (2024) Remark 3 learner caution with clusters |
| added by F1 | "policy cells" | decided in 2.9: moves to F1's contract |

### 1.3 Definition of done

- D1 `msm=` above one fold fits through the pooled construction (2.2); the construction-time
  `ValueError` and every doc/test sentence that says longitudinal `msm=` needs `n_folds=1` are gone.
- D2 the fold-local path, the fold slabs and the stitching-row machinery are deleted, and every
  reader in 2.5 tables A and B is deleted or rewritten as stated there.
- D3 exact witnesses, nonzero witnesses and mutation controls of 3.1-3.2 pass, including the
  acceptance items: "equals the stacked delta-method curve" (T3) and "fluctuating per fold fails the
  pooled identity" (M1).
- D4 every composition in 2.6 is exercised at `n_folds>1`: end of study (static, dynamic,
  categorical), survival horizon cells, competing-risk causes, observation weights, `id=`
  (at J=40 and J=12), identity/log/logit links, bands, truncation replay, `CausalStudy`.
- D5 no registered study moves (bit-identity probe, 3.5). The new study `cross-fitted-longitudinal-msm`
  is registered, smoked, run once last, and published with its page (3.4).
- D6 docs (step 9), prose ledger refreshed and judged, `nox -s docs` green.
- D7 roadmap: X27 grid row and section deleted; F1's section gains the policy-cell clause (2.9);
  every `#x27-` link rewritten to the owning doc page. Ruff, mypy, fast suite, CI green.

---

## 2. Design

### 2.1 The one-paragraph theory (for `msm-projections.md`)

Fold $k$ runs, for every cell $c=(\bar a, k_h)$ (and cause), the untargeted backward recursion of
the per-regimen cross-fit on its training complement. The held-out predictions are stitched into
one out-of-fold initial $\bar Q^0_{t,c}$ per node and cell. Then, from $t=T$ down, one fluctuation
per node solves $\sum_i\sum_{c\,\text{live}} w_i h(c,V_i)\,h_t^c(i)\,(dm/d\eta)\varphi(c,V_i)
\{Z^c_t(i)-\bar Q^*_{t,c}(i)\}=0$ over every follower, with the stitched prediction as offset, the
out-of-fold cumulative mechanism in $h^c_t$, and the pooled $\bar Q^*_{t+1,c}$ in $Z^c_t$. The
projection of the stitched $\bar Q^*_{1,c}$ gives $\hat\beta$. At the fixed point the $T$ node
scores and the projection's normal equations sum to $P_n D^*_\beta=0$, where
$D^*_\beta=M^{-1}\sum_c h\,(dm/d\eta)\varphi\,[\sum_t h^c_t(Z^c_t-\bar Q^*_{t,c})+\bar Q^*_{1,c}-m(c,V;\beta)]$
is the delta-method image of the stacked per-cell curves. The stacked solve does not solve each
cell's own score, so no cell estimate is itself a Section 5.2 TMLE. The argument is
$\hat\beta-\beta = M^{-1}\sum_c h\,(dm/d\eta)\varphi\cdot[\text{stitched second-order remainder of cell } c]
+ P_n D^*_\beta + \text{empirical-process term}$. Each cell remainder has Theorem 3's product-rate
form. The empirical-process term is controlled because each fold's initial fit is fixed given its
training rows. The targeted fit adds a fixed-dimension parametric index ($\epsilon_t\in\mathbb R^p$,
$\beta\in\mathbb R^p$), which generalizes the paper's scalar $\epsilon$: the "fixed-dimension
stack" Eligibility step. Source as verified: arXiv 2006.01366v4, the TMLE algorithm (the tilting
model is fitted "using all the data points in the sample", with cross-fitted initial $\hat\eta$);
journal locators (Section 5.2, p. 852; Theorem 3, p. 853) from the published version. The docs
paragraph uses this sentence, not "Theorem 3 applies per cell".

### 2.2 Code: `longitudinal/msm.py` and `sequential.py`

| change | detail |
| --- | --- |
| extract the fold recursion | split `_fit_regimen_crossfit` (`sequential.py:1486-1653`) into `untargeted_fold_recursion(data, plan, *, folds, horizon, cause, outcome_learner, pseudo_learner, masks, n_jobs) -> StitchedInitial` (fields `initial`, `regression_target`, `diagnostics` by node) and the existing `_pooled_targeting` call. The per-regimen path calls it unchanged: **bit-identical** by construction (probe 3.5) |
| batch per fold | MSM calls a variant that runs, inside each outer-fold job, the untargeted recursion of **every cell** (the `run_fold` closure loops over cells), so `map_parallel` still fans out K jobs, not K × C. Each cell's stitched arrays equal what `untargeted_fold_recursion` returns for that (plan, horizon, cause): T2 pins this with `np.array_equal` |
| new `_pooled_msm_targeting(beta)` in `msm.py` | per node, deepest first: live cells; for each, `_pseudo_outcome(data, carried[k], time, cause)` and `_clever_covariate(at_risk, following, cumulative_oof[label], time)` (the shared helpers, so the per-regimen and MSM paths cannot divide by different things); one `solve_fluctuation` over the stacked rows with the **same** argument layout `one_pass` uses (offset = stacked stitched initial; submodel = stacked `fluctuation_design[:, k, :]`; loss weight `weights * model.weights[:, k] * counterfactual`; `fitted_on` = stacked `following(time)`, i.e. every follower, no fold mask); carry `np.where(at_risk, targeted, _FILLER)`. Steps carry `regression_target` as `_pooled_targeting` does |
| alternation | the stitched initial is free of `beta` (fold recursions carry **untargeted** predictions), so under a link a round re-solves only `_pooled_msm_targeting(beta)`, with no learner refit. This is cheaper than in sample, where a round refits every learner because the recursion carries $\bar Q^*$. The loop, `_STALL_FACTOR`, `_UNSOLVED`, `max_outer`, and `ProjectionFluctuation` (with `folds=()`) are reused from `alternate` (factor the loop into `_alternate(one_pass, project)` shared by both paths). The docstring states the asymmetry |
| last-pass design | `MSMRegimenFit.fluctuation_design` is, on both paths, the design the **last pass** fluctuated along, i.e. `model.fluctuation_design_at(beta_in)` with `beta_in` the input of the last round, which differs from the reported `beta` by at most `tol` (relative). `_msm_node_contributions` needs exactly that covariate, so it is never rebuilt from the reported `beta`. Rewrite its docstring (today: "stitched from the folds and cannot be rebuilt from beta") and `_Pass.design`'s comment (drop "fold-specific") |
| `fit_regimens_msm` | `folds.is_single` keeps `alternate` exactly (in-sample path bit-identical; probe 3.5). Otherwise `cumulative` = the out-of-fold pair (as today's "pooled prefixes"), stitched initial from the batched fold recursion, `_alternate(_pooled_msm_targeting, _project)`. `_project`, `_influence`, `_cell_fit` are unchanged: they already read stitched steps |
| `LTMLE._validate_settings` | delete the `msm= with n_folds > 1` branch (`estimator.py:2486-2492`, x25 text). Docstring of `msm` (`estimator.py` LTMLE parameters) drops "It requires `n_folds=1`" |
| docstrings | `fit_regimens_msm`'s "With outer cross-fitting the whole alternation is the unit of splitting" paragraph and the "per-regimen path no longer shares this construction" paragraph are rewritten to the 2.1 statement; module docstring gains one paragraph on the cross-fitted lockstep and the beta-free stitched initial |

### 2.3 Fold support and refusals per cell

The batched fold recursion calls `_fit_node_regression(..., fit_rows=outer_train, outer_fold=fold)`,
so `_require_regimen_followers` and `_check_outcome_varies` fire per cell and per training fold with
the shipped cross-fit remedy text. Rank: `check_projection_rank` runs once on the realized pooled
design (no per-fold rank, which the fold-local path needed). Every message is unchanged.

### 2.4 Clusters, weights, bands, bootstrap, replay (inherited, verified)

| piece | handling | evidence |
| --- | --- | --- |
| clusters (`id=`) | `LTMLE._folds` draws whole-cluster folds (X25 `check_integrity` at the call site); inner learner folds are grouped (`groups=data.cluster`); `_msm_estimates` already passes `cluster=data.cluster` and `reference_df=_reference_df(data, inference)` (x25: `estimator.py:2299-2318`) | T11; X25's `TestEveryTargetKind` gains `msm_regimen[...]` |
| observation weights | multiply the stacked loss weight and the finished curve row-wise, never $h_t$ (as in sample) | T9, M5 |
| bands | `_bands` over the coefficient estimates with cluster multipliers; skipped under a t reference or a non-inferential status (X24) | T12; study `simultaneous_coverage` pair |
| bootstrap (X20) | `bootstrap_design_kind` returns `None` for any `msm`, so the percentile output stays a diagnostic. Unchanged | T12 pins the kind is `None` at `n_folds=5` |
| truncation replay (`_refit_bound`) | goes through the shared driver `_fit_recursion` (`estimator.py:1950-2042`), so it re-runs the cross-fitted MSM | T12 |
| score diagnostics | pooled solve → `fluctuation.folds == ()` → `_longitudinal_msm_scores` emits one `solver` row per node and term, in sample or cross-fitted. After X27 nothing emits a `stitching` row (the only producer is `validation/longitudinal.py:588`; `assessment.py:49` only re-exports the constant, and the point-treatment report reads `row.ratio`, not `z`). So the whole stitching machinery is deleted (2.5 table B) | T6 |

### 2.5 Deletions (alpha: no compatibility)

Grep on `f71548ce` and `b8cc5244` lists these readers; each is deleted or rewritten as stated.
`ProjectionFluctuation.folds` and `Fluctuation.folds` stay (point-treatment `_solve_by_fold`).

Table A, the fold-local path and the slabs:

| item | where | action |
| --- | --- | --- |
| `_crossfit_msm`, `_FoldPass`, the `outer_fold`/`fit_rows`/`cumulative_at` parameters of `alternate` | `msm.py` | delete |
| unused import `FoldFluctuation` | `msm.py` | remove |
| `_FoldSolve`, `aggregate_fold_fluctuations` | `sequential.py:1380-1484` | delete |
| `warn_on_fold_convergence` | `sequential.py:1759` (sole caller `_crossfit_msm`); tests `test_pooled_longitudinal_targeting.py:800-830`, module docstring line 31 | delete with its tests |
| `prepare_node(fit_rows=, outer_fold=)` | `sequential.py:976-977`; the new fold recursion calls `_fit_node_regression` | delete both parameters |
| `Mechanism.treatment_by_fold`, `censoring_by_fold`, `cumulative_with_unbounded(fold=)` and its `LongitudinalError` | `sequential.py:213-235, 290-304` | delete |
| mechanism companion | `fit_mechanism` (`sequential.py:688-785`) calls `cross_fit_companion(..., companion_designs=designs)` only for the slabs | switch both calls to `cross_fit_predictions` with the same `predict_designs`, so the out-of-fold values are identical (3.5 confirms) |
| slab tests | `test_longitudinal_nuisance_diagnostics.py:735-740`; `test_sequential_design.py:276`; `test_pooled_longitudinal_targeting.py:183-205` (`_longhand_cumulative(fold=)`), `:313-334` (`_fold_slabs_differ_on_training_rows`, the T2 nonzero witness), M2 at `:357`, `:470-495` (`_longhand_recursion(fold_targeted=True)`) and `test_m3_...` at `:628`; `test_longitudinal_truncation_refit.py:445-466` (`test_crossfit_active_replay_rejects_a_fold_slab_mutation`) and `:701-706` (census witness via `cumulative_with_unbounded(fold=)`) | rewrite without slabs by refitting the fold-0 model inside the test; every witness stays nonzero and every mutation still fails |
| stale docstrings/comments | `dominant_failure` (`fluctuation/iterative.py:205`, "longitudinal outer recursion"); the `Mechanism` field comment; `_fit_regimen_crossfit`'s "fold slabs ... serve the engine-level cross-fitted working model alone"; `test_longitudinal_msm_submodel.py:287`; `test_ltmle_msm.py:156`, `:240-246` | rewrite |

Table B, the stitching-row machinery (no producer remains):

| item | where | action |
| --- | --- | --- |
| `STITCHED_SCORE_Z_TOLERANCE` | `validation/longitudinal.py:87`; re-export and `__all__` in `assessment.py:49, 67` | delete |
| `LongitudinalScoreDiagnostics.z_tolerance`, `LongitudinalScoreRow.z` and its frame column | `validation/longitudinal.py` | delete |
| `_standardized_score` | `validation/longitudinal.py` (sole caller `:538`) | delete |
| the `fluctuation.folds` branch of the solver rows and the stitching branch | `validation/longitudinal.py:541-555, 560-590` | delete |
| `stitching` branch of `_score_item` | `assessment.py:2801-2802` | delete |
| test | `tests/e2e/test_ltmle.py:170-185` (`test_clustered_stitching_uses_clusters_as_the_independent_units`) | delete |
| docstrings | `validation/longitudinal.py:63-87, 185-200, 231-234, 615-622`; `assessment.py:2505-2520` | rewrite to "one `solver` row per node, in sample or cross-fitted" |
| docs | grep `docs/` for `stitching`, `z_tolerance`, `fold-fluctuated working-model` (`longitudinal-tmle.md:355-357`, the assessment guide) | rewrite (step 9) |

Removing slab prediction cannot move any number: production values come from `predict_designs`
(prediction only, no RNG). Probe 3.5 confirms.

### 2.6 Compositions

| composition | status after X27 | test |
| --- | --- | --- |
| end of study: static, dynamic (`rule_kind="known"`), categorical nodes | supported | T1-T8 |
| survival: (regimen, horizon) cells, horizon trend terms | supported | T10 |
| competing risks: one projection per cause, shared nuisances | supported | T10 |
| identity / log / logit links | supported | T7 |
| observation weights | supported | T9 |
| `id=` in sample and cross-fitted | supported (X25 rules) | T11 |
| `q_bounds=None` with a continuous outcome above one fold | refused, unchanged message (`_refuse_unbounded_cross_fitted_scale`, x25) | T13 |
| `msm=` with `reference=` | refused, unchanged | existing |
| `msm=` with a policy cell (after F1) | F1's responsibility (2.9) | F1 |

### 2.7 Refusals after X27, exact messages

| request | raise | message |
| --- | --- | --- |
| `LTMLE(msm=..., n_folds>1)` | none | **deleted** |
| `msm=` with `reference=` | `ValueError` | unchanged (`estimator.py:2478-2485`) |
| cross-fitted continuous outcome, `q_bounds=None` | `LongitudinalError` | unchanged (x25 `_refuse_unbounded_cross_fitted_scale`) |
| a training fold with no follower of some cell at a node | `LongitudinalError` from `_require_regimen_followers` | unchanged; the regimen label in it is the cell's |
| rank-deficient realized design | from `check_projection_rank` | unchanged |
| `id=` with one cluster under cross-fitting | `UserWarning` then `ValueError("cluster-respecting cross-fitting needs at least 2 clusters")` | unchanged |

No new refusal is added. F1's R12 (aimed at `_crossfit_msm`) loses its target; see 2.9.

### 2.8 Docs claim, in one place

`msm-projections.md` "The longitudinal projection": replace "**The longitudinal projection requires
`n_folds=1`.**" with a paragraph "**Cross-fitting pools the update.**" (2.1 in STE prose: fold
recursions untargeted; one stacked fluctuation per node over every follower; a link round re-solves
the pooled update only; base result and steps; inherited conditions; evidence = the new study and
T1-T13; limits: survival, competing-risk, weighted and clustered MSM compositions are fast-tier
exact identities only, no repeated-sampling cell; the `lmtp` pairing compares two constructions and
carries the `9996b04` caveat). The theory sentence is 2.1's remainder statement.
Variations table: the longitudinal `msm=` row drops "It requires `n_folds=1`"; the row
"point-treatment `"fold"` against longitudinal `n_folds`" is rewritten (longitudinal pools).
Evidence table (`:281`) gains the new study row.

### 2.9 Policy cells and F1 ordering (decision, orchestrator sign-off recorded)

This reverses the earlier orchestrator instruction recorded in F1-plan (lines 4-5, Q4: "X27's
contract is extended only for the cross-fitted MSM remainder"). The orchestrator **approved** the
reversal (X27 before F1; F1 takes cross-fitted policy cells) and has amended `F1-plan.md`, including
the policy carry in the fold recursion.

Decision: **X27 ships before F1, without policy cells; "cross-fitted `msm=` over policy cells" moves
into F1's contract.** Reasons:

1. X27 deletes `_crossfit_msm`, so F1's R12 (an internal refusal inside it) has nothing to attach
   to. Keeping the fold-local path alive only to host R12 would preserve the forbidden construction.
2. After X27, cross-fitted MSM is the composition of two pieces F1 already touches: the per-regimen
   pooled policy carry (F1 2.3/T8, inside `_pooled_targeting`) and the stacked pooled update
   (`_pooled_msm_targeting`, this row). F1's policy carry `np.where(at_risk, sum_j q_t(j) *
   carried_by_arm_j, _FILLER)` lands in both pooled functions and in `one_pass`; no new theory
   (fixed-dimension stack, chain rule with a known weight).
3. Swapping the order (F1 first) would make F1 add R12 to code X27 then deletes, and would make X27
   wait for the larger F1.

X27's roadmap edit (step 10): delete X27; append to F1's acceptance "cross-fitted `msm=` over policy
cells, through the pooled stacked update, with the T19 saturated reduction at `n_folds=5`". Required
F1-plan amendment (applied by the orchestrator): delete R12 and the `_crossfit_msm` bullet of 2.11;
add the carry to `_pooled_msm_targeting`; add the untargeted per-arm carry
$\sum_j q_t(j)\,\bar Q^0_{\text{by arm } j}$ to `untargeted_fold_recursion` in both the per-regimen and
the batched MSM fold recursions; T19 parametrized over `n_folds in (1, 5)`; T12 drops R12. Step 1
re-checks that the amendment is in `F1-plan.md`. Fallback if F1 finds a step not covered: a public `CapabilityError` at `LTMLE.fit` before
any learner, "msm= over the stochastic policy {label!r} is not supported above one fold; docs/roadmap.md
<new row> tracks it. Pass n_folds=1 for the evidenced in-sample working model over policy cells.",
with a new roadmap row opened by F1 (orchestrator assigns the ID). X27 adds no guard for policy
cells because none exist on its base.

---

## 3. Evidence

### 3.1 Fast-tier tests

Cheap learners only (`LinearRegression`, `LogisticRegression(max_iter=1000)`,
`law.CellMeans`, `KnownLongitudinalMechanism`), `n_folds=5` unless marked. New file
`tests/unit/test_cross_fitted_longitudinal_msm.py`; edits in the files named.

| id | what it checks | kind |
| --- | --- | --- |
| T1 | **saturated reduction above one fold**: `tests/e2e/test_ltmle_msm.py` `FOLD_COUNTS = [1, 5]` for `TestASaturatedModelIsThePerRegimenReport` (both tests: identity at rel 1e-11 / IC rtol 1e-10; logit `expit(beta_r)` rel 1e-9). Add a survival (regimen × horizon indicators) and a competing-risk (per cause) case at `n_folds=5`, and a case with a dynamic plan (`rule_kind="known"`) and a three-level categorical node | exact identity vs the evidenced cross-fitted per-regimen report (lmtp-paired studies) |
| T2 | stitched initial of every cell `np.array_equal` the per-regimen `untargeted_fold_recursion` for that (plan, horizon, cause), and equals the longhand of `test_pooled_longitudinal_targeting._longhand_recursion` (LinearRegression on fold training rows) | exact |
| T3 | **acceptance "stacked delta-method curve"**: from the returned steps, longhand $M^{-1}\sum_c h\,(dm/d\eta)\varphi[\sum_t h^c_t(Z-\bar Q^*)+\bar Q^*_1-m]$ with `M` from a longhand weighted LS (identity) equals `influence_curves` to 1e-12, on an **unsaturated, nonuniform-h** model (the in-sample study's DURATION / PROJECTION_WEIGHT). Second case: `link="logit"`, longhand `M` with its curvature term and the covariate at the reported `beta`, following `_influence`'s own convention | exact |
| T4 | pooled score: at every node, $\lvert\sum_i\sum_c w h h^c_t (dm/d\eta)\varphi (Z-\bar Q^*)\rvert$ / scale ≤ `tol` over **every follower**, per term, with the covariate `fit.fluctuation_design`; and $P_n D^*_\beta$ ≤ 1e-8 relative. Also on the dynamic-plan and three-level-node fit of T1 | exact (solver) |
| T5 | nonzero witnesses: with `DummyRegressor`/`DummyClassifier` outcome learners, every node's `epsilon` is nonzero in every component (`_assert_epsilon_witness`); the cross-fitted `beta` differs from the in-sample `beta` on the same frame (≥ 1e-6) | nonzero |
| T6 | `diagnostics()`/`score_equations` rows: one `solver` row per node × term, no `stitching` row, verdict true; the row schema and frame columns have no `z`; `cleverly.assessment` has no `STITCHED_SCORE_Z_TOLERANCE` | exact |
| T7 | links: log and logit alternation converges (`alternation.converged`, ≥ 2 rounds on the unsaturated model). `fit.fluctuation_design` equals `model.fluctuation_design_at(beta_in)` exactly, with `beta_in` the last round's input (from a spy on `fluctuation_design_at`), and separately `max|beta_in - beta_reported| / (1 + max|beta_in|) <= tol`. **No learner is refit after round 1**: a counting learner with a class-level counter (survives `sklearn.clone`) sees K × Σ_cells(horizon of cell) fits, on an end-of-study and a survival grid | exact + witness |
| T8 | leakage witness: with a 1-NN (`KNeighborsRegressor(n_neighbors=1)`) pseudo learner on a continuous history, perturb the outcome of one row in fold k; every cell's stitched `initial` for fold k's rows is unchanged at every node, and at least one row outside fold k moves at the outcome node | nonzero + exact |
| T9 | weights: saturated reduction (T1) with non-constant `weights=`; T4 with weights in the score | exact |
| T10 | survival and competing: unsaturated horizon-trend model, T3 and T4 hold; per-cause projections share the mechanism object (identity `is`) | exact |
| T11 | clusters (X25): `id=` at J=40 (normal, band built) and J=12 (t(10), band skipped with `NO_T_REFERENCE_BANDS`); SE equals $\sqrt{J\,\widehat{\mathrm{var}}(S_j)/n^2}$ of the coefficient curve exactly, with `ddof=1` as `inference/cluster.py:158`; folds whole-cluster; replace X25's `TestTheWorkingModelStaysRefused` (x25 `test_clustered_cross_fitted_ltmle.py:605`) by this; X25's `TestEveryTargetKind` iterates `msm_regimen` | exact |
| T12 | surroundings: `result.simultaneous` built from the coefficient curves (same seed reproduces `simultaneous_bands(estimates, ...)`); `bootstrap_design_kind(...) is None`, and a cross-fitted MSM fit with `n_bootstrap=20` runs and returns its diagnostic percentile output; truncation replay over the cross-fitted MSM runs and equals a fresh fit at the replay bound; `coefficients(scale="ratio")` on a log link; `CausalStudy` with `MSMProjection(regimens=...)` and the default `CrossFitting` equals the engine fit | exact |
| T13 | refusals of 2.7 pinned with exact strings; the deleted message appears nowhere in `src/`, `docs/`, `tests/` (a grep test that builds the string at runtime from fragments, so it cannot match itself) | exact |
| T14 | in-sample limit: discrete law, `CellMeans` for every nuisance, n = 20,000. First measure $\lvert\hat\beta_{cf}-\hat\beta_{in}\rvert/\widehat{SE}$ on 5 pre-listed seeds (0-4), then pin one bound for all five with at least 3× headroom over the largest measured ratio, recorded in the test. The seed is not chosen after the fact. The in-sample fit is the one paired with R `ltmle` | deterministic agreement |

Rewritten existing tests: `test_longitudinal_msm_submodel.py` `TestEachOuterFoldGetsItsOwnPass`
(becomes "each fold runs an untargeted recursion and no fold solves a fluctuation": spy on
`solve_fluctuation`, called exactly once per node per alternation round, all in the parent, with
`fitted_on` covering every follower) and `TestTheCrossFittedPassRetainsItsLearnerDiagnostics` (kept;
one record per cell, node and fold); `test_ltmle_msm.py`
`test_cross_fitted_diagnostic_pools_cells_and_uses_the_stitched_design` (delete: the stitching probe)
and `test_cross_fitted_working_model_inference_is_refused_pending_evidence` (delete; T13 replaces).

### 3.2 Mutation controls (in-test monkeypatch; no source mutation; never run two at once)

| id | mutation | must fail |
| --- | --- | --- |
| M1 | **fold-local fluctuation**: patch `_pooled_msm_targeting`'s `fitted_on` to each fold's training followers and solve per fold, stitching held-out targeted rows (the deleted construction, rebuilt in the test) | T1 (saturated reduction misses by > 1e-6) and T4 (pooled relative score > 1e-3) |
| M2 | **in-sample nuisances**: fold recursion with `fit_rows=None` | T8 (the perturbed row's own prediction moves) and T2 |
| M3 | targeted carry inside the fold recursion (the pre-RM18 construction) | T2 |
| M4 | projection weight `h` dropped from the stacked loss weight | T4 under the declared `h` and T3 |
| M5 | observation weights dropped from the stacked loss | T9 weighted score |
| M6 | `beta` frozen at its first-round value in the link covariate | T7 design identity and T4 |
| M7 | the fold-0 refit treatment model's prediction used as the out-of-fold cumulative (rebuilt M2 of `test_pooled_longitudinal_targeting.py`) | the clever-covariate reciprocal check |
| M8 | clusters: rows of one cluster split across folds | X25's `check_integrity` raises (inherited; T11 asserts it for an MSM fit) |

### 3.3 Comparators

| comparator | cross-fitted longitudinal MSM? | use |
| --- | --- | --- |
| R `ltmle` 1.3-0 | MSM in sample only (`ltmleMSM`, quasibinomial projection; a different estimand) | indirect: T14 and the study's `in_sample_agreement` quantity tie the cross-fitted fit to the in-sample fit, which `longitudinal-msm` pairs with projected `ltmle` regimen fits |
| R `lmtp` 1.5.4 (`lmtp_crossfit_adapter.R`, exact folds, exact density ratios) | no MSM; cross-fits each regimen with a **training-fold fluctuation** | **paired reference**: "lmtp projected cross-fitted regimen fits", the fixed projection of four `lmtp` regimen fits and their joint per-unit EIFs, on the same panels and the same fold column. Construction labels `POOLED_LONGITUDINAL_CROSS_FIT` vs `TRAINING_FOLD_FLUCTUATION`, as `canonical-ltmle-crossfit` declares. Paired verdicts compare two constructions with the same first-order limit |
| R `tmle3` | point treatment only | no |

This amends the X25 sentence "the study is unpaired". The projection of four `lmtp` regimen fits by
the fixed identity-link map is the same estimand, because the design has no effect modifier. The
new page and the `evidence.md` row state the two construction differences: (1) a training-fold
fluctuation against the pooled one; (2) four separate scalar targetings against one stacked
p-dimensional targeting. They repeat the existing caveat: upstream commit `9996b04` classifies the
1.5.4 training-fold update as a bug, and the paired verdicts validate neither fold-local update. The
smoke confirms that `lmtp_ltmle/run_study.R`'s `fit_plan` runs the static `early` plan (1, 0);
`canonical-ltmle-crossfit` runs only `never`, `always` and the rule.

### 3.4 Registered study `cross-fitted-longitudinal-msm` (gated)

| item | declaration |
| --- | --- |
| modules | every imported study module (`canonical_crossfit_longitudinal_msm.py`, `crossfit_longitudinal_msm_properties.py`, `canonical_longitudinal_msm.py`, `longitudinal_msm_properties.py`, `ltmle_crossfit_properties.py`, `canonical_ltmle.py`, `discrete_law_longitudinal.py`, and whatever else the import walk reaches, e.g. `fractional_glm.py`), the evidence files the sibling records list, both R runners (`lmtp_ltmle/run_study.R`, `lmtp_ltmle_msm/run_study.R`), `lmtp_crossfit/Dockerfile`, `lmtp_crossfit/audit.py`, `lmtp_crossfit_adapter.R`, so `test_study_provenance` passes |
| record | name "cross-fitted longitudinal MSM projection", slug `cross-fitted-longitudinal-msm`, artifacts `tests/canonical/lmtp_ltmle_msm/`, document `docs/technical-reference/method-evidence/cross-fitted-longitudinal-msm-projection.md`, `implementation="cleverly-cross-fitted-ltmle-msm"`, `reference="lmtp projected regimen fits"`, `Margins()`, `publication_policy="gated"`, runner `tests.studies.canonical_crossfit_longitudinal_msm`, properties `tests.studies.crossfit_longitudinal_msm_properties` |
| law and estimand | the in-sample study's: `make_longitudinal(censoring=True)` panels, regimens never/always/early/rule, `DURATION`, `PROJECTION_WEIGHT`, terms `(intercept)`, `duration` (imported from `canonical_longitudinal_msm.py`, **not edited**, so `longitudinal-msm` provenance does not move) |
| subject | the in-sample subject with `n_folds=5`, `learner_folds=2`, `QuasiBinomialGLM` outcome and pseudo learners, `KnownLongitudinalMechanism` (supplied to both sides), `G_BOUNDS`, `simultaneous=False`, `max_iter=100`, `tol=1e-10`, `random_state=0`. The realized fold column is exported to R |
| primary | scenario `censored_regimen_projection`, n = 2,500, R = 800 (the in-sample count); MC SD of coverage at 0.95 is 0.0077 |
| R runner | new `tests/canonical/lmtp_ltmle_msm/run_study.R`: `fit_plan` of `lmtp_ltmle/run_study.R` for the four plans + the projection block of `ltmle_msm/run_study.R`. Reuses the `lmtp_crossfit` Dockerfile and adapter; R-runner hash gated (list in `modules`) |
| property families (discrete law `tests/discrete_law_longitudinal.py`, truth `coefficients(law.PROBS)`, `CellMeans`/Dummy learners, `n_folds=5`) | `double_robustness` 2 terms × 4 configs, R=1,000, n=2,000; `root_n_and_efficiency` n ∈ {500, 2,000, 8,000}, R=700; `root_n_rate`; `interval_calibration` (correctly_specified, shrunken_se_control, noise_control) R=4,000, n=2,000 (MC SD 0.0034); `type_i_error` duration sharp null R=800, n=4,000, with `power` duration alternative; `targeting_necessity` (targeted, untargeted); `projection_necessity` (declared, uniform weights). Same shared verdict functions and constants as `longitudinal_msm_properties.py` (`EFFICIENCY_RATIO_BAND`, `SHRUNKEN_SE_FACTOR`, displacements) |
| added families | `crossfit_overfitting` (`cross_fitted_msm`, `in_sample_control`): R=8,000, n=1,000, `crossfit_overfitting_verdicts`. Subject: the four regimens of `canonical_longitudinal_msm` with `DURATION` and `PROJECTION_WEIGHT` (unsaturated; `_overfit`'s two regimens would make it saturated), the `_overfit` trees (`DecisionTreeClassifier/Regressor(min_samples_leaf=1)`, `learner_folds=5`), `KnownLongitudinalMechanism`, `n_folds=5` against `n_folds=1`, on `make_longitudinal`'s continuous-history law; truth = `project_means` (`canonical_longitudinal_msm.py:161`) of `make_longitudinal`'s `ey_regimen` values. The smoke measures the per-fold refusal rate (`_require_regimen_followers`, `_check_outcome_varies`); failures follow the rule below. `link_calibration`: the duration coefficient under `link="logit"`, `correctly_specified` vs `shrunken_se_control`, R=4,000, n=2,000; truth by a longhand Newton solve of the weighted logistic projection of the law's regimen means (not `solve_projection`). `simultaneous_coverage` (`cross_fitted_msm__simultaneous_band`, `__pointwise_joint_control`) over the two coefficients, RM36 harness; R by RM36's power rule (2,400, raised to 4,000 or 9,600), fixed in the declaration commit |
| reported quantity | `in_sample_agreement`: at n=8,000, on the **same draws** as the `root_n` cell (paired by construction), the mean of $\lvert\hat\beta_{cf}-\hat\beta_{in}\rvert/\widehat{SE}$ (700 extra in-sample fits), quoted through `claims.py` |
| seeds | a new `SEED` constant, fixed in the declaration commit and checked unused by any registered study. Primary draws use `draw_replicate(STUDY, ...)` under the new `SEED` (not `longitudinal-msm`'s seeds). Property draws use `stream_seed(STUDY, "property_sample", <family>, <cell label>, r)`, labels disjoint across cells except declared pairs: `crossfit_overfitting` uses one `paired` label for both arms (as `ltmle_crossfit_properties`); `targeting_necessity`, `projection_necessity` and the calibration controls reuse their positive cell's draws, as the in-sample study does; `in_sample_agreement` reuses `root_n_and_efficiency/n_8000`. `declared_cells()` exposes every cell for the collision and truth-binding gates |
| failure rule (all cells) | a replicate that raises (a per-fold follower or outcome-variation refusal, an alternation that does not converge) is **not** redrawn. Before declaration a failure-only probe (2,000 draws per cell, no estimates) measures the failure probability. A cell with any probe failure is dropped before declaration and its gap stated as a page limit (this includes R2's logit cell). For the run itself the harness refuses a study with a failed replicate (`properties.py:505-510`); a failure in a declared cell in the full run is treated as red: the red-cell policy below applies and the failure count is published. Never redraw or reseed after a result |
| descriptions | every new scenario, estimand, family and cell in `tests/studies/evidence/descriptions.py` |
| design power (declaration commit) | Clopper-Pearson pass probability of each positive coverage cell at true coverage 0.935/0.94/0.945, and of each control at its expected value; `crossfit_overfitting` control power from the `canonical-ltmle-crossfit` artifact. R is fixed there, before any run |
| smoke (before declaration) | 20 replications per cell, disposable output; R smoke of the new runner on one replicate, plus the exact identity "R projection of lmtp regimen EIFs equals the Python projection of the same EIFs" to 1e-10; times per fit |
| budget | the per-family table below; the declaration commit replaces it with a measured table (cells, R, n, fits, seconds per fit). A cross-fitted fit costs about K = 5 times an in-sample fit. R `lmtp`: 800 × 4 plan fits at 2-4 s ≈ 2-3.5 CPU-hours. Python phase then R phase, never concurrent |
| red-cell policy (declared now) | gated. If the first full run is red: stop, look for a defect. A defect found is fixed and the study regenerated once, with the revision declared in `tests/canonical/provenance-revisions.md`. If none is found, there is no re-run: publish that run under `publication_policy="reporting"` with an owner row declared now as "finite-sample limits of the cross-fitted longitudinal MSM projection: the listed red cells of `cross-fitted-longitudinal-msm`" (ID assigned by the orchestrator at that time). Never move a margin, R, n, the law, the learners or the fold count after a result |

Budget sketch (fits per family; a control that reuses its positive cell's fit adds no fits):

| family | cells × R | n | fits |
| --- | --- | --- | --- |
| primary | 1 × 800 | 2,500 | 800 (+ R `lmtp` 3,200) |
| double_robustness | 4 configs × 1,000 (terms share fits) | 2,000 | 4,000 |
| root_n_and_efficiency + `in_sample_agreement` | 3 × 700 + 700 in-sample | 500-8,000 | 2,800 |
| interval_calibration | 1 × 4,000 (controls reuse) | 2,000 | 4,000 |
| type_i_error, power | 2 × 800 | 4,000 | 1,600 |
| targeting_necessity, projection_necessity | positive reuses DR fits; + 1,000 untargeted, + 1,000 uniform | 2,000 | 2,000 |
| crossfit_overfitting | 2 × 8,000 | 1,000 | 16,000 |
| link_calibration | 1 × 4,000 (control reuses) | 2,000 | 4,000 |
| simultaneous_coverage | 2,400-9,600 (control reuses) | 2,500 | 2,400-9,600 |

Total about 38,000-45,000 Python fits; at 0.2-0.6 s each, 3-8 CPU-hours; about 1 hour wall on 16
cores including the R phase.

### 3.5 Studies that must not move

Single-fold `fit_regimens_msm` path and the per-regimen cross-fit are refactored (2.2, 2.5). Before
any edit, record (local-only, never committed) estimates, ICs and every `SequentialStep` array for
one replicate of the subjects of `longitudinal-msm`, `canonical-ltmle-crossfit`,
`canonical-ltmle-survival-crossfit`, `canonical-ltmle-competing-crossfit`,
`canonical-weighted-ltmle-crossfit`, `canonical-categorical-ltmle-crossfit`, X25's
`clustered-cross-fitted-ltmle`, and F-studies merged by then; after the edit, assert `np.array_equal`.
Any difference is a defect in the refactor, fixed before going on, not a regeneration. No `tests/`
module of a registered study is edited (only imported), so no provenance declaration is needed. The
notebook `docs/examples/msm-projections.ipynb` changes in one markdown cell only (no re-execution).

---

## 4. Ordered checklist

1. Wait for X8, X24, X25 (and their studies) on `origin/main`. `git merge origin/main` into
   `agent/beta-x27`. Re-grep every locator in this plan; confirm X27 row/section exists and the
   `msm=` message names X27; confirm F1 has not merged (if it has, stop and re-plan 2.9); confirm
   `F1-plan.md` carries the 2.9 amendment (R12 gone; both pooled functions and the fold recursion
   carry the policy).
2. Use the worktree venv; assert `cleverly.__file__` is under the worktree. Record the bit-identity
   baseline of 3.5 (plans dir, LF).
3. `sequential.py`: extract `untargeted_fold_recursion`; per-regimen path calls it. Run the baseline
   comparison (must be equal).
4. `msm.py`: batched per-fold cell recursion; `_pooled_msm_targeting`; `_alternate` shared loop;
   new `fit_regimens_msm` branch; delete `_crossfit_msm`, `_FoldPass`. Docstrings (2.2).
5. Apply 2.5 tables A and B in full (fold-local path, slabs, `cross_fit_companion` to
   `cross_fit_predictions`, `warn_on_fold_convergence`, the `prepare_node` parameters, the stitching
   machinery in `validation/longitudinal.py` and `assessment.py`, stale docstrings). `estimator.py`: delete the refusal; edit the `msm` parameter docstring. Re-run baseline.
6. Tests T1-T14 and M1-M8; rewrite the existing tests of 3.1/2.5. Fast suite green.
7. Study modules (`canonical_crossfit_longitudinal_msm.py`, `crossfit_longitudinal_msm_properties.py`),
   R runner, registry entry, descriptions; design-power table; smoke (Python, then R); measure
   times. Declaration commit (record, cells, R, budget, red-cell policy of 3.4) **before** any full run.
8. Push `agent/beta-x27` (run guard), then run the study once, last, on all cores with nothing else
   running: Python phase, then R phase. Write artifacts LF; verify manifest hashes;
   `python -m tests.studies.evidence.document --slug cross-fitted-longitudinal-msm`.
9. Docs: `msm-projections.md` (2.8; lines ~112-114, variations rows, evidence table `:281`);
   `longitudinal-tmle.md` (`:274` drop "It requires `n_folds=1`"; `:351-357` replace both
   paragraphs with the pooled statement and delete the "engine keeps a fold-fluctuated path" one);
   `scope-and-refusals.md:60` delete the row; `evidence.md:326` extend the working-model row
   (cross-fitted evidence, paired with projected `lmtp`; limits); `index.md:29` add the gated
   cross-fitted study; `user-guide/longitudinal.md:173` rewrite; `examples/msm-projections.ipynb`
   "Where to go next" sentence; `natural-extension-verdicts.md` add an X27 row "shipped" if the page
   lists X25-born rows; the validation grid row; `docs/architecture-invariants.md:490-506` (add:
   under cross-fitting the fold recursions run per cell and untargeted, only the pooled update is
   lockstep, and no pooled coefficient and no `beta` returns to a fold regression);
   `method-evidence/ordinary-longitudinal-msm-projection.md:135-136` ("Cross-fitted ... remains
   refused"): find whether the text comes from the registry or `descriptions.py`, edit that source,
   and regenerate the page with `tests.studies.evidence.document`, never by hand;
   `msm-projections.md` "Under a link, one round of the alternation is a whole backward pass":
   scope it to `n_folds=1` and add the cross-fitted sentence (a round re-solves the pooled update
   only); re-grep `docs/` for `fold-fluctuated working-model`, `stitching`, `z_tolerance`,
   `STITCHED_SCORE`; the new method-evidence page with its
   measured-values table and limits (no repeated-sampling cell for survival, competing, weighted or
   clustered MSMs; `lmtp` compares two constructions; learner caution).
10. `docs/roadmap.md`: delete X27's grid row and section; add the policy-cell clause to F1 (2.9);
    rewrite every `#x27-` link (scope-and-refusals, msm-projections, longitudinal-tmle,
    natural-extension-verdicts) to the owning doc anchor. Tell the orchestrator to amend
    `F1-plan.md` (2.9).
11. `ruff format` + `ruff check` (whole tree), mypy, fast suite, `python -m tests.prose` then
    `--update`, judge findings in `tests/prose-report.md`, `nox -s docs`. PR body: the default
    change (`LTMLE(msm=...)` now cross-fits with 10 folds), the deletions, the study and its command.

---

## 5. Risks and open questions (with decisions)

| id | risk / question | decision |
| --- | --- | --- |
| Q1 | Is the beta-free stitched initial (link rounds re-solve only the pooled update) a different estimator from "in-sample alternation, cross-fitted"? | It is the Steps 1-4 construction applied to the stacked cells: fold regressions carry untargeted predictions in the shipped per-regimen cross-fit, so the MSM must too. T1 (logit saturated reduction) and T7 pin it. Documented as the one intended asymmetry with the in-sample path |
| Q2 | Pair with `lmtp` or stay unpaired (X25's sentence)? | Pair, as the projected reference (3.3): parity with the pinned comparator is the priority, the adapter and both R blocks exist, cost ≈ 2-3.5 CPU-hours. Verdicts labelled as two constructions |
| Q3 | Delete the fold slabs, or keep them unused? | Delete (alpha; no reader remains). M7 rebuilds its mutation without them |
| Q4 | Policy cells | 2.9: X27 first, policy-cell cross-fit moves to F1. Orchestrator approved; F1-plan amended (including the fold-recursion carry) |
| Q5 | Survival / competing / weighted / clustered MSMs get no repeated-sampling cell | Accepted limit: unsaturated survival, competing-risk, weighted and clustered projections have fast-tier exact identities only (T3, T4, T9, T10, T11). Only a saturated design reduces exactly (T1) to a per-regimen cross-fitted fit that a registered study covers. The in-sample page has the same limit (`ordinary-longitudinal-msm-projection.md:142`). Page states it. Not a roadmap item |
| R1 | `crossfit_overfitting` may read red (trees, n=1,000) | design power fixed before the run; red-cell policy 3.4; never tune |
| R2 | logit `link_calibration` alternation fails to converge on a replicate | the 3.4 failure rule: failure-only probe of 2,000 draws before declaration; any failure drops the cell (stated as a limit); a failure in the full run is red under the red-cell policy (decided now; no law/learner change, no redraw) |
| R3 | Refactor of `_fit_regimen_crossfit` changes bits | 3.5 baseline; any difference is fixed, never regenerated |
| R4 | Merge conflicts with X25 in `msm.py`/`sequential.py`/`estimator.py`; F1 also edits them | start after X25 merges; F1 rebases on X27 |
| R5 | Memory: batched per-fold recursion holds C × T arrays of n/K rows per worker | same order as today's `_FoldPass`; measured in smoke |

---

## Review disposition (`X27-plan-review.md`, rev 1 to rev 2)

| finding | disposition | where |
| --- | --- | --- |
| 1 T7 design identity | adopted; confirmed in code (`_Pass.design` comment: it differs from the reported `beta` by up to `tol`). T7 checks against the last round's input `beta`; the recorded design is the last pass's on both paths | 2.2 "last-pass design", T7 |
| 2 deletion inventory | adopted in full | 2.5 table A, D2, step 5 |
| 3 stitching machinery | adopted: delete the constant, `z_tolerance`, `z`, `_standardized_score`, the dead branches and the e2e test | 2.4, 2.5 table B, T6, step 9 |
| 4 overfitting cell | adopted: four regimens, unsaturated, `project_means` truth (exists at `canonical_longitudinal_msm.py:161`), refusal rate measured | 3.4 |
| 5 seeds and failures | adopted: new `SEED`, stream keys, paired reuse, one failure rule | 3.4, R2 |
| 6 docs inventory | adopted | step 9, 2.8 |
| 7 remainder step | adopted, with the arXiv v4 verification and published locators | 2.1, 2.8 |
| 8 test details | adopted (T14 five-seed bound, T3 logit, T7 count and class counter, T8 wording, T13 runtime string, dynamic and three-level cells, T12 bootstrap run, T11 `ddof=1`) | 3.1 |
| 9 F1 sign-off and fold carry | adopted; orchestrator sign-off recorded; F1-plan amended by the orchestrator | 2.9, step 1, Q4 |
| 10 `lmtp` pairing caveats and modules | adopted | 3.3, 3.4 modules |
| 11 budget and red-cell wording | adopted: per-family table; no re-run when no defect | 3.4 |
| 12 Q5 wording | adopted | Q5 |

No finding rejected.

## Orchestrator decision (after X27-impl-review.md finding 1)

Plan 3.4's failure rule ("a failure in a declared cell in the full run is treated as red ... the
failure count is published") is not executable: the shared harness (`properties.py` summarize
check) refuses any cell that lost a replication, so one raise aborts the run. The orchestrator
decided the harness-supported rule, as X25 declares: the 2,000-draw failure-only probe may drop a
fit set before the run; a failure in the declared run stops it, the failing cell drops to its
red-cell owner row with its gap and failure count stated as a page limit, and the run repeats
without that cell with no other change. The study module, the properties module and the design
test state this rule.
