# X14 plan: hazard-based and monotone survival curves

**Revision 2 (2026-10-06).** This revision adopts all 12 findings of `X14-plan-review.md` and the
orchestrator's decisions. No finding is rejected; section 6 holds the disposition. Revision 1 is
kept at `_x14_plan_rev1.md`. The main changes:

- F12: the option is `survival_model: {"iterated_mean", "hazard"}` on `ModelSpec`, not `hazard=`.
- F1: the S-mono law is fixed by a deterministic rule from the IC-based $\sigma_\Delta$ at the
  declared learners' population limits. No parameter is tuned to make a cell pass.
- F2: an isotonic fit projects the **band limits** of each curve (Westling Theorem 1 (iv)-(v)).
- F3: a separate `tmle3_survival` image pins glmnet. The runner repairs two R 4.5.2 defects of the
  l2 updater in a runner-side subclass, and fails a replicate whose updater never moved.
- F4: `survtmle` runs at its exported defaults (`tol = 1/sqrt(n)`, `maxIter = 10`), passed
  explicitly. Fluctuation failures are counted, not suppressed.
- F8: H1 refuses with a corrected message that names the supported route. A new H11 refuses a
  continuous treatment under the hazard model.
- F9: isotonic cells on a multi-node law with $L_t$ and on `SDR`.
- F5-F7, F10, F11 as written in the review.

Planner: opus. Worktree (read-only for the planner):
`C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x14`, branch `agent/beta-x14`, at `origin/main`
d7727727. X13 (held design, `TimeToEvent`) is under implementation on `agent/beta-x13`. In flight
before X14, in order: X12, X13, X15, X17, X29, X16, X30, X4. **Implementation starts after X4
merges**, with a merge of `origin/main`. Line numbers will move; search by symbol. Items marked
**[A2]** are facts the implementer confirms before writing code.

Row: roadmap X14 (`docs/roadmap.md` lines 447-468 at d7727727), priority 1.14, readiness "published
support; pending source read", dependency X13. This plan completes the source read.

## 0. Sources read first-hand

Copies sit in `C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x14_src/` unless noted.

| source | copy | what was read (locators) |
| --- | --- | --- |
| Moore and van der Laan (2009), *J Biopharm Stat* 19(6):1099-1131, doi 10.1080/10543400903243017 | PMC2895464 author manuscript, `moore2009_eutils.xml`, `moore2009_math.txt` | Section 2 (visits, $\tilde T$, $\Delta$, baseline $A$, $W$; CAR). Section 4: log-likelihood (9); fluctuation (10) $\operatorname{logit}\lambda(\epsilon)=m+\epsilon h$, iterate until $\hat\epsilon\approx0$. Section 4.1: clever covariates (11)-(12), $h_{1t_k}=-\frac{I(A=1)}{g(1)\bar G(t_-\mid A,W)}\frac{S(t_k\mid A,W)}{S(t\mid A,W)}I(t\le t_k)$; (13) both arms targeted jointly. Section 4.1.1: EIF (15)-(16). Section 4.1.2: double robustness. Section 4.1.3: inference. Section 4.2 is not adopted. The equation numbers are checked against the journal version before the docs (F11) |
| Benkeser, Carone and Gilbert (2018), *Stat Med* 37(2):280-293 | `../_x13_benkeser2018.txt` | Appendix "A bounded TMLE based on cause-specific hazards". The Web Supplement is **not read**; the `survtmle` code is the operational source |
| R `survtmle` 1.1.1 (CRAN archive, sha256 `d2867992...ce23d0`) | `../_x13_survtmle/survtmle/R/` | `survtmle.R` (exported defaults `tol = 1/sqrt(n)`, `maxIter = 10`, `gtol = 1e-3`; `Gcomp` is not passed to `hazard_tmle`). `tmle_hazard.R` (one `t0` per call; `while (any(abs(meanIC) > tol) & ct <= maxIter)`; `var = t(IC) %*% IC / n^2`). `hazards_estimate.R` (sequential pseudo-hazards $\lambda_j=\rho_j(1-\sum_{i<j}\lambda_i)$). `updateVariables.R` (`S.t`, `F_j.t`, `H<j>.jSelf`, `H<j>.jNotSelf`). `hazards_fluctuate.R` (one cause at a time, logistic on the scale $1-\lambda_{\neg j}$, BFGS `reltol = 1e-7`; on a BFGS failure `beta <- 0` and the warning "Fluctuation convergence failure"). `hazards_influence_curve.R`. `censoring_estimate.R` (lags `t` by one before `cumprod`) |
| Cai and van der Laan (2020), *Biometrics* 76(3):722-733, doi 10.1111/biom.13172 | **arXiv:1802.09479v3**, `cai2020_arxiv.pdf/.txt`. The journal version is not open access, so the docs cite "arXiv:1802.09479v3" with these locators | Section 2 (parameter, identification). Section 2.1, (2)-(3): EIF and $h_t(k,A,W)=-\frac{I(A=1)I(k\le t)}{g(1\mid W)S_{A_c}(k_-\mid A,W)}\frac{S(t\mid A,W)}{S(k\mid A,W)}$. Section 3, (4)-(5): discrete hazards. Section 4.3 and Algorithm 1: per-$t$ TMLE and why it is not monotone. Section 5: universal least favorable submodel (12); Algorithm 2; inference from the stacked EIF covariance; the simultaneous band from $\max_t\lvert Z(t)\rvert$ |
| Rytgaard and van der Laan (2024), *Biometrika* 111(1):129-145, doi 10.1093/biomet/asad033 (Crossref-checked) | **arXiv:2107.01537v2**, `rytgaard_arxiv.pdf/.txt` | Section 2 and (1). Section 3, (3). Section 3.1: EIF and $h_{j,l,k,t}$. Section 3.3, Definition 1 and (4)-(7). Section 3.4: recursive small steps; Remarks 1-3, with Remark 2's $\hat\sigma^2_{j,k}=P_nD^2$ at the initial estimator. Section 4.2, Theorem 1 (a refining grid; not claimed). Continuous time; the discrete-time special case is used. The implementer checks for an open-access journal copy and re-maps (F11) |
| van der Laan and Gruber (2016), *IJB* 12(1):351-378 | already the base of `src/cleverly/fluctuation/one_step.py` | the shipped universal-submodel walker |
| Westling, van der Laan and Carone (2020), *EJS* 14(2), doi 10.1214/20-EJS1740 (Crossref-checked; open access at Project Euclid, which blocked the planner's download) | **arXiv:1810.09022v2**, `westling_arxiv.pdf/.txt` | Section 2.1 (2.1): isotonic regression on the grid $T_n$, PAVA at $d=1$; corrected bands project **both limits** with the same procedure. Theorem 1: (i) sup error over $T_n$ never worse; (iv) the corrected band covers whenever the original band covers; (v) average and maximal widths not larger. Conditions (A)-(C); Theorem 2; Corollary 1 and the sentence after it. Section 3.1, Theorem 3. The implementer fetches the EJS PDF and re-maps the locators before the docs (F11) |
| R `lmtp` 1.5.4 (f04a2b47) | `../_x12_lmtp_src/R/lmtp_survival.R` | one fit per horizon; `isotonic_projection`: `isotone::gpava(1:K, 1 - estimate)` with unit weights over **every grid time**, then `ife(1 - iso, eif)`; "marginal confidence intervals ... not simultaneous" |
| R `tmle3` at `ed72f8a`, `sl3` at `0e8f2365` (pinned) | `../_x13_tmle3_*.R`; the two `DESCRIPTION` files (read by the reviewer) | `tmle3_Spec_survival.R`: `k_grid <- 1:max(T_tilde)` from the data; long rows `N`, `A_c`, `pre_failure`; binary treatment; one level per spec. `Param_survival.R`: $P(T>t)$; clever covariate matching Cai (2)-(3); `pN` bound 0.005. `tmle3_Update_survival.R`: `fit_method = "l2"` calls `glmnet::glmnet` inside `tryCatch(..., error = function(e) { print(e); rep(0, ncol(H)) })`; `if (fit_lambda == 1)` tests a length-100 vector; the retry assigns `lambda_min_ratio` but passes `lambda.min.ratio`. glmnet is in neither package's Imports (only sl3's Suggests). `survival_helpers.R`: `LF_fit` bounds 0.025; `A_c` fitted on every `pre_failure` row, including the failure row |
| R `MOSS` 1.2.0 at GitHub `1e7793ac4f730ce41b44d7f6aeb5b44c4098902c` | `moss.tgz` sha256 `9fd595d20d6339b26202c176cc1981e91ac882f5bc37da45abe466f4db3d84a0`, `moss/` | `R/moss.R` (`MOSS_hazard`, l2 `glmnet` path, best iterate). `R/eic.R` (`one_t(k)` uses `S[,k]/S[,t]` for `t in 1:k` on the $P(T\ge t)$ slot; the comment "what is G(t_ \| xxx)?"). `R/survival_curve.R` (`survival` is $P(T\ge t)$). `R/sl_fit_survival.R`. The vignette call. The reviewer confirmed the reading: MOSS is off by the factor $1-\lambda_t$ and adds a nonzero $t=k$ term |
| code | X14 worktree d7727727; X13 head (95015153; reviewer 60a978bd) | `fluctuation/one_step.py`, `fluctuation/_score.py` (`score_scale`, `relative_score`), `estimators/targeting.py`, `methods.py` (`Targeting`, `ModelSpec`, `_LONGITUDINAL_POINT_ONLY`, `estimator_kwargs`), `estimators/tmle.py` (no `step_size` refusal under `targeting="iterative"`), `longitudinal/estimator.py`, `longitudinal/sequential.py`; X13 `data.py`, `survival_point.py`, `tests/discrete_law_point_survival.py`, `tests/studies/point_survival_common.py` (`efficiency_sd`), `tests/canonical/point_survival_runner.R`, `tests/canonical/survtmle/Dockerfile`; `tests/canonical/tmle3/Dockerfile` and `run_tmle3.R`; `docs/roadmap.md`; `docs/references.md` 400-467; the survival-curve evidence page |
| X13 and X4 plans | `X13-plan.md` rev 2, `X13-progress.md`, `X4-plan.md` rev 2 | X13 2.10 and its studies and seeds (20261060-62); X4 Q2 (a separate `SDR` class) and Q8 ("X14 owns monotone curves") |

