# X41 plan: sequential g-computation and IPW baselines (rev 2)

## Rev 2: plan review remediated (2026-10-14)

`X41-plan-review.md` (Opus high): 3 blockers, 11 majors, 13 minors, 2 nits. All adopted. The
reviewer's scripts are in `reviews/x41/` (`toy_curves.py` checks both corrected curves against
central finite differences to 4e-10 and gives SE ratios 0.97 to 0.99 over 2,000 replicates).
Rev 1 is kept as `_x41_plan_rev1.md`. Source answers C1-C5 are in `X41-sources.md`.

| finding | remediation | section |
| --- | --- | --- |
| B1 law S has no MLE | replaced by low-dimensional laws D2 (discrete, T = 2) and its survival and competing variants, with a design test that checks exact specification on the population support and the MLE existence probability at each n | 5.1, 5.5 |
| B2 law G | bounded (uniform) noise, `q_bounds` at the theoretical support, `GLM(family="gaussian")` declared, the rule reads a binary baseline covariate, the stochastic policy is history-free; the design test shows the clip never binds at the population fit | 5.1 |
| B3 curve formulas | 2.3 uses `N_t = P_n[w R_t phi_t (dZ_t/d beta_{t+1})^T]`; 2.4 has `+ b^T I^-1 S`; the 2.3 table adds the policy first node, MTP branches and the all-cause factor | 2.3, 2.4 |
| M1 W8 | the recursion reuses `_untargeted_recursion_in_fold` with every row; W8 compares to it, and W10 is an independent numpy ICE | 3, 4.1 |
| M2 W3 | `GLM` aliases columns (done: `src/cleverly/learners/glm.py`); W3 runs on the non-collapsed policy path | 4.1 |
| M3 saturation | `interactions=k` takes products of distinct columns; a zero product (two levels of one block) is aliased; each test and law states its node cell and parameter counts | 3, 4.1, 5.1 |
| M4 mutation map | the 4.2 table names the witness and law for each mutation; M3 and M9 rewritten | 4.2 |
| M5 K1 | law X misspecifies the mechanisms too; the design test computes the K1 power per estimator | 5.1, 5.2 |
| M6 ltmle parity | a binary law, two ltmle calls (gcomp `stratify=TRUE` with a W-and-L `Qform`; IPTW `stratify=FALSE` with `gform` equal to `history_design`), `Yrange = q_bounds`, `GLM(family="binomial")`, tolerance 1e-6 (P) and 1e-7 (W9) | 4.1, 5.2 |
| M7 `weights_estimated` | `estimated_weight_plugin`, with its reason extended to name the baselines | 1.2, 2.5 |
| M8 IPW boundary nodes | `constant_node_plugin` on every IPW parameter that reads a node with no event among followers, or an end-of-study node whose followers hold one value | 1.2, 2.4 |
| M9 scale | a binomial-family `GLM` on a continuous outcome with `q_bounds=None` refuses before fitting | 1.3, 2.2 |
| M10 cells | calibration cells for survival (ICE, HT, Hajek), competing risks, three arms, HT, MTP g-computation, and weights | 5.2 |
| M11 replay | the replay recipe stores the learner-dependent status inputs; IPW offers the truncation curve, g-computation refuses it; config literal, titles, capability sweep rows | 1.3, 3 |
| m1 | one `summary_label`, `baseline diagnostic se`; the reason names both curves | 2.5 |
| m2 | the GLM method is `score_contributions` (done) | 3 |
| m3 | `auto` reads the target dtype (done; documented) | 3 |
| m4 | both Methods default to `CrossFitting(enabled=False)` | 3 |
| m5 | a mechanism failure on a g-computation fit degrades the diagnostics with a warning; `density_bins` and `ratio` are accepted there for the support diagnostics | 1.3, 3 |
| m6, m12 | W6 uses central differences, `IF_i / (n w_i)`, and test GLMs at `tol=1e-14`; W5 is relative 1e-10 | 4.1 |
| m7 | K2 is predicted per normalization; only a powered reading is gated as a direction | 5.2 |
| m8 | clusters inherit LTMLE's few-cluster floor, stated; no clustered cell | 2.6, 6 |
| m9 | docs and tests list completed | 6 |
| m10 | the status reason names a data-adaptive learner and any non-`GLM` model | 2.5 |
| m11 | a bootstrap draw that raises `DataError` is counted and reported, never dropped (the shipped bootstrap failure accounting) | 1.2 |
| m13 | `g_bounds` on g-computation changes no estimate, only the diagnostic; the docs say so | 6 |
| n1, n2 | line refs fixed; the refusal names the called estimator | 1.3 |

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
| `weights_estimated=True` (M7) | `estimated_weight_plugin`, by the shipped precedence | the stacked curve as a diagnostic |
| a parameter whose ICE regression or IPW node reads a constant target (M8) | `constant_node_plugin` on that parameter and on every contrast and `rmst` that reads it | as now |

