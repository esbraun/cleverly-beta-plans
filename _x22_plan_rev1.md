# X22 plan: targeting and fitting options

Revision 1 (2026-10-07). Planning agent. Baseline read: worktree `cleverly-tmle-beta-x22` at
`d7727727` (origin/main after F1), plus the X12 branch (`b3a25e2d`), the X13 branch (`60a978bd`,
which carries X12), and the plan files X4, X12, X13, X14, X16, X19, X25, X30. X22 is implemented
after X12, X13, X15, X17, X29, X16, X30, X4, X14, X19 and X32 merge. Every file:line below is a
reading aid at those revisions, not a binding location. Step A1 re-reads each site after the merge.

---

## 0. Sources read for this plan

| source | where | what it fixes for X22 |
| --- | --- | --- |
| `tmle3` 0.2.0 at `ed72f8a` | printed from the pinned image `cleverly-tmle3-reference:ed72f8a` (`tmle3_Update$public_methods`) | `initialize(maxit=100, cvtmle=TRUE, one_dimensional=FALSE, constrain_step=FALSE, delta_epsilon=1e-4, convergence_type=c("scaled_var","sample_size"), fluctuation_type, optim_delta_epsilon=TRUE, use_best=FALSE)`. `check_convergence`: `scaled_var` threshold `sqrt(var(IC)/n)/min(log(n),10)` per parameter, `sample_size` threshold `1/n`, `n = length(unique(tmle_task$id))`, test `all(abs(ED) <= threshold)`. `update`: `update_best` after every non-converged step and once after the loop, then `cache$set_best()`; the initial fit is never a candidate. `update_best`: ranks iterates by `sqrt(sum(ED^2))` (raw ED). `fit_submodel` with `constrain_step=TRUE`: stops on a multi-column `H` unless `one_dimensional=TRUE`; `optim(par=delta_epsilon, fn=mean loss, lower=0, upper=delta_epsilon, method="Brent")`, or `epsilon <- delta_epsilon` when `optim_delta_epsilon=FALSE`. `collapse_covariates`: `H %*% (ED/norm(ED,"2"))`. `generate_submodel_data`: `bound(initial, 0.005)` at every step. The runner `tests/canonical/tmle3/run_tmle3.R:26-33` already uses `convergence_type="sample_size", constrain_step=TRUE, delta_epsilon=0.001, optim_delta_epsilon=FALSE, maxit=200` for ATT/ATC |
| `lmtp` 1.5.4 | `_x12_lmtp_src/` | `R/utils.R:41-42` `trim <- function(x, trim) pmin(x, quantile(x, trim, na.rm=TRUE))`. `R/density_ratios.R:21` applies it **once to the whole recombined n x tau matrix of per-node (non-cumulative) ratios**, after cross-fitting. `:61` the per-node ratio is `pred*obs*at_risk*followed/(1-pmin(pred,.999))`, so it includes censoring and **zeros enter the quantile**. `R/lmtp_control.R:27` default `.trim = 0.999`, 1 means none. `R/eif.R:8-10` the cumulative weight is the row `cumprod` of the trimmed matrix. `R/Vars.R:38-52, 86-108` `history(var, t)` with `l <- t - k - 1`; `R/density_ratios.R:38` the mechanism at node t reads `history("A", t), A_t, C_t`; `R/tmle.R:41` the outcome regression at node t reads `history("L", t + 1)` |
| `survtmle` 1.1.1 | `_x13_survtmle/survtmle/` | `R/survtmle.R:82-88` `bounds`: a frame with `t` and `l<j>`, `u<j>` per cause, on the iterated means (`method="mean"`) or the hazards (`method="hazard"`). `R/makeDataList.R:50-75` missing bounds default to 0 and 1. `R/iterated_mean_estimate.R:127-147` bounded GLM by `optim(BFGS, reltol=1e-7)` on `Ytilde=(N-l)/(u-l)`; `:214` `stop("Super Learner code with bounds not written yet")`. `R/iterated_mean_fluctuate.R` bounded fluctuation on the `Qtilde` logit scale. `R/hazards_estimate.R:88` the hazard branch. Censoring is one pooled regression in `t` (X13 plan, source table) |
| `ctmle` 0.1.2 | `_x16_ctmle_src/` | `ctmle_discrete.R:20` "patience ... Used only when (preOrder = TRUE)", `:86` default `patience=FALSE`, `:123-147` with `preOrder=TRUE` the CV runs first and `stage2` builds `best_k` candidates. `functions_discrete.R:470, 626-646`: counter rises when `score[j] > pointer` (strict), resets and moves `pointer` when `score[j] <= pointer`, `DONE` at `count >= patience`. `:650` `best_k <- max(which(score == min(score)))` |
| `drtmle` 1.1.2 at `538a3a2` | printed from `cleverly-drtmle-reference:538a3a2` (`drtmle:::estimateQ`) | `stratify=TRUE`: for each `a` in `a_0`, `glm(Y ~ glm_Q)` (or SuperLearner) on rows with `trainA == a & include`, design `W` only, predicted on every validation row. Default `stratify=FALSE` |
| Hoffman et al. (2024) lmtp tutorial | `_x12_hoffman2024_arxiv.txt:534, 898-899` | "truncate the density ratios at a certain threshold, e.g. the 98th quantile. This is akin to truncating a propensity score, and may have potential for biases." No inference result for a trimmed fit |
| shipped code | `fluctuation/iterative.py:484-616` (`solve_fluctuation`), `:705-771` (`_newton_logistic`), `fluctuation/one_step.py:54-160`, `fluctuation/_score.py:71-86`, `estimators/targeting.py:173-215, 266-277, 417-466, 545-669`, `methods.py:214-271, 439-520, 640-743`, `estimators/_nuisance.py:1031-1376`, `estimators/ctmle.py:849-922, 1648-1859`, `longitudinal/data.py:873-1080`, `study.py:1925-2122, 2205-2240, 2748-2802`, `_inference_status.py` | see section 2 |

Two statements in the roadmap section are wrong against the code and the sources. The plan corrects
both (roadmap edit in step F):

1. Part (b) says "the shipped variance-scaled rule". The shipped rule is not variance-scaled. It is
   `max_j |P_n S_j| / mean(|w h_j|) <= tol` (`_score.py:71-86`, `iterative.py:578-584`), with
   `tol = 1e-10`.
2. Part (d) says "trim the cumulative density ratio". `lmtp` trims the **per-node** ratio matrix at
   one pooled quantile, zeros included, and then forms the cumulative product (`utils.R:41`,
   `density_ratios.R:21`, `eif.R:8`). The X12 branch's added sentence already names the per-node
   `RegimenFit.node_ratio`.

---

## 1. Scope

### 1.1 Options, source rows and comparator parity

