# X41 plan: sequential g-computation and IPW baselines (rev 1)

Row 22 in TRACKER.md, milestone B3. Branch `claude/x41-sequential-baselines-8n6r2e` in both repos.
cleverly-tmle base: main at `bb7a0ce5`. Every `file:line` below is at that commit unless it names
another one. X38 (long panels, `each_node`, `LongPanel`) is PR #297, open. Only the stremr
comparison (5.4) waits on it.

## 0. Sources read

| source | locator | what it gives | read |
| --- | --- | --- | --- |
| roadmap X41 | `docs/roadmap.md:706-734` | the contract: static, dynamic and known stochastic policies; declared IPW normalization, treatment and censoring weights; intervals only with parametric nuisances (stacked equation or bootstrap); points only under a data-adaptive learner, with a status that withholds the interval; never copy the TMLE curve; never call longitudinal g-computation one regression; stremr after X38; exact-law witnesses with a three-arm witness; deterministic-policy reduction; a registered study | first-hand |
| roadmap, beta readiness | `docs/roadmap.md:283-284` | "sequential g-computation and IPW are available over a declared subset, with correctly scoped uncertainty" | first-hand |
| R `ltmle` 1.3-0 | `cran/ltmle` tag `1.3-0` (a130933), `R/ltmle.R:662-723` `CalcIPTW` | ltmle's IPTW for one regime is a quasi-binomial intercept-only GLM with weight `1/cum.g` on uncensored regime followers, so the estimate is the Hajek ratio `sum(wY)/sum(w)`. Its IC is `w X (Y - m)` normalized, with no mechanism term, so ltmle's IPTW variance ignores the estimation of `g` | first-hand |
| R `ltmle` 1.3-0 | `R/ltmle.R:331` (`gbounds=c(0.01, 1)`, `SL.library="glm"`), `R/ltmle.R:752-760` (`stratify`), `R/ltmle.R:1119-1150` `UpdateQ` with `gcomp=TRUE` (no update), `R/ltmle.R:635` ("Robust variance estimate is not currently available with gcomp") | `gcomp=TRUE` is the untargeted ICE with quasi-binomial `glm` Q fits. With `stratify=FALSE` each Q regression pools every uncensored row and puts the treatment in the design; `stratify=TRUE` fits on the regime followers only, which is `cleverly`'s recursion. ltmle reports no valid gcomp variance | first-hand |
| stremr master `e075f71` | `osofr/stremr`, `R/main_estimation.R`, `R/MSM_*.R`, `R/QlearningClasses_SDR.R` | to audit in step 5.4: `fit_GCOMP`, `directIPW`, `survNPMSM`, category-valued exposures | cloned; audit pending (after X38) |
| Bang and Robins (2005), *Biometrics* 61(4):962-973 | doi:10.1111/j.1541-0420.2005.00377.x | the iterated conditional expectation form of the g-formula | **not read here** (paper sites blocked); citation question C1 |
| Robins, Hernán and Brumback (2000), *Epidemiology* 11(5):550-560 | doi:10.1097/00001648-200009000-00011 | IPW of a marginal structural model; the stabilized (Hajek) weights | **not read here**; C2 |
| Stefanski and Boos (2002), *The American Statistician* 56(1):29-38 | doi:10.1198/000313002753631330 | the M-estimation sandwich for stacked estimating equations | **not read here**; C3. The "stacked estimating equation" standard step (`docs/roadmap.md:383`, Saul and Hudgens 2020) already covers it in the package's own rule |
| Lunceford and Davidian (2004), *Stat Med* 23(19):2937-2960 | doi:10.1002/sim.1903 | IPW with an estimated parametric propensity: the stacked variance is smaller than the known-propensity variance (the fixed-weight curve is conservative) | **not read here**; C4 |
| Ertefaie, Hejazi and van der Laan (2023), *Biometrics* 79(2):1029-1041 | doi:10.1111/biom.13719 | nonparametric IPW with an undersmoothed HAL propensity is asymptotically linear: a reopen route for the data-adaptive status | **not read here**; C5 |

Citation questions go to the coordinator, which relays them to the research session on Eric's
machine. The plan does not depend on any unread locator for a step: every step is in the
Eligibility table (section 2.6). The docs cite only what the research session confirms.

- **C1.** Bang and Robins (2005): the section and equation that state the iterated conditional
  expectation (sequential regression) form of the longitudinal g-formula.
