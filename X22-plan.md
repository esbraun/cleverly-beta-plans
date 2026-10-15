# X22 and X33 plan: targeting and fitting options

Revision 3.2.1 (2026-10-15), Part I against `cleverly-tmle` main at `92671c64`. Revision 3.1 is saved
as `_x22_plan_rev3.1.md`, revision 3 as `_x22_plan_rev3.md`, revision 2 as `_x22_plan_rev2.md`, revision 1 as `_x22_plan_rev1.md`. Every file:line in Part I was read at
`92671c64` unless a branch is named. Part II keeps its rev 2 anchors and adds rev 3 notes only
where Part I forces a change.

- **Part I, row X22**: (a) best iterate, (b) stopping rule, (c) step bound, (f) per-arm outcome fit,
  (g) C-TMLE patience, (h) treatment-mechanism covariates. No registered study.
- **Part II, row X33**: (d) ratio trim, (e) Markov order, (i) node bounds, (j) pooled hazards, and
  the registered study `survival-node-bounds`. Its (d), (e) and (j) are built on
  `origin/claude/project-thread-7ib1e3` (`X33-progress.md`).

A reader needs no other file to implement Part I. Section 0 gives the comparator conventions that
the tests transcribe.

---

## Rev 3.2. Disposition of `X22-plan-review-rev3.1.md`

All 3 findings are adopted. None is rejected.

| id | severity | disposition | changed sections |
| --- | --- | --- | --- |
| F1 DRTMLE exits read a stale `rule_ratio` (`"benkeser"` order, `targeting.py:1943`; missing-outcome reduction, `:2200` then `:2251-2294`) | blocker | adopted. A new pure function `rule_ratio_at` computes thresholds and the ratio from the scores and contributions at the pair being judged. `_restated_outcome_score` takes the `StopContext` and refreshes `thresholds` and `rule_ratio` at the restated pair, with `sd_j` from the restated `Q*`. The missing-outcome loop computes the outcome ratio from the restated `standard_score` and `extra_score` it already builds. No DRTMLE exit reads the solver's ratio. Point IPSI is unchanged: its outcome solve (`:858`) is the last step of each round. The test now recomputes the ratio by hand at the reported pair, with a stale-ratio witness and a mutation control | I-2.1, I-3.2, I-5 (G3b) |
| M1 `rule_bound_se` statement and `se_j` | minor | adopted. `se_j = sd_j/sqrt(n_u)`, the threshold's own SE, which equals the package variance (`inference/cluster.py:152`, `:158`). `residual_se <= rule_bound_se` holds for a fit that met its rule. A score-column arm row is "about `c`", and the test computes it | I-1.2, I-2.4, I-3.2 |
| M2 `meta.json` dirty flag | minor | adopted. It records the sha256 of `git diff HEAD` and of the untracked files under `src/`. `compare` refuses only when tree, HEAD and diff hash are all equal | I-3.1, I-5 (G1) |

Rev 3.2 changes a test and the exit plumbing of F4. It changes no theory claim, scope or pinned
text, so it needs no further review beyond a check of the I-2.1 table.

---

## Rev 3.1. Disposition of `X22-plan-review-rev3.md`

All 16 findings are adopted. None is rejected. The reviewer's scripts and logs are in
`reviews/x22/` of this repo.

| id | severity | disposition | changed sections |
| --- | --- | --- | --- |
| F1 base side imports the main checkout | blocker | adopted. Base sides run with `PYTHONPATH=<worktree>/src:<worktree>`. `replay --write` and the pins record `cleverly.__file__`, the source tree's HEAD and its dirty flag in `meta.json`. `compare` exits 2 on one source unless `--same-source`. An A/A control runs at the base. The base is re-written and re-pinned after every merge of `origin/main` | I-3.1, I-5 (G1, G13), II-3.1 |
| F2 two-arm coverage column is not a bound | blocker | adopted. **Theory changed**: the threshold uses the full arm curve, so a contrast has no a priori bound. The contrast column is removed. The contrast claim is the computable `b <= c * sum_j |g_j| se_j / se_contrast` plus the realised line. A counterexample test is added | I-1.2, I-2.4, I-3.2, I-4 |
| F3 replay list omits 30 studies | major | adopted. The tool builds the list from the registry minus a declared exclusion list. The budget is re-measured | I-3.1, I-5 (G1), II-3.1 |
| F4 outer exits of alternating engines read `tol` | major | adopted, option 1. **Scope changed**: under a declared rule the outer exits judge the outcome equation by the rule ratio. The other equations keep `tol`. Per-engine closing tests are added | I-1.3, I-2.1, I-3.2, I-5 (G3b) |
| F5 (h) witness cannot meet its assertions | major | adopted. `q_bounds=(0, 1)` with a raw-scale outcome stub, and a saturated cell-mean classifier | I-2.6.5 |
| F6 (h) text claims consistency under the restriction alone | major | adopted. **Pinned text changed**. The same correction goes to the X33 (e) text | I-2.6.3, II-2.2 |
| M1 C-TMLE and retarget stop context | minor | adopted. C-TMLE candidates use `stop.restrict(rows)`; `_retarget_detailed` is the builder site | I-1.3, I-2.1, I-5 (G3b) |
| M2 a (c) mutation control cannot fail | minor | adopted. Replaced by `xatol=1e-3` and an upper bound `2 delta` | I-3.2 |
| M3 roadmap and docs locators | minor | adopted. X22 section is `:830-852`; `point-treatment-survival.md:250` is repointed to X33 | I-4 |
| M4 R-abc4 codes and X14 merge order | minor | adopted. (a) and (b) name `NO_ALTERNATIVE`; X14 hand-off recorded | I-2.8, I-6 |
| M5 no test ties the pending label to the registry | minor | adopted | I-3.3 |
| M6 DRTMLE line overstates | minor | adopted, the reviewer's text | I-2.6.3 |
| M7 X33 collisions not listed | minor | adopted | I-2.0 |
| M8 budget after F3 | minor | adopted, re-measured | I-3.1 |
| N1 0.9441 | nit | adopted; the column is removed by F2 | I-1.2 |
| N2 `tmle.py` call sites | nit | adopted | I-1.3 |

F2, F4 and F6 change a theory claim, the engine scope and a pinned text. So rev 3.1 needs another
review of I-1.2, I-1.3, I-2.1, I-2.4, I-2.6.3 and II-2.2.

---

## R3. What changed from rev 2, and why

| # | change | why | supersedes in rev 2 |
| --- | --- | --- | --- |
| 1 | (h) text is a **statistical-model restriction** in the X33 (e) form. Status stays `influence_curve`. The admitted C-TMLE fits carry the same text. DRTMLE adds a pinned pointer to the one-wrong table of `dr-tmle/theorem.md`. The OVB guard composition is stated and tested. A nonzero instrument witness and its vanishing controls are added. The withholding status is written as a contained swap (I-2.6.6) | `PLAN-SCREEN-LINEAR-REMAINDER.md` X22 section found the rev 2 text exposed: in the instrument case the remainder is linear in the outcome error. I re-derived the algebra and checked it on an exact law (I-2.6.2) | I-1.2 row (h); I-2.6 text and C-TMLE text; I-3.2 row (h); section 8 D-d |
| 2 | Screen correction: the error formula `P_0[(1 − g_0/ḡ) δ k]` is exact only for `fluctuation="linear"`. Under the default logistic fluctuation, the exact identity uses the targeted `Q*` | the logistic update is not `Wg`-measurable, so the annihilation argument applies to `Q* − Q_0`, not to `δ k`. Measured: −0.0138815 (logistic) against −1/75 (linear and δ-formula) | screen item 4 (as an input to this plan) |
| 3 | R comparator fixtures **never block the merge**. The four R fixtures ship with the merge PR in an explicit `pending` state. Every rev 2 fixture-only check has a Python exact test | AGENT-BRIEF Python-studies gate; `architecture-invariants.md:33` (a missing comparator blocks nothing) | I-3.3; I-1.1 "parity" column; I-A4 |
| 4 | SDR and IPSI fit **no fluctuation**. (a)-(c) on them are refused with the shipped no-fluctuation refusals | rev 2 cited a per-node SDR `solve_fluctuation`. At `92671c64` SDR (`longitudinal/estimator.py:4235`) and IPSI (`:4455`) refuse `alpha`, `max_iter` and `tol` (`methods.py:1094-1103`, `:1179`; `estimator.py:215`, `:4452`) | I-1.1 engine paragraph; I-2.1 "every LTMLE and SDR per-node solve" |
| 5 | Engine list, pins and replay now name main's engines: LTMLE with repeated outcomes (X32a), long panels (X38), competing risks, cross-fitting and MSM; the point IPSI path (`incremental=`); SDR; longitudinal IPSI (X19). Each composition is stated or refused (I-1.3) | main moved from `d7727727` to `92671c64` | I-1.1 engines; I-3.1 lists |
| 6 | X14 hazard walk: not on main. If X14 lands first, (a)-(c) are refused there | the walk (`hazard.py:852-932` on `origin/claude/project-thread-njvfas`) has its own stop; rev 2's "accepts (a) as a no-op" was untested | I-1.1; R-c4 |
| 7 | Every refusal has a `RefusalReason` code (RM42a), with a fallback if X22 merges first | RM42a (`src/cleverly/_refusal.py` on `origin/claude/project-thread-3qebl2`) makes the code mandatory, and `tests/unit/test_refusal_codes.py` enforces it | I-2.8 |
| 8 | Bit-identity proof sized and measured in this container (4 cores) | the parent asked for a runnable budget | I-3.1 |
| 9 | The checklist becomes commit groups G1-G13, one Sonnet agent each, with closing tests | the parent asked for it | I-4 |
| 10 | (b) plumbing: `solve_submodel(..., stop=)` with a loud failure when a site misses it; per-unit IC defined exactly | rev 2 left the unit and the cluster sum implicit | I-2.1 |
| 11 | Default paths dispatch to **new functions**; the old bodies are untouched | "every default runs the unmodified old code path" | I-2.0 |

Settled and not reopened: the X22/X33 split; decision 1 (`scaled_var` and `sample_size` keep
`influence_curve`, rule-aware score check, realised-residual line); decision 3 (`step_bound` with
`relative` allowed and diagnosed); (a)-(c) on every engine that fluctuates; the section 9
dispositions except D-d.

---

## 0. Shared sources and corrections

| source | where | what it fixes |
| --- | --- | --- |
| `tmle3` 0.2.0 at `ed72f8a` | printed from `cleverly-tmle3-reference:ed72f8a` (read in rev 2, verified by `X22-plan-review.md`) | `tmle3_Update` defaults (`maxit=100, constrain_step=FALSE, delta_epsilon=1e-4, convergence_type=c("scaled_var","sample_size"), optim_delta_epsilon=TRUE, use_best=FALSE`). `check_convergence`: `scaled_var` = `sqrt(var(IC)/n)/min(log n,10)`, `sample_size` = `1/n`, `n = length(unique(id))`, `all(abs(ED) <= thr)`. `update`: `update_best` after each non-converged step and once after the loop, then `set_best`; the initial fit is never a candidate. `update_best`: strict `<` on `sqrt(sum(ED^2))`, so the first of ties. `fit_submodel` with `constrain_step`: one column only (else the `one_dimensional=TRUE` collapse `H %*% ED/norm(ED)`), `optim(Brent, [0, delta])` on the **unweighted** `mean(loss)`, or `delta` itself. `bound(initial, 0.005)` at every step |
| SciPy 1.18.1 (installed here) | `scipy.optimize.minimize_scalar(method="bounded")` | the same Brent structure as R `optimize`: `tol1 = sqrt_eps·|xf| + xatol/3` |
| `ctmle` 0.1.2 | `_x16_ctmle_src/functions_discrete.R:600-650` | one clever covariate's batch per `while` pass; `count += 1` when `score[j] > pointer`; `DONE` when `count >= patience`; reset when `score[j] <= pointer` and not `DONE`; the batch still finishes after `DONE`; `best_k = max(which(score == min))` |
| `drtmle` 1.1.2 at `538a3a2` | printed `drtmle:::estimateQ` | `stratify=TRUE`: per arm, fit on `trainA == a & include` with design `W`, predict on every validation row |
| `lmtp`, `survtmle`, Benkeser 2018, Hoffman 2024 | as rev 2 | Part II only |

Roadmap corrections (made by the X22 PR in G13):

1. Roadmap X22 part (b) "the shipped variance-scaled rule" is wrong. The shipped rule is
   `max_j |P_n S_j| / mean(|w h_j|) <= tol` (`fluctuation/_score.py`, `relative_score`;
   `fluctuation/iterative.py:563-580`).
2. Roadmap X22 part (d) "trim the cumulative density ratio" is wrong. `lmtp` trims the per-node
   ratio matrix at one pooled quantile, zeros included, and then forms the product.

Letter map. The plan's letters differ from the roadmap's (`docs/roadmap.md:830-858`, and the X16
branch adds a roadmap part):

| plan | roadmap | row |
| --- | --- | --- |
| (a), (b), (c), (f), (g) | same letter | X22 |
| (h) treatment-mechanism covariates | (i) "separate treatment covariates" (added by X16, `origin/claude/project-thread-lw2yu2`) | X22 |
| (d), (e), (j) | (d), (e), X14 Q8 | X33 |
| (i) node bounds | (h) "hazard and outcome bounds" | X33 |

---

# PART I. X22: targeting options, per-arm outcome fit, patience, treatment covariates

## I-1. Scope

### I-1.1 Options