"Reads" is estimator-specific. G-computation reads the outcome and pseudo-outcome regressions
only. IPW reads the treatment and censoring mechanisms only. So an IPW fit with a `GLM`
mechanism and the default outcome learner never fits an outcome regression and is inferential.

The full-refit bootstrap stays available. For an `influence_curve` fit it is a second valid
interval (a regular parametric M-estimator). Under `adaptive_baseline_plugin` the record's
`bootstrap_note` calls it a diagnostic. A bootstrap draw whose `GLM` raises `DataError`
(separation in a resample) is counted and reported by the shipped bootstrap failure accounting,
never dropped silently (m11).

### 1.3 Refused, with text

Each refusal is a pre-fit `CapabilityError` (or `ValueError` for a bad value) with a pinned test.

| request | estimator | text (final wording in implementation; content fixed here) |
| --- | --- | --- |
| `n_folds > 1` or an enabled `CrossFitting` | both | "`{estimator}` fits in sample. Its interval is the stacked estimating equation of in-sample parametric fits. With a data-adaptive learner neither baseline has a root-n result, in sample or cross-fitted, and cross-fitting does not remove the first-order bias of a plug-in or IPW estimate. For a cross-fitted analysis fit LTMLE or SDR." |
| `msm=` | both | "a working model over regimens is fitted by LTMLE(msm=...) or SDR(msm=...). X41 ships levels and contrasts only." |
| `alpha`, `max_iter`, `tol` | both | the SDR pattern (`methods.py:51`): "the g-computation and IPW estimators fit no fluctuation" |
| an odds tilt with an estimated mechanism | both | "an incremental policy depends on the observed treatment law, so its estimator needs a mechanism term (Kennedy 2019). Fit IPSI(...)". Reuses `LTMLE_TILT_REFUSAL`'s content |
| a modified treatment policy | IPW | "IPW of a modified treatment policy needs the density ratio of the shifted law at each node. Fit SequentialGComputation, LTMLE or SDR" |
| `ratio=`, `density_bins=` | IPW | refused (no ratio is estimated). G-computation accepts them: they set the density that its support diagnostics read at a continuous MTP node (m5) |
| a continuous outcome, a binomial-family `GLM` in a read regression, and `q_bounds=None` (M9) | g-computation | "the quasi-binomial GLM fits the outcome on a scale taken from the observed range, so its estimate moves with the sample extremes and has no fixed limit for an unbounded outcome. Declare q_bounds= at the outcome's known support, or pass GLM(family='gaussian')" |
| `longitudinal_truncation_curve` on a g-computation result (M11) | g-computation | "a g-computation estimate reads no treatment mechanism, so g_bounds does not move it and no truncation curve exists. Fit SequentialIPW or LTMLE for a truncation curve" |
| `outcome_learner`, `pseudo_learner` | IPW | refused: IPW fits no outcome regression |
| `treatment_learner`, `censoring_learner` | g-computation | accepted and used for the diagnostics only (the shipped positivity and support reports read the mechanism). The docs say the estimate does not read them. A `DataError` from the diagnostic mechanism fit (such as `GLM` separation) degrades the diagnostics with a warning and never stops the fit (m5). The shipped `preflight_mechanism_support` still runs and refuses, because identification needs positivity whatever the estimator |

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
positive, so the scale adds no root-n term. This holds only for an outcome with
bounded support and a density bounded away from zero at both ends (M9). A continuous outcome
under a binomial-family `GLM` with `q_bounds=None` therefore refuses (1.3). The studies declare
`q_bounds`.

### 2.3 G-computation curve (stacked; rev 2 corrects the chain, B3)

Each node `t` with a `GLM` solves
`U_t(beta_t, beta_{t+1}) = P_n[w R_t phi_t (Z_t(beta_{t+1}) - m_t(phi_t^T beta_t))] = 0`, with
`phi_t` the GLM's active design at the observed history, `m_t` the inverse canonical link (expit or
identity), and `Z_t(beta_{t+1})` the pseudo-outcome built from the later node's prediction at the
plan (for `t = T`, `Z_T = Y`, or `Y_T` on a survival fit at horizon `T`). The target equation is
`P_n[w (Qbar_1(beta_1) - psi)] = 0`. Stacking `(beta_1..beta_T, psi)` gives a block-triangular
Jacobian. With