Not read: the Benkeser Web Supplement; Moore and van der Laan (2009a); `concrete` (X6);
Stitelman, De Gruttola and van der Laan (2012) and Rytgaard, Gerds and van der Laan (2022), which H2
names as the bases for post-baseline covariates (not built).

---

## 1. Scope, contract, definition of done

### 1.1 What ships today, and after X13

| surface | state |
| --- | --- |
| survival and competing-risk curves | the iterated-mean recursion, one backward pass per horizon and cause. A reported curve can decrease, and the incidences can sum above one. The survival-curve evidence page states this limit |
| X13 held design | one baseline decision held over the nodes (`treatment="A"`), `TimeToEvent`, `from_time_to_event`, grid horizons, grid RMST and RMTL; static arms, known rules, F1 policies and X12 MTPs at node 1 |
| X4 | a separate `SDR` class; per-horizon SDR survival; no projection |
| one-step targeting | `TMLE(targeting="one_step")` only; `methods.py` refuses `targeting` and `step_size` on a longitudinal fit |
| `band-finite-sample` | the `all_reported` band of `canonical-ltmle-survival` is red; that law has a treatment at two nodes and `L2` (Q10) |

### 1.2 The row and what this plan adds

| part | what ships | base | comparator |
| --- | --- | --- | --- |
| (a) per-horizon hazard TMLE | `LTMLE(survival_model="hazard")`, `targeting="iterative"` (the default): for each reported horizon, the cause-specific hazards are fluctuated until every regimen's and cause's score at that horizon is solved | Moore and van der Laan (2009) Section 4.1, (10)-(16); Benkeser et al. (2018) Appendix; the `survtmle` code | `survtmle` 1.1.1 `method = "hazard"`, paired (study H) |
| (b) one-step whole-curve hazard TMLE | `LTMLE(survival_model="hazard", targeting="one_step")`: one set of hazards walks the universal least favorable submodel until every regimen's, cause's and reported horizon's score is solved. Monotone by construction; the shipped multiplier band covers the curve | Cai and van der Laan (2020) Section 5, Algorithm 2 (arXiv v3); Rytgaard and van der Laan (2024) Sections 3.1-3.4 for several causes | `tmle3` `tmle_survival` at `ed72f8a`, paired (study C). MOSS: feature parity only (Q2) |
| (c) isotonic projection (added; lmtp parity) | `isotonic=True` on any per-horizon survival fit (`LTMLE` with either survival model and `targeting="iterative"`, and `SDR`): each regimen's and cause's reported levels are projected by unit-weight PAVA over the reported horizons; each curve's band limits are projected the same way; each IC is unchanged | Westling, van der Laan and Carone (2020) Section 2.1, Theorems 1-2, the sentence after Corollary 1 | `lmtp` 1.5.4 `lmtp_survival` `isotonic_projection` (transcription test) |

The roadmap acceptance lines map as follows. Exact-law witnesses for each construction: 3.1 and
3.2. "A test that each curve is monotone on a law where per-horizon targeting is not": W1 and the
post-run check P1. "A registered study with joint coverage over the horizons": the study C cells
`curve_*__simultaneous_band`.

### 1.3 Contract

