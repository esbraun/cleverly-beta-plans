# X4 plan: sequentially doubly robust (SDR) longitudinal estimation

**Revision 2 (2026-10-06).** Adopts all 15 findings of `X4-plan-review.md` and the orchestrator's
decisions (none rejected). **Section 6 is binding and supersedes conflicting text in sections 1-5**;
superseded rows are marked. Section 7 is the review disposition. Revision 1 is saved as
`_x4_plan_rev1.md`. Implementation starts after X30 merges.

Revision 1 (2026-10-06). Planner: opus. Worktree (read-only for the planner):
`C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x4`, branch `agent/beta-x4`, at `origin/main`
d7727727 (PR #268, F1, merged). In flight before X4, in order: X12 (MTPs, under remediation, branch
`agent/beta-x12` at d5166f32), X13, X15, X17, X29, X16, X30. X4 starts by merging `origin/main`
after X30 lands. Line numbers below are at d7727727 and will move; search by symbol. Items marked
**[A3]** are facts the implementer confirms in step A3 before writing code.

## 0. Sources read first-hand for this plan

| source | copy | what was read |
| --- | --- | --- |
| Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542):846-857 | journal text `_x18_diaz2.txt`; arXiv:2006.01366v4 `_x12_diaz2023_arxiv.txt` | Equation (4) ($\varphi_t$), Theorem 2 (EIF $\varphi_1-\theta$); Lemma 1 with Equations (5) and (6) (journal page 851); Section 5.2 Steps 1-4, Theorem 3, Lemma 2 (pages 852-853); Section 5.3 in full: Proposition 1, Steps 1-3, the data-dependent $\tilde m_t$ of Equation (7), Lemma 3, Lemma 4, Theorem 4, the SE sentence, the two remarks on page 854 (same rates as TMLE; no multiply robust intervals; pseudo-outcomes leave the outcome bounds, truncation mentioned). Supplement: Section 4 (proof of Lemma 1), Section 5 (proof of Lemma 3), Section 6 (proof of Theorem 3). **No printed proof of Theorem 4.** |
| Luedtke, Sofrygin, van der Laan and Carone (2017), arXiv:1705.02459v2 (2018-05-17) | `_x4_luedtke2017.pdf/.txt` (downloaded for this plan) | Definitions 1-3 (DR vs SDR, Section 2), Section 3 "Doubly robust unbiased transformations" and Algorithm 2 (the DR-transform SDR estimator; transforms "do not necessarily obey the bounds"), Section 4 Lemma 1, Theorem 2, Remark 1 (FO.t equals OR.t for the transform), Section 7 simulation scenario QSDR.gSDR (LTMLE about 10 % coverage, SDR near nominal), Algorithm 1 (cross-validated iTMLE; out of scope) |
| Rotnitzky, Robins and Babino (2017), arXiv:1705.08582v1 | `_x4_rotnitzky2017.pdf/.txt` (downloaded) | Section 4.7.1 Lemma 2 (bias is a sum of K terms, each zero if either nuisance is right), Section 4.7.2 Algorithm 4 (iterated regression of multiply robust outcomes, Tchetgen Tchetgen 2009), Section 5 Algorithm 6 (cross-fit ML MR: every nuisance and the MR outcome built inside the training sample), the paragraph after Equation (72) calling the rate result a conjecture because of within-training-sample dependence, and the pointer to Section 7.5 multi-layer cross-fitting |
| `lmtp` 1.5.4 (f04a2b47) | `_x12_lmtp_src/R/` | `estimators.R::lmtp_sdr`, `sdr.R::cf_sdr`/`estimate_sdr`, `eif.R::eif`/`compute_weights`, `theta.R::theta_dr(is_sdr=TRUE)`, `density_ratios.R`, `make_folds.R`, `recombine.R`, `sl.R::run_ensemble`/`predict.lmtp_ensemble`, `utils.R::bound`/`trim`, `Task.R`, `lmtp_survival.R` head |
| Kennedy's sequential DR notes | not read | not used as a base; nothing in the contract rests on them |
| code at d7727727 | worktree | `longitudinal/sequential.py` (module docstring, `Mechanism`, `fit_mechanism`, `seed_carried`, `outcome_design`, `_fit_node_regression`, `prepare_node`, `_clever_covariate`, `_pseudo_outcome`, `_finish_regimen_fit`, `fit_regimen`, the cross-fit trio), `longitudinal/estimator.py` (`_REFUSED`, `LTMLE.__init__`/docstring, `_run_recursion`, `_inference_status`, `_estimates`, `bootstrap_design_kind`), `longitudinal/msm.py` (docstring, `_project`, `_influence`, `_cell_fit`), `msm.solve_projection`, `learners/super_learner.resolve_learner` (default regression SL has `clip=(0.0, 1.0)`), `study.py::_estimate_longitudinal`, `available_methods`, `methods.py` class list, `tests/discrete_law_longitudinal.py`, `tests/studies/crossfit_longitudinal_msm_properties.py` docstring, `tests/canonical/lmtp_crossfit_adapter.R`, `lmtp_weighted_glm_adapter.R`, `docs/roadmap.md` (X4, Eligibility, DoD, red-cell owners), `docs/references.md` Díaz entry, `docs/architecture-invariants.md` line ~500, `docs/technical-reference/longitudinal-tmle.md` Variations and cross-fitting |
| X12 branch | `cleverly-tmle-beta-x12` d5166f32, `X12-plan.md`, `X12-progress.md` | MTP numerators (`Mechanism.policy_numerators`, `RegimenFit.node_ratio`, `node_ratios()`), `lmtp_mtp_adapter.R`, S2 law and scenarios |

Planning probe (run once, not committed): `_x4_probe_witness2.py` computes longhand SDR and
ICE-TMLE on the exact law of `tests/discrete_law_longitudinal.py` (N = 8,192 rows, in sample).
Wrong outcome at node 2 = least squares on `L2` only (omits `W`); wrong mechanism at node 1 = a
constant follow probability. Results (error = estimate minus truth):

| pattern (node 1; node 2) | Lemma 4 holds | Lemma 2 holds | SDR `always` / `never` | ICE-TMLE `always` / `never` |
| --- | --- | --- | --- | --- |
| both right | yes | yes | 0 / -6e-17 | 0 / 0 |
| P_A: r wrong; r wrong | yes | yes (k = 0) | 0 / -6e-17 | 0 / 0 |
| P_B: m wrong; r wrong | yes | yes (k = 1) | 1e-16 / -6e-17 | 0 / 0 |
| P_C: m wrong; m wrong | yes | yes (k = 2) | 1e-16 / 0 | 0 / 6e-17 |
| **P_D: r wrong; m wrong** | **yes** | **no** | **1e-16 / -6e-17** | **-8.9e-3 / +2.21e-2** |
| control: right; m and r wrong | no | no | -1.79e-2 / -1.88e-2 | -1.79e-2 / -1.79e-2 |

So the SDR-only witness exists on the shipped law (ATE error of ICE-TMLE about -0.031, SDR exact).
At the study size it is too small (EIF SD of the ATE is 2.575; at n = 2,000 the bias is 0.54 SE),
so the registered SDR family uses a new law designed for separation (3.5). Power sizing on the
shipped law (3.5): $\delta = 0.15625$, $\sigma = 2.5749$.

---

## 1. Scope, contract, definition of done

### 1.1 The row