- `M_t = P_n[w R_t m_t' phi_t phi_t^T]` (`p_t x p_t`, the GLM's `information` over `n`),
- `N_t = P_n[w R_t phi_t (dZ_t / d beta_{t+1})^T]` (`p_t x p_{t+1}`),
- `a_1 = P_n[w dQbar_1 / d beta_1]` (the derivative of the plug-in mean),
- `a_{t+1}^T = a_t^T M_t^{-1} N_t` (the backward chain),

the influence function is

`IF(O) = w (Qbar_1 - psi) + sum_{t=1}^T a_t^T M_t^{-1} w R_t phi_t (Z_t - m_t)`.

The derivative of what a node carries, `dQbar_t / d beta_t` at the plan, is

| node kind | `dQbar_t / d beta_t` |
| --- | --- |
| label or rule node | `m'_t(phi*_t beta_t) phi*_t` at the plan's arm (the GLM's `mean_jacobian`) |
| policy node | `sum_a q_t(a | H) m'_t(phi_t(a) beta_t) phi_t(a)` |
| MTP node | `m'_t` and `phi_t` at the policy's dose, summed over the branches with their known probabilities when the policy is stochastic |
| constant node (no learner) | 0; the node adds no term, and the parameter takes `constant_node_plugin` as now |

`dZ_t / d beta_{t+1}` is `dQbar_{t+1} / d beta_{t+1}` on an end-of-study fit, times `(1 - Y_t)` on
a survival fit, and times the all-cause event-free factor `(1 - sum_j Y_{jt})` on a competing-risk
fit. `a_1` uses the same table at node 1. `P_n` and `M_t^{-1}` are the sample versions, so
`P_n IF = 0` (W5). Clusters sum `IF` within a cluster, as the shipped curves do. A clipped
prediction (`clip=(0, 1)`, `sequential.py:1653`) has derivative zero, which is the estimator's
derivative as computed; only the Gaussian family can clip, and the docs say a binding clip makes
the fit a different estimator. The reviewer's `reviews/x41/toy_curves.py` checks this curve
against central finite differences to 3.7e-10 and measures an SE ratio of 0.992 over 2,000
replicates at n = 500.

### 2.4 IPW curve (stacked; rev 2 corrects the sign, B3)

Each estimated mechanism factor `g_s` (binomial or multinomial `GLM`) and `c_s` (binomial) has its
MLE score `S_s(gamma_s)` on its own eligible rows (the rows `fit_mechanism` fits on,
`sequential.py:800`, `at_risk` at 871). Write `f = w lambda_T R_T Y` for the HT summand and
`I` for the block-diagonal information of the mechanism fits over `n`. The HT curve is the
projection

`IF = f - psi + b^T I^{-1} S`, with `b = P_n[w R_T Y d lambda_T / d gamma]`,
`d lambda_T / d gamma_s = -lambda_T d log(g_s c_s)(A_s | H_s) / d gamma_s`,

which equals `f - psi - E[f S^T] I^{-1} S` because `E[f S^T] = -b` under the model. Hajek is the
ratio of two HT means and takes the delta method:
`IF_hajek = (IF_num - psi IF_den) / P_n[w lambda_T R_T]`, each with its own `b`. Survival HT is the
sum of the node terms `w lambda_t R_t Y_t` (`R_t` already holds "event-free before `t`",
`data.py:1398-1410`); Hajek survival takes the delta method through `h_t` and the product; the
competing-risk form takes it through the cause hazards and the Aalen-Johansen sum. A bounded
cumulative prefix has derivative zero where the bound binds, which is the estimator's derivative
as computed; the interval covers the target only where the bound does not bind at the truth. A
declared known factor has no score and no term. A policy node's `pi_s` is fixed and has no term.

A node with no event among its followers (Hajek `h_t = 0`, or an identically zero HT term), and an
end-of-study fit whose followers hold one outcome value, give an identically zero curve term where
the true hazard can be positive. That is the F31 case, so the parameter and everything that reads
it take `constant_node_plugin` (M8).

