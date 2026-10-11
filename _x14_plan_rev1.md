# X14 plan: hazard-based and monotone survival curves

**Revision 1 (2026-10-06).** Planner: opus. Worktree (read-only for the planner):
`C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x14`, branch `agent/beta-x14`, at `origin/main`
d7727727. X13 (point-treatment survival, held design, `TimeToEvent`) is under implementation on
`agent/beta-x13` (stacked on X12; commits 1e05ac49..95015153 read for this plan). In flight before
X14, in order: X12, X13, X15, X17, X29, X16, X30, X4. **Implementation starts after X4 merges**, with a
merge of `origin/main`. Line numbers below are at d7727727 or at the X13 branch head and will move;
search by symbol. Items marked **[A2]** are facts the implementer confirms before writing code.

Row: roadmap X14 (`docs/roadmap.md` lines 447-468 at d7727727), priority 1.14, readiness "published
support; pending source read", dependency X13. This plan completes the source read.

## 0. Sources read first-hand

All copies sit in `C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x14_src/` unless noted.

| source | copy | what was read (locators) |
| --- | --- | --- |
| Moore and van der Laan (2009), *J Biopharm Stat* 19(6):1099-1131, doi 10.1080/10543400903243017 | PMC2895464 author manuscript, `moore2009_eutils.xml`, `moore2009_math.txt` (MathML flattened) | Section 2 (visits $1..K$, $\tilde T=\min(T,C)$, $\Delta$, baseline $A$, $W$; CAR). Section 4: log-likelihood (9); the hazard fluctuation (10) $\operatorname{logit}\lambda(\epsilon)=m+\epsilon h$, intercept 0, iterate until $\hat\epsilon\approx0$. Section 4.1: clever covariates (11)-(12) $h_{1t_k}(t,A,W)=-\frac{I(A=1)}{g(1)\bar G(t_-\mid A,W)}\frac{S(t_k\mid A,W)}{S(t\mid A,W)}I(t\le t_k)$; (13) the two arms targeted jointly with $\epsilon=(\epsilon_1,\epsilon_2)$. Section 4.1.1: EIF (15)-(16) $\sum_{t\le t_k}h(t)[I(\tilde T=t,\Delta=1)-I(\tilde T\ge t)\lambda(t\mid A,W)]+S(t_k\mid a,W)-\psi$. Section 4.1.2 double robustness. Section 4.1.3 inference (IC variance is conservative when $G$ is estimated). Section 4.2 (direct TMLE of a time-averaged parameter) is not adopted |
| Benkeser, Carone and Gilbert (2018), *Stat Med* 37(2):280-293 | `../_x13_benkeser2018.txt` (X13 copy) | Appendix "A bounded TMLE based on cause-specific hazards": cause-specific hazards; the CIF identified as $E\sum_k\lambda_j(k)S(k-1)$; the hazard targeting "is iterative"; details in the Web Supplement, **not read** |
| R `survtmle` 1.1.1 (CRAN archive, sha256 `d2867992...ce23d0`) | `../_x13_survtmle/survtmle/R/` | `tmle_hazard.R` (one `t0` per call; loop `while any(abs(meanIC) > tol) & ct <= maxIter`, default `tol = 1/n`, `maxIter = 100`; `var = t(IC) %*% IC / n^2`). `hazards_estimate.R` (sequential pseudo-hazards: $\lambda_j=\rho_j(1-\sum_{i<j}\lambda_i)$, $\rho_j$ fitted on rows with no event of a cause $<j$). `updateVariables.R` (`S.t`, `F_j.t`, clever covariates `H<j>.jSelf` $=\frac{1\{\tilde T\ge t,A=z\}}{g_zG_{dC}}(1-\lambda_{\neg j})[I(t<t_0)(1-\frac{F_j(t_0)-F_j(t)}{S(t)})+I(t=t_0)]$ and `H<j>.jNotSelf` $=-\frac{\dots}{g_zG_{dC}}(1-\lambda_{\neg j})I(t<t_0)\frac{F_j(t_0)-F_j(t)}{S(t)}$). `hazards_fluctuate.R` (one cause at a time, logistic on the scale $1-\lambda_{\neg j}$, BFGS `reltol = 1e-7`). `hazards_influence_curve.R` (IC $=\sum_t\sum_{\tilde j}\frac{H}{1-\lambda_{\neg j}}(N_{\tilde j}-\lambda_{\tilde j})+F_j(t_0\mid W)-\bar F_j$) |
| Cai and van der Laan (2020), *Biometrics* 76(3):722-733, doi 10.1111/biom.13172 | **arXiv:1802.09479v3** (2019-06-12), `cai2020_arxiv.pdf/.txt`. The published version is not open access | Section 2: $\Psi(P)(t)=E[P(T>t\mid A=1,W)]$; identification under no unmeasured confounding, CAR, positivity. Section 2.1: EIF (2)-(3), $h_t(k,A,W)=-\frac{I(A=1)I(k\le t)}{g(1\mid W)S_{A_c}(k_-\mid A,W)}\frac{S(t\mid A,W)}{S(k\mid A,W)}$. Section 3: discrete hazards (4)-(5), pooled over $t$ with $t$ as a feature. Section 4.3: classic TMLE and Algorithm 1 (one fluctuation per $t$), with the reason it is not monotone. Section 5: the universal least favorable submodel (12); Algorithm 2 (all horizons' clever covariates in one logistic ridge step with $\lVert\epsilon\rVert\le10^{-2}$, stop at $\lVert\hat\epsilon\rVert\le10^{-3}$); inference from the empirical covariance of the stacked EIF; the simultaneous band with $q_{1-\alpha}$ of $\max_t\lvert Z(t)\rvert$, $Z\sim N(0,\rho)$ |
| Rytgaard and van der Laan (2024), *Biometrika* 111(1):129-145, doi 10.1093/biomet/asad033 | **arXiv:2107.01537v2** (2021-09-01), `rytgaard_arxiv.pdf/.txt` | Section 2 (competing risks, $J\ge1$ causes, baseline treatment, density factorization (1), $F_j$). Section 3, (3) target $F_j(t_k)$. Section 3.1 EIF with $h_{j,l,k,t}=\frac{1\{A=a\}1\{t\le t_k\}}{\pi(a\mid L)S^c(t_-)}\times[1-\frac{F_l(t_k)-F_l(t)}{S(t)}]$ for $l=j$, $[-\frac{F_j(t_k)-F_j(t)}{S(t)}]$ for $l\ne j$. Section 3.3 Definition 1 (one-dimensional universal least favorable submodel over every cause and horizon), (4)-(7): the MLE along the path solves every component score. Section 3.4: recursive small-step implementation; Remarks 1-3 (norm: Euclidean, variance-weighted, covariance-weighted). Section 4.2 Theorem 1 (a refining grid; not claimed here). Continuous time; this plan uses the discrete-time special case |
| van der Laan and Gruber (2016), *IJB* 12(1):351-378 | already the base of `src/cleverly/fluctuation/one_step.py` | the shipped universal-submodel walker (docstring of `one_step.py`) |
| Westling, van der Laan and Carone (2020), *EJS* 14(2):3032-3069, doi 10.1214/20-EJS1740 | **arXiv:1810.09022v2** (2019-09-05), `westling_arxiv.pdf/.txt` | Section 2.1 (2.1): the projection is the isotonic regression on the grid $T_n$ (PAVA when $d=1$); corrected bands project both limits. Theorem 1: (i) sup error over $T_n$ never worse; (iv) the corrected band covers whenever the original does; (v) average and maximal widths not larger. Conditions (A)-(C) and Theorem 2 (uniform asymptotic equivalence under strict monotonicity); Corollary 1 and the sentence after it (Wald bands centred at the projected estimate keep their coverage). Section 3.1 Theorem 3 (an asymptotically linear estimator satisfies (A) under (A1)-(A2)) |
| R `lmtp` 1.5.4 (f04a2b47) | `../_x12_lmtp_src/R/lmtp_survival.R` | one `lmtp_tmle`/`lmtp_sdr` fit per horizon; `isotonic_projection`: `isotone::gpava(1:K, 1 - estimate)` with unit weights, then `ife(1 - iso, eif)`, which keeps each horizon's EIF. The roxygen text: "Confidence intervals correspond to marginal confidence intervals for the survival curve, not simultaneous intervals" |
| R `tmle3` at `ed72f8a` (pinned) | `../_x13_tmle3_*.R` (X13 copies) | `tmle3_Spec_survival.R`: `k_grid <- 1:max(T_tilde)`; long rows `N`, `A_c`, `pre_failure = t <= T_tilde`; binary treatment; one treatment level per spec. `Param_survival.R`: `hm_to_sm` gives $P(T>t)$; clever covariate $-\frac{I(A=a)1\{k\le t\}}{g\,S_{A_c}(k_-)}\frac{S(t)}{S(k)}$; `pN` bounded at 0.005; `estimates` builds $D_1+D_2$ per id. `tmle3_Update_survival.R`: `fit_method = "l2"`, a `glmnet` ridge path, the largest step with $\lVert\epsilon\rVert\le$ `delta_epsilon`; `cvtmle = TRUE` default. `survival_helpers.R`: `LF_fit` bounds 0.025 on `A`, `N` and `A_c`; `A_c` is fitted on every `pre_failure` row, which includes the failure row |
| R `MOSS` 1.2.0 at GitHub `1e7793ac4f730ce41b44d7f6aeb5b44c4098902c` (2020-05-30; the last commit) | `moss.tgz` sha256 `9fd595d20d6339b26202c176cc1981e91ac882f5bc37da45abe466f4db3d84a0`, unpacked `moss/` | `R/moss.R` (`MOSS`: one-step on the density scale; `MOSS_hazard`: `fit_epsilon` with an l2 `glmnet` path clipped at `epsilon`, `iterate_onestep`, best iterate kept). `R/eic.R` (`one_t(k)`: $h=-\frac{I(A=a)}{g\,S_c[,t]}\frac{S[,k]}{S[,t]}$ for $t=1..k$; a code comment "what is G(t_ \| xxx)? I naively used survival function"; `compute_simultaneous_ci`). `R/survival_curve.R` (`hazard_to_survival`: `survival` is $P(T\ge t)$). `R/sl_fit_survival.R` (initial fits through `survtmle::estimateHazards`/`estimateCensoring`). `vignettes/moss_intro.rmd` (the recommended call `iterate_onestep(epsilon = 1e-2, method = "l2")`) |
| code | X14 worktree d7727727; X13 branch head 95015153 | `fluctuation/one_step.py` (`solve_one_step`: unit direction, `step_size = 1e-3`, halving on overshoot, `max_steps = 20_000`, `tol = 1e-10`); `estimators/targeting.py`; `methods.py` (`Targeting.algorithm`, `step_size`; `_LONGITUDINAL_POINT_ONLY` refuses both for a longitudinal fit; `estimator_kwargs(longitudinal=True)`); `longitudinal/estimator.py` (`LTMLE.__init__` and docstring, `_REFUSED`, `_index`, `_risk_names`, `rmst`, `rmtl`, `incidence_total`, `LICENSED_BOOTSTRAP_DESIGNS`, `bootstrap_design_kind`); `longitudinal/sequential.py` (`Mechanism`, `fit_mechanism`, `RegimenFit`); X13 `longitudinal/data.py` (`treatment_held`, `time_grid`, `n_decisions`, `decision_name`, `from_time_to_event`), `datasets/survival_point.py` (`_hazard`, `_dropout`, `make_point_survival`, `point_survival_truth`), `tests/discrete_law_point_survival.py`, `tests/studies/point_survival_common.py` (`efficiency_sd`), `tests/canonical/tmle3/run_tmle3.R` (explicit updater precedent: `cvtmle = FALSE`, `convergence_type = "sample_size"`); `docs/roadmap.md` (X14, X6, X22, Eligibility, DoD, red-cell owners); `docs/references.md` lines 400-467 (Zheng and van der Laan 2011 rows); `docs/technical-reference/method-evidence/ordinary-survival-curve-longitudinal-tmle.md` |
| X13 and X4 plans | `X13-plan.md` rev 2, `X13-progress.md`, `X4-plan.md` rev 2 | X13 section 2.10 (how X14 extends the held design), its study A/B/C laws and seeds (20261060-62); X4 decisions Q2 (a separate `SDR` class) and Q8 (SDR survival paired before `lmtp_survival`'s isotonic step, "X14 owns monotone curves") |

The journal page ranges and DOIs of Rytgaard and van der Laan (2024) and Westling et al. (2020) are
from memory, not from a read copy; the implementer verifies them before `references.md`.

Not read: the Benkeser et al. (2018) Web Supplement (the `survtmle` code is the operational source);
Moore and van der Laan (2009a), the companion paper their Section 4.1 cites; `concrete` (X6 owns
it). The published versions of Cai and van der Laan (2020), Rytgaard and van der Laan (2024) and
Westling et al. (2020) were not available. Every locator for these three comes from the arXiv copy
named above (decision Q9).

---

## 1. Scope, contract, definition of done

### 1.1 What ships today, and after X13

| surface | state |
| --- | --- |
| survival and competing-risk curves | the iterated-mean recursion, one backward pass per horizon (and per cause). Nothing ties the horizons together, so a reported curve can decrease, and the cause incidences can sum above one. The [survival-curve evidence page](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/method-evidence/ordinary-survival-curve-longitudinal-tmle.md) states this limit |
| X13 held design | one baseline decision held over the nodes (`treatment="A"`), `TimeToEvent`, `LongitudinalData.from_time_to_event`, grid horizons, grid RMST and RMTL. Static arms, known rules, F1 policies and X12 MTPs at node 1 |
| X4 | a separate `SDR` class; per-horizon SDR survival; no monotone projection |
| one-step targeting | `TMLE(targeting="one_step")` only. `methods.py` refuses `targeting` and `step_size` on a longitudinal fit |
| `band-finite-sample` | the `all_reported` band of `canonical-ltmle-survival` is red. That study's law has a treatment at two nodes and an `L2` covariate (section 5, Q10) |

### 1.2 The row and what this plan adds

| part | what ships | base | comparator |
| --- | --- | --- | --- |
| (a) per-horizon hazard TMLE | `LTMLE(hazard=True)`, `targeting="iterative"` (the default): for each reported horizon, the cause-specific hazards are fluctuated until every regimen's and cause's score at that horizon is solved | Moore and van der Laan (2009) Section 4.1, (10)-(16); Benkeser et al. (2018) Appendix; `survtmle` code | `survtmle` 1.1.1 `method = "hazard"`, paired (study H) |
| (b) one-step whole-curve hazard TMLE | `LTMLE(hazard=True, targeting="one_step")`: one set of hazards walks the universal least favorable submodel until the score of every regimen, cause and reported horizon is solved. The curve is monotone by construction. The shipped multiplier band covers the curve | Cai and van der Laan (2020) Section 5, Algorithm 2; Rytgaard and van der Laan (2024) Sections 3.1-3.4 for several causes | `tmle3` `tmle_survival` at `ed72f8a`, paired (study C). MOSS: feature parity only, decision Q2 |
| (c) isotonic projection (added; generous policy, lmtp parity) | `isotonic=True` on any per-horizon survival fit (`LTMLE` with `hazard=False` or with `hazard=True, targeting="iterative"`, and X4's `SDR`): each regimen's and cause's reported curve is projected onto a monotone curve by PAVA over the reported horizons. Each horizon keeps its influence curve | Westling, van der Laan and Carone (2020) Section 2.1, Theorems 1-2 and the remark after Corollary 1 | `lmtp` 1.5.4 `lmtp_survival` `isotonic_projection` (transcription test; no new run) |

The roadmap acceptance lines map as follows: exact-law witnesses for each targeting construction (3.1,
3.2); "a test that each curve is monotone on a law where per-horizon targeting is not" (3.2 W1, and
the post-run check P1); "a registered study with joint coverage over the horizons" (study C cells
`curve_*__simultaneous_band`).

### 1.3 Contract

| item | contract |
| --- | --- |
| design | a held baseline decision (X13: `treatment="A"` on the wide layout, or `TimeToEvent`) with a survival or competing-risk outcome and **no** post-baseline covariate. Parts (a) and (b) refuse every other design before any learner (2.9 H1-H3). Part (c) applies to any survival or competing-risk fit |
| regimens | for (a) and (b): a static arm, a known rule $d(W)$, or a known F1 stochastic policy $q(a\mid W)$, over a binary or categorical baseline treatment. A static arm is $q=\delta_a$; a rule is $q=\delta_{d(W)}$. X12 MTPs are refused (H7, decision Q4) |
| estimand | unchanged from X13: $\psi_{r,j}(t)=E\sum_a q_r(a\mid W)F_j(t\mid a,W)$, the risk ($J=1$) or cause-$j$ incidence by grid time $t$ under regimen $r$ with censoring removed; contrasts, log-scale ratios, the survival view, grid RMST and RMTL derive from it as shipped. No new target name |
| identification (step 1) | no unmeasured confounding of $A$ given $W$; CAR of censoring given $(A,W)$; positivity. Moore and van der Laan (2009) Section 2; Cai and van der Laan Section 2; Rytgaard and van der Laan Section 2. Cause-specific hazards identify $F_j$: Benkeser et al. Appendix; Rytgaard and van der Laan (1) |
| hazard model (step 2) | node $k$, cause $l$: $\lambda_l(k\mid a,W)=P(Y^{(l)}_k=1\mid C_k=1,\text{event-free before }k,A=a,W)$. Initial fit: the `survtmle` sequential pseudo-hazards, $\lambda_l=\rho_l(1-\sum_{i<l}\lambda_i)$, each $\rho_l$ a binary regression with `outcome_learner` on the at-risk rows of node $k$ with no event of an earlier cause (`hazards_estimate.R`). One regression per node and cause (X22 gets the pooled-over-time option, Q8). $S(k\mid a,W)=\prod_{s\le k}(1-\sum_l\lambda_l(s))$, $F_j(t)=\sum_{k\le t}S(k-1)\lambda_j(k)$ |
| EIF (step 3) | $D_{r,j,t}=\sum_{k\le t}\sum_l h^{r,j,t}_l(k,A,W)\,R_k\,(dN_l(k)-\lambda_l(k\mid A,W))+\sum_a q_r(a\mid W)F_j(t\mid a,W)-\psi_{r,j}(t)$, with $R_k=1\{C_k=1,\text{event-free before }k\}$ and $h^{r,j,t}_l(k,a,W)=\frac{q_r(a\mid W)}{g(a\mid W)G_k(a,W)}1\{k\le t\}[1\{l=j\}-\frac{F_j(t\mid a,W)-F_j(k\mid a,W)}{S(k\mid a,W)}]$, $G_k=\prod_{s\le k}c_s$ (X13's $C_k=1\{C\ge g_k\}$, so $G_k$ is Moore's $\bar G(k_-)$). Rytgaard and van der Laan Section 3.1 (single static arm); `survtmle` `updateVariables.R`; Moore (11)-(16) for $J=1$, where the bracket is $S(t)/S(k)$. The known weight $q_r/g$ is the chain rule for a known weight (Eligibility table) and the shipped F1 node-1 ratio |
| submodel (step 4) | the multinomial logistic fluctuation of $(\lambda_1,\dots,\lambda_J,\lambda_0=1-\sum\lambda_l)$: $\lambda_l(\epsilon)\propto\lambda_l\exp(\sum_m\epsilon_mh^m_l)$, $\lambda_0(\epsilon)\propto\lambda_0$. Its score in $\epsilon_m$ is $D^{(1)}_m$, the first EIF term. At $J=1$ it is Moore's (10) exactly. A different valid submodel from `survtmle`'s cause-at-a-time scaled logistic; both scores span the EIF (declared unmatched setting of study H) |
| (a) algorithm | per reported horizon $t$: targets $m=(r,j,t)$ for every regimen and cause; Newton maximization of the weighted multinomial log-likelihood over $\epsilon\in\mathbb R^{RJ}$, then recompute $h$ (Moore (13), iterated). Stop when every target's relative score $\lvert P_nD^{(1)}_m\rvert/\hat\sigma_m\le$ `tol`, or after `max_iter` outer iterations. Each horizon keeps its own targeted hazards |
| (b) algorithm | the targets are every $(r,j,t)$ over the reported horizons. A walk on the universal least favorable submodel: at each step the direction coefficient is $d_m=(P_nD^{(1)}_m/\hat\sigma^2_m)/\lVert P_nD^{(1)}\rVert_\Sigma$ (Rytgaard and van der Laan Remark 2, $\Sigma=\operatorname{diag}\hat\sigma^2$), the step is `step_size`, $h$ is rebuilt after every step, a step that raises $\lVert P_nD^{(1)}\rVert_\Sigma$ is halved (the shipped `solve_one_step` rule), the cap is the shipped 20,000 steps, and the stop is the same relative-score `tol`. The best iterate is kept (MOSS `q_best`; `tmle3` `use_best`) |
| (c) algorithm | per regimen and cause, PAVA with unit weights on the reported levels in horizon order (`lmtp` `gpava` default); contrasts and the band are rebuilt from the projected levels; every influence curve is unchanged (`lmtp` `ife(1 - iso, eif)`) |
| inference | the shipped influence-curve variance and the shipped max-t multiplier band over the reported parameters. Cai and van der Laan Section 5 "Simultaneous confidence interval" target the same $\max_t\lvert Z(t)\rvert$ quantile. With `id=`, cluster sums as shipped. Status rules (`few_cluster_plugin`, weights, `estimated_weight_plugin`) as shipped |
| cross-fitting | `n_folds > 1` (the LTMLE default is 10): out-of-fold $\hat g$, $\hat G$ and hazards, stitched; one pooled targeting (a) or walk (b) on the stitched initial fit. Base: Zheng and van der Laan (2011) Section 2 pages 2-3 and Theorems 1-2 (`docs/references.md` lines 400-420); step: the endpoint of either algorithm solves every component score (Rytgaard and van der Laan (7)), the condition Zheng and van der Laan's expansion uses. `tmle3`'s survival updater defaults to this design (`cvtmle = TRUE`). Decision Q6 |
| monotonicity | (b): for every regimen and cause, $\psi_{r,j}(t)$ is non-decreasing in $t$ and $\sum_j\psi_{r,j}(t)=1-\psi_{r,S}(t)\le1$, **exactly in floating point** (cumulative sums and products of terms in $[0,1]$, weighted means with non-negative weights, one summation order). (a): within one horizon $\sum_j\psi_{r,j}(t)\le1$; no claim across horizons (Cai and van der Laan Algorithm 1). (c): each projected curve is non-decreasing; no claim on the sum over causes. Contrasts are not monotone, and no claim is made |
| inherited conditions | (i) the identification conditions above; (ii) positivity $g(a\mid W)G_k(a,W)>\delta$ where $q_r(a\mid W)>0$, and $S(k\mid a,W)>0$ for $k<t$ (Rytgaard and van der Laan Assumption 1); `g_bounds` stays the shipped heuristic on the cumulative product, and `alpha` bounds each hazard and $\lambda_0$ into $[1-\alpha,\alpha]$; (iii) the second-order remainder, products of $(\hat g-g_0)$ or $(\hat G-G_0)$ with $(\hat\lambda-\lambda_0)$, is $o_P(n^{-1/2})$, with Donsker classes or cross-fitting (Moore Section 4.1.2 and Appendix E; Cai and van der Laan Section 4.3); (iv) the grid is fixed before the sample (X13 R2) and finite, so the band is a fixed-dimension stack; Rytgaard's refining-grid Theorem 1 is not claimed; (v) the solver condition: the reported fit's every relative score is below `tol` (a fit that stops short says so, as shipped); (vi) for (c): the true curve is strictly increasing at the reported horizons, for the pointwise intervals and the band centred at the projected levels (Westling Theorem 2 and the remark after Corollary 1, on a fixed grid where a strict gap makes a violation's probability vanish). Without it, only Theorem 1 (i), (iv) and (v) hold |

### 1.4 Definition of done

- No new target name, so `test_registry.py` estimand rows do not change. The method dispatch and the
  capability rows of `methods.py` gain `hazard`, `targeting`, `step_size` (longitudinal) and
  `isotonic`, and the capability-row sweep covers them.
- Three new `evidence.md` longitudinal rows: per-horizon hazard targeting; one-step whole-curve
  targeting; isotonic projection.
- A pre-fit test pins each refusal H1-H10 (2.9), type and message, with a learner that raises on
  `fit`.
- The witnesses and mutation controls of 3.2 exist and fail under their mutations.
- `architecture-invariants.md` gains three rules (2.11).
- Studies H, C and X (3.5) are published, and every red cell is routed by the pre-declared policy.
- The docs, the prose ledger, the roadmap and the references are updated. Ruff, mypy, the fast suite,
  `python -m tests.prose` and `nox -s docs` pass locally, and CI is green.

### 1.5 Parity table

| feature | `survtmle` 1.1.1 | MOSS 1.2.0 | `tmle3` `tmle_survival` | `lmtp` 1.5.4 `lmtp_survival` | `cleverly` after X14 |
| --- | --- | --- | --- | --- | --- |
| per-horizon hazard TMLE | `method = "hazard"`, one `t0` per call | no | no | no | `hazard=True` |
| one-step whole-curve hazard TMLE | no | `MOSS_hazard` (l2 path) | yes (l2 path) | no | `hazard=True, targeting="one_step"` |
| monotone curve | no | yes | yes | isotonic projection | one-step: by construction; `isotonic=True` on any per-horizon fit |
| competing risks | yes | no | no | `compete=` | yes, (a), (b) and (c) |
| simultaneous band | no | `compute_simultaneous_ci` | no | no (stated) | yes (shipped multiplier band) |
| more than two arms | refused | no | binary only | yes | yes |
| known rule, stochastic policy | no | no | no | `shift`, `shifted` | rules and F1 policies on (a), (b); MTPs only with `hazard=False` (Q4) |
| time-varying treatment or `L_t` | no | no | no | yes | `hazard=False` (+ `isotonic=True`); (a), (b) refuse (H1, H2) |
| cross-fitting | no | no | `cvtmle` | yes | pooled (Q6) |
| weights, clusters | no | no | no | yes | yes |
| pooled-over-time hazard regression | yes | yes | yes | n/a | per node here; X22 new part (Q8) |
| `bounds=` | yes | no | no | no | X22 (already holds the `survtmle` `bounds=` part from X13 D4) |
| IPCW, estimating-equation estimators | no | `ipcw`, `ee` | no | no | not offered (not TMLE) |
| direct ATE-curve targeting | n/a | `MOSS_hazard_ate` | no | n/a | arm curves targeted jointly, so every contrast's equation is solved too |

---

## 2. Design

### 2.1 API

```python
from cleverly import CausalStudy, RegimeContrast, TimeToEvent
from cleverly.longitudinal import LTMLE

# (b) one-step whole curve, monotone, with a band
LTMLE({"treated": 1, "control": 0}, hazard=True, targeting="one_step", n_folds=1,
      outcome_learner=..., treatment_learner=..., censoring_learner=...).fit(data)
# (a) per-horizon hazard targeting (survtmle method="hazard")
LTMLE(regimens, hazard=True)
# (c) monotone projection of the iterated-mean curve (any design, lmtp_survival)
LTMLE(regimens, isotonic=True)
# study path: the flat shortcuts route to Targeting
CausalStudy(frame, design=TimeToEvent(...)).identify(RegimeContrast(...)).estimate(
    hazard=True, targeting="one_step", ...)
```

| keyword | where | values | default |
| --- | --- | --- | --- |
| `hazard` | `LTMLE`, `Targeting` | bool | `False` (shipped iterated means) |
| `targeting` | `LTMLE`; `Targeting.algorithm` | `"iterative"`, `"one_step"` | `"iterative"` |
| `step_size` | `LTMLE`; `Targeting.step_size` | positive float | `1e-3` (the shipped `solve_one_step` default) |
| `isotonic` | `LTMLE`, `SDR` (X4), `Targeting` | bool | `False` |

`max_iter` and `tol` keep their names. On (a) `max_iter` counts outer iterations per horizon. On (b)
the walk uses the shipped cap of 20,000 steps. `LongitudinalConfig` records `hazard`, `targeting`,
`step_size` and `isotonic`, and `describe()` prints one line each. Decision Q1 records the naming.
`methods.py`: `targeting` and `step_size` leave `_LONGITUDINAL_POINT_ONLY`. `Targeting` gains
`hazard` and `isotonic`, and a point-treatment functional refuses both (H10).

### 2.2 New module `src/cleverly/longitudinal/hazard.py`

| function or class | role |
| --- | --- |
| `fit_hazards(data, folds, learner, ...)` | per node $k$ and cause $l$: the sequential pseudo-hazard regressions on the at-risk rows; out-of-fold predictions when `n_folds > 1`; predictions at **every** arm level $a$ for every unit (the plug-in needs $\lambda(k\mid a,W)$ off the observed arm) |
| `censoring_at_levels(...)` | $c_k(a,W)$ for every level and unit, from the shipped censoring fits of `fit_mechanism` **[A2: whether `Mechanism` keeps fitted learners or only follower predictions; if only the latter, `hazard.py` fits the censoring regressions itself with `censoring_learner`, on the same rows and folds]**. The X13 no-censoring-node rule (factor 1) carries over |
| `HazardState` | logits of $(\lambda_1..\lambda_J)$ over (unit, node, level); `survival()`, `incidence()`, `plug_in(q)` |
| `clever_covariates(state, targets, g, G, q, bounds)` | $h^m_l(k,a,W)$ for every target $m$; the cumulative $gG$ bounded by `g_bounds` as shipped |
| `scores(state, ...)`, `influence(state, ...)` | $P_nD^{(1)}_m$ (weighted), the per-row EIF (weights as shipped, cluster sums later) |
| `solve_per_horizon(...)` | part (a) |
| `walk_curve(...)` | part (b); the shipped `solve_one_step` pattern with $h$ rebuilt every step; returns a trace, the steps taken, the best-iterate index and a failure class (`_classify_one_step` vocabulary) |
| `HazardFit` | the fit record: method, targets, the score trace, `converged`, steps or iterations, the initial and final scores, the failure class, the initial plug-in levels (for the targeting witness and `summary()`) |

`isotonic.py` (or a function in `estimator.py`): `project_curves(levels, horizons)` with PAVA. It
uses `scipy.optimize.isotonic_regression` if the pinned SciPy has it, else
`sklearn.isotonic.isotonic_regression` **[A2]**. A test checks it against a hand PAVA.

### 2.3 Integration into `LTMLE.fit`

| site | change |
| --- | --- |
| `__init__`, `_validate_settings` | the four keywords; H4-H6, H8 that need no data |
| `fit` after `_build` | H1-H3, H7 on the data and regimens, before any learner |
| `_run_recursion` | `hazard=True`: `fit_mechanism` (node-1 treatment and censoring, as shipped) then `hazard.py`; no backward recursion |
| `_estimates` | levels and ICs from `hazard.py` with the shipped names (`risk_regimen`, `cif_regimen`, contrasts); `isotonic=True` projects the levels before contrasts and the band are formed |
| `LongitudinalResult` | `fits` stays keyed by `(regimen, cause, horizon)`. On a hazard fit each key maps to the `HazardFit` that produced it (one shared record on (b), one per horizon on (a)). **[A2]** List every reader of `RegimenFit`, `.steps`, `fits[...]` (summary, diagnostics, assessment battery, nuisance report, replay, bootstrap, serialization) in the progress file, and route each one |
| `_longitudinal_nuisances` | hazard rows per node and cause, censoring rows, the node-1 treatment row; X13's omission reasons where they apply |
| `summary()` | "targeting: hazard, one step over N parameters, S steps, converged" or "hazard, per horizon"; "isotonic projection moved k level(s)" |
| replay (`longitudinal_truncation_curve`) | supported: the recipe stores the initial hazards, $g$ and $G$ arrays, and a replay re-runs the targeting at each bound with no learner. A replay at the fitted bound is bit-identical to the fit (test) |
| `bootstrap_design_kind` | unchanged: a held design returns `None`, so the bootstrap prints as a diagnostic |
| `_inference_status`, the inference-status registry | **[A2]** read how RM36 links a design kind to its registered study; add the hazard kinds (`survival/hazard_*`, `survival/one_step_*`, in sample and cross-fitted) and the isotonic flag, each licensed by study H, C or X |
| `study.py`, `methods.py` | `estimator_kwargs(longitudinal=True)` passes the four fields; capability rows; the X4 `SDRMethod` passes `isotonic` |

### 2.4 Part (a): per-horizon hazard targeting

For each reported horizon $t$ (ascending), start from the initial hazards and set the targets to
$\{(r,j,t)\}$ over every regimen and cause. Repeat:

1. Build $h^m_l$ from the current hazards.
2. Fit $\epsilon\in\mathbb R^{RJ}$ by Newton on the weighted multinomial log-likelihood over the
   at-risk rows $R_k=1$, offset the current logits. Disjoint arm support makes the static-arm blocks
   separable, and a policy couples them; the joint solve covers both.
3. Update the hazards at every level and unit with $\epsilon^\top h(k,a,W)$.
4. Stop when every relative score is at most `tol`, or after `max_iter` outer iterations. Record
   non-convergence as shipped (`converged=False`, a `ConvergenceWarning`).

Report $\psi_{r,j}(t)$ from that horizon's hazards. The next horizon starts again from the initial
hazards (`survtmle` refits from the initial fit for each `t0`).

### 2.5 Part (b): one-step whole-curve walk

Targets: every $(r,j,t)$ over the reported horizons. With `horizons=None`, that is every grid time.
With a subset, only those (as `tmle3`'s `target_times`); the curve is monotone over them all the
same, because one set of hazards produces every level.

Each step: compute $P_nD^{(1)}$ and $\hat\sigma_m$ (the empirical SD of $D_m$ at the current fit,
floored at a named constant for a target with zero variance, such as a horizon with no risk); form
$d$; propose the logits plus `step_size` times $d^\top h$; accept the step if $\lVert
P_nD^{(1)}\rVert_\Sigma$ does not rise, else halve the step (stop at $10^{-14}$, the shipped rule);
keep the best iterate; stop at the relative-score `tol`. The log-likelihood along accepted steps is
non-decreasing (Rytgaard (4)); a test checks the trace.

### 2.6 Part (c): isotonic projection

For each regimen and cause, take the reported levels in horizon order and replace them by their PAVA
fit with unit weights. A survival view reads $1-\text{projected risk}$. Contrasts at a horizon are
differences or ratios of the projected levels; each IC is unchanged, so contrasts take the shipped
IC arithmetic. The band uses the shipped critical value, centred at the projected values. The fit
records, per regimen and cause, which horizons moved and by how much. On a one-step fit the
projection is the identity, and a test checks that it is bit-identical. On a fit with one reported
horizon it is the identity.

### 2.7 Competing risks

Cause order is the declared order of `causes=` (the `survtmle` order is sorted codes; study H uses
codes 1 and 2 in that order). The initial sequential decomposition depends on the order, as in
`survtmle`. The targeted fit solves the same equations in any order. `incidence_total()` on a hazard
fit equals $1-$ the all-cause survival exactly, and its docstring says so.

### 2.8 Weights, clusters, cross-fitting, policies

| surface | (a), (b) | (c) | evidence |
| --- | --- | --- | --- |
| `weights=` | weighted hazard and censoring regressions, weighted fluctuation log-likelihood, weighted plug-in mean, as shipped (the tilted law) | the projection reads the weighted levels | exact weighted law (3.1); study C weighted cells, both methods |
| `id=` | cluster-summed ICs and the shipped statuses | unchanged | study C clustered cells, both methods (25 clusters of 80, the X13 design) |
| `n_folds > 1` | 2.3 and Q6 | unchanged | study X |
| F1 policy, known rule, three arms | the $q$ matrix of 1.3 | unchanged | exact policy law (3.1); study C three-arm cell |
| `msm=` | refused (H5) | refused (H5) | pre-fit test |
| bootstrap | diagnostic print (held design) | diagnostic print | none |

### 2.9 Refusals (pre-fit; the messages are starting text for the STE review)

| id | trigger | type | message |
| --- | --- | --- | --- |
| H1 | `hazard=True` on a design with a treatment at more than one node | `ValueError` | `"hazard=True fits the event hazard given one baseline treatment and the baseline covariates (Moore and van der Laan 2009; Cai and van der Laan 2020). This design declares a treatment at {k} nodes, and a hazard given the baseline history does not identify its curve. Use hazard=False, the iterated-mean recursion, which supports a treatment at every node; isotonic=True makes its curve monotone. If one baseline treatment is held over every node, declare treatment='A'"` |
| H2 | `hazard=True` with `time_varying=` | `ValueError` | `"hazard=True models the event and censoring hazards given the baseline treatment and the baseline covariates only. This fit declares covariates measured after baseline ({names}). Censoring can depend on them, and the hazard construction would need a model for each of them, which the read sources do not give. Use hazard=False, which adjusts for later covariates; isotonic=True makes its curve monotone"` |
| H3 | `hazard=True` or `isotonic=True` on an end-of-study outcome | `ValueError` | hazard: `"hazard=True needs an event indicator at every node, and this fit declares one end-of-study outcome. A hazard is the chance of the event at a node among the units still at risk, so an outcome measured once has none"`; isotonic: `"isotonic=True makes a curve over the horizons monotone, and an end-of-study fit reports one horizon"` |
| H4 | `targeting="one_step"` with `hazard=False` | `ValueError` | `"targeting='one_step' walks one set of hazards toward the score equations of every horizon together (Cai and van der Laan 2020). The iterated-mean recursion fits a separate regression sequence for each horizon, so it has no single object to walk. Set hazard=True on a baseline-treatment survival design, or keep targeting='iterative' and set isotonic=True for a monotone curve"` |
| H5 | `msm=` with `hazard=True` or `isotonic=True` | `ValueError` | `"msm= is not combined with {option}. A working model reports coefficients over regimen and horizon cells, built on the iterated-mean recursion, and {option} changes how the levels are fitted or reported. Fit msm= with hazard=False and isotonic=False, or report the curve and take contrasts"` |
| H6 | `pseudo_learner` with `hazard=True` | `ValueError` | `"pseudo_learner= is not used with hazard=True. A hazard fit regresses the event indicator at each node and fits no pseudo-outcome. Pass the hazard learner as outcome_learner="` |
| H7 | an X12 MTP regimen with `hazard=True` | `ValueError` | `"regimen {label!r} is a modified treatment policy, and hazard=True does not support one. Its plug-in evaluates the event and censoring hazards at the shifted dose, and that construction is not built. Use hazard=False, which supports a modified treatment policy at baseline"` (decision Q4) |
| H8 | `targeting` not in the two values; `step_size` not positive and finite | `ValueError` | `"targeting must be 'iterative' or 'one_step'; got {v!r}"`; `"step_size must be a positive finite number; got {v!r}"`. Follow the point `TMLE` convention for `step_size` with `targeting='iterative'` **[A2]** |
| H9 | `hazard=True` with `q_bounds` | the shipped binary-outcome refusal | unchanged |
| H10 | `Targeting(hazard=True)` or `isotonic=True` on a point-treatment functional | `MethodConfigurationError` | `"hazard= and isotonic= apply to a survival curve over time nodes, and a point-treatment functional has no curve. Remove them, or declare a longitudinal or TimeToEvent design"` |

The shipped refusals and X13's R1-R11 stay. `scope-and-refusals.md` lists H1-H10.

### 2.10 Files touched

`longitudinal/{hazard.py (new), estimator.py, sequential.py, data.py, __init__.py}`, the X4 `SDR`
module (`isotonic`), `methods.py`, `study.py`, `validation/longitudinal.py`, `_inference_status.py`
or its registry, `datasets/survival_point.py` (the S-mono knob, 3.5), `docs/architecture-invariants.md`,
and the tests and docs below.

### 2.11 Architecture invariants (new rules)

1. Hazard targeting requires a held baseline decision and no post-baseline covariate, and refuses
   before any learner.
2. A one-step hazard fit's levels are monotone in floating point for every regimen and cause; a test
   pins it with no tolerance.
3. The isotonic projection moves levels only. Influence curves, standard errors and the band critical
   value never move; contrasts are re-derived from the projected levels.

---

## 3. Evidence

### 3.1 Exact-law tests

Laws: X13's `tests/discrete_law_point_survival.py` (`survival_law(causes=1|2)`, no `L2`; three
arms; every conditional a multiple of 1/4; `N` rows make the empirical law equal the law). Add a
weighted variant and a known-policy variant (non-degenerate $q$) if X13 did not.

| test | assertion |
| --- | --- |
| E1 saturated oracle | (a) and (b) with `CellMeans`/`CellProbabilities`: estimate = g-formula, to 1e-12 (rtol 1e-12 in CI) |
| E2 IC = Gateaux derivative | the reported IC equals the complex-step derivative of the g-formula (X13's machinery), every parameter, (a) and (b), one and two causes |
| E3 **double-robust witness** | correct $g$ and $G$ (cell fits), a misspecified hazard learner (cell means on $A$ only): the targeted estimate equals the truth to the solver tolerance (the remainder is exactly zero when $g,G$ are exact), while the initial plug-in misses it by more than $10^{-2}$. Every term of $h$ is nonzero on this law, so a wrong sign, index or ratio moves the estimate (3.2) |
| E4 scores solved | after (b), every target's relative score $\le$ `tol`; after (a), every target at its own horizon |
| E5 one hazard, every level | on (b), the levels recomputed from the one final hazard equal the reported levels at every horizon; on (a), horizon $t$'s hazard reproduces only level $t$ (a nonzero difference at some other horizon on a misspecified fit) |
| E6 competing identity | $\sum_j\psi_{r,j}(t)=1-\psi_{r,S}(t)$ to 1e-15 on (a) and (b) |
| E7 policy and rule | a point-mass policy equals the static arm bit for bit; a stochastic policy passes E2 and E3 |
| E8 weighted | the weighted exact law passes E1-E3 |
| E9 isotonic identities | no violation: bit-identical to the unprojected fit; one-step fit: identity; the projection equals a hand PAVA and `lmtp`'s `isotonic_projection` arithmetic transcribed (`gpava` unit weights on $1-$estimate, EIF kept); ICs and SEs bit-identical before and after |
| E10 replay | a truncation replay at the fitted bound is bit-identical to the fit, (a) and (b) |
| E11 walk trace | the accepted steps' log-likelihood is non-decreasing; the best iterate is the reported one |

### 3.2 Witnesses and mutation controls

All controls are monkeypatches. No source file is mutated (the memory trap on mutation proofs
applies; no parallel mutation runs in one worktree).

| id | component | witness, or mutation that must fail |
| --- | --- | --- |
| W1 | monotone where per-horizon targeting is not | a seeded sample of the S-mono law (3.5) with misspecified hazard and outcome learners **[A2: search seeds, pin one]**: the `hazard=False` curve and the (a) curve each decrease somewhere (the witness that the law exercises the property); the (b) curve has `np.diff >= 0` with no tolerance for every regimen and cause; `isotonic=True` on the `hazard=False` fit is monotone and equals PAVA. A two-cause seeded sample checks each cause and the sum |
| M1 | censoring index | $G_{k-1}$ in place of $G_k$ fails E3 |
| M2 | survival ratio | the MOSS convention, $S(k-1)$ in the denominator and $t$ up to $k$ on $P(T\ge t)$, fails E2 and E3 |
| M3 | other-cause term | dropping the $l\ne j$ bracket fails E3 on the two-cause law |
| M4 | sign | a sign flip of $h$ fails E3 and E4 |
| M5 | stale direction | (b) with $h$ frozen at the initial fit fails E4 |
| M6 | last horizon only | (b) targeting only the largest horizon fails E4 |
| M7 | weights | dropping weights from the fluctuation fails E8 |
| M8 | policy weight | $1\{A=a\}/g$ in place of $q/g$ fails E7 |
| M9 | arm levels | updating hazards on observed rows only (no counterfactual levels) fails E3 |
| M10 | isotonic leaks into the IC | recomputing the IC from projected levels fails E9 |
| M11 | third-arm map | a mutation of the third-arm probability fails E1 |
| M12 | competing order | swapping the cause order changes the initial fit but leaves E3 exact (a positive control: the targeted fit does not depend on the order at the exact law) |

One test per refusal, H1-H10, pins the type and message before any learner.

### 3.3 Fast-suite modules

- `test_hazard_survival_law.py` (E1-E8, E10, E11), `test_hazard_survival_mutations.py` (M1-M12),
  `test_survival_monotone.py` (W1), `test_isotonic_projection.py` (E9, M10, `SDR` and `LTMLE`),
  `test_hazard_refusals.py` (H1-H10).
- `e2e/test_hazard_survival.py`: `TimeToEvent` study path, three arms, two causes, weights, clusters,
  `n_folds=2`, a policy, replay, bootstrap diagnostic, `summary()`, nuisance rows, `save`/`load`.
- `test_point_survival_hazard_method_study.py`, `test_point_survival_curve_method_study.py`,
  `test_point_survival_curve_crossfit_method_study.py`: study gates, design numbers, R-input
  transcription.
- Post-run check P1 (added after the run, reads committed rows): every one-step replicate curve in
  study C is monotone with no tolerance, and the S-mono `hazard=False` rows show the declared
  violation share (3.5).
- Additions to `test_contrast_conveniences.py` (RMST, ratio, `incidence_total` on hazard fits) and
  the capability-row sweep.

### 3.4 Comparators

| comparator | use |
| --- | --- |
| `survtmle` 1.1.1 `method = "hazard"` | **study H**, the X13 image `cleverly-survtmle:1.1.1` and X13's runner, which takes `method=` (X13 plan 2.10). Per replicate: one call per reported `t0`; `glm.trt = "W1 + W2"`; `glm.ctime` with the numeric indicators `I(t==k)*(trt+W1+W2)` (X13); `glm.ftime` with per-node interactions of the declared hazard formula; `tol = 1/(10n)`, `maxIter = 100` **[A2: convergence rate on the smoke; fallback the default `1/n`, declared before the run]**; the initial plug-in from a second call with `tol = Inf` (the loop does not run). The runner records `meanIC` and the iteration count. Declared unmatched setting: the cause-at-a-time scaled logistic against the joint multinomial fluctuation |
| `tmle3` `tmle_survival` at `ed72f8a` | **study C**, the existing `tests/canonical/tmle3/Dockerfile` image, a new runner `tests/canonical/tmle3_survival/run_study.R` (gated runner hash; provenance row). One spec per arm (`treatment_level` 1, then 0); the contrast from the per-id IC difference. `tmle3_Update_survival$new(cvtmle = FALSE, fit_method = "l2", convergence_type = "sample_size", use_best = TRUE, delta_epsilon = ..., maxit = ...)`, settings fixed on the smoke **[A2]**. Hazards per node through `Lrnr_stratified` on `t` or a `Lrnr_glm` formula **[A2: which the pinned sl3 supports]**. SE from the per-id IC in the runner, compared with `fit$summary` **[A2]**. Conventions **[A2, quantified on 200 probe replicates at a seed offset never published]**: `A_c` fitted on rows that include the failure row (censoring hazard low by the factor $1-\lambda$); `pN` bound 0.005; `LF` bounds 0.025; the at-risk restriction of the submodel rows. If the probe's mean paired difference exceeds 0.05 SD, the pairing stays on the correctly specified hazard design only, the convention is stated as a declared unmatched setting, and this is fixed before the declaration commit |
| MOSS 1.2.0 (`1e7793ac`) | **not paired** (decision Q2). Its `survival` slot is $P(T\ge t)$, and `eic$one_t(k)` sums $t=1..k$ with $S[,k]/S[,t]$ on that slot. That is not Cai and van der Laan (2)-(3). M2 encodes the MOSS convention and fails. **[A2]** a throwaway run (MOSS installed over the X13 image; nothing committed) on one S1 replicate with cleverly's initial hazards passed in confirms the reading. If the reading is wrong, MOSS becomes a second paired implementation of study C, decided before the declaration |
| `lmtp` 1.5.4 `lmtp_survival` | the `isotonic_projection` arithmetic is transcribed in E9; no run. `lmtp`'s per-horizon fits are already paired in the shipped and X4 studies |
| `concrete` | X6 (continuous time) |

### 3.5 Registered studies

**Laws.** `make_point_survival` from X13, unchanged, plus one knob: `hazard_scale={node: kappa}`
multiplies the all-cause hazard at one node. Scenarios:

| id | law | horizons |
| --- | --- | --- |
| S1 | X13 S1: survival, binary, $K=5$ | 1-5 |
| S2 | X13 S2: two causes, $K=4$ | 1-4 |
| S3 | X13 three-arm law without $L_t$; regimens: arm 0, arm 1, a known rule $d(W)=1\{W_1=1\}$, an F1 policy | 1-3 |
| S-mono | S1 with `hazard_scale={3: kappa}`; $\kappa$ fixed by the design test so the exact-law asymptotic violation probability of the `hazard=False` fit between horizons 2 and 3 of arm 1, $\Phi(-\Delta\sqrt n/\sigma_\Delta)$ with $\sigma_\Delta=\operatorname{sd}(D_3-D_2)$ by support enumeration, lies in $[0.20,0.35]$ | 1-5 |

**Truth.** Exact sums (`point_survival_truth`). The efficiency SD of every parameter comes from X13's
`efficiency_sd`; the estimand is unchanged, so the bounds are the same.

**Seeds.** Study H 20261070 (property stream 2026107001), study C 20261071 (2026107101), study X
20261072 (2026107201). Unused in the X13 and X4 trees and in every plan file (checked). The
implementer re-checks the registry before the declaration commit. Replicates use
`seeds.draw_replicate`. Smoke runs use an offset that is never published.

**Study H `point-survival-hazard`** (ordinary, `reporting`, paired with `survtmle` hazard).
Method: `hazard=True, targeting="iterative"`, `n_folds=1`. Primary (paired): S1 risks and contrasts
at $\{1,3,5\}$, S2 incidences and contrasts at $\{2,4\}$, $n=2{,}000$, 1,600 replicates.
Properties (registry `Margins` unchanged):

| family | cells | replicates |
| --- | --- | --- |
| `interval_calibration` | S1 `ate @ t=5` correct specification, plus the noise and shrunken-SE controls from the same fits | 9,600 |
| `interval_calibration` | S2 `cif @ t=4` | 1,600 |
| `double_robustness` | both correct, mechanism correct, hazards correct, both wrong (control) | 4 x 1,200 |
| `targeting_necessity` | targeted against the untargeted plug-in, misspecified hazards | 2 x 1,200 |
| `root_n_and_efficiency`, `root_n_rate` | $n$ = 1,000, 2,000, 8,000 | 800 each |
| `power` | S1 `ate @ t=5` | 800, at the $n$ the design test sets |
| `simultaneous_coverage` | `all_reported` band and pointwise joint control, from the 9,600 calibration fits | - |

**Study C `point-survival-curve`** (ordinary, `reporting`, paired with `tmle3`). Method:
`hazard=True, targeting="one_step"`, `n_folds=1`. Primary (paired): S1 risk curves of both arms at
1-5 and the five contrasts, $n=2{,}000$, 1,600 replicates. Properties:

| family | cells | replicates |
| --- | --- | --- |
| `interval_calibration` | S1 `ate @ t=5` with both controls | 9,600 |
| `simultaneous_coverage` | `curve_arm1__simultaneous_band`, `curve_arm0__simultaneous_band` (5 horizons each), `all_reported` band, pointwise joint controls; the roadmap's "joint coverage over the horizons" | from the 9,600 |
| `interval_calibration` | S2 `cif @ t=4`; S3 rule and policy at $t=3$; S1 weighted (weight $1+W_1/2$, X13); S-mono `risk @ t=3` (one step); S-mono `risk @ t=3` with `hazard=False, isotonic=True` | 1,600 each |
| `interval_calibration` | S1 weighted and S-mono, part (a) (`hazard=True`, iterative) | 1,600 each |
| `clustered_inference` | S1, 25 clusters of 80 sharing $W$ (X13's design and pinned IID/cluster SE ratio), one step and part (a) | 1,600 each |
| `double_robustness` | 4 x 1,200 as in H | 4,800 |
| `targeting_necessity` | 2 x 1,200 | 2,400 |
| `root_n_and_efficiency`, `root_n_rate` | 1,000, 2,000, 8,000 | 800 each |
| `power` | S1 `ate @ t=5` | 800 |

The S-mono `hazard=False` fits (the same draws as the S-mono one-step cell, with `isotonic=False`)
are stored as diagnostic rows for P1. The isotonic cell has a pre-run prediction: the design test
computes, from the bivariate normal of $(D_2,D_3)$ at the declared $\kappa$, the asymptotic SD ratio
and coverage of the projected level with the unprojected SE **[A2]**. If the prediction falls outside
the calibration bands, the implementer changes $\kappa$ (inside the violation window) before the
declaration, never after.

**Study X `point-survival-curve-crossfit`** (`reporting`, properties only, empty equivalence file).
`n_folds=5`. One step: S1 `interval_calibration` (9,600), `double_robustness` (4 x 1,200), the two
curve bands and `all_reported` (from the 9,600). Part (a): S1 `interval_calibration` (1,600), and
S2 one step `interval_calibration` (1,600).

**Paired rules** (studies H and C, the X13 harness): the mean paired difference stays within 0.15
SD; the RMSE ratio is non-inferior at 1.10; the SE ratio passes the sanity check; both sides pass the
targeting witness (each side's own displacement from its initial plug-in is nonzero).

**Monte Carlo error.** Coverage SE 0.0054 at 1,600 replicates and 0.0022 at 9,600; the bias interval
is the shipped 99% interval.

**Power sizing (F1 lesson).** The design test of each study computes the exact power of the
two-sided 5% test of S1 `ate @ t=5` from the exact contrast and the efficiency SD, at the declared
$n$, and asserts at least 0.80 before the declaration commit. Start at $n=2{,}000$; X13 reports power
near 1 at 4,000, which this plan does not copy. Each control (`both_wrong`, `untargeted`) gets its
exact asymptotic bias from a population fit of the misspecified learner on the enumerated support;
the design test asserts that bias clears the margin with power at least 0.80 at its replicate count.
The S-mono violation window is a design-test assertion too.

**Failure rule.** A raised exception in any fit fails the run (X13). A one-step walk that stops
short (`converged=False`) is data: the manifest counts it, and the evidence page reports the count.
The smoke must show zero non-converged fits at 200 replicates per scenario, or the step settings are
re-declared before the declaration commit.

**Red-cell policy** (declared in the module docstrings and the progress file before any run; all
three studies `reporting`):

| red cell | owner |
| --- | --- |
| a band cell | `band-finite-sample` (its cell list grows) |
| a clustered cell | `F28` (the cluster finite-sample owner) |
| a paired row whose reading names a comparator convention of 3.4 | new owner `X14-comparator-conventions`, closes when a re-declared paired cell passes |
| any other red cell, including the S-mono violation window | new owner `X14-finite-sample`, closes when a re-declared cell (law, size or bounds declared before its run) passes |

No re-run with more replicates, wider margins or a new law.

**Budget** (declared; replaced by the smoke measurement):

| study | Python CPU-h | R CPU-h |
| --- | --- | --- |
| H | about 4 | about 5 (`survtmle`, one call per `t0`) |
| C | about 8 | about 9 (`tmle3`, two specs per replicate) |
| X | about 8 | - |
| total | about 20 | about 14 |

Replacement rule (X13): a smoke at 20 replicates per cell; its time x declared replicates x 1.25
goes in the progress file. A study above 1.5 times its estimate is reported to the orchestrator
before the run. Replicates are never cut after the declaration. Python and R phases never run
together; the fast suite never runs beside a study; probes stay under n = 8,000 and 4 GB while a
study runs.

---

## 4. Ordered checklist

1. After X4 merges: `git merge origin/main` (X12, X13, X15, X17, X29, X16, X30 and X4 are in);
   assert `cleverly.__file__` is under the worktree with the worktree venv; run a baseline fast
   suite.
2. A-steps (record each finding in `X14-progress.md`):
   - A1: re-read the merged held design, `fit_mechanism`, `RegimenFit` and its readers, the X4 `SDR`
     result type, the F1 node-1 policy storage, `_inference_status` and the RM36 registry link, and
     `_REFUSED`/`refuse_unsupported` for `targeting` and `step_size`. List every site.
   - A2: the **[A2]** items of sections 2 and 3: censoring predictions at every level; SciPy
     isotonic; `step_size` convention; `survtmle` hazard runner on one S1 and one S2 replicate with
     the tolerance; `tmle3` survival on one S1 replicate (learner form, updater settings, SE, the
     200-replicate convention probe); MOSS throwaway check; seeds for W1.
   - A3: time one fit per scenario and method.
   - A4: the design numbers: power, control biases, $\kappa$ and the S-mono window, the isotonic
     prediction.
3. `hazard.py` and its integration (2.2-2.5, 2.7, 2.8), then the refusals H1-H10.
4. The isotonic projection on `LTMLE` and `SDR` (2.6).
5. The method layer, `study.py`, capability rows, inference-status kinds, summary and nuisance rows,
   replay.
6. The tests of 3.1-3.3, then ruff, mypy and the fast suite.
7. Studies H, C, X: the `survtmle` runner call, the new `tmle3` survival runner and its provenance
   row, the `StudyRecord`s after X13's, the seeds, the design tests. Smoke, then the budget rule.
8. Docs, under the STE rules and the documentation procedure:
   - `technical-reference/longitudinal-tmle.md`: a hazard-targeting section (contract table of 1.3,
     algorithms, monotonicity, the inherited conditions, the isotonic rule);
   - `user-guide/longitudinal.md`: how to ask for a monotone curve and a band (examples with
     explicit learners);
   - `evidence.md`: the three rows; `technical-reference/index.md`;
   - three method-evidence pages (H, C, X) and the update of
     `ordinary-survival-curve-longitudinal-tmle.md` (the monotone limit now points to the options);
   - `scope-and-refusals.md` (H1-H10); `references.md` (Moore and van der Laan 2009; Cai and van der
     Laan 2020; Rytgaard and van der Laan 2024; Westling, van der Laan and Carone 2020; the read copy
     and its version for each);
   - `method-benchmarking.md` survival comparator survey (`survtmle` hazard, `tmle3`
     `tmle_survival`, the MOSS reading with its file locators, `lmtp_survival`);
   - `architecture-invariants.md` (2.11); API pages (`LTMLE`, `SDR`, `Targeting`).
   No notebook.
9. Roadmap edits:
   - delete the X14 grid row and section;
   - X6: the dependency cell drops X14, and its text links the shipped hazard targeting in the
     technical reference in place of `#x14-...`;
   - X22: a new part for pooled-over-time hazard and censoring regressions (comparators `survtmle`,
     MOSS, `tmle3`), and a note that its `survtmle` `bounds=` part covers `method = "hazard"`;
   - Q4: a new main-grid row for hazard-scale targeting under a modified treatment policy, with the
     next unused X number, unless the orchestrator chooses to implement it here;
   - red-cell owners only for red cells; `band-finite-sample` lists any new band cell;
   - grep `X14` and `#x14-` across docs and code, and fix each hit, following the X27 and F1
     precedent for delivered rows.
10. `python -m tests.prose`, judge each finding, `--update`, record each `accepted:` reason; then
    `nox -s docs`, ruff over the tree, mypy, the fast suite.
11. Push `agent/beta-x14`. Record the red-cell policy and budget in the progress file. Run H, then
    C, then X, one at a time.
12. Post-run: P1, the `claims.py` quotes, the red-cell ledger, the fast suite, the PR body (`git merge
    origin/main` first; confirm MERGEABLE).

## 5. Risks and open questions, with proposed decisions

| id | question or risk | proposed decision |
| --- | --- | --- |
| Q1 | API: keyword names | `hazard: bool`, `targeting: {"iterative","one_step"}`, `step_size`, `isotonic: bool`. `targeting` and `step_size` reuse the point `TMLE` words with the same meaning (the universal-submodel walk); `hazard` names the parametrization (`survtmle` calls it `method`, which `CausalStudy.estimate` already uses for the estimator family) |
| Q2 | MOSS as a paired comparator | not paired: its survival slot and EIC index (3.4) are not Cai and van der Laan (2)-(3); `tmle3`'s `Param_survival` matches (2)-(3) and is already pinned and containerized. M2 encodes the MOSS convention. A2 confirms; if wrong, pair MOSS too (decided before the declaration) |
| Q3 | part (c), isotonic projection, beyond the roadmap text | include it: `lmtp` 1.5.4 is pinned and ships it, X4 Q8 and X13 1.5 hand monotone curves to X14, and Westling et al. publish the result; it is the only monotone route for a treatment at several nodes or post-baseline covariates |
| Q4 | X12 MTPs with `hazard=True` | refuse (H7) and add a roadmap row. The construction qualifies (chain rule with the density ratio, Díaz and van der Laan 2012), but it needs hazards and censoring evaluated at shifted continuous doses, no comparator has it, and `hazard=False` already serves the estimand. The orchestrator may pull it in |
| Q5 | `tmle3` conventions (censoring denominator, bounds, submodel rows) | quantified in A2 on probe draws; the pairing design is fixed before the declaration; a red paired row reads under `X14-comparator-conventions` |
| Q6 | cross-fitted (a) and (b) | supported as a natural extension (Zheng and van der Laan Theorems 1-2 plus the endpoint score property), matching `tmle3`'s default `cvtmle`; study X measures it. Refusing would make every default `LTMLE(hazard=True)` call refuse, since `n_folds=10`. Note for the orchestrator: `references.md` line 467 says "no source read" for point-TMLE one-step with cross-fitting; X14 does not change that row |
| Q7 | walk norm and stopping | Rytgaard Remark 2 (variance-weighted) for scale invariance across horizons and causes; the shipped relative-score `tol` and step-halving rule. Cai, MOSS and `tmle3` use the Euclidean norm and a looser stop; every endpoint solves every equation, so only finite-sample paths differ. X22 later exposes the stopping rule and step bound |
| Q8 | per-node or pooled hazard regressions | per node, matching the shipped censoring fits; pooled goes to X22. Risk: a long default integer grid gives sparse per-node fits; the docstrings state it beside the grid |
| Q9 | preprint and published locators | Cai and van der Laan, Rytgaard and van der Laan, and Westling et al. were read as arXiv copies. Before the docs, the implementer asks the orchestrator for the published PDFs and re-maps the locators; otherwise the docs cite the DOI and say "section numbers from arXiv:... vN" |
| Q10 | RM36 `band-finite-sample` closure | X14 does not close it. Its red cell is in `canonical-ltmle-survival`, whose law has a treatment at two nodes and `L2`, so (a) and (b) refuse it (H1, H2). (c) applies there but changes no SE and no critical value, and the cell includes contrasts, which no projection makes monotone. The owner's condition (a re-declared cell, or a small-sample interval correction with its own study) is unchanged; X14's own band cells that read red join that owner |
| R1 | one-step walk cost | 20,000 steps of $O(nK\cdot RJK)$ each is the worst case. A3 times it; if the smoke shows a cost above 1.5 times the budget, report before the run (no change of algorithm after the declaration) |
| R2 | a near-zero hazard at a node (S-mono) | logits near the `alpha` bound; the walk's `bounds_pinned` failure class reports it. The S-mono $\kappa$ keeps at least about 15 expected events per arm at node 3 |
| R3 | the S-mono isotonic cell under a local gap | Westling Theorem 2 assumes a fixed gap; the design test predicts the finite-sample SD ratio and coverage (3.5) and $\kappa$ is chosen before the declaration |
| R4 | merge drift | X13, X4 and the cleanups between them move the engine; A1 re-reads every site and no line number in this plan is binding |

## Orchestrator decisions (2026-10-07)
- Q3: include part (c) `isotonic=True` (PAVA on LTMLE and SDR).
- Q4: hazard-scale targeting of X12 MTP curves is not needed for parity. MTP survival curves already ship through the LTMLE/SDR recursion (and part (c) makes them monotone). Refuse `hazard=True` with MTPs, with a message that names the supported route. No new roadmap row.
- Q6: accept cross-fitted one-step as a natural extension (pooled, not fold-local), with its own study cell.
- Q1: the reviewer picks the keyword names to match codebase conventions.
- Q9: re-map every locator to the published versions (preprint and published numbering differ; see memory) before docs are written. If a published PDF is unavailable, cite the arXiv version explicitly.