Roadmap X4 (priority 1.13): `lmtp_sdr` implements the SDR estimator of Díaz et al. (2023). It is a
second estimator over registered longitudinal targets and adds no estimand. Comparator: pinned
`lmtp` 1.5.4, no new container. Read the rate conditions first (they differ from Theorem 3's).
After X12, the SDR estimator covers continuous-dose policies and its study covers one of them.

### 1.2 Contract

| item | contract |
| --- | --- |
| base result | Díaz et al. (2023): Equation (4) $\varphi_t(z;\eta)=\sum_{s\ge t}\big(\prod_{k=t}^{s} r_k\big)\{m_{s+1}(a^d_{s+1},h_{s+1})-m_s(a_s,h_s)\}+m_t(a^d_t,h_t)$; Theorem 2 (EIF $\varphi_1-\theta$; discrete nodes, or continuous nodes under Assumption 4; $d$ does not depend on $P$), page 851; Lemma 1, Equations (5)-(6), page 851; Section 5.3, page 854: Proposition 1, Steps 1-3, Equation (7), Lemma 3, Lemma 4, Theorem 4, and the SE sentence ("the empirical variance of $\varphi_1(Z_i;\hat\eta_{j(i)})$") |
| algorithm (verbatim structure; the shipped cross-fit is 6.1, not this Step 2) | Step 1: $\varphi_{\tau+1}=Y$. Step 2, for $t=\tau..1$: compute $Y_{t+1,i}=\varphi_{t+1}(Z_i;\hat\eta_{t,j(i)})$ **for all $i$** (each row with the nuisances of the fold that holds it out); for each fold $j$ regress $Y_{t+1}$ on $(A_t,H_t)$ "using only data points $i\in T_j$". Step 3: $\hat\theta=\frac1n\sum_i\varphi_1(Z_i;\hat\eta_{j(i)})$ |
| inherited conditions (stated on the page; amended by 6.3 and 6.4) | (i) identification, Theorem 1 (Assumptions 1-3; positivity); (ii) Theorem 2's conditions; (iii) **Theorem 4 rate**: $\sum_t\lVert\hat r_t-r_t\rVert\,\lVert\check m_t-\tilde m_t\rVert=o_P(n^{-1/2})$ where $\tilde m_t=E[\varphi_{t+1}(Z;\hat\eta_t)\mid A_t,H_t]$ is the data-dependent regression of the estimated transform, **not** $m_t$ (Theorem 3 reads $\lVert\tilde m_t-m_t\rVert$, which carries every later node's error); (iv) bounded ratios $P\{r_t<c\}=P\{\hat r_t<c\}=1$ (the typeset Theorem 4 drops the "=", references.md records this); (v) cross-fitting with $J$ fixed folds; (vi) Lemma 4: consistency (no rate, no interval) when, at each $t$, either $\hat r_t$ is consistent or $\lVert\check m_t-\tilde m_t\rVert\to0$. Page 854: the SDR and TMLE need the same rates; neither gives multiply robust intervals; pseudo-outcomes and the estimate can leave the outcome range |
| steps beyond the base | (1) survival and competing risks: page 850 places $Y_t$ in $L_{t+1}$ (the shipped encoding), and a cause's incidence is the indicator reduction per cause, so the node-$t$ regression target is $Y^{(j)}_t+(1-Y_t)\varphi_{t+1}$ (the shipped `_pseudo_outcome` composition). (2) Known stochastic policies (F1) and randomized MTPs (X12): the randomizer integrated out (linearity; Section 2, page 849). (3) Observation weights: tilted law, weighted regressions, $w(\varphi_1-\theta)$ (the shipped weighting argument; chain rule with a known weight). (4) Clusters as the unit, grouped folds (X24/X25). (5) Contrasts and bands: fixed-dimension stack. (6) MSM over cells: the conditional form of Lemma 1 at $H_1$ (its proof is a recursion of conditional identities, supplement Section 4) plus the projection's stacked estimating equation (`solve_projection`), bracket $\varphi_{1,c}-m(c,V;\beta)$. (7) `g_bounds`: a fixed truncation of the estimated partial path probability, a deterministic map of $\hat r$; the conditions are read at the bounded $\hat r$ (positivity text as shipped). No other step |
| objection search (superseded, see 6.1) | Rotnitzky et al. (2017), Section 5.2.1, treat their own rate claim for in-training-sample transforms as a conjecture, and offer multi-layer cross-fitting (Section 7.5). That paper does not record Díaz's Theorem 4 as defective; it is an observation on a different algorithm (Algorithm 6). The Theorem 4 proof is unprinted (0. sources). Recorded as Q1; no step above needs a new limit theorem |
| out of scope | multiply robust intervals (page 854: not available); Luedtke's iTMLE (Algorithm 1/4); pseudo-outcome truncation (page 854 suggestion; lmtp `trim` belongs to X22(d)); monotone curves (`lmtp_survival` isotonic step belongs to X14) |

### 1.3 Definition of done

| item | how X4 meets it |
| --- | --- |
| estimand registered, both directions | no new estimand. `evidence.md` "Longitudinal estimands outside the target registry": add the SDR instruments to every longitudinal row (Gateaux SDR tests, SDR pattern witness, bilinear remainder, `longitudinal-sdr` study), and state what no instrument sees (a pseudo learner that silently projects to [0, 1]; a misspecified pattern where neither nuisance is right at some node) |
| refusals pinned | 2.10; each with a pre-fit test and a learner that raises if fitted |
| nonzero witnesses, mutation controls | 3.1-3.3 |
| architecture invariants | 2.11 |
| docs | phase F |
| checks, CI | phase H |

### 1.4 Parity table against `lmtp_sdr` (`lmtp` 1.5.4, f04a2b47)

