# X130 survey: nuisance-validation tools beyond the X130 plan

2026-11-30. Research only; no code changed. **Where they differ, the scope files
`rows/X131/scope.md` to `rows/X133/scope.md` and `rows/X130/progress.md` supersede sections 2 to 4
here; the reviews `split-review.md` and `split-review-2.md` withdrew several claims below (competing
risks, the attribution of the slope's insensitivity, SNMM coverage, test (3.2), the IF33 mutation).** cleverly-tmle cited at main `69f2ff1e`. X130 plan cited
at Rev 5 (`guide/learner-assessment/plan.md`). Scratch downloads in `/tmp/claude-0/x130-survey/dl/` (not kept).

Frame (Eric, 2026-11-29 and 2026-11-30, `guide/decisions.md`): (1) bring your own nuisance
estimator; (2) own its validation; (3) the library provides the tools for that validation. This
survey looks only for tools of kind (3) that X130 does not already plan, family by family. A
candidate that would select, calibrate or tune the learner for the user is an estimator change, and
a candidate that would print "adequate" is certification; both are dropped (section 4.3).

## 1. Sources

Read first-hand unless the last column says otherwise. arXiv, PMLR, PyPI, CRAN, readthedocs and
`raw.githubusercontent.com` are reachable from this container; `github.com` pages,
`api.github.com`, Wiley, PMC (reCAPTCHA) and bepress PDFs are not.

### Literature

| # | source | version read | locator | what it gives | status |
| --- | --- | --- | --- | --- | --- |
| L1 | Liu, Mukherjee, Robins, "Assumption-lean falsification tests of rate double-robustness of double-machine-learning estimators" | arXiv 2306.10590v4 (28 Aug 2023) | abstract; sec. 1 eqs. (1.2)-(1.6); Remark 2.1; eq. (2.16)-(2.17); Prop. 3.1 test (3.2); Thm. 3.1 (`k log k = o(n)`), Thm. 3.2; sec. 4 early stopping; sec. 5 (n = 50,000 estimation sample) | a test, conditional on the training sample, of `H0(delta): CSBias <= delta * SE` through the k-projected bias `Bias_k`, estimated by second- and third-order U-statistics (HOIF); needs no refit and no knowledge of the learners; rejection falsifies the rate-double-robustness justification, non-rejection is not evidence for it ("no assumption-lean test ... can be a consistent test") | read |
| L2 | Liu, Mukherjee, Robins, "On nearly assumption-free tests of nominal confidence interval coverage ..." (Stat. Sci. 2020) | arXiv 1904.04276v2 | downloaded; only abstract and sec. 1 skimmed | earlier version of L1 with known Gram matrix | skimmed |
| L3 | Alaa and van der Schaar, "Validating causal inference models via influence functions" | PMLR 97 (ICML 2019) PDF | sec. 3, 3.1, 3.2 | PEHE of a CATE model estimated by a plug-in law plus an influence-function correction of the plug-in bias; a CATE model-selection tool | read |
| L4 | Schuler, Baiocchi, Tibshirani, Shah, "A comparison of methods for model selection when estimating individual treatment effects" | arXiv 1804.05146v2 | Conclusion | `tau-risk_R` (R-loss) selects CATE models best in their simulations | read (conclusion and setup) |
| L5 | Chernozhukov, Demirer, Duflo, Fernandez-Val, generic ML inference on heterogeneous effects (BLP, GATES, CLAN) | arXiv 1712.04802v8 | sec. 3.1 (BLP), 3.2 (GATES), 3.3 (CLAN), 3.4 (fit measures), 4.2 (multiple splits) | CATE-proxy calibration in randomized experiments | read (section map) |
| L6 | Petersen, Porter, Gruber, Wang, van der Laan, "Diagnosing and responding to violations in the positivity assumption", SMMR 21(1) 2012 | Europe PMC abstract only | abstract | parametric bootstrap from the fitted law to estimate positivity bias | **full text not read**: PMC reCAPTCHA, Europe PMC full text 500, bepress PDF 403, escholarship empty |
| L7 | van der Laan L., Lin, Carone, Luedtke, "Stabilized inverse probability weighting via isotonic calibration" (CLeaR 2025) | arXiv 2411.06342v3 | sec. 2.2 (balance-based calibration, eq. (1) chi-square calibration error; eq. (2) and the remark that L2 propensity calibration is insensitive to limited overlap), Thm. 1 | defines calibration of inverse weights as balance within strata of the fitted score; the IC-IPW algorithm itself is an estimator change | read |
| L8 | van der Laan L., Ulloa-Perez, Carone, Luedtke, "Causal isotonic calibration for heterogeneous treatment effects" | arXiv 2302.14011v2 | downloaded, abstract only | CATE calibration by isotonic regression (estimator change on a CATE) | skimmed |
| L9 | van der Laan M., Benkeser, Cai, "Efficient estimation ... with the undersmoothed highly adaptive lasso" | arXiv 1908.05607v2 | abstract; condition (7) with `a/(sqrt(n) log n)`; sec. 6 | undersmoothing criterion is a HAL-specific selector of the L1 norm; the paper itself says the constant matters and uses a targeted selector instead | read |
| L10 | Kennedy, "Towards optimal doubly robust estimation of heterogeneous causal effects" | arXiv 2004.14497v5 | Thm. 2 (DR-learner oracle inequality) | error of a CATE = oracle error + product of nuisance errors; a bound, not a statistic | read (theorem) |
| L11 | Zhao, Dalmasso, Izbicki, Lee, "Diagnostics for conditional density models and Bayesian inference algorithms" (UAI 2021) | arXiv 2102.10473v6 | Thm. 1 (PIT uniform whenever `f_hat(y|x) = f(y|g(x))`, so a global PIT test passes misspecified models at any n); Thm. 2 and Cor. 1 (local consistency iff `r_alpha(x) = P(PIT < alpha | x) = alpha` for all alpha); Algorithm 1 (local coverage test, Monte Carlo null by redrawing `W ~ U(0,1)` independent of `X`); Algorithm 3 and statistic `S` (global coverage test) | the regression form of the PIT check that detects conditional miscalibration | read |
| L12 | Haider, Hoehn, Davis, Greiner, "Effective ways to build and evaluate individual survival distributions" (JMLR 2020) | arXiv 1811.11347v1 | sec. 3.5 (D-calibration, eqs. (9)-(11)); App. B.5 eqs. (24)-(26) (censored rows spread over bins), Thm. B.2 (equal expected bin mass under `c independent of d` given x and strictly decreasing S); the time-0 censoring weakness | a PIT test for conditional survival curves with right censoring | read |
| L13 | Chernozhukov, Newey, Quintas-Martinez, Syrgkanis, RieszNet and ForestRiesz | arXiv 2110.03031v3 | sec. 3, Lemma 3.1, the Riesz loss `E_n[alpha^2 - 2 m(W; alpha)]` | the Riesz loss is `||alpha - alpha_0||^2 - ||alpha_0||^2`, a held-out risk for any representer that needs no label | read |
| L14 | Bayle, Bayle, Janson, Mackey, "Cross-validation confidence intervals for test error" (NeurIPS 2020) | arXiv 2007.12671v2 | Thm. 1 (CLT of k-fold CV), Thms. 2-3 (stability conditions), Thm. 4 (variance estimate), the paired test of two learners | an interval for the out-of-fold risk and for the risk difference of two learners | read |
| L15 | Graf, Schmoor, Sauerbrei, Schumacher 1999 (IPCW Brier score), Stat. Med. 18 | - | - | IPCW Brier score | **not read** (Wiley 403) |
| L16 | Austin, Harrell, van Klaveren 2020, calibration curves and ICI for survival, Stat. Med. 39 | - | - | smoothed calibration of predicted risk at t | **not read** (Wiley 403, PMC reCAPTCHA) |
| L17 | Dwivedi et al. 2020 (calibration of CATE, cited by DRTester) | - | - | - | **not read** (only DRTester's docstring summary) |
| L18 | Luedtke, Carone, van der Laan 2019 (omnibus test of equality of conditional means, used for pooling external controls) | - | - | an assumption test for transported/augmented designs | **not read** (not searched past title; out of scope as an assumption test) |
| - | X130's own sources [1]-[11] (Schuler et al. synth-validation, Athey et al. WGAN, RealCause, Credence, Cai and van der Laan, C2ST, Politis-Romano, De Angelis-Young, Gneiting et al., Franklin et al.) | see `sources.md`, `sources-local.md` | - | the plasmode, realism, subsampling and PIT designs X130 already uses | not re-read |

### Packages

| # | package | version read | locator | nuisance-validation content | status |
| --- | --- | --- | --- | --- | --- |
| P1 | DoubleML (Python) | 0.11.4 (PyPI); docs "stable" | guide `learners.html` sec. 7.1.5-7.1.6 (`nuisance_loss`, `evaluate_learners(metric=)`, external predictions); `utils.PSProcessorConfig` (isotonic calibration, clipping); `sensitivity.html` (cf_y, cf_d, rho; `gain_statistics` benchmarks); `utils.DoubleMLBLP` | held-out loss per nuisance with a user metric; propensity *recalibration* (estimator change); confounding sensitivity; BLP of a CATE | read |
| P2 | EconML | 0.17.1 (PyPI); `econml/validate/drtester.py` at main | `DRTester` docstring and `evaluate_cal`, `evaluate_blp`, `evaluate_uplift`; docs `spec/validation.html` (`RScorer`, sensitivity) | CATE validation only (BLP, calibration R^2 over quantile groups, QINI/TOC); RScorer for CATE model selection | read |
| P3 | causalml | 0.18.0 (PyPI); docs latest `validation.html` | "Checking overlap", AUUC/Qini, RATE, validation losses, "Propensity Score Calibration" example (title only) | overlap plots; CATE ranking metrics; propensity calibration as a fitting step | read |
| P4 | DoWhy | 0.14 | `user_guide/refuting_causal_estimates/index.html`; `user_guide/modeling_gcm/model_evaluation.html` (`gcm.evaluate_causal_model(..., compare_mechanism_baselines=True)`) | refuters: placebo, random common cause, data subset, bootstrap, dummy outcome, negative control, sensitivity, graph refutation. GCM evaluation: per-mechanism CRPS, NMSE, R^2, **comparison against baseline mechanisms**, KL of generated against observed root nodes, invertibility check | read |
| P5 | causaltune | 0.3.0 (PyPI description) | "energy score", ERUPT, Qini; `metric="energy_distance"` | out-of-sample scores to select whole causal estimators | read (README) |
| P6 | R `tmle` | 2.1.1 (CRAN manual) | `gbound` default `5/sqrt(n)/log(n)`; Q/g SuperLearner libraries | weights bounds; SL CV risk | read (manual grep) |
| P7 | R `ltmle` | 1.3-0 (CRAN manual) | value fields `cum.g`, `cum.g.unbounded`, `cum.g.used` | sequential positivity read off cumulative g | read |
| P8 | R `lmtp` | 1.5.4 (CRAN manual) | `lmtp_control(.return_full_fits=)`; density ratios by classification | returns fitted ratios and SL fits; no validation function found | read (manual grep) |
| P9 | R `drtmle` | 1.1.2 (CRAN index) | - | already the comparator of DR-TMLE | version only |
| P10 | sl3 / tmle3 | 1.4.5 / 0.2.0 (DESCRIPTION at master) | sl3 README | CV risk of candidates | read (README) |
| P11 | survtmle | 1.1.3.9000 (DESCRIPTION at master) | README | cumulative-incidence plot; no nuisance diagnostics | read (README) |
| P12 | concrete | 1.1.0 (DESCRIPTION at main) | NAMESPACE exports (`doConcrete`, `getEIC`, `getOutput`, `makeSurvivalSL`) | no exported nuisance diagnostic | read (NAMESPACE, README) |
| P13 | R `Plasmode` | 0.1.0 (CRAN archive tarball) | `R/PlasmodeSur.R` header and lines 93-101 | survival plasmode: event and censoring times redrawn from user Cox models (`coxph`, `survfit`), resampled covariates, set effect HR | read |
| P14 | RealCause, Credence code | - | - | - | **not read**: `github.com` 403, raw paths 404; their papers are X130 [3], [4] |

## 2. Candidate tools not covered by X130

"Covered" means X130 Parts A to D already plan it. Cost is per call on a user fit of size n.

| id | tool | what it tests | families | statistic and reference law (source) | what it cannot show | rough cost | scope |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T1 | **HOIF falsification test of rate double robustness** | whether the product of the outcome-regression and representer errors is small enough for the Wald interval, on the real data | `point` linear functionals first: arm means and ATE with a binary or categorical arm; later an MTP shift (Chernozhukov-Newey class, L1 sec. 1 class (i)). Not longitudinal, survival, structural: no read source covers sequential products | `Bias_k = E[lambda (b_hat - b) z_k]' Sigma_k^{-1} E[z_k lambda (p_hat - p)]`, a lower bound of the Cauchy-Schwarz bias (L1 (1.5)); estimated by the third-order HOIF U-statistic, `Sigma_k` from the training folds; test (3.2) rejects `H0(delta)` when `|Bias_hat_k| / SE - z * se(Bias_hat_k) / SE >= delta`, asymptotically level under Thm. 3.2 with `k log k = o(n)`. Conditional on the training sample, so only out-of-fold nuisances qualify | a non-rejection says nothing (L1 abstract: no consistent test exists); power only against bias visible in the span of the user's basis `z_k`; needs large n (L1's study uses n = 50,000); the theory is for the DML one-step, so the TMLE use rests on the plan's own argument that the targeting step changes the remainder by `O_P(n^{-1/2}) * ||g_hat - g||` (to be derived and reviewed); averaging the per-fold statistics across K folds is not in L1 | no refit. Matrix form O(n k^2 + k^3) per fold; with `k ~ n^{1/2}` seconds at n = 10^4 | **in scope**: it reads the user's nuisances and reports a falsification, never adequacy |
| T2 | **Local coverage test for a conditional density** (regression PIT) | whether the fitted dose density is calibrated *given W*, not only on average | `point` continuous dose (MTP, shift), longitudinal continuous nodes, `dose_response` density | for alpha on a grid, regress `1{PIT_i < alpha}` on `W`; statistic `S` = mean over rows of the squared deviation of `r_hat_alpha` from alpha (L11 Alg. 3); null law exact by Monte Carlo, redrawing `PIT ~ U(0,1)` independent of `W` and refitting the regression (L11 Alg. 1), given out-of-fold PITs | power depends on the regressor (L11 sec. 3.1); a pass is still not consistency of the density at the rate the estimator needs | one regression per alpha (10 to 20) times M null draws (100 to 500) of a cheap regressor | **in scope, X130 amendment**: Part B plans only a global PIT uniformity test, which L11 Thm. 1 shows passes any `f(y|g(x))` model at every n |
| T3 | **Censored PIT (D-calibration) for hazard and censoring models**, global and local | whether the fitted conditional survival curve, and separately the fitted censoring curve, is distributionally calibrated | `continuous_survival` (cause hazards, censoring hazard), `continuous_longitudinal` (event, visit and censoring intensities), `longitudinal` survival and hazard fits (cumulative curve from discrete hazards) | bin masses `N_k` of L12 eqs. (24)-(26) from out-of-fold `S_hat(T_i | A_i, L_i)`; under a correct curve and `C independent of T given (A, L)`, `E[N_k] = 1/B` (L12 Thm. B.2). L12 uses Pearson chi-square, whose df is wrong once censored rows contribute fractions; this survey proposes a Wald test of the B-vector of row means with its empirical covariance, chi-square on B - 1 df (plan's own derivation, to be reviewed). Censoring model: same with roles of event and censoring swapped. Local version: L11's regression form on `1{PIT < alpha}` with the censored spreading | the independence of `T` and `C` given the history is the estimator's own coarsening-at-random assumption, so the check reads only under it; heavy early censoring makes any model look calibrated (L12 App. B.5); competing risks: no read source defines a cause-specific censored PIT, so refuse; calibration is necessary, not sufficient | no refit; O(n B) plus the local regressions | **in scope**: survival fits today report only candidate losses (`continuous-time-survival.md:445`, `continuous-time-longitudinal.md:224`) |
| T4 | **Inverse-weight calibration and tested balance** | whether the weights the clever covariate divides by balance the data within strata of the fitted score, and on a declared set of covariate functions | `point` binary or categorical propensity, missingness, intermediate; `longitudinal` per node treatment, censoring, competing and the cumulative product; `continuous_survival` treatment and censoring survival; `augmented_trial` participation and arm mechanisms; `structural` class probabilities | for bins of out-of-fold `pi_hat`: `m_j = P_n[(1{A=a}/pi_hat - 1) 1{pi_hat in bin j}]`, zero in expectation for every j iff the inverse weight is calibrated on those strata (L7 sec. 2.2 definition); Wald chi-square with the sandwich covariance and the fit's clusters. Tested balance: `P_n[(1{A=a}/pi_hat - 1) h(W)]` for declared `h`, Bonferroni, which gives the existing `covariate_balance` (untested SMDs, `sensitivity/balance.py`) an interval. L7's chi-square calibration error (eq. (1)) printed as a descriptive size | balance on finitely many functions is necessary only; a calibrated weight can still be the wrong function of W; on a clipped fit the clip moves the identity, so the test reads the unclipped weight and names the clip | no refit; seconds | **in scope**: the existing slope is on the logit scale, which L7 eq. (2) and the following remark show is insensitive where overlap is weak, exactly where the weight matters |
| T5 | **Out-of-fold risk against baselines, with an interval; Riesz loss of the implied representer** | whether each nuisance beats trivial baselines by more than the noise of cross-validation, and which of the user's candidate weight models has the smaller representer error | every family with out-of-fold predictions | paired out-of-fold loss difference against an intercept-only and a main-terms GLM baseline, with the CV interval of L14 Thm. 1 and Thm. 4 (as DoWhy's `compare_mechanism_baselines`, P4, does without an interval). For a weight nuisance, the held-out Riesz loss `P_n[alpha_hat^2 - 2 m(W; alpha_hat)]` (L13), whose difference between two candidates estimates the difference of their `L2` representer errors without a label | beating a baseline is not a rate; the Riesz loss has no absolute zero (it is offset by the unknown `||alpha_0||^2`), so it ranks the user's candidates and never says one is good enough; L14's CLT needs loss stability, which a learner may lack | baselines: 2 extra fits per nuisance per fold; Riesz loss: no fit | **in scope**, low priority: SL fits already report candidate CV risks, X130's swaps read estimate movement, and R1 ships a held-out Riesz loss for its own route |
| - | Petersen et al. parametric-bootstrap positivity bias (L6, abstract only) | bias of the pipeline under a law drawn from the fitted Q and g | all | the plasmode with set truth | - | - | **covered** by X130 tool 1 (`LearnedLaw` with a parametric generator), which adds a second generator and a realism check |
| - | DoWhy refuters (P4) | - | - | - | - | - | **covered** (shipped `refute` tests); graph refutation is DAG falsification, not nuisance validation |
| - | ltmle `cum.g` (P7) | sequential positivity | - | - | - | - | **covered** by the shipped longitudinal `support()` |
| - | Plasmode `PlasmodeSur` (P13) | survival plasmode from Cox event and censoring models | - | - | - | - | **covered in design** by X130 Part D's survival law builder; P13 is the prior art that Part D's plan revision should cite |
| D1 | isotonic calibration of propensities or inverse weights (L7 IC-IPW; DoubleML `PSProcessorConfig`, P1; causalml, P3) | - | - | - | - | - | **estimator change**: it replaces the user's weights. Dropped here; it would be its own estimator row if wanted |
| D2 | HAL undersmoothing criterion (L9) | - | - | - | - | - | **estimator change** (a selector of one learner's tuning) and learner-specific; the library ships no HAL, and L9 sec. 6 says the criterion's constant is not usable as stated |
| D3 | CATE model selection: influence-function PEHE (L3), tau-risk (L4), RScorer (P2), energy score (P5) | - | - | - | - | - | **CATE model selection**, not nuisance validation; `effect_modification` already ships `risk_comparison` |
| D4 | CATE calibration: BLP, GATES, CLAN (L5), DRTester (P2), causal isotonic calibration (L8) | - | - | - | - | - | **covered or out of scope**: `effect_modification` ships `calibration`, external-score checks and targeting curves; L8 is an estimator change |
| D5 | DR-learner oracle inequality (L10) | - | - | - | - | - | **theory only**: no statistic to compute |
| D6 | confounding sensitivity (DoubleML cf_y/cf_d, EconML, DoWhy) | - | - | - | - | - | **confounding sensitivity**, already in the `sensitivity` facade |
| D7 | pooling tests for external controls (L18, not read) | - | - | - | - | - | **assumption test** of the augmented design (exchangeability of external data), not a nuisance check; ATMLE estimates the bias instead |
| D8 | "unplugging" X130's plasmode by L3's influence-function correction | - | - | - | - | - | **not applicable**: L3 corrects a smooth functional (PEHE) of the law; coverage and SE ratio of a pipeline are not pathwise differentiable functionals |

## 3. Gaps per shipped family

X130 parts: A point (binary/categorical), B continuous dose, observation processes, clusters,
C longitudinal, D the remaining families. Capabilities from `validation-methods.md:693-735`.

| family | X130 part | still lacks after X130 | notes for X130's later plan revisions |
| --- | --- | --- | --- |
| `point` binary/categorical | A | T1 (the only tool that tests the rate condition itself on the data); T4 for propensity, missingness, intermediate; T5 | - |
| `point` continuous dose, MTP, shift | B | T2 (local PIT); T1 for the shift functional (later); T5's Riesz loss for the ratio route | Part B should plan T2 rather than a global PIT alone (L11 Thm. 1). Part B's ratio balance is T4's identity for the ratio |
| `longitudinal` (LTMLE, SDR, IPSI, g-comp, IPW, parametric g-formula) | C | T4 per node and on the cumulative weight (tested version of `balance_over_time`); T3 for survival and hazard fits (cumulative curve calibration); T2 for continuous nodes | no read source extends T1 to sequential regressions: refuse |
| `structural` (SNMM) | D | `nuisance_models` is `unavailable`; `structural_diagnostics.learner_diagnostics` is filled only for Super Learner (`longitudinal/structural.py:1106-1107`), so a bring-your-own learner gets no out-of-fold loss or calibration at all; T4 on `class_probabilities` | Part D should add the out-of-fold loss and calibration rows for every SNMM regression, whatever the learner; this is a gap in principle 3, not a new method |
| `augmented_trial` (ATMLE) | D | T4 on participation and arm mechanisms; `refute` is unavailable because a refit selects its own working model (`adaptive-tmle.md:433`), so X130's refit tools (plasmode, drift, swaps) face the same estimand question | Part D must state what a refit of ATMLE estimates before any refit tool runs on it |
| `effect_modification` | D (through the producing fit) | nothing nuisance-specific beyond the producing fit's; CATE validation is shipped | - |
| `continuous_survival` | D | T3 (no calibration of any hazard or of the censoring curve today; `nuisance_models` reports candidates and CV losses, and for a cross-fitted fit only the first fold's, `continuous-time-survival.md:445`); T4 on treatment and censoring survival | Part D's law builder: P13 is prior art. T3 needs out-of-fold per-row curves at each row's own time; check the record holds them before planning |
| `continuous_longitudinal` | D | T3 per intensity; T4 | `refute` and the truncation curve wait on X105 part (d) (`continuous-time-longitudinal.md:244`), so Part D's refit tools for this family depend on X105 (d) |
| `dose_response` | D | T2 for the dose density, which the clever covariate divides by without a floor; `nuisance_models` reports only the outcome regression (`dose-response.md:313`) | the result "keeps no estimator or data" (`dose-response.md:327`): every refit tool and every single-fit density check needs the result to keep its data and the out-of-fold density first. Part D must plan that storage or refuse with that reason |

## 4. Proposed rows

### 4.1 Rows

**Row 1. X130 as planned (high).** Scope unchanged: Parts A to D, one PR each. Three amendments
for its later plan revisions, none a new row: (a) Part B replaces the global PIT test by T2, the
local and global coverage tests of L11, keeping the PIT histogram as a picture; (b) Part D plans
the SNMM out-of-fold loss and calibration rows for any learner, the ATMLE refit semantics, and the
dose-response storage, or refuses each with its reason (section 3); (c) Part D cites P13 for the
survival law. Dependencies and studies as in the plan. Priority high: it is the decided row and it
is the only source of repeated-sampling evidence for a user's pipeline.

**Row 2. Survival nuisance calibration (high), proposed X131.** T3 for the continuous-time
families and the longitudinal survival and hazard fits: the censored PIT of the outcome hazards
and, separately, of the censoring model, global (Wald test on the bin masses) and local
(regression form), from out-of-fold curves; a time-specific risk calibration table at each target
time as a descriptive companion. Competing risks refused until a source defines a cause-specific
version; in-sample fits get the histogram and no test. Exposed through `nuisance_models()` and
X130's `learners()`. Depends on: X130 Part A's `learners()` shape (to plug in) but not on its
studies; a check that the records keep out-of-fold per-row curves. Study: a correct Cox law, a
non-proportional-hazards law and an omitted-interaction law, each with covariate-dependent
censoring; cells for the false-alarm rate of the Wald test at 5% on the correct law, detection on
the two wrong ones, and a deliberate-mutation control (the censored spreading of eq. (25)-(26)
dropped, which must bias the bins). Priority high: these families give a user with a misspecified
hazard or censoring model no evidence at all today, the censoring curve enters every clever
covariate's denominator, and the tool is single-fit and cheap. Its reference law needs its own
derivation and review (L12's Pearson df does not hold with fractional rows).

**Row 3. Weight calibration and tested balance (medium), proposed X132.** T4 for every binary or
categorical mechanism and every censoring, missingness and participation mechanism, per node over
time and on the cumulative product: the binned inverse-weight identity with a Wald test and the
chi-square calibration error of L7 as a descriptive size; and an interval for `covariate_balance`
and `balance_over_time` on declared functions. Depends on nothing; joins X130's calibration family
in `nuisance_models()` (one Bonferroni family, so it changes existing critical values and says so,
as X130 sec. 2.5.1 does). Study: a correct logistic law; a law with an omitted interaction and
weak overlap where the logit slope stays near 1 but the weights are miscalibrated (the case L7
names); a mutation control that swaps the weight for `1/(1 - pi_hat)` in one arm. Priority medium:
cheap and widely applicable, but it extends checks that already exist (slope, SMDs), and balance
is a necessary condition only.

**Row 4. HOIF falsification test of rate double robustness (medium), proposed X133.** T1 for
cross-fitted `point` fits of arm means and the ATE, with a user-chosen or default basis (B-splines
or wavelets of the continuous covariates, as L1 sec. 5) at `k` far below n, the third-order
statistic, the early-stopping budget of L1 sec. 4 and `delta` declared by the user. Prints
"rejected: the product-rate justification is falsified at this basis" or "not rejected: this is not
evidence that the interval is valid", never more. Refused on in-sample fits, on non-linear or
sequential targets, and on weighted fits until derived. Depends on: a derivation, reviewed before
implementation, that the TMLE (not only the one-step) inherits L1's conditional-bias statement,
and that the K per-fold statistics combine. Study: a law with parametric nuisances (the test's
level), a law where both learners are deliberately slow (k-NN with a large neighbourhood in
moderate dimension) so `kappa_b + kappa_p < 1/2` (power), each at n = 5,000 and 50,000, and a
mutation control (the third-order correction dropped, which must inflate the level). A pilot
decides whether the row ships: if power at n = 5,000 is negligible on the slow law, the row ships
only with a stated minimum n or is parked. Priority medium: it is the only tool in the literature
that reads the rate condition on the user's own data without refitting, which is principle 3 at
its most direct; against that, its power at common sample sizes is unknown, its TMLE theory needs
a derivation, and its implementation (higher-order U-statistics, basis choice) is the heaviest of
these rows.

**Row 5. Risk against baselines and the Riesz loss (low).** T5. Fold into Row 3 or X130 Part A's
`learners()` rather than open a row, unless a user asks. Low: candidate CV risks are already
reported for Super Learner fits, X130's swaps cover the "does the answer depend on the learner"
question, R1 owns the held-out Riesz loss for its route, and a baseline comparison says little a
user cannot read off the existing losses.

Order: Row 1 Part A, then Rows 2 and 3 in parallel with X130 Parts B to D (they touch different
reports), then Row 4 after its derivation and pilot.

### 4.2 What each row would be judged against

Each row's study registers false-alarm and detection cells with a mutation control, as
`docs/development/method-benchmarking.md` asks of a diagnostic, and none of them fits or ranks a
learner as "supported": the laws use correct and deliberately wrong nuisances chosen to exercise the
tool, which is a study of the tool, not of a learner (consistent with the X129 decision).

### 4.3 Dropped, and why

- Isotonic or other recalibration of propensities and weights (L7's IC-IPW, DoubleML, causalml):
  it changes the weights the estimator uses, so it is an estimator change; principle 1 leaves the
  learner to the user.
- HAL undersmoothing (L9): a tuning selector for one learner class, so an estimator change; the
  library ships no HAL.
- CATE model selection and CATE calibration (L3, L4, L5, L8, P2, P5): they validate or select the
  effect model, not the nuisances, and `effect_modification` already ships calibration, risk
  comparison and targeting curves.
- Petersen et al.'s positivity bias (L6): X130's learned plasmode already is that design.
- Confounding sensitivity and pooling tests (D6, D7): they test identifying assumptions, not
  nuisance fits.
- Any cut-off that would turn T1 to T5 into "adequate": certification in disguise; each tool prints
  what it found and what it cannot show.

## 5. Not read

L6 Petersen et al. 2012 full text (abstract only); L15 Graf et al. 1999; L16 Austin, Harrell and
van Klaveren 2020; L17 Dwivedi et al. 2020; L18 Luedtke, Carone and van der Laan 2019 (not
searched past the title); RealCause and Credence repositories (P14); L2 and L8 only skimmed. Rows 2
and 4 do not depend on the unread items; Row 2's time-specific table would cite L15 or L16 if
added, so the local research thread should read them before Row 2's plan.