| part | API | comparator | Python exact test (gates the merge) | R fixture (pending, I-3.3) |
| --- | --- | --- | --- | --- |
| (a) | `Targeting(iterate="last" \| "best")` | `tmle3` `use_best` | replay of `k*` steps on a fixed walk; first-of-ties | `tmle3_updater.json` |
| (b) | `Targeting(stopping="relative" \| "scaled_var" \| "sample_size")` | `tmle3` `convergence_type` | thresholds by hand from the tmle3 formula | `tmle3_updater.json` |
| (c) | `Targeting(step_bound=None \| float, step_search=True)` | `tmle3` `constrain_step`, `delta_epsilon`, `optim_delta_epsilon` | per-step `t*` against a SciPy reference written from `fit_submodel` | `tmle3_updater.json` |
| (f) | `ModelSpec(outcome_by_arm=False)` | `drtmle(stratify=TRUE)` | per-arm predictions against hand-fit per-arm models (1e-12) | `drtmle_stratify.json` |
| (g) | `CollaborativeTMLEMethod(patience=None \| p)`, `CTMLE(patience=)` | `ctmleDiscrete(patience=)` | stub risk sequence against the transcribed counter | `ctmle_patience.json` |
| (h) | `PointTreatment(treatment_adjustment=None \| [...])`, `TMLE.fit(treatment_covariates=)` | `ctmle` `Wg=` | spy learner sees `Wg`; exact-law witnesses | `ctmle_wg.json` |

Out of scope: `tmle3` `fluctuation_type` (shipped `target_weights`), `cvtmle` (shipped CV-TMLE),
`ctmle` `stopFactor` (X16: not needed).

### I-1.2 Inference status and linear-remainder verdict

The linear-remainder pattern (`LINEAR-REMAINDER-AUDIT.md`) is a nuisance fitted on a reduced index,
with a remainder factor that does not shrink. Each part is checked against it.

| part | status | linear-remainder verdict | statement |
| --- | --- | --- | --- |
| (a) | unchanged | not exposed: a choice of reported iterate | the convergence diagnostics judge the reported iterate |
| (b) | `influence_curve` (decision 1) | not exposed: the residual is a score residual, not a nuisance remainder | the score check reads the declared rule (I-2.4); the result prints the realised residual in SE units and its coverage bound. An a priori bound exists for one arm-mean column only (`[rev 3.1]` F2) |
| (c) | unchanged | not exposed: numerical | with `stopping="relative"` a bounded walk may stop unconverged; allowed and diagnosed (decision 3) |
| (f) | unchanged | not exposed: one full-`W` regression per arm, no reduced index | a nuisance estimator choice |
| (g) | `working_mechanism_plugin` | no interval ships | a shorter path. X18 (j) still applies when the stopped path's one candidate equals the full treatment adjustment |
| (h) | `influence_curve` **under a declared statistical-model restriction** (I-2.6) | **exposed when the restriction fails** (instruments, or omitted confounders). The term vanishes when the restriction holds (case A, H1 analogue). The shipped interval is claimed only under the declared restriction, as X33 (e) does | the restriction text, the DRTMLE pointer, the witnesses |

Coverage bound of a `scaled_var` stop (`[rev 3.1]` F2). Write `c = 1/min(log n_u, 10)`. For a
column `j`, the residual `r_j` is the score part `P_n S_j`, and the threshold is `c * sd_j/sqrt(n_u)`
with `sd_j` the SD of the column's contribution (I-2.1).

- **One column that targets one arm mean.** Its contribution is the full arm curve, whose SD is the
  arm mean's SE times `sqrt(n_u)`. So `|r_j| <= c * se_j` for a fit that met its rule, which is the
  table below. When the contribution is the score column alone (D4), the bound is about `c`: the
  score part and `Q*_a(W)` are uncorrelated in the population, but not exactly in sample
  (`[rev 3.2]` M1).
- **A contrast `g`.** `|g . r| <= c * sum_j |g_j| se_j`, so `b <= c * sum_j |g_j| se_j / se_contrast`.
  The arm curves share the `Q*_a(W)` terms, which the contrast's curve cancels. So the ratio
  `sum_j |g_j| se_j / se_contrast` has no a priori value. On the reviewer's prognostic law
  (`W ~ N(0,1)`, `A ~ Bern(0.5)`, `Y = W + A + 0.1 eps`) it is 10.09, which gives `b = 1.009` and a
  coverage bound of 0.8277 at `c = 0.1` (`reviews/x22/bound.log`). The fit computes the bound from
  its own SEs, and the realised line of I-2.4 reports the exact `b`. These are the only contrast
  claims. MSM columns are contrasts in this sense.

| n_u | c | 95% interval, one arm-mean column |
| ---: | ---: | ---: |
| 50 | 0.256 | 0.9425 |
| 100 | 0.217 | 0.9446 |
| 500 | 0.161 | 0.9470 |
| 1,000 | 0.145 | 0.9476 |
| 22,026 and above | 0.100 | 0.9489 |

The bound is `Phi(1.96 - b) - Phi(-1.96 - b)` at residual `b` SE (values verified in
`X22-plan-review.md` and `reviews/x22/bound.log`). `sample_size` leaves `r/se <= 1/(n_u se)`, which is `o(n^{-1/2})`, but it
depends on the outcome's units: for a rare binary outcome or a narrow `span` it can reach about one
SE at `n = 100`. The realised line reports it on every fit.

### I-1.3 Engines and compositions

(a)-(c) apply to every engine that runs a fluctuation. The others refuse.

| engine or path | solve site at `92671c64` | (a)-(c) | (b) unit set `n_u` |
| --- | --- | --- | --- |
| `TMLE`, every point group (arm, ATT, MSM, shift and MTP, policy, CDE, missing outcome and treatment, strata, clusters, weights) | `solve_submodel` (`estimators/targeting.py:417-467`), called at `targeting.py:644, 662, 843, 858, 1703, 1753, 1786, 1872, 1898, 2200, 2802, 2845`, `tmle.py:4310` (inside `_solve_rows`; `tmle.py:4032, 4053, 4141, 4189, 4221, 4289` call `_solve_rows` or pass `targeting_spec()`) and `ctmle.py:2116` | yes | distinct clusters (`CausalData.cluster`, `causal_data.py:183`) among the solver's rows, else rows. `[rev 3.1]` The context is built in `TMLE._retarget_detailed` (`tmle.py:3453`), which serves the fit (`:1676`), `retarget` (`:3440`), the repeats path (`:4768`), the truncation curve (`sensitivity/positivity.py:1647`) and derived sensitivity (`sensitivity/_derived.py:35`) |
| point IPSI (`incremental=`) | `solve_with_mechanism` (`targeting.py:778`); outcome solves at `:843`, `:858`; outer exit `:877` | yes. `[rev 3.1]` F4: the outer exit judges the outcome equation by the rule ratio (I-2.1); the mechanism equation keeps `tol`. The projection exits (`:545`, `:651`, `:672`) test the shift in `beta` and are unchanged | as above |
| CV-TMLE pooled, fold-targeted, repeated cross-fit | `_solve_rows` `tmle.py:4299-4312`, `_solve_by_fold` `:4314` | yes | `stop.restrict(rows)`: the rows each solve receives. A fold-targeted fit uses the fold's units, which makes the bound per fold |
| `DRTMLE` | outcome solves in `solve_with_reduction` (`targeting.py:1451`), `_solve_missing_outcome_reduction` (`:2137`), `_close_at_frozen_reductions` (`:2639`), call sites `:1703-1898, 2200, 2802, 2845` | yes. `[rev 3.1]` F4: the outer exits (`:2005`, `:2320`) and the closing judgements (`:2092`, `:2123`, `:2355`, `:2374`) judge the outcome equation by the rule ratio; the reduced and mechanism equations keep `_solved(..., spec.tol, negligible)` | as `TMLE` |
| `CTMLE` candidate and final solves | `ctmle.py:2116` (solves on `self.scaled[rows]`) | yes, every candidate | `[rev 3.1]` M1: `stop.restrict(rows)`, the candidate's training rows |
| `LTMLE`: static, dynamic, F1 policy, X12 MTP, X19 tilt plans, survival, competing risks, MSM (`longitudinal/msm.py:694`), cross-fit (`_pooled_targeting`, `sequential.py:2624`, call `:2695`) | `_fluctuate_node` (`sequential.py:1881-1971`, `solve_fluctuation` at `:1957`), from `fit_regimen` (`:2135`, call `:2228`) | yes, per node | distinct `LongitudinalData.cluster` (`longitudinal/data.py:291`) among the node's rows, else rows |
| LTMLE repeated outcomes (X32a) | `_run_recursion` calls `fit_regimen` per plan, cause and horizon (`estimator.py:2620`; `data.reports_curve`) | yes, each horizon's nodes | per node, as above |
| LTMLE long panels (X38 `LongPanel`) | the same `fit_regimen` path | yes | per node |
| LTMLE intercept node under (c) | `_fluctuate_node` with one column | yes, direction is `sign(s)` | per node |
| `SDR` (X4) | no fluctuation | refused, R-abc2 | n/a |
| longitudinal `IPSI` (X19) | no fluctuation | refused, R-abc3 | n/a |
| X14 hazard (not on main) | own walk, `hazard.py:852-932` on `origin/claude/project-thread-njvfas` | refused if X14 lands first, R-abc4 | n/a |

(f), (g) and (h) are point-only. `outcome_by_arm` joins `_LONGITUDINAL_POINT_ONLY`
(`methods.py:547-564`). `treatment_adjustment` is a `PointTreatment` field, and
`LongitudinalTreatment` has no such field, so nothing composes there. `patience` is C-TMLE only.

---

## I-2. Design

### I-2.0 Plumbing

| object | anchor | new fields |
| --- | --- | --- |
| `Targeting` | `methods.py:266-324` (fields `314-323`) | `iterate="last"`, `stopping="relative"`, `step_bound=None`, `step_search=True`; validation in a new `__post_init__` (R-a1, R-b1, R-c1) |
| `ModelSpec` | `methods.py:114-178` (fields to `167`) | `outcome_by_arm=False` |
| `CollaborativeTMLEMethod` | `methods.py:798-921` (fields to `890`, `estimator_kwargs` `893`) | `patience=None` |
| `CTMLE` | `ctmle.py`, `_validate_ctmle_settings` `1076` | `patience=None` (R-g1, R-g2 raise there) |
| `PointTreatment` | `study.py:391-510` (fields `474-488`, `__post_init__` `487`) | `treatment_adjustment=None` |
| `SHORTCUTS` | `methods.py:491-540` | one entry per new field |
| `TMLEMethod.estimator_kwargs` | `methods.py:699-781` (longitudinal branch `735-764`) | passes the four targeting fields to both branches |
| `TargetingSpec` | `targeting.py:263-278` | `iterate`, `stopping`, `step_bound`, `step_search` |
| `TMLE.targeting_spec()` / `TMLEConfig.targeting_spec` | `tmle.py:3798-3812`; `base.py:136` | fill them |
| `TMLE.__init__` | `tmle.py:816` | the four targeting keywords |
| LTMLE | `estimator.py:4158-4225` (`__init__`), `_targeting` `4231-4232`, `_SequentialEstimator._targeting()` `3256-3258`, recursion dict `2602-2611`, replay recipe `4855-4858` | the four targeting keywords carried to `_fluctuate_node` |
| `Fluctuation` | `iterative.py:287-481` | `stopping: str = "relative"`, `best_iterate: int \| None = None`, `thresholds: FloatArray \| None = None`, `rule_ratio: float \| None = None` (`[rev 3.1]` F4) |
| `CTMLESelection` | `ctmle.py` | `patience`, `stopped_at`, `treatment_pool` |
| `Identification` | `targets/base.py:197-221` | `model_restrictions: tuple[str, ...] = ()` (G2) |
| `CausalData` | `data/causal_data.py` | `treatment_covariate_names: tuple[str, ...] \| None = None` |

**Default path rule.** Every option dispatches at the top of the touched function:
`if options are default: return <old function>(...)`. The new behaviour lives in new functions
(`_solve_fluctuation_ruled`, `_solve_one_step_ruled`, `_bounded_step`, `_cross_validate_patient`,
`_fit_outcome_by_arm`). No old body changes, and no default goes through an arithmetic identity.
The new `Fluctuation` fields default to the old behaviour. `[rev 3.1]` One exception, forced by F4:
the outer exits of the alternating engines (I-2.1 table) sit inside long loop bodies. There the
edit is a branch `if spec.stopping == "relative": <shipped expression, verbatim> else: <rule test>`,
so the default evaluates the shipped expression. The hex pins and the A/B replay cover it.

**Merge collisions with X33** (`origin/claude/project-thread-7ib1e3`, merge-base `709e5d98`): X33
adds `Targeting.__post_init__` (`check_ratio_trim`), `ModelSpec.hazard_pooling`, SHORTCUTS
entries, `_POINT_LONGITUDINAL_ONLY`, `_POINT_RATIO_TRIM`, `IPSI_RATIO_TRIM_REFUSAL`, and keys in the
longitudinal `common` dict of `estimator_kwargs`. `[rev 3.1]` M7: X33 also edits
`longitudinal/estimator.py` `_run_recursion` (hunks at `2506-2526` on the X33 branch), the LTMLE and SDR `__init__`
(`4016-4145`, `4178`), and `longitudinal/sequential.py` `fit_mechanism` and `outcome_design`. G4
edits the recursion dict and the `__init__` keywords, so those hunks collide too. Whichever row
merges second keeps both: one `__post_init__` calls every check, the SDR and IPSI refusal loops
list both rows' names, and the recursion dict and `__init__` carry both rows' keywords.

### I-2.1 (b) stopping rule

New in `fluctuation/_score.py` (92 lines today; `relative_score` and `score_scale` stay unchanged):

```python
@dataclass(frozen=True)
class StopContext:
    units: IntArray | None   # unit code per row the solver receives; None = rows
    span: float              # OutcomeScaler.range (utils/bounds.py:191)
    def restrict(self, rows: IntArray) -> "StopContext": ...
```