| item | contract |
| --- | --- |
| design | for (a) and (b): a held baseline decision (X13 `treatment="A"`, or `TimeToEvent`) over a **categorical** treatment, with a survival or competing-risk outcome and **no** post-baseline covariate. Every other design refuses before any learner (2.9: H1-H3, H11). Part (c) applies to any survival or competing-risk fit |
| regimens | for (a) and (b): a static arm, a known rule $d(W)$, or a known F1 policy $q(a\mid W)$. A static arm is $q=\delta_a$; a rule is $q=\delta_{d(W)}$. X12 MTPs refuse (H7) |
| estimand | unchanged from X13: $\psi_{r,j}(t)=E\sum_aq_r(a\mid W)F_j(t\mid a,W)$; contrasts, ratios, the survival view, grid RMST and RMTL derive from it as shipped. No new target name |
| identification (step 1) | no unmeasured confounding of $A$ given $W$; CAR of censoring given $(A,W)$; positivity. Moore Section 2; Cai Section 2; Rytgaard Section 2. Cause-specific hazards identify $F_j$: Benkeser Appendix; Rytgaard (1) |
| hazard model (step 2) | $\lambda_l(k\mid a,W)=P(Y^{(l)}_k=1\mid C_k=1,\text{event-free before }k,A=a,W)$. Initial fit: the `survtmle` sequential pseudo-hazards, each a binary regression with `outcome_learner` per node and cause (`hazards_estimate.R`). $S(k)=\prod_{s\le k}(1-\sum_l\lambda_l(s))$; $F_j(t)=\sum_{k\le t}S(k-1)\lambda_j(k)$ |
| EIF (step 3) | $D_{r,j,t}=\sum_{k\le t}\sum_lh^{r,j,t}_l(k,A,W)R_k(dN_l(k)-\lambda_l(k\mid A,W))+\sum_aq_r(a\mid W)F_j(t\mid a,W)-\psi_{r,j}(t)$, with $R_k=1\{C_k=1,\text{event-free before }k\}$ and $h^{r,j,t}_l(k,a,W)=\frac{q_r(a\mid W)}{g(a\mid W)G_k(a,W)}1\{k\le t\}[1\{l=j\}-\frac{F_j(t\mid a,W)-F_j(k\mid a,W)}{S(k\mid a,W)}]$, $G_k=\prod_{s\le k}c_s$, Moore's $\bar G(k_-)$ under X13's mapping (reviewer verified). Rytgaard 3.1; `survtmle` `updateVariables.R`; Moore (11)-(16) at $J=1$. The known weight $q_r/g$ is the chain rule with a known weight |
| submodel (step 4) | the multinomial logistic fluctuation of $(\lambda_1..\lambda_J,\lambda_0)$, $\lambda_l(\epsilon)\propto\lambda_l\exp(\sum_m\epsilon_mh^m_l)$, $\lambda_0(\epsilon)\propto\lambda_0$; at $J=1$ it is Moore (10). **Bound rule (F7):** the state is the softmax logit $\eta_l=\log(\lambda_l/\lambda_0)$; each $\eta_l$ is clipped to $[\operatorname{logit}(1-\alpha),\operatorname{logit}(\alpha)]$ before the softmax, so $\sum_l\lambda_l<1$ always holds and no renormalisation follows a clip |
| (a) algorithm | per reported horizon $t$: the targets are $(r,j,t)$ over every regimen and cause; Newton on the weighted multinomial log-likelihood over $\epsilon\in\mathbb R^{RJ}$, then recompute $h$ (Moore (13), iterated). Stop when every target's **shipped** relative score (`_score.relative_score` with `score_scale` per target column, F6) is at most `tol`, or after `max_iter` outer iterations. Each horizon keeps its own targeted hazards |
| (b) algorithm | targets: every $(r,j,t)$ over the reported horizons. **Metric (F5):** $\Sigma=\operatorname{diag}(\max(\hat\sigma^2_m,\sigma^2_{\text{floor}}))$ with $\hat\sigma^2_m=P_nD_m^2$ at the **initial** fit (Rytgaard Remark 2), fixed for the whole walk and stored in `HazardFit`. Each step: direction $\Sigma^{-1}s/\lVert s\rVert_\Sigma$ with $s=P_nD^{(1)}$; step `step_size`; $h$ rebuilt after every step; a step that raises $\lVert s\rVert_\Sigma$ is halved (the shipped `solve_one_step` rule; with a fixed $\Sigma$ the norm is non-increasing along the path, so this is a valid line search); cap the shipped 20,000 steps. The last accepted iterate is reported: it has the smallest $\Sigma$-norm by construction, so there is no "best iterate" bookkeeping. The stop and `converged` use the shipped relative score and `tol` (F6) |
| (c) algorithm | per regimen and cause: unit-weight PAVA on the reported levels in horizon order; the curve band limits $\ell,u$ are projected by the same PAVA (F2); contrasts are rebuilt from the projected levels and keep the shipped band construction; every IC, SE and critical value is unchanged (`lmtp` `ife(1 - iso, eif)`). `lmtp` projects over every grid time; `cleverly` projects over the reported horizons. The docs state the difference |
| inference | the shipped IC variance and max-t multiplier band. Cai Section 5 targets the same $\max_t\lvert Z(t)\rvert$ quantile. With `id=`, cluster sums and statuses as shipped |
| cross-fitting | `n_folds > 1` (LTMLE default 10): out-of-fold $\hat g$, $\hat G$ and hazards, stitched; one pooled targeting (a) or walk (b). Base: Zheng and van der Laan (2011) Section 2 pages 2-3 and Theorems 1-2; the step: each algorithm's endpoint solves every component score (Rytgaard (7)). `tmle3`'s survival updater defaults to this design. Q6 |
| monotonicity (F7) | (b): $\psi_{r,j}(t)$ is non-decreasing in $t$ **exactly in floating point**, for every regimen and cause, provided every horizon's plug-in mean comes from one vectorised reduction over an `(n, T)` array in one order (no per-horizon loop of `np.average`); `hazard.py` states this in a comment and a test pins it. $\sum_j\psi_{r,j}(t)\le1$ and $\sum_j\psi_{r,j}(t)=1-\psi_{r,S}(t)$ hold to `rtol=1e-12`, not exactly. (a): within one horizon the incidences sum to at most one (to `rtol=1e-12`); no claim across horizons (Cai Algorithm 1). (c): each projected level curve and each projected band limit is non-decreasing; no claim on the sum over causes. Contrasts: no claim |
| inherited conditions | (i) the identification conditions; (ii) positivity $g(a\mid W)G_k(a,W)>\delta$ where $q_r(a\mid W)>0$, and $S(k\mid a,W)>0$ for $k<t$ (Rytgaard Assumption 1); `g_bounds` is the shipped heuristic on the cumulative product; `alpha` bounds the softmax logits as above; (iii) the second-order remainder (products of $\hat g-g_0$ or $\hat G-G_0$ with $\hat\lambda-\lambda_0$) is $o_P(n^{-1/2})$, with Donsker classes or cross-fitting (Moore 4.1.2 and Appendix E; Cai 4.3); (iv) a finite grid fixed before the sample (X13 R2), so the band is a fixed-dimension stack; Rytgaard's refining-grid Theorem 1 is not claimed; (v) the solver condition: every relative score is at most `tol`, else the fit says so, as shipped; (vi) **(c), rewritten (F2):** for any $n$, the projected curve band covers whenever the unprojected band covers, and is no wider on average or at maximum (Theorem 1 (iv)-(v)); the projected levels have sup error over the reported horizons no larger than the unprojected levels (Theorem 1 (i)). The pointwise intervals centred at the projected levels with the unprojected SE are valid only when the true curve is strictly increasing at the reported horizons (Theorem 2 and the sentence after Corollary 1; on a fixed finite grid the projection is the identity with probability tending to one). At a flat region the limit law of a projected level is not Gaussian, and "IC unchanged" is a reporting convention, not an asymptotic statement |

### 1.4 Definition of done

- No new target name; `test_registry.py` estimand rows do not change. `ModelSpec` gains
  `survival_model`; `Targeting` gains `isotonic`; `targeting` and `step_size` reach the longitudinal
  engine. The capability rows and the capability-row sweep cover them.
- Three new `evidence.md` longitudinal rows: per-horizon hazard targeting; one-step whole-curve
  targeting; isotonic projection.
- A pre-fit test pins each refusal H1-H11 (2.9), type and message, with a learner that raises on
  `fit`.
- The witnesses and mutation controls of 3.2 exist and fail under their mutations.
- `architecture-invariants.md` gains the rules of 2.11.
- Studies H, C and X (3.5) are published, and every red cell is routed by the pre-declared policy.
- Docs, prose ledger, roadmap and references are updated. Ruff, mypy, the fast suite,
  `python -m tests.prose` and `nox -s docs` pass locally, and CI is green.

### 1.5 Parity table

| feature | `survtmle` 1.1.1 | MOSS 1.2.0 | `tmle3` `tmle_survival` | `lmtp` `lmtp_survival` | `cleverly` after X14 |
| --- | --- | --- | --- | --- | --- |
| per-horizon hazard TMLE | `method = "hazard"`, one `t0` per call | no | no | no | `survival_model="hazard"` |
| one-step whole-curve hazard TMLE | no | `MOSS_hazard` | yes (l2 path) | no | `survival_model="hazard", targeting="one_step"` |
| monotone curve | no | yes | yes | isotonic (all grid times) | one-step by construction; `isotonic=True` on any per-horizon fit (reported horizons) |
| competing risks | yes | no | no | `compete=` | yes, (a), (b), (c) |
| simultaneous band | no | `compute_simultaneous_ci` | no | no | yes; projected limits under `isotonic=True` |
| more than two arms | refused | no | binary | yes | yes |
| known rule, stochastic policy | no | no | no | `shift`, `shifted` | rules and F1 policies on (a), (b); MTPs and continuous doses only with `"iterated_mean"` (H7, H11) |
| treatment at several nodes, `L_t` | no | no | no | yes | `"iterated_mean"` plus `isotonic=True`; (a), (b) refuse (H1, H2) |
| cross-fitting | no | no | `cvtmle` | yes | pooled (Q6) |
| weights, clusters | no | no | no | yes | yes |
| pooled-over-time hazard regression | yes | yes | yes | n/a | per node; X22 new part (Q8) |
| `bounds=` | yes | no | no | no | X22 |
| IPCW, estimating-equation estimators | no | `ipcw`, `ee` | no | no | not offered |
| direct ATE-curve targeting | n/a | `MOSS_hazard_ate` | no | n/a | arms targeted jointly, so every contrast's equation is solved |

---

## 2. Design

### 2.1 API (F12)

```python
from cleverly.longitudinal import LTMLE

LTMLE(regimens, survival_model="hazard", targeting="one_step", n_folds=1,
      outcome_learner=..., treatment_learner=..., censoring_learner=...).fit(data)  # (b)
LTMLE(regimens, survival_model="hazard")                                           # (a)
LTMLE(regimens, isotonic=True)                                                     # (c)
CausalStudy(frame, design=TimeToEvent(...)).identify(RegimeContrast(...)).estimate(
    survival_model="hazard", targeting="one_step", ...)
```

| keyword | where | values | default |
| --- | --- | --- | --- |
| `survival_model` | `LTMLE`; `ModelSpec.survival_model` (flat shortcut); type alias `SurvivalModel` in `_typing.py` | `"iterated_mean"`, `"hazard"` | `"iterated_mean"` (shipped) |
| `targeting` | `LTMLE`; `Targeting.algorithm` | `"iterative"`, `"one_step"` | `"iterative"` |
| `step_size` | `LTMLE`; `Targeting.step_size` | positive finite float | `1e-3` (shipped `solve_one_step`) |
| `isotonic` | `LTMLE`, `SDR`; `Targeting.isotonic` | bool | `False` |