Toy check (`reviews/x41/toy_curves.py`): HT 3.6e-10 and Hajek 4.3e-10 against central finite
differences with the `+` sign (0.93 and 0.29 with rev 1's sign); SE ratios 0.974 and 0.972.
Lunceford and Davidian (2004), section 3.1, eqs. (14)-(16) (`X41-sources.md`, C4): with a correct
ML-fitted parametric mechanism the stacked variance is at most the fixed-mechanism variance.

### 2.5 Data-adaptive learners: the status and its diagnostic

New member `adaptive_baseline_plugin` in `InferenceStatus` and `NON_INFERENTIAL`
(`src/cleverly/_inference_status.py:44-51`; the table starts at 174). Reason content: a
g-computation or IPW fit that reads a regression fitted by any learner other than
`cleverly.learners.GLM` (a data-adaptive learner, or a parametric scikit-learn model whose score
the package does not stack) reports no interval, p-value or standard error; the estimator solves
no efficient influence-curve equation, so its first-order bias term is of the order of the
learner's error, and no result read here makes it negligible over several time points; the point
estimate stands; the diagnostic remains under `plugin_std_error` and `plugin_interval`; for an
interval, pass `GLM` models or fit `LTMLE` or `SDR`; F32 in docs/roadmap.md reopens it.
Precedence: after `estimated_weight_plugin`, before `few_cluster_plugin`. One
`summary_label`, `baseline diagnostic se` (m1). The diagnostic curve is

| estimator | diagnostic curve |
| --- | --- |
| g-computation | the efficient influence curve at the untargeted fits, `sum_t clever_t (Qbar_{t+1} - Qbar_t) + Qbar_1 - psi`, which is what ltmle reports for `gcomp=TRUE` |
| IPW | the fixed-mechanism curve (2.4 without the `b` term) |

and the reason names both. `reopened_by="F32"`. E1 adds a future-investigation row "F32. Inference
for sequential baselines with data-adaptive nuisances": the missing result is an
asymptotic-linearity theorem for longitudinal ICE or IPW with data-adaptive nuisances. Ertefaie,
Hejazi and van der Laan (2023), section 3, Theorem 1 (`X41-sources.md`, C5), covers IPW with an
undersmoothed HAL propensity at a single time point only, so a natural extension would start
there. This is new theory, not deferred work.

`estimated_weight_plugin` (M7): its reason gains one sentence naming a g-computation or IPW fit
with `weights_estimated=True`, whose stacked curve conditions on the weights.

### 2.6 Eligibility record

| step | standard step | what it carries |
| --- | --- | --- |
| ICE identification | the shipped LTMLE identification; Bang and Robins (2005), section 4, p. 969 (C1) | the target |
| IPW identification | the same assumptions; the end-of-study identity per node for survival (linearity) | the target |
| stacked ICE curve | a stacked estimating equation (`docs/roadmap.md:381`); Stefanski and Boos (2002), section 2 (C3) | the interval under correct GLMs |
| stacked IPW curve | a stacked estimating equation, plus the chain rule through `lambda` | the interval under correct GLMs |
| Hajek forms | the delta method on a fixed number of means; for competing risks a fixed-dimension stack of hazards | the interval |
| known policy weights `q_t`, `pi_t` | the chain rule for a known weight; a finite categorical sum | policy nodes |
| contrasts, `rr`, `or`, `rmst` | linearity and the delta method, on the stacked curves | derived estimates |
| clusters | a cluster as the unit; the LTMLE few-cluster floor is inherited, not measured for the baselines (m8) | clustered intervals |

No step reads a reduced regression on an estimated index, so the **linear-remainder pattern does
not apply** (the reviewer confirmed it: no regression takes `g_n` or `Qbar_n` as a covariate; the
estimated pseudo-outcome is an outcome, carried by the `a_t` chain). The remainder is the
M-estimation remainder of smooth parametric equations. The interval is valid for the target only
when every GLM the estimator reads is correctly specified; under misspecification it is a valid
interval for the misspecified limit. The docs state this in the first paragraph of the contract,
and control K1 shows it.

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/learners/glm.py` (done, `5b3ec1b`..`a902918`) | `GLM(family, interactions, max_iter, tol)`: Newton with a step-size stop (separation raises `DataError`), R-style aliasing of dependent columns on the weighted fit rows, products of distinct columns, `design`, `full_design`, `mean_jacobian`, `score_contributions`, `information`. `auto` reads the target dtype: integer labels give binomial or multinomial, a float target in `[0, 1]` binomial, else Gaussian (m3). 12 tests |
| `src/cleverly/longitudinal/sequential.py` | `cross_fit_predictions` (`_nuisance.py:907-915`) returns the fitted model on a single fold when asked (`keep_models=True`); `Mechanism` and the node regressions keep the `GLM` and its fit mask. The g-computation recursion is `_untargeted_recursion_in_fold` (2335-2386) with every row as `fit_rows` (M1). A test pins that predictions recomputed from the stored coefficients equal the stored predictions to 1e-12 |
| `src/cleverly/longitudinal/baselines.py` (new) | `fit_ipw_cell` (HT and Hajek; end of study, survival, competing), `stacked_gcomp_curve`, `stacked_ipw_curve`, the diagnostic curves, the constant-node detection of M8 |
| `src/cleverly/longitudinal/estimator.py` | `SequentialGComputation`, `SequentialIPW` (`_estimator = "gcomp"`/`"ipw"`), `_run_gcomp`, `_run_ipw` beside `_run_sdr` (2526), the learner-dependent status beside `_inference_status` (2691), the refusals of 1.3, `gcomp()`, `ipw()`; `LongitudinalConfig.estimator` literal (658, 824), `_ESTIMATOR_TITLE` (296); the replay recipe stores the status inputs so `_refit_bound` (4669, status at 4723) restamps the same status (M11); `longitudinal_truncation_curve` (4883) serves IPW and refuses g-computation. Defaults: `n_folds=1`; every learner defaults to `GLM()` (Q1) |
| `src/cleverly/_inference_status.py` | the new member and record; the extended `estimated_weight_plugin` reason |
| `src/cleverly/methods.py`, `src/cleverly/study.py` | `GComputationMethod`, `IPWMethod` with `CrossFitting(enabled=False)` defaults (m4), availability rows and reasons |
| `src/cleverly/assessment.py`, `tests/.../_capability_sweep_support.py` (860-862) | the estimator names in the assessment branches (321, 552) and sweep rows |
| exports | `cleverly.longitudinal`, `cleverly` |
| `LongitudinalResult.summary()` | names the estimator and, for IPW, the normalization; the IPW diagnostics show `max_weight` and `effective_n`; every interval line states the parametric-model condition (Q1) |

## 4. Tests

### 4.1 Witnesses (`tests/unit/test_sequential_baselines.py`)

Every law states each node's design columns, its cell count and its parameter count. Exact-law
tests use population weights over the finite support (each support point once, weighted by its
probability), so the GLM fit is the population fit.

| id | witness | can fail when |
| --- | --- | --- |
| W1 | law D2 (5.1) at population weights: ICE with `GLM(interactions=2)` equals the exact g-formula to 1e-10 for the static plans, the rule and a known stochastic policy with mass on arm 2 | a node predicts at the wrong arm, a policy weight is dropped, arm 2 is mis-indexed |
| W2 | law D2: IPW HT and Hajek equal the g-formula to 1e-10 with oracle mechanisms declared known, and with main-terms `GLM` mechanisms | a factor is left out of `lambda`, the numerator `pi` is left out, the Hajek denominator is wrong |
| W3 | the non-collapsed policy path (`_collapse_point_masses=False`): a policy with probability 1 on the arm a `Regimen` assigns gives the `Regimen`'s estimates and curves to 1e-12, for both baselines; the aliased arm columns leave the GLM (M2) | the policy path and the label path disagree |
| W4 | the survival and competing-risk variants of D2: ICE, HT and Hajek equal the exact risk and incidence curves to 1e-10 | `(1 - Y_t)`, the all-cause factor, or the event-at-`t` term is wrong |
| W5 | `P_n IF = 0` to 1e-10 relative for every curve of 2.3 and 2.4 on a random sample, with test GLMs at `tol=1e-14` (m12) | a stacked block uses a different `P_n` from the fit |
| W6 | each stacked curve equals the central finite difference of the estimator in each observation weight, `IF_i / (n w_i)`, to 1e-6 relative at n = 200 with `h = 1e-5` and `tol=1e-14`, on law G (nonsaturated) and law D2 (m6) | any term of 2.3 or 2.4 |
| W7 | on law G the `b` term of IPW and each `a_t` term of ICE have norm above a floor the design test sets, and dropping one changes the SE by more than a threshold the design test computes from the toy ratios (HT 1.37, Hajek 1.01, ICE 0.135) | a term vanishes silently |
| W8 | the g-computation estimate equals the first-node mean of `_untargeted_recursion_in_fold` with every row, bit for bit (M1) | the shared recursion forks |
| W9 | ltmle fixture on a binary law: committed R ltmle 1.3-0 outputs from two calls (gcomp `stratify=TRUE`, `Qform` of W and L only; IPTW `stratify=FALSE`, `gform` equal to `history_design`), `gbounds=c(0.01, 1)`, `Yrange = q_bounds`, `estimate.time=FALSE`, static and rule regimes, censoring. Points agree to 1e-7 (M6) | the GLM or the weights differ from the reference |
| W10 | an independent numpy ICE and IPW (Newton GLMs written in the test, as `reviews/x41/toy_curves.py`) on law G: points to 1e-10 and curves to 1e-8 | the engine and an independent construction disagree |

### 4.2 Mutation controls (M4)

Each mutation runs once against its witness; the progress file records the red test.

| mutation | witness that fails | law |
| --- | --- | --- |
| M1 drop the censoring factor from `lambda` | W2, W10 | D2, G |
| M2 Hajek denominator over all rows instead of followers | W2 | D2 |
| M3 carry the targeted prediction (a fluctuation) in g-computation | W8, W10 | G (nonzero fluctuation) |
| M4 policy average with uniform weights | W1 | D2 |
| M5 drop `(1 - Y_t)` | W4 | D2 survival |
| M6 drop the `b` term | W6, W7 | G |
| M7 drop one `N_t` link of the chain | W6, W7 | G |
| M8 arm-2 column off by one | W1, W2 | D2 |
| M9 drop the event-free factor of `R_t` in HT survival | W4 | D2 survival |
| M10 flip the sign of `b` | W6 | G |

### 4.3 Status, refusal and surface tests

- status: `GLM` everywhere gives `influence_curve`; a SuperLearner or a scikit-learn
  `LogisticRegression` in a read regression gives `adaptive_baseline_plugin`; IPW with a
  SuperLearner outcome learner stays inferential (it reads none); g-computation with a
  SuperLearner `treatment_learner` stays inferential; `weights_estimated=True` gives
  `estimated_weight_plugin`; an IPW node with no event gives `constant_node_plugin` on its
  parameters. `std_error`, `ci`, `pvalue` raise the record's reason; the plug-in fields return
  values.
- the replay: `longitudinal_truncation_curve` on an adaptive IPW fit restamps
  `adaptive_baseline_plugin`, and `_fitted_replay_matches` holds (M11).
- each refusal in 1.3 with its pinned text, plus the upstream refusals that also reach the
  baselines (learned rules, estimated-density `Stochastic`, continuous static assignments).
- a diagnostic mechanism that separates warns and leaves the g-computation estimate (m5).
- `save`/`load` round trips; `summary()` names the estimator and normalization.
- the registry test gains the new status; `test_registry.py` gains the estimands, oracle and
  evidence rows; `test_documentation_api.py:EXAMPLE_TARGETS` gains the two Methods;
  `test_estimator_contract.py` (130, 160) gains the classes; the capability sweep gains rows.
- the study workflow: `CausalStudy -> identify -> estimate(method="gcomp" | "ipw") -> assess`.

## 5. Studies

One registered study, `sequential-baselines`, with laws as modules under `tests/studies/`.
`draw_and_fit` returns `replication.PhaseResult`. The pre-queue Opus high design review runs
before any queue entry. The numbers below are design targets; the design test computes and pins
every one before the declaration commit.

### 5.1 Laws (rev 2, B1 and B2)

| law | structure | correct models | node counts (cells / params) |
| --- | --- | --- | --- |
| D2 | `T = 2`. Binary `W`; `L_1` on `W`; binary `A_1` on `L_1`; retention `c_1` on `(L_1, A_1)`; `L_2` on `(L_1, A_1)`; three-arm `A_2` on `(L_2, A_1)` (each arm at least 0.15); `c_2` on `(L_2, A_2)`; binary `Y` with `logit = b_0 + b_W W + b_L L_2 + b_A[A_2] + b_{LA} L_2 1{A_2 = 2}` | outcome regressions `GLM(interactions=2)`: `Q_2` is additive in `(W, L_2)` among static or rule followers, and needs `L_2 x arm` at a policy node; `Q_1` is a function of `(W, L_1)`, saturated by the pairwise term. Mechanisms main-terms `GLM` | node 1: 4 / 4; node 2 (static): 8 / 7; node 2 (policy): 24 cells / 15 params after aliasing. Mechanisms: `g_1` 4 / 3, `c_1` 8 / 4, `g_2` 16 / 2 x 5, `c_2` 48 / 7 |
| D2S, D2C | D2 with an event `Y_1` after node 1 on `(L_1, A_1)` and `Y_2` on `(W, L_2, A_2)`; D2C has two causes at each node, multinomial on the same terms | as D2; at node 1 `Z_1 = Y_1 + (1 - Y_1) Qbar_2` is a function of `(W, L_1, A_1, Y_1)` among followers | as D2 |
| D2B | D2 with a binary `A_2` | as D2 | ltmle parity law (M6) |
| G | `T = 3`. `W ~ U(-1, 1)`, binary `V`; `L_t = 0.3 W + 0.5 L_{t-1} - 0.4 A_{t-1} + U(-1, 1)`; binary `A_t` logistic main terms in `(W, V, L_t, A_{t-1})`; retention logistic main terms; `Y = 1 + 0.5 W + 0.3 V + 0.6 L_3 - 0.8 A_3 + U(-1, 1)`; `q_bounds` at the theoretical support of `Y` | `GLM(family="gaussian")` main terms for ICE: every conditional mean is linear for a static plan and for the rule `A_t = V` (B2); main-terms logistic mechanisms. The design test shows the population fit never reaches the clip | node `t`: continuous; params `2 + t` plus history |
| GM | `T = 2`, continuous `A_t = 0.5 L_t + U(-1, 1)`, `Y` linear in `(W, L_2, A_2)`, a modified policy that lowers `A_t` by 0.5 where the result stays in the conditional support and keeps it elsewhere | Gaussian ICE is exact for the policy (Q7) | as G |
| X | G with `0.4 L_3^2` in `Y` and `0.5 L_t^2` in `logit g_t` and in `logit c_t` | main-terms GLMs are wrong for ICE and for the mechanisms (M5) | as G |

The design test, before declaration: (a) exact specification: at population weights over D2's
support, and at a 10^6-row draw of G, GM and X, each declared GLM's population fit reproduces the
true regression (D2: to 1e-10; G, GM: residual mean zero against every design column to 1e-3); (b)
MLE existence: the probability that every node's GLM converges without separation at each n,
from 2,000 draws; the ladder starts where it is at least 0.999, and a `DataError` replicate
counts as a failure under the declared failure bound, never dropped; (c) the K1 power; (d) the K2
and K3 predicted ratios; (e) the replicate count.

### 5.2 Cells and controls

Estimators: ICE, IPW-Hajek, IPW-HT.

| family | cells | role | failure it shows |
| --- | --- | --- | --- |
| bias and calibration, end of study | D2: static `(1, 2)`, static `(0, 0)`, the rule, the stochastic policy, the contrast; G: static always and never, the rule, the contrast; each x 3 estimators | gated | an estimator defect or a wrong curve |
| survival and competing (M10) | D2S risk at horizons 1 and 2 for static `(1, 2)` and its contrast; D2C cause-1 incidence at horizon 2; x 3 estimators | gated | the survival and Aalen-Johansen curves |
| MTP (M10) | GM, ICE, the policy mean and the contrast with the observed law | gated | the MTP derivative row |
| weights (M10) | D2 with known weights `w = 1 + 0.5 W`, static `(1, 2)`, ICE and Hajek | gated | the weighted equations |
| K1 misspecification | X, all three estimators | negative control, declared red, power computed (M5) | that the interval is model-reliant |
| K2 fixed-mechanism IPW | G, the fixed-mechanism SE over the empirical SD, per normalization | reporting; a direction gated only where the design test shows it powered (m7) | the `b` term's sign and size |
| K3 first-node-only ICE | G, the SD of `Qbar_1 - psi` alone over the empirical SD | reporting, predicted below 1 | that the chain terms matter |
| A adaptive | X with the default learner library on ICE and IPW, LTMLE beside it on the same draws | reporting, points only | bias against `sqrt(n)`; no interval |
| P parity | R ltmle 1.3-0 on D2B and G (binomial `GLM`, `Yrange = q_bounds`): the two calls of W9, points per replicate | gated, 1e-6 | that `cleverly` computes the reference estimators |

Ladder: three sizes, chosen by the design test from (b); bias is read across them for consistency.
Replicates: the arm-pooled predictive rule of project memory, `R` the smallest multiple of 400
that gives family-wise pass probability at least 0.95 over the gated calibration cells (the
reviewer estimates about 4,000 at about 50 gated cells).

### 5.3 Red-cell reading (declared before the run)

AGENT-BRIEF "Reading a red calibration row" applies. K1's cells are in `EXPECTED_RED` before the
run. K2 and K3 carry predicted directions.

### 5.4 stremr (after X38 merges)

Audit stremr `e075f71`: `fit_GCOMP` (ICE on long-form data; pooled or stratified regressions),
`directIPW` (HT or Hajek), `survNPMSM` (IPW hazards, the Hajek survival form of 2.2), and
category-valued exposure support. Pin it in a Docker image from the GitHub commit with the
tarball's sha256. Then a paired comparison on the overlapping cases from a long panel through
X38's `from_long_panel`: survival IPW hazards and ICE on D2S with binary nodes. A differing
algorithm is labelled a different estimator of a shared target (`docs/roadmap.md:409-418`). If
stremr fails to build or the audit finds a defect, the page records it, and the claim rests on the
ltmle parity and the exact laws.

### 5.5 Budget

About 25 GLM fits per replicate per estimator, under 0.2 s at n = 2,000; the design test times a
pilot. The Python phase is a few CPU-hours and runs in the cloud (memory, 2026-10-14). The R
ltmle and stremr phases go to the local queue.

## 6. Docs

| page | change |
| --- | --- |
| `docs/technical-reference/sequential-baselines.md` (new) | the contract: targets, the two estimators, the curves of 2.3-2.5 with the Eligibility record, the model-reliance statement, the status, the refusals, the inherited few-cluster floor (m8), `g_bounds` on g-computation changing only the diagnostic (m13) |
| `docs/technical-reference/index.md`, `evidence.md`, `inference.md` (the status and its precedence row), `scope-and-refusals.md`, `natural-extension-verdicts.md` (the 2.6 record), `longitudinal-tmle.md` (the "Reach for" lines 23-26 and the refusal tables) | rows for the new estimators and status |
| `docs/references.md` | Bang and Robins (2005), Stefanski and Boos (2002), Lunceford and Davidian (2004), Ertefaie et al. (2023), at the locators in `X41-sources.md` |
| `docs/architecture-invariants.md` (the shared-machinery paragraph near 584) | the baselines on `_SequentialEstimator` |
| `docs/technical-reference/method-evidence/sequential-baselines.md`, `validation-grid.md`, `red-cells.md` | the study page and grid rows |
| `docs/user-guide/longitudinal.md`, `capabilities.md`, `methods-learners.md` (`GLM`) | how and when to use the baselines; why answers differ |
| `docs/api/` (`methods.md`, `object-index.rst`, the longitudinal and learners pages) | the new classes |
| `docs/roadmap.md` | delete the X41 section and its grid row; X42, X44 and X45 dependency cells name the shipped estimators; the readiness bullet stays; add F32 to the future investigations grid with its contract |
| `README.md` | the estimator list, if it has one |

Prose ledger and `nox -s docs` per CLAUDE.md.

## 7. Order of work

1. `GLM` learner (done).
2. Model capture on single-fold fits; the untargeted recursion; W8, W10.
3. `SequentialGComputation` with the stacked curve; W1, W3-W7.
4. `SequentialIPW` with HT, Hajek, survival, competing; W2, W4-W7.
5. Status, refusals, replay, methods, study integration, persistence; 4.2 mutations.
6. R ltmle fixture W9 (a short local queue item).
7. Implementation review (Opus medium; high only for a non-obvious blocker), remediation.
8. Study module and design test, pre-queue Opus high design review, Python phase (cloud), R phase
   (local queue).
9. After #297 merges: merge main, stremr audit and runner, its queue item.
10. Docs, post-run review, PR, merge.

## 8. Open questions, answered (rev 2)

| # | question | decision |
| --- | --- | --- |
| Q1 | default learners | `GLM()` main terms for every regression, as ltmle's `SL.library="glm"`; M9 refuses the binomial family on an unbounded continuous outcome; `summary()` states the parametric-model condition beside every interval |
| Q2 | scikit-learn models in the stacked curve | no in X41; the status reason names them (m10) |
| Q3 | names | `SequentialGComputation`, `SequentialIPW`; `gcomp`, `ipw`; methods `"gcomp"`, `"ipw"` |
| Q4 | mechanism learners on g-computation | fitted for the diagnostics; a fit failure degrades the diagnostics only (m5) |
| Q5 | normalization default | Hajek, as ltmle's `CalcIPTW` |
| Q6 | IPW `g_bounds` default | `(0.01, 1)` on the cumulative product; the truncation curve serves IPW (M11) |
| Q7 | g-computation for MTPs | ship it, with the branch derivative (2.3), the support diagnostics, and the GM cells |