| rule | per-column statistic | threshold |
| --- | --- | --- |
| `relative` | `|P_n S_j| / mean(|w h_j|)` | `tol` (shipped, byte for byte) |
| `sample_size` | `|P_n S_j| * span` | `1 / n_u` |
| `scaled_var` | `|P_n S_j| * span` | `sd_j / (sqrt(n_u) * min(log n_u, 10))` |

Definitions:

- `n_u` = the number of distinct units among the rows the solver receives.
- Contribution `c_ij`: for the `"mean"` group with unit weights, a column that targets one arm
  takes the full curve `span * (w h (Y - Q*) + Q*_a(W) - P_n Q*_a)` (tmle3's IC; review finding
  20). Every other group and every weighted fit takes the score column `span * w h (Y - Q*)`
  (declared difference D4).
- Per-unit IC: `IC_uj = (n_u / n) * sum_{i in u} c_ij`. Without clusters it is `c_ij`.
- `sd_j` = the sample SD of `IC_uj` with `ddof=1`.

Plumbing. `solve_submodel(..., stop: StopContext | None = None)` raises `ValueError` when
`stopping != "relative"` and `stop is None`, so a call site that misses the context fails loudly.
The estimator builds `_stop_context(data, nuisance)` once, in `TMLE._retarget_detailed`
(`tmle.py:3453`), so every retarget caller gets it (`[rev 3.1]` M1). Fold solves and C-TMLE
candidate solves (`ctmle.py:2116`, training rows) pass `stop.restrict(rows)`. `_fluctuate_node`
builds its own from the node rows and `LongitudinalData.cluster`.

Where the rule acts: the outer test of `solve_fluctuation` (loop `iterative.py:563-580`, stop
`trace[-1] <= tol or (step_converged and max|step| <= tol)`; `converged` at `584`; warning
`590-598`), and the walk of `solve_one_step` (`one_step.py:103-125`; warning `129-136`). The inner
Newton (`_newton_logistic`, `iterative.py:705-771`) keeps `tol=min(tol, 1e-12)`, so on an unbounded
iterative fit the rule usually changes only `converged`, `failure`, `n_iter` and the warning. It
moves the estimate when the shrink binds after step 1, under (c), and under `algorithm="one_step"`.
The warning under a new rule is pinned:
`"targeting step did not meet the {rule} stopping rule after {k} iteration(s) (largest score over its threshold = {x:.3g}): ..."`.

**Outer exits of the alternating engines (`[rev 3.1]` F4).** Under a declared rule the ruled
solvers record `Fluctuation.rule_ratio = max_j |P_n S_j| * span / threshold_j` at the reported fit.
The rule is met when `rule_ratio <= 1`. The outer loops that test the outcome equation on the
relative ruler read a rule ratio instead. Under `relative` each exit keeps its shipped expression
verbatim, in an `if spec.stopping == "relative":` branch.

`[rev 3.2]` F1. A ratio is valid only at the pair it was computed at. Two DRTMLE paths judge the
outcome equation at a pair that moved after the outcome solve: the `"benkeser"` order (steps 4 and
6 move the regression and the mechanism; `_restated_outcome_score` at `:1943`, defined at `:2564`,
restates the score), and every round of the missing-outcome reduction (outcome solve at `:2200`;
mechanisms and reductions move at `:2215-2249`; scores restated at `:2251-2294`). So:

- `_score.rule_ratio_at(score, contributions, stop, stopping) -> (thresholds, ratio)` is a pure
  function. The ruled solvers call it at their reported fit.
- `_restated_outcome_score` gains `stop=` and, under a declared rule, calls `rule_ratio_at` on the
  restated score and the contributions at the restated `Q*` (so `sd_j` is the restated one). It
  returns the record with fresh `thresholds` and `rule_ratio`. Under `"drtmle"` the restatement is
  a no-op (docstring `:2581-2594`), and the fresh ratio equals the solver's.
- The missing-outcome loop calls `rule_ratio_at` on the stacked restated `standard_score` and
  `extra_score` with their contributions at `targeted_q`. It never reads `outcome_fit.rule_ratio`.
- Point IPSI reads the solver's ratio: its outcome solve (`:858`) is the last step of each round,
  so the ratio is current at `:877`.

| engine | exit at `92671c64` | outcome-equation test under a declared rule | other equations |
| --- | --- | --- | --- |
| point IPSI, `solve_with_mechanism` | `targeting.py:877`, `max(fluctuation.relative_score_norm, settled_score) <= spec.tol` | `max(spec.tol * fluctuation.rule_ratio, settled_score) <= spec.tol` | the mechanism score keeps `spec.tol` |
| DRTMLE, `solve_with_reduction` | `:2005` (`_solved(...)` on all three), stall `worst` at `:1992` | the restated ratio `<= 1` (`[rev 3.2]`: from `_restated_outcome_score`, both orders); the outcome entry of `worst` is `spec.tol` times that ratio | equations (9) and (10) keep `_solved(..., spec.tol, negligible)` |
| DRTMLE closing judgements | `:2092` (`_UNSOLVED`), `:2123` (`converged`) | the ratio of the record they judge, computed by `rule_ratio_at` at that record's pair (`[rev 3.2]`); G3b records which record each site reads | unchanged |
| DRTMLE missing outcome, `_solve_missing_outcome_reduction` | `:2320`, `worst <= spec.tol` with `worst` from `scores` at `:2294`, outcome first; judgements `:2355`, `:2374` | `[rev 3.2]` the outcome entry of `worst` is `spec.tol` times the ratio from `rule_ratio_at` on the restated `standard_score` and `extra_score`; judgements read the same restated ratio | the drift blocks keep `spec.tol` |
| `_close_at_frozen_reductions` | `:2639`; its loop exits on the mechanism score only (`:2780`, `:2793`) | no outer outcome test; the outcome solves at `:2802`, `:2845` apply the rule themselves | unchanged |
| MSM projection | `:651`, shift in `beta` | unchanged: it tests the projection, not the outcome score | n/a |

The scaled quantity `spec.tol * rule_ratio` is one ruler on every round, so the stall rule still
compares like with like (the concern of the comment at `:1996-2002`). A fit that met its rule exits
at `"tolerance"`; a fit that did not reports the rule's failure line (I-2.4).

### I-2.2 (c) step bound

`step_bound=delta` with `algorithm="iterative"` and `fluctuation="logistic"`. Each outer iteration
takes the tmle3 constrained step:

1. `s` = the current score vector; stop when `||s||_2 == 0`.
2. `d = s/||s||_2`; the collapsed covariate is `H d`. One column: `d = sign(s)`.
3. `step_search=True`: `t* = argmin_{t in [0, delta]}` of the weighted mean quasi-loss
   (`_score.quasi_loglik`) by
   `minimize_scalar(method="bounded", bounds=(0, delta), options={"xatol": 1.4901161193847656e-08})`.
   At unit weights this is tmle3's unweighted loss; with weights it is the weighted extension,
   stated on the page. `step_search=False`: `t* = delta`.
4. `epsilon += t* d`; carried fits (`Submodel.arm_columns`, `contrast_columns`;
   `submodel.py:192-243`) move by `t* d`. The I-2.1 rule decides the stop.

With `stopping="relative"` the walk may plateau above `1e-10`. That is allowed (decision 3): the fit
warns and reports `converged=False`, `failure="max_iter_reached"` (`_FAILURE_TEXT`,
`iterative.py:93-119`), and `score_check` fails. The docstring names `stopping="sample_size"` and a
larger `max_iter` as the tmle3 pairing. G6 measures on the Python fixture whether `relative` is
reached, and the docs state the result.

### I-2.3 (a) best iterate

`iterate="best"` keeps a best-so-far snapshot `(epsilon, current, carried, score)` for iterates
`k >= 1`, ranked by `||P_n S * span||_2` with strict `<` (first of ties, tmle3). The initial fit is
never a candidate. The loop still stops by the rule. `Fluctuation.best_iterate` records `k*`;
`converged` is judged at the reported iterate; the trace is complete. On `algorithm="one_step"` the
walk rejects only norm increases (`one_step.py:112`), so the norm never rises and best equals last;
on that path ties take the **last** iterate, pinned by a test with an equal-norm step (finding 17).

### I-2.4 Score check and summary under a declared rule

- `score_check` (`validation/score.py:534-731`): the fluctuation rows (`587-693`) read
  `Fluctuation.stopping`. Under `relative` nothing changes. Under a declared rule each row's bar is
  `Fluctuation.thresholds`. The generic "unsolved ... the theory does not license" text appears only
  when the rule was not met.
- The estimand rows (`705-719`) become kind `"diagnostic"` (it exists for rows that cannot fail)
  under a declared rule, with `residual_se = |P_n IC_est| / se_est` and
  `coverage_bound = Phi(z - b) - Phi(-z - b)` at the fit's `alpha`. Under `relative` they keep
  their kind and bar (`DEFAULT_TOLERANCE`, `score_threshold` at `98`).
  `[rev 3.1]` F2: under `scaled_var` each estimand row also records
  `rule_bound_se = c * sum_j |g_j| se_j / se_est`, the bound the rule implies before the fit is
  read, with `g` the estimand's column weights. `[rev 3.2]` M1: `se_j = sd_j / sqrt(n_u)`, the
  threshold's own SE. It equals the package variance: `influence_variance`
  (`inference/cluster.py:152`, `:158`) gives `n_c var(sums, ddof=1)/n^2`, which is `sd_j^2/n_u` for
  `IC_uj = (n_u/n) sum_i c_ij`. For a unit-weight mean-group arm row it equals `c`. For a
  score-column arm row (D4) it is about `c`, up to the in-sample covariance between the score part
  and `Q*_a(W)`. For a contrast it has no a priori value, and the docs say so. `residual_se` is the
  realised value. For a fit that met its rule, `residual_se <= rule_bound_se`; an unconverged fit
  can exceed it.
- `TMLEResult.summary` (`base.py:1477`) and the `LongitudinalResult` summary
  (`estimator.py:2471-2472`) print one pinned line under a non-default rule:
  `"stopping rule {rule}: the largest score residual is {b:.3g} standard errors, on {name}. At that residual a {level:.0%} Wald interval keeps at least {bound:.4f} coverage."`
  When the rule was not met, the failure line (`base.py:1666-1675`) reads
  `"the targeting did not meet the {rule} stopping rule; {detail}"`.

### I-2.5 (f) per-arm outcome regression

One helper `_fit_outcome_by_arm` serves the three outcome sites: `fit_nuisances`
(`_nuisance.py:1459-1528`, companion `1498-1549`), `fit_inner_designs` (`_nuisance.py:1681-1692`,
DRTMLE nested), and `ctmle._selection_base` (`ctmle.py:2461`, its own outcome
`cross_fit_predictions` near `2470`). Per fold, one learner per arm on rows
`observed & recorded & (A == a)`, design without the treatment column (`W`, plus `Z` under an
intermediate). Row `i`'s observed prediction comes from its own arm's model; counterfactual `a`
from arm `a`'s model on every row; the companion likewise. Arm-coded MTP policies predict each row
from the model of its shifted arm. Composes with missing outcomes and treatment, intermediates,
strata, clusters, weights, arm MSMs, point IPSI, C-TMLE base fits, OAT and DRTMLE. A continuous
dose, including a dose MSM, is refused (R-f1).

### I-2.6 (h) treatment-mechanism covariates

#### I-2.6.1 Mechanics

- `PointTreatment(treatment_adjustment=...)`: a subset of `adjustment`, empty allowed, no
  duplicates. `prepare` (`study.py:512-556`) passes it to `CausalData.from_frame`
  (`causal_data.py:230`); `_check_prepared` (`study.py:558-620`) checks it.
  `TMLE.fit(treatment_covariates=)` (`tmle.py:1102`, `from_frame` at `1402`) is the low-level entry.
- `CausalData.treatment_covariate_names` holds encoded names (`None` = all), and a new accessor
  returns the mechanism matrix.
- Replace `data.covariates` by the accessor at the treatment-mechanism sites only:

  | site | anchor |
  | --- | --- |
  | continuous density | `_nuisance.py:1275-1284` (`1277`) |
  | classifier and screening | `_nuisance.py:1324-1338` (`1326`, `1331`) |
  | retained covariates | `_retained_covariates`, `_nuisance.py:1701-1720`; `treatment_covariates=tuple(retained)` at `1560` |
  | inner designs | `fit_inner_designs` mechanism, `_nuisance.py:1667-1679` |
  | classifier-ratio mechanism | `interventions/policy.py:1713` |

  Keep the full set at: treatment observation (`_nuisance.py:1386-1398`), missingness
  (`1404-1427`), the outcome regression, and rule evaluation (`policy.py:1598`, `1680`;
  `interventions/base.py:197`).
- C-TMLE: the pool (`_forward_path`, `ctmle.py:2251`, pool at `2263`), the ordering (`_ordering`,
  `2327-2381`; the loop at `2372-2377` reads `Wg`), the candidates (`_fit_propensity_with`,
  `2003-2057`; `covariate_names.index` at `2010-2011`), `logistic_plugin` (`2934-2935`), and the X16
  `lasso` and `learners` strategies read `Wg`. `declares_full_adjustment_only` (`382-412`; renamed
  `declares_no_selection` by X16) compares with `Wg`. `_nuisances` (`1156-1232`) sets
  `treatment_covariates=chosen.covariates` (near `1210`) from the pool; `covariates=` at `1230`
  stays the full set.
- Data copies: `subset` (`causal_data.py:1015`) keeps the field; `without_covariates` (`1347`;
  the OVB benchmark at `omitted_variable.py:1777`) intersects it; `with_extra_covariate` (`1333`;
  refute at `validation/refute.py:2124`) adds the new column to `Wg` (open question 7).
  `with_covariates` (`1200`) resets it to `None`.
- `_matches_registered_point_identification` (`study.py:2813-2840`) compares `model_restrictions`
  too, so simulated confounding and refute see the same restriction.