- **C2.** Robins, Hernán and Brumback (2000): the section and equation of the stabilized weights,
  and whether the paper normalizes the weights by their sum (Hajek) or by n.
- **C3.** Stefanski and Boos (2002): the section and equation of the sandwich variance
  `A^-1 B A^-T` for stacked estimating equations, and its regularity conditions.
- **C4.** Lunceford and Davidian (2004): the section and equation that show the IPW variance with
  an estimated parametric propensity is at most the variance with the known propensity.
- **C5.** Ertefaie, Hejazi and van der Laan (2023, *Biometrics*): the theorem that gives the
  asymptotic linearity of IPW with an undersmoothed HAL propensity, and whether it covers more
  than one time point.

## 1. Scope

### 1.1 What ships

Two longitudinal estimators beside `LTMLE`, `SDR` and `IPSI`, on the shared
`_SequentialEstimator` machinery (`src/cleverly/longitudinal/estimator.py:2976`), so that plans,
data preparation, the mechanism, reporting, contrasts, bands, the bootstrap and persistence are
the shipped ones.

| class | estimator | estimate |
| --- | --- | --- |
| `SequentialGComputation` | the iterated conditional expectation (ICE) plug-in: the untargeted backward recursion, `psi = P_n Qbar_1` | the shipped `fit_regimen` recursion with no fluctuation, carrying the initial prediction |
| `SequentialIPW` | inverse probability weighting by the cumulative intervention ratio `prod_s pi_s / prod_s g_s c_s` at the observed arms | `normalization="hajek"` (default) or `"horvitz_thompson"` |

Functional forms `gcomp()` and `ipw()` sit beside `ltmle()` and `sdr()`
(`estimator.py:5011-5104`). Study methods `GComputationMethod` and `IPWMethod` sit beside
`SDRMethod` (`src/cleverly/methods.py:1021`) and in `study.py`'s availability table
(`study.py:3239`, `3418`).