`max_iter` and `tol` keep their names. On (a), `max_iter` counts outer iterations per horizon. On
(b), the walk uses the shipped 20,000-step cap. `step_size` under `targeting="iterative"` is accepted
and unused, as on point `TMLE` (F8). `LongitudinalConfig` records the four settings, and
`describe()` prints one line each. Every message, summary line and doc uses
`survival_model="hazard"`.

### 2.2 New module `src/cleverly/longitudinal/hazard.py`

| function or class | role |
| --- | --- |
| `fit_hazards(data, folds, learner, ...)` | per node and cause, the sequential pseudo-hazard regressions on the at-risk rows; out-of-fold predictions when `n_folds > 1`; predictions at every arm level for every unit |
| `censoring_at_levels(...)` | $c_k(a,W)$ for every level and unit from the shipped censoring fits **[A2: whether `Mechanism` keeps fitted learners or only follower predictions; if only the latter, `hazard.py` fits the censoring regressions itself on the same rows and folds]**. X13's no-censoring-node rule carries over |
| `HazardState` | the softmax logits over (unit, node, level, cause); `survival()`, `incidence()`, `plug_in(q)`, all vectorised over an `(n, T)` array in one order (F7) |
| `clever_covariates(...)` | $h^m_l(k,a,W)$; the cumulative $gG$ bounded by `g_bounds` as shipped |
| `scores(...)`, `influence(...)` | $P_nD^{(1)}_m$ (weighted); per-row EIF |
| `solve_per_horizon(...)` | part (a) |
| `walk_curve(...)` | part (b), with the fixed $\Sigma$ |
| `HazardFit` | method; targets; $\Sigma$ (b); the shipped-scale relative-score trace; the $\Sigma$-norm trace (b); `converged`; steps or iterations; initial and final scores; failure class (`_classify_one_step` vocabulary); initial plug-in levels |

The isotonic projection lives in one function, `project_curves(levels, limits, horizons)`. It uses
`scipy.optimize.isotonic_regression` if the pinned SciPy has it, else
`sklearn.isotonic.isotonic_regression` **[A2]**. A test checks it against a hand PAVA.

### 2.3 Integration

| site | change |
| --- | --- |
| `LTMLE.__init__`, `_validate_settings` | the four keywords; H4-H6 and H8, which need no data |
| `fit` after `_build` | H1-H3, H7 and H11 on the data and regimens, before any learner |
| `_run_recursion` | `survival_model="hazard"`: `fit_mechanism` (node-1 treatment and censoring), then `hazard.py`; no backward recursion |
| `_estimates` | levels and ICs from `hazard.py` under the shipped names; `isotonic=True` projects the levels and the curve band limits before contrasts are formed |
| `LongitudinalResult` | `fits` stays keyed by `(regimen, cause, horizon)`; on a hazard fit each key maps to its `HazardFit` (one shared on (b), one per horizon on (a)). **[A2]** list every reader of `RegimenFit`, `.steps` and `fits[...]` (summary, diagnostics, assessment battery, nuisance report, replay, bootstrap, serialization) and route each one |
| `_longitudinal_nuisances` | hazard rows per node and cause, censoring rows, the node-1 treatment row, X13's omission reasons |
| `summary()` | "survival model: hazard; targeting: one step over N parameters, S steps, converged" or "per horizon"; "isotonic projection moved k level(s)" |
| replay | supported: the recipe stores the initial hazards, $g$ and $G$; a replay re-runs the targeting at each bound with no learner; at the fitted bound it is bit-identical |
| `bootstrap_design_kind` | unchanged: a held design returns `None` |
| inference-status registry | **[A2]** read how RM36 links a design kind to its study. Add the hazard kinds (in sample and cross-fitted, per algorithm), each licensed by study H, C or X. The isotonic band inherits the license of the unprojected kind, backed by Theorem 1 (iv) and the deterministic property test E9b (F9). The isotonic pointwise intervals are licensed by the isotonic cells of study C |
| `study.py`, `methods.py` | `estimator_kwargs(longitudinal=True)` passes the settings; `targeting` and `step_size` leave `_LONGITUDINAL_POINT_ONLY`; capability rows; X4's `SDRMethod` passes `isotonic` |

### 2.4 Part (a)

For each reported horizon in ascending order, start from the initial hazards. The targets are
$(r,j,t)$ over every regimen and cause. Repeat:

1. Build $h$.
2. Fit $\epsilon\in\mathbb R^{RJ}$ by Newton on the at-risk rows, with the current logits as the
   offset.
3. Update every level and unit.
4. Stop when the shipped relative score is at most `tol`, or at `max_iter`. A stop at `max_iter`
   sets `converged=False` and raises a `ConvergenceWarning`, as shipped.

Report that horizon's levels. The next horizon restarts from the initial hazards (`survtmle` refits
per `t0`).

### 2.5 Part (b)

The targets are every $(r,j,t)$ over the reported horizons: all grid times with `horizons=None`, as
`tmle3`'s `target_times` does. $\Sigma$ is computed once, at the initial fit.
$\sigma^2_{\text{floor}}$ is a named constant for a target whose variance is zero. Each step does
four things:

1. Propose the logits plus `step_size` times $(\Sigma^{-1}s/\lVert s\rVert_\Sigma)^\top h$.
2. Accept the step if $\lVert s\rVert_\Sigma$ does not rise.
3. Otherwise halve the step, and stop at $10^{-14}$.
4. Stop when the shipped relative score reaches `tol`.

The accepted $\Sigma$-norm trace is exactly non-increasing. The log-likelihood is non-decreasing to
within a named tolerance: a finite Euler step carries an $O(dx^2)$ term (F5).

### 2.6 Part (c)

For each regimen and cause, project the reported levels and both curve band limits with unit-weight
PAVA in horizon order. PAVA preserves order, so the projected estimate lies inside the projected
band. A contrast at a horizon is a difference or ratio of projected levels; it keeps the shipped IC
arithmetic and the shipped band. The `all_reported` band then covers whenever the unprojected band
covers, at every $n$ (Theorem 1 (iv) for each curve; the contrasts do not change). The fit records
which horizons moved and by how much. On a one-step fit, or with one reported horizon, the
projection is the identity, bit for bit.

### 2.7 Competing risks

The cause order is the declared order of `causes=`. Study H uses codes 1 then 2, the `survtmle`
sorted order. The initial decomposition depends on the order; the targeted fit solves the same
equations in any order. On a hazard fit, `incidence_total()` equals $1-$ all-cause survival to
`rtol=1e-12`, and its docstring says so.

### 2.8 Weights, clusters, cross-fitting, policies

| surface | (a), (b) | (c) | evidence |
| --- | --- | --- | --- |
| `weights=` | weighted regressions, fluctuation and plug-in (the tilted law) | reads the weighted levels | exact weighted law; study C weighted cells, both algorithms |
| `id=` | cluster-summed ICs, shipped statuses | unchanged | study C clustered cells, both algorithms (25 clusters of 80, X13) |
| `n_folds > 1` | 2.3, Q6 | unchanged | study X |
| F1 policy, known rule, three arms | the $q$ matrix | unchanged | exact policy law; study C S3 cell |
| `msm=` | refused (H5) | refused (H5) | pre-fit test |
| bootstrap | diagnostic print | diagnostic print | none |

### 2.9 Refusals (pre-fit; the messages are starting text for the STE review)