#### I-2.6.2 The remainder, checked

Write `Z = W \ Wg` and `ḡ(Wg) = E[g_0(W) | Wg]`. A fit on `Wg` has `g_n -> ḡ`. For the arm-1 mean:

```text
R2 = P_0[(1 - g_0/ḡ)(Q* - Q_0)] + P_0[(g_0/ḡ - g_0/g_n)(Q* - Q_0)]
```

Because `E[1 - g_0/ḡ | Wg] = 0`, the first part equals
`P_0[(1 - g_0/ḡ){(Q* - Q_0) - E[Q* - Q_0 | Wg]}]`. It is linear in the part of the outcome error
that varies with `Z` given `Wg`, and its factor does not shrink. The second part is a product, but
first order in `g_n - ḡ` when `Q` is wrong: the ordinary one-wrong case. I confirm the screen's
algebra and its case table:

| case | first part | interval |
| --- | --- | --- |
| A: `g_0` depends on `W` only through `Wg` | 0 (H1 analogue) | covered under the product rate |
| B: instruments in `Z`, `Q_0` free of `Z` given `(A, Wg)`, `Q_n` on full `W` | linear in the `Z`-varying outcome error | **not covered** |
| B with `Z` also removed from `adjustment=` | 0 (H2 analogue: TMLE of `(Wg, A, Y)`) | covered |
| `Z` holds confounders | linear | not covered |

**Correction to the screen.** `error = P_0[(1 - g_0/ḡ) δ k]` for `Q = Q_0 + δ k` is exact only for
`fluctuation="linear"`. There targeting moves `Q` by `ε/ḡ`, a function of `Wg`, which the factor
annihilates. Under the default logistic fluctuation the update is not `Wg`-measurable; the exact
identity is `error = P_0[(1 - g_0/ḡ)(Q* - Q_0)]` with the targeted `Q*`.

Numeric check (exact law, run in this container at `92671c64`): `W1`, `Z` independent
Bernoulli(1/2); `g_0 = 0.25 + 0.25 W1 + 0.25 Z`; `ḡ = 0.375 + 0.25 W1`;
`Q_0(a, W1) = 0.2 + 0.3 a + 0.2 W1`; `Y = Q_0(A, W1)`; fitted `Q = Q_0 + 0.1 Z`. Cell
probabilities are multiples of 1/16, so `16 m` rows give `P_n = P_0` exactly.

| case | linear fluctuation, arm-1 error | logistic fluctuation, arm-1 error |
| --- | --- | --- |
| `k = Z` | −0.0133333 (= −1/75, equals the δ-formula) | −0.0138815 (equals the `Q*` formula; δ-formula −0.0133333) |
| `k = W1` | 0 | 0 |
| `g_0 = ḡ` (drop the `Z` term from `g_0`) | 0 | 0 |

`[rev 3.1]` The reviewer reproduced both nonzero values through `cleverly` `TMLE` at `92671c64`, but only with `q_bounds=(0, 1)` (`reviews/x22/cleverly_law.py`); I-2.6.5 pins that setting.

DRTMLE: case B is the mechanism-wrong branch of `docs/technical-reference/dr-tmle/theorem.md`. Its
H1 condition needs `1/ḡ - 1/g_0` to be a function of `Q_0` (heading `theorem.md:462`, condition `:516`,
case table `527-540`), which fails for instruments. On a finite law the reduced regressions can recover part
of the term, so no DRTMLE error formula is pinned; the text and the pointer line are pinned.

#### I-2.6.3 Text

`_point_identification` (`study.py:2536-2761`, before `return Identification(` at `2755`) adds,
when `treatment_adjustment` is set and differs from `adjustment`, one entry to
`Identification.model_restrictions`, pinned:

> `"statistical-model restriction, treatment-mechanism covariates {Wg}: the treatment mechanism depends on the adjustment covariates only through {Wg}. It restricts the observed-data model and does not change the estimand. The fit is consistent when the treatment mechanism fitted on {Wg} is consistent, which needs the restriction, or when the outcome regression is consistent. The interval needs the restriction and both nuisances consistent at the usual product rate. When the restriction fails, the remainder is first order in the outcome-regression error. To exclude instruments, omit them from adjustment= instead: the outcome regression and the treatment mechanism then both use {Wg}."`

It is design-level, so every estimator on the design prints it: `TMLE`, `DRTMLE`, and every C-TMLE
fit, including the fits that take the TMLE status (a `discrete` candidate equal to `Wg`, X16's
empty-`learners` fit). `IdentifiedEffect.summary` (`study.py:3518-3550`), `summary_lines`
(`3552-3572`) and the result's identification lines (`base.py:1507-1510`) print it after the
assumptions. A low-level `TMLE.fit(treatment_covariates=)` prints the same text from the data.