A package learner, `cleverly.learners.GLM`, is the declared parametric model. It fits by Newton
(IRLS) with no penalty, with a binomial family (a fractional target in `[0, 1]` is the
quasi-binomial fit that ltmle's `glm(family=quasibinomial())` runs), a multinomial family for a
categorical node, and a Gaussian family with the identity link. An optional
`interactions` degree builds a fixed polynomial design from the node design (no data-dependent
step). The stacked curve reads its coefficients, design and fit rows exactly.

Supported targets, both estimators unless the row says otherwise:

| axis | supported |
| --- | --- |
| policies | static and dynamic regimens (`Regimen`, `DynamicRegimen`, rules), known stochastic policies at binary and categorical nodes, and an odds tilt whose node mechanism is declared known (translated into a known policy, as `_resolve_tilts` does, `estimator.py:3098`) |
| outcomes | an end-of-study binary or bounded continuous outcome; a survival risk curve; competing-risk cumulative incidences |
| design | censoring nodes; known observation weights; clusters (`id=`); declared known node mechanisms (`LongitudinalData.known_mechanisms`) |
| results | levels, contrasts (`ate`, `rr`, `or`), `rmst`/`rmtl`, curves, bands, `save`/`load`, the full-refit bootstrap |
| g-computation only | modified treatment policies (`Shift`, `Scale`, `Piecewise`, `ModifiedPolicy`) at continuous and categorical nodes: the recursion evaluates each node regression at the policy's dose, which needs no density ratio |

### 1.2 Inference rule

| fit | status | curve |
| --- | --- | --- |
| every regression the estimator reads is a `GLM`, a declared known factor, a constant node, or a node with no censored unit | `influence_curve` (then the shipped `few_cluster_plugin` and `constant_node_plugin` rules) | the stacked estimating-equation curve of section 2.3 or 2.4 |
| any regression the estimator reads is another learner | new status `adaptive_baseline_plugin` | point estimate; the diagnostic curve of section 2.5 under `plugin_std_error` |

"Reads" is estimator-specific. G-computation reads the outcome and pseudo-outcome regressions
only. IPW reads the treatment and censoring mechanisms only. So an IPW fit with a `GLM`
mechanism and the default outcome learner never fits an outcome regression and is inferential.

The full-refit bootstrap stays available. For an `influence_curve` fit it is a second valid
interval (a regular parametric M-estimator). Under `adaptive_baseline_plugin` the record's
`bootstrap_note` calls it a diagnostic.

### 1.3 Refused, with text

Each refusal is a pre-fit `CapabilityError` (or `ValueError` for a bad value) with a pinned test.

| request | estimator | text (final wording in implementation; content fixed here) |
| --- | --- | --- |
| `n_folds > 1` or a `CrossFitting` | both | "`SequentialGComputation` fits in sample. Its interval is the stacked estimating equation of in-sample parametric fits. With a data-adaptive learner neither baseline has a root-n result, in sample or cross-fitted, and cross-fitting does not remove the first-order bias of a plug-in or IPW estimate. For a cross-fitted analysis fit LTMLE or SDR." |
| `msm=` | both | "a working model over regimens is fitted by LTMLE(msm=...) or SDR(msm=...). X41 ships levels and contrasts only." |
| `alpha`, `max_iter`, `tol` | both | the SDR pattern (`methods.py:51`): "the g-computation and IPW estimators fit no fluctuation" |
| an odds tilt with an estimated mechanism | both | "an incremental policy depends on the observed treatment law, so its estimator needs a mechanism term (Kennedy 2019). Fit IPSI(...)". Reuses `LTMLE_TILT_REFUSAL`'s content |
| a modified treatment policy | IPW | "IPW of a modified treatment policy needs the density ratio of the shifted law at each node. Fit SequentialGComputation, LTMLE or SDR" |
| `ratio=`, `density_bins=` | IPW | refused (no ratio is estimated); on g-computation they are refused too, because the recursion predicts at the dose and estimates no ratio |
| `outcome_learner`, `pseudo_learner` | IPW | refused: IPW fits no outcome regression |
| `treatment_learner`, `censoring_learner` | g-computation | accepted and used for the diagnostics only (the shipped positivity and support reports read the mechanism). The docs say the estimate does not read them. **Open question Q4** |

### 1.4 Out of scope

- Parametric forward simulation (NICE g-formula) is X45. The class name avoids "g-formula" for
  that reason, and the docs say ICE and NICE are different estimators of one target.
- Sandwich inference for scikit-learn `LogisticRegression` or `LinearRegression`. X26 builds the
  recognizer for those, with its penalty rules. X41 needs the score of every node model and the
  quasi-binomial fit of a fractional target, which scikit-learn has no model for. Q2.

## 2. Theory

Notation follows `src/cleverly/longitudinal/sequential.py:1-110`. Nodes `t = 1..T`, history
`H_t`, intervention density `pi_t(a | H_t)` (an indicator at a label or rule node, `q_t` at a
policy node), mechanism `g_t(a | H_t)` and retention `c_t(H_t, a)`, observation weight `w` with
mean one. `R_t(O)` is the indicator that the unit is uncensored through `t`, has positive
intervention density at every node through `t`, and (survival) is event-free before `t`.
`lambda_t = prod_{s<=t} pi_s(A_s | H_s) / prod_{s<=t} g_s(A_s | H_s) c_s(H_s, A_s)`, bounded as
the shipped `cumulative` does (`sequential.py:316-366`).

### 2.1 Identification

The same target and assumptions as `LTMLE` (sequential exchangeability, consistency, positivity
of the intervention density). Nothing new. The ICE form is the shipped recursion
(`sequential.py:7-17`). The IPW form follows from the same assumptions:
`E[Y(pi)] = E[lambda_T(O) R_T(O) Y]` (end of study). For a survival risk at horizon `k`,
`P(Y_k(pi) = 1) = sum_{t<=k} E[lambda_t R_t dY_t]` with `dY_t = Y_t (1 - Y_{t-1})`, the event at
`t`; each term is the end-of-study identity at node `t`. A competing cause `j` replaces `dY_t` by
the cause-`j` event at `t`.

### 2.2 Estimators

**G-computation.** `Qbar_{T+1} = Y`; for `t = T..1`, regress the pseudo-outcome on the design of
`H_t` among `R_t = 1` rows, and predict at the plan's arm (or average the per-arm predictions with
`q_t` at a policy node, or predict at the policy's dose at an MTP node). `psi = P_n w Qbar_1`.
Survival composes `Z_t = Y_t + (1 - Y_t) Qbar_{t+1}` (`sequential.py:66-79`). This is
`fit_regimen` with the fluctuation skipped and `targeted = initial` carried at every node.

**IPW, Horvitz-Thompson.** End of study: `psi = P_n[w lambda_T R_T Y]`. Survival:
`psi_k = P_n[w sum_{t<=k} lambda_t R_t dY_t]`.

**IPW, Hajek.** End of study: `psi = P_n[w lambda_T R_T Y] / P_n[w lambda_T R_T]` (ltmle's
`CalcIPTW`). Survival: the IPW discrete hazard
`h_t = P_n[w lambda_t R_t Y_t] / P_n[w lambda_t R_t]` over units event-free before `t`, and
`psi_k = 1 - prod_{t<=k} (1 - h_t)`. Competing risks: cause-specific hazards `h_{jt}` with the
same denominators, and the Aalen-Johansen product
`F_j(k) = sum_{t<=k} S(t-1) h_{jt}`, `S(t) = prod_{s<=t}(1 - sum_j h_{js})`. Hajek is the
default because it stays in the outcome range and matches ltmle; the docs say the two are
different finite-sample estimators of one target.

On the `[0, 1]` scale the recursion uses (`seed_carried`, `sequential.py:1390`), every estimator
then maps back with the shipped scaler. With `q_bounds=None` the scale comes from the observed
outcomes (`_inference_status.py` `HELD_OUT_SCALE`). For the Gaussian `GLM` the map cancels
exactly. For the quasi-binomial `GLM` the estimate moves with the scale, but the sample minimum
and maximum of a bounded outcome converge at rate `n^-1` when the density at the bounds is
positive, so the scale adds no root-n term. The docs recommend a declared `q_bounds` and the
studies declare it.

### 2.3 G-computation curve (stacked)

Each node `t` with a `GLM` solves
`U_t(beta_t, beta_{t+1}) = P_n[w R_t phi_t (Z_t(beta_{t+1}) - m_t(phi_t^T beta_t))] = 0`, with
`phi_t` the GLM design at the observed history, `m_t` the inverse canonical link (expit or
identity), and `Z_t(beta_{t+1})` the pseudo-outcome built from the later node's prediction at
the plan (for `t = T`, `Z_T = Y` or `Y_T`). The target equation is
`P_n[w (Qbar_1(beta_1) - psi)] = 0`. Stacking `(beta_1..beta_T, psi)` gives a block-triangular
Jacobian, and the influence function is

`IF(O) = w (Qbar_1 - psi) + sum_{t=1}^T a_t^T M_t^{-1} w R_t phi_t (Z_t - m_t)`

with `M_t = P_n[w R_t m_t' phi_t phi_t^T]`, `a_1 = P_n[w m'_1(phi*_1 beta_1) phi*_1]` (the
derivative of the plug-in mean in `beta_1`, at the plan's design `phi*_1`), and the backward
chain `a_{t+1}^T = a_t^T M_t^{-1} P_n[w R_t dZ_t/d beta_{t+1}]`. The derivative of the
pseudo-outcome is

| node `t+1` kind | `dZ_t / d beta_{t+1}` |
| --- | --- |
| label or rule node | `m'_{t+1}(phi*_{t+1} beta_{t+1}) phi*_{t+1}` at the plan's arm |
| policy node | `sum_a q_{t+1}(a | H) m'(phi_{t+1}(a) beta) phi_{t+1}(a)` |
| MTP node | `m'` and `phi` at the policy's dose |
| survival | the above times `(1 - Y_t)` |
| constant node (no learner) | 0, and the node adds no term; the parameter takes `constant_node_plugin` as now |

`P_n` and `M_t^{-1}` are the sample versions, so `P_n IF = 0` exactly (a witness). Clusters sum
`IF` within a cluster, as the shipped curves do. A clipped prediction (`clip=(0, 1)` in
`_fit_node_regression`, `sequential.py:1653`) has derivative zero, which is the derivative of the
estimator as computed; the Gaussian `GLM` is the only family that can clip, and the docs say a
binding clip makes the fit a different estimator.

### 2.4 IPW curve (stacked)

Each estimated mechanism factor `g_s` (binomial or multinomial `GLM`) and `c_s` (binomial) has
its MLE score `S_s(gamma_s)` on its own eligible rows (the rows `fit_mechanism` fits on,
`sequential.py:800`). The HT curve is

`IF = w lambda_T R_T Y - psi - b^T I^{-1} S`, with `b = P_n[w R_T Y d lambda_T / d gamma]`,
`d lambda_T / d gamma_s = -lambda_T d log(g_s c_s)(A_s | H_s) / d gamma_s`,

`I` the block-diagonal information of the mechanism fits and `S` their stacked scores. Hajek is
the ratio of two HT means and takes the delta method:
`IF_hajek = (IF_num - psi IF_den) / P_n[w lambda_T R_T]`, each with its own `b`. Survival HT is
the sum of the node terms; Hajek survival takes the delta method through `h_t` and the product.
A bounded cumulative prefix has derivative zero where the bound binds, which is the derivative
of the estimator as computed. A declared known factor has no score and no term. A policy node's
`pi_s` is fixed and has no term.

**Mechanism term sign witness.** With a correct parametric mechanism the stacked variance is at
most the fixed-mechanism variance (C4). A study cell measures both (5.2, control K2).

### 2.5 Data-adaptive learners: the status and its diagnostic

New member `adaptive_baseline_plugin` in `InferenceStatus` and `NON_INFERENTIAL`
(`src/cleverly/_inference_status.py:44-51`, `183`). Reason content: a g-computation or IPW fit
whose regressions include a data-adaptive learner reports no interval, p-value or standard
error; the estimator solves no efficient influence-curve equation, so its first-order bias term
is of the order of the learner's error, and no result read here makes it negligible; the point
estimate stands; the diagnostic remains under `plugin_std_error` and `plugin_interval`; for an
interval, pass `cleverly.learners.GLM` models or fit `LTMLE` or `SDR`; F32 in docs/roadmap.md
reopens it. Precedence: after `estimated_weight_plugin`, before `few_cluster_plugin`.

Diagnostics:

| estimator | diagnostic curve | label |
| --- | --- | --- |
| g-computation | the efficient influence curve at the untargeted fits, `sum_t clever_t (Qbar_{t+1} - Qbar_t) + Qbar_1 - psi`, which is what ltmle reports for `gcomp=TRUE` | `untargeted-curve se` |
| IPW | the fixed-mechanism curve (the curve of 2.4 without the `b` term) | `fixed-mechanism se` |

`reopened_by="F32"`. The registry test requires a roadmap heading
(`tests/unit/test_inference_status_registry.py:109-112`), so E1 adds a future-investigation row
"F32. Inference for sequential baselines with data-adaptive nuisances": the missing result is an
asymptotic-linearity theorem for longitudinal ICE or IPW with data-adaptive nuisances; C5 is the
point-treatment IPW result that a natural extension would start from. This is new theory, not
deferred work.

### 2.6 Eligibility record

| step | standard step | what it carries |
| --- | --- | --- |
| ICE identification | the shipped LTMLE identification | the target |
| IPW identification | the same assumptions; the end-of-study identity per node for survival (linearity) | the target |
| stacked ICE curve | a stacked estimating equation (`docs/roadmap.md:383`) | the interval under correct GLMs |
| stacked IPW curve | a stacked estimating equation, plus the chain rule through `lambda` | the interval under correct GLMs |
| Hajek forms | the delta method on a fixed number of means; for competing risks a fixed-dimension stack of hazards | the interval |
| known policy weights `q_t`, `pi_t` | the chain rule for a known weight; a finite categorical sum | policy nodes |
| contrasts, `rr`, `or`, `rmst` | linearity and the delta method, on the stacked curves | derived estimates |
| clusters | a cluster as the unit | clustered intervals |

No step reads a reduced regression on an estimated index, so the **linear-remainder pattern does
not apply** (AGENT-BRIEF "Check every interval against the linear-remainder pattern"). The
remainder is the M-estimation remainder `O_P(n^-1)` of smooth parametric equations. The interval
is valid for the target only when every GLM the estimator reads is correctly specified; under
misspecification it is a valid interval for the misspecified limit. The docs state this in the
first paragraph of the contract, and a study control (K1) shows it.

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/learners/glm.py` (new), `learners/__init__.py` | `GLM(family="auto"|"binomial"|"multinomial"|"gaussian", interactions=1, max_iter=100, tol=1e-10)`: Newton/IRLS, `sample_weight`, fractional binomial targets, `classes_`, `predict`, `predict_proba`, `coef_`, `design(x)`, `score(x, y, w)`, `information(x, w)`. `auto` reads the task the engine passes (classification with two classes: binomial; more: multinomial; regression: binomial when the target lies in `[0, 1]`, else Gaussian). A non-converged fit or a singular information raises `DataError` naming the node. Separation (a fitted probability within 1e-10 of 0 or 1) raises `DataError`: an MLE does not exist |
| `src/cleverly/longitudinal/sequential.py` | `Mechanism` and `_NodeRegression` keep the fitted `GLM` objects and their fit masks when the learner is a `GLM` (one in-sample fold). `fit_regimen` takes `targeting=False`, which skips `_fluctuate_node` and carries `initial`. A test pins that predictions recomputed from the stored coefficients equal the stored predictions to 1e-12 |
| `src/cleverly/longitudinal/baselines.py` (new) | `fit_ipw_cell` (HT and Hajek, end of study, survival, competing), `stacked_gcomp_curve`, `stacked_ipw_curve`, the diagnostic curves of 2.5 |
| `src/cleverly/longitudinal/estimator.py` | `SequentialGComputation`, `SequentialIPW` (subclasses of `_SequentialEstimator` with `_estimator = "gcomp"`/`"ipw"`), `_run_gcomp`, `_run_ipw` beside `_run_sdr` (`estimator.py:2526`), the status decision beside `_inference_status` (`estimator.py:2691`), the refusals of 1.3, `gcomp()`, `ipw()`. Defaults: `n_folds=1`; every learner defaults to `GLM()` (Q1) |
| `src/cleverly/_inference_status.py` | the new member and record (2.5) |
| `src/cleverly/methods.py`, `src/cleverly/study.py` | `GComputationMethod`, `IPWMethod`, availability rows and reasons |
| `src/cleverly/longitudinal/__init__.py`, `src/cleverly/__init__.py` | exports |
| `LongitudinalResult.summary()` | names the estimator and, for IPW, the normalization; the diagnostics table shows `max_weight` and `effective_n` for IPW (shipped `RegimenFit.leverage`) |

## 4. Tests

### 4.1 Exact-law witnesses (`tests/unit/test_sequential_baselines.py`)

| id | witness | can fail when |
| --- | --- | --- |
| W1 | a finite law with `T = 2`, binary `W` and `L_2`, binary `A_1`, three-arm `A_2` with nonzero mass on arm 2, censoring at both nodes. Population weights (each support point once, weighted by its probability). Saturated `GLM(interactions=3)` at each node. Both baselines equal the exact g-formula to 1e-10 for a static plan, a rule and a known stochastic policy that puts mass on arm 2 | a node predicts at the wrong arm, a policy weight is dropped, arm 2's column is mis-indexed |
| W2 | W1's law: IPW HT and Hajek equal the g-formula to 1e-10 with oracle mechanisms passed as known; and to 1e-10 with saturated `GLM` mechanisms | a censoring factor is left out of `lambda`, the numerator `pi` is left out |
| W3 | deterministic-policy reduction: a `Stochastic` policy that puts probability 1 on the arm a `Regimen` assigns gives bit-identical estimates and curves to that `Regimen`, for both baselines | the policy path and the label path disagree |
| W4 | survival W1 variant with `T = 3`: g-computation and both IPW forms equal the exact risk curve, and a two-cause variant equals the exact cumulative incidences | `(1 - Y_t)` or the event-at-`t` indicator is wrong |
| W5 | `P_n IF = 0` to 1e-12 for every curve of 2.3 and 2.4 on a random sample | a stacked block uses a different `P_n` from the fit |
| W6 | the stacked curves equal a finite-difference Jacobian of the full estimator: perturb each observation weight by `h` and refit, `(psi(w + h e_i) - psi(w)) / h` against `IF_i / n`, to 1e-5 relative on n = 200 | any term of 2.3 or 2.4 |
| W7 | a nonzero witness of each stacked term: on a law with a nonsaturated GLM, the `b` term of IPW and each `a_t` term of ICE has norm above 1e-3, and dropping it changes the SE by more than 1% | a term vanishes silently |
| W8 | LTMLE agreement: the `SequentialGComputation` estimate equals `RegimenFit`'s untargeted first-node mean from `fit_regimen` with the same learners, bit for bit | the shared recursion forks |
| W9 | ltmle fixture: committed R ltmle 1.3-0 outputs for two small data sets (gcomp with `stratify=TRUE`, IPTW, static and rule regimes, censoring, `gbounds=c(0.01, 1)`, main-terms `Qform`/`gform`, declared `Yrange`). Points agree to 1e-8 | the GLM or the weights differ from the reference |

### 4.2 Mutation controls (each must turn a W test red)

M1 drop the censoring factor from `lambda`; M2 Hajek denominator over all rows instead of
followers; M3 carry the targeted prediction (any fluctuation) in g-computation; M4 policy average
with uniform weights; M5 drop `(1 - Y_t)`; M6 drop the `b` term; M7 drop one `a_t` link of the
chain; M8 arm-2 column off by one; M9 HT survival without the event-at-`t` indicator.

### 4.3 Status, refusal and surface tests

- the status table: GLM everywhere gives `influence_curve`; a SuperLearner in a read regression
  gives `adaptive_baseline_plugin`; IPW with a SuperLearner outcome learner stays inferential
  (it reads none); g-computation with a SuperLearner `treatment_learner` stays inferential.
  `std_error`, `ci`, `pvalue` raise the record's reason under the new status; the plug-in fields
  return values.
- each refusal in 1.3 with its pinned text.
- `save`/`load` round trip of both result types; `summary()` names the estimator and
  normalization.
- the registry test gains the new status; `test_registry.py` gains the estimands, oracle and
  evidence rows (Definition of done, `docs/roadmap.md:465-467`).
- the study workflow: `CausalStudy -> identify -> estimate(method="gcomp" | "ipw") -> assess`.

## 5. Studies

All laws are new modules under `tests/studies/`. `draw_and_fit` returns `replication.PhaseResult`
(memory: required since #285/#290). The pre-queue Opus high design review runs before any queue
entry. Sizes below are provisional; the design test computes them (5.5).

### 5.1 Laws

| law | structure | why |
| --- | --- | --- |
| S (saturated) | `T = 3`, binary `W`, binary `L_t`, binary `A_1`, `A_3`, three-arm `A_2` (mass at least 0.15 on each arm at every history), censoring at each node, binary end-of-study `Y` with treatment-confounder feedback. A survival variant | every ICE regression and every mechanism is in the saturated GLM, so both baselines are correctly specified for static, rule and stochastic plans. Saturation leaves no room for an untargeted-vs-targeted gap, which is fine here: no TMLE claim is tested |
| G (linear Gaussian) | `T = 3`, continuous `W`, `L_t` linear in the past plus Gaussian noise, binary `A_t` logistic in main terms, logistic censoring, `Y` linear in the history, `q_bounds` declared at the population 0.0005 and 0.9995 quantiles | main-terms Gaussian ICE is exactly specified for static plans (2.2 algebra: each conditional mean is linear), and main-terms logistic mechanisms are exact. Non-saturated, so W7's terms are nonzero |
| X (misspecified) | G with an `L_2 x A_1` interaction and a quadratic `L_3` term in `Y` | the main-terms GLMs are wrong: control K1 |

### 5.2 Cells and controls

| family | cells | role | failure it shows |
| --- | --- | --- | --- |
| bias | each estimator x law S, G x plan (static `always`, `never`, the rule, the stochastic policy; contrasts) | gated | an estimator defect |
| calibration and coverage | the stacked SE against the empirical SD (SE-ratio rule), coverage of the 95% interval | gated | a wrong curve |
| K1 misspecification | law X, both baselines with main-terms GLMs | negative control, declared red | that the interval is model-reliant; it must fail, and the page says so |
| K2 fixed-mechanism IPW | law G, the fixed-mechanism SE over the empirical SD | reporting | the `b` term's sign and size: the ratio must exceed 1 (predicted from the design test) |
| K3 first-node-only ICE | law G, the SD of `Qbar_1 - psi` alone over the empirical SD | reporting | that the chain terms matter: the ratio must be below 1 |
| A adaptive | law X with the default learner library on both baselines | reporting, points only | bias against `sqrt(n)` across the ladder; no interval cell. LTMLE beside it on the same draws |
| P parity | R ltmle 1.3-0 paired on law S and G: gcomp (`stratify=TRUE`) and IPTW (Hajek), points per replicate | gated, tolerance 1e-6 | that `cleverly` computes the reference's estimator |

Ladder: n = 500, 1,000, 2,000 for bias and calibration, so the slope of the bias against n shows
consistency. Replicates: the arm-pooled predictive rule of project memory, `R` the smallest
multiple of 400 that gives family-wise pass probability at least 0.95 over the gated calibration
cells, computed from a pilot (expected about 3,000 to 4,000 with the cell count above).

### 5.3 Red-cell reading (declared before the run)

AGENT-BRIEF "Reading a red calibration row" applies. K1's cells are declared red in
`EXPECTED_RED` before the run. K2 and K3 are diagnostics with predicted directions.

### 5.4 stremr (after X38 merges)

Audit stremr `e075f71`: `fit_GCOMP` (ICE on long-form data, stratified by regime?), `directIPW`
(HT or Hajek?), `survNPMSM` (IPW hazards, the Hajek survival form of 2.2), and category-valued
exposure support (the roadmap's multi-arm audit). Pin it in a Docker image from the GitHub
commit with a sha256 of the tarball. Then a paired study on the overlapping cases from a long
panel through X38's `from_long_panel`: survival IPW hazards and ICE on law S's survival variant.
A comparison whose algorithm differs (pooled versus stratified regressions) is labelled a
different estimator of a shared target, per `docs/roadmap.md:409-418`. If stremr fails to build
or the audit finds a defect, the page records it, and the claim rests on the R ltmle parity and
the exact laws (a missing comparator never blocks, `docs/architecture-invariants.md`).

### 5.5 Budget

GLM fits are cheap: a pilot timing goes in the design test. Estimate: about 25 GLM fits per
replicate per estimator, under 0.2 s at n = 2,000, so the Python phase is a few CPU-hours and
qualifies to run in the cloud (memory, 2026-10-14: cloud threads run Python-only parts). The R
ltmle phase goes to the local queue.

## 6. Docs

| page | change |
| --- | --- |
| `docs/technical-reference/sequential-baselines.md` (new) | the contract: targets, the two estimators, the curves of 2.3-2.5 with the Eligibility record, the model-reliance statement, the status, the refusals |
| `docs/technical-reference/index.md`, `evidence.md`, `inference.md` (the status), `scope-and-refusals.md` | rows for the new estimators and status |
| `docs/technical-reference/method-evidence/<study>.md`, `validation-grid.md`, `red-cells.md` | the study page and grid rows |
| `docs/user-guide/longitudinal.md`, `capabilities.md`, `methods-learners.md` (the `GLM` learner) | how and when to use the baselines; why answers differ |
| `docs/api/` | the new classes |
| `docs/roadmap.md` | delete the X41 section and its grid row; X42, X44, X45 dependency cells name the shipped estimators; the readiness bullet stays (it describes the release); add F32 (2.5) to the future investigations grid and its contract |
| `README.md` | the estimator list, if it has one |

Prose ledger and `nox -s docs` per CLAUDE.md.

## 7. Order of work

1. `GLM` learner and its tests (independent).
2. Engine capture of fitted GLMs; `targeting=False` recursion; W8.
3. `SequentialGComputation` with stacked curve; W1, W3-W8.
4. `SequentialIPW` with HT, Hajek, survival, competing; W2, W4-W7.
5. Status, refusals, methods, study integration, persistence.
6. R ltmle fixture W9 (queue item: a short R run, local).
7. Implementation review (Opus medium, high only if a non-obvious blocker), remediation.
8. Study module, design test, pre-queue Opus high design review, Python phase (cloud), R phase
   (local queue).
9. After #297 merges: merge main, stremr audit and runner, its queue item.
10. Docs, post-run review, PR, merge.

## 8. Open questions (with recommendations)

| # | question | recommendation |
| --- | --- | --- |
| Q1 | default learners | `GLM()` main terms for every regression, as ltmle's `SL.library="glm"` default. A baseline is a model-based comparison, and the default then carries an interval. The docs say the default model is main terms and show `interactions=` |
| Q2 | also accept scikit-learn `LogisticRegression`/`LinearRegression` for the stacked curve | no in X41: the package `GLM` gives an exact score and the fractional quasi-binomial fit. X26's recognizer can widen it later without a contract change |
| Q3 | class names | `SequentialGComputation` and `SequentialIPW`; functions `gcomp`, `ipw`; methods `"gcomp"`, `"ipw"` |
| Q4 | g-computation and mechanism learners | fit them for the positivity and support diagnostics, since the beta objective asks for support reports beside every estimator; `treatment_learner=None` still fits the default `GLM` |
| Q5 | Hajek or HT default | Hajek (bounded, ltmle's choice); HT on request |
| Q6 | IPW `g_bounds` default | the LTMLE default `(0.01, 1)` on the cumulative product, as ltmle's `gbounds`, so the two report the same truncation; the docs call truncation a change of estimator and point to `longitudinal_truncation_curve` |
| Q7 | g-computation for MTPs | ship it: the recursion already predicts at the policy dose, and X42's pricing tutorial needs a baseline there |