| id | trigger | type | message |
| --- | --- | --- | --- |
| H1 | `survival_model="hazard"` on a design with a treatment at more than one node | `ValueError` | `"survival_model='hazard' is built for one baseline treatment held over every node, and this design declares a treatment at {k} nodes. Hazard targeting for a treatment at several nodes is not built. LTMLE with survival_model='iterated_mean' estimates this curve, and isotonic=True makes it monotone. If one baseline treatment is held over every node, declare treatment='A'"`. `scope-and-refusals.md` records that a static arm or a rule at several nodes, without post-baseline covariates, qualifies as an indicator reduction (the composite "uncensored and on regime through $k$"), and that it is not built (F8) |
| H2 | `survival_model="hazard"` with `time_varying=` | `ValueError` | `"survival_model='hazard' models the event and censoring hazards given the baseline treatment and the baseline covariates. This fit declares covariates measured after baseline ({names}), and hazard targeting with such covariates is not built: it needs a model and a fluctuation of each later covariate. LTMLE with survival_model='iterated_mean' adjusts for them, and isotonic=True makes its curve monotone"` |
| H3 | `survival_model="hazard"` or `isotonic=True` on an end-of-study outcome | `ValueError` | hazard: `"survival_model='hazard' needs an event indicator at every node, and this fit declares one end-of-study outcome. A hazard is the chance of the event at a node among the units still at risk, so an outcome measured once has none"`; isotonic: `"isotonic=True makes a curve over the horizons monotone, and an end-of-study fit reports one horizon"` |
| H4 | `targeting="one_step"` with `survival_model="iterated_mean"` | `ValueError` | `"targeting='one_step' requires survival_model='hazard'. The one-step walk updates one set of hazards toward the score equations of every horizon together (Cai and van der Laan 2020); a one-step update of the iterated-mean recursion is not built. Set survival_model='hazard' on a baseline-treatment survival design, or keep targeting='iterative' and set isotonic=True for a monotone curve"` |
| H5 | `msm=` with `survival_model="hazard"` or `isotonic=True` | `ValueError` | `"msm= with {option} is not built. A working model reports coefficients over regimen and horizon cells. Fit msm= with survival_model='iterated_mean' and isotonic=False, or report the curve and take contrasts"` |
| H6 | `pseudo_learner` with `survival_model="hazard"` | `ValueError` | `"pseudo_learner= is not used with survival_model='hazard'. A hazard fit regresses the event indicator at each node and fits no pseudo-outcome. Pass the hazard learner as outcome_learner="` |
| H7 | an X12 MTP regimen with `survival_model="hazard"` | `ValueError` | `"regimen {label!r} is a modified treatment policy, and survival_model='hazard' does not support one. Its plug-in evaluates the event and censoring hazards at the shifted dose, and that construction is not built. Use survival_model='iterated_mean', which supports a modified treatment policy at baseline"` |
| H8 | `targeting` not one of the two values; `step_size` not positive and finite | `ValueError` | `"targeting must be 'iterative' or 'one_step'; got {v!r}"`; `"step_size must be a positive finite number; got {v!r}"`. `step_size` under `"iterative"` is accepted, as on point `TMLE` |
| H9 | `survival_model="hazard"` with `q_bounds` | the shipped binary-outcome refusal | unchanged |
| H10 | `survival_model="hazard"` or `isotonic=True` on a point-treatment functional | `MethodConfigurationError` | `"survival_model= and isotonic= apply to a survival curve over time nodes, and a point-treatment functional has no curve. Remove them, or declare a longitudinal or TimeToEvent design"` |
| H11 (new, F8) | `survival_model="hazard"` with a treatment that is not categorical (a continuous or dose node, X12 storage) | `ValueError` | `"survival_model='hazard' needs a categorical baseline treatment, and treatment {name!r} is continuous. The hazard plug-in would need the treatment density at every dose, and that construction is not built. Use survival_model='iterated_mean'"`. Checked before H7 |

The orchestrator decided that H1, H4, H5, H7 and H11 get no roadmap row. Each message names the
supported route. The shipped refusals and X13's R1-R11 stay. `scope-and-refusals.md` lists H1-H11.

### 2.10 Files touched

`longitudinal/{hazard.py (new), estimator.py, sequential.py, data.py, __init__.py}`, X4's `SDR`
module, `_typing.py`, `methods.py`, `study.py`, `validation/longitudinal.py`, the inference-status
registry, `datasets/survival_point.py` (the `hazard_scale` knob), `docs/architecture-invariants.md`,
and the tests and docs below.

### 2.11 Architecture invariants (new rules)

1. Hazard targeting requires a held baseline decision over a categorical treatment and no
   post-baseline covariate. It refuses before any learner otherwise.
2. A one-step hazard fit's levels are monotone in floating point for every regimen and cause. Every
   horizon's plug-in mean is one vectorised reduction. A test pins the monotonicity with no
   tolerance.
3. The isotonic projection moves the levels and the curve band limits only. The critical value and
   the SEs never move. Contrasts are re-derived from the projected levels and keep the shipped band
   (F2).

---

## 3. Evidence

### 3.1 Exact-law tests

Laws: X13's `tests/discrete_law_point_survival.py`, `survival_law(causes=1|2)` without `L2`. The law
has three arms, every probability is a multiple of 1/4, and `N` rows realise it exactly. Add a
weighted variant and a known-policy variant if X13 did not.

| test | assertion |
| --- | --- |
| E1 saturated oracle | (a) and (b) with cell learners: estimate = g-formula to 1e-12 (rtol 1e-12 in CI) |
| E2 IC = Gateaux derivative | every parameter, (a) and (b), one and two causes (X13 complex-step machinery) |
| E3 double-robust witness | exact $g$ and $G$, hazards fitted on $A$ only: the targeted estimate equals the truth to solver tolerance, and the initial plug-in misses it by more than $10^{-2}$ |
| E4 scores solved | (b): every target's shipped relative score $\le$ `tol`; (a): every target at its own horizon |
| E5 one hazard, every level | (b): the levels recomputed from the final hazard equal the reported levels; (a): horizon $t$'s hazard reproduces only level $t$ (a nonzero difference elsewhere) |
| E6 competing identity | $\sum_j\psi_{r,j}(t)=1-\psi_{r,S}(t)$ at `rtol=1e-12`, (a) and (b) (F7) |
| E7 policy and rule | a point-mass policy equals the static arm bit for bit; a stochastic policy passes E2 and E3 |
| E8 weighted | the weighted law passes E1-E3 |
| E9 isotonic identities | no violation: bit-identical to the unprojected fit; one-step fit and one horizon: identity; the projection equals a hand PAVA; `lmtp`'s `isotonic_projection` arithmetic is transcribed **over all grid times** (`gpava` with unit weights on $1-$estimate, EIF kept); ICs and SEs bit-identical before and after |
| E9b band property (F2) | deterministic, over random vectors and random monotone truths: the projected band covers every vector the unprojected band covers, contains the projected estimate, and has average and maximal width no larger |
| E10 replay | a replay at the fitted bound is bit-identical, (a) and (b) |
| E11 walk trace (F5) | the accepted $\Sigma$-norm trace is exactly non-increasing; the log-likelihood is non-decreasing to a named tolerance; the reported iterate is the last accepted one; $\Sigma$ equals its initial-fit value |

### 3.2 Witnesses and mutation controls

Every control is a monkeypatch; no source file is mutated. Mutation runs never share a worktree.

| id | component | witness, or mutation that must fail |
| --- | --- | --- |
| W1 | monotone where per-horizon targeting is not | a seeded S-mono sample with the declared S-mono learners **[A2: search seeds, pin one]**. The learners use no RNG, so Linux CI reproduces the sample (F7). The `"iterated_mean"` curve and the (a) curve each decrease somewhere by more than a named floor ($10^{-6}$). The (b) curve has `np.diff >= 0` with no tolerance for every regimen and cause. `isotonic=True` on the `"iterated_mean"` fit is monotone and equals PAVA. A seeded two-cause sample checks each cause, and the sum at `rtol=1e-12` |
| M1 | censoring index | $G_{k-1}$ for $G_k$ fails E3 |
| M2 | survival ratio | the MOSS convention fails E2 and E3 |
| M3 | other-cause term | dropping the $l\ne j$ bracket fails E3 on two causes |
| M4 | sign | flipping $h$ fails E3 and E4 |
| M5 | stale direction | $h$ frozen at the initial fit fails E4 |
| M6 | last horizon only | targeting only the largest horizon fails E4 |
| M7 | weights | dropping weights from the fluctuation fails E8 |
| M8 | policy weight | $1\{A=a\}/g$ for $q/g$ fails E7 |
| M9 | arm levels | updating the observed rows only fails E3 |
| M10 | isotonic leaks into the IC | recomputing the IC from projected levels fails E9 |
| M11 | third-arm map | fails E1 |
| M12 | competing order | swapping the cause order changes the initial fit and leaves E3 exact (positive control) |
| M13 (F2) | centred band | building the isotonic band as the projected estimate $\pm c\hat\sigma$ fails E9b |
| M14 (F5) | moving metric | re-estimating $\Sigma$ at every step fails E11 |
| M15 (F7) | clip, then renormalise | clipping each $\lambda_l$ and renormalising fails a pinned $\sum_l\lambda_l<1$ check at the bound |

One test per refusal, H1-H11, pins the type and the message before any learner runs.