| `lmtp` feature (locator) | after X4 | evidence |
| --- | --- | --- |
| `lmtp_sdr` end-of-study, binary or continuous `Y`, static and dynamic plans via `shifted` (`estimators.R:238`) | `SDR(regimens=...)` | S1 paired rows, `n_folds=1` exact gate |
| `cf_sdr` cross-fitting (`sdr.R`) (superseded, see 6.1/6.2) | `n_folds=K`, Section 5.3 Step 2 construction (2.4). lmtp's fold recursion composes training-row pseudo-outcomes from the fold's own in-sample predictions, which differs from Step 2's $\hat\eta_{j(i)}$ | S1 cross-fitted rows are `reporting` comparisons; M7 pins the difference |
| `mtp = TRUE` shifts on continuous or categorical nodes | X12 policies at SDR nodes | S3 paired at `n_folds=1`, same ratio array both sides |
| randomized `shift` | F1/X12 randomizer integrated | S4 via F1 proportional replication [A3 exactness] |
| `cens` | supported | S1 (censored law) |
| `outcome_type = "survival"`; `lmtp_survival(estimator = "lmtp_sdr")` | per-horizon SDR survival; no isotonic projection (X14) | S2 paired per horizon at `n_folds=1`, against raw per-horizon `lmtp_sdr` before the isotonic step [A3: lmtp's survival coding] |
| `compete` | per-cause incidence | paired through `lmtp_competing_adapter.R` helpers if `cf_sdr` accepts the task [A3]; else unpaired calibration cell |
| `weights` (lmtp regressions are unweighted; `eif`/`theta` weighted) | weighted regressions (shipped convention) | weighted cell paired through `lmtp_weighted_glm_adapter.R` (auxiliary weight column) |
| `id` | cluster-summed curve, grouped folds | e2e + clustered property cell |
| SE: `ife` sd of cluster means of `w*eif` | same curve | S1 SE columns, 1e-6 gate |
| `bounds` | `q_bounds` | pairing passes the same bounds |
| no prediction bound in SDR (`predict(fit, newdata, NULL)` sets `tol = NULL`) | no clipping at any SDR regression | M8 |
| `.trim` (per-node quantile), `k` | X22(d)/(e); pairing passes `.trim = 1`, `k = Inf` | stated on the page |
| `lmtp_contrast` | `result.contrast()`, `ate_regimen[...]` | S1 contrast rows |
| SDR + MSM | `SDR(..., msm=MSM(...))` (no comparator) | exact law T1, property cell |
| `lmtp_ipw`, `lmtp_sub` | not offered (no root-n result under ML nuisances, Section 5.1) | none |

---

## 2. Design

### 2.1 Public API (decision Q2)

A new estimator class, the codebase pattern (`TMLE`, `DRTMLE`, `CTMLE`, `LTMLE`):

```python
from cleverly.longitudinal import SDR
SDR(regimens, reference=None, horizons=None, msm=None, outcome_learner=None, pseudo_learner=None,
    treatment_learner=None, censoring_learner=None, n_folds=10, learner_folds=5,
    g_bounds=(0.01, 1.0), q_bounds=None, alpha_sig=0.05, simultaneous=True, n_multiplier=2000,
    multiplier_kind="rademacher", random_state=None, run_id=None, n_jobs=1, n_bootstrap=0,
    bootstrap_resampling="auto", **refused).fit(data, ...)   # same fit signature as LTMLE
```

- Implementation: a private base `_SequentialEstimator` holding everything `LTMLE` and `SDR`
  share (data preparation, plans, mechanism, folds, reporting, replay, bootstrap); `LTMLE` adds
  `alpha`, `max_iter`, `tol`. No silently ignored knob. `SDR` refuses `alpha`, `max_iter`, `tol`
  by name through `refuse_unsupported` with one shared text: "the SDR estimator fits no
  fluctuation, so it has no logistic shrink, iteration limit or score tolerance".
- Exports: `cleverly.longitudinal.SDR`, `cleverly.SDR`; a functional `sdr()` beside `ltmle()` with
  the same keywords (decision Q2).
- Result: the shipped `LongitudinalResult`. `LongitudinalConfig` gains
  `estimator: Literal["tmle", "sdr"]`; `describe()` and `summary()` name the estimator and cite
  Section 5.3. Parameter names are unchanged (`ey_regimen[...]`, `risk_regimen[...]`,
  `cif_regimen[...]`, `ate_regimen[...]`, `msm_regimen[...]`).
- `CausalStudy`: `SDRMethod` (`name="sdr"`) in `methods.py`, on the example spine
  (`EXAMPLE_TARGETS`: Examples + See Also). `IdentifiedEffect.available_methods()` lists `sdr`;
  available on longitudinal functionals; refused on point functionals with R4. Capability rows and
  the 30-kind sweep gain the method.

### 2.2 The recursion (single fold)

Notation as `sequential.py`: at node $t$, `trained_on` = followers through $t$; `at_risk(t)`;
$\pi_t$ the intervention density at the observed arm (1 at label/rule nodes, $q_t$ at F1 policy
nodes, the X12 numerator at MTP nodes); $p_t=g_tc_t$ the per-node mechanism at the plan's arms
(`Mechanism.treatment[t][label] * censoring[t][label]`, unbounded).

```
carried phi_{h+1} = seed_carried(...)                        # scaled Y, or 0 at a survival horizon h
for t = h .. 1:
    target_t  = _pseudo_outcome(data, phi_{t+1}, t, cause)   # Y_t^(j) + (1 - Y_t) phi_{t+1} on survival
    m_t       = regression of target_t on outcome_design(t) over trained_on(t)
                (classification at the horizon for a binary outcome; otherwise regression, clip=None)
    value_t   = m_t at the plan's arm (policy-weighted mean of per-arm predictions at a policy node)
    obs_t     = m_t at the observed arm (equals value_t at a label/rule node)
    phi_t     = value_t + sum_{s=t..h} W_{t,s} * (Z_s - obs_s)         on at_risk(t)
                with Z_s = _pseudo_outcome(data, value_{s+1}, s, cause) (value_{h+1} = seed)
                and  W_{t,s} = prod_{k=t..s} pi_k / bound(prod_{k=t..s} p_k, g_bounds) on followers
psi = weighted mean of phi_1;  influence = w * (phi_1 - psi)
```

- The node-$t$ regression target for $t<h$ is $\varphi_{t+1}$ composed with the node's event. The
  residual terms of $\varphi$ read $Z_s$ composed from the **SDR predictions** $\check m$, exactly
  Equation (4) with $Y_t\in L_{t+1}$.
- $\varphi_1$ uses $W_{1,s}$ = the shipped `clever` (`numerator / cumulative`), so
  `_finish_regimen_fit` gains an `sdr` branch: `psi = average(phi_1)`, not the plug-in mean of
  `value_1`. The steps store `targeted = initial`, `regression_target = target_t`,
  `pseudo_outcome = Z_t`, `fluctuation = None` (`SequentialStep.fluctuation: Fluctuation | None`;
  `converged` reads `None` as true), plus a new `transform: FloatArray | None` ($\varphi_t$).
- Partial products: computed per regimen from the per-node factors in $O(T^2 n)$; `g_bounds`
  bounds each partial path probability $\prod_{k=t}^s p_k$ (the shipped `CalcCumG` reading
  extended to a path that starts at $t$). At $t=1$ it is the shipped `cumulative` bit for bit.
  Without binding bounds, $\varphi_t=\text{value}_t+W_{t,t}(\varphi_{t+1}^{Z}-\text{obs}_t)$, the
  one-step recursion; a fast test asserts that identity (Q4).
- No prediction clip anywhere in the SDR path (parity with `lmtp`'s `tol = NULL`; Step 2 allows any
  regression). The default pseudo learner is `SuperLearner(task="regression", clip=None)`; the
  default regression library is checked for members that need a [0, 1] target **[A3]**. A pseudo
  learner that clips to [0, 1] is refused (R1).
- Reuse: `outcome_design`, `_fit_node_regression` (new `clip` argument, default unchanged),
  `_pseudo_outcome`, `seed_carried`, `Plan.masks`, `Plan.cumulative_numerator` (X12/F1 per-node
  numerators, **[A3]** names after X12 merges), `_check_outcome_varies`, `_require_regimen_followers`,
  `_check_policy_arm_support`.

### 2.3 What changes for each node kind

| node kind | regression | value carried | residual reads | numerator $\pi_t$ |
| --- | --- | --- | --- | --- |
| label, rule | followers, history design | prediction | same prediction | 1 |
| F1 policy | at-risk rows with positive density, arm block in the design | $\sum_a q_t(a)\,m_t(a)$ | $m_t(A_t)$ | $q_t(A_t)$ |
| X12 MTP (categorical, continuous, vector, randomized) | X12's design | X12's policy-dose prediction or branch mix | $m_t(A_t)$ | X12 numerator ($g^d/g$ factor) |
| known mechanism (X15) | as above | as above | as above | as above; $p_t$ is the known value |

### 2.4 Cross-fitting (decision Q1) (superseded, see 6.1)

Section 5.3 Step 2 verbatim: at each node the pseudo-outcome is one **stitched** vector, row $i$
composed from the out-of-fold predictions $\check m_{s,j(i)}$ ($s>t$) and the out-of-fold ratios
$\hat r_{s,j(i)}$; then each fold regresses it on its training followers and predicts its held-out
rows. In code this is the single-fold loop of 2.2 with the outer `folds` handed to
`cross_fit_predictions` (which already fits per fold on `fit_mask & train` and returns out-of-fold
predictions). The mechanism is already out of fold. Per-fold refusal checks run per training fold
(the hints `_check_outcome_varies(outer_fold=k)` and `_require_regimen_followers` take), so a
cross-fitted refusal names its fold as the shipped fold recursion does.

This differs from two published or shipped alternatives, recorded in Q1:
(A) `lmtp`'s `estimate_sdr`: each fold runs its own recursion with **in-sample** training
predictions and out-of-fold ratios; (C) Rotnitzky et al. Algorithm 6: every nuisance in-sample on
the training fold. Eligibility: "Where code and paper disagree, the published derivation governs
and the discrepancy becomes a nonzero regression or mutation test" (M7). It also differs from the
shipped LTMLE fold recursion, which carries no ratio; 2.11 records why.

### 2.5 Targets and compositions

| composition | X4 behaviour | evidence |
| --- | --- | --- |
| end of study, binary or continuous (`q_bounds`), censoring | supported | T1, S1 |
| survival, any horizon set (one pass per horizon) | supported; no monotone projection (X14) | T1, S2 |
| competing risks, per cause | supported | T1, P-cell |
| static, dynamic, F1 stochastic, X12 MTP regimens | supported | T1, S3, S4 |
| known mechanisms (X15) | supported | T1 (known factors) |
| observation weights | supported (weighted regressions, weighted mean, $w\varphi$) | T1 weighted law, P-cell |
| clusters `id=`, grouped folds | supported (cluster-summed curve, shipped status rules incl. `few_cluster_plugin` below 20 clusters, Q9) | T9, P-cell |
| `msm=` (end of study and survival cells, any link) | supported: per-cell SDR $\varphi_{1,c}$ projected by `solve_projection`; curve $M^{-1}\sum_c h\,(dm/d\eta)\,\varphi\,(\varphi_{1,c}-m)$, the shipped `_influence` with the bracket replaced. In sample and cross-fitted (cells share the stitched Step 2 per cell) | T1 MSM families, P-cell |
| contrasts, `ratio()`, `rmst()`, `rmtl()`, `curve()`, simultaneous bands | supported (linearity, delta method). A log-scale functional of a level at or below 0 or at or above 1 is refused (R3) | T8, band cell |
| `longitudinal_truncation_curve` replay | supported: the replay recipe records `estimator="sdr"` and re-runs the SDR recursion at each bound | T9 |
| full-refit bootstrap | runs; `bootstrap_design_kind` returns `None` for SDR, so it reports `bootstrap sd` and no percentile inference (no study licenses it) | T9 |
| `CausalStudy`, `method="sdr"` | supported on longitudinal functionals | T9 |
| sensitivity analyses on a longitudinal result | the shipped refusals (F13, F16), texts audited to say "a longitudinal fit" rather than LTMLE **[A3]** | T8 |

### 2.6 Diagnostics

`result.diagnostics()` on an SDR fit: per node and regimen, the share of regression targets outside
[0, 1] and their range, the share of $\check m_t$ predictions outside [0, 1], max of $W_{1,s}$ and
Kish ESS (shipped leverage), and "no targeting step" in place of the score-equation `solver` rows.
A `ParameterSpaceWarning` (new subclass of the package's warning base, **[A3]** whether one exists)
fires when a reported level leaves [0, 1] on the outcome scale, with the page-854 cause in its text.
No truncation is offered.

### 2.7 Influence curves and inference

Curve $w_i(\varphi_1(Z_i;\hat\eta_{j(i)})-\hat\psi)$; the SE is its empirical variance (the
sentence after Theorem 4), cluster-summed under `id=`. Inference status: `_inference_status`
unchanged (cluster count rule). The docs state the Theorem 4 conditions and that intervals are not
claimed under the Lemma 4 patterns alone (consistency only, page 854).

### 2.8 Learners

`outcome_learner` fits the horizon node (classification for a binary outcome); `pseudo_learner`
fits every earlier node on an unbounded target. The default pseudo learner is the regression
SuperLearner with `clip=None`. The docstring and the user guide state that the pseudo learner
must fit a real-valued target (least squares), and that a quasi-binomial learner raises its own
error on targets outside [0, 1].

### 2.9 What stays refused or out of scope

| request | where | reason |
| --- | --- | --- |
| `SDR(alpha=, max_iter=, tol=)` | R2 | no fluctuation |
| a pseudo learner that clips to [0, 1] | R1 | it projects the transform and biases $\check m_t$; lmtp does not clip |
| `method="sdr"` on a point functional | R4 | the estimator is the longitudinal sequential regression |
| log-scale functionals of a level outside (0, 1) | R3 | the logarithm is undefined; page 854 |
| multiply robust intervals, iTMLE, pseudo-outcome truncation, isotonic curves | not refused; documented as not offered | no published result for intervals (page 854); X22(d) owns trimming, X14 owns monotone curves |

### 2.10 Refusals (exact messages; each with a pre-fit test)

| id | trigger | class | message |
| --- | --- | --- | --- |
| R1 (deleted, see 6.5) | `SDR(pseudo_learner=SuperLearner(..., clip=(lo, hi)))` with a finite clip, or any learner whose `clip` attribute is set | `CapabilityError`, `SDR.__init__` | `"the SDR estimator regresses a transformed outcome that leaves [0, 1] (Díaz, Williams, Hoffman and Schenck 2023, Section 5.3). A pseudo learner that clips its predictions to {clip} projects that regression and moves the estimate. Pass a learner without clip, for example SuperLearner(task='regression', clip=None)"` |
| R2 | `alpha`, `max_iter`, `tol` passed to `SDR` | `TypeError` via `refuse_unsupported` | `"the SDR estimator fits no fluctuation, so it has no logistic shrink, iteration limit or score tolerance. LTMLE takes {name}="` |
| R3 (superseded, see 6.7) | `ratio()`, log-scale contrast or band of a level outside (0, 1) | `CapabilityError` | `"{name} is {value:.4g}, outside (0, 1). An SDR estimate is an average of transformed outcomes and can leave the outcome range (Díaz et al. 2023, Section 5.3); the {scale} scale is undefined there. Report the difference scale"` |
| R4 | `IdentifiedEffect.estimate(method="sdr")` on a point functional | `CapabilityError` (shipped method-availability path) | `"the SDR estimator is the sequential regression of a longitudinal fit; a point-treatment functional fits tmle, drtmle or ctmle"` |

### 2.11 Architecture invariants (superseded, see 6.1)

Add to the "Longitudinal" section: the SDR estimator shares plan resolution, masks, designs and the
out-of-fold mechanism with LTMLE; its node targets are the Equation (4) transforms composed with the
node's event; no fluctuation and no clipping; partial path probabilities are bounded by `g_bounds`;
its estimate is the mean of $\varphi_1$. Its cross-fit is Section 5.3 Step 2 (stitched transform,
per-fold regression), which differs on purpose from the LTMLE fold recursion: Step 2 composes each
row's transform from the fold that holds it out, while Theorem 3's proof needs each fold's
untargeted LTMLE recursion fixed given its training rows. Rewrite the sentence at line ~509 that
names X4 as a reconsider-trigger.

---

## 3. Evidence

### 3.1 Exact laws

- Reuse `tests/discrete_law_longitudinal.py` (end of study, censoring, six regimens, MSM families,
  weights), `discrete_law_survival.py`, `discrete_law_competing.py`,
  `discrete_law_longitudinal_policy.py` (F1), `discrete_law_longitudinal_multivalue.py`, and X12's
  `discrete_law_longitudinal_mtp.py`.
- New `tests/discrete_law_longitudinal_sdr.py` for the study separation (3.5): two nodes, binary,
  in quarter grids like the shipped law, chosen so that the P_D TMLE limit is at least 3
  efficiency SEs at the study n (computed in the design test) while SDR stays exact; strong
  $W$-dependence of following at node 1 and a $W\times L_2$ interaction in $Y$ at the followed arms.
- Learner dispatch for per-node misspecification (tests only):
  `tests/longitudinal_sdr.py::NodeLearner(by_width={width: learner})`, which raises on a width it
  does not know (the `KnownLongitudinalMechanism` pattern). Wrong outcome = least squares or
  logistic on a design that omits `W`; wrong mechanism = `DummyClassifier(strategy="prior")`;
  right = `CellMeans` / the law's mechanism.

### 3.2 Fast-tier tests

| id | test | assertion |
| --- | --- | --- |
| T1 | SDR at correct nuisances (CellMeans, law mechanism), every law of 3.1, every regimen, contrast, MSM family, horizon, cause, weighted law, `n_folds=1` | estimate equals the law and the LTMLE fit to 1e-12 (`rtol` in CI); curve equals the Gateaux EIF at every support point to 1e-10 |
| T2 | SDR pattern witness (the probe as a test, through `SDR` and `LTMLE`) | in P_A, P_B, P_C, P_D: SDR error at most 1e-12 for every regimen; LTMLE error at most 1e-12 in P_A-P_C; **LTMLE error in P_D at least 0.01 on `never`** (probe 0.0221) and at least 0.02 on the ATE; node-2 wrong fit differs from $m_2$ by at least 0.05; control (node 2 both wrong): SDR error at least 0.01 (probe 0.0188) |
| T3 | bilinear remainder (Lemma 3) | multiply the node-$t$ ratio by $(1+a\,h)$ and add $b\,k$ to $\check m_t$ (all else exact): error equals $c\,ab$ to 1e-10 with $|c|>10^{-3}$, zero at $a=0$ or $b=0$; mutation M2 makes it linear in $b$ |
| T4 | one-step identity | without binding bounds, $\varphi_t=\text{value}_t+W_{t,t}(Z^\varphi_t-\text{obs}_t)$ to 1e-12 at every node |
| T5 | cross-fit longhand, 5 folds | a sklearn longhand of Step 2 (stitched transform per node, per-fold OLS, out-of-fold ratios) reproduces estimate, curve and every node's transform to 1e-12; M7 moves it by more than 1e-4 |
| T6 | no clip | a law and learner where an OLS node prediction leaves [0, 1] by at least 0.05; the fit equals the unclipped longhand; M8 moves the estimate by more than 1e-4 |
| T7 | `g_bounds` on partial products | a law where a partial path probability falls below 0.05 with `g_bounds=(0.05, 1)`; longhand equality; M10 fails |
| T8 | refusals and R3 | R1-R4 exact strings, pre-fit with raising learners; sensitivity refusals on an SDR result |
| T9 | compositions e2e | clusters in sample and grouped folds (cluster-summed curve, status at 19/20 clusters), truncation replay equals the fit at the fitted bound, bootstrap runs and reports no percentile inference, bands, `CausalStudy(method="sdr")`, `summary()`/`diagnostics()` text, `save`/`load`, `sdr()` functional |
| T10 | LTMLE unchanged | committed-row replay of the first 5 replications of every longitudinal study: max abs diff 0.0 (`float_precision="round_trip"`); A/B against `origin/main` if nonzero |
| T11 | study design | 3.5 truths, efficiency SDs, exact-law power, control limits, seeds unused, `declared_cells() == PROPERTY_CELLS`, failure-probe record |

Near-zero rule: every comparison of a possibly-zero value uses a named floor (`EXACT_FLOOR = 1e-12`);
every mutation and witness margin is at least 1e-4.

### 3.3 Mutation controls (monkeypatch; serial; hash-verified backup of `src/cleverly/longitudinal/` first)

| id | mutation | fails |
| --- | --- | --- |
| M1 | transform weights start at node 1 ($W_{1,s}$ in place of $W_{t+1,s}$) | T2 (P_A, P_D) |
| M2 | drop the residual sum ($\varphi_{t+1}:=\text{value}_{t+1}$, the substitution estimator) | T2 (P_D), T3 |
| M3 | residual read at the carried value, not the observed arm (policy and MTP nodes) | T1 F1 and X12 laws |
| M4 | estimate is the mean of $\text{value}_1$, not of $\varphi_1$ | T2 (P_B, P_C) |
| M5 | survival target without the event composition | T1 survival at horizon 2 |
| M6 | competing: all-cause event in the numerator | T1 competing |
| M7 (superseded, see 6.1: M7a, M7b) | cross-fit transform from the fold's own in-sample predictions (lmtp construction) | T5 |
| M8 | node predictions clipped to [0, 1] | T6 |
| M9 | weights dropped from the regressions, or from the mean | T1 weighted law (with a weight that varies inside a cell) |
| M10 | `g_bounds` per node, or on the prefix from node 1 | T7 |
| M11 | MSM projects $\text{value}_{1,c}$ instead of $\varphi_{1,c}$ | T2 MSM variant (P_C, non-saturated identity design) |
| M12 | censoring factor dropped from $p_t$ | T1 censored law under an r-right, m-wrong pattern |

### 3.4 Comparator pairing

- New `tests/canonical/lmtp_sdr_adapter.R`. It builds `LmtpTask` with the Python fold assignment
  (`fold_list` from `lmtp_crossfit_adapter.R`, which is `source()`d and never edited), supplies the
  ratio array that `cleverly` computed (per row and node, written beside the replicate data),
  calls `cf_sdr` and `theta_dr(is_sdr = TRUE)`, `.trim = 1`, `k = Inf`, and never
  `cf_density_ratios`. Policy and MTP cells source F1's `lmtp_policy_adapter.R` and X12's
  `lmtp_mtp_adapter.R` helpers for the shifted frames and replication; neither is edited.
- Matched learners: `outcome_learner` = unpenalized logistic regression (lmtp `SL.glm`
  binomial at the last node); `pseudo_learner` = `LinearRegression()` (`SL.glm` gaussian). A
  single-learner SuperLearner in R gives the GLM fit itself **[A3: NNLS weight 1]**.
- (superseded, see 6.2) Gate before declaration: `|cleverly - lmtp| < 1e-6` on estimate and SE, 3 replicates per
  paired scenario at `n_folds = 1`; smoke asserts no partial product reaches `g_bounds`. Failure
  route: diagnose first (F1 3.4), no tolerance change.
- (superseded, see 6.2) Cross-fitted rows (5 folds, identical folds) compare Step 2 with lmtp's in-fold construction:
  declared `reporting`; a red row gets owner `X4-crossfit-construction` and does not block.

### 3.5 Registered study `longitudinal-sdr`

Files: `tests/studies/canonical_longitudinal_sdr.py`, `tests/studies/longitudinal_sdr_properties.py`,
`tests/canonical/longitudinal_sdr/` (runner `longitudinal_sdr_runner.R`, `regenerate.py`,
README), `tests/canonical/lmtp_sdr_adapter.R`, construction labels
`SDR_STITCHED_CROSS_FIT = "sdr_stitched_cross_fit"` and `SDR_TRAINING_FOLD_RECURSION =
"sdr_training_fold_recursion"` in `tests/studies/evidence/constructions.py`.

| field | value |
| --- | --- |
| primary scenarios (paired) | S1 `sdr_end_of_study` (censored law of `canonical_ltmle`'s design: `make_longitudinal` panel, `KnownLongitudinalMechanism` ratios supplied to both sides, regimens `never`, `always`, the dynamic rule), `n_folds` 1 and 5; S2 `sdr_survival` (survival law, horizons 1 and 2, `n_folds=1`); S3 `sdr_mtp` (X12 S2 `mtp_continuous` law, its primary learners and bin count, `n_folds=1`, same ratio array); S4 `sdr_policy` (F1 law, replication pairing) |
| estimands | `ey_regimen`, `ate_regimen` (S1, S3, S4); `risk_regimen`, `risk_difference` (S2) |
| truth | closed form of each law (S1 through the shipped `canonical_ltmle` truth; S3 X12's quadrature truth with its recorded error) |
| n / replicates | 2,000 / 1,000 per scenario and fold mode (MC SE of 95 % coverage 0.0069) |
| validity of the primary claim (superseded, see 6.3) | ratios exact (known mechanism, or X12's oracle), so $\lVert\hat r-r\rVert=0$ and Theorem 4 holds for any outcome learner |
| property families | see table below |
| margins | `Margins()` defaults, declared before the run |
| seeds | two unused seeds, checked against the register (T11) |
| publication | `gated` |
| red-cell policy (record commit, before any run) | a red primary truth row or a red `n_folds = 1` paired row blocks the merge and gets a diagnosis; cross-fitted paired rows are `reporting` (owner `X4-crossfit-construction`); a red property cell that reads as finite-sample is re-registered `reporting` with an owner row before any re-run; no budget, margin, law or learner moves after a verdict |
| failure rule | `failure_probe` on streams 0-1,999 per fit set before declaration; a fit set with any failure is dropped before the run with its gap stated as a page limit; a raise in the declared run stops it, the failing cell drops to its owner and the run repeats without it (X27 rule) |
| budget (superseded, see 6.10) | smoke `--replicates 4 --n 500`, time each fit set single-process, then declare. Estimate: Python 2-4 CPU-h, R `lmtp` 4-8 CPU-h (four paired scenarios, 1-14 s per R fit), MTP cell memory capped as X12 (n = 2,000, bins per X12; peak under 4 GB per worker). One heavy run on the machine |

Property families (law `discrete_law_longitudinal` sampled iid unless named; correct = `CellMeans`
plus the law's mechanism; 5 folds unless named):

| family | cells | reps, n | pass rule |
| --- | --- | --- | --- |
| `sequential_double_robustness` (superseded, see 6.8) (law `discrete_law_longitudinal_sdr`) | positives: SDR in both_correct, P_A, P_B, P_C, P_D; controls: SDR with node 2 both wrong, LTMLE in P_D | 1,000 at n = 2,000 | positives: mean standardized bias + MC SE below 0.25 (harness); controls: exact-law limit of the standardized bias at least 3 (design test), observed at least the declared floor. Coverage in each cell reported, not gated (Theorem 4 needs the rate product, 2.7) |
| `interval_calibration` | both_correct, `ate_regimen[always vs never]` and `ey_regimen[treat_if_l2]`; shrunken-SE and noise controls | 4,000 at 2,000 | RM36 harness |
| `root_n_and_efficiency` | n 1,000 / 2,000 / 8,000 | 700 each | SD times root n against $\sigma_{\text{eff}}$ (exact EIF; 2.5749 for the ATE) in `EFFICIENCY_RATIO_BAND` |
| `type_i_error` | sharp null (`counts(outcome=null)`) | 800 at 4,000 | harness |
| `power` | ATE always vs never | 800 at 4,000 | exact-law power $\Phi(\delta\sqrt n/\sigma-1.96)+\Phi(-\delta\sqrt n/\sigma-1.96)=\Phi(1.878)=0.970$ at $\delta=0.15625$, $\sigma=2.5749$; floor 0.90; pass probability above 0.999 (binomial, 800). Recomputed in T11 from the declared contrast before the declaration commit |
| `crossfit_overfitting` | fully grown trees on `make_longitudinal`, 5 folds (positive) vs 1 fold (control), paired draws | 8,000 at 1,000 | X27 rule; the control's limit is computed in a design probe at n at most 8,000 before declaration; the family is dropped (declared) if it does not separate |
| `survival_calibration` | survival law, horizons 1 and 2 | 1,000 at 2,000 | harness |
| `competing_calibration` | one cause | 1,000 at 2,000 | harness |
| `policy_calibration` | F1 law | 1,000 at 2,000 | harness |
| `mtp_calibration` | X12 continuous-dose law, one policy | 1,000 at 2,000 | harness |
| `msm_interval_calibration` | non-saturated identity and logit designs | 2,000 at 2,000 | harness, truth `MSM_TRUTH` |
| `weighted_calibration` | weighted law (`cell_weights`) | 1,000 at 2,000 | harness, truth `weighted_functional` |
| `clustered_calibration` (amended, see 6.9) | `clustered_longitudinal_laws`, 200 clusters, grouped folds | 1,000 | harness |
| `simultaneous_coverage` | band over the six regimen means | RM36 band harness | harness |
| `sdr_tmle_agreement` | diagnostic: mean of abs(SDR - LTMLE)/SE at both_correct | from `interval_calibration` fits | no verdict |

Every power and rejection cell has its exact-law power computed in T11 and reaches its floor before
the declaration commit (F1 rule). No sibling n is copied without recomputing.

No existing study regenerates (T10). If T10 shows a nonzero difference, the refactor is wrong and is
fixed; it does not regenerate a study.

---

## 4. Ordered checklist

### Phase A: start
- [ ] A1 After X30 merges: `git fetch && git merge origin/main` (X12, X13, X15, X17, X29, X16, X30 in).
- [ ] A2 Worktree venv `.venv/Scripts/python.exe`; assert `cleverly.__file__` under the worktree.
- [ ] A3 Verify every **[A3]** item: merged X12/F1/X15 helper names (`policy_numerators`,
      `node_ratio`, `cumulative_numerator`, known-mechanism slabs); the default regression library
      (any member needing [0, 1] targets); `lmtp_sdr` survival coding and the per-horizon call that
      `lmtp_survival` makes; `cf_sdr` with `compete`; single-learner SuperLearner NNLS weight;
      F1 replication exactness for SDR; whether a `ParameterSpaceWarning`-like class exists; every
      reader of `SequentialStep.fluctuation` and `.targeted` (diagnostics, assessment, summary,
      replay, MSM, bootstrap); refusal texts that say "LTMLE" where an SDR result reaches them.
      Record in `X4-progress.md`.
- [ ] A4 Baseline fast suite (`pytest -q -n auto --dist loadgroup`), record pre-existing failures.

### Phase B: engine
- [ ] B1 `sequential.py`: partial-product helper, `fit_regimen_sdr` (single fold and Step 2
      cross-fit), `_finish_regimen_fit(sdr=...)`, `SequentialStep.fluctuation: Fluctuation | None`
      and `transform`, `clip` on `_fit_node_regression`; per-fold refusal checks.
- [ ] B2 `msm.py`: SDR cell transforms and the projection/curve with the $\varphi$ bracket.
- [ ] B3 `estimator.py`: `_SequentialEstimator` base, `SDR`, `sdr()`, config field, R1/R2,
      replay recipe field, `bootstrap_design_kind` returns `None` for SDR, `_run_recursion` dispatch.
- [ ] B4 R3 in the result functionals; diagnostics (2.6); the warning.
- [ ] B5 `methods.py::SDRMethod`, `study.py` routing and `available_methods` (R4), capability rows
      and sweep, exports (`cleverly.SDR`, `cleverly.longitudinal.SDR`), numpydoc with Examples and
      See Also (spine).
- [ ] B6 Commit.

### Phase C: tests
- [ ] C1 `tests/longitudinal_sdr.py` (NodeLearner, longhands), `discrete_law_longitudinal_sdr.py`.
- [ ] C2 T1-T9 (unit/e2e); T10 replay witness.
- [ ] C3 Mutation proofs M1-M12 serially, after a hash-verified backup; record sizes in progress.
- [ ] C4 ruff, mypy, targeted subset. Commit.

### Phase D: comparator and study
- [ ] D1 `lmtp_sdr_adapter.R`, runner, transcription/locator gate tests (as `lmtp_crossfit`'s
      internal-locator checks), study modules, `StudyRecord`s, `REFERENCE_METADATA`, constructions,
      descriptions entries, separation and power design test (T11).
- [ ] D2 Smoke to a disposable output; the 1e-6 pairing gate; per-fit-set timing; failure probe.
- [ ] D3 Declaration commit (budgets, seeds, margins, red-cell policy, reference, construction
      labels). Push `agent/beta-x4` (run guard).

### Phase E: run (once, last; nothing else heavy on the machine)
- [ ] E1 `python -m tests.canonical.longitudinal_sdr.regenerate` (Python, R, properties).
- [ ] E2 LF check of artifacts, manifest hashes, `python -m tests.studies.evidence.document --slug longitudinal-sdr`.

### Phase F: documentation and roadmap
- [ ] F1 `technical-reference/longitudinal-tmle.md`: new section "The sequentially doubly robust
      estimator" (contract table 1.2, algorithm 2.2, cross-fit table mapping to Step 2, conditions,
      what is not claimed); Variations table gains the `SDR` row; pseudo-learner sentence corrected.
- [ ] F2 `technical-reference/msm-projections.md`: the SDR projection bracket.
- [ ] F3 `user-guide/longitudinal.md`: "Fit the sequentially doubly robust estimator" with the
      smallest working example (explicit learners); `capabilities.md`, `methods-learners.md`
      (pseudo learner must fit a real-valued target).
- [ ] F4 `scope-and-refusals.md`: R1-R4.
- [ ] F5 `references.md`: rewrite the Díaz Section 5.3 paragraph (Step 2 is a stitched transform,
      not "a fold-local recursion"; Theorem 4's proof is unprinted; delete "no SDR path ships
      today" and the X4 link); add Luedtke et al. (2017) arXiv v2 and Rotnitzky, Robins and Babino
      (2017) arXiv v1 entries with the locators of section 0.
- [ ] F6 `architecture-invariants.md` (2.11).
- [ ] F7 `natural-extension-verdicts.md`: SDR steps (1)-(7) of 1.2 as verdicts, MSM-SDR named.
- [ ] F8 Evidence: method-evidence page for `longitudinal-sdr`, `validation-grid.md`,
      `technical-reference/index.md`, `evidence.md` rows (1.3).
- [ ] F9 API pages and object index for `SDR`, `sdr`, `SDRMethod`.
- [ ] F10 Roadmap: delete the X4 grid row (1.13) and section; X22(d)/(e) gain one sentence each
      ("the SDR estimator reads the same per-node ratio"); grep `x4-sequential` in `docs/`,
      `src/`, `tests/` and rewrite each link (architecture invariants ~509, references ~714).
- [ ] F11 `python -m tests.prose`, review, `--update`, judge each finding in `tests/prose-report.md`.

### Phase H: checks and handoff
- [ ] H1 `ruff format .`, `ruff check .`, mypy.
- [ ] H2 Fast suite (not beside a run).
- [ ] H3 `nox -s docs`.
- [ ] H4 `git merge origin/main`; PR body per `docs/development/pull-requests.md`: new estimator,
      new study and its regeneration command, no existing study moved (T10), the Step 2 vs lmtp
      construction note; `gh pr view --json mergeable` is MERGEABLE.

---

## 5. Risks and open questions, with proposed decisions

| id | question | proposed decision | why |
| --- | --- | --- | --- |
| Q1 (superseded, see 6.1) | cross-fit construction: (B) Step 2 verbatim (stitched transform), (A) lmtp's in-fold recursion, or (C) Rotnitzky Algorithm 6 (all nuisances in-fold) | (B) | it is the printed algorithm that Theorem 4 states; Eligibility: the published derivation governs code (M7 pins lmtp's difference); it is the cheapest (the single-fold loop with outer folds). Caveat for the reviewer: under (B) and (A) a fold's regression depends on held-out rows through other folds' fits, which the Theorem 3 proof template avoids; Theorem 4's proof is unprinted. (C) satisfies that template but is neither the paper's nor lmtp's algorithm, and in-sample ratios overfit flexible learners. The cross-fitted coverage cells measure (B) |
| Q2 | API: new class `SDR` or `LTMLE(estimator="sdr")`; name | class `SDR` (`cleverly.SDR`), functional `sdr()`, method `SDRMethod("sdr")` | one class per estimator is the house pattern; an SDR fit has no `alpha`/`max_iter`/`tol` |
| Q3 (amended, see 6.6) | include `msm=` with SDR | include | the projection solver takes per-cell values; the bracket swap is the whole change; steps are standard (1.2 step 6); refusing it would add a refusal with no published objection |
| Q4 (amended, see 6.4) | `g_bounds` convention on transform weights | bound each partial path probability $\prod_{k=t}^{s}p_k$ | equals the shipped cumulative bound at $t=1$; equals lmtp when bounds do not bind; T4 pins the recursion identity |
| Q5 (superseded, see 6.5) | clipping | none, refuse clipping pseudo learners (R1) | lmtp parity (`tol = NULL`); Step 2 regresses the transform as is |
| Q6 | estimates outside [0, 1] | warn, refuse log-scale functionals (R3), no truncation | page 854; truncation is an option without inference (X22(d) owns trimming) |
| Q7 | intervals under SDR-only patterns | not claimed; study reports coverage there without a verdict | Lemma 4 is consistency only; page 854 |
| Q8 | survival pairing | per horizon against raw `lmtp_sdr`, before `lmtp_survival`'s isotonic step | X14 owns monotone curves; A3 confirms lmtp's coding |
| Q9 (amended, see 6.9) | few-cluster thresholds | inherit LTMLE's (20 clusters; t reference to 39) | the rule reads the cluster-summed curve; a clustered calibration cell at 200 clusters measures SDR; F28 keeps the few-cluster gap |
| Q10 | bootstrap | runs, unlicensed (`bootstrap_design_kind` is `None`) | no study measures the SDR bootstrap |
| K1 | X12 not merged; names may move | A3 re-reads merged helpers; plan uses only per-node numerators, the carried value and the observed-arm prediction | X12 rev 2 section 2.8 already exposes these for X4 |
| K2 | the shipped law separates TMLE and SDR only weakly (probe: 0.54 SE at n = 2,000) | new law for the SDR family, separation computed in T11 before declaration | F1 power-cell lesson |
| K3 | refactor of `sequential.py` moves LTMLE numbers | T10 bit-identity replay; LTMLE paths untouched where possible (new functions beside them) | no study may move |
| K4 | MTP cell memory (binned density, X12 trap) | n = 2,000, X12's declared bins, worker cap so peak stays under RAM; probes at n at most 8,000 and under 4 GB | AGENT-BRIEF memory trap |
| K5 | default SuperLearner regression library may contain a [0, 1]-only member | A3; if so, the SDR default library drops it, stated in the docstring | R1 covers only `clip` |
| K6 | CI ULP differences | `rtol=1e-12` in CI, bit-exact checks local-only | AGENT-BRIEF CI trap |

## Orchestrator decisions (2026-10-07)
- Q1: use the cross-fitting construction that the governing proof actually covers. A construction whose fold fit depends on held-out rows, when the proof assumes independence, must not ship as inferential. The reviewer checks Díaz et al. 2023 Theorem 3's proof and Luedtke et al. 2017 to decide between the paper's Step 2 and lmtp's within-fold pseudo-outcome. If neither is covered, cross-fitted SDR ships non-inferential with an owner.
- Coverage is claimed only where the published rate conditions hold. Consistency-only cases are reported as point estimates without the coverage claim, as the plan proposes.

---

## 6. Revision 2 (binding; supersedes conflicting text above)

The coordinator's remediation decisions (2026-10-06) settle the orchestrator block above. Q1 ships
the covered training-fold construction as inferential (6.1). The pairing gate follows finding 2
(6.2), and the primary claim is reworded per finding 3 (6.3). Partial bounds report their binding
share (6.4), and R1 is dropped (6.5). MSM admits the identity link, and logit or log refuse on
non-convergence (6.6). R3 takes the right domain (6.7). The SDR family gates on reporting or
absolute bias at two sizes (6.8). An SDR clustered cell sits at the floor of 20 clusters (6.9), and
the budget is about 3x (6.10).

### 6.1 Cross-fit construction: the training-fold recursion (finding 1, D-Q1)

Neither printed construction is fold-measurable. Section 5.3 Step 2 (stitched) makes fold $j$'s
regression depend on $V_j$ through other folds' fits. `lmtp`'s `estimate_sdr` reads the recombined
out-of-fold ratio matrix on training rows, which also depends on $V_j$. Theorem 3's printed proof
(supplement Section 6) needs "the function fixed given the training data". Díaz Section 5.4 says the
cross-fitting "ensures that certain independencies required for the proofs of Theorems 3 and 4
remain true".

**Shipped construction (`SDR_TRAINING_FOLD_RECURSION`).** Fold $j$ fits every nuisance on $T_j$:

- the mechanism (treatment, censoring, F1/X12 numerators, X12 densities or classifiers), read at
  **its own training rows** from the per-fold slabs of `cross_fit_companion`. That function
  returns the same fitted model that produces the out-of-fold prediction (`_nuisance.py` about
  line 780; it returns `(K, m)` slabs);
- the backward recursion of 2.2 on its training followers, with the fold's own in-sample outcome
  predictions and its own mechanism in every training-row transform;
- validation rows $V_j$ get $\varphi_1(Z_i;\hat\eta_j)$ from fold $j$'s models: its outcome fits and
  its mechanism, which is the out-of-fold mechanism at $V_j$.

The estimate pools every row: $\hat\psi=\frac1n\sum_i w_i\varphi_1(Z_i;\hat\eta_{j(i)})$. The curve
is $w(\varphi_1-\hat\psi)$. SDR has no update, so this is not "a fold-local update replacing a pooled
one". It ships **inferential** under Theorem 4's conditions (6.3). The verdict for
`natural-extension-verdicts.md` reads: "Theorem 3 proof template (supplement Section 6) plus Lemma
3, applied to a fold-measurable construction; standard step." The docs state Rotnitzky et al.'s
caveat. Deriving the rate of $\lVert\check m_t-\tilde m_t\rVert$ from learner smoothness is open
for in-fold transforms (their Section 5.2.1). Theorem 4 assumes the rate at a high level, as the
shipped LTMLE does.

Engineering:

- Reuse the fold fan-out of `untargeted_fold_recursions` (one job per fold, every cell).
- Add a new in-fold SDR recursion beside `_untargeted_recursion_in_fold`.
- `fit_mechanism` gains an SDR-only request for per-fold training slabs through
  `cross_fit_companion`.
- **The LTMLE calls of `fit_mechanism` and `_fit_node_regression` stay byte-identical** (T10).
- At `n_folds=1` the construction is the in-sample recursion of 2.2.

Equivalence: with fold-free ratios (supplied, known, or X15), it equals `lmtp::cf_sdr` exactly. The
paired cross-fitted rows therefore become an exactness comparison where 6.2 allows, and the owner
`X4-crossfit-construction` is dropped.

Two mutations replace M7:

- **M7a**, the stitched transform (Step 2 verbatim), fails T5.
- **M7b**, training-row ratios read from the out-of-fold mechanism (`lmtp`'s recombined matrix),
  fails T5. **T5 uses an estimated mechanism** (logistic on the law). With a known mechanism, M7b
  is identically zero. So a separate assertion requires M7b to move the estimate by more than 1e-4.

T5 (rewritten): a sklearn longhand of the training-fold recursion reproduces the estimate, the curve
and each fold's transforms to 1e-12 at 5 folds. The longhand has per-fold mechanism and outcome
fits, in-fold transforms and a pooled mean. M7a and M7b each move it by more than 1e-4.

Architecture invariant (replaces the cross-fit sentence of 2.11): "Both LTMLE and SDR use
fold-measurable nuisances. A cross-fitted SDR fold builds its training transforms from its own
outcome fits and its own mechanism fit at its training rows. The estimate is the mean of
$\varphi_1$ over every row." Keep the rest of 2.11: no fluctuation, no default clip, and
partial-path bounds. Rewrite the X4 reconsider-trigger at about line 509.

Docs (F5/F7) say three things. The printed Step 2 is stitched. Section 5.4 requires fold
independence for Theorem 4. cleverly ships the fold-measurable variant.

Memory (amends K4): per-fold slabs cost about K x n x plans x T floats per factor. An X12 binned
density multiplies that by the bin count. At the MTP cell (n = 2,000, K = 5, X12's bins), the
implementer computes the peak in D2 and caps the workers so it stays under RAM. Probes stay at
n <= 8,000 and under 4 GB.

Construction labels: `SDR_TRAINING_FOLD_RECURSION` is the shipped label. `SDR_STITCHED_CROSS_FIT`
exists only for the diagnostic cell of 6.11.

### 6.2 Pairing gates (findings 2, 10)

`cleverly` fits a label or rule node on its followers with no arm column. `lmtp` fits every
uncensored at-risk row with the natural $A_t$ in the design. The two GLM fits differ on a
continuous history. In F1, `taper` differed by 0.012-0.025, while `mix` passed at 1.5e-10.

| gate | scope | rule |
| --- | --- | --- |
| G1 exact: 1e-6 on estimate and SE, 3 replicates, before declaration | S3 (all-MTP plan); an S4 plan whose nodes are all policy nodes | blocks; diagnose first |
| G2 exact smoke | static, dynamic, censored and survival plans on a discrete law with saturated learners on both sides (an R `SL.cellmeans` wrapper defined in the runner), where pooled and stratified cell means coincide | blocks; runs at `n_folds` 1 and 5 with supplied ratios (6.1 equivalence) |
| margins | S1 and S2 GLM rows on `make_longitudinal`, `n_folds` 1 and 5 | default `Margins()`, as `canonical-ltmle-crossfit` reads them |

Sections 1.4 and 3.4 and the red-cell policy read accordingly. "A red paired row blocks the merge"
applies to the G1 and G2 scenarios only. A red margins row gets a diagnosis. If the diagnosis reads
it as the stratified-versus-pooled design difference, it is re-registered `reporting` with an owner
row, declared before any re-run.

F1 replication exactness for SDR is resolved algebraically (finding 10). `eif` is linear in each
node's shifted prediction, and OLS on shared design rows sees the copy average. The G1 gate on the
all-policy plan confirms it.

### 6.3 What the primary claim is (finding 3)

This replaces "validity of the primary claim" in 3.5, and 2.7:

- With exact or known ratios, $\mathrm{Rem}_0=0$ for any outcome learner. Assume the
  fold-measurable construction (6.1) and that each fold's $\check m$ converges in $L_2$ to a fixed
  limit $\bar m$, which holds for GLMs. Then $\sqrt n(\hat\psi-\psi_0)$ is asymptotically normal
  with variance $\mathrm{Var}\,\varphi_1(r,\bar m)$, and the empirical variance of $\varphi_1$
  estimates it. This is a standard-step extension (the known-ratio case), recorded in
  `natural-extension-verdicts.md`.
- The efficiency claim (variance at the bound) needs every nuisance to be consistent. Contract 1.2
  (iii) gains the condition $\lVert\varphi_1(\hat\eta)-\varphi_1(\eta)\rVert=o_P(1)$.
- S1 uses misspecified sequential GLMs with supplied exact ratios. The claim it tests is the
  coverage of the known-ratio interval, not efficiency.
- In-sample status (finding 15): the page states that `n_folds=1` inference rests on Donsker-type
  conditions (Luedtke et al. 2017, condition DC), not on Theorem 4, as the LTMLE page does.

### 6.4 `g_bounds` on partial products (finding 4)

Keep the partial-path bound. The estimate reads only $W_{1,s}$, which is the shipped cumulative bit
for bit. Step (7) of 1.2 becomes:

> Where no bound binds, the weights are products of per-node ratios, and Equation (4), Lemmas 3-4
> and Theorem 4 apply. Where a bound binds, the bounded weight acts as a misspecified ratio on that
> path, and no SDR property is claimed there. Positivity above the floor makes the bound
> non-binding asymptotically. The bound at $t=s$ implies a per-node floor, so Theorem 4's
> boundedness condition holds.

T4 asserts its identity only on laws where no bound binds. Diagnostics (2.6) report the share of
(row, t, s) paths where a partial bound binds. The pairing smoke asserts that share is zero.

### 6.5 R1 deleted; clipping is allowed (finding 5)

$m_t$ lies in [0, 1], so clipping the pseudo regression cannot increase
$\lVert\check m_t-\tilde m_t\rVert$ beyond a second-order term. A clipping pseudo learner is
therefore a supported variant.

- Delete R1 and its T8 case.
- Keep the default `SuperLearner(task="regression", clip=None)` for `lmtp` parity. T6 and M8 pin
  the **default**: clipping the default path moves the estimate.
- The docs state that a clipping pseudo learner is accepted and moves the estimate away from
  `lmtp_sdr`.
- K5 stays.

### 6.6 MSM links (finding 6)

| link | behaviour |
| --- | --- |
| identity | supported, in sample and cross-fitted |
| logit, log | supported when `solve_projection` converges. When it returns `converged=False`, raise `CapabilityError`: `"the working model's {link} projection of the SDR transforms did not converge. An SDR transform can leave [0, 1] (Díaz et al. 2023, Section 5.3), so a {link} link can have no finite solution. Use the identity link, or fit LTMLE(msm=...)"` |

Tests: a law and learners that put a cell's transform mean outside [0, 1] trigger the refusal. A law
where the projection converges reproduces the exact-law projection.

Confirmed at d7727727: the MSM design is handed `(regimen_label, horizon, baseline_frame)`, so V is
baseline.

Fix the curve formula notation of 2.5. It reads
$M^{-1}\sum_c h\,(dm/d\eta)\,x(c,V)\,(\varphi_{1,c}-m(c,V;\beta))$, with $x$ the design.

`natural-extension-verdicts.md` records MSM-SDR as unpublished, with its steps: conditional Equation
(6) at $H_1$, a stacked estimating equation, and a baseline $V$.

### 6.7 R3 and the range warning by domain (finding 7)

| functional scale | required level | R3 message |
| --- | --- | --- |
| log (risk ratio, log contrasts) | level > 0 | `"{name} is {value:.4g}, at or below 0. An SDR estimate is an average of transformed outcomes and can leave the outcome range (Díaz et al. 2023, Section 5.3); the log scale needs a positive level. Report the difference scale"` |
| logit, odds (binary or survival) | level in (0, 1) | the same text with "outside (0, 1)" and "the {scale} scale needs a level in (0, 1)" |

The range warning fires when a level leaves `[q_lo, q_hi]` on a continuous outcome (declared or
derived `q_bounds`). On a binary or survival outcome it fires when a level leaves [0, 1].

### 6.8 The SDR family gate (finding 8)

- T2 (fast tier, exact law) is the gated proof of Lemma 4.
- In the study family `sequential_double_robustness`:
  - both_correct and P_C gate bias **and** coverage, because their ratios are exact and
    Rem_0 = 0.
  - P_A, P_B and P_D gate **absolute bias at two sizes**, n = 2,000 and 8,000. A cell passes when
    |mean bias| + 2 MC SE at n = 8,000 is below a declared absolute tolerance and below the
    n = 2,000 value. Coverage is reported only.
- Controls (SDR both-wrong at node 2, LTMLE in P_D): compute the exact-law limit with the
  denominator the harness reads, which is the misspecified fit's own IC SD. The limit must be at
  least 3 at n = 2,000.
- Fallback, declared before the law search: if no quarter-grid law reaches 3 at n = 2,000, raise n
  for the family (memory checked). Never lower the floor.

### 6.9 SDR few-cluster cell (finding 9)

Add a cross-fitted SDR cell at **20 clusters** to `clustered_calibration`, beside the 200-cluster
cell. It uses grouped folds, the Student t reference $t_{J-2}$ and `few_cluster_plugin` below 20,
with 1,000 replicates. The status thresholds stay the shipped ones; this cell measures SDR at the
floor. A red cell there is routed by the declared policy (an owner row, `reporting`), never by
moving the floor.

### 6.10 Budget (finding 12)

The re-estimate is about 45,000 Python fits plus the R fits. The Python fits include 16,000
grown-tree fits, about 2,000 X12 binned-density fits, the two-size SDR family and the 20-cluster
cell. **Python 6-12 CPU-h, R 6-12 CPU-h, about 12-24 CPU-h in total.** The binding rule is unchanged:
time each fit set single-process in the smoke, then declare. One heavy run on the machine.

### 6.11 Construction diagnostic (finding 14)

In `crossfit_overfitting`, add two `reporting` cells on the same draws:

- the stitched M7a construction (`SDR_STITCHED_CROSS_FIT`);
- the shipped construction with an estimated flexible mechanism.

Neither cell has a verdict.

### 6.12 Smaller items

- p_t notation (finding 11): at policy and MTP nodes, read "the mechanism at the observed arm on the
  plan". [A3] confirm that `plan.arm(t)` returns the observed arm at policy nodes.
- Sibling class (finding 13, D-Q2): implement `SDR` as a sibling of `LTMLE` that calls shared
  module-level functions. Move code into a base only where duplication exceeds a few lines. Run T10
  plus a local bit-exact A/B; CI uses `rtol`.

### 6.13 Checklist deltas

- B1: the in-fold SDR recursion (6.1), the per-fold slab request in `fit_mechanism` (SDR only), and
  the binding-share diagnostic (6.4).
- B2: the MSM convergence refusal (6.6).
- B3: the sibling class (6.12); no R1.
- B4: R3 by domain and the range warning (6.7).
- C2: T5 rewritten with an estimated mechanism; M7a and M7b; the MSM non-convergence test; the R1
  test removed.
- D1: the G1/G2 gates and `SL.cellmeans` in the runner (6.2); the two-size SDR family, the
  20-cluster cell and the construction diagnostics (6.8, 6.9, 6.11); the construction label
  `SDR_TRAINING_FOLD_RECURSION`.
- D2: measure the slab memory (6.1); re-time the budget (6.10).
- F1/F5/F7: the wording of 6.1, 6.3, 6.4 and 6.6; the in-sample Donsker sentence.

## 7. Review disposition

| finding | severity | disposition | where |
| --- | --- | --- | --- |
| 1 Q1 constructions not fold-measurable | CRITICAL | adopted: training-fold recursion with per-fold mechanism slabs, inferential; M7a/M7b; owner dropped | 6.1 |
| 2 1e-6 gate cannot pass on S1/S2 | HIGH | adopted: G1 (all-MTP, all-policy), G2 saturated smoke, margins for GLM rows | 6.2 |
| 3 primary claim misstated | HIGH | adopted | 6.3 |
| 4 partial bounds theory | MEDIUM | adopted; binding-share diagnostic | 6.4 |
| 5 R1 over-refuses | MEDIUM | adopted: R1 deleted, default unclipped | 6.5 |
| 6 MSM non-identity links | MEDIUM | adopted: identity supported, logit/log refused on non-convergence | 6.6 |
| 7 R3 domain | MEDIUM | adopted | 6.7 |
| 8 SDR family gate too strong | MEDIUM | adopted: two-size absolute bias; controls with the harness denominator; n-raise fallback | 6.8 |
| 9 few-cluster floor unmeasured | MEDIUM | adopted: SDR cell at 20 clusters | 6.9 |
| 10 F1 replication exactness | LOW | adopted as resolved; G1 confirms | 6.2 |
| 11 p_t notation | LOW | adopted | 6.12 |
| 12 budget | LOW | adopted: about 3x | 6.10 |
| 13 sibling class | LOW | adopted | 6.12 |
| 14 construction diagnostic | LOW | adopted as reporting cells | 6.11 |
| 15 in-sample status | LOW | adopted | 6.3 |

No finding was rejected. Code checked during remediation, at d7727727:

- `cross_fit_companion` exists (`_nuisance.py` 780). It returns `(K, m)` slabs from the same
  fitted object.
- The longitudinal MSM design reads `(regimen_label, horizon, baseline_frame)`.

## Orchestrator note (2026-10-08): linear-remainder check

Before implementation, check every interval this plan ships against the linear-remainder pattern
in AGENT-BRIEF.md ("Check every interval against the linear-remainder pattern") and
LINEAR-REMAINDER-AUDIT.md. Record the result in the progress file. If an interval is exposed, stop
and report before implementing it.