| part | option (API) | source row | comparator setting | parity after X22 |
| --- | --- | --- | --- | --- |
| (a) | `Targeting(iterate="last" \| "best")` | roadmap X22(a); X14 review F5 ("keep X22 (a) as the owner of `use_best` for iterative loops") | `tmle3_Update(use_best=)` | exact on the solver fixture (3.3) |
| (b) | `Targeting(stopping="relative" \| "scaled_var" \| "sample_size")` | X22(b) | `convergence_type=` | `sample_size` exact; `scaled_var` with one declared difference (D4) |
| (c) | `Targeting(step_bound=None \| float, step_search=True)` | X22(c) | `constrain_step=TRUE, delta_epsilon=, optim_delta_epsilon=` (with the one-dimensional collapse) | exact to the Brent tolerance on the solver fixture |
| (d) | `Targeting(ratio_trim=None \| q)` on `LTMLE` and `SDR` | X22(d); X12 6.10 (`node_ratio`); X4 F10 (SDR reads the same ratio) | `lmtp_control(.trim=)` | exact on the trim fixture; end-to-end at a probed tolerance |
| (e) | `LongitudinalTreatment(markov_order=None \| k)` | X22(e); X12 6.10; X4 F10; X19 (x.trt/x.out note) | `lmtp_*(k=)` | exact column sets against `LmtpVars$history` |
| (f) | `ModelSpec(outcome_by_arm=False)` for `TMLE`, `DRTMLE`, `CTMLE` | X22(f) | `drtmle(stratify=TRUE)` | fixture at 1e-6 |
| (g) | `CollaborativeTMLEMethod(patience=None \| p)` / `CTMLE(patience=)` | X22(g); X16 parity table ("X22 (g), open") | `ctmleDiscrete(preOrder=TRUE, patience=)` | fixture on `best_k` and the CV-score prefix |
| (h) | `PointTreatment(treatment_adjustment=None \| [...])` | X16 Q2 (accepted: "X22 part (h)") | `ctmleDiscrete/ctmleGlmnet(Wg=)` | fixture through the ordered path |
| (i) | `Targeting(node_bounds=None \| mapping)` on `LTMLE` iterated means and the X14 hazard model | X13 D4; X14 checklist 9 ("covers `method = "hazard"`") | `survtmle(bounds=)` | registered study cells (3.6) |
| (j) | `ModelSpec(hazard_pooling="node" \| "pooled")` for censoring regressions and X14 event hazards | X14 Q8 | `survtmle` `glm.ftime`/`glm.ctime` in `t`, MOSS, `tmle3` survival | fixture, and the study's pairing cells |

Not in scope, with reason: `tmle3` `fluctuation_type="weighted"` (shipped as `target_weights=`);
`tmle3` `cvtmle=` (shipped CV-TMLE); `ctmle` `stopFactor=` (X16: not needed); `lmtp`
`.learners_trt_folds`, `.return_full_fits` (no estimator effect); fold-wise targeting of `LTMLE`
(the X25 review note on X24's centred rule does not apply, because no X22 part adds fold
targeting).

### 1.2 Inference status per option

| part | status | honest reason |
| --- | --- | --- |
| (a), (b), (c) | unchanged | numerical choices. The reported fit runs `validation.score_check` as now. `scaled_var` leaves at most `se/min(log n,10)` of score, which is `se/10` above n = 22,026, so it is `O(n^{-1/2})` and not `o(n^{-1/2})`: the estimate moves by at most 0.1 SE and a 95% Wald interval keeps at least `Phi(1.86) - Phi(-2.06) = 0.9489` coverage. State this on the page. No status change |
| (d) | new non-inferential status `trimmed_ratio_plugin` when the realised trimmed share is > 0 | a fixed-quantile trim binds on a fixed share at every n. The remainder then carries `P_0 (r_trim - r_0)(Q - Q_0)`, which is `O(||Q - Q_0||)` and not `o(n^{-1/2})` for a nonparametric `Q`. No source gives an interval (Hoffman 2024: "may have potential for biases"). The point estimate and the plug-in SE of the EIF at the trimmed ratio stay, as `plugin_std_error` / `plugin_interval`, which is the number `lmtp` reports. Reopened by new future investigation **F30** |
| (e) | unchanged, under a declared restriction | a Markov restriction is a model restriction on the law. When it holds, both nuisances are consistent and the shipped EIF is the IC. When it fails both nuisances are misspecified and the interval does not cover. The identification summary states it |
| (f) | unchanged | a nuisance estimator choice |
| (g) | `working_mechanism_plugin` (unchanged) | a shorter path. X18 (j) still applies when the stopped path's one candidate is the full set |
| (h) | unchanged, under a declared restriction | `A` independent of `W \ Wg` given `Wg`. When it fails, `g` is misspecified and only the outcome regression protects consistency. The identification summary states it |
| (i) | unchanged, under declared bounds | the bounds restrict the statistical model. With the truth strictly inside, the tangent space and EIF are unchanged (Benkeser et al. 2018, Section 4). A bound that excludes the truth biases the fit; the result summary prints the bounds |
| (j) | unchanged | a nuisance estimator choice |

### 1.3 Definition of done

- Each part: (i) a default bit-identity test (3.1), (ii) a witness on a law where the option binds
  and moves the fit, (iii) a mutation control that fails when the option's key component is wrong,
  (iv) its comparator pairing from 1.1, (v) refusals with pinned messages (2.11).
- (d): the `trimmed_ratio_plugin` record text is pinned, and the result summary prints it. (e) and
  (h): the identification assumption text is pinned. The roadmap acceptance sentence "(d) and (e)
  name their assumption in the identification summary" is reworded: trimming is an estimator
  choice that the identification does not read, so (d) states itself in the status note.
- The registered study `survival-node-bounds` (3.6) is declared, run, and published, with its red
  cells routed under the pre-declared policy.
- `replay_committed replay` of every registered study whose path an option touches returns 0
  differences against `origin/main` at `--rtol 0` locally, and against the committed rows at
  `--rtol 1.7e-15`.
- Docs (step F), prose ledger, `nox -s docs`, ruff format and check over the tree, mypy, the fast
  suite. Roadmap: X22 (and X33 if split) leaves the file; F30 added; every `#x22-` link fixed.
- `git merge origin/main` and `gh pr view <n> --json mergeable` returns MERGEABLE.

---

## 2. Design per option

### 2.0 Shared plumbing

- New `Targeting` fields: `iterate`, `stopping`, `step_bound`, `step_search`, `ratio_trim`,
  `node_bounds`. New `ModelSpec` fields: `outcome_by_arm`, `hazard_pooling`. Each default leaves
  the shipped branch untouched: every option is read as `if option is default: <old code>`, never
  as an arithmetic identity on the old path (for example, never `min(R, inf)`).
- `SHORTCUTS` gains each field. `estimator_kwargs` passes them. `TargetingSpec` gains `iterate`,
  `stopping`, `step_bound`, `step_search`. `TMLE._spec()` (`tmle.py:3533`) fills them.