### 3.3 Fast-suite modules

- `test_hazard_survival_law.py` (E1-E8, E10, E11), `test_hazard_survival_mutations.py` (M1-M15),
  `test_survival_monotone.py` (W1), `test_isotonic_projection.py` (E9, E9b, M10, M13; `LTMLE` and
  `SDR`), `test_hazard_refusals.py` (H1-H11).
- `e2e/test_hazard_survival.py`: the `TimeToEvent` study path, three arms, two causes, weights,
  clusters, `n_folds=2`, a policy, replay, the bootstrap diagnostic, `summary()`, nuisance rows,
  `save`/`load`.
- A test that `make_point_survival(hazard_scale=None)` leaves X13's draws bit-identical, and that the
  knob enters `point_survival_truth`, `efficiency_sd` and the discrete law (F11).
- `SDR` parity without a run (F9). If X4's runner commits `lmtp_survival`'s pre-isotonic per-horizon
  estimates beside its post-isotonic output, the fast tier applies the transcribed `gpava` to the
  pre-isotonic rows and compares the result with the post-isotonic output. **[A1: read what X4
  commits.]** If X4 commits only the raw rows, E9's transcription stands alone.
- The three study-gate modules (design numbers, R-input transcription).
- Post-run check P1, which reads the committed rows. Every one-step replicate curve in study C is
  monotone with no tolerance. The S-mono `"iterated_mean"` rows show the declared violation share.
- Additions to `test_contrast_conveniences.py` and to the capability-row sweep.

### 3.4 Comparators

| comparator | use |
| --- | --- |
| `survtmle` 1.1.1 `method = "hazard"` | **study H**, on the X13 image and runner (`method=` argument). Per replicate: one call per reported `t0`, with `tol = 1/sqrt(n)` and `maxIter = 10` (the exported defaults) **passed explicitly** (F4); `gtol = 1e-3`; `glm.trt = "W1 + W2"`; `glm.ctime` with X13's numeric indicators; `glm.ftime` with per-node interactions. A fallback to an explicit `tol = 1/n`, if A2 shows it is needed, is decided before the declaration. The initial plug-in comes from a second call with `tol = Inf`: the loop `while (any(abs(meanIC) > tol) & ct <= maxIter)` never runs, so `est` is the initial fit's plug-in. `Gcomp` does not apply, because `survtmle` does not pass it to `hazard_tmle`. The runner wraps each call in `withCallingHandlers`, not `suppressWarnings`, and counts the "Fluctuation convergence failure" warnings per replicate. It records the final `meanIC`, and convergence as `all(abs(meanIC) <= tol)`; `survtmle` returns no iteration count. Declared unmatched settings: the cause-at-a-time $(1-\lambda_{\neg j})$-scaled logistic against the joint multinomial fluctuation; `gtol = 1e-3`; the `l_j`/`u_j` bound machinery (inactive at `bounds = NULL`); the stopping rule. **A2 records** the smoke's mean $\lvert$`meanIC`$\rvert$/SE. Above 0.05, the implementer reports to the orchestrator before the declaration and does not change the setting alone |
| `tmle3` `tmle_survival` at `ed72f8a` | **study C**. A new image, `tests/canonical/tmle3_survival/Dockerfile` (F3), has the rocker digest and the `tmle3`/`sl3` pins of `tests/canonical/tmle3/Dockerfile`, plus glmnet pinned by version (`remotes::install_version`; the version and its CRAN tarball sha256 are recorded) **[A2]**. The existing `tmle3` Dockerfile is not edited: its hash is gated for another study. A new runner, `tests/canonical/tmle3_survival/run_study.R`, has a gated hash and a provenance row. It defines `tmle3_Update_survival_repaired`, a subclass whose `fit_submodel` fixes two R-level defects and nothing else: the vector test becomes `if (length(fit_lambda) == 1)`, and the retry assigns `lambda.min.ratio`, so a retry changes the fit. The repair is a declared unmatched setting; `tmle3` itself is not patched. The runner asserts `requireNamespace("glmnet")` and captures printed errors (`capture.output`/`withCallingHandlers`). It records, per replicate, the steps with a nonzero $\epsilon$, the final $\max\lvert P_nD\rvert$ against $1/n$, and whether `maxit` bound. **A replicate with no nonzero step and an unsolved score fails the run.** Settings: `cvtmle = FALSE`, `fit_method = "l2"`, `convergence_type = "sample_size"`. `delta_epsilon` and `maxit` are fixed on the smoke so that `maxit x delta_epsilon` exceeds the $\epsilon$ travel the misspecified designs need, and the smoke checks this. One spec runs per arm; the contrast comes from the per-id IC difference. The SE comes from the per-id IC and is compared with `fit$summary` **[A2]**. The runner asserts that `1:max(T_tilde)` equals the declared grid. The hazard learner is per node (`Lrnr_stratified` on `t`, or a `Lrnr_glm` formula **[A2]**). `A_c` uses a learner stratified by `t`, because administrative censoring at $K$ would contaminate a pooled censoring fit. A2 quantifies the conventions on 200 probe replicates at an unpublished offset: `A_c` fitted on rows that include the failure row; the `pN` bound 0.005; the `LF` bounds 0.025; the at-risk rows of the submodel. If the probe's mean paired difference exceeds 0.05 SD, the pairing stays on the correctly specified hazard design and the convention becomes a declared unmatched setting; this is fixed before the declaration. **A non-converged comparator replicate** (an unsolved score with at least one nonzero step) stays in the paired rows. The manifest counts it, and the evidence page reports it. This rule is declared before the run |
| MOSS 1.2.0 (`1e7793ac`) | **not paired** (Q2; the reviewer confirmed the reading). M2 encodes its convention. In A2, MOSS runs once on one S1 replicate to confirm the reading; the run is throwaway and not committed |
| `lmtp` 1.5.4 `lmtp_survival` | `isotonic_projection` is transcribed over all grid times (E9); the X4 fixture route (3.3) |
| `concrete` | X6 |

### 3.5 Registered studies

**Laws.** `make_point_survival` from X13, plus one knob, `hazard_scale={node: kappa}`, which
multiplies the all-cause hazard at one node. The knob enters `point_survival_truth`, `efficiency_sd`
and the discrete law. With the default `None`, X13's draws stay bit-identical, and a test pins this.

| id | law | horizons |
| --- | --- | --- |
| S1 | X13 S1: survival, binary, $K=5$ | 1-5 |
| S2 | X13 S2: two causes, $K=4$ | 1-4 |
| S3 | X13 three-arm law without $L_t$; regimens arm 0, arm 1, the rule $d(W)=1\{W_1=1\}$, an F1 policy | 1-3 |
| S-mono | S1 with `hazard_scale={3: kappa}`, $\kappa$ fixed by the rule below | 1-5 |
| M-node | the `canonical-ltmle-survival` law: a treatment at two nodes, `L2`, the regimens never, always and the dynamic rule (F9) | 1-2 |
| S-sdr | X4's survival law and learners for `SDR` (F9) **[A1: read X4's merged study]** | X4's |

**S-mono deterministic rule (F1).** The design test applies this rule once, before the declaration
commit. No parameter moves after a prediction is seen.

1. Declare the S-mono learners first. The hazard and outcome learners are a misspecified GLM (main
   terms in $A$ and $W_1$ only, per node). The treatment and censoring learners are correct cell
   fits. The `"iterated_mean"` fit uses the same misspecified outcome and pseudo learners.
2. For a candidate $\kappa$, compute $\sigma_\Delta$ from the IC of the `"iterated_mean"` estimator
   at the **population limits of the declared learners**. The misspecified regressions are fitted
   on the enumerated support with its probability weights. Then
   $\sigma_\Delta=\operatorname{sd}(D_3-D_2)$ for arm 1 between horizons 2 and 3, and
   $p(\kappa)=\Phi(-\Delta(\kappa)\sqrt n/\sigma_\Delta(\kappa))$ at $n=2{,}000$.
3. Set $\kappa$ to the root of $p(\kappa)=0.275$, the window midpoint, found by bisection on
   $(0,1]$.
4. The design test asserts $p(\kappa)\in[0.20,0.35]$ **and** at least 15 expected observed arm-1
   events at node 3 (and the same for arm 0). If no $\kappa$ meets both, the implementer reports to
   the orchestrator before the declaration. The law is never redesigned to make a cell pass.