`[rev 3.1]` F6: the consistency sentence names the fitted mechanism, because the restriction is a
property of the law and a misspecified mechanism on `{Wg}` with a wrong outcome regression is
inconsistent under it. M6: the DRTMLE line no longer says the mechanism-branch condition fails,
because the mechanism-wrong rows (`theorem.md:527-540`) still include H2 and negligible bias. Under
the restriction the shipped EIF stays efficient: the restriction acts on `g` only, and the EIF has
no `g`-tangent component (reviewer's argument, accepted).

DRTMLE adds one pinned result-summary line:

> `"DRTMLE with treatment-mechanism covariates {Wg}: when the restriction fails, the treatment mechanism is inconsistent, and the mechanism-wrong rows of the one-wrong table in docs/technical-reference/dr-tmle/theorem.md decide the interval."`

`CTMLESelection.summary` adds `"collaborative candidate pool: {Wg}"`.

#### I-2.6.4 Composition with the omitted-variable bound

At `92671c64`, `_refuse_selected_mechanism` (`omitted_variable.py:346-358`) refuses every
collaborative fit, the full-candidate one included, and `_refuse_guarded_mechanism` (`:339`)
refuses DRTMLE. So the screen's C-TMLE OVB flag is moot on main, and only plain `TMLE` with `Wg`
reaches the bound. It is admitted under the restriction: the fitted Riesz representer uses
`g_n(Wg)`, which is the restricted-model fit. The OVB docstring and
`sensitivity` docs state that the bound reads the restriction. A test fits OVB on a `Wg` fit and
asserts the restriction line in its summary. If X16 changes the guard to admit no-selection C-TMLE
fits, the same statement covers them.

X26 (not built): the G13 roadmap edit adds to X26 that its condition (1) means the X22 restriction
plus a correct parametric model on `Wg` when `treatment_adjustment` differs from `adjustment`.

#### I-2.6.5 Witnesses and mutation controls

`[rev 3.1]` F5. The exact law of I-2.6.2 with `m = 64` (1,024 rows), fitted by `TMLE` with
`cross_fit=False`, `q_bounds=(0, 1)` and `g_bounds=(0.01, 0.99)` (neither binds: `Y` lies in
`[0.2, 0.7]`, `g_0` in `[0.25, 0.75]`). The two test learners:

- **Cell-mean classifier** (new test helper in `tests/unit/_known_mechanism_support.py`). For each
  distinct design row it receives, it returns the training mean of `A` in that cell. On `{W1}` it
  returns `ḡ` exactly; on `{W1, Z}` it returns `g_0` exactly. It reads whatever columns it gets, so
  the mutation below changes its output. A saturated logistic regression is not exact: the
  reviewer measured `max |g_n - ḡ|` of `2.1e-06` unpenalised, `4.0e-10` at `tol=1e-12`, and
  `2.0e-03` at the default `C=1` (`reviews/x22/lr.log`).
- **Raw-scale outcome stub** returning `Q_0(A, W1) + δ k` from the design columns `(A, W1, Z)`; it
  asserts the design width. With `q_bounds=(0, 1)` the scaler is the identity, so the stub's
  predictions are read on their own scale. `OracleOutcome` is binary-only, and the default scaler
  widens the range by 10 per cent: the reviewer measured `-0.0080000` (linear) and `-0.0069586`
  (logistic) under it, against `-0.0133333` and `-0.0138815` with `q_bounds=(0, 1)`
  (`reviews/x22/cleverly_law.py`).

| test | assertion |
| --- | --- |
| witness, linear | arm-1 error equals `P_0[(1 - g_0/ḡ) δ k]` to 1e-10, and `abs(error) > 1e-3` |
| witness, logistic | arm-1 error equals `P_0[(1 - g_0/ḡ)(Q* - Q_0)]` (from the fit's `Q*`) to 1e-10, and `abs(error) > 1e-3` |
| vanishing control 1 | `k = W1`: error 0 to 1e-10 |
| vanishing control 2 | `g_0 = ḡ`: error 0 to 1e-10 |
| case B with `Z` out of `adjustment=` | the stub returns `Q_0 + δ W1` (wrong, but a function of `Wg`); error 0 to 1e-10 (H2 analogue) |
| mutation: fit `g` on the full set | `mutate(...)` (`tests/unit/_source_mutation.py`) replaces the accessor by `data.covariates`; the cell-mean classifier then returns `g_0`, the error becomes 0, and the witness assertion fails |
| spy learner | the mechanism learner sees exactly `Wg`; the outcome, missingness and treatment-observation learners see the full set |

#### I-2.6.6 Alternative: a withholding status (contained swap)

If the user chooses the brief's literal rule instead, the swap touches only these items:

| item | change |
| --- | --- |
| `_inference_status.py` | new status `restricted_mechanism_plugin` in `NON_INFERENTIAL` (`:170`; insertion order is precedence) with all six `StatusRecord` fields; place it after `working_mechanism_plugin` |
| `tmle.py:738-768`, `ctmle.py:894-946` | `_inference_status` stamps it when `Wg` differs from `adjustment` |
| text | drop the sentence "The interval needs the restriction and ..." |
| OVB | refused through `supplies_inference` |
| roadmap | a new F row (next free id, about F35) naming the missing result |
| tests | status registry tests; the six fields pinned; `inference.md` status table |

The mechanics, witnesses, DRTMLE line and C-TMLE pool stay.

### I-2.7 (g) patience

For every strategy that selects a path position by cross-validated risk (greedy, ordered, discrete,
and X16's lasso and learners). At `92671c64`, `_Selector.cross_validate` (`ctmle.py:2385-2446`)
builds every fold's full path eagerly, accumulates the loss over folds, and adds the penalty from
the pooled influence. With `p` set, the new `_cross_validate_patient` builds each fold's path
lazily, scores position `k` (loss plus penalty), and runs the counter: `count += 1` when
`risk[k] > pointer`; else `pointer = risk[k]` and `count = 0`; stop at `count >= p`.
`selected = argmin`, first of ties. Declared differences: D7 (`ctmle` takes the last tied minimum)
and D7b (`ctmle` scores the rest of a batch after the trigger).

### I-2.8 Refusals (X22)

Codes assume RM42a merged first (`RefusalReason`, `Refusal(reason, condition, alternative=,
roadmap=)`; a non-`INVALID_DECLARATION` code needs `alternative=`; raise with
`MethodConfigurationError.from_refusal(refusal)`; `CapabilityError` has no default code).

| id | trigger | class | code | message |
| --- | --- | --- | --- | --- |
| R-a1 | `iterate` invalid | ValueError | none | `iterate must be 'last' or 'best'; got {v!r}` |
| R-b1 | `stopping` invalid | ValueError | none | `stopping must be 'relative', 'scaled_var' or 'sample_size'; got {v!r}` |
| R-c1 | `step_bound` not positive finite | ValueError | none | `step_bound must be a positive finite number; got {v!r}. step_bound=None takes the full Newton step` |
| R-c2 | `step_bound` with `algorithm="one_step"` | MethodConfigurationError | `API_REDIRECTION` | condition `algorithm='one_step' already walks the universal least-favorable submodel in steps of step_size`; alternative `step_bound= bounds the steps of algorithm='iterative'` |
| R-c3 | `step_search=False` without `step_bound` | MethodConfigurationError | `INVALID_DECLARATION` | `step_search= chooses how a bounded step is taken, so it needs step_bound=` |
| R-abc1 | non-default (a)-(c) with `fluctuation="linear"` | MethodConfigurationError | `INVALID_DECLARATION` | `fluctuation='linear' solves the score equation in one closed-form step, so it has no iterate, stopping rule or step bound to choose. Remove iterate=, stopping= and step_bound=, or use fluctuation='logistic'` |
| R-abc2 | non-default (a)-(c) on `SDR` | MethodConfigurationError | `INVALID_DECLARATION` | `sdr_no_fluctuation_refusal(name)`; extend `SDR_REFUSED_SETTINGS` (`estimator.py:215`) and the loop at `methods.py:1094-1103` |
| R-abc3 | non-default (a)-(c) on `IPSI` | MethodConfigurationError | `INVALID_DECLARATION` | the `IPSI_NO_FLUCTUATION` refusal; extend `IPSI_REFUSED_SETTINGS` (`estimator.py:4452`) and the loop at `methods.py:1179` |
| R-abc4 | (a)-(c) on X14 `survival_model="hazard"` (only if X14 lands first) | CapabilityError | (c) `API_REDIRECTION`, alternative `survival_model='iterated_mean'`; (a), (b) `IMPLEMENTATION_GAP`, roadmap `X33`, alternative `NO_ALTERNATIVE` (`[rev 3.1]` M4: RM42a requires an alternative, `_refusal.py:92-99`) | `survival_model='hazard' walks its own path in steps of step_size, so {names} do not apply to it` |
| R-f1 | `outcome_by_arm` with a continuous treatment | CapabilityError | `INVALID_DECLARATION` | `outcome_by_arm=True fits one outcome regression per treatment arm, so it needs an arm-coded treatment. A continuous dose has no arms` |
| R-f2 | an arm with no training row in a fold | DataError | default | `outcome_by_arm=True found no row with {treatment} = {arm!r} and an observed outcome in training fold {k}, so that arm's outcome regression has nothing to fit. Use fewer folds, or outcome_by_arm=False` |
| R-f3 | `outcome_by_arm` on a longitudinal design | the `_LONGITUDINAL_POINT_ONLY` message | as RM42a assigns that list | shipped |
| R-g1 | `patience` not a positive int | ValueError | none | `patience must be a positive integer; got {p!r}` |
| R-g2 | `patience` with `oat` or `derivative` | ValueError | none | `patience= stops the cross-validated scoring of a candidate path, and strategy={s!r} scores no path. It applies to 'greedy', 'ordered', 'discrete', 'lasso' and 'learners'` |
| R-h1 | `Wg` names outside `adjustment` | DataError | default | `treatment_adjustment names {cols} outside adjustment=. The treatment mechanism conditions on a subset of the adjustment set` |
| R-h2 | with `strategy="oat"` | CapabilityError | `INVALID_DECLARATION` | `strategy='oat' fits the treatment mechanism on the outcome predictions, so treatment_adjustment= has no covariates to restrict. Use another strategy, or omit treatment_adjustment=` |
| R-h3 | with point `incremental=` | CapabilityError | `DIFFERENT_ESTIMAND`, alternative `omit treatment_adjustment=` | `incremental= shifts the fitted propensity score, so a mechanism on {Wg} defines the shift on {Wg} and changes the estimand` |
| R-h4 | with known `treatment_probabilities` | DataError | default | `treatment_adjustment= restricts a fitted treatment mechanism, and treatment_probabilities= supplies a known one. Remove one of them` |
| R-h5 | C-TMLE `candidates=` or `ordering=` outside `Wg` | ValueError | none | `{arg} names {cols} outside treatment_adjustment=` |
| R-h6 | duplicate names in `Wg` | DataError | default | `treatment_adjustment repeats {cols}` |

Each has a `pytest.raises(match=re.escape(...))` test and a `scope-and-refusals.md` row.

**If X22 merges before RM42a**: keep each message as a module constant with a comment
`# RefusalReason: <CODE>`. When RM42a merges main, `tests/unit/test_refusal_codes.py` flags the X22
raise sites, and RM42a converts them mechanically from the comments. Tell the RM42a session.

---

## I-3. Evidence (X22)

### I-3.1 Default bit-identity

Three layers. Layers 1 and 3 are local and are the proof; layer 2 is committed.

1. **Hex pins.** `_x22_baseline_pins.py` (plans repo, never committed to `cleverly-tmle`) fits a
   default matrix and writes `float.hex` of estimates, ICs, epsilons, traces and CV risks. Matrix:
   TMLE (arm, ATT, MSM logit, point IPSI, shift, CDE, missing outcome, strata, clusters, continuous
   outcome, one-step, pooled and fold-targeted CV-TMLE), DRTMLE (both orders, missing outcome),
   CTMLE (every strategy on main, plus X16's if merged), LTMLE (static, dynamic, F1 policy, X12 MTP,
   X19 tilt, survival, competing risks, MSM, cross-fit, X32a repeated outcome, X38 long panel), SDR,
   longitudinal IPSI. SDR, longitudinal IPSI and X38 have no registered study in the replay, so the
   pins are their only coverage. `[rev 3.1]` F1: the script writes a `meta.json` beside the JSON
   (item 3), and the base side runs from a worktree with the `PYTHONPATH` of item 3. After every
   merge of `origin/main` the base is re-pinned at the new merge base. The progress file records
   each base SHA and JSON sha256. Seconds per run.
2. **Committed** `tests/unit/test_option_defaults.py`: literal pins at `rtol=1e-12` only for
   deterministic nuisances (IRLS GLMs, saturated means, `FixedMechanism`). No hex pins in CI. A
   SHORTCUTS plumbing test asserts `fit(option=default) == fit()`.
3. **A/B replay.** G1 extends `tests/canonical/replay_committed.py` (244 lines; CLI from `216`; it
   compares `REPLAYED = ("estimate", "std_error")`): `replay --write <dir>`, `replay --rtol <r>`,
   `replay --all` and `compare <dir_a> <dir_b> --rtol 0`. `replay` already calls
   `module.draw_and_fit(replicates, n, n_jobs)`, Python only.
   `[rev 3.1]` F1. The venv installs `cleverly` editable through `_editable_impl_cleverly.pth`,
   which points at `/home/claude/cleverly-tmle/src`. A worktree's `src/` is not on `sys.path`, so a
   plain run in a worktree imports the main checkout. The procedure fixes that and the tool checks
   it:
   - Base side: `git worktree add <wt> <base>`, then from `<wt>`:
     `PYTHONPATH=<wt>/src:<wt> OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python -m tests.canonical.replay_committed replay --all --replicates 20 --jobs 4 --write A`.
     `PYTHONPATH` precedes the `.pth` entry: checked here with a dummy package at
     `PYTHONPATH=<dir>/src`, which `import cleverly` resolved to.
   - Branch side: the same command from the branch checkout with `--write B`.
   - `--write` stores `meta.json`: `cleverly.__file__`, the `git rev-parse HEAD` of the tree that
     holds it, the sha256 of `git diff HEAD` of that tree and of the untracked files under `src/` (`[rev 3.2]` M2), the thread variables and `--jobs`.
   - `compare` exits 2 when the two `meta.json` files name the same source tree, commit and diff hash, unless
     `--same-source` declares an A/A run. It exits 1 on any difference, 0 otherwise.
   - A/A control (G1): write A twice at the base with the same command, `compare --same-source
     --rtol 0` must exit 0. It shows that the same-machine gate is deterministic at `--jobs 4`.
   - After every merge of `origin/main`, re-write A at the new merge base before the next B.

Measured at `92671c64` in this container: `replay` against the **committed** rows exits 1 on main
itself. Most differences are at most 3e-15, but `known-treatment-mechanism` differs by 1.15e-10,
`known-treatment-mechanism-drtmle` by 6.5e-12, and among the other 30 studies the largest is
9.1e-12 at 20 replicates. This is cross-platform last-bit drift. So the committed comparison cannot
gate. Report it; the same-machine A/B compare at `rtol 0` gates.

Study list (`[rev 3.1]` F3). `replay --all` takes every registered record whose runner has
`draw_and_fit`, minus a declared exclusion tuple `REPLAY_EXCLUDED` with a reason per entry. At
`92671c64` that is all 69 registered studies, and the exclusion tuple is empty. Rev 3 listed 39 and
missed 30, among them `omitted-variable-bound-se` (the OVB composition of I-2.6.4), the weighted,
categorical and cross-fitted LTMLE studies, `drtmle-one-wrong` and the CV-TMLE variants. X16's
selector studies join automatically when X16 merges.

Budget (measured here, one thread per process):

| measurement | value |
| --- | --- |
| rev 3's 39 studies, 1 replicate | 255.7 s (about 4 s import per study, about 100 s fitting) |
| 5 replicates: canonical-drtmle, shift-policies, longitudinal-mtp, canonical-tmle | 73 s, 26 s, 19 s, 5 s |
| the other 30 studies, 20 replicates, `--jobs 4` | 155 s wall, 535 s user+sys (about 0.15 CPU-h) |
| one side, all 69 studies, 20 replicates | about 0.7-0.75 CPU-h; 13-18 min wall with `--jobs 4` |
| plan: A, A/A control, B after G3b, G4, G6, G7, G8, G9b, G10 and G13, and up to two re-written A sides after merges of main | up to 12 sides, about 8.5-9 CPU-h, about 3-3.5 h wall |
| R needed | none; replay is Python only |

G5, G11 and G12 touch no default path, so they need no B side (M8).

Run each side in the background with output to a file. Do not run it beside the fast suite.

### I-3.2 Exact tests, witnesses, mutation controls

| part | exact test | witness (above a named floor) | mutation controls |
| --- | --- | --- | --- |
| (a) | fixed two-column `(Y, Q0, H)` with an oscillating fixed-step walk: the reported iterate equals a replay of `k*` steps; `best_iterate == k*` | `k* != last`; estimates differ by > 1e-6 | report `k*+1`; rank by the relative statistic; include iterate 0; `<=` for `<` |
| (a) one-step | best equals last, including an equal-norm step | n/a | first of ties on the one-step path |
| (b) | thresholds by hand from the tmle3 formula on a clustered continuous fixture (`n_u`, `span`, `sd_j` with `ddof=1`, the arm-mean full curve, the per-unit sum); the one-step stop index under `sample_size` | the `sample_size` one-step estimate differs from `relative` by > 1e-6 | rows for `n_u`; drop `span`; uncapped `log n` at `n_u = 30,000`; score column on an arm column; `ddof=0` |
| (b) plumbing | a non-default rule with `stop=None` raises | n/a | n/a |
| (b) report | the I-2.4 line and verdict on a `scaled_var` fit, a contrast, an MSM, and an LTMLE fit; `rule_bound_se` by hand | `b` equals `|mean IC|/se` by hand | verdict read at the `relative` bar |
| (b) contrast bound (`[rev 3.1]` F2) | a prognostic law with `(se_1 + se_0)/se_ATE > 3`: the ATE row's `rule_bound_se` equals `c (se_1 + se_0)/se_ATE` by hand and exceeds `sqrt(2) c`; each unit-weight mean-group arm row's `rule_bound_se` equals `c` (1e-12); a weighted arm row's value is computed by hand, not asserted `<= c` (`[rev 3.2]` M1); `residual_se <= rule_bound_se` is asserted only on fits that met the rule | the ratio above 3 | a `rule_bound_se` computed as `sqrt(2) c` fails the test |
| (b) alternating exits (`[rev 3.1]` F4, `[rev 3.2]` F1) | a DRTMLE fit (both orders), a DRTMLE missing-outcome fit and a point IPSI fit with `step_bound=0.01, stopping="sample_size"`. The test recomputes the outcome rule ratio **by hand** from the reported `Q*`, mechanism and reductions (scores and contributions at the reported pair). It asserts, **at every round of the trace** (rev 3.2 check minor), that the ratio the exit read equals the hand ratio at that round's pair (1e-12), and that an exit at `"tolerance"` (DRTMLE) or the tolerance break (IPSI) with `failure is None` has the hand ratio `<= 1` | (1) the reported outcome `relative_score_norm` exceeds `spec.tol`, so the shipped exit could not fire there. (2) Stale-ratio witness: under `order="benkeser"` and on the missing-outcome fit, the solver's ratio and the restated ratio differ by more than 1e-2 in ratio units at some round (recorded per round in the trace) | the outer test reads `relative_score_norm` again; the outcome entry of `worst` drops the ratio; **the exits read the solver's `rule_ratio` instead of the restated one** (fails the per-round equality at the round where witness 2 shows the two ratios differ); `_restated_outcome_score` keeps the solver's thresholds |
| (b) longitudinal | per-node `n_u` on a clustered LTMLE fit; a repeated-outcome fit applies the rule at every horizon | n/a | rows for clusters |
| (c) | per-step `t*` against a SciPy reference written from tmle3 `fit_submodel`; fixed step `t* = delta`; LTMLE intercept node `d = sign(s)` | first bounded step below the Newton step; a fit unconverged at `max_iter` moves the estimate | un-normalised `H s`; `xatol=1e-3`; upper bound `2 delta`; Newton direction. `[rev 3.1]` M2: `bounds=(-delta, delta)` is removed, because the quasi-loss along `d` has derivative `-‖s‖ < 0` at 0, so its minimiser lies in `(0, delta]` for either lower bound |
| (f) | per-arm predictions equal hand-fit per-arm `LogisticRegression` (1e-12), at all three sites | `A x W` interaction law: per-arm differs from pooled by > 1e-3 | swap the arm models; mask without `A == a` |
| (g) | stub risk sequence: stop index and `stopped_at` equal the transcribed counter; the lazy path equals the eager path at every position when `p` exceeds the path | a law whose global minimum lies past the stop changes `selected` | `>=` for `>`; no reset on ties |
| (h) | I-2.6.5 | I-2.6.5 | I-2.6.5; also C-TMLE pool reads the full set |

### I-3.3 Fixtures and their pending handling

Decision: the R scripts and parity tests ship **with the merge PR in an explicit pending state**.
Reasons: the reviewer sees each script beside the code it checks; the parity code is proven now by
a self-test, so the follow-up only adds data; and the pending state is visible in the docs. A
separate follow-up PR for the scripts would leave unreviewed scripts and no visible pending marker.

Mechanism (reuses the idea of #302's comparator-pending registry, `tests/unit/test_comparator_pending.py`,
`docs/development/method-benchmarking.md:300-330`):

- `tests/canonical/option_fixtures/registry.py`: one entry per fixture with `name`, `script`,
  `image` (the `tests/canonical/tmle3/`, `drtmle/` or `ctmle_selector/` Dockerfile), `status`
  (`"pending"` or `"present"`), `reason`, and `script_sha256`.
- `tests/unit/test_option_fixtures.py`:
  - for a pending fixture: the JSON is absent, `reason` is set, the script hash matches;
  - for a present fixture: the JSON exists, records the same script hash, and the parity test runs;
  - a self-test writes a JSON from Python in the comparator's schema, runs the parity comparison,
    and then mutates one value, which must fail. It is a check, not a skip.
- Docs label: `"exact tests, with comparator runs pending"`.
- `[rev 3.1]` M5: a test in `tests/unit/test_option_fixtures.py`, modelled on the #302 label check
  in `tests/unit/test_method_evidence.py`, asserts that the `evidence.md` and
  `technical-reference/index.md` rows carry the label exactly for the pending fixtures. A control
  sets one registry entry to `present` in a temporary copy and asserts that its row then fails the
  check while it still carries the label.
- The follow-up PR runs the images, adds the JSON, flips `status`, and fixes any defect it finds.
  This container did not run R.

| fixture | comparator | `cleverly` side | tolerance |
| --- | --- | --- | --- |
| `tmle3_updater.json` | `tmle_TSM_all()`, n = 300, `Lrnr_glm`, `cvtmle=FALSE`; updaters `sample_size`, `scaled_var`, and `constrain_step=TRUE, one_dimensional=TRUE, delta_epsilon=0.01, maxit=200` with `optim_delta_epsilon` TRUE and FALSE, each with `use_best` TRUE and FALSE. Exports `Y`, bounded `Q0`, per-arm `H`, per-step epsilons and EDs, final estimates; asserts `bound(., 0.005)` never binds | `solve_fluctuation` on the exported arrays at the default `alpha=0.9995` | step counts equal; epsilons and estimates 1e-6 |
| `drtmle_stratify.json` | `drtmle(glm_Q="W1 + W2", stratify=TRUE, guard=NULL, cvFolds=1)` and `stratify=FALSE`, n = 400 | `DRTMLE(guard=(), outcome_by_arm=True)`, IRLS GLMs, in sample | `Qn` 1e-8; estimate 1e-6 |
| `ctmle_patience.json` | `ctmleDiscrete(preOrder=TRUE, order=, patience=2, folds=)` and `patience=FALSE`; trigger at a batch end | `CTMLE(strategy="ordered", ordering=, patience=2)` | `best_k` equal; CV prefix at X16's fixture tolerance |
| `ctmle_wg.json` | `ctmleDiscrete(W=W, Wg=W[, c(1, 3)], preOrder=TRUE, order=)` | `treatment_adjustment=["W1","W3"]` | X16's ordered tolerance |

---

## I-4. Docs and roadmap edit

- `point-treatment-tmle.md` "Estimator options" (`:574`): rows for (a), (b) with the I-1.2
  one-column table and the contrast statement (no a priori contrast bound; `[rev 3.1]` F2), (c), (f), (h) with the restriction text, the case table and the instrument
  advice.
- `longitudinal-tmle.md`: finite-sample choices (`:83`), repeated outcomes (`:212`), long panel
  (`:567`): (a)-(c) per node; SDR (`:1001`) and IPSI (`:1124`): the refusals.
- `collaborative-tmle.md`: patience, D7, D7b, `Wg` pool, the restriction on admitted fits.
- `dr-tmle/theorem.md`: one sentence at the case table naming `treatment_adjustment` as a source
  of the mechanism-wrong branch.
- `point-treatment-tmle.md` (point IPSI) and `dr-tmle/targeting.md` (DRTMLE): the outer exits
  under a declared rule (`[rev 3.1]` F4).
- `scope-and-refusals.md` (sections at `:38`, `:317`, `:336`): every I-2.8 row with its code.
- `architecture-invariants.md` ("Theory and comparators", `:33`; `:45`): option defaults keep the
  old function; `score_check` reads the declared rule; the option-fixture pending state.
- `evidence.md`, `technical-reference/index.md`: fixture rows with the pending label.
- OVB docstring and sensitivity docs: I-2.6.4.
- Docstrings: numpydoc for every new field; `PointTreatment`, `CollaborativeTMLEMethod`,
  `ModelSpec` and `Targeting` are example targets (`tests/unit/test_documentation_api.py`), so each
  gets a fast example of its new field.
- Roadmap (`docs/roadmap.md`): delete the X22 row (`:215`) and section (`:830` to the line before
  `### X21` at `:853`; `[rev 3.1]` M3); add X33 if X33 has not landed; apply the section 0
  corrections; add the X26 sentence (I-2.6.4); grep `X22` and `#x22-` in `docs/`, `src/`, `tests/`
  and repoint. The grep at `92671c64` finds `roadmap.md:215`, `:830` and
  `technical-reference/method-evidence/point-treatment-survival.md:250`. That page links
  `#x22-targeting-and-fitting-options` "part (h)", which is roadmap (h), node bounds. Repoint it to
  X33 (plan part (i)), not to any X22 text.
- Prose: `python -m tests.prose`, judge each finding, `python -m tests.prose --update`,
  `accepted: <reason>` in `tests/prose-report.md`; `nox -s docs`.

---

## I-5. Order of work: commit groups

One Sonnet agent per group. Each group ends with ruff, mypy on touched modules, the listed tests,
and the hex pins (`_x22_baseline_pins.py` must match). "Replay" means an A/B side at 20 replicates
with `compare --rtol 0`.

| group | content | closing tests |
| --- | --- | --- |
| G1 | `git merge origin/main`; re-read every anchor of this plan and record moved lines. Replay tool: `--write` with `meta.json`, `--rtol`, `--all` with `REPLAY_EXCLUDED`, `compare` with the one-source refusal and `--same-source`. A side and the A/A control from a worktree with `PYTHONPATH` (I-3.1). Baseline pins script with `meta.json`; JSON hash in the progress file | `tests/unit/test_replay_committed.py`: write, compare equal, compare a mutated frame fails, rtol, `--all` equals the registry minus the exclusions, **compare exits 2 on two directories from one source** (same tree, HEAD and diff hash) and 0 with `--same-source`; two directories from one tree and HEAD with different diff hashes compare normally (`[rev 3.2]` M2) (`[rev 3.1]` F1, F3) |
| G2 | `Identification.model_restrictions`, printing in `IdentifiedEffect.summary`, `summary_lines`, result identification lines; `_matches_registered_point_identification` compares it | empty default prints nothing; a test restriction prints after the assumptions; pins |
| G3a | `StopContext`, rule thresholds, `_solve_fluctuation_ruled`, `_solve_one_step_ruled`, `Fluctuation.stopping` and `thresholds`, the warning text, `solve_submodel(stop=)` with the loud failure; `Targeting`, `TargetingSpec`, SHORTCUTS, R-b1, R-abc1 | (b) exact, plumbing, mutation rows; refusal tests |
| G3b | `_stop_context` built in `_retarget_detailed` and passed to every point site of I-1.3: TMLE, point IPSI, CV-TMLE `restrict`, DRTMLE, CTMLE candidates with `restrict(rows)`. `Fluctuation.rule_ratio`. The rule-ratio outer exits of I-2.1 (`[rev 3.1]` F4) | a non-default rule fits every point group without the loud failure; fold and C-TMLE `n_u`; a truncation curve and a bootstrap run under `stopping="scaled_var"` (M1); `rule_ratio_at` and the restated ratio in `_restated_outcome_score` and the missing-outcome loop (`[rev 3.2]` F1); the (b) alternating-exits rows of I-3.2 (F4); replay |
| G4 | LTMLE: `_fluctuate_node`, `_pooled_targeting`, `msm.py:694`, recursion dict, `_targeting()`, replay recipe; R-abc2, R-abc3 | (b) longitudinal rows; SDR and IPSI refusals; replay |
| G5 | score check and summary lines (I-2.4) for point and longitudinal results | (b) report rows |
| G6 | (c) `_bounded_step`, `step_search`, R-c1 to R-c3; measure `relative` reachability | (c) rows; replay |
| G7 | (a) best snapshot, `best_iterate`, serialization round trip | (a) rows; replay |
| G8 | (f) `_fit_outcome_by_arm` at the three sites, MTP arms, R-f1 to R-f3 | (f) rows; replay |
| G9a | (h) `CausalData` field and accessor, `PointTreatment`, `prepare`, `_check_prepared`, `TMLE.fit(treatment_covariates=)`, mechanism sites, data copies, restriction text, R-h1, R-h3, R-h4, R-h6 | spy learner; text pinned; witnesses and controls of I-2.6.5 for `TMLE` |
| G9b | (h) C-TMLE pool, ordering, candidates, `declares_full_adjustment_only`, `CTMLESelection.summary`; DRTMLE line; OVB statement; R-h2, R-h5 | C-TMLE pool reads `Wg`; admitted C-TMLE fits print the text; DRTMLE line pinned; OVB test; replay |
| G10 | (g) `_cross_validate_patient`, `CTMLESelection.patience`, `stopped_at`, R-g1, R-g2; X16 strategies if X16 merged | (g) rows; replay |
| G11 | `tests/canonical/option_fixtures/` scripts, registry, README, `test_option_fixtures.py` in the pending state | state and self-tests |
| G12 | docs (I-4) except the roadmap | `nox -s docs`; prose ledger |
| G13 | roadmap edit; prose ledger refresh; merge `origin/main`; re-write A and re-pin at the new merge base (F1); full replay; fast suite `pytest -q -n auto --dist loadgroup`; `nox -s docs`; MERGEABLE | all of it; exit codes in the progress file |

---

## I-6. Open questions with recommended answers

| # | question | recommendation |
| --- | --- | --- |
| 1 | (h) status: keep `influence_curve` under the declared restriction, or withhold (I-2.6.6)? | keep `influence_curve`. It matches X33 (e) and RM40a; case B users get a covered route by dropping the instruments from `adjustment=`. The user confirms |
| 2 | (h) registered study? | none. The exact-law witnesses pin the term. This is in tension with the brief's literal rule (withhold an exposed interval or add a non-H1 study cell); the recommended option relies on the declaration, as X33 (e) does. The user confirms. `[rev 3.1]` The reviewer notes the restriction is testable on the observed law: a later diagnostic could compare the cross-validated loss of `g` on `Wg` with `g` on `adjustment` and warn on case B. Not in X22 scope |
| 3 | fixtures: pending in the merge PR, or a follow-up PR? | pending in the merge PR (I-3.3) |
| 4 | X14 hazard and merge order | if X14 lands first, X22 refuses (R-abc4) and points to X33. If X22 lands first, X14 adds R-abc4 itself. `[rev 3.1]` M4: the parent session records that hand-off in TRACKER and in the X14 plan |
| 5 | D4 (score column on non-mean columns) | keep |
| 6 | estimand rows of `score_check` under a declared rule | diagnostic |
| 7 | `with_extra_covariate` and `Wg` | add the column to `Wg`, so refute keeps the restriction on the remaining columns |
| 8 | merge order with X16 and RM42a | RM42a and X16 first; G1 re-reads, re-writes A and re-pins at the new base (F1). If X22 goes first, use the RM42a fallback (I-2.8) and tell X16 that `declares_no_selection` must read `Wg` |
| 9 | merge order with X33 | X22 first; X33 merges main and resolves the collisions of I-2.0. X33 then fills `model_restrictions` (Part II note) |

---

# PART II. X33: longitudinal fitting options and `survival-node-bounds`

**Rev 3 notes (forced by Part I).** Each changed line is marked `[rev 3]`.

1. II-2.0 and II-2.2: X33 fills `Identification.model_restrictions` through
   `_identify_longitudinal` (`study.py:3091-3150`) with `markov_restriction(k)`
   (`longitudinal/data.py:166` on the X33 branch). X22's G2 adds the field.
2. II-2.3: X22 adds no failure kind. X33 adds `bound_excludes_data` to `TargetingFailure`
   (`iterative.py:76-83`) and `_FAILURE_TEXT` (`:93-119`).
3. II-3.1: use X22's replay tool (`--write`, `compare --rtol 0`) and the I-3.1 budget method. The
   committed-row comparison cannot gate.
4. II-3.3: the X33 R fixtures follow I-3.3's pending rule; they do not block the X33 merge.
5. II-2.5: refusals take RefusalReason codes as in I-2.8.
6. Letter map in section 0; merge collisions in I-2.0.
7. `[rev 3.1]` F6 applies to the (e) text: the consistency sentence must name the fitted nuisances,
   not the restriction alone. II-2.2 carries the corrected text. `markov_restriction(k)` on the X33
   branch (`longitudinal/data.py:166`) and its pinned test change with it.
8. `[rev 3.1]` F1 and F3 apply to II-3.1: the base side runs with `PYTHONPATH`, and the list is
   `replay --all`.

## II-1. Scope

| part | API | source | comparator | parity |
| --- | --- | --- | --- | --- |
| (d) | `Targeting(ratio_trim=None \| q)` on `LTMLE`, `SDR` | X22(d); X12 6.10; X4 F10 | `lmtp_control(.trim=)` | exact trim; the zero pattern checked through lmtp; end-to-end at a probed tolerance |
| (e) | `LongitudinalTreatment(markov_order=None \| k)` | X22(e); X12; X4; X19 | `lmtp` `k` | column sets only (lmtp fits all at-risk rows; LTMLE fits followers) |
| (i) | `Targeting(node_bounds=None \| mapping)` on iterated means and X14 hazards | X13 D4; X14 checklist 9 | `survtmle(bounds=)` | the study's pairing cells |
| (j) | `ModelSpec(hazard_pooling="node" \| "pooled")` | X14 Q8 | `survtmle` `glm.ctime`/`glm.ftime` in `t` | fixture and the study's pairing cells |

Status: (d) takes `trimmed_ratio_plugin` when the realised trimmed share is > 0 (rev 1 Q2,
accepted); (e) is unchanged under a declared statistical-model restriction (II-2.2); (i) is
unchanged under declared bounds; (j) is unchanged.

Definition of done (X33): per-part exact tests, witnesses, mutation controls and fixtures (`[rev 3]`
R fixtures may be pending, I-3.3); the `trimmed_ratio_plugin` record (all six fields) and the (e)
restriction text pinned; the study declared, run once and published, with red cells routed; A/B
replay on the X33 study list (II-3.1); docs, prose, `nox -s docs`, ruff, mypy, fast suite; roadmap:
X33 leaves and F30 is added; MERGEABLE.

## II-2. Design

### II-2.0 Plumbing

`Targeting` fields `ratio_trim` and `node_bounds`; `ModelSpec` field `hazard_pooling`;
`LongitudinalTreatment` field `markov_order`. New ordered list `_POINT_LONGITUDINAL_ONLY` with
`"point-treatment TMLE cannot apply longitudinal option(s): {names}. Remove them or use a LongitudinalTreatment design."`
(R-d2 is more specific). The bounded fluctuation honours X22's `stopping`, `iterate` and
`step_bound`. `[rev 3]` The bounded fluctuation is a new function beside X22's ruled solvers, and
it takes X22's `StopContext`.

### II-2.1 (d) ratio trim

1. Per-node entry `r_t(i)` = `num_t * I(C_t = 1) / (g_t c_t)` at the observed arm, from the unbounded
   mechanism. It is zero by **node t alone**: not at risk at t, censored at t, or `A_t` off the plan
   at t (lmtp `followed`). A unit that deviated at `s < t` and follows at `t` has a positive entry
   (finding 10.2). The entry includes censoring, so a new builder sits beside X12's `node_ratio`.
2. `Q_q = numpy.quantile(R.ravel(), q, method="linear")` over all n x T entries (R type 7), and
   `R_trim = minimum(R, Q_q)`.
3. Cumulative trimmed ratio `R~_t = prod_{s<=t} R_trim[:, s]`. Composition with `g_bounds`
   (finding 10.1, amended): the shipped clever covariate is `num_cum / bound(g_cum, lower, upper)`.
   With a trim, the implied cumulative mechanism is `g~_cum = num_cum / R~_t` where `R~_t > 0`, and
   the clever covariate is `num_cum / bound(g~_cum, lower, upper)`. Where no trim binds,
   `g~_cum = g_cum`, so the value is the shipped one for **every** `(lower, upper)`. Rows with
   `R~_t = 0` take 0. At an MTP plan, which `g_bounds` does not bound (X12 invariant 2.10), the
   clever covariate is `R~_t`.
4. Records: `RegimenFit.ratio_trim`, `trim_threshold`, `trimmed_share` (moved over positive
   entries), and `share_trimmed` per node in the support rows.
5. Status `trimmed_ratio_plugin`, placed by precedence after re-reading the statuses that X15 to
   X32 add (II-A1). All six `StatusRecord` fields are pinned:
   - `reason`: `"A longitudinal fit that trims its per-node density ratios at a declared quantile (ratio_trim=) reports no confidence interval, no p-value and no standard error. The trim binds on a fixed share of the ratios at every sample size, so the remainder keeps a term of the size of the outcome-regression error, and no result read here gives an interval for the trimmed fit. The point estimate stands. The plug-in standard error of the efficient influence curve at the trimmed ratios remains as a diagnostic under plugin_std_error and plugin_interval; it is the standard error lmtp reports. F30 in docs/roadmap.md reopens this when a paper supplies that result. ratio_trim=None fits the untrimmed estimator, whose interval the shipped evidence covers."`
   - `assessment_note`: `"the reported curve is a trimmed-ratio diagnostic: no confidence interval or p-value is available for a fit that trims its ratios, and F30 in the roadmap is the condition that reopens it"`
   - `summary_label`: `"trimmed-ratio se"`
   - `bootstrap_note`: `"a diagnostic; the bootstrap repeats the trim on each resample, and no result validates its coverage for a trimmed fit"`
   - `diagnostic_noun`: `"trimmed-ratio plug-in diagnostic"`
   - `reopened_by`: `"F30"`

### II-2.2 (e) Markov order (findings 8 and 9; decision 5)

What it is: a **statistical-model restriction** on the observed law, not an identification
assumption. The estimand stays `E[Y^d]`; identification still needs consistency, sequential
exchangeability and positivity given the full history. When the restriction is false, the nuisance
fits converge to window projections, and the estimator is generally inconsistent. The exception is
a restriction that holds for one nuisance family. A trial that assigns treatment from the window
keeps correct mechanisms, so the fit stays consistent through them; the converse holds for the
outcome regressions. The interval needs both families right. When the restriction holds, the
shipped EIF is a valid IC, though not necessarily the restricted model's efficient one.

Pinned text in `Identification.model_restrictions` (X22's field; `[rev 3]` filled by
`_identify_longitudinal` from `markov_restriction(k)`):
`"statistical-model restriction, Markov order {k}: at every node the outcome regression and the treatment and censoring mechanisms depend on the history only through W and the last {k+1} nodes. It restricts the observed-data model and does not change the estimand. The fit is consistent when the outcome regressions fitted on the window are consistent, which needs the restriction for them, or when the treatment and censoring mechanisms fitted on the window are consistent, which needs the restriction for them. The interval needs the restriction for both families and both families consistent at the usual product rate."` (`[rev 3.1]` F6; rev 3 read "The fit is consistent when the restriction holds for the outcome regressions or for the mechanisms. The interval needs it for both.")

Window at every design call site (`k` given, indices below 1 dropped):

| call site | shipped design | window |
| --- | --- | --- |
| treatment and censoring mechanism, at observed arms (fit) and at regimen assignments (`history_design(time, treatment=plan.values, include_current=...)`, `sequential.py:854-937, 996`) | `W, L_1..L_t, A_1..A_{t-1}` (+ `A_t`) | `W, A_{t-k-1}, L_{t-k}, ..., A_{t-1}, L_t` (+ `A_t`) |
| outcome regression, static nodes | `W, L_1..L_t` | `W, L_{t-k}..L_t`; static nodes' treatment blocks are omitted, because they are constant among followers (no singular IRLS design) |
| outcome regression, rule nodes | `W, L_1..L_t` (`A_s` is a function of the full history) | adds the `A_s` blocks of rule nodes `s` in `[t-k, t]`, because the window's `L` does not determine them |
| outcome regression, policy nodes (F1), MTP dose columns (X12), X19 tilt, `arm=` prediction designs (`sequential.py:1223-1275`) | the shipped plan blocks | the same plan blocks restricted to window nodes |
| SDR (X4) | the same designs | the same windows |
| X14 hazard, and any design with no `time_varying` and one baseline treatment | n/a | refused (R-e3): nothing to restrict |

The intervention frames (`history_frame`, `policy_frame`) keep the full history. Comparator parity
covers column sets only.

### II-2.3 (i) node bounds

`Targeting(node_bounds=...)`: `Mapping[grid time, (l, u)]`, or one such mapping per cause. Unnamed
nodes take `(0, 1)`. Bounds are on the reported outcome scale and are mapped through the scaler. At
node t of an iterated-mean fit:

1. `Ytilde = (Y_t - l_t)/(u_t - l_t)`. Every bounded node regression uses `pseudo_learner` on
   `Ytilde`; its prediction is clipped to `[0, 1]` and mapped to `l_t + (u_t - l_t) p`.
2. Fluctuation on `logit((Q - l)/(u - l)) + eps H` with outcome `Ytilde`. The score is
   `(u - l) P_n H (Y - Q*)`. **A root exists only when, for each column, the H-weighted mean of
   `Ytilde` over the node's followers lies in `(0, 1)`**, that is, when the weighted mean outcome
   lies inside `(l_t, u_t)` (finding 4). Without a root the quasi-likelihood has no maximiser. The
   solver checks the condition first. On failure it does not run Newton: it records
   `failure="bound_excludes_data"` (`[rev 3]` a new `TargetingFailure` kind added by X33), warns,
   and reports the fit unconverged with the pinned text
   `"the declared node bound at {t!r} excludes the data: the weighted mean outcome of the {arm} followers at that node, {m:.4g}, lies outside ({l:g}, {u:g}), so no fluctuation inside the bound solves the score equation. Widen node_bounds at {t!r}."`
3. Under X14's `survival_model="hazard"` the same map applies to each cause's hazard. `[rev 3]` X22
   refuses (a)-(c) on the hazard walk (R-abc4); X33 lifts that refusal for (b) and (a) when it
   implements the bounded hazard walk with the X22 rules.

A natural-extension verdict row records the non-survival use (base: the Gruber and van der Laan
(2010) bounded fluctuation; step: per-node application; verdict: qualifies). The result summary
prints the bounds.

### II-2.4 (j) pooled hazards

One regression over every at-risk `(unit, node)` row with one numeric column that holds the node's
grid time, for censoring and, under X14, each cause's hazard. Folds hold whole units. A linear time
column is invariant to a constant offset, because the intercept absorbs it. So survtmle's `t - 1`
prediction convention matters only through the row set. II-3.3 matches the rows first with
per-node indicators, then with linear `t` (finding 6b). Scope: designs with one width at every node
(one baseline treatment, no `time_varying`); R-j1 refuses others.

### II-2.5 Refusals (X33)

`[rev 3]` Each takes a RefusalReason code as in I-2.8: ValueErrors none; R-d2, R-e3 and R-j1
`INVALID_DECLARATION`; R-e2 DataError default.

| id | trigger | message |
| --- | --- | --- |
| R-d1 | `ratio_trim` outside (0, 1) [ValueError] | `ratio_trim must be a quantile strictly between 0 and 1; got {q!r}. ratio_trim=None trims nothing` |
| R-d2 | `ratio_trim` on point TMLE [MethodConfigurationError, per X33 deviation 1] | `ratio_trim= trims the per-node density ratios of a longitudinal fit, as lmtp's .trim does. A point-treatment fit bounds its mechanism with g_bounds=. Declare the point treatment as a one-node LongitudinalTreatment to trim its ratio` |
| R-e1 | `markov_order` not a non-negative int [ValueError] | `markov_order must be a non-negative integer; got {k!r}` |
| R-e2 | `markov_order >= T - 1` [DataError] | `markov_order={k} keeps every earlier node of this {T}-node design, so it restricts nothing. Omit markov_order= to use the full history` |
| R-e3 | no `time_varying` and one baseline treatment, or `survival_model="hazard"` [CapabilityError] | `markov_order= restricts the time-varying history, and this design has none: one baseline treatment and no time-varying covariate. Omit markov_order=` |
| R-i1 | off-grid key / unknown cause / `l >= u` / outside the range [ValueError] | `node_bounds names grid time {t!r}, which is not a node of this fit; its grid is {grid}` / `node_bounds names cause {c!r}; this fit declared {causes}` / `node_bounds at {t!r} needs lower < upper; got ({l!r}, {u!r})` / `node_bounds at {t!r} lies outside the outcome range [{a:g}, {b:g}]` |
| R-j1 | `hazard_pooling="pooled"` with differing node designs [CapabilityError] | `hazard_pooling='pooled' fits one regression over every node, so every node needs the same design. This design has {reason}, so its node designs differ. Use hazard_pooling='node'` |
| (point) | `node_bounds` or `hazard_pooling` on point TMLE | the `_POINT_LONGITUDINAL_ONLY` message |

## II-3. Evidence (X33)

### II-3.1 Bit-identity and A/B replay

New hex pins on the post-X22 main (II-A3), with the I-3.1 procedure. `[rev 3]` Use X22's
`replay --write` and `compare --rtol 0`, 20 replicates, with the I-3.1 budget method; the
committed-row comparison is reported, not gated. `[rev 3.1]` The base side runs from a worktree
with `PYTHONPATH=<wt>/src:<wt>`, and `compare` refuses one source (F1). The list is
`replay --all` (F3); the studies below are the ones X33 must see in it. A/B replay list: `canonical-ltmle`,
`canonical-ltmle-survival`, `canonical-ltmle-competing`, `canonical-ltmle-crossfit`,
`clustered-cross-fitted-ltmle`, `longitudinal-mtp`, `policy-point-mtp`,
`stochastic-categorical-ltmle`, `point-treatment-survival`, `longitudinal-msm`,
`longitudinal-repeated-outcome`, `known-node-mechanisms`, `longitudinal-sdr`, and the X14 and X19
studies by slug if registered. Exit codes in the progress file.

### II-3.2 Exact tests, witnesses, mutation controls

| part | exact test | witness | mutation controls |
| --- | --- | --- | --- |
| (d) | trim vs `lmtp:::trim` on a fixed matrix with zeros and ties (1e-15); the entry zero pattern by node-t following; the composition `num/bound(g~_cum)` by hand, including `upper < 1`; the status and the six record fields pinned | a trimmed share > 0 moves the estimate and flips the status; share 0 keeps `influence_curve` | trim the cumulative ratio; drop zeros from the quantile; trim per fold; drop censoring; zero by "followed through t" |
| (e) | column sets vs `LmtpVars$history` (tau = 4, k in {0, 1, 2}); the window at each call site of II-2.2; frames keep the full history; restriction text pinned | Markov-order-1 exact law: saturated `k=1` returns the truth and `k=0` differs. One-family law: treatment assigned from the window, with a `k=0` outcome window, still returns the truth through the mechanisms | window off by one; rule-node blocks dropped; static blocks kept (a column-set check, X33 deviation 5) |
| (i) | `Q*` in `[l_t, u_t]`; the score solves `P_n H (Y - Q*) = 0`; an exact law with bounds holding the truth returns the truth; the root check and failure text pinned on a fixture without a root | the unbounded fit leaves `[l_t, u_t]` on the fixture and the estimates differ | invert the map; apply node t's bounds at t - 1; skip the root check |
| (j) | the stacked rows equal the at-risk rows; units stay within folds; predictions equal a hand-fit pooled GLM | pooled and per-node fits differ under a time trend | drop the time column; keep post-event rows |

### II-3.3 Fixtures

`[rev 3]` Pending until the R runs, as in I-3.3. The Python exact tests of II-3.2 gate the merge.

| fixture | comparator | `cleverly` side | tolerance |
| --- | --- | --- | --- |
| `lmtp_trim.json` | `lmtp:::trim` on a fixed matrix; `lmtp_tmle(..., k=Inf, control=lmtp_control(.trim=0.9))` with the supplied matrix routed through `check_supplied_density_ratios` (`lmtp_crossfit_adapter.R:27-60`), which compares the supplied zero pattern with `cf_density_ratios` (finding 10.3) | `LTMLE(ratio_trim=0.9)`, same mechanism, the most permissive `g_bounds` | trim 1e-15; estimate and plug-in SE probed in II-A4 |
| `lmtp_history.json` | `lmtp:::LmtpVars$new(...)$history(var, t)` | the II-2.2 windows | exact column sets |
| `survtmle_pooled.json` | `survtmle(method="mean", glm.trt="W1 + W2", glm.ftime="trt*(W1 + W2)", glm.ctime=...)`, n = 500: first with X13's per-node indicators `I(t==j)*(trt+W1+W2)`, then with `trt + W1 + W2 + t` | `hazard_pooling="node"` then `"pooled"`, IRLS GLMs; the outcome fitted on followers per arm, which `trt*(W1 + W2)` equals | rows equal first; then 1e-5, probed in II-A4 |

### II-3.4 Registered study `survival-node-bounds`

Only (i) changes numbers in a way that a repeated-sampling study must measure while it keeps
inference. (d) is non-inferential and covered by fixtures (`evidence.md:349-361` precedent). (j)
runs inside the pairing cells.

| item | declaration |
| --- | --- |
| law | point-treatment survival, binary `A`, binary `W1` and `W2`, K = 5 integer nodes. Event hazard `expit(-4.5 + 0.5 A + 0.6 W1 - 0.4 W2 + 0.1 t)`; censoring hazard `expit(-4.0 + 0.2 A + 0.3 W1 + 0.15 t)`; `g = expit(0.3 + 0.5 W1 - 0.4 W2)`. Every truth is exact by summation |
| valid bounds | mean model: `u_t = 1.5 x max over (a, W, horizon in {3, 5})` of the **at-risk** iterated mean at node t, and `l_t = 0` (finding 21). Hazard model: `u_t = 1.5 x max over (a, W)` of the true hazard at node t. The design test computes the expected rate at which the unbounded fit exceeds `u_t`; if it is below one half, both factors drop to 1.1, which still holds the truth |
| cells | **P1** pairing, iterated mean: `survtmle(method="mean", bounds=valid, glm.trt="W1 + W2", glm.ftime="trt*(W1 + W2)", glm.ctime="trt + W1 + W2 + t")` vs `LTMLE(node_bounds=valid, hazard_pooling="pooled")`, with the study-local quasi-binomial IRLS regressor as `pseudo_learner` and IRLS logistic mechanisms, in sample (finding 6). **P2** pairing, hazard: `survtmle(method="hazard", bounds=hazard-valid, glm.ftime="trt*(W1 + W2) + t")` vs X14 `survival_model="hazard", hazard_pooling="pooled", node_bounds=hazard-valid`. **K** the `interval_calibration` family (the sibling-study rule): gated positive cells `F(5 \| 1)` and `RD(5)` for the bounded mean fit and for the bounded hazard fit, each with its derived `shrunken_se_control` and `noise_control` and the exact-EIF efficiency band; `F(3 \| a)` and `F(5 \| 0)` reported. **N** necessity pair (replaces X1; finding 4): both arms use a misspecified intercept-only treatment mechanism and a saturated outcome learner (`trt*W1*W2`). The positive arm has valid bounds and must be unbiased through the outcome regression. The control sets `u_5` between the H-weighted follower mean of the true `m_5` and its maximum, so a root exists and the fit converges, while the bound excludes the truth in the high-risk cells. `necessity_verdicts` reads both arms and their displacement. **W** binding witness (finding 5): on the same draws, the unbounded fit (C3) exceeds `u_t` on some node-t follower in at least half the replicates, and the bounded and unbounded estimates differ by more than `1e-4` in at least half. **C3** the unbounded fit, reported (RMSE beside the bounded fit; Benkeser 2018 Section 5) |
| calibration rule | the shipped `Margins`: the 99% Clopper-Pearson coverage interval inside `calibration_coverage = (0.92, 0.98)`, the SE-ratio interval inside `calibration_se_ratio = (0.93, 1.07)`, the efficiency band, and controls that leave the band (`calibration_verdicts`). Not loosened (decision 2) |
| pairing margins | the shipped defaults (`registry.py:58-62`: paired difference 0.15 SD, RMSE non-inferiority 1.10, coverage -0.025, calibration 0.05), declared a priori. The smoke checks feasibility only. If the smoke shows a convention gap above a default, D10 records it, and the declaration routes that P-cell under `reporting` before the run. No margin moves (finding 13) |
| sizing (pre-run design test) | n from the exact law: the smallest n in {1000, 2000, 4000} with at least 40 expected events per arm by node 5. R is the smallest multiple of 200 at which the **family-wise** probability that every gated cell passes at nominal behaviour is at least 0.95. The test computes it as the product over gated cells of each cell's pass probability: calibration cells at coverage 0.95 and SE ratio 1 under the framework's own interval functions (simulated normal replicate sets), each control's power from its declared factor, N's power from the exact-law limit of the control fit in SE units, W's probability from the exact-law exceedance rate, and the P-cells at a zero convention gap. R is expected at about 3,000 to 4,000. Probe seeds use a stream label disjoint from the run's (finding 3) |
| failure rule | a dropped or failed replicate fails the run; a survtmle error fails the run; more than 1 per cent unconverged replicates in a cell fails the run (N's control converges by design, II-2.3) |
| policy | `publication_policy="reporting"`, declared with the red-cell route in the declaration commit. A red cell goes to the red-cell ledger, and an owner row enters the roadmap only for a red cell (F10 rule). A red P-cell under D10 is pre-routed. No re-run with a new budget or margin |
| budget | measured on a 20-replicate smoke and declared; report before the run if the full run exceeds 1.5 times the declaration |
| provenance | the runner R script and the survtmle image digest are gated; the Python modules (including the study-local regressor) are listed |

`[rev 3]` The study's P-cells need R. Under the Python-studies gate, the study may publish with the
P-cells under the #302 comparator-pending label (`tests/studies/evidence/document.py:601`), while
the K, N, W and C3 cells gate.

## II-4. Checklist (X33)

`[rev 3]` (d), (e) and (j) are built on `origin/claude/project-thread-7ib1e3` (`X33-progress.md`).
The remaining items are (i), the model-restriction wiring, the pins and replay, the fixtures and the
study.

- [ ] II-A1 After X22 merges: `git merge origin/main`; resolve the I-2.0 collisions; re-read every
      site; re-check status precedence.
- [ ] II-A2 Venv; `cleverly.__file__`; baseline fast suite.
- [ ] II-A3 New hex pins on the post-X22 main; record the SHA and the hash.
- [ ] II-A4 Fixtures (pending until the R runs); probe the lmtp end-to-end and survtmle tolerances
      when they run; match rows per node first.
- [x] II-B1 Fields, `_POINT_LONGITUDINAL_ONLY`, the refusals of II-2.5 (built; `[rev 3]` codes).
- [x] II-B2 (e) windows (built); `[rev 3]` restriction text into `model_restrictions`.
- [x] II-B3 (d) entries, trim, composition, records, `trimmed_ratio_plugin` (built).
- [x] II-B4 (j) pooled regressions (built).
- [ ] II-B5 (i) bounds, root check, failure kind and text; verdict row.
- [ ] II-B6 Pins and A/B replay after B5 and the merge.
- [ ] II-C Study: design test (truths, n, R, every power) -> smoke (disjoint seeds) -> declaration
      commit with the policy, the D10 status and the budget -> push -> run once, last, nothing in
      parallel -> post-run claims, red-cell ledger, fast suite.
- [ ] II-D Docs: `longitudinal-tmle.md` (trim rule and status, window table, node bounds with the
      root condition, pooling); `inference.md` status table; `scope-and-refusals.md`;
      `architecture-invariants.md` (frames keep the full history; the trim enters before `g_bounds`
      through the implied mechanism); `natural-extension-verdicts.md`; method-evidence page and
      validation-grid row; `evidence.md`; prose; `nox -s docs`.
- [ ] II-E ruff, mypy, fast suite.
- [ ] II-F Roadmap: delete the X33 row and section; add **F30** "inference after quantile ratio
      trimming" (boundary `trimmed_ratio_plugin`; missing result: an interval for a TMLE whose
      ratios are trimmed at a fixed quantile, or a trim level that tends to 1 with stated rates);
      grep `X33` and `#x33-`.
- [ ] II-G Merge `origin/main`; MERGEABLE; PR body with the replay exit codes, tolerances, policy
      and D10.

---

## 8. Risks and decisions (both parts)

| id | item | decision |
| --- | --- | --- |
| D-a | `scaled_var` and `sample_size` status | `influence_curve`; score check by the declared rule; realised residual line; per-n table (decision 1) |
| D-b | study calibration rule | the sibling `interval_calibration` rule; R sized for a family-wise pass probability of at least 0.95 (decision 2) |
| D-c | `step_bound` with `relative` | allowed and documented; the convergence diagnostics report it (decision 3) |
| D-d | (h) text | `[rev 3]` a statistical-model restriction (I-2.6.3); `influence_curve` under the restriction; the withholding status is the contained alternative (I-2.6.6) |
| D-e | (e) text | a statistical-model restriction; one family suffices for consistency (decision 5) |
| D-f | R fixtures | `[rev 3]` pending in the merge PR; Python exact tests gate |
| D-g | outer exits of alternating engines under a declared rule | `[rev 3.1]` F4 option 1: the outcome equation is judged by `rule_ratio`; the other equations keep `tol` |
| D-h | contrast coverage under `scaled_var` | `[rev 3.1]` F2: no a priori bound; `rule_bound_se` computed per fit; realised line |
| D4 | `scaled_var` on non-mean or weighted columns uses the score column | declared |
| D7, D7b | `ctmle` tie and batch conventions | declared; the fixture trigger sits at a batch end |
| D10 | study convention gaps | pre-routed under `reporting` if the smoke shows one; no margin change |
| R1 | merge drift (X16, RM42a, X33, X14) | G1 re-reads; pins after each merge |
| R2 | rare-event calibration red | n and R from the design test; `reporting` declared up front |
| R3 | cross-platform drift | measured: up to 1.15e-10 against committed rows; CI uses `rtol >= 1e-12` on deterministic fits only; bit-exact checks local only |
| R4 | memory while the study runs | probes with n <= 8k and < 4 GB |
| R5 | study budget with R of 3,000 to 4,000 | smoke-measured; reported before the run above 1.5 times |

---

## 9. Review disposition

### 9.1 `X22-plan-review.md` (rev 2, kept)

| finding | severity | disposition | where |
| --- | --- | --- | --- |
| 1 score check contradiction; coverage bound | High | adopted (decision 1) | I-1.2, I-2.4 |
| 2 `replay_committed` cannot do the checks | High | adopted: `--rtol`, `--write`, `compare`; `[rev 3]` sized and measured | I-3.1, II-3.1 |
| 3 gate arithmetic | High | adopted with decision 2 | II-3.4 |
| 4 X1 cannot solve its score | High | adopted: necessity pair N; root condition and failure text | II-2.3, II-3.4 |
| 5 W1 cannot pass | High | adopted: W on the unbounded fit | II-3.4 |
| 6 survtmle conventions | High | adopted | II-2.4, II-3.3, II-3.4 |
| 7 (h) condition | Medium | `[rev 3]` superseded by the screen disposition (9.2) | I-2.6 |
| 8 (e) meaning | Medium | adopted (decision 5) | II-2.2 |
| 9 (e) window coverage | Medium | adopted | II-2.2 |
| 10 (d) composition, zero set, record | Medium | 10.2-10.4 adopted; 10.1 adopted in aim with the implied-mechanism formula | II-2.1 |
| 11 body not split | Medium | adopted | whole file |
| 12 `step_bound` with `relative` | Medium | adopted (decision 3) | I-2.2 |
| 13 margins from the smoke | Medium | adopted | II-3.4 |
| 14 CI bit-identity | Medium | adopted | I-3.1 |
| 15 `alpha=1` | Low | adopted: the default `alpha` | I-3.3 |
| 16 "only" overstates | Low | adopted: "usually" | I-2.1 |
| 17 one-step ties | Low | adopted | I-2.3 |
| 18 ctmle batches | Low | adopted: D7b | I-2.7 |
| 19 citation | Low | adopted | section 0, II-3.4 |
| 20 full curve for mean columns | Low | adopted | I-2.1 |
| 21 bounds definition | Low | adopted | II-3.4 |

### 9.2 `PLAN-SCREEN-LINEAR-REMAINDER.md` X22 section (rev 3)

| item | disposition | where |
| --- | --- | --- |
| (h) exposed; rev 2 text wrong | adopted; algebra re-derived and checked on an exact law | I-2.6.2 |
| restriction text | adopted, with "both nuisances consistent at the usual product rate" added to the interval sentence | I-2.6.3 |
| DRTMLE pointer | adopted, as a pinned result-summary line | I-2.6.3 |
| admitted C-TMLE fits carry the same text | adopted: the text is design-level | I-2.6.3 |
| OVB guard admits C-TMLE fits | moot at `92671c64` (every collaborative fit is refused); plain TMLE admitted and stated | I-2.6.4 |
| status options | recommended option adopted; the alternative written as a swap | I-2.6.6, I-6 Q1 |
| witness | adopted, **corrected**: the δ-formula holds for linear fluctuation only; the logistic witness uses `Q*` | I-2.6.5 |
| X26 composition flag | adopted as a roadmap sentence | I-2.6.4 |

### 9.3 `X22-plan-review-rev3.md` (rev 3.1)

See the "Rev 3.1" table at the top of this file: 16 findings, all adopted.

### 9.4 `X22-plan-review-rev3.1.md` (rev 3.2)

See the "Rev 3.2" table at the top of this file: 3 findings, all adopted.

## Orchestrator note (2026-10-08): linear-remainder check

Before implementation, check every interval this plan ships against the linear-remainder pattern
in AGENT-BRIEF.md and LINEAR-REMAINDER-AUDIT.md. Record the result in the progress file. If an
interval is exposed, stop and report before implementing it. `[rev 3]` I-1.2 records the check:
only (h) is exposed, and only when its declared restriction fails. The user confirms I-6 Q1 and
Q2 before G9a starts.