- The point engine refuses `ratio_trim`, `node_bounds`, `hazard_pooling != "node"` with one new
  ordered list `_POINT_LONGITUDINAL_ONLY` and the message
  `"point-treatment TMLE cannot apply longitudinal option(s): {names}. Remove them or use a LongitudinalTreatment design."`
  Part (d) has a more specific message (2.11 R-d2) because it has a working route.
- `LTMLE` keeps (a), (b), (c) (2.4). `outcome_by_arm` joins `_LONGITUDINAL_POINT_ONLY`
  (`LTMLE` already fits each regression on its regimen's followers).
- Serialization: new fields on `Fluctuation` and `RegimenFit` ride the existing pickle; no
  migration (CLAUDE.md).

### 2.1 (b) stopping rule

A rule object `StopRule` in `fluctuation/_score.py` with `solved(score, contributions) -> bool` and
`statistic(...)`. Only the two new rules use it; `"relative"` keeps the shipped expressions.

| rule | per-column statistic | threshold | `n` |
| --- | --- | --- | --- |
| `relative` (default) | `|P_n S_j| / mean(|w h_j|)` | `tol` | n/a |
| `sample_size` | `|P_n S_j| * span` | `1 / n_u` | units: clusters when declared, else rows (tmle3 `length(unique(id))`) |
| `scaled_var` | `|P_n S_j| * span` | `sd_j / (sqrt(n_u) * min(log n_u, 10))` | as above |

`span` is the outcome scaler's width (`OutcomeScaler`), so the test reads the reported scale, as
`tmle3`'s ED does. `sd_j` is the sample SD (`n_u - 1`) of the per-unit score contributions
`w_i h_ij (Y_i - Q*_i) * span`, summed within clusters. Declared difference D4: `tmle3` uses the
full IC of the parameter, which adds `Q_a(W) - psi_a`; the loop has no group-generic IC, so the
rule uses the score column. On the TSM fixture the two thresholds differ, so 3.3 pins
`scaled_var` against a NumPy reference of this rule and against `tmle3` only at the reported
estimate within the two thresholds.

Where it applies: the outer test of `solve_fluctuation` (`iterative.py:579, 584`), the walk test of
`solve_one_step` (`one_step.py` loop condition and `converged`), every LTMLE per-node solve, and the
X14 hazard walk's stop. Inner Newton keeps `tol=min(tol, 1e-12)`, so an unbounded iterative fit
takes the same MLE step. There (b) changes only `converged`, `failure`, `n_iter` and the warning.
It moves estimates under (c) and under `algorithm="one_step"`. `tol` keeps its other roles: the
projection, mechanism and reduction alternation exits read `spec.tol` unchanged (documented). The
`ConvergenceWarning` text names the active rule:
`"targeting step did not meet the {rule} stopping rule after {k} iteration(s) (largest score over threshold = {x:.3g}): ..."`;
the `relative` text stays byte-identical.

### 2.2 (c) step bound

`step_bound=delta` applies to `algorithm="iterative"` with `fluctuation="logistic"`. Each outer
iteration replaces the Newton solve with `tmle3`'s constrained step:

1. `s` = current score vector on the fit submodel; if `||s||_2 == 0`, stop.
2. Direction `d = s / ||s||_2`; collapsed covariate `H d` (`collapse_covariates`).
3. `step_search=True`: `t* = argmin_{t in [0, delta]} mean weighted quasi-loss(current + t H d)` by
   `scipy.optimize.minimize_scalar(method="bounded", bounds=(0, delta), options={"xatol": 1.4901161193847656e-08})`
   (R `optim(method="Brent")` calls `optimize(tol = reltol = sqrt(.Machine$double.eps))`).
   `step_search=False`: `t* = delta`.
4. `epsilon += t* d`; the carried fits move by `t* d` as now. The rule of 2.1 decides the stop.

With `max_iter=20` a small bound usually stops unconverged; the docstring says to raise `max_iter`
(the tmle3 runner uses 200). Under `target_weights=True` the loss uses `fit_weights` and
`fit_submodel`, as the Newton path does. Default `None` keeps `_newton_logistic`.

### 2.3 (a) best iterate

`iterate="best"`: the loop records each iterate `k >= 1` (never the initial fit, as `tmle3`) with
its raw score vector on the reported scale; the reported iterate minimises `||P_n S * span||_2`
(`tmle3` `update_best`), first index on ties. The loop still stops by the rule of 2.1. The
returned `Fluctuation` holds that iterate's `epsilon`, `targeted`, `carried`, `score`, and
`converged` (judged at that iterate), the full `trace`, and new `best_iterate: int | None`
(`None` under `"last"`). `describe_failure` names the iterate. Under `algorithm="one_step"` the
walk is norm-monotone, so best equals last; this is accepted and pinned, not refused. Alternation
loops (projection, mechanism, reduction) apply (a) to each inner solve only; their outer exits are
unchanged and documented.

### 2.4 Engines for (a), (b), (c)

`TMLE`, `CTMLE` (every inner targeting through `solve_submodel`), `DRTMLE` (each inner solve; the
alternation exit is unchanged), `LTMLE` and `SDR` per-node `solve_fluctuation` calls
(`sequential.py:1353`, `msm.py:670`). The X14 hazard walk takes (b), accepts (a) as a pinned
no-op, and refuses (c) (R-c4). `fluctuation="linear"` refuses all three (R-abc1).

### 2.5 (f) per-arm outcome regression

`ModelSpec(outcome_by_arm=True)`: in `fit_nuisances` (outcome section, `_nuisance.py:1265-1318`)
fit one learner per arm code `a` on rows `observed & recorded & (A == a)` with the design that
drops the treatment column (`W`, plus `Z` under an intermediate), inside every fold. Predictions:
`"observed"` row `i` from its own arm's model; counterfactual `a` from arm `a`'s model on every row;
the companion likewise. Arm-coded treatments only (R-f1). Composes with missing outcomes, missing
treatment, intermediate, strata, clusters, weights, MSM over arms, incremental, C-TMLE (base
outcome fit), OAT, DRTMLE. Default keeps the one `cross_fit_companion` call.

### 2.6 (h) treatment-mechanism covariates

`PointTreatment(treatment_adjustment=None | Sequence[str])`, a subset of `adjustment` (empty
allowed). `CausalData` records `treatment_covariate_index`. The treatment mechanism (arm
classifier, continuous density, screening, `_retained_covariates`) fits on those columns. The
outcome regression, missingness mechanism and treatment-observation mechanism keep the full
`adjustment`. C-TMLE: the candidate pool of greedy, ordered, discrete, lasso and learners is the
subset (`ctmle` `Wg`); `declares_full_adjustment_only` compares with the subset, so X18 (j) reads
"the full treatment adjustment". OAT refuses (R-h2). Identification (`_point_identification`)
appends:
`"treatment-mechanism restriction: {A} is independent of {W minus Wg} given {Wg}, so the fitted treatment mechanism conditions on {Wg} only"`,
and the required nuisances name `g(A | Wg)`. Pinned.

### 2.7 (g) patience on a C-TMLE path

`CTMLE(patience=p)` for every strategy that selects a position by cross-validated risk (greedy,
ordered, discrete, lasso, learners). With `p` set, `_Selector.cross_validate` scores position by
position: every fold's path is built lazily (a generator over `_forward_path` / the indexed path),
position `k`'s pooled CV risk is computed (loss plus the pooled-curve penalty of that position),
and the `ctmle` counter runs: `count += 1` when `risk[k] > pointer` (strict); otherwise
`pointer = risk[k]`, `count = 0`; stop when `count >= p`. The full-sample path is then built to the
last scored position, and `selected = argmin` (first of ties, unchanged). `CTMLESelection` gains
`patience` and `stopped_at`. Default `None` keeps the eager path and `cross_validate` unchanged.
Declared difference: `ctmle` takes the last of tied minima (`max(which(...))`); `cleverly` keeps
the first, its shipped convention.

### 2.8 (e) Markov order

`LongitudinalTreatment(markov_order=None | k)`, `0 <= k <= T - 2` (R-e1, R-e2). `LongitudinalData`
gains `markov_order` and two nuisance-design methods. The intervention frames
(`history_frame`, `policy_frame`) keep the full history: a rule or policy is part of the
intervention, and `lmtp` also hands shifts the full data.

| design | full history (shipped) | `markov_order=k` (`lmtp` `history()`) |
| --- | --- | --- |
| treatment and censoring mechanism at node t | `W, L_1..L_t, A_1..A_{t-1}` (+ `A_t` for censoring) | `W, A_{t-k-1}, L_{t-k}, A_{t-k}, ..., A_{t-1}, L_t` (+ `A_t`), indices below 1 dropped |
| outcome regression at node t | `W, L_1..L_t` (followers; no treatment blocks) | `W, L_{t-k}, A_{t-k}, ..., L_t, A_t` |

The outcome window carries its treatment blocks, as `lmtp`'s `history("L", t+1)` does: under a
dynamic rule `A_s` is a function of covariates outside the window, so the window's `L` columns do
not carry it. `k = T - 1` would therefore not reproduce the shipped design, so it is refused as
"restricts nothing". Identification appends:
`"Markov restriction of order {k}: at every node the outcome regression and the treatment and censoring mechanisms depend on the history only through W and the last {k+1} nodes. A wrong restriction misspecifies both and the interval does not cover"`;
the functional's per-node `history` lists the window. Applies to `LTMLE` and `SDR`, every plan.

### 2.9 (d) quantile trimming of the per-node ratio

`Targeting(ratio_trim=q)`, `0 < q < 1`, on `LTMLE` and `SDR`:

1. Per-node ratio `r_t = num_t * I(C_t = 1) / (g_t * c_t)` at the observed arm, from the unbounded
   mechanism, zero where the unit is not at risk, not observed or does not follow (`lmtp`
   `density_ratios.R:61`). This includes censoring; X12's `node_ratio` does not, so a new
   `node_ratios_with_censoring` builds it.
2. `Q_q = numpy.quantile(R.ravel(), q, method="linear")` over all n x T entries, zeros included
   (R `quantile` type 7). `R_trim = minimum(R, Q_q)`.
3. Cumulative `prod_{s<=t} R_trim[:, s]`. Clever covariate at node t =
   `min(cumulative trimmed, cumulative_numerator_t / lower)` on plans that `g_bounds` binds (the
   shipped value is `min(R_t, num_t/lower)`), and the cumulative trimmed ratio alone at an MTP plan
   (X12 invariant 2.10).
4. Record on `RegimenFit`: `ratio_trim`, `trim_threshold = Q_q`, `trimmed_share` (entries moved
   over positive entries), and per node in the longitudinal support rows as `share_trimmed`
   beside `share_truncated`.
5. Status `trimmed_ratio_plugin` when `trimmed_share > 0`. Insert it in `NON_INFERENTIAL` after
   `estimated_weight_plugin` and before `few_cluster_plugin`. Record text (pinned):
   reason `"A longitudinal fit that trims its per-node density ratios at a declared quantile (ratio_trim=) reports no confidence interval, no p-value and no standard error. The trim binds on a fixed share of the ratios at every sample size, so the remainder keeps a term of the size of the outcome-regression error, and no result read here gives an interval for the trimmed fit. The point estimate stands. The plug-in standard error of the efficient influence curve at the trimmed ratios remains as a diagnostic under plugin_std_error and plugin_interval; it is the standard error lmtp reports. F30 in docs/roadmap.md reopens this when a paper supplies that result. ratio_trim=None fits the untrimmed estimator, whose interval the shipped evidence covers."`;
   `summary_label="trimmed-ratio se"`, `diagnostic_noun="trimmed-ratio plug-in diagnostic"`,
   `reopened_by="F30"`.

### 2.10 (i) node bounds and (j) pooled hazards

`Targeting(node_bounds=...)`: `Mapping[grid time, (l, u)]` for one cause, or
`Mapping[cause, Mapping[grid time, (l, u)]]`; unnamed nodes take `(0, 1)` (survtmle). Bounds are on
the reported outcome scale and are mapped through the scaler. At node t of an iterated-mean fit
(any `LTMLE` outcome; the survival recursion is the comparator's case):

1. `Ytilde = (Y_t - l_t)/(u_t - l_t)` (may leave `[0,1]`, as in survtmle). Every bounded node
   regression uses `pseudo_learner` (a regression learner) on `Ytilde`; its prediction is clipped
   to `[0, 1]` and mapped to `l_t + (u_t - l_t) p` (the survtmle construction; survtmle has GLM
   only, `iterated_mean_estimate.R:214`).
2. Fluctuation on `logit((Q - l)/(u - l)) + eps H` with outcome `Ytilde`. The quasi-likelihood and
   `_newton_logistic` accept any real `y`. The score is `(u - l) P_n H (Y - Q*)`, so it solves the
   shipped equation. `Q*` stays in `[l_t, u_t]`.
3. Under X14's `survival_model="hazard"` the bounds apply to each cause's hazard `lambda_j(t)` by
   the same map inside X14's walk.

The result summary prints the bounds. A natural-extension verdict row records the non-survival
use: base Gruber and van der Laan (2010) bounded logistic fluctuation, step "per-node application
of the shipped bounded fluctuation", objection search none found, verdict qualifies.

`ModelSpec(hazard_pooling="pooled")`: one regression over every at-risk `(unit, node)` row, with
one numeric column holding the node's grid time, for the censoring mechanism and, under X14, each
cause's event hazard. Folds hold whole units. Weights repeat per unit row. Scope: designs whose
node designs share one width, which is the point-treatment survival design (one baseline treatment
held over every node, no `time_varying`): R-j1 refuses others.

### 2.11 Refusals (exact messages; class in brackets)

| id | trigger | message |
| --- | --- | --- |
| R-a1 | `iterate` not in {last, best} [ValueError] | `iterate must be 'last' or 'best'; got {v!r}` |
| R-b1 | unknown `stopping` [ValueError] | `stopping must be 'relative', 'scaled_var' or 'sample_size'; got {v!r}` |
| R-c1 | `step_bound` not positive finite [ValueError] | `step_bound must be a positive finite number; got {v!r}. step_bound=None takes the full Newton step` |
| R-c2 | `step_bound` with `algorithm="one_step"` [MethodConfigurationError] | `algorithm='one_step' already walks the universal least-favorable submodel in steps of step_size. step_bound= bounds the steps of algorithm='iterative'` |
| R-c3 | `step_search=False` without `step_bound` [MethodConfigurationError] | `step_search= chooses how a bounded step is taken, so it needs step_bound=` |
| R-c4 | `step_bound` on `survival_model="hazard"` [CapabilityError] | `survival_model='hazard' walks its own path in steps of step_size, so step_bound= does not apply. Use survival_model='iterated_mean' for a bounded Newton step` |
| R-abc1 | any non-default (a)-(c) with `fluctuation="linear"` [MethodConfigurationError] | `fluctuation='linear' solves the score equation in one closed-form step, so it has no iterate, stopping rule or step bound to choose. Remove iterate=, stopping= and step_bound=, or use fluctuation='logistic'` |
| R-d1 | `ratio_trim` outside (0, 1) [ValueError] | `ratio_trim must be a quantile strictly between 0 and 1; got {q!r}. ratio_trim=None trims nothing` |
| R-d2 | `ratio_trim` on point TMLE [CapabilityError] | `ratio_trim= trims the per-node density ratios of a longitudinal fit, as lmtp's .trim does. A point-treatment fit bounds its mechanism with g_bounds=. Declare the point treatment as a one-node LongitudinalTreatment to trim its ratio` |
| R-e1 | `markov_order` not a non-negative int [ValueError] | `markov_order must be a non-negative integer; got {k!r}` |
| R-e2 | `markov_order >= T - 1` [DataError] | `markov_order={k} keeps every earlier node of this {T}-node design, so it restricts nothing. Omit markov_order= to use the full history` |
| R-f1 | `outcome_by_arm=True` with a continuous treatment [CapabilityError] | `outcome_by_arm=True fits one outcome regression per treatment arm, so it needs an arm-coded treatment. A continuous dose has no arms` |
| R-f2 | an arm with no training row in a fold [DataError] | `outcome_by_arm=True found no row with {treatment} = {arm!r} and an observed outcome in training fold {k}, so that arm's outcome regression has nothing to fit. Use fewer folds, or outcome_by_arm=False` |
| R-g1 | `patience` not a positive int [ValueError] | `patience must be a positive integer; got {p!r}` |
| R-g2 | `patience` with `oat` or `derivative` [ValueError] | `patience= stops the cross-validated scoring of a candidate path, and strategy={s!r} scores no path. It applies to 'greedy', 'ordered', 'discrete', 'lasso' and 'learners'` |
| R-h1 | `treatment_adjustment` outside `adjustment` [DataError] | `treatment_adjustment names {cols} outside adjustment=. The treatment mechanism conditions on a subset of the adjustment set` |
| R-h2 | `treatment_adjustment` with `strategy="oat"` [CapabilityError] | `strategy='oat' fits the treatment mechanism on the outcome predictions, so treatment_adjustment= has no covariates to restrict. Use another strategy, or omit treatment_adjustment=` |
| R-i1 | a bound key off the grid / unknown cause / `l >= u` / outside the outcome range [ValueError] | `node_bounds names grid time {t!r}, which is not a node of this fit; its grid is {grid}` / `node_bounds names cause {c!r}; this fit declared {causes}` / `node_bounds at {t!r} needs lower < upper; got ({l!r}, {u!r})` / `node_bounds at {t!r} lies outside the outcome range [{a:g}, {b:g}]` |
| R-j1 | `hazard_pooling="pooled"` on a design whose node designs differ [CapabilityError] | `hazard_pooling='pooled' fits one regression over every node, so every node needs the same design. This design has {reason}, so its node designs differ. Use hazard_pooling='node'` (`reason` is "time-varying covariates" or "a treatment at more than one node") |
| (point) | `ratio_trim`/`node_bounds`/`hazard_pooling` on point TMLE (except R-d2) | the `_POINT_LONGITUDINAL_ONLY` message of 2.0 |

Each message gets a `pytest.raises(match=re.escape(...))` test and a row in
`scope-and-refusals.md`. RM37 rules (refusal texts) apply: name what is missing and the route.

---

## 3. Evidence

### 3.1 Default bit-identity (every part)

1. **Before any code change** (step A3), write `_x22_baseline_pins.py` in the plans folder. It fits
   a matrix of defaults: TMLE groups (arm, ATT, MSM logit, IPSI, shift, CDE, missing outcome,
   strata, clusters, continuous outcome), one-step, DRTMLE (both orders), CTMLE (greedy, ordered,
   discrete, lasso, learners, derivative, oat), LTMLE (static, dynamic, F1 policy, X12 MTP, X19
   tilt, survival, competing risks, X14 hazard, MSM, cross-fitted), SDR. It stores `float.hex` of
   estimates, ICs, epsilons, traces and CV risks to `_x22_baseline.json`. After every commit group
   the same script must match bit for bit (local only; brief CI trap).
2. Committed test `tests/unit/test_option_defaults.py`: a compact subset of that matrix at
   `rtol=1e-12` (CI-safe), plus for each option `fit(option=default) == fit()` exactly.
3. `python -m tests.canonical.replay_committed replay --studies <every touched study>` at
   `--rtol 0` against `origin/main` on this machine and at `--rtol 1.7e-15` against the committed
   rows. Record the list and output in the progress file and PR body.
4. Structural: reviewers check that each default branch is the unmodified old code.

### 3.2 Per-option exact tests, witnesses, mutation controls

| part | exact test | nonzero witness (option binds) | mutation control (must fail) |
| --- | --- | --- | --- |
| (a) | on a fixed two-column `(Y, Q0, H)` where the fixed-step walk (`step_search=False`) oscillates, the reported iterate equals a replay of `k*` steps and `best_iterate == k*` | `k* != last`, and the two estimates differ by > 1e-6 | report `k* + 1`; rank by the relative statistic instead of `||S*span||_2`; include iterate 0 |
| (a) one-step | best equals last, bit for bit | n/a (pinned identity) | n/a |
| (b) | thresholds by hand on a clustered continuous-outcome fixture (`n_u`, `span`, `sd_j`); the one-step stop index under `sample_size` equals the first index with `max_j |S_j| span <= 1/n_u` | the `sample_size` one-step estimate differs from the `relative` one by > 1e-6 | `n_u` = rows on the clustered fixture; drop `span`; `min(log n,10)` replaced by `log n` at `n_u > 22,026` (witness fixture with `n_u = 30,000`) |
| (c) | per-step `t*` equals a NumPy/SciPy reference written from `fit_submodel`; fixed step gives `t* = delta` exactly | first bounded step `< ||Newton eps||`, and an unconverged fit at `max_iter` moves the estimate | un-normalised direction `H s`; `bounds=(-delta, delta)`; Newton direction instead of the collapse |
| (d) | `trim` vs `lmtp:::trim` on a fixed matrix with zeros and ties (exact to 1e-15); per-node ratio with censoring by hand; clever covariate `min(...)` by hand; status and summary text pinned | trimmed share > 0, estimate differs, status flips to `trimmed_ratio_plugin`; a fit with share 0 keeps `influence_curve` | trim the cumulative ratio; drop zeros from the quantile; trim per fold before recombination; drop censoring from `r_t` |
| (e) | column sets vs a committed `LmtpVars$history` fixture for tau = 4, k in {0, 1, 2}, `"A"` and `"L"`; rule frames still full history | exact law of Markov order 1 with saturated learners: `k=1` returns the truth exactly; `k=0` differs from the truth by a nonzero amount | window off by one (`l = t - k`); outcome window without its `A` blocks |
| (f) | per-arm predictions equal hand-fit `LogisticRegression` per arm (1e-12); `"observed"` reads its own arm | law with an `A x W` interaction: per-arm GLM equals the truth's form, pooled main-terms GLM differs by > 1e-3 | swap the arms' models; fit mask without `A == a` |
| (g) | on a stub path with a declared risk sequence, the stop index and `stopped_at` equal the `ctmle` loop transcribed | law where the global minimum lies beyond the stop, so `selected` differs from `patience=None` | `>=` for `>`; no reset on ties; count from 0 vs 1 |
| (h) | a spy learner sees exactly the `Wg` columns; identification text pinned; C-TMLE pool equals `Wg`; X18 (j) reads the subset | exact law with `A` depending on `W1` only and `Y` on `W1, W2`: saturated `Wg={W1}` returns the truth and the true `g(A|W1)` | fit `g` on the full adjustment set |
| (i) | `Q*` in `[l_t, u_t]` on every row; the score solves `P_n H (Y - Q*) = 0` on the original scale; exact law with bounds holding the truth returns the truth | on the fixture the unbounded fit leaves `[l_t, u_t]` at some row and the two estimates differ | invert the `(u - l)` map; apply node t's bounds at node t - 1 |
| (j) | stacked rows equal the at-risk rows of every node with the grid-time column; no unit spans two folds; predictions equal a hand-fit pooled `LogisticRegression` | pooled and per-node estimates differ on a law with a time trend | drop the time column; keep rows after event or censoring |

Nonzero-witness rule (CLAUDE.md): every witness asserts its difference above a named absolute
floor, not `atol=0` (brief "near-zero" trap).

### 3.3 Comparator fixtures (deterministic, committed)

Location `tests/canonical/option_fixtures/` (name without a row ID), one R script per comparator,
run in the existing pinned images, writing LF JSON. The README records the image digests and the
command. Python tests read the JSON. No new image.

| fixture | comparator call | `cleverly` side | tolerance |
| --- | --- | --- | --- |
| `tmle3_updater.json` | `tmle_TSM_all()` on a fixed n = 300 binary dataset, `Lrnr_glm`, `cvtmle=FALSE`, four updaters: `sample_size`; `scaled_var`; `constrain_step=TRUE, one_dimensional=TRUE, delta_epsilon=0.01, maxit=200` with `optim_delta_epsilon` TRUE and FALSE; each with `use_best` TRUE and FALSE. The runner exports `Y`, the bounded initial `Q0`, `H` per arm, per-step epsilons and EDs, and final estimates, and asserts that `bound(.,0.005)` never binds | `solve_fluctuation` called on the exported arrays with `alpha` set so the shrink is the identity (A1 checks `shrink_probabilities`; else the runner applies the same shrink) | step counts equal; epsilons and estimates 1e-6; `scaled_var` against the NumPy rule reference exactly and against `tmle3` within the two thresholds |
| `lmtp_trim.json` | `lmtp:::trim` on a fixed matrix; `lmtp_tmle(..., k = Inf, control = lmtp_control(.trim = 0.9))` with the analytic-ratio adapter, which applies `lmtp:::trim` to the supplied matrix as `density_ratios.R:21` does | `LTMLE(..., ratio_trim=0.9)` with the same mechanism supplied, `g_bounds` at the most permissive pair | trim 1e-15; estimate and plug-in SE at a tolerance A4 probes and declares before the commit |
| `lmtp_history.json` | `lmtp:::LmtpVars$new(...)$history(var, t)` for tau = 4, k in {0, 1, 2, Inf} | the two design methods of 2.8 | exact |
| `drtmle_stratify.json` | `drtmle(..., glm_Q = "W1 + W2", stratify = TRUE, guard = NULL, cvFolds = 1)` on a fixed n = 400 dataset, plus `stratify = FALSE` | `DRTMLE(guard=(), outcome_by_arm=True)` with unpenalized GLMs, in sample | initial `Qn` 1e-8; TMLE estimate 1e-6 |
| `ctmle_patience.json` | `ctmleDiscrete(preOrder=TRUE, order=, patience=2, folds=)` and `patience=FALSE` | `CTMLE(strategy="ordered", ordering=, patience=2)` with X16's selection-split hand-off | `best_k` equal; CV-score prefix at the X16 fixture tolerance |
| `ctmle_wg.json` | `ctmleDiscrete(W=W, Wg=W[, c(1,3)], preOrder=TRUE, order=)` | `treatment_adjustment=["W1","W3"]` | as X16's ordered fixture |
| `survtmle_pooled.json` | `survtmle(method="mean", glm.ftime="trt + W1 + W2", glm.ctime="trt + W1 + W2 + t", glm.trt=..., t0=5)` on a fixed n = 500 dataset | `hazard_pooling="pooled"` (censoring) with unpenalized GLMs | 1e-5 (BFGS/IRLS) |

### 3.4 Registered study: `survival-node-bounds` (parts (i), (j))

Only (i) changes numbers in a way that a repeated-sampling study must measure while it keeps
inference. (d) is non-inferential and is covered by fixtures, as the shipped longitudinal
truncation grid is (`evidence.md:349-361` precedent). (j) is measured inside this study's pairing
cells, because survtmle's censoring is pooled.

| item | declaration |
| --- | --- |
| law | point-treatment survival, binary `A`, finite-support `W = (W1, W2)` binary, K = 5 integer nodes. Event hazard `expit(-4.5 + 0.5 A + 0.6 W1 - 0.4 W2 + 0.1 t)`, censoring hazard `expit(-4.0 + 0.2 A + 0.3 W1 + 0.15 t)`, `g = expit(0.3 + 0.5 W1 - 0.4 W2)`. Truth `F(t | a)` and every iterated mean `m_t(a, W)` exact by summation (`truth_varies_by_replicate=False`). The pre-run design test prints the cumulative incidence at t = 5 (target 4 to 8 per cent) and the max of the true `m_t` |
| bounds | valid: `l_t = 0`, `u_t = 1.5 * max true m_t` per node, rounded up to two significant digits and stated; invalid control: `u_t = 0.5 * min_{a,W} true m_t` at t = 5 only, which excludes the truth |
| cells | **P1** pairing, iterated mean: `survtmle(method="mean", bounds=valid, glm, glm.ctime with t)` vs `LTMLE(node_bounds=valid, hazard_pooling="pooled")` with a study-local quasi-binomial IRLS regressor (`tests/studies/.../quasi_binomial.py`, listed in `modules`) as `pseudo_learner`, logistic GLM mechanisms, in sample. **P2** pairing, hazard: `survtmle(method="hazard", bounds=valid, glm.ftime with t)` vs X14 `survival_model="hazard", hazard_pooling="pooled", node_bounds=valid`. **C1/C2** coverage of the bounded mean and hazard fits for `F(3|a)`, `F(5|a)`, `RD(5)`. **C3** unbounded mean fit on the same draws (descriptive comparator for RMSE; Benkeser 2018 Section 5 claim, reported, not gated). **X1** invalid-bounds control: coverage of `F(5|1)` must fall below the floor (the instrument fails). **W1** binding witness: share of node-5 predictions at `u_t` > 0 in at least half the replicates |
| sizing | n from {500, 1000, 2000}: the smallest at which a probe (R = 200, n <= 8k, < 4 GB, brief memory trap) gives bounded coverage >= 0.94 on every C-estimand. R = 2,000 replicates: SE of coverage 0.0049; 99% Wilson lower bound vs floor 0.925 fails at true 0.95 with probability about 0.005 per estimand. Power of X1: the design test computes the exact-law bias of the invalid fit in SE units from the declared contrast, efficiency SD and n, and requires power >= 0.99 to fall below 0.925 (F1 lesson). P1/P2 use the framework's paired similarity and non-inferiority verdicts with margins declared from the smoke's measured convention gap (D10), before the declaration commit |
| failure rule | a dropped or failed replicate fails the run (no replacement). A survtmle replicate that errors fails the run. Convergence: a cleverly or survtmle replicate whose score test fails its rule is recorded; more than 1 per cent fails the run |
| policy | `publication_policy="reporting"`, declared in the declaration commit with the red-cell route: a red C-cell goes to the red-cell ledger, and a new owner row enters the roadmap only for a red cell (F10 rule); a red P-cell routes to a declared-difference note (D10). Never re-run with a new budget or margin |
| budget | measured on the smoke (20 replicates per cell); declared in the progress file; report before the run if the full run exceeds 1.5 times the declared core-hours. Expected under 6 CPU-hours (survtmle mean about 0.5 s, hazard about 3 s per fit at n = 1000) |
| provenance | runner R script hash and the survtmle image digest gated; Python modules listed |

---

## 4. Ordered checklist

### A. Start

- [ ] A1 Wait for X32 to merge. `git merge origin/main` into `agent/beta-x22`. Confirm X12, X13,
      X15, X17, X29, X16, X30, X4, X14, X19, X32 are on main. Re-read every site in section 0 and
      2 (no line number here is binding). Check `shrink_probabilities` at `alpha=1`.
- [ ] A2 Worktree venv (`.venv/Scripts/python.exe`); assert `cleverly.__file__` is in the worktree.
      Run the fast suite once as the baseline.
- [ ] A3 Write and run `_x22_baseline_pins.py` (3.1.1) on the merged baseline. Record which
      registered studies each option's code path touches (the replay list).
- [ ] A4 Generate the R fixtures (3.3) from the pinned images; probe the `lmtp_trim` end-to-end
      tolerance and the survtmle pooled tolerance; record them before writing tests.
- [ ] A5 Reserve IDs in TRACKER: **F30** (inference after quantile ratio trimming) and, if the
      orchestrator accepts the split (Q1), **X33**.

### B. Commit groups (PR "X22": point-treatment targeting and fitting options)

- [ ] B1 `Targeting`/`ModelSpec`/`CTMLE`/`PointTreatment` fields, validation, SHORTCUTS,
      `estimator_kwargs`, `TargetingSpec`, refusals R-a1, R-b1, R-c1..c4, R-abc1, R-f1, R-g1, R-g2,
      R-h1, R-h2, and the point list of 2.0. Pins unchanged.
- [ ] B2 (b) stopping rules in `solve_fluctuation`, `solve_one_step`, LTMLE per-node solves, the
      X14 walk; tests of 3.2 (b).
- [ ] B3 (c) step bound; tmle3 updater fixture tests.
- [ ] B4 (a) best iterate; tests; serialization round-trip of `best_iterate`.
- [ ] B5 (f) per-arm outcome fit; drtmle fixture test.
- [ ] B6 (h) treatment adjustment: design, `CausalData`, nuisance, C-TMLE pool, X18 (j),
      identification text; ctmle Wg fixture test.
- [ ] B7 (g) patience: lazy paths, counter, `CTMLESelection` fields; ctmle patience fixture test.
- [ ] B8 Pins (3.1) and replay (3.1.3) green after each of B2..B7.

### C. Commit groups (PR "X33" if split, else the same PR): longitudinal options

- [ ] C1 (e) Markov order: design field, `LongitudinalData` nuisance designs, identification text,
      functional history, refusals R-e1, R-e2; lmtp history fixture test; exact-law witness.
- [ ] C2 (d) ratio trim: per-node ratio with censoring, pooled quantile, clever covariate, records,
      `trimmed_ratio_plugin` record and precedence, status registry test, refusals R-d1, R-d2;
      lmtp trim fixture tests.
- [ ] C3 (j) pooled hazards for censoring and X14 hazards; refusal R-j1; survtmle pooled fixture.
- [ ] C4 (i) node bounds for iterated means and X14 hazards; refusals R-i1; exact tests;
      natural-extension verdict row for the non-survival use.
- [ ] C5 Study `survival-node-bounds`: design test (exact truths, power of X1, cell list) ->
      smoke (`_x22_smoke.py`, 20 replicates) -> margins and budget declared -> declaration commit
      with the policy -> push `agent/beta-x22` (or `-x33`) -> run once, last, nothing in parallel
      -> post-run claims, red-cell ledger, fast suite.
- [ ] C6 Pins and replay green.

### D. Docs (each PR its own part)

- `docs/technical-reference/point-treatment-tmle.md` "Estimator options" table: rows for
  `iterate`, `stopping`, `step_bound`/`step_search`, `outcome_by_arm`, `treatment_adjustment`, with
  "is it a different estimator?" and the 0.9489 coverage statement for `scaled_var`.
- `collaborative-tmle.md`: `patience`, `treatment_adjustment` as `Wg`, the tie convention.
- `longitudinal-tmle.md` "Finite-sample choices" and "Variations": `ratio_trim` (with the per-node
  and zeros-included rule and the status), `markov_order` (the window table), `node_bounds`,
  `hazard_pooling`.
- `inference.md` status table: `trimmed_ratio_plugin`; `scope-and-refusals.md`: every 2.11 row.
- `architecture-invariants.md`: (1) option defaults keep the old branch, (2) intervention frames
  keep the full history under `markov_order`, (3) `ratio_trim` trims per-node ratios before the
  product, `g_bounds` caps the product.
- `evidence.md` and `technical-reference/index.md`: option evidence rows (fixtures and tests);
  method-evidence page and validation-grid row for `survival-node-bounds`.
- `natural-extension-verdicts.md`: the node-bounds row (C4).
- API docstrings (numpydoc `name : type`, frozen-dataclass fields under Parameters), Examples only
  where the task spine requires them, run in the fast tier with explicit learners.
- `python -m tests.prose`, judge every finding, `--update`, `accepted:` reasons; `nox -s docs`.

### E. Checks

ruff format and check over the tree, mypy, `pytest -q -n auto --dist loadgroup` (not beside a
study run), prose, `nox -s docs`.

### F. Roadmap edits

- Delete the X22 grid row (1.16) and section; if split, X22 PR rewrites X22 to (a)-(c), (f)-(h)
  and adds X33 (1.16b) with (d), (e), (i), (j) plus the two text corrections of section 0; the X33
  PR then deletes X33.
- Correct part (b) ("the shipped relative-score rule") and part (d) ("the per-node ratio, pooled
  quantile") wherever X22 or X33 text survives.
- Add **F30** to future investigations: "inference after quantile ratio trimming"; boundary
  `trimmed_ratio_plugin`; missing result: an interval for a TMLE whose ratios are trimmed at a
  fixed quantile (or a trimming level that tends to 1 with stated rates).
- Grep `X22`, `#x22-` (and `X33`) in `docs/`, `src/`, `tests/`; fix each hit (X4, X12, X13, X14,
  X16, X19 sentences that point at X22 parts). Code comments carry no row IDs.

### G. Handoff

Merge `origin/main`, confirm MERGEABLE, PR body with the replay list, fixture tolerances, study
policy, and the declared differences D4, D7, D10.

---

## 5. Risks, open questions and proposed decisions

| id | question or risk | proposed decision |
| --- | --- | --- |
| Q1 | one PR or two | **Split.** PR X22: (a), (b), (c), (f), (g), (h): point solver, nuisance and C-TMLE code; fixtures only; no study. PR X33: (d), (e), (i), (j): the longitudinal engine; one registered study. The two touch disjoint modules and disjoint evidence, each is the size of an earlier row, and the study run then blocks only X33. Commit grouping is the same if the orchestrator keeps one PR |
| Q2 | is a trimmed fit inferential? | No: `trimmed_ratio_plugin`, plug-in SE kept as a diagnostic (equals `lmtp`'s SE), F30 reopens. The alternative (report lmtp-style intervals) has no source and breaks the "no convenient approximation" rule |
| Q3 | roadmap text errors in (b) and (d) | corrected in the roadmap edit (section 0) |
| Q4 | `scaled_var` threshold from the score column, not the full IC (D4) | accept and declare; the `tmle3` fixture pins it against a reference of the declared rule |
| Q5 | step bound as `tmle3`'s one-dimensional gradient step, not a damped Newton step | `tmle3`'s rule, for exact parity. A damped Newton variant has no comparator |
| Q6 | "best" norm | `tmle3`'s raw Euclidean norm on the reported scale, for parity; the docs say it can rank differently from the relative statistic |
| Q7 | Markov outcome window includes treatment blocks, so `k = T - 1` is not the shipped design | refuse `k >= T - 1` (R-e2) |
| Q8 | pooled hazards scope and time feature | point-treatment survival designs only; one numeric grid-time column. A user who wants indicators passes a learner pipeline. Revisit if a reviewer asks for `factor(t)` parity |
| Q9 | node-bounds initial fit | the survtmle construction (regression learner on `Ytilde`, clip, map). Non-survival iterated means included through a verdict row; the study covers survival only and the evidence row says so |
| Q10 | `treatment_adjustment` on the design, `markov_order` on the design, trim/bounds/pooling on the method | restrictions on the law go on the design so the identification summary reads them; estimator choices go on the method |
| Q11 | `patience` scope | every CV-path strategy (limiting refusals); comparator parity only for ordered |
| Q12 | (a)-(c) on DRTMLE, CTMLE, LTMLE | allowed (limiting refusals); outer alternation exits unchanged and documented |
| D7 | `ctmle` takes the last tied minimum, `cleverly` the first | keep the shipped convention; state it |
| D10 | study pairing convention gaps (BFGS vs IRLS initial fit; survtmle `t0` handling) | measured on the smoke; margins declared before the run |
| R1 | merge drift from eleven rows landing first | A1 re-reads every site; the pins of A3 are taken after the merge |
| R2 | rare-event coverage red at the chosen n | n chosen by the probe rule; policy `reporting` declared up front; never re-run with a new budget |
| R3 | `ratio_trim` and `g_bounds` together | the clever covariate is the minimum of the two caps (2.9.3); exact test pins it |
| R4 | the lazy C-TMLE path must equal the eager path at every scored position | a test compares the two paths position by position with `patience` larger than the path |
| R5 | fixtures generated on Windows, CI on Linux | fixtures are R outputs read with tolerances >= 1e-12; bit-exact checks stay local (brief CI trap) |
| R6 | memory while the study runs | probes n <= 8k and < 4 GB (brief) |

## Orchestrator decisions (2026-10-07)
- Q1: accept the split. X22 takes (a)-(c) and (f)-(h) with no study. New beta row X33 takes (d), (e), (i), (j) and the `survival-node-bounds` study. Reserve X33 and F30 (inference after ratio trimming).
- Q2: trimmed fits are non-inferential (`trimmed_ratio_plugin`), with the plug-in SE kept as a diagnostic. Accepted.
- Q12: options (a)-(c) are available on DRTMLE, CTMLE and LTMLE (limit refusals). Accepted.