5. The isotonic prediction is a Monte Carlo run of PAVA over **all five** horizons, applied to
   $N(\psi,\hat\Sigma/n)$, with $\hat\Sigma$ from the same limit ICs. It gives the expected SD
   ratio, coverage and binding share of the isotonic cells, and the expected joint coverage of the
   projected-limits band. These numbers are published as the cells' expected values. A prediction
   outside its calibration band puts that cell under `X14-finite-sample` before the run.
6. The expected coverage of every S-mono calibration cell under the misspecified learners also
   comes from the limit ICs. The IC variance can be conservative when $g$ is right and $Q$ is
   wrong. A predicted over-coverage that the calibration family would fail is routed by the
   pre-declared policy.

**Truth.** Exact sums (`point_survival_truth`); the shipped truth for M-node; X4's truth for S-sdr.
The efficiency SDs come from `efficiency_sd`.

**Seeds.** H 20261070 (property stream 2026107001), C 20261071 (2026107101), X 20261072
(2026107201). The reviewer confirmed that no study or plan uses them; the implementer re-checks
before the declaration. Smoke runs use an offset that is never published.

**Study H `point-survival-hazard`** (ordinary, `reporting`, paired with `survtmle` hazard). Method:
`survival_model="hazard"`, `targeting="iterative"`, `n_folds=1`. Primary (paired): S1 risks and
contrasts at $\{1,3,5\}$, and S2 incidences and contrasts at $\{2,4\}$, at $n=2{,}000$ with 1,600
replicates. Properties (registry `Margins` unchanged):

| family | cells | replicates |
| --- | --- | --- |
| `interval_calibration` | S1 `ate @ t=5`, with the noise and shrunken-SE controls | 9,600 |
| `interval_calibration` | S2 `cif @ t=4` | 1,600 |
| `double_robustness` | both correct, mechanism correct, hazards correct, both wrong (control) | 4 x 1,200 |
| `targeting_necessity` | targeted against the untargeted plug-in | 2 x 1,200 |
| `root_n_and_efficiency`, `root_n_rate` | $n$ = 1,000, 2,000 and 8,000 | 800 each |
| `power` | S1 `ate @ t=5` | 800, at the design-test $n$ |
| `simultaneous_coverage` | the `all_reported` band and the pointwise joint control, from the calibration fits | - |

**Study C `point-survival-curve`** (ordinary, `reporting`, paired with `tmle3`). Method:
`survival_model="hazard"`, `targeting="one_step"`, `n_folds=1`. Primary (paired): S1 risk curves of
both arms at 1-5 and the five contrasts, at $n=2{,}000$ with 1,600 replicates. Properties:

| family | cells | replicates |
| --- | --- | --- |
| `interval_calibration` | S1 `ate @ t=5`, with both controls | 9,600 |
| `simultaneous_coverage` | `curve_arm1__simultaneous_band`, `curve_arm0__simultaneous_band`, `all_reported`, the pointwise joint controls | from the 9,600 |
| `interval_calibration` | S2 `cif @ t=4`; S3 rule and policy at $t=3$; S1 weighted (weight $1+W_1/2$); S-mono `risk @ t=3` (one step) | 1,600 each |
| `interval_calibration` | part (a): S1 weighted; S-mono `risk @ t=3` | 1,600 each |
| `interval_calibration` (isotonic, F9) | S-mono `risk @ t=3`, `"iterated_mean"` + `isotonic=True`; M-node `risk_regimen[always @ t=2]`, `"iterated_mean"` + `isotonic=True`; S-sdr at X4's reported horizon, `SDR(isotonic=True)`. Each cell reports its binding share | 1,600 each |
| `simultaneous_coverage` (isotonic, F2) | `curve_arm1__simultaneous_band` on the S-mono isotonic fit (projected limits) | from that cell's 1,600 |
| `clustered_inference` | S1, 25 clusters of 80 (X13), one step and part (a) | 1,600 each |
| `double_robustness` | as in study H | 4 x 1,200 |
| `targeting_necessity` | as in study H | 2 x 1,200 |
| `root_n_and_efficiency`, `root_n_rate` | 1,000, 2,000 and 8,000 | 800 each |
| `power` | S1 `ate @ t=5` | 800 |

The S-mono `"iterated_mean"` fits without the projection use the same draws as the isotonic cell.
They are stored as diagnostic rows for P1 and the W1 window.

**Study X `point-survival-curve-crossfit`** (`reporting`, properties only, empty equivalence file),
`n_folds=5`:

- one step on S1: `interval_calibration` (9,600), `double_robustness` (4 x 1,200), the two curve
  bands and `all_reported`;
- part (a) on S1: `interval_calibration` (1,600);
- one step on S2: `interval_calibration` (1,600).

**Paired rules** (the X13 harness):

- the mean paired difference stays within 0.15 SD;
- the RMSE ratio is at most 1.10;
- the SE ratio passes the sanity check;
- both sides pass the targeting witness.

**Monte Carlo error.** The coverage SE is 0.0054 at 1,600 replicates and 0.0022 at 9,600. The bias
intervals are the shipped 99% intervals.

**Power sizing.** Each design test computes the exact power of the two-sided 5% test of S1
`ate @ t=5` at the declared $n$, from the exact contrast and the efficiency SD. It asserts at least
0.80 before the declaration. The search starts at $n=2{,}000$ and copies no sibling's $n$. Each
control (`both_wrong`, `untargeted`) takes its exact asymptotic bias from the population fit of its
learner on the support. The design test asserts that the power to clear the margin is at least 0.80
at the control's replicate count. The S-mono rule's assertions sit in the same test.

**Failure rule.** A raised exception in a fit fails the run. A walk that stops short is data: the
manifest counts it, and the evidence page reports it. The smoke must show no non-converged fit at
200 replicates per scenario. Otherwise the step settings are re-declared before the declaration. The
comparator rules of 3.4 apply to the R side.

**Red-cell policy.** The policy is written in the module docstrings and the progress file before any
run. Every study is `reporting`.

| red cell | owner |
| --- | --- |
| a band cell | `band-finite-sample`, **only if** the shortfall-reading diagnostic of `tests/unit/test_band_shortfall_reading.py` reproduces for the cell: the oracle band at the design critical value also falls short, and the pointwise calibration of the same parameters sits near the lower edge. Otherwise `X14-finite-sample` (F10) |
| a clustered cell | `F28` |
| a paired row whose reading names a comparator convention of 3.4 | the new `X14-comparator-conventions`, which closes when a re-declared paired cell passes |
| any other red cell, including a cell pre-declared from the S-mono prediction and the S-mono violation window | the new `X14-finite-sample`, which closes when a re-declared cell passes (law, size or bounds declared before its run) |

No re-run uses more replicates, wider margins or a new law.

**Budget.** The figures are declared now; the smoke measurement replaces them. They were
re-estimated after the F1 and F9 cells.

| study | Python CPU-h | R CPU-h |
| --- | --- | --- |
| H | about 4 | about 5 |
| C | about 11 (about 43k fits, including the three isotonic cells) | about 9 |
| X | about 8 | - |
| total | about 23 | about 14 |

Replacement rule (X13): a smoke runs at 20 replicates per cell, and its time x declared replicates
x 1.25 goes in the progress file. A study above 1.5 times its estimate is reported before the run.
Replicates are never cut after the declaration. The Python and R phases never run at the same time.
The fast suite never runs beside a study. While a study runs, probes stay under n = 8,000 and
4 GB.

---

## 4. Ordered checklist

1. After X4 merges: run `git merge origin/main`, assert that `cleverly.__file__` is under the
   worktree (worktree venv), and run a baseline fast suite.
2. Run the A-steps, and record each one in `X14-progress.md`:
   - A1: re-read the merged held design, `fit_mechanism`, `RegimenFit` and its readers, X4's `SDR`
     result type and committed survival rows, the F1 node-1 policy storage, the X12 continuous
     storage (H11's predicate), the inference-status registry, and
     `_REFUSED`/`refuse_unsupported`. List every site.
   - A2: every **[A2]** item: censoring at every level; SciPy isotonic; the `survtmle` smoke at the
     exported defaults (`meanIC`/SE, failure-warning counts); the `tmle3_survival` image (glmnet
     pin, the repaired subclass, learner form, SE, `maxit x delta_epsilon`, the 200-replicate
     convention probe); the MOSS throwaway; the W1 seeds.
   - A3: time one fit per scenario and method.
   - A4: compute the design numbers: power, control biases, the S-mono rule and its predictions.
3. Build `hazard.py` and its integration (2.2-2.5, 2.7, 2.8), and the refusals H1-H11.
4. Build the isotonic projection, with projected band limits, on `LTMLE` and `SDR` (2.6).
5. Build the method layer (`ModelSpec.survival_model`, `Targeting.isotonic`), `study.py`, the
   capability rows, the inference-status kinds, the summary and nuisance rows, and replay.
6. Write the tests of 3.1-3.3. Run ruff, mypy and the fast suite.
7. Build studies H, C and X: the `survtmle` call, the `tmle3_survival` image and runner with their
   provenance rows, the `StudyRecord`s after X13's, the seeds and the design tests. Run the smoke,
   then apply the budget rule.
8. Write the docs under the STE rules and the documentation procedure:
   - `technical-reference/longitudinal-tmle.md`: a hazard section (the 1.3 contract, the
     algorithms, monotonicity and its floating-point condition, the inherited conditions, the
     isotonic rule with the projected band and (vi));
   - `user-guide/longitudinal.md`, with examples that use explicit learners;
   - `evidence.md` (three rows) and `technical-reference/index.md`;
   - three method-evidence pages, and an update of `ordinary-survival-curve-longitudinal-tmle.md`;
   - `scope-and-refusals.md` (H1-H11, with the H1 note that the extension qualifies but is not
     built);
   - `references.md`: Moore and van der Laan (2009); Cai and van der Laan (2020), cited as
     arXiv:1802.09479v3 with its locators; Rytgaard and van der Laan (2024); Westling, van der Laan
     and Carone (2020), re-mapped to the EJS PDF (Q9);
   - `method-benchmarking.md`, the survival comparator survey: `survtmle` hazard and its settings,
     `tmle3_survival` and the repair, MOSS with its file locators, `lmtp_survival`;
   - `architecture-invariants.md` (2.11) and the API pages (`LTMLE`, `SDR`, `ModelSpec`,
     `Targeting`).

   Add no notebook.
9. Edit the roadmap:
   - delete the X14 grid row and section;
   - X6: drop X14 from the dependency cell, and link the shipped hazard targeting in the text;
   - X22: add a part for pooled-over-time hazard and censoring regressions (`survtmle`, MOSS,
     `tmle3`), and note that its `survtmle` `bounds=` part covers `method = "hazard"`;
   - add no row for H1, H4, H5, H7 or H11 (orchestrator decision; F11);
   - add red-cell owners only for red cells, by the F10 rule;
   - grep `X14` and `#x14-`, and fix each hit, following the X27 and F1 precedent.
10. Run `python -m tests.prose`, judge each finding, run `--update`, and record each `accepted:`
    reason. Then run `nox -s docs`, ruff over the tree, mypy and the fast suite.
11. Push `agent/beta-x14`. Record the red-cell policy, the comparator non-convergence rule and the
    budget in the progress file. Run H, then C, then X.
12. Post-run: run P1, quote `claims.py`, update the red-cell ledger, run the fast suite, and write
    the PR body. Merge `origin/main` first, and confirm that the PR is MERGEABLE.

## 5. Risks and open questions, with decisions

| id | question or risk | decision |
| --- | --- | --- |
| Q1 | names | `survival_model: {"iterated_mean","hazard"}` on `ModelSpec`, plus `targeting`, `step_size` and `isotonic` (F12, decided) |
| Q2 | MOSS pairing | not paired: the reviewer confirmed the convention defect, and M2 encodes it |
| Q3 | part (c) | included; the F9 cells license it for the multi-node and `SDR` uses |
| Q4 | MTPs, continuous doses, and multi-node static arms under the hazard model | refused (H7, H11, H1), with messages that name the iterated-mean route; no roadmap row (orchestrator) |
| Q5 | `tmle3` conventions and updater defects | a separate image with glmnet; the repaired subclass in the runner; a replicate whose updater never moved fails the run; A2 quantifies the conventions on probe draws before the declaration |
| Q6 | cross-fitted (a) and (b) | supported as a natural extension, measured by study X. `references.md` line 467 says "no source read" for point one-step with cross-fitting. That row is unchanged, and the orchestrator is told |
| Q7 | walk metric and stop | the fixed initial-fit $\Sigma$ (Remark 2), and the shipped relative score for the stop (F5, F6) |
| Q8 | per-node or pooled hazards | per node; pooled goes to X22; the grid docstrings warn about sparse nodes |
| Q9 | preprint locators | Westling: fetch the EJS PDF and re-map before the docs (Project Euclid blocked the planner's download). Rytgaard: check for an open copy, else cite arXiv v2 explicitly. Cai: cite arXiv:1802.09479v3 explicitly. Moore: check the PMC equation numbers against the journal version |
| Q10 | RM36 `band-finite-sample` | X14 does not close it. Its law refuses (a) and (b) by H1 and H2. Part (c) changes no SE and no critical value, and the cell includes contrasts. A new X14 band cell joins the owner only under the F10 rule |
| R1 | walk cost | A3 times it; above 1.5 times the budget, report before the run |
| R2 | S-mono feasibility | the rule can find no $\kappa$ that meets both assertions. Then report before the declaration (F1 step 4) |
| R3 | `survtmle` at `tol = 1/sqrt(n)` | a loose stop can move the paired differences. A2 measures it and reports above 0.05 SD; no setting changes without the orchestrator |
| R4 | merge drift | A1 re-reads every site; no line number in this plan is binding |

## 6. Review disposition

| finding | disposition |
| --- | --- |
| F1 (high) | adopted: the deterministic S-mono rule (learners first; $\sigma_\Delta$ from the limit ICs; the midpoint root; the window and event-count assertions; PAVA Monte Carlo over all horizons; published predictions; pre-declared routing; declared expected coverage). The old R2 is replaced |
| F2 (high) | adopted: projected curve band limits; contrasts keep the shipped band; centred pointwise intervals under strict increase only; 1.3 (vi) rewritten; invariant 3; E9b; M13; the S-mono isotonic band cell |
| F3 (high) | adopted: `tests/canonical/tmle3_survival/Dockerfile` with glmnet pinned, and the existing image untouched; the runner-side repaired subclass (the vector `if` and the retry argument), with `tmle3` itself unpatched; the glmnet assertion; error capture; per-replicate move and score records; the no-move failure rule; a declared non-convergence rule; the `maxit x delta_epsilon` smoke check; the grid assertion; `A_c` stratified by `t` |
| F4 (medium-high) | adopted, with the orchestrator's choice of the exported defaults `tol = 1/sqrt(n)` and `maxIter = 10`, passed explicitly; an explicit `1/n` fallback; failures counted with `withCallingHandlers`; convergence read from `meanIC`; the reason for the `tol = Inf` call; `Gcomp` does not apply; `gtol` declared. R3 records the measurement |
| F5 (medium) | adopted: a fixed initial $\Sigma$ stored in `HazardFit`; the last iterate reported; E11 rewritten; M14 |
| F6 (medium) | adopted: the shipped `score_scale`/`relative_score` for the stop, the reported score and `converged`; $\Sigma$ only for the direction |
| F7 (medium) | adopted: the vectorised-reduction condition; `rtol=1e-12` for the sums; the softmax-logit clip rule; M15; the W1 floor and RNG-free learners |
| F8 (medium) | adopted: H1 refuses with a corrected message that names the route (option (ii), orchestrator), and `scope-and-refusals.md` records that the extension qualifies but is not built; H2, H4 and H5 say "not built"; H8 accepts `step_size` under `"iterative"`; the new H11 refuses a continuous treatment |
| F9 (medium) | adopted: the isotonic band inherits the unprojected license through Theorem 1 (iv) and E9b; isotonic cells on M-node and S-sdr, with binding shares; the X4 fixture route |
| F10 (medium) | adopted: band routing depends on the shortfall diagnostic |
| F11 (low) | adopted: the Q4 row is deleted; the Q9 actions; the knob enters the truth, the bounds and the discrete law, with a bit-identity test; the all-grid-times difference is documented, and E9 is transcribed over all grid times; the budget is re-estimated |
| F12 | adopted: `survival_model`, as named |

No finding is rejected.

## Orchestrator note (2026-10-08): linear-remainder check

Before implementation, check every interval this plan ships against the linear-remainder pattern
in AGENT-BRIEF.md ("Check every interval against the linear-remainder pattern") and
LINEAR-REMAINDER-AUDIT.md. Record the result in the progress file. If an interval is exposed, stop
and report before implementing it.
