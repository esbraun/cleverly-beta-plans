# R1 plan: nested Riesz engine and initial catalog

Rev 9, 2026-11-30

cleverly-tmle base `305c37c` (main). Every `file:line` below is at that commit; `S` is
`src/cleverly/`. Roadmap: `docs/roadmap.md` R1 (lines 1893-2058), R2 (2059-2065), "Eligibility"
(233-371), "Definition of done" (372-412). Sources: `rows/R1/sources.md` (Rev 2). Code survey:
`rows/R1/code-map.md`; every anchor used here was re-read, and where the survey was off the
corrected line is given.

## Summary

R1 adds `method="riesz_tmle"`: one TMLE engine (Balkus, Testa and Hejazi, arXiv:2604.21721**v2**,
Algorithm 1) whose stages carry a representer that is either mechanism-derived (**analytic**),
learned by the Chernozhukov-Newey-Singh minimum-distance Lasso (**direct**), or supplied
(**provided**). The regression phase is the shipped one; R1 owns representers, the stage-wise
fluctuation, the targeted influence curve, persistence and diagnostics.

| decision | choice | reason (section) |
| --- | --- | --- |
| governing nested source | Balkus et al. v2: Theorem 2, Remark 1, Algorithm 1, Remark 2 | v2 fixes v1's Theorem 2 and Algorithm 1 (D1, D2) |
| direct learner | CNS minimum-distance Lasso (3.7) with one scalar penalty of the printed Appendix A form times a slowly diverging factor, columns scaled to unit second moment, `c1` by CV **inside each outer training fold** from `{5/4, 1, 3/4, 1/2, 3/8, 1/4}`; the Appendix A loadings only as an experimental option | the only sourced learner with a rate theorem (CNS Theorems 1-2); the scalar penalty is the configuration the theorems analyse, and the factor meets their Assumption 5. Theory does not fix the scale, so the grid is an empirical choice that brackets the prototype's best penalties (2.4, D20-D22) |
| default dictionary | a **dense, bounded** sieve: the full tensor product of cosine bases of the ECDF-transformed continuous history columns, fully crossed with the joint categorical cells, times the intervention-cell indicator; `J(n) = max(4, floor(n_train^{1/5}))` terms per column; refused above 4,096 columns (R-D4); studied with two continuous columns and two categorical levels (`p <= 51`), and with one continuous column and two levels at regimen node 2 (`p = 9`) | CNS Assumption 1 needs a span that becomes dense in `L2(X_j)`, which an additive one does not; Assumptions 4 and 8 need columns bounded uniformly in `p`, which a scaled local B-spline basis is not; bounded columns cost about 40% in fitted error against a fixed cubic tensor at n = 4,000 (2.4, 6.4) |
| nested direct learning | each stage `alpha_t` (Theorem 2), never `omega_t` directly (Remark 1) | each stage is a single bounded linear functional with CNS's rate theorem; no rate theorem for direct `omega_t` was read (2.5) |
| submodel | Algorithm 1 clever-covariate submodel by default; `submodel="weighted"` (sign regressor, magnitude in the loss weight) as an option | Algorithm 1 is the source and handles signed representers; the weighted form is exactly the shipped LTMLE update and makes LTMLE parity an identity (2.6, 4.2) |
| fluctuation coefficient | one pooled `epsilon` per stage group on cross-fitted predictions | Algorithm 1 and the shipped convention; CNS (3.2)'s per-fold `epsilon` is not adopted (D9) |
| standard error | the targeted influence curve, recomputed from stored arrays | Remark 2; RieszCML's untargeted curve is refused (D5) |
| default representer | `DirectRiesz()` | `method="tmle"` already is the analytic estimator; analytic Riesz is the parity route (3.3, Q1) |
| linear remainder | analytic: product at every stage. Direct with the default sieve: product, under CNS Assumptions 1-11 as its Theorems 1 and 3 list them, Remark 2 and an approximation-rate product (2.7). Direct with any other dictionary (fixed, additive, interaction-limited): a term linear in the regression error, so the interval is withheld (`riesz_fixed_dictionary_plugin`) | 2.7 |
| catalog | ships the initial point and longitudinal cells for analytic and direct; every other estimand and design that reaches the availability hook has a named pre-fit record, and an unrecognized one is refused by default | 1.2, 1.3 |
| studies | four Python studies sized from their pilots (R = 3,200, 4,800, 3,200, 3,200), calibration read with the control-variate SE ratio (5.1, adopted by Eric 2026-11-30); about 86 CPU-hours still to run, **107 budgeted**, plus a 21 CPU-hour contingency; no pending comparator: RieszCML joins `riesz-point` and `riesz-regimen` in its own later change, which regenerates both (5.6) | 5 |
| PR | one cleverly-tmle PR, six gated commits; pilots and studies start on two frozen heads | 8 |

## 0. Sources read

All read first-hand for `rows/R1/sources.md` on 2026-11-29; this session re-read the Algorithm 1
and Remark 2 text of v2 (`b2.txt` lines 700-830), CNS section 3 (`cns.txt` lines 600-700) and
CNS Appendix A (`cns.txt` lines 1749-1850), and diffed RieszCML `45e8d277..892c9b0`. The local
research read of CNS's published materials (`rows/R1/sources-econometrica.md`, plans #996: the
authors' 2021 manuscript and the journal's replication code; the typeset article was not obtained)
settles D12, D13 and D20-D24.

| source | locator | what it gives |
| --- | --- | --- |
| Balkus, Testa and Hejazi, arXiv:2604.21721**v2** (18 Nov 2026) | Theorem 1 and Corollary 1 (section 3.1) | single-stage Riesz EIF `h(O;Q) - psi + alpha(A,L){Y - Q(A,L)}` |
| same | Theorem 2 (section 3.2) | sequential EIF indexed outermost first; weight on residual `t` is the prefix product `omega_t = prod_{k<=t} alpha_k`; each stage map must be a bounded linear functional |
| same | Remark 1 | the `omega_t` form, valid under weaker conditions; coincides with the product when the `alpha_k` exist; "may be more numerically stable" to estimate directly. No estimator or rate is given |
| same | section 3.3; Theorem 3 | delta method for smooth functions; coarsened-at-random EIF |
| same | Algorithm 1 (lines 1-8) | fit `Q_T..Q_1` and `alpha_1..alpha_T`; for `t = T..1` a one-dimensional GLM with outcome `h_{t+1}(.;Q*_{t+1})`, offset `link Q_t`, covariate `omega_t`, no intercept; estimate `mean h_1(.;Q*_1)`. Double robust in the all-`Q` or all-`alpha` sense (text after it) |
| same | Remark 2 | `R = sum_t E[(omega_{n,t} - omega_t)(Qtilde_{n,t} - Q*_{n,t})]`; conditions: (i) bounded representers, (ii) empirical process `o_P(n^{-1/2})` by Donsker or cross-fitting, (iii) rate product per stage |
| same | section 5.1 (eq. 7) | MAR mean as one stage with `alpha = 1(A=a)1(C=1)/{g(a|L) pi(a,L)}` |
| same | section 5.2 (eqs 9, 10) | longitudinal static regimen `alpha_t = 1(A_t=a_t)/g_t`, `omega_t` the product; MTP `alpha_t = g^d_t/g_t` (used here at `T = 1`) |
| same | section 5.3 | mediation fits Remark 1 only |
| same | section 8 | nonlinear functionals of a nuisance and the incremental intervention are outside the framework |
| same, v1 (23 Apr 2026) | Theorem 2, Algorithm 1, sections 5.2-5.3 | read only to record D1-D4 |
| Chernozhukov, Newey and Singh, arXiv:1809.05224**v5** (Econometrica 90(3), 967-1027) | eqs (2.1)-(2.6) | representer existence; projection `alpha-bar` onto the regression class `Gamma` (2.3); orthogonal moment (2.4); product-bias identity (2.5); double robustness (2.6) |
| same | eq. (3.1), (3.2), Corollary 4 | cross-fit Auto-DML and variance; Auto-TML with per-fold `epsilon` (identity fluctuation) |
| same | eqs (3.3), (3.6), (3.7), (3.8); section 3 text (cns.txt 614-617, 676-681) | minimum-distance Lasso `rho-hat = argmin{-2M'rho + rho'G rho + 2r||rho||_1}` on training folds, with "each `b_j(x)` standardized to have mean 0 and standard deviation 1"; ATE dictionary `(d q(z)', (1-d) q(z)')'`; for a learner that nonparametrically estimates `E[Y|X]` the dictionary must reach any function of `X` "with a full set of approximating functions included as p grows" |
| same | Assumptions 1-11; Theorems 1-3 (pp. 20-23) | dictionary in and spanning the regression class (1); approximate sparsity (2); eigenvalues (3); bounded dictionary (4) and moments (8); penalty order `epsilon_n = o(r)`, `r = o(n^c epsilon_n)` (5); `M-hat` rate (6); absolutely summable coefficients (7); bounded variance and `alpha-bar` (9); outcome-learner conditions (10, 11). Theorem 1 needs 1-6, Theorem 2 needs 1, 5-7, Theorem 3 needs 1-5 and 8-11, with 7 for `V-hat -> V` (trimming route: proof omitted) |
| same | Appendix A.1.1-A.1.2, A.2 | tuning: `b^low` initialisation, `D-hat` loadings, `r_L = c1 (n - n_l)^{-1/2} Phi^{-1}(1 - c2/2p)`, `(c1,c2,c3) = (1, 0.1, 0.1)`, `c3` on the intercept `b_1 = 1`, `D-hat + 0.2I`, at most 10 iterations, warm start, `dim(b^low) = dim(b)/40` "in practice"; CV of `c1 in {5/4, 1, 3/4, 1/2}` by held-out Riesz loss summed over the **outer** folds; coordinate descent with soft thresholding |
| CNS replication code (journal supplement `18515_Data_and_Programs.zip`, read in `sources-econometrica.md` section 4, not run) | `stage0-2.R`, `cv.R`, `main_nsw.R` | penalty half the printed one (`c_vals = c(5/4,1,3/4,1/2)*0.5`); `p0 = ceiling(p/4)` raw covariates at `p <= 60`, `ceiling(p/40)` above; no warm start; `c1` picked once on the whole sample; the constant placed in the dictionary instead of (3.3)'s first term |
| RieszCML (`nshlab/RieszCML`) | `R/riesz_tmle.R`, `R/ComposedRieszCurve.R`, `R/RieszCurve.R`, `R/catalog.R`, `tests/testthat/test-double-robustness.R` at **892c9b0** | analytic route only, no cross-fitting, innermost-first storage, suffix products, `omega_star_j = alpha*_j prod_{k>j} alpha_k`, missing `alpha_star` falls back with a warning, untargeted SE, default `fluctuation_method="weighted"`; its double-robustness test notes that indicator laws cannot tell `omega_star` from the all-starred product |

All CNS locators are arXiv v5 locators. The local read found no difference in text, formulas or
numbers between the authors' 2021 manuscript and arXiv v5, but did not obtain the typeset article,
so every CNS citation in code, docs and this plan reads "arXiv:1809.05224v5, <locator>" and the
references entry says the published numbering is unchecked. This does not block implementation.

Not read, not relied on (sources.md section 4): RieszNet/ForestRiesz (Chernozhukov, Newey,
Quintas-Martinez and Syrgkanis 2022), Chernozhukov, Newey and Singh (2022c), Williams, Hines and
Rudolph (2026), Luedtke et al. (2017). No neural, forest or sequential-loss direct learner ships.

Used as standard approximation theory, not read first-hand for R1: the tensor cosine system
`{prod_c sqrt(2) cos(pi j_c u_c)}` is an orthonormal basis of `L2` of the uniform law on the unit
cube, so its span is dense in `L2` of any law with a bounded density there; its approximation rate
depends on the smoothness of the target and, for a target that is not periodic, is limited by the
boundary. The plan states density as part of the support condition (2.7), and every study's design
test checks the approximation numerically, by exact projection of the true representer onto the
declared dictionary at each rung (5.1).

### 0.1 Discrepancies (carried from sources.md section 5, plus D12-D24 found here)

Each row has a test in section 4 where it is testable.

| id | between | what differs | R1 decision | test |
| --- | --- | --- | --- | --- |
| D1 | v1 / v2 Theorem 2 | v1 never defines the outermost `alpha_1`; v2 does and states boundedness | follow v2; the PR moves the roadmap and references pin to v2 | T-D1 |
| D2 | v1 / v2 Algorithm 1 | v1 loops `t = T-1..1` and never targets `Q_T` | every stage targeted, innermost first | T-D2 |
| D3 | v1 / v2 section 5.2 | v1 writes a cumulative, shifted stage index | stage factor, product formed by the engine | T-ORDER |
| D4 | v1 / v2 section 5.3 | v1 says mediation fits Theorem 2 | no mediation estimand exists at the base; R1 adds none (1.4) | none |
| D5 | paper / RieszCML | RieszCML SE from the untargeted curve | targeted curve | T-D5 |
| D6 | Algorithm 1 / RieszCML | RieszCML default sign-weighted submodel | covariate default; fixture runs `fluctuation_method="covariate"` | T-D6, fixture |
| D7 | roadmap / RieszCML | missing `alpha_star` falls back to `alpha` | refuse | T-D7 |
| D8 | roadmap / RieszCML | degenerate fluctuation warns, `epsilon = 0` | `CleverlyError` | T-D8 |
| D9 | CNS (3.2) / Algorithm 1 | per-fold `epsilon` | pooled per stage group | T-D9 |
| D10 | CNS Theorem 3 / roadmap | `V-hat -> V` needs Assumption 7 (or trimming, proof omitted) | the direct interval's support row states Assumption 7; no trimming option ships | T-D10 |
| D11 | roadmap pin / arXiv | roadmap cites v1 | cite v2 at the locators above | docs review |
| D12 | CNS A.1.2 / roadmap | CNS picks `c1` by held-out loss over the outer cross-fitting folds, so row `i` helps tune the model that predicts it; the roadmap keeps tuning inside the outer training fold | A.1.2 runs on 5 inner folds of each outer training fold, drawn over cluster units on the stage's moment rows `A_j`; `r` uses the inner training size (2.4). The replication code confirms the leak: it picks `c1` once on the whole sample before estimation (`cv.R`) | T-LEAK |
| D13 | CNS A.1.1 / replication code | printed `dim(b^low) = dim(b)/40` "in practice" (at most 3 at R1's sizes, `p` about 17-101); the code uses `ceiling(p/4)` raw covariates at `p <= 60` and `ceiling(p/40)` above | only the appendix tuning has a `b^low`: the cell column and the cell times each history column's ECDF main term, truncated to `max(1, ceiling(p/4))` at `p <= 60` and `ceiling(p/40)` above (the code's rule), because a constant start misstates the first loadings (2.4) | T-APPENDIX (rule, Gram invertible) |
| D14 | `docs/references.md:2073-2082` / sources.md | references pin RieszCML `45e8d277` (17 Aug 2026); sources read `892c9b0` (26 Oct 2026) | pin **892c9b0** (5.6) | fixture registry |
| D15 | shipped LTMLE / Algorithm 1 | `_fluctuate_node` (`S longitudinal/sequential.py:4048-4207`) is an intercept logistic with the cumulative weight in the loss (`ltmle::UpdateQ`), not Algorithm 1's covariate regression | covariate default; `submodel="weighted"` reproduces LTMLE exactly | T-PAR-L |
| D16 | Algorithm 1 line 6 / roadmap | v2 updates `Q_t` at the observed state only; the intervention-state update that the pseudo-outcome `h_{t+1}(.;Q*_{t+1})` needs is implicit | explicit `omega_plugin[j]` (roadmap; RieszCML `omega_star`) | T-STAR |
| D17 | Algorithm 1 line 8 / shipped weighting | Algorithm 1 averages with `1/n` | declared mean-one Hájek weights through the shipped `w * (...)` curve (`S inference/influence.py:3348-3399`) | T-PAR-P (weighted fit) |
| D18 | CNS section 3 / R1 dictionary | CNS standardizes each `b_j` to mean 0 and SD 1 and adds an intercept | R1 divides each column by its root mean square on `A_j` of the training fold and does **not** center, so a column stays zero off its cell; the cell indicator plays `b_1` (penalty times `c3`). The span is the same up to the off-cell constant, whose moment `m` is zero, so the population projection is unchanged | T-SCALE |
| D19 | shipped engines / R1 | a shipped TMLE whose fluctuation does not converge keeps its interval and warns (`S fluctuation/iterative.py:721-733`) | the Riesz engine warns the same way and withholds the interval under `riesz_score_unsolved`, because the stored curve's mean is then not zero and `psi*` is not the solved estimate (2.6) | T-CONV |
| D20 | CNS A.1.1 / replication code | the code penalizes half the printed `r` (`c_vals = c(5/4,1,3/4,1/2)*0.5`, "0.5 since objective has 2r x \|rho\|"), so its grid is `{5/8, 1/2, 3/8, 1/4}` in printed units | the printed formula with the grid widened to `{5/4, 1, 3/4, 1/2, 3/8, 1/4}`. Theory does not choose the scale (any fixed `c1` times `l(n)` meets Assumption 5), so the choice is empirical: the grid contains CNS's printed grid and three of the code's four values, and brackets the prototype's best fixed penalty on both arms of laws NA and DL (2.4) | T-PENSCALE |
| D21 | CNS Assumption 5 / A.1.1 | the tuned `r` is of the order `sqrt(ln p / n)`, exactly `epsilon_n`, so `epsilon_n = o(r)` fails | `r` times `l(n) = max(1, ln ln n / ln ln 1000)`, which diverges subpolynomially (2.4) | T-ELL |
| D22 | CNS Theorems 1-3 / A.1.1 | the theorems analyse one scalar penalty; Appendix A adds data-driven loadings, `+0.2I`, `c3` and reweighting, justified by analogy only (A.1.3) | default: scalar penalty (the theorem configuration); `tuning="appendix"` experimental (2.4) | T-DIRECT, T-APPENDIX |
| D23 | A.1.1 text / replication code | the text warm starts; the code restarts every pass at zero | warm start along the `c1` grid; the problem is convex, so the fitted `alpha` agrees with a cold start to solver tolerance | T-DIRECT |
| D24 | CNS (3.3) / A.1.1, code | (3.3) adds the unpenalized constant `(n - n_l)^{-1} sum m(W_i, 1)` beside centered columns; A.1.1 and the code put the constant in the dictionary | no global constant: the cell column carries the constant within the cell, so off-cell rows carry no mass (2.4) | T-SCALE |

## 1. Scope

### 1.1 What ships

1. **Contracts** (namespace `cleverly.riesz`, advanced): `FunctionalStage`, `NestedFunctional`,
   `AnalyticRepresenter`, `DirectRiesz`, `ProvidedRepresenter`, internal `ComposedRepresenter`
   and `FunctionalStack`, fitted `RieszStageFit`, and `RieszResult`. `RieszTMLEMethod` joins
   `cleverly` beside the other methods (3.3).
2. **Method** `riesz_tmle` becomes available for every cell of 1.2 marked ships, through
   `effect.estimate(method="riesz_tmle", ...)` or `RieszTMLEMethod(representer=...)`.
3. **Analytic representers** for every catalog cell, built from the shipped mechanism code
   (`submodel_for`, `PolicySet`, `Mechanism.cumulative`), with identity to the shipped engine
   (4.2).
4. **Direct representers** (CNS minimum-distance Lasso on the default tensor cosine dictionary) for every
   catalog cell, stage by stage.
5. **Provided representers** with row identity, fold, provenance and intervention checks;
   label experimental.
6. **Custom linear `NestedFunctional`s** with a statistical label only (no causal prose, no
   evidence ID, label experimental).
7. **Inference**: targeted curve, Hájek weights, outcome scaling, clusters, smooth contrasts
   (`contrast`, `ratio`, delta-method RR/OR), simultaneous bands, repeats by the median rule, all
   through existing infrastructure.
8. **Persistence** with a post-load validity check; **diagnostics** and the assessment answers of
   section 6; four registered studies; the RieszCML option fixture (pending).

### 1.2 The catalog: every estimand and design that reaches the hook

`IdentifiedEffect.available_methods()` (`S study.py:6759-6945`) sends every functional to the
`riesz_tmle` record except the three branches that return early (trial, dose response, continuous
survival data) and the effect-modification rewrite. R1 replaces the record with
`self._riesz_availability()` (3.3), which reads the rows below **in order** and returns the first
match; the first four rows are those existing branches, and R1 changes only the dose-response
record among them. Every shipping row's predicate also requires `treatment_missingness is None`,
so a functional with a partly recorded treatment matches no shipping row: the R-G8 row refuses
it, and R-G0 would refuse it if that row were removed. "Ships" means both strategies, with the support label decided in 6.4. Each refusal is
raised before any learner and pinned by T-REF and T-REF-ALL (4.5). The `Refusal` fields are
reason, condition text, alternative, roadmap.

| typed estimand (`S study.py` line) or design | analytic | direct | record |
| --- | --- | --- | --- |
| any estimand on a trial design, `TrialATE` (2401) | refused | refused | unchanged: `TRIAL_METHOD_REFUSAL` (`S study.py:5312`, routed at 7016-7040) |
| `DoseResponseCurve` (3418) | refused | refused | R-X5 (replaces the record at `S study.py:7000-7010`) |
| any estimand on `ContinuousSurvivalData` | refused | refused | unchanged: `CONTINUOUS_METHOD_REFUSAL` (`S study.py:6951-6968`) |
| `ConditionalContrast` (3129) | refused | refused | unchanged: `no_projection_target("riesz_tmle")` (`S effect_modification.py:107`) |
| `ControlledDirectEffect` (3471), or any functional with `intermediate` set | refused | refused | R-X2 |
| `LearnedRuleValue` (2794), `OptimalRuleValue` (2869), `LearnedRuleContrast` (2979), `OptimalRuleContrast` (3063): axis `learned_rule` | refused | refused | R-G7 |
| `IncrementalMean` (3326), `IncrementalEffect` (3351), any `ipsi` axis, any `RiskRatioTilt` (`rr_tilt` axis) | refused | refused | R-X1 |
| `MSMProjection` (3395), point or longitudinal, and `msm=` on a regime or regimen contrast | refused | refused | R-G4 |
| survival and competing-risk results on binned `TimeToEvent` data; `RegimeMean` (2673) or `RegimeContrast` (2709) with `horizons` or `restricted_horizons`; a `Separable` regimen | refused | refused | R-X4 |
| `ATT` (2456), `ATC` (2488) | refused | refused | R-G1 |
| `NaturalCourseMean` (2556), `PopulationAttributableRisk` (2600), `PopulationAttributableFraction` (2615) | refused | refused | R-G2 |
| a stochastic regime or regimen, point or longitudinal (a `Randomizer`, a stochastic `RegimeMean`) | refused | refused | R-G3 |
| point `RegimeMean` or `RegimeContrast` with static or deterministic dynamic regimes | refused | refused | R-G5 |
| `ModifiedTreatmentPolicy` (3248) or `ModifiedTreatmentPolicyEffect` (3287) outside the two shipped MTP rows below: a longitudinal policy node, a `Piece` with `to_atom`, a tuned cap (`DoseQuantile`, `SupportBoundary`), a `JointPolicy` or vector dose, a `ModifiedPolicy` with a `randomizer`, and a categorical `ModifiedPolicy` (label map `apply=`, or `pieces` on a categorical node with numeric labels) | refused | refused | R-G6 |
| any point estimand with `treatment_missingness` set (`S study.py:3847`; identification at `:4623-4640`) | refused | refused | R-G8 |
| point `CounterfactualMean` (2520), discrete treatment, any arm count | ships | ships | one stage per arm member |
| point `ATE` (2364) | ships | ships | stack of two members, joint fluctuation, `_difference_against_reference` |
| point `RiskRatio` (2630), `OddsRatio` (2658) | ships | ships | stack of means, shipped log-scale delta (`S inference/delta.py:684,701`); binary outcome only, the shipped refusal otherwise |
| the point rows above with the outcome missing at random | ships | ships | one stage per arm with a composed representer (treatment and observation components); unobserved rows get the plug-in update |
| point `ModifiedTreatmentPolicy`, `ModifiedTreatmentPolicyEffect` on a scalar continuous dose with `Shift` (`S interventions/policy.py:270`) or `Scale` (350), each uncapped or with a declared numeric cap, or `Piecewise` (588), whose pieces are `(lower, upper, map)` with an uncapped `Shift` or `Scale` map (`policy.py:620-627` enforces it) | ships | ships | one member per policy, moment map `m(W,f) = f(d(A,W),W)` |
| point `ModifiedTreatmentPolicy`, `ModifiedTreatmentPolicyEffect` on a scalar continuous dose with a deterministic `ModifiedPolicy(pieces=...)` (692) of `Piece`s (428) without `to_atom`, each either an identity piece (`map=None`, `Piece.is_identity`; inverse the identity, derivative 1) or a mapped piece with its declared `inverse` and `derivative`, and no `randomizer` | ships | ships | as above; the ratio is Díaz et al. (2023) Equation (3) through `PolicySet`. P-smooth (5.3) is this row; so is the class docstring's "halve above 4" (`policy.py:705-712`), an identity piece and one mapped piece |
| longitudinal `RegimeMean`, `RegimeContrast` with static or deterministic dynamic regimens, end-of-study outcome, censoring | ships | ships | one stage per node, stored innermost first; cross-fitting required (R-L1) |
| smooth contrasts of the shipping rows | ships | ships | existing delta method |
| custom nonlinear functional | refused | refused | R-X6, at `NestedFunctional` construction |
| anything else | refused | refused | **R-G0, the default** |

Compositions of shipping cells built only from standard steps (MTP with a missing outcome, which
the shipped `mtp_submodel` already carries, `S fluctuation/submodel.py:888-960`; clusters;
weights; repeats; a declared treatment mechanism for the analytic route) ship with the label 6.4
assigns. They are not refused, because each step (chain rule, indicator reduction, cluster as the
unit) is in the Eligibility table. One of them is recorded open elsewhere: roadmap X53(d) keeps
the cross-fitted MTP with a missing outcome open for `method="tmle"`, which refuses it, for want
of evidence, not of theory (Díaz et al. 2023, Theorem 3). R1 runs it as that natural extension and
it reads experimental; `AnalyticRepresenter()` has no `method="tmle"` numbers to equal there. A
configuration of a shipping row can still refuse before any learner (R-D1 to R-D4, R-L1, R-L2,
R-O1 to R-O4, R-P1).

No mediation estimand exists at `305c37c` (`S study.py` has none; X5 owns them), so R1 adds no
record for one.

### 1.3 Refusal records

Condition texts are final wording for the code; each `IMPLEMENTATION_GAP` names its item.

| id | reason | condition | alternative | roadmap |
| --- | --- | --- | --- | --- |
| R-G0 | IMPLEMENTATION_GAP | "the Riesz engine has no adapter for {estimand} on this design; its initial catalog is listed in the technical reference." | "Fit method='tmle'." | R2 |
| R-G1 | IMPLEMENTATION_GAP | "the ATT and ATC divide by an estimated arm share, and the Riesz engine has no ratio or conditional-functional stage; its variance audit is not done." | "Fit method='tmle'." | R2 |
| R-G2 | IMPLEMENTATION_GAP | "a natural-course or attributable target composes the observed mean with counterfactual means under one parameter key, and that composition and its parameter-key audit are not done for the Riesz engine." | "Fit method='tmle'." | R2 |
| R-G3 | IMPLEMENTATION_GAP | "a stochastic regime's representer is density-valued, and the direct Riesz loss for it is not audited." | "Fit method='tmle'." | R2 |
| R-G4 | IMPLEMENTATION_GAP | "a marginal structural model projects several means onto a working model, and the Riesz engine has no projection stage or coefficient influence-curve adapter." | "Fit method='tmle' with msm=." | R2 |
| R-G5 | IMPLEMENTATION_GAP | "a regime on a point treatment needs the point engine's regime column in the Riesz adapter, and that adapter and its parity test are not built." | "Fit method='tmle'." | R2 |
| R-G6 | IMPLEMENTATION_GAP | "this policy is outside the Riesz engine's initial catalog: a longitudinal node, an atom-valued piece, a tuned cap, a vector dose, a randomized policy or a categorical label map has no Riesz adapter, and a tuned cap's variance term has no Riesz derivation." | "Fit method='tmle'." | R2 |
| R-G7 | IMPLEMENTATION_GAP | "the value of a rule learned from the data is a data-adaptive parameter, and the Riesz engine has no rule-learning stage or audit of its fold-evaluated value." | "Fit method='tmle'." | R2 |
| R-G8 | IMPLEMENTATION_GAP | "a treatment recorded on some rows only identifies the arm means through the composite recording indicator, and the Riesz engine has no recording component for its representer, no parity test against the shipped in-sample composite fit, and no cross-fitted counterpart of that fit." | "Fit method='tmle' in sample, where the composite indicator is supported." | R2 |
| R-X1 | API_REDIRECTION | "an incremental or risk-ratio-tilt intervention depends on the treatment mechanism, so the target is not a linear functional of the outcome regression and has no representer of the kind this engine fits (Balkus, Testa and Hejazi 2026, section 8)." | "Fit method='tmle' or method='ipsi'." | none |
| R-X2 | IMPLEMENTATION_GAP | "a controlled direct effect fixes an intermediate variable, and its Riesz stage is outside the initial catalog." | "Fit method='tmle'." | R2 |
| R-X4 | IMPLEMENTATION_GAP | "a survival, competing-risk, horizon or separable target needs an at-risk and event audit of each Riesz stage, which is not done." | "Fit method='tmle'." | R2 |
| R-X5 | IMPLEMENTATION_GAP | "the kernel-smoothed dose-response curve is not a functional of the Riesz engine's initial catalog." | "Fit method='tmle'." | R2 |
| R-X6 | INVALID_DECLARATION | "a stage map must be a finite linear combination of evaluations of the stage regression with known weights; a nonlinear functional of the regression has no Riesz representer." | "Declare a linear stage map, or fit a registered estimand." | none |
| R-L1 | IMPLEMENTATION_GAP | "a single-fold longitudinal Riesz fit would run Algorithm 1 in sample, which differs from the shipped single-fold LTMLE that fits each node to the targeted later node, and neither parity nor a study covers it." | "Keep cross-fitting on, or fit method='tmle'." | R2 |
| R-L2 | INVALID_DECLARATION (`MethodConfigurationError`, `S methods.py:3803-3818`) | "`split_plan` and `stratify_folds` set the folds of a point-treatment fit; the longitudinal engine draws its own folds of units, as LTMLE does." | "Remove them, or use a PointTreatment design." | none |
| R-D1 | INFERENCE_GAP | "a direct representer is a cross-fitted minimum-distance fit (Chernozhukov, Newey and Singh 2022, equation (3.7)); an in-sample fit has no rate or inference result." | "Keep cross-fitting on, or use representer=AnalyticRepresenter()." | R2 |
| R-D2 | IMPLEMENTATION_GAP | "learning the cumulative representer directly (Balkus, Testa and Hejazi 2026, Remark 1) needs the dictionary pushed through the earlier stages or the estimated earlier representer inside the moment, and no rate result for either was reviewed." | "Use DirectRiesz(target='stage'), the default." | R2 |
| R-D3 | INVALID_DECLARATION | "a direct representer fits no treatment, censoring or missingness model, so the declared learner would be ignored." | "Drop the mechanism learner, or use representer=AnalyticRepresenter()." | none |
| R-D4 | IMPLEMENTATION_GAP | "the default dictionary for stage {stage} has {p} columns at this training size, above the 4,096 the minimum-distance solver accepts; a sparse-grid or interaction-order sieve that would scale has no reviewed rate." | "Declare a smaller history, pass DirectRiesz(dictionary=...) (a non-dense dictionary withholds the interval), or use representer=AnalyticRepresenter()." | R2 |
| R-O1 | IMPLEMENTATION_GAP | "the full-refit bootstrap is not evidenced for the Riesz engine." | "Use the influence-curve interval, the default." | R2 |
| R-O2 | IMPLEMENTATION_GAP | "fold-evaluated and fold-targeted Riesz fits are not evidenced; the engine fits one pooled fluctuation per stage." | "Use the pooled fluctuation, the default." | R2 |
| R-O3 | INFERENCE_GAP | "independent nuisance folds for the regression and the representer change the remainder's empirical-process term, and no derivation of its diagnostic and variance consequences is reviewed." | "Use one fold plan, the default." | R2 |
| R-O4 | INVALID_DECLARATION | the existing `weighted_form` text (`S fluctuation/submodel.py:1565-1570`) for a weighted submodel with overlapping columns (several policies) | "Use submodel='covariate'." | none |
| R-P1 | INVALID_DECLARATION | "a provided representer must give alpha_star, the representer at the intervention state, for every stage; observed alpha is not a substitute." | "Supply alpha_star for each stage." | none |

R2's roadmap section gains the list of R1-deferred items (7.2), so each R2-tagged refusal names a
live item; no new roadmap row is opened.

### 1.4 Out of scope

Sequentially doubly robust and two-phase Riesz TMLE (Algorithms 2 and 3); longitudinal MTP as a
registered estimand (eq. 10 at `T > 1`, R-G6; a custom `NestedFunctional` can still express it,
experimental); mediation estimands (none exists at the base); ridge, neural and forest direct
learners (unread sources); sparse-grid or interaction-order dictionaries (R-D4); trimming or
clipping of a direct representer (D10); a library-wide restricted unpickler (6.6, R2); a tutorial
notebook (Q6).

## 2. Theory

### 2.1 Storage order and notation

Stages are stored innermost first, `j = 0..J-1`. Paper stage `t` (outermost first, `1..T`, `T = J`)
is stored stage `j = J - t`. The shipped `SequentialStep` tuple is time ascending
(`steps.reverse()` at `S longitudinal/sequential.py:5073` and `:5968`), so LTMLE node `time = J - j`
is stored stage `j`, and `steps[0]` is stored stage `J-1`. Every artifact, manifest, fixture and
diagnostic carries `storage="innermost_first"` and names the paper index beside the stored one.

For stage `j`: `Q_j` the stage regression, `X_j` its regressors (stage history and current
treatment/observation), `X*_j` the intervention state, `alpha[j](X_j)` the representer,
`alpha_star[j] = alpha[j](X*_j)` (the same function at the intervention state), the residual
source `Z_j` (`Y` for `j = 0`; the targeted plug-in of stage `j-1` otherwise), and two row sets:

- `A_j`, the **moment rows**: the rows of the stage's at-risk law, over which the stage functional
  averages and over which `M_j` and `G_j` of 2.4 are taken. Point mean, MTP and MAR: every row.
  LTMLE node `t`: the rows uncensored and following the regimen through node `t-1`.
- `R_j`, the **residual rows**: the rows whose residual `Z_j - Q_j` is defined and over which the
  score is summed. Point mean and MTP: every row with an observed outcome. MAR: `C = 1`. LTMLE node
  `t`: the followers through node `t` (`fitted_on`, `S longitudinal/sequential.py:6114-6118`).

`R_j` is a subset of `A_j`, and the representer's cell factor vanishes on `A_j` outside `R_j`.
`RieszStageFit` stores both masks. Taking the moment over `R_j` instead returns a different
function (the constant `1/mean` on LTMLE followers, `1(A=a)/P(A=a | W, C=1)` at a MAR stage), so
T-DMAP-ROWS pins `A_j`.

```text
omega_observed[j] = prod(alpha[k], k = j..J-1)
omega_plugin[j]   = alpha_star[j] * prod(alpha[k], k = j+1..J-1)
```

In paper terms `omega_observed[j] = omega_t` (Theorem 2's prefix product) and `omega_plugin[j]` is
`omega_t` with its own factor evaluated at the intervention state, which line 6 of Algorithm 1
leaves implicit (D16).

### 2.2 Estimands and identification

Identification is the shipped one for each estimand (`IdentifiedEffect.functional`); R1 changes no
identification record. The functionals are linear in the outcome regression chain:

- point mean of arm `a` (Corollary 1): `psi = E[Q(a,W)]`, `alpha = 1(A=a)/g(a|W)`.
- MAR (section 5.1, eq. 7): `psi = E[Q(1,a,W)]` with `Q(c,a,w) = E[Y | C=c, A=a, W=w]`,
  `alpha = 1(C=1)1(A=a)/{g(a|W) pi(a,W)}`, one stage, components `(treatment, observation)`.
- MTP (eq. 10 at `T = 1`): `psi = E[Q(d(A,W),W)]`, `alpha = g^d(A|W)/g(A|W)` for the shipping
  policies of `PolicySet` (`S interventions/policy.py:4216`), whose `ratio` and `ratio_at` are
  `alpha` and `alpha_star`. For a capped map the ratio has an indicator piece (for `Shift`,
  `g(a - delta | W)/g(a | W) 1{a <= u} + 1{a + delta > u}`), so it is bounded when `g` is bounded
  away from zero on the support, and discontinuous at the cap.
- regimen mean (Theorem 2, eq. 9): `Q_t = E[h_{t+1}(.;Q_{t+1}) | H_t, at risk]` with
  `h_{t+1}(.;f) = f(C_{t+1} = 0, A_{t+1} = d_{t+1}(H_{t+1}), H_{t+1})`; stage representer
  `alpha_t = 1(C_t = 0)1(A_t = d_t(H_t)) / {g_t(d_t|H_t) c_t(H_t)}` on `A_j`. Each stage map is
  bounded under positivity (v2's hypothesis).
- contrasts: linearity and the delta method over a fixed-dimension stack (Eligibility table).

### 2.3 Influence curve

For a member with stages `0..J-1`, the uncentered targeted curve is

```text
D_u = P*_{J-1} + sum_j omega_observed[j] * (Z*_j - Q*_j(X_j)) * 1(R_j)
```

with `P*_{J-1}` the outermost targeted plug-in, centered at `psi* = weighted mean(P*_{J-1})` and
multiplied by the mean-one weight `w` (Theorem 2; `S longitudinal/sequential.py:4741-4750` and
`S inference/influence.py:3390-3393` are the shipped forms). Residuals are set to zero off `R_j`
before multiplication, as `_residual` does (`S inference/influence.py:3298`), so a missing `Y` is
never multiplied. Outcome scaling, clusters (`influence_variance`, `S inference/cluster.py:135`),
covariance and contrasts use the shipped builders. The reported SE always reads this targeted
curve (D5).

### 2.4 Direct representer: the empirical moment problem

For stage `j` and a dictionary `b_j(X_j)` (`p` columns), on the moment rows `A_j` of the outer
training fold `I_l^c`, with weights `w`:

```text
s_k   = sqrt( sum_{A_j} w_i b_k(X_ij)^2 / sum_{A_j} w_i )                  (scale, D18)
bt_k  = b_k / s_k
M_j   = sum_{A_j} w_i m_j(W_i, bt) / sum_{A_j} w_i,   m_j(W, b) = b(X*_j)   (CNS (3.3), (3.6))
G_j   = sum_{A_j} w_i bt(X_ij) bt(X_ij)' / sum_{A_j} w_i
rho_j = argmin { rho' G_j rho - 2 M_j' rho + 2 r sum_k |rho_k| }           (CNS (3.7))
r     = l(n_train) * c1 * Phi^{-1}(1 - c2/(2p)) / sqrt(n_train)            (printed A.1.1 scale, D20)
l(n)  = max(1, ln ln n / ln ln 1000)                                       (Assumption 5, D21)
alpha[j](x) = bt(x)' rho_j,   alpha_star[j] = bt(X*_j)' rho_j
```

Both `alpha` and `alpha_star` of a held-out row come from the `rho_j` and scales of that row's
outer fold, evaluated at its observed and intervention states. The unpenalized first-order
condition is `M_j = G_j rho`, the empirical Riesz identity on the dictionary; the loss reads the
functional's intervention map `m_j` and never a propensity. This is why it is not the forbidden
"regression of an estimated inverse propensity": no array `1/g-hat` exists in the fit, no
mechanism learner runs (spy T-NOPROP), and replacing `m_j` by an observed-state evaluation changes
the solution (T-DMAP). The solver is the A.2 coordinate descent with soft thresholding, warm
started along the `c1` grid from the largest penalty (D23).

**Penalty scale (D20).** The penalty is the printed A.1.1 form times `l(n)`, with `c1` from a
grid. The journal's replication code penalizes half of it (`c_vals = c(5/4,1,3/4,1/2)*0.5`,
commented "0.5 since objective has 2r x |rho|"; `sources-econometrica.md` section 4), so its grid
in printed units is `{5/8, 1/2, 3/8, 1/4}`. No theory read decides the scale. Every fixed `c1 > 0`
times `l(n)` satisfies Assumption 5, and the noise-level reading of A.1.3, which R1 did not read
in Belloni et al. (2012), assumes loadings that equalize the score coordinates' SDs. The default has
no loadings (D22), and on law NA with unit-second-moment cosine columns the per-column SD of the
score term `bt_k(X) alpha_0(X) - bt_k(X*)` is 1.35-1.59 on the treated arm and 1.80-2.11 on the
control arm (`proto/review2/scoresd.py`), so no `c1` is "the noise level" for every column. The
scale is therefore an **empirical choice**, made by the inner CV over a grid that contains CNS's
printed grid, three of the code's four values, and the best fixed values of the prototype on both
arms: `{5/4, 1, 3/4, 1/2, 3/8, 1/4}`. Mean relative `L2` error of the default learner on law NA
(`proto/rev3/napoint.py NA 200`, 200 draws per rung, one training fold of 0.9 n; "CV" is the
inner-CV selection, with its selection counts over the 200 draws):

| arm, n | 5/4 | 1 | 3/4 | 1/2 | 3/8 | 1/4 | CV | CV selections (5/4, 1, 3/4, 1/2, 3/8, 1/4) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| treated, 1,000 | 0.275 | 0.246 | 0.214 | 0.184 | 0.179 | 0.190 | 0.190 | 0, 0, 17, 98, 59, 26 |
| treated, 2,000 | 0.238 | 0.212 | 0.184 | 0.156 | 0.145 | 0.141 | 0.147 | 0, 0, 3, 39, 87, 71 |
| treated, 4,000 | 0.207 | 0.186 | 0.163 | 0.137 | 0.127 | 0.125 | 0.127 | 0, 0, 1, 19, 77, 103 |
| control, 1,000 | 0.284 | 0.255 | 0.226 | 0.222 | 0.245 | 0.287 | 0.230 | 0, 10, 84, 79, 21, 6 |
| control, 2,000 | 0.243 | 0.218 | 0.193 | 0.175 | 0.175 | 0.185 | 0.182 | 0, 2, 34, 96, 46, 22 |
| control, 4,000 | 0.215 | 0.194 | 0.172 | 0.153 | 0.152 | 0.162 | 0.160 | 0, 1, 19, 95, 56, 29 |

On law DL the optimum sits higher on the control arm, between 1 and 3/4 (fixed 1: 0.253, 0.195,
0.162 at the three rungs; 3/4: 0.283, 0.187, 0.152; 1/4: 0.636, 0.247, 0.196), and at 3/8 on the
treated arm (0.223, 0.177, 0.144), and the CV errors are 0.235, 0.181, 0.145 (treated) and 0.252, 0.194, 0.155 (control)
(`napoint.py DL 200`). The lower edge does not bind: below 1/4 the error rises on both NA arms at
n = 2,000 and on the control arm at 4,000, and is flat on the treated arm at 4,000 (fixed 1/4,
3/16, 1/8: 0.124, 0.125, 0.130; `proto/rev3/gridedge.py 100`). The CV selections do pile up at
that edge where the error curve is flat: 1/4 in 103 of 200 draws on NA's treated arm at
n = 4,000, and in 193 to 200 of 200 at every rung for the additive control dictionary on DL's
treated arm, whose error is floor-dominated. Neither costs error, so the pilots' selection counts
(5.1) are expected to show the same pile-up. The rev-2 grid
`{5/4, 1, 3/4, 1/2}` would have pinned NA's treated arm at its lower edge. T-PENSCALE pins the
formula and the grid.

**Assumption 5 (D21).** CNS Assumption 5 requires `epsilon_n = o(r)` and `r = o(n^c epsilon_n)`
for every `c > 0`, with `p <= C n^C`. Here `epsilon_n` is the rate of `||M-hat - M||_inf`, which
under Assumption 8 is `sqrt(ln p / n)` (`sources-econometrica.md` section 3). The printed `r` is of
exactly that order, so it does not satisfy `epsilon_n = o(r)`. R1 multiplies it by `l(n)`, which
diverges more slowly than any power of `n`, so both parts hold. The schedule and the 4,096-column
limit keep `p` polynomial. `l` is 1 up to `n_train = 1,000`, 1.09 at 3,600, 1.17 at 16,000 and
1.36 at `10^6`, so at the study sizes the inflation is within the resolution of the `c1` grid.
T-ELL pins `l`.

**Scalar penalty, no loadings (D22).** Theorems 1-3 analyse (3.7) with one scalar `r` on every
coordinate. Appendix A.1.1 adds data-driven loadings `D-hat`, the offset `D-hat + 0.2I`, an
intercept down-weighted by `c3 = 0.1`, and up to 10 reweighting passes. A.1.3 justifies these only
by analogy with Belloni et al. (2012), and no source read gives the asymptotic argument for a
data-driven loading in this problem. The **default tuning is therefore the theorem
configuration**: unit-second-moment columns (D18), one scalar penalty, every column penalized
alike, and one Lasso solve per `c1`. The prototype gives no statistical reason to prefer the
loadings. On law NA's treated arm (`scalarpen.py`, 8 draws, every row it prints) the relative
`L2` error was, at n = 1,000, 0.253 and 0.188 loaded (`c1 = 1`, `1/2`) against 0.234, 0.174 and
0.191 scalar (`c1 = 1`, `1/2`, `1/4`), and at n = 4,000, 0.197 and 0.148 loaded against 0.185,
0.137 and 0.129 scalar. `DirectRiesz(tuning="appendix")` keeps A.1.1 as printed
(loadings, `+0.2I`, `c3 = 0.1` on the cell column, at most 10 passes, the `b^low` start) at the
printed scale times `l(n)`, with A.1.2's printed grid `{5/4, 1, 3/4, 1/2}`. It is labelled experimental, because no theorem read covers it, and
`riesz-direct` carries it as a reporting cell (5.3).

**`b^low` (D13, appendix tuning only).** The replication code starts from
`p0 = ceiling(p/4)` raw covariates when `p <= 60` and `ceiling(p/40)` above. R1 follows the code's
rule, not the printed `dim(b)/40`. A start from the cell column alone computes the first-pass
loadings from a constant representer, which misstates every loading on a law with nonconstant
`alpha_0`. `b^low` is the cell column followed by the cell times the ECDF main term of each history
column (level indicators for a categorical one), truncated to `max(1, ceiling(p/4))` columns at
`p <= 60` and `ceiling(p/40)` above. The default tuning has no `b^low`.

**(3.3)'s constant (D24).** CNS (3.3) writes
`alpha-hat_l(x) = (n - n_l)^{-1} sum_{i not in I_l} m(W_i, 1) + b(x)'rho-hat_l` with centered
`b_j`. The first term is the unpenalized coefficient of a global constant beside a centered
dictionary. R1 does not add it. Its columns are uncentered and carry the cell factor, so the
constant within the cell is the cell column, penalized like the others, as in (3.7) after the paper
drops the standardization, and as in A.1.1 and the replication code. A global constant would be
nonzero off the cell, where `alpha_0 = 0` and every element has `m = 0`. At an arm-mean stage
`m(W, 1) = 1`, so the term would put the value 1 on every off-cell row and break the exact cell
factor. T-SCALE pins that off-cell rows carry no mass.

**Inner CV of `c1` (D12).** `c1` is chosen from `{5/4, 1, 3/4, 1/2, 3/8, 1/4}` by the A.1.2 held-out Riesz
loss `sum[-2 m(W,bt)'rho + (bt'rho)^2]` over **5 inner folds of `I_l^c`**. The inner folds
partition the cluster units of `A_j` in `I_l^c` (each cluster in one inner fold). Each inner fit
computes its own scales and `r` with `n_inner`, its own training size; the final fit on `I_l^c`
uses `n_train = |A_j cap I_l^c|`. CNS's A.1.2 sums the loss over the outer folds, and the
replication code picks `c1` once on the whole sample before estimation (`cv.R`). Both let row `i`
vote on the model that predicts it, which R1 avoids. Each of the six candidate penalty sequences
satisfies Assumption 5, and the selected fit's error is at most the largest of the six candidate
errors, so the selected fit inherits their common rate. This finite-grid step is a documented
natural extension (7.1). `DirectRiesz(penalty=c1)` fixes `c1` instead.

**Default dictionary** (`DirectRiesz(dictionary=None)`). `b_j(x) = cell_j(x) * q_j(h)`, where
`cell_j` is the stage's intervention-cell indicator (`1(A=a)` for an arm mean, `1(C=1)1(A=a)` for
MAR, `1(C_t=0)1(A_t=d_t(H_t))` for a regimen node, and 1 for an MTP stage). `q_j` is the cell
column 1 followed by the **full tensor product** of cosine bases
`{1, sqrt(2) cos(pi u), ..., sqrt(2) cos(pi (J-1) u)}`, one per continuous history column after
its ECDF transform `u` to `(0,1)`, fully crossed with the indicators of the joint levels of the
categorical history columns. A column is categorical when it is declared categorical or has at
most two distinct values in the training fold; every other column is continuous. For an MTP stage
the treatment is a continuous history column. With `d_c` continuous columns, `L` joint categorical
levels and `J` terms per column, `p = 1 + L J^{d_c}`. Terms follow
`J(n_train) = max(4, floor(n_train^{1/5}))`: 4 up to 3,124 training rows, 5 up to 7,775, 6 up to
16,806, and growing without bound, so the span becomes dense (0, "Used as standard approximation
theory"). The floor of 4 terms matches the size that did best in the prototype at n <= 4,000: a
B-spline tensor with no interior knot (four functions per column) beat 1 and 2 knots
(`tunecheck2.py`), and the cosine tensor gave nearly the same error at `J = 4` and 5 (0.205 and
0.210 at n = 1,000, 0.157 and 0.155 at 4,000, appendix tuning; `cosine.py`).

The dictionary is declared through `cleverly.bases.Sieve` with that callable schedule
(`S bases.py:1633-1700`) over a `Tensor` (`S bases.py:1222`) of `Cosine` factors
(`S bases.py:739`). It is built per fit with each factor's `max_size` equal to the schedule's value
at the fit's largest training size, so the cap `min(size, basis.max_size)` of `Sieve.at`
(`S bases.py:1717-1719`) never binds; T-DICT asserts it. The ECDF transform is fitted on the outer
training fold (a nuisance construction, not an estimand basis, so `SAMPLE_BASIS_REFUSAL`,
`S bases.py:73`, does not apply) and stored. When `p` would exceed 4,096 at the training size, the
fit refuses before any learner (R-D4): at `J = 4` that is six continuous columns, or five with four
joint categorical levels. The studies reach two continuous columns with two levels (`p <= 51`), and one with two
levels at regimen node 2 (`p = 9`; 6.4).

**Why cosine and not B-splines.** CNS Assumption 4 (`sup_j |b_j(X)| <= C`) and Assumption 8
(`max_j |m(W, b_j)| <= C`) hold `C` fixed as `p` grows, and Assumption 3 bounds the largest
eigenvalue of `E[bb']`. A local basis cannot meet Assumption 4 once its columns are normalized as
the penalty needs. A cubic B-spline whose support has mass of order `k^{-d}`, scaled to unit
second moment, has a supremum of order `k^{d/2}`, which grows with the knots. Left unscaled, its
second moment is of order `k^{-d}` against a penalty set for unit columns: the rev-2 draft's first
prototype did that, and its Lasso returned the `b^low` fit. Every tensor cosine column is bounded
by `2^{d_c/2}` for every `J`. After the scaling of D18 the bound becomes
`2^{d_c/2} / sqrt(eta f_min pi_min)`, a law constant, because `s_k^2 >= P(level) eta f_min` for a
column on one joint categorical level. Here `eta` is the cell-probability floor (positivity),
`f_min` a lower bound on the density of the ECDF-transformed continuous history (its copula
density) on each level, and `pi_min` a lower bound on the probability of each joint categorical
level. The tensor cosine system is orthonormal under the uniform law on the cube, so the largest
eigenvalue of `E[bb']` is at most the copula density's upper bound. The cosine tensor has the same
column count as the B-spline tensor of four functions per column: 33 and 51 columns at `J = 4, 5`
for two continuous columns and two cells.

Boundedness has a price in approximation. A cosine series converges at the rate of the target's
even reflection across the cube's faces, which has a kink wherever the target's normal derivative
does not vanish there, so its projection floor on NA's treated arm is 0.051 at `J = 4`, five times the 0.0096
of the four-per-column cubic B-spline tensor (`cosine.py`, `dense.py`). Under the same default
tuning (scalar penalty, fixed `c1 = 1/2`, NA treated arm, 10 draws; `proto/review2/cos_vs_bs.py`)
the fitted errors are:

| n | cosine `J = 4` | cosine `J = 5` | B-spline, no interior knot | B-spline, one interior knot |
| --- | --- | --- | --- | --- |
| 1,000 | 0.187 | 0.194 | 0.173 | 0.386 |
| 4,000 | 0.126 | 0.129 | 0.089 | 0.158 |

So at n = 4,000 the cosine tensor's error is about 40% larger than the fixed cubic tensor's. R1
accepts that: the fixed cubic tensor is not a sieve, and a growing B-spline tensor loses
Assumption 4 (its one-knot column already doubles the error at n = 1,000), while Assumptions 4 and
8 hold for the cosine tensor at every `J`. The level gate of 5.3 is sized from the cosine fits'
own errors. Exact projection errors of the treated-arm `1/g` at `J = 4` and 5 are 0.046 and 0.034
on PL, 0.055 and 0.036 on DL, and 0.051 and 0.038 on NA (`cosine.py`). A user `Sieve` over a full
B-spline `Tensor` is dense but not uniformly bounded, so it is classified `sieve_unbounded`
(below).

The cell factor is exact, not a restriction: `alpha_0` vanishes off the cell, an element off the
cell has `m = 0`, and cell and off-cell elements have disjoint supports, so `G` is block diagonal,
the off-cell block of `M` is 0, and the Lasso puts zero on off-cell elements in sample as well as
at the population optimum. The scaling of D18 keeps this, because it does not center, and so does
D24.

**Assumption 1** (dictionary in and spanning the regression class) is honoured and reported as
follows. The fit records `dictionary_kind`:

| kind | when | Assumption 1 | interval |
| --- | --- | --- | --- |
| `sieve` | the default; or a user `Sieve` whose largest member is a full `Tensor` of `Cosine` factors over every continuous history column crossed with `Indicators` of every joint categorical level, with a schedule that grows without bound | dense, with columns bounded uniformly in `p` (Assumptions 4, 8) | shown; the support condition of 2.7 states the rest |
| `sieve_unbounded` | a user `Sieve` of the same full-tensor shape whose factors are not uniformly bounded after scaling (`BSpline`) | dense, but Assumption 4 fails as `p` grows | shown, **experimental**: the rate theorems read do not cover it |
| `saturated` | a fixed dictionary equal to the full cell-indicator design of an all-categorical history with declared levels | holds exactly: `alpha_0` is in the span | shown |
| `fixed` | any other fixed `Basis`; a `Sieve` with an integer size; a `Sieve` over `Additive` (`S bases.py:1111`), `Interactions` (1334), `UserBasis` (1475) or a partial `Tensor` | not established: the span is not dense, so `alpha-bar != alpha_0` in general | withheld, `riesz_fixed_dictionary_plugin` (2.7) |

The rev-1 dictionary (main terms, univariate splines, pairwise products) is `fixed` under this
table. Its span is additive splines plus fixed bilinear terms, and its approximation error does not
fall as its knots grow. The relative `L2(g)` error of the treated-arm `1/g` at 2, 8 and 16 knots is
0.105 on law PL, 0.142 on DL and 0.264 on NA (`dense.py`, 5.1), against the cosine tensor's
0.034-0.055 at `J = 4, 5` above.

**Variants.** No ridge or other variant is offered: none was read with a rate theorem. A user with
another learner supplies a `ProvidedRepresenter` (experimental).

### 2.5 Nested direct learning: stage `alpha_t`, not cumulative `omega_t`

The stage-`j` problem above is the unconditional Riesz problem for `f -> E[h_j(O;f) | A_j]` over
functions of `X_j`. If `alpha_t` satisfies Theorem 2's conditional identity for every `f`, it
satisfies the unconditional one for every `f * k(H)`, so the unconditional representer over
`L^2(X_j)` on the law of `A_j` is `alpha_t` itself (unique in `L2(X_j)`; the remainder's weighted
norm is equivalent to the at-risk `L2` norm under positivity). Each stage is therefore a single
bounded linear functional to which CNS Theorems 1-2 apply on the at-risk law, and `m_j` reads no
other nuisance for the catalog's static, dynamic and MTP stages. Products `omega_observed`,
`omega_plugin` and every component are formed and stored by the engine.

The rate of `omega_n - omega` follows from the stage rates by telescoping,
`||prod a_k - prod alpha_k|| <= sum_k ||a_k - alpha_k|| prod_{m != k} sup|.|`, which needs the
bounded representers Remark 2 already assumes; this is the chain rule over a fixed number of stages
and needs no new limit theorem.

Learning `omega_t` directly (Remark 1) is refused (R-D2): its moment is
`E[m_1(W, E[... m_t(W,f) ...])]`, which needs every dictionary element pushed back through the
earlier stages by extra regressions, or `E[omega_{t-1} m_t(W,f)]` with an estimated
`omega_{t-1}` inside the moment (a generated-regressor problem). No rate result for either was
read. The analytic contract still accepts a cumulative `omega` declared directly (the LTMLE adapter
uses the bounded cumulative mechanism, 3.4), so X5 can reuse it.

### 2.6 Targeting

Stage groups. Members of one `FunctionalStack` whose stage `j` reads the same fitted regression
(the arms of a point ATE, the policies of an MTP effect) are fluctuated jointly, one column per
member (the shipped `mean_submodel` and `mtp_submodel` shape, a fixed-dimension stack). Members with
separate recursions (regimens of a contrast) are fluctuated separately.

For `j = 0..J-1` (innermost first), per group:

- **covariate** (default, Algorithm 1 lines 5-6): `logit Q*_j = logit Q_j + eps_j' omega_observed[j]`
  on `R_j`; plug-in `logit P*_j = logit Q_j(X*_j) + eps_j' omega_plugin[j]`; no intercept.
- **weighted** (`submodel="weighted"`): regressor `sign(omega_observed[j])`, loss weight
  `w |omega_observed[j]|`, plug-in update `eps_j sign(omega_plugin[j])` (the shipped `weighted_form`,
  `S fluctuation/submodel.py:1543-1572`). The score is the same estimating equation. With every
  `omega > 0` on `R_j` it is exactly the intercept-with-weight update of `_fluctuate_node` (D15).
- **identity** fluctuation (`kind="linear"`) on either form, through the shipped `_solve_linear`.

Both forms solve `sum_{R_j} w omega_observed[j] (Z*_j - Q*_j) = 0`, so the stored-array curve of
2.3 has empirical mean zero up to solver tolerance, and the estimate is `psi*`. All stages are
targeted once (D2). The solver is `solve_fluctuation` (`S fluctuation/iterative.py:558`) with the
shipped `alpha`, `max_iter`, `tol`; the constant-target short circuit of `_fluctuate_node`
(`S longitudinal/sequential.py:4179-4196`) is reproduced and keeps its `constant_node_plugin`
status path.

**Logistic targeting with a learned representer.** A direct `alpha` can be negative or large.
The covariate logistic loss is convex in `eps` for any real covariate, and `expit` keeps every
targeted prediction and pseudo-outcome inside the scaler's `[0,1]`, so bounds are preserved at
every stage. The outcome passes the shipped `OutcomeScaler` (`S utils/bounds.py:202`): declared
bounds or the observed range, refused by the shipped check when an outcome lies outside declared
bounds.

**Pre-solve guard.** `solve_fluctuation` clips every iterate to `[1 - a, a]` with the shipped
`a = 0.9995` (`S fluctuation/iterative.py:684, 708, 1324-1326, 1376`), so the guard reads the
clipped limits. Before each solve the engine raises `CleverlyError` (D8) when, on `R_j`, a column
of `omega_observed[j]` is non-finite or identically zero, or (logistic, non-constant target) the
score has no root inside the clip: `s_c(+inf) >= 0` or `s_c(-inf) <= 0`, where

```text
s_c(+inf) = sum_{omega>0} w omega (Z - a)     + sum_{omega<0} w omega (Z - (1 - a))
s_c(-inf) = sum_{omega>0} w omega (Z - (1-a)) + sum_{omega<0} w omega (Z - a)
```

The message names the member, the stage (stored and paper index) and the failing condition. The
case `Z = 1` on every `omega > 0` row with no `omega < 0` row has `s(+inf) = 0` unclipped but
`s_c(+inf) > 0`; the clipped guard raises there, the unclipped one would not.

**Post-solve routing.** A `Fluctuation` that did not converge carries the shipped `failure`
classification (`_classify`, `S fluctuation/iterative.py:1312-1331`). `singular_hessian`,
`nonfinite_step` and `separation_suspected` raise `CleverlyError` naming member, stage and failure:
the guard should have excluded them, so they mark a degenerate direction. `bounds_pinned`,
`line_search_exhausted` and `max_iter_reached` keep the shipped `ConvergenceWarning`
(`S fluctuation/iterative.py:724-733`), store the `Fluctuation` on the `RieszStageFit`, and set the
fit-level status `riesz_score_unsolved` (D19), which withholds interval, p-value and band and keeps
the point estimate. T-CONV pins each route.

### 2.7 Remainder and the linear-remainder verdict

Remark 2 gives, for `psi* = Psi(P*)` with the stored curve mean zero,
`psi* - psi_0 = P_n D(P_0) + (P_n - P_0)[D(P*) - D(P_0)] + R`, with, in storage order,

```text
R = sum_j E_0[ (omega_n[j] - omega_0[j]) * (Qtilde_{n,j} - Q*_{n,j}) ]
```

where `Qtilde_{n,j}` is the true regression of the estimated targeted pseudo-outcome. For `J = 1`
it is CNS (2.5), `-E[(alpha_n - alpha_0)(Q_n - Q_0)]` up to sign convention.

**Analytic fits.** `omega_n - omega_0` is a product of mechanism errors and `Qtilde - Q*` a
regression error at each stage: a product of two nuisance errors, never linear in one. No reduced
regression on an estimated index is fitted. Verdict: **not the linear-remainder form**; intervals
ship as for the shipped engines.

**Direct fits.** Write `alpha-bar_p` for the population projection of `alpha_0` onto the span of
the dictionary at the fit's size `p`. CNS's `alpha-bar` is the projection onto the closure
`Gamma` of the regression class (cns.txt 471, 690-693); the two coincide only in the limit of a
dense sieve. Then `omega_n - omega_0 = (omega_n - omega-bar_p) + (omega-bar_p - omega_0)`, and the
second part contributes

```text
A_n = sum_j E_0[ (omega-bar_p[j] - omega_0[j]) (Qtilde_{n,j} - Q*_{n,j}) ]
```

which is **linear in the regression error** while `||alpha-bar_p - alpha_0||` does not vanish. It
vanishes exactly when `alpha_0` is in the span (`saturated`), or when the regression error lies in
the span (`alpha-bar - alpha_0` is orthogonal to the span by (2.3)), which the engine cannot check
for an arbitrary learner (Q4). Otherwise Cauchy-Schwarz gives
`|A_n| <= sum_j ||omega-bar_p[j] - omega_0[j]|| ||Qtilde_{n,j} - Q*_{n,j}||`, so `A_n` is a
product of two errors only when the first factor falls with `p`, which needs a dense dictionary.

**Support condition for a direct interval** (the text of the `sieve` support row). The interval
rests on Remark 2 (i)-(iii) of Balkus et al., with each stage representer's rate from CNS
Theorem 1, and the variance as in D10. All CNS numbering is arXiv v5. As printed, CNS Theorem 1
(the rate of `||alpha-hat - alpha-bar||`) needs Assumptions **1-6**. Theorem 2 (a slower rate)
needs Assumptions 1, 5-7 and `||G-hat - G||_inf = O_p(epsilon_n)`. Theorem 3 (asymptotic normality
of the one-step (3.1)) needs Assumptions **1-5 and 8-11**, and Assumption 7 for `V-hat -> V`
(`sources-econometrica.md` sections 2-3). R1's estimator is the targeted one, so Theorem 3 is
not applied as a theorem about it. Its outcome-side Assumptions 8-11 are the conditions R1 states
for the outcome learner. Stage by stage, on the law of `A_j`:

| CNS assumption | content | how R1 meets it |
| --- | --- | --- |
| 1 | `b_j` in `Gamma`; for every `alpha` in `Gamma` some `p`, `rho` approximate it | `Gamma = L2(X_j)`; the tensor cosine system is complete (`sieve` kind); the outcome learner's limit lies in `L2(X_j)` |
| 2 | approximate sparsity: `s` terms approximate `alpha-bar = alpha_0` to `C s^{-xi}` | a smoothness condition on `alpha_0`, stated in the support row |
| 3 | `E[bb']` has a bounded largest eigenvalue; sparse eigenvalue condition on `G-hat` | upper bound from a bounded copula density (2.4); the sparse-eigenvalue lower bound is a law condition, stated |
| 4 | `sup_j |b_j(X)| <= C` | by construction: `2^{d_c/2}/sqrt(eta f_min pi_min)` (2.4) |
| 5 | `epsilon_n = o(r)`, `r = o(n^c epsilon_n)` for all `c > 0`, `p <= C n^C` | the `l(n)` inflation (D21), the polynomial schedule and the 4,096-column limit |
| 6 | `||M-hat - M||_inf = O_p(epsilon_n)` | follows from Assumption 8, with `epsilon_n = sqrt(ln p / n)` |
| 7 | `alpha-bar = sum rho_j0 b_j` with `sum |rho_j0| < inf`, and the `C sqrt(n)` largest terms in `b` | a law condition; needed for the variance (D10) |
| 8 | `max_j |m(W, b_j)| <= C` | `m(W, b_j) = b_j(X*_j)`, bounded as in 4 |
| 9 | `E[(Y - gamma-bar)^2 | X]` and `alpha-bar` bounded | bounded scaled outcome; positivity, or a bounded density ratio for MTP (Remark 2 (i)) |
| 10 | `E[m(W, gamma_0)^2] < inf` and `int [m(w, gamma-hat) - m(w, gamma-bar)]^2 dF -> 0` | the outcome learner is consistent at the intervention state, stated |
| 11 | `gamma-hat` in `Gamma` w.p.a. 1; `||gamma-hat - gamma-bar|| = O_p(n^{-d_gamma})`; and either Assumptions 2-3 with `xi/(2 xi + 1) + d_gamma > 1/2`, or Assumption 7 with `d_gamma > 1/4` | the outcome learner's rate, stated |

The R1 tuning that the theorems do not state as printed: the finite `c1` grid chosen by inner
CV, covered by the finite-union step of 2.4 (a documented natural extension), and the column
scaling of D18, which is CNS's own standardization without the centering. The appendix loadings
are not in the default (D22).

Beyond the CNS list, the support condition requires:

1. the approximation-rate product
   `||alpha-bar_p - alpha_0|| * ||Qtilde_n - Q*_n|| = o_P(n^{-1/2})` at every stage;
2. Remark 2 (i)-(iii): bounded representers, cross-fitting, and the stage rate product
   `||alpha_n - alpha_0|| * ||Q_n - Q_0|| = o_P(n^{-1/2})`. This needs both nuisances consistent.
   With an inconsistent regression the remainder is `O(||alpha_n - alpha_0||)`, slower than
   `n^{-1/2}`, so the direct estimate is consistent but its interval is not supported (D-Qwrong,
   5.2).

Verdict for direct fits:

| dictionary | remainder | interval |
| --- | --- | --- |
| `sieve` (default) | product, under the support condition | shown; support from `riesz-direct` and `riesz-point` |
| `sieve_unbounded` | product if the rates hold, but the rate theorems read do not cover an unbounded sieve | shown, experimental |
| `saturated` | product; `A_n = 0` exactly (the analogue of a known mechanism) | shown; experimental until a study covers it |
| `fixed` | contains `A_n`, linear in the regression error | **withheld**: new fit-level status `riesz_fixed_dictionary_plugin` in `STATUS_RECORDS` (`S _inference_status.py:525`), point estimate only |

The evidence sees `A_n` directly: on law NA (5.2) a main-terms logistic `Q` has a regression error
that does not vanish, so `A_n` is a nonvanishing bias whenever the dictionary misses `alpha_0`. The
rev-1 additive dictionary there has limit ATE bias 2.41 SD at `n = 4,000` (`dense.py`), and the
default cosine tensor 0.011 SD at `J = 4` and 0.013 at `J = 5` (`cosine2.py`). With an outcome
fit whose population limit is `Q_0` or converges to it (a correctly specified GLM, or `FLEX` as
declared in 5.1), the limit of `A_n` is zero up to that fit's own limit error, and its
leading term is the mean-zero root-n term `c'(beta_n - beta)` that the curve omits, so it moves the
SE ratio, not the bias. With the declared `FLEX` (vanishing penalty) the additive dictionary on NA
has a limit ATE bias of 0.0015-0.0017 SD and an SE ratio of 1.053 at every rung
(`proto/rev3/flexvar3.py`). On kinked DL-point (5.3), where `FLEX`'s limit misses `Q_0` by at most
0.006, the fixed main-terms dictionary gives -0.0008 to +0.0031 SD and 1.030-1.033
(`proto/rev4/kink.py`). A
penalty that does not vanish breaks this: the rev-2 declaration (`1e-3` per observation) has a
limit 0.05-0.11 away from `Q_0` per arm and a plug-in ATE bias of -1.3 to -5.1 SD
(`proto/review2/flexridge.py`). The studies therefore detect a non-dense dictionary through the
main-terms-`Q` pair of `riesz-point` and through the representer-error level on DL-na (5.3), not
through a `FLEX` bias.

**Provided representers.** The remainder is Remark 2's product if the supplied representer is
consistent at a rate, which the engine cannot check: label experimental, interval shown with it.

## 3. Code

### 3.1 New package `S riesz/`

| module | contents |
| --- | --- |
| `contracts.py` | `FunctionalStage` (frozen: `name`, `regression` role/learner/rows, `moment_rows` (`A_j`) and `residual_rows` (`R_j`) builders, `plugin_map` as a finite linear combination `sum_s c_s(O) f(x_s(O))` with known weights, `intervention` state builder, `residual_source`, `representer` strategy, `identification` metadata, `targeting` map, `history`); `NestedFunctional` (stages innermost first, `evidence_id`, `output_shape=()`, `parameter_key`, causal metadata); internal `FunctionalStack` (members sharing data and the fold plan, stage groups); construction-time validation of roles, shapes, histories, row sets (`R_j` inside `A_j`), intervention evaluation, identification metadata, R-X6, R-P1 |
| `representers.py` | `AnalyticRepresenter()`, `DirectRiesz(dictionary=None, penalty="cv", tuning="theorem", c2=0.1, inner_folds=5, target="stage")` (with `tuning="appendix"` also `c3=0.1`, `max_iter=10`), `ProvidedRepresenter(alpha, alpha_star, folds, row_index, provenance)` per stage, internal `ComposedRepresenter(components, cumulative=None)` |
| `dictionary.py` | tensor cosine default sieve and its schedule, ECDF transform per training fold, column classification, cell indicators, scaling (D18), `dictionary_kind` classification of user dictionaries, the R-D4 size check |
| `min_distance.py` | the theorem tuning (scalar penalty `r` with `l(n)`, D20-D22), the experimental A.1.1 appendix tuning with its `b^low` rule, A.2 coordinate descent with warm starts, inner-fold A.1.2 CV of `c1` over cluster units of `A_j` with inner-size `r`, held-out loss and moments |
| `targeting.py` | stage-group fluctuation (2.6) building a `Submodel` (`S fluctuation/submodel.py:197`) with `observed = omega_observed`, `arms = {member: omega_plugin}` and calling `solve_fluctuation`; clipped pre-solve guard; post-solve failure routing |
| `engine.py` | `RieszTMLE`: regression phase through adapters, representer phase, targeting, curve, repeats (`median_estimates`, `S inference/influence.py:3133`) |
| `adapters.py` | built-in estimand to `FunctionalStack` (3.4); the availability table of 1.2 |
| `result.py` | `RieszStageFit`, `RieszResult`, `_validate_loaded` |
| `diagnostics.py` | stage scores, curve mean, held-out loss and moments, tails, leverage, balance, regularization, clipping, product components |

`S riesz/__init__.py` exports the contracts and `RieszResult`. The package joins a new area
"Riesz TMLE" in `tests/docs_map.py` (`AREAS`, line 201) mapped to the new technical-reference page
and the new API page (7.1).

### 3.2 Fitted artifacts

`RieszStageFit` (frozen, per member and stage): stored and paper index, stage name, `moment_rows`
(`A_j`), `residual_rows` (`R_j`), observed and intervention regression predictions (initial and
targeted), residual source, `alpha`, `alpha_star`, components and their names, `omega_observed`,
`omega_plugin`, `epsilon`, the `Fluctuation` (`S fluctuation/iterative.py:345`) with its
`converged` and `failure`, fold ids, row fingerprint, training provenance (learner fingerprints;
for direct: dictionary spec and kind, terms per column, ECDF knots, column scales `s_k`, `rho` per
fold, tuning, chosen `c1`, `l(n)`, `r`, iterations, convergence; for provided: the declared provenance), losses,
balance, clipping shares.

`RieszResult` (frozen dataclass, `CausalResult`, `S study.py:276`): `estimates`
(`ParameterEstimate`, `S inference/influence.py:1073`, one scalar per parameter), joint curve
matrix, `stacks` with their `RieszStageFit`s, `storage="innermost_first"`, `strategy`, `submodel`,
`identified_effect`, `parameter_keys`, `provenance` (`S provenance.py:143`), `method`,
`inference_status`, `support`, `assessment_cache`, `repeats` (each with repeat id), and the shared
`covariance`, `contrast`, `ratio`, `summary`, `save`. "Scalar" in the roadmap is read as: every
reported parameter is a scalar; a result holds a fixed finite set of them with their joint curve.

### 3.3 Method and study wiring

- `S methods.py`: `RieszTMLEMethod` (frozen; `models: ModelSpec`, `cross_fitting: CrossFitting`,
  `targeting: RieszTargeting(submodel="covariate", kind="logistic", alpha, max_iter, tol)`,
  `inference: Inference`, `runtime: Runtime`, `representer = DirectRiesz()`,
  `name = "riesz_tmle"`). It is a separate class, not a `TMLEMethod` subclass (`S methods.py:1463`),
  because most `TMLEMethod` options have no Riesz meaning; each `TMLEMethod`-only field a caller
  passes refuses through an `ENGINE_ONLY`-style table (`S methods.py:1356`) with R-O1 (bootstrap),
  R-O2 (fold evaluation, fold targeting), R-O3. `__post_init__` raises R-D1, R-D3 and R-L1 at
  construction where the design is known, else at `identify`-time availability; R-D4 is raised at
  fit time before any learner, once the training sizes are known.
- `S study.py`: in `available_methods` the point/longitudinal record (`S study.py:6925-6935`)
  becomes `self._riesz_availability()`. It evaluates the ordered predicate table of 1.2
  (`S riesz/adapters.py`), returns available for a shipping row, the row's record for a refused
  row, and **R-G0 for any functional no row matches** (default deny). The dose-response record
  (`S study.py:7000-7010`) becomes R-X5; the trial and continuous-survival branches are unchanged.
  `_method`'s `constructors` (`S study.py:7853-7865`) gains `"riesz_tmle": RieszTMLEMethod` (its
  annotation widens to the method protocol); `estimate` (`S study.py:7544-7556`) dispatches
  `isinstance(normalized, RieszTMLEMethod)` to a new `_estimate_riesz`, which builds the stack,
  fits and stamps `identified_effect`, `parameter_keys` through the existing `_point_parameter_keys`
  (`S study.py:7992`) or the longitudinal keys, as `_estimate_point` does (`S study.py:7880-7911`).
  `planned_fits` counts Riesz fits (stages times folds times `(6 c1 x 5 inner + 6)` minimum-distance
  solves for direct, the last six being the warm-started path on the outer training fold; `(4 x 5
  + 4)` for `tuning="appendix"`, which keeps A.1.2's printed grid).
- `S _summary/vocabulary.py:208`: the display name becomes "Riesz-representer TMLE", and the
  summary line names the strategy from `RieszResult.strategy` ("analytic", "direct" or "provided
  representer"); "TMLE with a learned Riesz representer" is wrong for analytic and provided fits.
- `S estimators/serialize.py:53-71`: `_check_result` adds `RieszResult`; `_read` then calls
  `result._validate_loaded()` for a `RieszResult` (6.6).
- `S _support.py`, `S _support_rows.py`: engine value `riesz_tmle`; options `representer`
  (`analytic`, `direct`, `provided`, `custom`), `submodel` (`covariate`, `weighted`),
  `dictionary` (`sieve`, `sieve_unbounded`, `saturated`, `fixed`, `none`), `tuning` (`theorem`, `appendix`), and, only on `riesz_tmle` point MTP keys with `representer="direct"`, `policy_form` (`single_covering_piece`, `other`; computed at fit, 6.4); rows per 6.4.
- `S _inference_status.py:525`: `riesz_fixed_dictionary_plugin` (withholds interval, p-value and
  band; reason text names CNS Assumption 1 and the remedy "use the default dictionary") and
  `riesz_score_unsolved` (withholds the same; reason text names the stage and the solver failure).
- `S assessment.py`: family `"riesz"` in `_FAMILY_METHODS` (`S assessment.py:351`) with
  `("riesz_tmle",)` and its rows in `ASSESSMENT_CAPABILITIES` (6.2). `Replayability`
  (`S assessment.py:2212-2240`): `evaluate_stored_representer` stays **false** for every Riesz
  fit, because the field reads "whether the stored representer can evaluate another parameter"
  and a direct `rho` represents only its own stage functional. That the stored representer
  reproduces `alpha` and `alpha_star` (T-PROV) is recorded under `summarize_existing_artifacts`.

### 3.4 Adapters (regression phase reused, representer normalized)

| estimand | regressions | analytic representer | direct stage map |
| --- | --- | --- | --- |
| point mean/ATE/RR/OR, MAR | `fit_nuisances` (`S estimators/_nuisance.py:2420`) outcome half with the method's learners, folds and seeds, as `TMLE._nuisances` (`S estimators/tmle.py:6288`) | `submodel_for` / `mean_submodel` (`S fluctuation/submodel.py:399-482`) on the same `NuisanceEstimates`: column `a` at observed = `alpha`, arm block = `alpha_star`; MAR adds `1(C=1)` to `alpha` and records components `g`, `pi` | `m(W,f) = f(1, a, W)` (MAR) or `f(a, W)`; `A_j` every row |
| point MTP | as above | `PolicySet.ratio`, `ratio_at` from `resolve_ratio` (`S _ratio_route.py:130`) | `m(W,f) = f(d(A,W), W)`; `A_j` every row |
| regimen mean / contrast | the shipped untargeted cross-fit recursion and stitch of `_fit_regimen_crossfit` (`S longitudinal/sequential.py:5708`), up to but not including the per-node `_fluctuate_node` loop at `:5920-5967`, which lives in `_pooled_targeting` (`:5837`), the function `_fit_regimen_crossfit` calls | `ComposedRepresenter` declared cumulatively from the bounded cumulative mechanism (`Mechanism.cumulative`, `S longitudinal/sequential.py:447`): `omega_observed[j]` = the node's `clever` (`numerator / cumulative[:, t-1]`), stage factor `alpha_t = 1(followed at t) Gbar_{t-1}/Gbar_t` recorded as derived | `m_t(W,f) = f(C_t=0, d_t(H_t), H_t)`; `A_j` the rows at risk at node `t` |

The regression phase is the shipped code because direct Riesz learning replaces the representer,
not the outcome regression (roadmap purpose). The analytic representer calls the shipped builders
on the same arrays, so parity tests the new targeting, curve, stacking, ordering and inference,
not the representer arithmetic. A custom `NestedFunctional` uses a generic regression phase
(`cross_fit_predictions`, `S estimators/_nuisance.py:1139`) with its declared learner and rows.

### 3.5 Folds

One `SplitPlan` (`S learners/crossfit.py:526`) per draw, shared by regressions and representers.
On point fits `validate` (`:964`) and `check_integrity` (`:1082`) gate a supplied plan (coverage, disjointness,
grouping, cluster integrity, row fingerprint, `missing_training_support` at `:1045` per stage's
`A_j`). A regimen fit refuses a supplied plan and `stratify_folds` (R-L2): the longitudinal folds
are LTMLE's own draw of units, passed to the regressions and the representers alike, and a node
with no training support on its `A_j` refuses before any learner (B1). Learner tuning (Super
Learner CV, the `c1` CV) stays inside the outer training fold; the
`c1` inner folds partition cluster units (2.4). Repeats are positional draws as in the shipped
engines; the report is the coordinatewise median with `_median_adjusted_variance`
(`S inference/influence.py:2992`), and each draw keeps its repeat id. With `repeats > 1`, a point
fit's `covariance()` and any operation needing one draw's joint object refuse through
`refuse_after_repeats` (`S exceptions.py:332`); a regimen fit's `covariance()` keeps the shipped
`LongitudinalResult.covariance` matrix rule (Chernozhukov et al. 2018, eq. 3.14), as its weighted
analytic twin LTMLE does.

## 4. Tests

New exact laws in `tests/discrete_law_riesz_nested.py`:

- `NESTED3`: a finite-support three-node law (baseline `W` with 3 levels, binary `A_t`, binary
  `L_t`, censoring at nodes 2 and 3, binary `Y`) whose stage representers are nonconstant at every
  node and whose third node has a three-level treatment for the categorical mutation.
- `SHIFT2`: a two-stage custom `NestedFunctional` on the `UNIT` cell masses of
  `tests/discrete_law_longitudinal_mtp.py` (doses `{0,1,2,3}` at both nodes), with the
  deterministic map `d_t(a) = min(a + 1, 3)` at each node reading the observed history. Inner
  stage (node 2): `Q_2 = E[Y | W, A_1, L, A_2]`, plug-in `Q_2(W, A_1, L, d_2(A_2))`. Outer stage
  (node 1): `Q_1 = E[plug-in | W, A_1]`, regressed on **every row** (pooled over the treatment),
  `psi = E[Q_1(W, d_1(A_1))]`. Both stage representers are density ratios
  `g^d_t(A_t | H_t)/g_t(A_t | H_t)`, so `alpha[k] != alpha_star[k]` on rows that enter the outer
  regression. Truth by enumeration; written longhand, never importing the implementation
  (`tests/unit/test_oracle_independence.py`).

Existing laws `tests/discrete_law.py`, `discrete_law_mar.py`, `discrete_law_multi.py`,
`discrete_law_shift.py`, `discrete_law_policy_point.py`, `discrete_law_longitudinal*.py` cover
single-stage and two-stage cells. "Floor" below is a named absolute floor (`RIESZ_FLOOR = 1e-10`);
every mutation must move its statistic by at least `1e3` times the floor.

### 4.1 Exact-law instruments (`tests/unit/test_riesz_exact.py`)

| test | what | nonzero witness or mutation |
| --- | --- | --- |
| T-GATEAUX | for each catalog functional (mean, ATE, RR, OR, MAR, MTP, static, dynamic, contrast), `NESTED3` and `SHIFT2`, the stored-array curve at oracle nuisances equals the numerical Gateaux derivative to `rtol=1e-8` | flipped sign of one stage's residual term fails |
| T-REMAINDER | with both regression and representer errors nonzero at every stage, `Psi(P*) - Psi_0 + P_0 D(P*)` equals the storage-order remainder of 2.7 to `rtol=1e-12` | reversed storage and prefix-in-storage (reversed) product break the identity on `NESTED3` (T-ORDER); the observed-state plug-in breaks it on the point-mean laws and `NESTED3`; the all-starred product (`prod alpha_star`) breaks it on `SHIFT2` (T-STAR) |
| T-STAR-INERT | on the indicator-stage catalog laws (`NESTED3`, point mean, MAR) the all-starred mutation leaves T-REMAINDER unchanged to `1e-12`, with the reason in the test: for an indicator stage `alpha[k] = alpha_star[k]` on every row that followed stages `k > j`, the rows where they differ are off stage `j+1`'s residual rows, and the stratified recursion discards their plug-ins (`S longitudinal/sequential.py:5967`); for `J = 1`, `omega_plugin = alpha_star`. A catalog law on which it bites makes this test fail, and the mutation then joins T-REMAINDER there | records why `SHIFT2` carries the witness |
| T-UNION | regression wrong, representer right; regression right, representer wrong: bias zero at the truth for each functional | both wrong: bias nonzero |
| T-DMAP | population minimum-distance with a saturated dictionary (`G rho = M`, unpenalized) returns `alpha_0` and `alpha_star_0` to `1e-12` for every stage map | `m` evaluated at the observed state returns a different `alpha`; `cell_j` dropped changes MAR `alpha` off `C=1` |
| T-DMAP-ROWS | the same solve over `A_j` returns `alpha_0` at a MAR stage and at an LTMLE node of `NESTED3` | the moment over `R_j` instead returns `1(A=a)/P(A=a | W, C=1)` at the MAR stage and the constant `1/mean` on followers at the node, each differing from `alpha_0` by more than the floor |
| T-SIGN | ATE with arm 0's representer sign flipped | curve mean and score move off zero |
| T-MASK | MAR law with observation depending on `A` and `W`: unobserved rows receive `P*` (the plug-in update) and contribute no residual | zeroing the plug-in update on `C=0` rows moves `psi*`; summing the score over `C=0` rows with `Y=0` moves `eps` |
| T-CF | intervention state at the wrong arm / unshifted dose / wrong dynamic history (`L_{t-1}` for `L_t`) / `SHIFT2`'s outer map applied to the intervened rather than observed `A_1` | each moves `psi` at the truth |
| T-CAT | third-arm categorical node: arm 2 mapped to arm 1's representer | fails Gateaux and remainder |
| T-CENS | treatment and censoring components multiply; product with the censoring factor dropped | fails |

### 4.2 Analytic parity (`tests/unit/test_riesz_parity.py`)

Parity means equality, per parameter, of targeted observed and plug-in predictions, the influence
curve, SE, interval and p-value, on finite-sample fits with nonzero `epsilon` (a test asserts
`|eps| > 1e-4` at every stage) that converge. Equality is `np.array_equal` where the Riesz path
calls the same functions on the same arrays; the curve is summed in the shipped association
(`w * (h * residual + prediction - psi)`, `S inference/influence.py:3384-3393`; time-ascending sum
for longitudinal, `S longitudinal/sequential.py:4742-4747`). A step that cannot reproduce the
association falls back to `rtol=1e-14` with the floor, recorded in the test.

| test | Riesz configuration | shipped engine (normalized) |
| --- | --- | --- |
| T-PAR-P | analytic, covariate; ATE, 3-arm means, RR, OR; cross-fit and single fit; Hájek weights; clusters | `TMLE` default (`target_weights=False`), same learners, folds, seeds |
| T-PAR-PW | analytic, weighted | `TMLE(target_weights=True)` |
| T-PAR-MAR | analytic, covariate | `TMLE` with `missingness` |
| T-PAR-MTP | analytic, covariate; two shifts (joint columns) | point MTP TMLE (`mtp_submodel`) |
| T-PAR-L | analytic, `submodel="weighted"`; static, dynamic, contrast, censoring, cross-fit; **clustered** (cluster ids on the panel) and **Hájek-weighted** cases | `LTMLE` cross-fit default with the same cluster ids and weights. Normalization: stored stage `j` = node `J-j`; `omega_observed[j]` = `clever`; `R_j` = `fitted_on`; `A_j` = the node's at-risk rows; the weighted form's regressor `sign(omega) = 1` and weight `w omega` equal `_fluctuate_node`'s intercept and `loss_weights` |
| T-PAR-LC | analytic, covariate (default) vs `LTMLE` on a seeded fixture (`NESTED3` sampler, n = 2,000) | targeted predictions **differ** by more than the floor when `eps != 0`; both score equations solve to the shipped tolerance; `|psi_cov - psi_LTMLE| <= 0.1 SE` (the two share the efficient curve, so the difference is `o_P(n^{-1/2})`; the bound is fixed before implementation, and an excess is diagnosed as a score defect, never loosened) (D15 witness) |

### 4.3 Direct-fit instruments (`tests/unit/test_riesz_direct.py`)

| test | what |
| --- | --- |
| T-DIRECT | coordinate descent matches a reference solve of the same penalized quadratic (`scipy.optimize` on the smooth reformulation) to `1e-8`; KKT residual below tolerance; warm-started and cold-started fits give the same `alpha` to `1e-8` (D23) |
| T-PENSCALE | (D20) on a fixed `(G, M)` the solution satisfies `|(G rho - M)_k| <= r` with equality on the active set, for `r = l(n) c1 Phi^{-1}(1 - c2/2p)/sqrt(n_train)` in the halved form; the default grid is exactly `(5/4, 1, 3/4, 1/2, 3/8, 1/4)`, searched from the largest value, and `tuning="appendix"` uses `(5/4, 1, 3/4, 1/2)`; mutations: the replication code's half penalty, and the rev-2 four-value default grid, each fail the check |
| T-ELL | (D21) `l(n)` is 1 at `n <= 1,000` and matches `ln ln n / ln ln 1000` at 3,600, 16,000 and `10^6` (1.088, 1.174, 1.359); the stored `r` of a fit equals the formula at its training size; mutation: dropping `l` fails at `n_train = 3,600` |
| T-APPENDIX | (D13, D22) `tuning="appendix"` matches a longhand A.1.1 reference (loadings, `+0.2I`, `c3` on the cell column, at most 10 passes) to `1e-8`; `b^low` has `max(1, ceiling(p/4))` columns at `p <= 60` and `ceiling(p/40)` above, with an invertible Gram; the fit's support row reads experimental |
| T-SCALE | (D18, D24) scaled and unscaled unpenalized solves give the same `alpha` to `1e-10`; scaled columns are zero off the cell; the fitted `alpha` is exactly zero on off-cell rows; mutations: centering the columns, or adding (3.3)'s global constant `mean m(W, 1)`, puts nonzero `alpha` on off-cell rows |
| T-LOSS | held-out Riesz loss at `rho-hat` is below the loss at `rho = 0` and at the cell-column-only fit on a law with nonconstant `alpha_0`; mutation: `M` from shuffled rows gives no improvement and the diagnostic flags it |
| T-HELD | held-out moment `max_k |mean_held (b_k(X*) - alpha-hat b_k(X))| / sd` below a declared bound; mutation: a representer of a different functional (wrong arm) fails |
| T-SAMEFOLD | spy: row `i`'s `alpha` and `alpha_star` come from one `rho` and one set of scales, those of `fold(i)` |
| T-LEAK | spies on regression, representer and `c1`-CV fits record training rows: no fit predicting row `i` saw row `i`; inner CV folds lie inside the outer training fold and inside `A_j`; no cluster is split across inner folds; each inner `r` reads its own inner training size (D12) |
| T-NOPROP | a direct fit calls no treatment, censoring or missingness learner and builds no `Propensity` (spy on `fit_nuisances`' mechanism half; `UnfittedPropensity`, `S estimators/_nuisance.py:358`, is the precedent); declaring one raises R-D3 |
| T-PROV | stored `rho`, scales, ECDF knots and dictionary reproduce `alpha`, `alpha_star` bit for bit after save/load, recorded under `summarize_existing_artifacts`; `evaluate_stored_representer` is false |
| T-TAIL | extreme-representer diagnostic: on laws with shrinking overlap, max `|alpha|`, the 99th percentile, Kish ESS share of `omega` and leverage move monotonically and the declared flag fires at the severe law and not at the moderate one; mutation: diagnostic computed from `alpha_star` alone misses an observed-state tail |
| T-DICT | the default schedule gives `J = 4, 5, 6` at 3,124, 7,775 and 16,806 training rows and `J = 5, 6, 7` at 3,125, 7,776 and 16,807 (exact integer fifth roots, so a floating-point root cannot drop a term); `Sieve.at(n)` returns the schedule's full tensor for every `n` from 100 to `10^6` (the cap never binds); `p` follows `1 + L J^{d_c}`; every scaled column is bounded by `2^{d_c/2}/sqrt(eta f_min pi_min)` on a law with known `eta`, `f_min`, `pi_min`; a history with `p > 4,096` raises R-D4 before any learner; `dictionary_kind` is `sieve` for the default and a full-`Tensor` `Cosine` user `Sieve`, `sieve_unbounded` for a full `BSpline` tensor, `saturated` per 2.4, and `fixed` for `Additive`, `Interactions`, `UserBasis`, partial `Tensor` and integer-size sieves; `riesz_fixed_dictionary_plugin` withholds the interval for `fixed` only; mutation: the rev-1 additive dictionary classifies as `fixed` |
| T-DENSE | exact projection (quadrature, `cosine.py` method) of a non-additive `alpha_0` (law NA's `1/g`) onto the default dictionary at `J = 4, 5` has relative error below 0.06, and onto the rev-1 additive dictionary above 0.2 at every knot count (the nonzero witness for density) |
| T-RATE | on a smooth law, held-out `||alpha-hat - alpha_0||` falls with `n` across three sizes (unit-scale, seeded, deterministic) |

### 4.4 Discrepancy and solver tests

| test | assertion |
| --- | --- |
| T-D1 | a 2-stage functional's outermost stage has a representer and the innermost residual carries the full product; paper index recorded |
| T-D2 | every stage records `eps`; skipping stage 0's fluctuation leaves its score above tolerance (mutation) |
| T-D5 | on a fit with `eps != 0`, reported SE equals the targeted-curve SE and differs from the untargeted-curve SE by more than the floor |
| T-D6 | default submodel is covariate; on the MTP law the weighted form's targeted plug-in differs from the covariate form's |
| T-D7 | `ProvidedRepresenter` without `alpha_star` raises R-P1 before any learner |
| T-D8 | zero, non-finite and rootless directions raise `CleverlyError` naming member and stage; the rootless case `Z = 1` on every `omega > 0` row raises under the clipped guard (mutation: the unclipped guard lets it through) |
| T-D9 | one `eps` per stage group on unequal folds (sizes 50, 150, 300); a per-fold `eps` mutation differs |
| T-D10 | the direct support row's condition text names CNS Assumption 7, opens with the label text of 6.4, names the fitted learners only in the informational sentence of 6.4, and carries no outcome-side scope or certification sentence (no "studied beside", Super Learner or boosting; X129) |
| T-CONV | (D19) for each `failure` value of the shipped classification (`singular_hessian`, `nonfinite_step`, `line_search_exhausted`, `separation_suspected`, `bounds_pinned`, `max_iter_reached`), produced by a crafted stage where one exists and by a stubbed `solve_fluctuation` returning the shipped `Fluctuation` otherwise, the engine raises `CleverlyError` for the first group and warns and sets `riesz_score_unsolved` for the second, with the stage and failure in the text; the classification is read from the shipped `_classify`, not copied |

### 4.5 Folds, repeats, persistence, refusals

- T-FOLDS (point fits): supplied plans with overlap, a missing row, a split cluster, a wrong
  fingerprint, or a stage with no training support on `A_j` raise before any learner, each with
  its own message. On regimen fits a supplied plan raises R-L2, and a fold whose training rows hold
  no follower at a node raises before any outcome learner, with its message.
- T-UNEQUAL (point fits): on folds of sizes 50, 150, 300 the estimate is the weighted row mean of `P*`, not the
  mean of fold means (an equal-fold-average mutation differs).
- T-REPEATS: `repeats=3` reports marginal medians and `_median_adjusted_variance`; repeat ids kept;
  a point fit's `covariance()` raises `CapabilityError` with the `refuse_after_repeats` record,
  and a regimen fit's follows the shipped matrix rule; a contrast is the median of per-draw contrasts. Run on a point ATE and on
  a longitudinal `RegimeContrast` (analytic and direct).
- T-PERSIST: round trip compares every artifact, score, diagnostic, estimate, curve, metadata
  record and cached assessment; load errors when `alpha_star`, stage order, `storage`, a row set,
  a component or a product is removed or reordered, or when the artifact tree holds a type outside
  the checked set (6.6).
- T-REF: every refusal of 1.3 raised pre-fit with its exact record (spy: no learner constructed);
  `tests/unit/test_refusal_codes.py` sees the roadmap ids.
- T-REF-ALL: walks every estimand class exported by `cleverly` whose module is `cleverly.study`,
  and builds each on every design it accepts from a fixture table (point binary, point categorical,
  point continuous dose, point vector dose, point binary with `treatment_missingness`,
  longitudinal, binned survival, continuous survival, trial; with and without `intermediate`,
  `msm=`, horizons, separable and stochastic regimens; on the continuous dose, one policy of each
  kind: `Shift` and `Scale` uncapped and capped, a tuned cap, `Piecewise`, a continuous
  `ModifiedPolicy` of one mapped `Piece`, one of an identity piece and a mapped piece (the
  `policy.py:705-712` example), one with a `to_atom` piece, one with a `randomizer`; on the
  categorical treatment, a label-map `ModifiedPolicy`). It
  asserts that the `riesz_tmle` record is available exactly for the shipping rows of 1.2 and
  otherwise equals the row's record; that a functional no row matches gets R-G0 (a synthetic
  functional with an unknown axis); and that an exported estimand class absent from the fixture
  table fails the test, so a new estimand forces a catalog decision.
- T-MTP-LABEL: on a continuous-dose MTP design, a direct fit's support classification reads
  supported for one covering mapped `Piece` under a finite declared `Support`. It reads
  experimental, with the 6.4 reason in its text, for each of: an identity piece plus a mapped
  piece, one mapped piece narrower than the `Support`, `Support(-inf, inf)`, no declared
  `Support`, callable piece bounds, an uncapped `Shift`, a capped `Shift`, and `Piecewise`. The
  key's `policy_form` is asserted on each fixture, so a wrong predicate and a wrong row both fail.
  The analytic route keeps the shipped engine's labels, and the test asserts them unchanged.
- Updated pins: `tests/unit/test_causal_study.py:943-958` (riesz_tmle now available for ATE; a
  refused estimand keeps the structured-refusal assertion), `tests/unit/test_capability_row_predicates.py:2275-2282`
  (pick a refused estimand for the `riesz_tmle` IMPLEMENTATION_GAP row),
  `tests/unit/test_conditional_contrast.py:149` unchanged.

### 4.6 Secondary fixture (RieszCML 892c9b0)

`tests/canonical/option_fixtures/` entry `riesz-cml` (pending; script hash in the registry). The R
script receives cleverly's out-of-fold regression and mechanism predictions and the row-to-fold
assignment as data columns, declares `alpha = ~ I(A==a)/g`, `alpha_star = ~ 1/g`, runs
`riesz_tmle(..., fluctuation_method = "covariate", fluctuation_type = "logistic", bounds = ...)`
for the point ATE, and a two-stage `ComposedRieszCurve` for a static regimen. The parity test
compares targeted predictions and point estimates to `rtol=1e-8`; it does not compare SEs (D5) but
asserts that RieszCML's reported SE equals the untargeted curve's and differs from cleverly's. The
self-test writes a payload in the schema and requires every mutated copy (reversed product,
observed-state plug-in) to fail; the all-starred mutation is not in this self-test, because both
fixture laws have indicator stages (T-STAR-INERT).

## 5. Studies

### 5.1 Shared design

- Python studies gate the PR. No study declares a pending comparator: RieszCML joins `riesz-point`
  and `riesz-regimen` in its own later change, which adds the reference with its Dockerfile and
  runner and regenerates both studies (5.6).
- **Prototype measurements** behind the numbers below, runnable with
  `/home/user/cleverly-tmle/.venv/bin/python <script> [args]`. In `rows/R1/proto/rev2/` (run from
  that directory): `dense.py` (exact projections and limit biases on PL, DL, NA), `mtp.py` (DL-mtp
  ratio bounds and projections), `nawrong.py` (NA analytic both-wrong bias, plug-in SE ratio),
  `riesz_proto.py` (numpy prototype of 2.4), `qwrong.py` (D-Qwrong bias with the B-spline
  prototype), `tunecheck.py`, `tunecheck2.py` (knots and `c1`), `cosine.py` and `cosine2.py` (the
  default cosine tensor: projections, limit bias, DL-mtp), `scalarpen.py` (loaded against scalar
  penalty), `cost5.py` (appendix-tuning cost per fit). In `rows/R1/proto/rev3/` (any directory;
  they load the rev-2 helpers through `common.py`): `napoint.py LAW R` (the default learner with
  the six-value CV grid on NA or DL: errors per fixed `c1` and CV, selection counts, the additive
  dictionary's per-draw floors, and on NA the D-Qwrong and C-additive remainders per estimand),
  `gridedge.py R` (penalties below the grid), `flex.py R [rev2]` (`FLEX`'s population limit and
  finite-sample error and remainder), `flexvar3.py` (expected readings of C-fixed and R-additive
  with the declared `FLEX`), `cost6.py LEVELS` (default-tuning cost) and `flexcost.py` (`FLEX`
  cost). In `rows/R1/proto/rev7/` (pilot diagnosis; run from the `r1-studies` worktree with its
  `src` and tests on the path): `diag.py na|wo R OUT` (paired arms on fresh draws with the oracle
  term; outputs `diag_na.out`, `diag_wo.out`), `cvratio.py point|direct|na|wo` (control-variate
  SE ratios of the committed pilots, regenerating their draws), `shrink.py` (the representer's
  shrinkage), `sizecv.py` (the calibration families' pass probabilities) and `c1grid.py LAW R OUT`
  (the widened `c1` grid; `c1grid.out`). In `rows/R1/proto/rev5/`: `ratecheck.py` (the bounded rate check of the outcome-limit check
  for the declared `FLEX` and its mutation witnesses on DL-point and DL-mar). In `rows/R1/proto/rev4/`: `kink.py R` (the kinked DL-point outcome: `FLEX`'s limit
  error per `k`, the finite-sample remainder, the outcome-limit check and its mutation witness,
  and C-fixed's expected reading on DL-point; `flex.py` and `flexvar3.py` read DL-point without
  the kink, so for DL-point they now serve only the DL-na and rev-2 comparisons). The review's
  scripts in `rows/R1/proto/review2/` (`rate.py`, `qwarm.py`, `qwarm_add.py`, `flexridge.py`,
  `flexrem.py`, `scoresd.py`, `cos_vs_bs.py`, `limitfluct.py`) and `rows/R1/proto/review3/`
  (`fluct.py`, `flexmut.py`, `flexspan.py`) and `rows/R1/proto/review4/` (`check.py`, `mut.py`,
  `frozen.py`) are cited where used. The rev-2 scripts `flexbias.py`, `flexvar.py`, `qwrong_cos.py`, `cost4.py`
  measure the rev-2 `FLEX` or the rev-2 grid and are superseded by `flex.py`, `flexvar3.py`,
  `napoint.py` and `flexcost.py`. Every design test recomputes its numbers from the law; the
  scripts are not inputs to any study.
- **Margins** defaults (`calibration_se_ratio = (0.93, 1.07)`, `calibration_coverage =
  (0.92, 0.98)`, 99% intervals; `tests/studies/evidence/registry.py:16-40`).
- **Pilots and sizing** (guide/studies.md "Sizing"). Every calibration cell, and every power cell
  whose power is not exact from the law, gets a pilot of **1,200 draws** at its declared `n` on the
  seed stream `<slug>-pilot`, disjoint from the declared stream and never pooled into it. The
  pilots run on the frozen head (8.2), after the default dictionary and tuning have landed, and are committed
  with the declaration. 1,200 is chosen so that each arm's predictive SD of the SE ratio is well
  inside the band: the guide's 0.95 pass probability at R = 2,400 implies a per-draw SD of the
  SE-ratio estimate of about 0.76 (`0.07 = 4.54 x 0.76 / sqrt(2400)`), so 1,200 pilot draws leave
  about 0.022, under a third of the band's half-width; 400 draws would leave 0.038, over half, the
  case the guide says the pooled rule cannot size. The design test reads the committed pilots: per
  row, the pilot SE ratio, its bootstrap SD (1,000 resamples of pilot draws) and coverage; the
  predictive distribution of the declared statistic at R (pilot uncertainty plus sampling at R);
  and the row's pass probability (SE-ratio interval inside the band times the coverage-band
  probability). When every arm's predictive SD at the pilot size is at most 0.023, R is the
  smallest multiple of 400 with family-wise pass probability at least 0.95 (arm-pooled predictive
  rule). Otherwise each arm is sized at target (pass probability at SE ratio 1 and nominal
  coverage, family product at least 0.95), the pilot of any arm whose plug-in pass probability is
  below 0.90 is extended by 1,200 draws, and a confirmed departure is diagnosed before the
  declaration. The design test fails when the computed R exceeds the declared R. Every pilot of a
  direct cell also stores the `c1` the inner CV selected per draw, fold and member, and the design
  test reports the selection counts over the grid. Each study's R is the one its pilots size,
  with a floor of 3,200 (5.7): `riesz-point` 3,200 (sized at 2,000, held at the floor, 5.2),
  `riesz-direct` 4,800 (5.3), `riesz-weak-overlap` 3,200, and `riesz-regimen` 3,200 (sized at 3,200, 5.4). The floor keeps the unpiloted bias cells' 99% half-width at
  0.046 SD; the union arms that no pilot reads (A-gwrong, D-alphawrong) show at most 0.04 SD of
  bias in the design review's probe.
- **Calibration statistic.** The
  SE-ratio leg of every R1 calibration row, controls included, reads the **control-variate SE
  ratio** `mean(SE) / SD_cv` in place of `mean(SE) / SD-hat`. This is an R1-only variant of the
  shared rule of guide/studies.md "Sizing" and method-benchmarking S5, which stay unchanged for
  every other study. Eric adopted it for R1 on 2026-11-30 (decision card in the row thread);
  as a one-row decision it lives here, not in guide/decisions.md. Had it been declined, that would
  not have been a re-size: on the empirical leg
  the calibration families reach 0.405 at R = 3,200, 0.689 at 12,000 and 0.804 at 40,000
  (`riesz-point`), and 0.110 at 4,800, 0.292 at 12,000 and 0.501 at 40,000 (`riesz-direct`), so no
  R up to the 40,000 ceiling sizes either study. A decline would have sent those calibration rows
  back to design (for example the conservative reading of guide/studies.md "Red cells", or a
  different instrument), with the owner, before any declaration. The design tests pin these
  empirical-leg probabilities.
  - **Method** (reusable by any study whose law has an exact efficient influence curve).
    - Per draw, the oracle linear term `L = psi_0 + P_n phi_0` is computed from the drawn rows
      alone, with no fit. `phi_0` is the exact efficient influence curve from the law's quadrature
      or enumeration (5.2-5.5).
    - `SD_cv^2 = var_eff / n + Var-hat(psi-hat - L) + 2 Cov-hat(psi-hat - L, L)`.
    - On every sample this equals `Var-hat(psi-hat) + (var_eff / n - Var-hat(L))`: a control
      variate with coefficient 1. It is unbiased for `Var(psi-hat)` if and only if
      `n Var(L) = var_eff`, whatever `L`'s relation to the estimator. A poorly matched `L` costs
      only the variance reduction, and the bootstrap interval reports that cost.
    - `L` is a mean of i.i.d. rows, so cross-fitting, MAR and MTP do not enter `Var(L)`.
    - The reported SE enters only the numerator, so the statistic cannot hide an SE deficit. A
      missing curve term, a missing MAR `1/pi`, or C-invalid's plug-in-only SE reads far below
      0.93.
    - The interval is the 99% bootstrap interval over draws, as for the empirical ratio. Its
      half-width at R = 3,200 is about 0.01 with a GLM outcome and 0.015 with `FLEX`.
  - **Its condition, checked directly.** The statistic depends on one fact,
    `n Var(L_coded) = var_eff`. Per law (NA, DL-point, DL-mar, DL-mtp P-smooth, WO, RL) and per
    estimand scale, the design test pools the coded `phi_0` over the rows of every pilot draw
    (2.4-4.8 million rows) and asserts two things:
    - `|Var-hat(phi_coded) / var_eff - 1| <= 0.005` (its SE is about 0.001). Today the ratio is
      0.999-1.001 on every law (`proto/review5/check.py var`).
    - `|mean(phi_coded)|` is within 4 SEs of 0.

    Each `*_properties.py` re-runs both checks on the full run's rows. Two mutations must fail
    the pooled check:
    - dropping the residual term of `phi_0` (0.003-0.006 of `var_eff`, 0.43 on DL-mtp);
    - `var_eff` scaled by 0.96 (ratio 1.042, about 40 SEs off).

    Flipping a control arm's sign reads 1.04-1.10 on the pooled check, so it is caught too.
    An error that leaves `n Var(L) = var_eff` intact, such as a sign flip of a term that preserves
    the variance, leaves the statistic unbiased and only widens its interval, so it is harmless.
    The empirical-vs-control-variate agreement check (within 3.5 bootstrap SDs) stays only as a
    coarse cross-check: at a 1,200-draw pilot it sees variance errors above about 14% (7% in SD).
    At the runs' sizes the `oracle_condition` rows' tolerance is 7.6-14 SEs, so their chance of a
    false fail is below 1e-13, while the mutations miss by about 40 SEs.
  - **What changes, both ways** (`proto/review5/check.py power`). The control-variate leg is
    sharper at the band edges and easier to pass inside the band, because it removes the Monte
    Carlo noise of `SD-hat`.

    | probability the SE leg passes | riesz-direct, R = 4,800 | riesz-point, R = 3,200 |
    | --- | --- | --- |
    | true ratio 0.95, control-variate leg | 0.95 | 1.0 |
    | true ratio 0.95, empirical leg | 0.30 | 0.18 |
    | true ratio 0.94, control-variate leg | 0.32 | 0.76 |
    | true ratio 0.94, empirical leg | 0.06 | 0.04 |
    | true ratio 0.92, either leg | about 0 | about 0 |

    (Normal approximation with the pilots' bootstrap SDs, as `proto/review5/check.py power`.)
    A row whose true ratio is inside the declared band therefore now passes as the band intends.
    Under the empirical leg it passed only when the Monte Carlo noise happened to favour it.
    Ratios outside the band still fail. The band, the coverage leg and the red-cell reading are
    unchanged, and the empirical ratio is reported beside every row.
  - **Failure accounting and harness work**, done in the R1 study modules without touching the
    shared rule:
    1. `L` as an extra replicate column in each driver's rows;
    2. a module `PROPERTY_RULES` entry for the control-variate clause;
    3. that clause's lost-value candidate set. The S5 enumeration covers only the empirical ratio.
       A lost draw's `L` is computable from its seed, so only its estimate needs fills;
    4. the property differential's perturbations of the `L` column;
    5. the clause's binding, decided by a `std_error` scale as for the empirical clause.

    Every family these studies compute declares its lost-replicate rule in `PROPERTY_RULES`, so a
    lost replicate never falls through to a shared rule that reads another statistic. A
    synthetic lost draw per family checks that its rule accounts for it and leaves passing rows
    green, and removing a rule fails that test.
    - `riesz-point`: `bias_role_rule(["union_bias"])`;
      `sizing.cv_calibration_rule(var_eff=..., oracle_of=...)`, for `interval_calibration`, which
      regenerates a lost draw's `L` from its seed; `sizing.coverage_floor_rule()`, the exact
      floor; `separation_rule()`, which fills both arms of a `paired_separation` pair.
    - `riesz-direct`: `bias_role_rule(["ladder_bias"])`; `sizing.cv_calibration_rule(...)`;
      `sizing.bias_only_rule("root_n_and_efficiency")`, the bias clause alone;
      `level_rule()`, for `representer_level`. `root_n_rate` keeps the shared rate rule.
    - `riesz-weak-overlap`: `sizing.coverage_floor_rule()`; `response_rule()`, the exact firing
      interval of `diagnostic_response`.
    - In every study, `oracle_condition` has its own rule: it pools the surviving draws' rows with
      the lost draws' moments, regenerated from their seeds, so a lost draw never changes the law
      check it reads.

    The general harness change (the variant in guide/studies.md "Sizing" and S5 for every study)
    is proposed as a separate backlog item, not done here.
- **Sizing with the control-variate ratio.** The predictive centre of each row's SE ratio is its
  pilot control-variate ratio with its bootstrap SD. The coverage leg's predictive centre is the
  normal-theory coverage `Phi(1.96 r - b) + Phi(1.96 r + b) - 1` at that ratio `r` and the pilot's
  standardized bias `b`; the design test also asserts that the pilot's empirical coverage lies in
  its exact 99% interval around that centre. The arm-pooled rule then sizes R as before (smallest
  multiple of 400 with family-wise probability at least 0.95). The rows of a study share draws, so
  the family probability is simulated jointly from the pilot's paired bootstrap, not taken as a
  product.
- **Pilot diagnosis**, run before any gate was changed (`proto/rev7/diag.py`,
  `cvratio.py`, `shrink.py`, `c1grid.py`; paired arms on fresh seeds). No defect was found.
  - Bias is not the cause of the low readings: every calibration row's standardized bias is
    within 0.05 SD.
  - The reported SE is right. On the `riesz-direct` pilot it is within 1.4% of the exact
    efficient SD on every law (DL-point 1.002, DL-mar 1.014, DL-na 1.009), and the analytic arms
    with GLMs read 1.005-1.011. A wrong curve, wrong residual rows or wrong fold handling would
    move this ratio, not the estimator's spread. (The untargeted curve in place of the targeted
    one would not move it measurably, since the two differ at `O(n^{-1/2})`.)
  - The estimator's spread is 3.2-5.0% above efficient at n = 4,000 with `FLEX` (1.032 DL-point,
    1.050 DL-mar, 1.038 DL-na). The
    control-variate ratio is 0.971 (DL-point), 0.966 (DL-mar) and 0.972 (DL-na), against the
    empirical 0.952, 0.970 and 0.951, whose `SD-hat` was high by about one Monte Carlo SD. Two
    second-order sources were measured on paired draws:
    1. `FLEX`'s own estimation noise. On 384 fresh NA draws at n = 4,000 (`diag.py na`) the
       residual `psi-hat - L` has SD 0.26 efficient SDs with `FLEX` against 0.06 (analytic) and
       0.15 (direct) with the correct GLM. The analytic and direct arms with `FLEX` differ in SD
       by 0.4% (paired bootstrap SD 0.004), so the extra spread is the outcome fit's, shared by
       any estimator that uses it. The analytic SE tracks it through its noisier residuals
       (control-variate ratio 1.005); the direct SE tracks it less (0.988, against 0.984 with the
       GLM).
    2. The Lasso representer's shrinkage. The fitted representer's norm, weighted by
       `Q(1 - Q)`, is 1.5-3.5% below the true one per arm (`shrink.py`: NA 0.985 and 0.965, WO
       moderate 0.968 and 0.965, n = 2,000), so the residual part of the direct curve's variance
       is 3-7% low. On shared draws the direct mean SE is 2.4% below the analytic twin's on NA
       (`riesz-point`, n = 2,000) and 3.8% below on WO moderate, with SDs within 1%.
    The calibration families' pass probabilities are in 5.2 and 5.3; the design tests simulate
    shared-draw rows jointly (`proto/rev7/sizecv.py` only multiplies them).
    The direct shortfall shrinks with n (control-variate ratio at n = 1,000 / 2,000 / 4,000;
    1,200 draws per rung from the representer and calibration pilots, as the design test pins):
    - DL-point 0.916 / 0.967 / 0.971;
    - DL-mar 0.934 / 0.950 / 0.966;
    - DL-mtp 0.978 / 0.984 / 0.983;
    - DL-na 0.963 / 0.966 / 0.972.
    Both are second-order terms of 2.7's expansion that vanish with n. They put the direct
    control-variate ratio at 0.966-0.986, inside the band, against 1.00 for the analytic arms
    (`riesz-point` A-both 1.004 and 1.005, WO analytic 1.003).
  - The `c1` grid's edges do not move a reading. The pilot chose the top value 1.25 in 39% of
    DL-mar control-arm fits at n = 4,000 (78% at n = 1,000) and the bottom value 1/4 in every
    DL-mtp P-smooth fit. Refitting the same draws with the grid widened to
    `{2, 3/2, 5/4, ..., 1/4, 1/8, 1/16}` (`c1grid.py`: DL-mar 200 draws, DL-mtp 150, DL-point
    100) moves the estimate by at most 0.014 SD per draw, the mean SE by at most 0.4%, and the
    representer error by at most 1.2%. The selections spread to the new neighbours, so the
    held-out loss is flat across the edge. The grid stays as shipped; the selection counts stay a
    reported reading (`c1_edges`), and the record states the edge shares, including that DL-mtp
    P-smooth picks the lower edge in every fit.
  - The weak-overlap moderate rung is not under-covered. On 1,200 fresh draws coverage is 0.943
    (analytic) and 0.939 (direct), with control-variate ratios 1.003 and 0.975. The 200-draw
    pilot's 0.915 and 0.905 were one low block on shared draws (correlation 0.99 between the
    arms), the case guide/studies.md "Coverage readings" warns of.
- Bias cells: standardized bias within 0.25 SD; at R = 3,200 the 99% CI half-width is 0.046 SD.
  Coverage-floor cells: exact 99% lower bound at least 0.90; at true 0.95 it is about 0.940, and
  a coverage-floor pilot of 200 draws cannot size it (its Jeffreys posterior is too wide), so
  every coverage-floor cell's pass probability reads a pilot of at least 1,200 draws.
- Controls are their own scenarios with distinct named seed streams. Truths are computed by
  finite enumeration times Gauss-Legendre quadrature in each continuous coordinate. A coordinate
  in which the law has a kink or a jump is split there: DL-point and DL-mar split `W1` at 0.2. The
  design test has two independent routes, both split where the law requires: 64 points per
  coordinate (32 + 32 when split), and 400 per coordinate (400 + 400 when split). They agree to
  1e-6 on DL-point (ATE 0.153333, efficient variance 1.09892) and DL-mar (variance 1.53355), and
  4e7 Monte Carlo draws give 0.15333 (`proto/review4/check.py`); the design test requires
  agreement to 1e-5. For each direct cell the design test also computes the
  exact projection of `alpha_0` onto the declared dictionary at each rung's `J(n)` and requires a
  relative `L2` error below 0.10 for a gated dense arm (the values are in 5.2-5.5).
- **Arms and learners** (`guide/studies.md`, "Nuisances in estimator studies"; `guide/decisions.md`
  2026-11-30). A study validates the estimator, never a nuisance learner. Each study fits a
  correctly specified arm, which isolates the estimator and whose cells gate, and, where the claim
  covers adaptive fits, an adaptive arm with a declared learner that reaches the rate on the
  study's law, whose nuisance error is reported. No arm's learner reaches a support key, a row's
  learner fields or a label (6.4); the rows' `limits` name the learners each study fitted, as
  information. The study learners are:
  - correct and misspecified parametric GLMs. The misspecified GLMs of `riesz-point` are
    union-model and control arms, not learner evidence;
  - `FLEX`, R1's adaptive arm: the outcome fit of every `riesz-direct` cell, a study instrument the
    library does not ship. It reaches the rate on the study's laws (correctly specified on DL-na and
    DL-mtp; a consistent sieve with a computed limit error of at most 0.006, falling across the
    ladder, on DL-point and DL-mar), and its nuisance error is reported exactly: its population
    limit is computable by quadrature, so the outcome-limit check below bounds the outcome side of
    the product remainder and its mutation witnesses tell a learner miss from an estimator defect.
    The library's default learner library is allowed but not required by the rule, and no estimator
    property is left that a default-library arm would test and `FLEX` cannot, so R1 runs none.

  `FLEX` = logistic (binary
  `Y`) or linear (continuous `Y`) regression on the tensor cubic B-spline basis of the
  ECDF-transformed continuous covariates (a continuous treatment is one of them), crossed with the
  cells of a discrete treatment (arm-specific coefficients) and the categorical cells, with
  `k(m) = max(0, floor(m^{1/5}) - 3)` interior knots on the training size `m` (0, 1 and 2 at the
  ladder's 900, 1,800 and 3,600 training rows, and growing without bound), fitted by Newton's
  method on the **summed** loss plus `(1e-3/2) ||beta||^2`. The total penalty is fixed, so the
  per-observation penalty `5e-4/m` vanishes, and `FLEX` is a consistent sieve.
  - **Where `FLEX` approximates.** DL-point and DL-mar carry an outcome term outside the span at
    every finite `k`: the kink `1.6 max(0, W1 - 0.2)` (5.3), placed at `u = 0.6`, off every knot
    of the rule at the ladder. `FLEX`'s population limit there (quadrature split at the kink,
    `proto/rev4/kink.py 40`, part 2) is 0.0058, 0.0048 and 0.0026 from `Q_0` on the treated arm
    and 0.0047, 0.0044, 0.0021 on the control arm at `k = 0, 1, 2`: nonzero, and falling across
    the ladder. (It is not monotone in `k` beyond the ladder, 0.0033 at `k = 3`, because the knots
    move relative to the kink; the design test reads only the declared rungs.) A threshold term
    was rejected because its limit error does not fall across the ladder (0.0134, 0.0138 at
    `k = 1, 2` for `0.6 1(W2 > 0.3)`, part 1), and a smooth `sin` term because it is approximated
    too well (`proto/review3/flexspan.py`).
  - **Where it holds `Q_0`.** On DL-na each logit is a polynomial of degree at most 2 in
    `u = (W + 1)/2`, so it lies in the population span at every `k`; the limit is within 0.0001 of
    `Q_0` per arm and rung (`proto/rev3/flex.py`, part A). On DL-mtp `A = F_A^{-1}(u)` is not a
    cubic in `u`, so the span holds `Q_0` only approximately (limit error below `1e-5`, outcome SD
    1). In both cases the span statement is about the population transform: the fitted basis reads
    the training fold's empirical ECDF, so in finite samples it holds only up to the ECDF's
    `O_P(m^{-1/2})` error.
  - **Finite sample** (training fold 0.9 n, default representer fitted on the same rows):
    `||Q-hat - Q_0||` is 0.074, 0.068, 0.058 (kinked DL-point, treated arm; `kink.py 40`) and
    0.091, 0.079, 0.070 (NA; `flex.py 20`) at n = 1,000, 2,000, 4,000. The direct remainder
    `E[g_a (alpha-hat - alpha_0)(Q_0 - Q-hat)]` of the ATE is +0.06, -0.04, -0.03 SD (DL-point;
    MC SE 0.09, 0.03, 0.03) and -0.01, -0.05, -0.02 SD (NA; MC SE 0.06, 0.04, 0.03): no departure
    from zero, against the 0.25-SD bias gate.
  - **Why this basis and penalty.** The rev-2 declaration (penalty `1e-3` per observation,
    `k(n) = max(3, floor(n^{1/5}) + 1)`) is inconsistent: its limit is 0.05-0.11 from `Q_0` per
    arm, with plug-in ATE bias -1.3 to -5.1 SD (`flex.py` part A, as `proto/review2/flexridge.py`).
    Keeping its knot rule with the vanishing penalty gives 128-200 columns per arm against
    400-2,000 rows: `||Q-hat - Q_0||` 0.11-0.18 and an NA remainder of +0.29 SD (MC SE 0.05) at
    n = 1,000 (`flex.py 10 rev2`). The current rule keeps 32-72 columns per arm at the ladder.
  - **Outcome-limit check** (every `riesz-direct` design test). It builds `FLEX`'s population
    limit `Q-bar` per arm and rung with the **driver's own** knot rule `k(m)` and basis builder
    (imported from the study driver, not reimplemented in the design test), fitted by Newton on
    the quadrature weights at the declared penalty (`1e-3/m` per unit mass). A knot or crossing
    defect in the driver therefore shows in the check. Norm: the fit's own weight, `E[1(A = a)
    (.)^2]` on DL-point and DL-na, `E[(.)^2]` over `(A, W)` on DL-mtp (a continuous dose with no
    arms), and `E[1(A = a) C (.)^2]` on DL-mar, whose fit is
    weighted by `P(C = 1 | A, W)`. The check requires two things:
    1. a bounded rate check, per arm. On DL-point and DL-mar, (a) `||Q-bar - Q_0|| <= 0.01` at every
       rung, and (b) the error at n = 4,000 is at most 0.6 times the error at n = 1,000. The bound
       in (a) sizes the limit error; (b) asks the knot growth, not only the vanishing penalty, to
       shrink it. On DL-na and DL-mtp, where `Q_0` is in the span, `||Q-bar - Q_0|| <= 0.005`;
    2. an outcome-limit remainder: for every gated estimand and rung, the mean over draws of
       `E[(alpha-hat - alpha_0)(Q_0 - Q-bar)]` with the **fitted** default representers is at most
       0.10 SD in absolute value. The fits come from the calibration pilot at n = 4,000 and from a
       representer pilot of 1,200 draws at n = 1,000 and 2,000 (5.3), each of which stores
       `rho`, scales and knots.

    The declared learner passes with margin (`proto/rev5/ratecheck.py`). On DL-point the errors
    are 0.0058, 0.0048, 0.0026 (treated) and 0.0047, 0.0044, 0.0021 (control): at most 0.0058,
    with rung-3/rung-1 ratios 0.44 and 0.45. On DL-mar in the fit norm they are 0.0047, 0.0039,
    0.0021 and 0.0042, 0.0038, 0.0019, with ratios 0.44 and 0.45 (in the arm norm the maximum is
    0.0058, also passing). A stepwise factor would be too tight, because the control arm falls only
    from 0.0047 to 0.0044 between `k = 0` and `k = 1`. The part-2 statistic on DL-point is +0.0022,
    +0.0113 and +0.0029 SD (MC SE at most 0.0024), and its Cauchy-Schwarz cap
    `||alpha-hat - alpha_0|| ||Q-bar - Q_0||` is 0.158, 0.117 and 0.067 SD (`kink.py 40`).

    The design test carries four mutation witnesses, each a `FLEX` variant built through the same
    driver code. Each must fail, with its numbers from `ratecheck.py` on DL-point (DL-mar matches):

    | witness | what it breaks | limit errors (largest arm) | fails |
    | --- | --- | --- | --- |
    | knot rule frozen at `k = 0` | the sieve's growth | 0.0058, 0.0058, 0.0058; ratio 0.99 | 1(b) |
    | `W3` dropped from the basis (no categorical crossing) | consistency | 0.026-0.029 | 1(a) and 1(b) |
    | total penalty times 100 | the size of the penalty | at most 0.0137 | 1(a) |
    | rev-2 penalty, `1e-3` per observation | the vanishing penalty | 0.052, 0.071, 0.085, rising | 1(a), 1(b) and 2 (statistic +0.13, +0.32, +0.31 SD; review 4's 200-draw run gives +0.23 and +0.29 at the pilot rungs, `proto/review4/check200.out`) |

    Freezing at `k = 1` also fails 1(b), with a ratio of 1.00. A rule that asked only for a strict
    fall would pass both the frozen and the `W3`-dropped variants, because the vanishing penalty
    alone makes the error fall (`proto/review4/frozen.py`, `mut.py`).
  - **What the arms show.** The correctly specified arms isolate the estimator. The `FLEX` cells
    show the direct estimator in the rate regime beside an outcome fit whose limit error is known
    and small. `riesz-regimen` (5.4) states its claim, the nested composition and the node-wise
    representers of Algorithm 1, for its correctly specified arms. Its A-Qwrong positive adds the
    analytic representer half of the union model. Its D-Qwrong cells are reported, with no
    verdict, so it makes no outcome-misspecification robustness claim for the direct arm: with a
    sieve representer the remainder is a product of rates, and the pilot shows 0.34-0.44 SD of
    bias up to n = 4,000. The outcome side in the rate regime is shown by `riesz-direct`'s
    `FLEX` arm. No arm certifies
    `FLEX`, a GLM or any other learner; the user validates a learner of their own with the
    library's tools (6.4).
- Red-cell reading, declared before each run: the text of guide/studies.md "Red cells" pasted
  verbatim into each declaration, including the clause that a finite-sample red needs the upper
  end of the coverage interval at or above 0.95. No study declares the optional conservative
  reading, so every red other than a finite-sample calibration red is a defect suspect;
  `riesz-weak-overlap`'s declaration carries the same verbatim text (its coverage-floor reds fall
  under "Any other red row"). A control that passes is a defect in the study. For the owner, each declaration states that a direct
  calibration row's control-variate interval (about [0.958, 0.982] at a ratio of 0.97) cannot
  contain 1. A direct calibration red is therefore a defect suspect by rule, and the diagnosis
  that closes it is named in advance: the paired analytic twin on fresh draws (`proto/rev7/diag.py`)
  and the representer's shrinkage (`shrink.py`).
- Family placement: a new caption "Riesz TMLE" in `method-evidence/index.md`, by rule 4 (estimator
  family), with the rule's list extended in `method-benchmarking.md` (L688+).
- **Per-fit costs** (single thread). Direct, per member and stage, budgeted at the rev-2 upper
  bounds (`cost5.py`: the appendix tuning with up to 10 reweighting passes, `4 x 5` inner fits plus
  the final fit, 10 outer folds, coordinate descent): two categorical cells (`p` 33-51) 1.1 s at
  n = 500, 2.1 s at 1,000, 3.4 s at 2,000, 4.4 s at 4,000; four cells (`p` 65-101) 2.0, 3.0, 3.9
  and 8.5 s. The default tuning with the six-value grid measures below them at every size
  (`proto/rev3/cost6.py`: 0.48, 0.34, 0.39, 0.79 s with two cells; 2.15, 1.98, 0.78, 1.69 s with
  four), and `tuning="appendix"` keeps the four-value grid, so the bounds hold for both. Smaller
  dictionaries (main terms, rev-1 additive, regimen nodes with `p <= 9`) are budgeted at the
  two-cell dense cost of the same `n`. `FLEX` as declared 0.03, 0.07 and 0.22 s per fit at
  n = 1,000, 2,000, 4,000 (both arms, 10 folds; `flexcost.py`), budgeted at 1 s. Analytic point
  0.2 s (measured in rev 1, n = 2,000-4,000, GLMs, 10 folds); longitudinal analytic 1.5 s. Budgets
  are 1.25 times the estimate; the smoke run re-measures every rate.

### 5.2 `riesz-point`: point means and ATE under both union-model halves (gated)

- **Law NA** (non-additive). `W1, W2 ~ U(-1,1)`, `W3 ~ Bern(0.5)`, `s = 2 W3 - 1`;
  `g(W) = expit(0.2 + 0.5 W1 - 0.4 W2 + 1.6 W1 W2 s)` (g in `[0.091, 0.937]`);
  `Y ~ Bern(expit(-0.3 + 0.7 A + 0.5 W1 + 0.4 W2 + 1.4 W1 W2 s - 0.8 A W1 W2 s))`.
  ATE 0.1640, efficient variance 1.052 (`dense.py`). Correct GLMs: `g` on `(1, W1, W2, W1 W2 s)`,
  `Q` on `(1, A, W1, W2, W1 W2 s, A W1 W2 s)`. Main terms: `g` on `(1, W1, W2, W3)`, `Q` on
  `(1, A, W1, W2, W3)`. The treated-arm `1/g` is non-additive: the rev-1 additive dictionary
  misses it by 0.264 (relative) at every knot count and the default cosine tensor by 0.051 at
  `J = 4` (`cosine.py`).
- **Estimands:** `ey1, ey0, ate, rr, or`.
- **Ladder:** n = 500, 1,000, 2,000, 4,000 (scenarios `na_n<size>`); the smallest rung has about
  225 treated rows in each training fold and a 33-column dictionary per arm.
- **Arms and gates** (each a cell; the arms of a row share draws, and D-both and D-Qwrong share
  one direct representer per draw, because the representer reads no `Q`):

  | cell | Q | representer | gate | failure it targets |
  | --- | --- | --- | --- | --- |
  | A-both | correct GLM | analytic, correct GLM `g` | calibration at n = 2,000 (`ate`, `rr`); bias at n >= 1,000 | wrong targeting or curve |
  | A-Qwrong | main terms | analytic, correct `g` | bias (n >= 1,000); coverage floor | union half 1 |
  | A-gwrong | correct | analytic, main-terms `g` | bias (n >= 1,000) | union half 2 |
  | D-both | correct GLM | direct, default | calibration at n = 2,000 (`ate`, `rr`); bias at n >= 1,000 | direct representer or moment map |
  | D-Qwrong | main terms | direct, default | **bias below the non-spanning control** (paired, same draws as C-additive): at n = 1,000, 2,000 and 4,000, for `ey1`, `ey0` and `ate`, the 99% upper bound of `|raw bias|` below `tau_e = 0.5 min(LB_e, L_e)`, where `LB_e` is C-additive's 99% lower bound of `|raw bias|` on estimand `e` at that rung and `L_e` its exact limit raw bias (0.0106 `ey1`, 0.0285 `ey0`, 0.0391 `ate`); coverage reported only | union half 1 with a direct representer; the detecting arm for a non-dense dictionary |
  | D-alphawrong | correct | direct, fixed main-terms dictionary (status withholds the interval) | bias only (n >= 1,000) | union half 2, direct (CNS (2.6)) |
  | C-additive | main terms | direct, the rev-1 additive dictionary declared as a fixed `Sieve` | **detection check**: its 99% lower bound of `|raw bias|` must exceed `L_e / 2` on every estimand and rung; it then fails D-Qwrong's gate, since its upper bound exceeds `LB_e >= 2 tau_e` | a dictionary that does not span (the B1 mutation) |
  | C-bothwrong-A | main terms | analytic, main-terms `g` | must **fail** bias at n = 4,000 on `ey1`, `ey0` and `ate` | an inert bias gate |
  | C-bothwrong-D | main terms | direct, fixed main-terms dictionary | must **fail** bias at n = 4,000 on `ey1`, `ey0` and `ate` | an inert bias gate, direct |
  | C-invalid | correct | analytic | plug-in-only SE (variance of `P*(1) - P*(0)`) must **fail** calibration on the same control-variate leg as the positives (5.1) | an inert calibration gate |

- **Why D-Qwrong is gated against the control, not on a 0.25-SD bias.** With `Q` inconsistent
  the remainder is `E[(alpha_n - alpha_0)(Q-bar - Q_0)]`, of the order of the representer's error,
  which a nonparametric fit cannot make `o(n^{-1/2})` (2.7, support condition 2). It tends to 0
  only as fast as that error, and at the ladder it is flat in SD units. With the default learner
  (CV over the six-value grid) on NA, `proto/rev3/napoint.py NA 200` gives these first-order
  remainders, one training fold of 0.9 n per draw, with the 99% bounds at R = 3,200 from the
  efficient SD:

  | n | `ey1` D-Qwrong (UB) / `tau` | `ey0` D-Qwrong (UB) / `tau` | `ate` D-Qwrong (UB) / `tau` | C-additive `ate` (LB) |
  | --- | --- | --- | --- | --- |
  | 1,000 | +0.00239 (0.00338) / 0.00472 | -0.00621 (0.00732) / 0.01341 | +0.00860 (0.01007) / 0.01844 | +0.03836 (0.03689) |
  | 2,000 | +0.00147 (0.00217) / 0.00485 | -0.00347 (0.00426) / 0.01357 | +0.00494 (0.00598) / 0.01865 | +0.03834 (0.03730) |
  | 4,000 | +0.00099 (0.00149) / 0.00497 | -0.00251 (0.00307) / 0.01370 | +0.00350 (0.00424) / 0.01882 | +0.03838 (0.03764) |

  The D-Qwrong ATE remainder falls in raw units but is 0.27, 0.22 and 0.22 SD, so a 0.25-SD bias
  gate would fail by design at n = 1,000 and pass narrowly above. C-additive stays within 2% of its
  exact limit at every rung (`ey1` 0.0104, `ey0` -0.0279), as the review found at fixed `c1`
  (`proto/review2/qwarm_add.py`). The largest ratio of D-Qwrong's upper bound to `tau` is 0.72
  (`ey1`, n = 1,000); every other cell is at most 0.55. The rev-2 threshold, a quarter of `L_e`,
  failed by design on `ey1` at fixed `c1 = 1/2` and on every estimand at fixed `c1 = 1`
  (`proto/review2/qwarm.py`).
- **Pilot reading and R.** The first 1,200-draw pilot (ten folds, CV `c1`) read D-Qwrong's `ey1`
  remainder at n = 1,000 as +0.0037 against the one-fold, 200-draw prototype's +0.0024, so the
  gate's predictive pass probability was 0.81 at R = 3,200, with every other cell at most 0.56 of
  `tau`. The cell stays gated: it asks the same question at the smallest treated sample. The
  n = 1,000 pilot was extended by 1,200 draws on the same stream; the new draws read +0.0020,
  about one SE from the first block. From the 2,400 draws the binding cell's upper bound is 0.75
  of `tau`, the joint paired gate passes with probability 0.968 at R = 2,000 and **0.995 at
  R = 3,200**, and the calibration family 0.966 and 0.999. The design test sizes R at 2,000;
  R is held at the 3,200 floor (5.1). Lowering R from the earlier sizing makes no positive easier
  to pass, and the controls keep power about 1. The detection check passes with probability 1.0.
- **If a re-size ever finds no R within budget** (pre-declared). If a later pilot leaves no R up
  to the ceiling the budget and contingency allow reaching 0.95 for the paired gate, the
  declaration waits for a diagnosis of the n = 1,000 `ey1` remainder, rate or defect, using:
  - D-Qwrong's `ey1` remainder at n = 500, 1,000 and 2,000 on fresh paired draws, against the
    rate the representer error predicts;
  - the exact first-order remainder `E[(alpha-hat - alpha_0)(Q-bar - Q_0)]` from the stored
    folds;
  - the `c1` selections.

  A defect is fixed first. If the remainder is the expected rate, the finding and the R it would
  need go to the coordinator and the owner before any run. The cell is not dropped or relabelled,
  `tau` does not move, and R does not rise past the ceiling without a budget decision.
- **A-Qwrong coverage-floor pilot.** A-Qwrong's 15 coverage-floor cells (five estimands at
  n = 1,000, 2,000 and 4,000) are fitted on the pilot draws, 1,200 per rung, as the 5.1 rule asks;
  every cell passes with probability at least 0.9996 (lowest `ey1` at n = 2,000, pilot 0.941).
- **Can the gate pass or fail for the wrong reason?** `tau_e` takes the smaller of the control's
  realized lower bound and its exact limit, so an inflated control realization cannot loosen it.
  A harness that returned no bias for either cell fails C-additive's detection check. A D-Qwrong
  fit with a correct `Q` by mistake is excluded by the design test, which asserts that the declared
  `Q` is the main-terms GLM whose exact limit misses `Q_0` (the same `Q` as A-Qwrong). The gate
  depends on the CV-selected `c1`: at a fixed `c1 = 1` the remainder roughly triples (`qwarm.py`),
  so the pilot records the selection counts (5.1) and the design test computes the pass
  probability from the pilot's realized selections, not from a fixed `c1`.
- **Calibration family** K = 4 rows (A-both and D-both, `ate` and `rr`), read with the
  control-variate ratio (5.1). Pilot control-variate ratios: A-both 1.004 (`ate`) and 1.005
  (`rr`), bootstrap SD 0.0025; D-both 0.985 and 0.986, SD 0.005; empirical 1.033, 1.043, 1.014,
  1.023. The family passes with probability 0.999 at R = 3,200. Reported beside them: the
  empirical ratio, and the paired ratio of D-both's mean SE to A-both's per rung (0.976 at
  n = 2,000 on the pilot, bootstrap SD 0.0005), which shows the direct representer's shrinkage
  (5.1) and is expected to rise toward 1 along the ladder.
- **What the study will claim.** The analytic arms' intervals are calibrated (A-both is the
  `TMLE` default by T-PAR-P). The direct interval is calibrated inside the declared band, with an
  SE about 1.5% below the estimator's SD at n = 2,000 on NA; the record states the shortfall and
  its source. The union-half-2 cells (A-gwrong, D-alphawrong) pass on the correct parametric `Q`
  alone (their bias equals A-both's to four decimals), so they show only that a wrong
  representer does not damage a correct `Q`, not that the representer or targeting is right; the
  record says so. D-both and D-Qwrong refit the same representer on each draw (a CPU cost only:
  the representer reads no `Q`).
- **Designed chance.** With the estimator correct, every gate passes with probability about 0.99
  (paired gate 0.995, calibration 0.999, coverage floors and bias cells about 1).
- **Control power.** Limit standardized bias at n = 4,000, computed exactly (`nawrong.py`,
  `dense.py`): C-bothwrong-A `ate` 2.37, `ey1` 0.94, `ey0` 2.31; C-bothwrong-D `ate` 2.33, `ey1`
  0.92, `ey0` 2.26; each at least 0.6 SD on every gated estimand, so the 99% CI lower bound is
  above 0.55 > 0.25: power about 1. The design test asserts at least 0.6 SD on each and fails
  otherwise (the law is tuned before the declaration, never after). C-invalid's plug-in-only SE
  ratio is 0.059: power about 1. D-Qwrong's pass probability and C-additive's detection
  probability are computed from 1,200-draw pilots of both cells at the three rungs, on the same
  pilot draws, as the paired gate requires; the design test requires each to be at least 0.95.
- **Comparator:** RieszCML 892c9b0 on A-both at n = 2,000, same realized rows, supplied
  out-of-fold predictions and folds, `fluctuation_method="covariate"`, logistic, bounds matched;
  kind "matching implementation" for point estimates; SE excluded (D5). The record declares no
  comparator: RieszCML joins in its own later change, which adds the reference with its
  Dockerfile and runner and regenerates `riesz-point` (about 11 CPU-h; 5.6, 5.7).
- **Budget** per replicate: D-both/D-Qwrong representer 2 members x 11.0 s over the four rungs =
  22.0 s; D-alphawrong 22.0 s; analytic arms 2.4 s; C-additive (n = 1,000-4,000) 19.8 s;
  C-bothwrong-D (n = 4,000) 8.8 s; C-bothwrong-A and C-invalid 0.4 s; total about 75 s as upper
  bounds. The smoke run measured about 19 s per replicate for every cell, so at **R = 3,200** the
  run is about **17 CPU-h**, **budget 21**. R phase: about 1 CPU-h, local.

### 5.3 `riesz-direct`: direct consistency and coverage beside a sieve outcome fit (gated)

- **Laws.**
  - DL-point: `W1, W2 ~ U(-1,1)`, `W3 ~ Bern(0.5)`;
    `g = expit(0.3 + 0.9 W1 - 0.7 W2 + 0.8 W1 W2 + 0.3 W3 + 0.6 sin(pi W1))`;
    `Y ~ Bern(expit(-0.4 + 0.8 A + 0.7 W1 + 0.9 W2^2 - 0.7 A W2 + 0.4 W3 + 0.6 W1 W2
    + 1.6 max(0, W1 - 0.2)))`. The kink is outside `FLEX`'s span (5.1). ATE 0.1533, efficient
    variance 1.099 (`proto/rev4/kink.py`). Truths integrate `W1` on `[-1, 0.2]` and `[0.2, 1]`
    separately, so Gauss-Legendre stays exact to its order across the kink. The representer
    depends only on `g`, so the dense projection error is 0.055 / 0.036 at `J = 4` / 5
    (`cosine.py`), the rev-1 additive floor is 0.142 (`dense.py`), and the `napoint.py DL`
    errors of 2.4 are unchanged.
  - DL-mar: DL-point plus `C ~ Bern(expit(1.2 - 0.6 A + 0.5 W2))`, outcome observed when `C = 1`.
  - DL-mtp (bounded density ratio): `W1 ~ U(-1,1)`, `W3 ~ Bern(0.5)`; `A | W` on `[0, 1]` with
    density `g(a | w) = 1 + theta(w)(a - 1/2)`, `theta(w) = 1.2 tanh(0.9 W1 + 0.6 W3 - 0.3)`, so
    `g` lies in `[0.4, 1.6]` (sampled by its closed-form inverse CDF); declared
    `Support(0.0, 1.0)`; `Y = 1 + A + W1 - 0.5 W1^2 + 0.6 A W1 + 0.4 W3 + N(0,1)`, identity
    fluctuation. Two policy members in one fit: **P-smooth**, the smooth bijection of `[0,1]`
    `d(a) = a + 0.5 a (1 - a)` declared as a `ModifiedPolicy` of one `Piece` with its inverse
    `a(b) = 1.5 - sqrt(2.25 - 2b)` and derivative `1/sqrt(2.25 - 2b)`, whose ratio
    `g(a(b)|w) a'(b) / g(b|w)` is smooth with exact supremum 2.00 and projection error 0.063 /
    0.049 at `J = 4` / 5; and **P-cap**, `Shift(0.2, cap=1.0)`, whose ratio is bounded (supremum
    2.40) but jumps at `a = 0.2` and `a = 0.8`, so its projection error stays near 0.17 at
    `J = 4, 5` and falls only to 0.13 at `J = 8` (`mtp.py`, `cosine2.py`). Every shifted dose stays in
    `[0, 1]`, inside the ECDF's support. The design test computes both suprema and both projection
    errors exactly. The rev-1 Gaussian law, whose ratio `exp(0.5 (A - mu(W)) - 0.125)` is
    unbounded, is dropped: it is outside Remark 2 (i) and CNS Assumption 9.
  - DL-na: law NA of 5.2 with `FLEX`.
- Outcome learner `FLEX` throughout (R1's adaptive arm, 5.1).
- **Estimands:** DL-point `ate`; DL-mar `ate`; DL-mtp P-smooth and P-cap policy means; DL-na
  `ate`.
- **Ladder:** n = 1,000, 2,000, 4,000.
- **Cells:**

  | law | cell | representer | gate |
  | --- | --- | --- | --- |
  | DL-point, DL-mar, DL-na | D-sieve | default | calibration at n = 4,000 (`ate`); bias at every rung; root-n slopes of the spread and of the reported SE over the ladder, each 99% interval inside [-0.625, -0.375] (existing harness statistic; 6 rate rows); representer error and its slope reported |
  | DL-na | D-sieve | default | **representer level**: at n = 4,000, for each arm representer, the 99% upper bound of the mean per-draw relative error below 0.20 |
  | DL-mtp P-smooth | D-sieve | default | calibration at n = 4,000; bias at every rung; representer error and its slope reported |
  | DL-mtp P-cap | D-sieve | default | `reporting`: "outside the approximation-rate condition: the ratio jumps at the cap, and its series approximation error falls slowly (0.17 at `J = 4, 5`)" |
  | DL-na | R-additive (same draws) | rev-1 additive dictionary as a fixed `Sieve` | must **fail** the representer level, with certainty (below); also reports bias, SE ratio and coverage of the would-be interval against its expected reading: limit ATE bias 0.0015-0.0017 SD and SE ratio 1.053 at every rung (`proto/rev3/flexvar3.py`) |
  | DL-point | C-fixed (same draws, `reporting`) | fixed main-terms dictionary | expected reading, computed by the design test with the `flexvar3.py` method and the declared `FLEX` at its limit on the kinked law: limit ATE bias -0.0008, +0.0031 and +0.0018 SD and SE ratio 1.030, 1.033, 1.033 at the three rungs (`kink.py`, part 3), the ratio of the omitted term `c'(beta_n - beta)`. The driver reads the stored curve for the would-be interval (study-only access) |
  | DL-point | D-appendix (same draws, `reporting`) | default dictionary, `tuning="appendix"` | the experimental A.1.1 tuning beside the default: bias, SE ratio, coverage and the representer error, read against D-sieve; no gate, because no theorem read covers it (D22) |
  | DL-point | C-invalid | default | plug-in-only SE must **fail** calibration |

- **Representer error** (the statistic of the level gate and of the reported slope). Per draw and
  arm (per policy member on DL-mtp), the relative error
  `||alpha-hat - alpha_0|| / ||alpha_0||` in the norm `E[cell(X) f(X)^2]` of the stage's moment
  rows, computed exactly by quadrature from each outer fold's stored `rho`, scales and ECDF knots
  (study-only access) and averaged over the draw's 10 folds. The level gate reads the mean over
  draws and its 99% upper bound `mean + 2.576 sd / sqrt(R)`. The reported slope is the
  least-squares slope of the log of that mean against `log n` over the three rungs, per arm.
- **Why a level gate on DL-na, and not a slope gate.** Any fit in a span is at least as far from
  `alpha_0` as the projection onto that span, in the same norm, so a non-spanning dictionary's
  error is bounded below by its floor at every `n`. On DL-na the rev-1 additive dictionary's floors
  are 0.263 (treated) and 0.309 (control) (`dense.py`; the per-draw floors of the fold's own span
  are 0.263 and 0.309 in every one of 200 draws per rung, `proto/rev3/napoint.py NA 200`), while
  the default learner's mean error at n = 4,000 is 0.127 (per-draw SD 0.020) and 0.160 (SD 0.074).
  The threshold 0.20 sits between: at R = 3,200 the D-sieve upper bounds are about 0.128 and 0.163.
  The design test asserts, for every R-additive draw and arm, that its error is at least that
  draw's exact floor (in the prototype the smallest excess was +0.0035), and that every floor is
  above 0.25, so R-additive fails the gate on every draw and needs no pilot. A slope gate cannot do
  this at the ladder: Lasso estimation error falls for any dictionary, and the additive dictionary's
  error falls with slope -0.21 (treated) and -0.35 (control) on DL-point, against -0.35 and -0.35
  for D-sieve (`napoint.py DL 200`; at fixed `c1` the review found the same, `proto/review2/rate.py`).
  On NA the slopes are -0.29 and -0.26 for D-sieve and -0.04 and -0.04 for the additive dictionary.
  The slope is therefore reported for every D-sieve row and for R-additive, and T-RATE pins
  decreasing error on a smooth law in the fast suite.
- **Can the level gate pass or fail for the wrong reason?** It is computed from the stored fit, not
  from the estimate, so an outcome-side defect cannot move it. A dictionary whose floor on NA is
  below 0.20 would pass it: the gate detects gross non-density at this law, and the projection
  check of 5.1 (below 0.10 at every rung) and D-Qwrong's paired gate (5.2) cover the rest. Its
  pass probability for D-sieve is computed from the DL-na calibration pilot at n = 4,000, which
  stores the same errors; the design test requires at least 0.95 for each arm.
- **Representer pilot.** 1,200 draws at n = 1,000 and 2,000 per gated law, on the stream
  `riesz-direct-rpilot`, fit the whole D-sieve (the representer reads no outcome, so it is the
  same representer; `FLEX` and the targeting add tenths of a second). With the n = 4,000
  calibration pilot they give the outcome-limit check of 5.1 its fitted representers, and they
  size the 12 bias cells and 6 rate rows; at 1,200 draws every bias cell is about 1.0 and the
  DL-mar spread slope binds.
- **Calibration family** K = 4 rows (DL-point, DL-mar, DL-mtp P-smooth, DL-na), read with the
  control-variate ratio (5.1; DL-mtp's `phi_0` uses the exact ratio and `Q` of 5.3's law, and
  DL-mar's carries `P(C = 1 | A, W)`). Pilot at n = 4,000: control-variate ratios 0.971
  (DL-point), 0.966 (DL-mar), 0.983 (DL-mtp P-smooth) and 0.972 (DL-na), bootstrap SD 0.002-0.010;
  empirical 0.952, 0.970, 0.977 and 0.951; coverage 0.932, 0.949, 0.938 and 0.939, each within its
  exact 99% interval of the normal-theory value at its ratio (about 0.94). Reported beside each
  row: the empirical ratio, and the control-variate ratio at n = 1,000 and 2,000 from the
  representer pilot. Those smaller-rung readings are reporting cells, not gates, and are narrated
  as the n trend even when below the band (DL-point reads 0.916 at n = 1,000; 5.1).
- **R = 4,800.** The study's designed chance is the joint ladder reading (12 bias cells and 6 rate
  rows, simulated together from the 1,200-draw representer pilots and the calibration pilot)
  times the calibration family, averaged over 8 bootstrap seeds: bias and rate 0.971 times
  calibration 0.984, **0.955 at R = 4,800**, the first step of 400 that reaches 0.95 (4,400 gives
  0.945, short by more than two seed SEs; 5,200 gives 0.963). The DL-mar spread slope binds. The reported-SE slope rows pass with probability about 1.
- **The most likely single red: DL-point's coverage leg at n = 4,000.** The leg's predictive
  centre is the normal-theory coverage (5.1), about 0.943. The pilot read 0.932, and 1,200 fresh
  draws on the same calibration stream read 0.941 (99% interval 0.921-0.957). Those draws are a
  check only and size nothing. Had the leg been sized on the pilot's own coverage, the
  calibration family would read 0.413 (the first 1,200 DL-point draws) or 0.603 (pooled with the
  fresh draws). The declaration states this risk. A coverage red there
  is diagnosed under "Red cells" with the named twin and shrinkage checks before any rerun.
- **What the study will claim.** With the `FLEX` outcome at n = 4,000 the direct interval covers
  about 0.94 and its SE is about 3% below the estimator's SD: inside the declared calibration
  band, with the two second-order sources of 5.1 named in the record:
  - the outcome sieve's own noise. It widens the spread of any estimator that uses the fit, but on
    NA the analytic SE tracks it (control-variate ratio 1.005 with `FLEX`) and the direct SE does
    not (0.988), so the shortfall is specific to the direct arm;
  - the representer's shrinkage.

  The study does not claim exact calibration of the direct SE at these sizes.
- **Comparator:** none exists for a direct minimum-distance representer in a TMLE; the record
  states the absence and the instruments that replace it (4.3).
- **Budget** per replicate (one regression phase per law and draw, shared by the representers on
  it): DL-point D-sieve 19.8 s, C-fixed 19.8 s, D-appendix 19.8 s, `FLEX` 3 s; DL-mar 22.8 s;
  DL-mtp (two members) 22.8 s; DL-na D-sieve and R-additive 42.6 s; C-invalid (n = 4,000) 9.8 s;
  total about 160 s, so **142 CPU-h** at R = 3,200, **budget 178**, plus 17.8 CPU-h per further
  400 draws, as upper bounds. The smoke run measured about 41 s per replicate, so at
  **R = 4,800** the run is about **55 CPU-h**, **budget 69** (5.7).

### 5.4 `riesz-regimen`: static and dynamic regimen means (gated)

- **Law RL** (two nodes, censoring): `W ~ U(-1,1)`; `A1 | W ~ Bern(expit(0.2 + 0.8 W))`;
  `L1 | A1, W ~ Bern(expit(-0.3 + 2.5 A1 + 1.5 W))`; `C2 | ... ~ Bern(expit(-2.2 + 0.4 L1 - 0.3 A1))`;
  `A2 | ... ~ Bern(expit(-0.2 + 0.9 L1 + 0.5 A1 - 0.4 W))`;
  `Y ~ Bern(expit(-1.5 + 0.6 A1 + 0.8 A2 + 4 L1 + 2 W - 0.4 A2 L1))`. Truth by enumeration
  over `(A1, L1, C2, A2)` and quadrature over `W`:

  | estimand | truth | efficient variance |
  | --- | --- | --- |
  | `s11` | 0.87508 | 0.29607 |
  | `s00` | 0.50370 | 0.80910 |
  | `d` | 0.62664 | 0.42662 |
  | contrast | 0.37139 | 1.05000 |

  The `L1` and `Y` rows are tuned so that node 1 shows. Node 1's curve term
  `alpha_1 (Q_2^d - Q_1^d)` holds 25-29% of each estimand's efficient variance, so the SE ratio
  with it dropped is 0.840-0.864. The design test's witness requires at most 0.90 on every
  calibration estimand. The largest weight is 10.2. Per n = 1,000 training fold:
  - `s00` has 163 uncensored followers through node 2, 47 of them with `L1 = 1`;
  - `d` has 305;
  - `s11` has 325, 31 of them with `Y = 0`.
- **Node histories and dictionaries.** The engine's history at node `t` is the covariate history
  `[W, L_1, ..., L_t]`, without past treatments (`cleverly.riesz.longitudinal._stage_history`).
  - Node 1 reads `W`, so `p = 1 + J`.
  - Node 2 reads `(W, L1)` on node 1's followers. Its default dictionary crosses the cosine basis
    of `W` (`J = 4`) with the two levels of `L1`, so `p = 9`.

  Nothing is lost by leaving out `A1`. On a static regimen's followers `A1` is constant, and on
  `d`'s followers it equals `1(W > 0)`, a function of `W`. The design test computes the exact
  projection error at each node and rung and requires it below 0.10. The worst is 0.037, at node 1
  of `d`. Without the `L1` crossing, node 2 misses `s00` and `d` by more than 0.10.
- **Nuisance fits.** The node-2 outcome GLM on `(1, W, L1, 1(W > 0))` and the mechanism GLMs are
  exact. Node 1 has no exact GLM: `Q_1^d(W)` is a mixture of two logistic curves. Its
  pseudo-outcome learner is therefore a fixed sieve, a quasi-binomial logistic fit on a sextic in
  `W` on each side of `W = 0`, with population error under 1e-6. The witness is a single sextic,
  which misses `d` by over 0.05. In this study, "correctly specified" means correct node-2 and
  mechanism GLMs with that node-1 sieve. The record's `limits` name these fits, as information.
- **Regimens:** static `s11 = (1,1)` and `s00 = (0,0)`; dynamic `d = (1(W > 0), L1)`. The
  estimands are the three means and the contrast `s11 - s00`.
- **Ladder:** n = 1,000, 2,000, 4,000.
- **Arms.** The arms of one draw share the fit seed, and so the outer folds.

  | arm | node-2 outcome | representer | cells |
  | --- | --- | --- | --- |
  | A-both | correct GLM | analytic, correct mechanisms | calibration (n = 2,000); bias at every rung |
  | D-both | correct GLM | direct, default dictionary | calibration (n = 2,000); bias at every rung |
  | A-Qwrong | GLM without `L1` | analytic, correct mechanisms | bias positive at every rung |
  | D-Qwrong | GLM without `L1` | direct, default dictionary | reported at every rung: bias, coverage and SE ratio, no verdict |
  | C-bothwrong | GLM without `L1` | analytic, intercept-only mechanisms | control: must fail bias at n = 4,000 on `s00`, `d` and the contrast |
  | C-invalid | correct GLM | A-both with the plug-in-only SE | control: must fail calibration |

- **Cells.**
  - 7 `interval_calibration` cells. Six are A-both and D-both on `s11`, `d` and the contrast at
    n = 2,000 (K = 6), read with the control-variate ratio of 5.1; `phi_0` of law RL comes from
    enumeration over `(A1, L1, C2, A2)` and quadrature in `W`. The seventh is C-invalid on the
    same leg. Its plug-in-only ratio is 0.145 at the law and 0.152 in the pilot.
  - 39 `regimen_bias` cells: 36 positives (A-both, D-both and A-Qwrong, times four estimands,
    times three rungs) and C-bothwrong's three control rows.
  - 7 `oracle_condition` cells.
  - Reported, with no verdict: D-Qwrong's cells, and D-both's mean SE over A-both's per rung and
    estimand.
- **Mutation witnesses** from the pilot:
  - Dropping node 1's term from the fitted curve reads control-variate ratios of 0.82-0.85. Every
    one of those intervals lies wholly below 0.93 at R.
  - On A-Qwrong at n = 4,000, two mutations move `s00`, `d` and the contrast by -4.2, +2.3 and
    +4.4 SD, and both fail the bias gate. The mutations are a skipped node-1 fluctuation, and node
    1 targeted toward node 2's untargeted fit.
  - C-bothwrong's pilot standardized bias is -4.15, -2.08 and +4.36 SD, so its power is 1.
- **D-Qwrong is a reporting cell.** The study makes no outcome-misspecification robustness claim
  for the direct arm. With a sieve representer the remainder is a product of rates. On D-Qwrong
  that product is an order-1 outcome error times the learned representer's shrinkage. The pilot
  shows the standardized bias does not vanish: 0.44, 0.42 and 0.34 SD on the contrast across the
  ladder, and -0.38 to -0.32 SD on `s00`.
  - On the contrast and the static means the bias is finite-sample: the raw bias falls, and the
    population limit is under 0.04 SD.
  - On `d` it does not fall. The node-2 dictionary stays at `J = 4` at every rung, and its cosine
    span misses the jump of `d`'s representer at `W = 0`. That leaves a population limit of
    -0.0014, which is -0.13 SD at n = 4,000.
  - The pilot reads `d` at -0.0016, -0.0023 and -0.0021 raw, which is -0.08 to -0.20 SD. A bias gate would fail it
  with certainty. Gating it would need a paired separation from a both-wrong control on the same
  draws, as `riesz-point` does (5.2), and that is not part of this study.
- **What the study will claim.** On A-both and D-both: the nested composition and the node-wise
  representers of Algorithm 1, through calibration at n = 2,000 and bias at every rung. On
  A-Qwrong: the analytic representer half of the union model, which stays unbiased when the
  node-2 outcome omits `L1`. It claims nothing about the direct arm under outcome
  misspecification, which matches 6.4's condition that both nuisances be consistent.
- **Pilot and sizing.** The pilot is committed (cleverly-tmle 5ed1cb3c, re-piloted on the retuned
  law) and cost about 3.4 CPU-h. It ran 1,200 draws per rung with every arm, plus 2,000 fresh
  draws at n = 2,000 for A-both and D-both.
  - Control-variate ratios at n = 2,000 (`s11`, `d`, contrast): A-both 1.004, 1.002 and 1.001;
    D-both 0.969, 0.964 and 0.975.
  - Every positive's pilot bias is within 0.06 SD.
  - One direct solve met no stopping rule: draw 685 at n = 1,000, `s11` node 2, with `c1` at the
    grid edge. An unsolved direct fit is kept, not withheld. It carries its estimate and an
    inflated SE: 0.0317, against A-both's 0.0161. The driver records `solved` in every row and
    reports the count per cell. This happens on about 1 in 1,200 draws at n = 1,000 and on none
    at the calibration rung.
  - About 7% of n = 1,000 draws have at most one `Y = 0` among `s00`'s `L1 = 1` followers. In
    those draws some training fold has none, so only the GLM's 1e-8 ridge holds the `L1`
    coefficient. Every positive's pilot bias at n = 1,000 is at most 0.046 SD, so this does no
    harm.

  The seed-averaged pass probability at **R = 3,200 is 0.963**, the product of four factors:
  - the 36 bias positives jointly: 1.0;
  - the calibration family: 0.964, where D-both `d` binds at 0.978;
  - control power: 1.0;
  - the oracle condition: 0.999.

  At 2,800 it reads 0.929, so R = 3,200 is both the floor and the smallest step of 400 that
  reaches 0.95. The empirical leg reads 0.038, 0.224 and 0.385 at 3,200, 12,000 and 40,000.
- **Oracle condition.** At 6.4M pooled rows, `phi_0`'s kurtosis is 14.9 (`s11`), 9.2 (contrast)
  and 5.7 (`d`). The 0.005 tolerance is therefore 3.4, 4.4 and 5.9 SEs. The condition's false
  fail over the seven rows is about 1e-3, and the 0.963 includes it.
- **The most likely single red is D-both on `d`.** Its ratio of 0.964 puts its normal-theory
  coverage at 0.941, near the pass edge of 0.9325 at R. Read from the pilot's own coverage:
  - on the 1,200 sizing draws the family reads 0.48 (D-both `d` 0.936, `s11` 0.941);
  - on the 2,000 fresh draws it reads 0.82 (D-both `s11` 0.947, `d` 0.940, contrast 0.951;
    A-both 0.948-0.960), which confirms D-both `s11`'s coverage.

  The declaration's owner note (5.1) covers the D-both rows:
  - At R the D-both intervals are 0.969 ± 0.007, 0.964 ± 0.005 and 0.975 ± 0.007, so none can
    contain 1, and any D-both red is a defect suspect.
  - The diagnosis is the paired A-both twin on the same draws and a shrinkage reading of the node
    representers.
  - The pilot shows the second-order trend: D-both `d`'s ratio is 0.960, 0.964 and 0.971 across
    the ladder, and D-both's mean SE over A-both's on the contrast is 1.002, 0.979 and 0.987.
- **Comparator:** none in the record. RieszCML 892c9b0's two-stage composed curve on A-both's
  static `s11` mean at n = 2,000 joins in its own later change (5.6). That change adds the
  reference with its Dockerfile and runner, states its learners, bounds and paired tolerance, and
  regenerates `riesz-regimen`. The shipped LTMLE parity is exact (T-PAR-L) and is not repeated
  here.
- **Budget:** about 7.5 CPU-h at R = 3,200, which includes D-Qwrong's reported fits, so the
  **budget is about 9.4** (cleverly-tmle 67a093b2). Each further 400 draws adds about 0.94 CPU-h.

### 5.5 `riesz-weak-overlap`: weak overlap with thresholds fixed before the final run (gated)

- **Law WO:** law PL, `W1, W2 ~ U(-1,1)`, `W3 ~ Bern(0.5)`,
  `g(W) = expit(s (0.3 + 0.9 W1 - 0.7 W2 + 0.8 W1 W2 + 0.3 W3))`,
  `Y ~ Bern(expit(-0.4 + 0.8 A + 0.7 W1 + 0.9 W2^2 - 0.7 A W2 + 0.4 W3))`, with the scale
  `s in {1, 1.8, 2.6}` (moderate, weak, severe; true `g` reaches 0.109, 0.022 and 0.0042, `expit(-2.1 s)`). n = 2,000.
- **Arms:** analytic (shipped default `g` bounds), direct dense.
- **Pilot:** on the seed stream `riesz-weak-overlap-pilot`, disjoint from the declared stream,
  200 draws per rung, and 1,200 at the moderate rung. A 200-draw pilot cannot size a coverage
  floor (5.1): the first 200 moderate draws read 0.915 and 0.905, one low block on shared draws.
- **Gates:**
  - **Diagnostic response**, on the flag the library ships: `Tails.extreme`
    (`riesz/diagnostics.py`: the Kish share of `w|omega|` below 0.1, or one row's leverage above
    0.05), the flag a user reads in `nuisance_models().representer_frame()`. Each row records
    `any(stage.diagnostics.tails.extreme)`. The gate is the firing rate's exact 99% lower bound at
    least 0.80 at severe and upper bound at most 0.10 at moderate, both arms. The study's own tail
    statistics (max `|alpha|` over its median, share of `|alpha| > 20`, Kish share of `|alpha|`)
    are a reported column, `study_firing_rate`, with the thresholds fixed from the first 200 draws
    (12.08, 0.00084, 0.615). They are not gated, because their thresholds were fitted on the same
    law. Refitting the committed pilot draws, the shipped flag fires on 200 of 200 severe draws on
    both arms and on 0 of 1,200 (analytic) and 14 of 1,200 (direct) moderate draws, so both gates
    pass with probability 1.0.
  - **Coverage floor** at moderate, both arms: the 1,200-draw pilot reads 0.958 and 0.951 (1,200
    fresh draws in `proto/rev7/diag.py wo` read 0.943 and 0.939), so the floor passes with
    probability about 1 at R = 3,200.

  Weak and severe rungs report bias, coverage and SE ratio under `reporting` cells (red allowed
  and narrated only after 3,200 draws). The pilot already shows what severe will report for the
  direct arm: an SE ratio of 1.45 (mean SE 1.66 efficient SDs, median 1.05), a conservative
  interval driven by a few draws whose fitted representer has extreme values, the case the flag
  marks.
- **What the study will claim.** At moderate overlap both arms cover at least 0.90 (about 0.94-0.96;
  the direct SE about 2.5% below the estimator's SD, control-variate ratio 0.975), and the
  library's extreme-representer flag fires at severe overlap and stays quiet at moderate. Weak and
  severe overlap are described, not validated. The study's designed chance is about 1.
- **Budget:** the pilot measured 6.86 CPU-s per replicate (moderate about 1, weak 1.3, severe 4.7;
  severe direct fits are heavy-tailed, p99 27.6 s), so the run is about **6.1 CPU-h**, **budget 8**.
  Drivers shard so the severe draws spread across runners.

### 5.6 Comparator pin

RieszCML **892c9b0**. `45e8d277` is reachable in the clone and is 8 commits older. The R code
diff (`git diff 45e8d277 892c9b0 -- R/`) adds the `fluctuation_method` switch with a new
`"weighted"` default, the SVE estimator, catalog entries, and a constructor check that stage 1's
`ic_expr` names the declared outcome column, without which a composed curve could silently read a
stray `Y` column. The covariate update path is unchanged in substance. 892c9b0 is the version read
first-hand, carries the outcome-name fix a composed fixture relies on, and exposes the covariate
form explicitly; the fixture passes `fluctuation_method="covariate"` because the default changed.
The implementation PR moves `docs/references.md:2073-2082` to 892c9b0 and updates its locator text.
Docker image tag `cleverly-rieszcml:892c9b0`.

No R1 study declares RieszCML as a pending reference. `riesz-point` and `riesz-regimen` are
declared without a comparator, because the driver refuses a pending comparator without the runner
bytes. A missing comparator blocks no study (CLAUDE.md, "Theory and comparators"). RieszCML joins
in its own later change, after every merge-gating Python item. That change:
- adds the reference with its Dockerfile and runner;
- states the comparisons' learners, bounds and paired tolerance. For `riesz-regimen` this means
  the node-2 GLM and the node-1 fit; one cubic misses `s11` by under 1e-3, per the design test;
- regenerates `riesz-point` (about 11 CPU-h) and `riesz-regimen` (about 7.5 CPU-h) with the
  comparison rows (5.7).

### 5.7 Totals and placement

Runs are costed at the measured per-replicate rates (one process, every cell): `riesz-point` and
`riesz-direct` from the freeze-1 smoke run, and `riesz-weak-overlap` and `riesz-regimen` from
their pilots.

| study | R | gated rows | run (CPU-h, estimate) | budget (CPU-h) |
| --- | --- | --- | --- | --- |
| `riesz-point` | 3,200 (sized 2,000, floor 3,200) | 4 calibration; bias, coverage-floor and paired-separation cells; detection; 4 controls; `oracle_condition` | 17 (19 s per replicate) | 21 |
| `riesz-direct` | 4,800 | 4 calibration; 12 bias cells; 6 rate rows (spread and reported-SE slopes); representer level; 2 controls; `oracle_condition`; reporting cells | 55 (41 s) | 69 |
| `riesz-regimen` | 3,200 | 6 calibration; 36 bias positives; 2 controls (C-bothwrong on 3 rows, C-invalid); `oracle_condition`; D-Qwrong reporting cells | 7.5 (8.4 s) | 9.4 |
| `riesz-weak-overlap` | 3,200 | diagnostic response (shipped flag), coverage floor; `oracle_condition`; reporting | 6.1 (6.86 s) | 8 |
| contingency | | pilot extensions or R steps of 400 that a design test asks for | none | 21 (24, less about 3.3 the design-review pilots used) |
| RieszCML, its own later change | | comparator rows added to `riesz-point` and `riesz-regimen` | 4 R phases, plus about 18.5 to regenerate both studies (11 and 7.5) | 4 local, plus 23, after every merge-gating Python item |

Python still to run in this row: the four studies, about **86 CPU-h estimated, 107 budgeted**
(1.25 times each estimate), plus the 21 CPU-h contingency (**128 at most**). Every pilot is done,
including the extensions, the design-review checks and `riesz-regimen`'s re-pilot on the retuned
law. Each further 400 draws adds about 2.1 CPU-h (`riesz-point`), 4.6 (`riesz-direct`), 0.94
(`riesz-regimen`) and 0.8 (`riesz-weak-overlap`). The RieszCML change's reruns, about 18.5 CPU-h,
fall outside this row's total. R-additive shares DL-na's fits and its failure
is certain, so it needs no pilot. The control-variate ratio adds no fit: `L` is a mean over the
drawn rows.

**Designed false-red chance, for the runner brief.** With the estimator correct, the gates pass
with probability about 0.99 (`riesz-point`), 0.955 (`riesz-direct`) and about 1
(`riesz-weak-overlap`), so the chance that at least one of the three shows a designed false red
is about 5%; DL-point's coverage leg (5.3) is the most likely single one. With `riesz-regimen`
at 0.963, the chance across all four is 1 - 0.99 x 0.955 x 1 x 0.963, about 9%. In
`riesz-regimen` the most likely single red is D-both's calibration row on `d` (5.4). A red is
diagnosed under guide/studies.md "Red cells" before any rerun.

Cloud estimate: about 5 h wall on five 4-vCPU runners plus setup; drivers take `--shard` so no
runner's share exceeds 24 h. The row thread re-estimates from the measured rates and the queue
backlog in each brief (guide/studies.md "Where a study runs").

## 6. Plots and assessment

### 6.1 Added elements (sweep and matrix)

- Result class `RieszResult`; fitted method `riesz/riesz_tmle`; engine `riesz_tmle`; target
  families: none new (the catalog's estimands are registered targets); estimands: none new; support
  values: `representer` x4, `submodel` x2, `dictionary` x5, `tuning` x2, `policy_form` x2; statuses
  `riesz_fixed_dictionary_plugin`, `riesz_score_unsolved`.
- `KINDS` (`tests/unit/_capability_sweep_support.py:3199`), each with its `must_run` rows from 6.2:
  point `riesz:analytic-ate` (covariate), `riesz:analytic-ate-weighted`, `riesz:direct-ate`,
  `riesz:direct-rr`, `riesz:direct-or`, `riesz:analytic-mar`, `riesz:direct-mar`,
  `riesz:analytic-mtp`, `riesz:direct-mtp`, `riesz:direct-saturated`,
  `riesz:direct-fixed-dictionary`, `riesz:direct-appendix-tuning`, `riesz:provided-ate`, `riesz:direct-repeats`,
  `riesz:analytic-clustered-point`; longitudinal `riesz:analytic-regimen` (covariate, the
  default), `riesz:analytic-regimen-weighted`, `riesz:direct-regimen-dynamic`,
  `riesz:direct-contrast`, `riesz:analytic-regimen-repeats`, `riesz:analytic-clustered-regimen`;
  custom `riesz:custom-two-stage` (on the `SHIFT2` design). No `UNSWEPT` exemption.
- Plot matrix (`tests/unit/test_plotting_result_matrix.py`, `FAMILIES` line 419, `EXPECTED` 593):
  families `riesz_point_analytic`, `riesz_point_direct`, `riesz_point_withheld` (fixed
  dictionary), `riesz_point_repeats`, `riesz_mar_analytic`, `riesz_mar_direct`,
  `riesz_mtp_analytic`, `riesz_mtp_direct`, `riesz_regimen_analytic`, `riesz_regimen_direct`, with
  `EXPECTED` per 6.3 (the withheld family refuses the interval-reading plots the existing
  no-interval rule refuses; the repeats family draws `repeats`).

### 6.2 Refutation, validation and sensitivity (family `riesz`)

"Refit" operations run `RieszResult.refit()` on changed data with the stored configuration
(`refit_nuisances=True`). The implementer confirms each one reads only `refit()` and stored arrays;
one that reads an engine-private artifact of `TMLEResult` or `LongitudinalResult` instead is
refused with R2 and the table is amended in remediation. `Replayability`:
`summarize_existing_artifacts=True` (stored representer reproduction recorded, T-PROV),
`evaluate_stored_representer=False`, `refit_nuisances=True`, `retarget_cached_nuisances=True`
where stage predictions and representers are stored (every fit but a custom one with
non-reconstructible callables), `evaluate_new_data=False`.

| operation | analytic | direct | test |
| --- | --- | --- | --- |
| `score_equations` (`score_check`) | supported, from stored stage arrays; an unsolved stage is reported with its `failure` | supported | sweep must_run; T-D2; T-CONV |
| `nuisance_models` / `nuisance_diagnostics` | supported: regression losses, mechanism report | supported: regression losses, representer loss, balance, tails, leverage, regularization path, `c1`, `l(n)`, `r`, tuning, dictionary kind and size; no mechanism | sweep; T-NOPROP |
| `corrections` (`correction_check`) | supported (curve mean, stage scores) | supported | sweep |
| `truncation_curve` | refused IMPLEMENTATION_GAP, R2: "a bound sweep through the Riesz contract needs the representer rebuilt at each bound and its own replay test." | refused INVALID_DECLARATION: "a direct representer has no mechanism bound to vary." | T-REF |
| `planned_refits` | supported | supported | sweep |
| refute `placebo`, `random_common_cause`, `subset`, `negative_control_outcome`, `bootstrap_stability`, `future_treatment` (longitudinal) | supported by refit | supported by refit | sweep must_run |
| refute `dummy_outcome`, `simulated_outcome`, `plasmode` | refused IMPLEMENTATION_GAP, R2: "generated-outcome refutations read an outcome process from the point or longitudinal engine's artifacts, and the Riesz result's adapter is not built." | same | T-REF |
| refute `bootstrap_measurement_error` | refused, R2 (R-O1 text) | same | T-REF |
| `evalue`, `evalue_from_rr` | supported (reads estimate and interval) | supported; refused under a withholding status by the existing no-interval rule | sweep |
| `omitted_variable_bounds`, `robustness_value`, `contour_data`, `benchmark`, `sensitivity_elements`, `tipping_gamma` | supported for point arm means and linear contrasts with `nu2_estimator="doubly_robust"`, where `nu^2 = mean(2 m(W,alpha) - alpha^2)` and `m(W, alpha)` is the stored `alpha_star` combination; plug-in `nu^2` as for TMLE (F26 rule) | doubly robust only; plug-in refused INVALID_DECLARATION "the plug-in second moment reads a fitted mechanism, and a direct fit has none."; longitudinal keeps the F16 refusal | `tests/unit/test_riesz_sensitivity.py` (Riesz identity on an exact law) |
| `missingness_tilt` | refused, R2: "the tilt retargets the missingness mechanism, and the Riesz adapter for it is not built." | refused INVALID_DECLARATION (no missingness model) | T-REF |
| `marginal_sensitivity_bounds` | refused, R2 | refused INVALID_DECLARATION (no propensity) | T-REF |
| `simulated_confounding` | refused, R2 | refused, R2 | T-REF |
| `positivity_report` (also `support`, the same operation) | supported (stored mechanism) | refused API_REDIRECTION: "a direct fit has no propensity; read the representer tails in nuisance_models()." | sweep; T-NOPROP |
| `covariate_balance` | supported, representer-weighted (CNS (3.9) balancing form) | supported, same | sweep |

The operations listed only for the `effect_modification` family (`calibration`, `stability`,
`targeting_curve`, `risk_comparison`, `modifier_stability`) do not apply: `ConditionalContrast` is
refused.

### 6.3 Public plots (`cleverly.plotting`)

| plot | decision | reason |
| --- | --- | --- |
| `forest` | supported; a withheld interval draws the point only, as for the shipped withholding statuses | estimates and intervals |
| `influence` | supported | stored targeted curve |
| `repeats` | supported with repeats; refused as for TMLE otherwise | per-draw estimates kept |
| `learners` | supported for Super Learner regressions; draws no representer panel | Riesz learner has no candidate weights |
| `calibration` | analytic: regression and mechanism; direct: regression only | no propensity |
| `overlap` | analytic supported; direct refused API_REDIRECTION ("a direct fit has no propensity; plot weights() for the representer") | never reconstruct a propensity |
| `weights` | supported: `|omega_observed|` per stage, ESS | the representer is the weight |
| `balance` | supported, representer weights | 6.2 |
| `sensitivity`, `confounding` | supported where 6.2 supports the analysis | they plot those results |
| `curve` | the same outcome as `TMLEResult` / `LongitudinalResult` for the same estimand | single horizon, discrete arms |
| `targeting` | refused, as for `TMLEResult` | it plots a score's targeting curve, not a fit |
| `bootstrap` | refused, R-O1 | no bootstrap |
| `zipper` | unchanged | reads a `CoverageStudy`, not a result |
| `notes`, `style`, `PALETTE` | unchanged | helpers |

### 6.4 Support rows

Supported: the cells each study gates (unweighted, unclustered, one draw, cross-fitted, default
covariate submodel; direct with the default dictionary and tuning) for the estimands of 5.2-5.5.
Under X129 (`guide/decisions.md` 2026-11-29, Path B with B2; `guide/x129-assessment.md`, "Label
text"), no R1 support row keys, gates or certifies an outcome, propensity, censoring or
missingness learner class or its settings, and no condition text certifies one (`guide/studies.md`,
"Nuisances in estimator studies": a row's `limits` name the learners its study fitted, as
information, so the direct row adds "the studies fitted correctly specified GLMs and `FLEX`, a
cubic-spline sieve; this records what ran and validates no learner"). Each supported row's
condition text opens with the policy's label text: "supported means the estimator and this
configuration passed a registered study (`riesz-point`, `riesz-direct`, `riesz-regimen` or
`riesz-weak-overlap`); the interval assumes nuisance fits that meet the rate and product condition
of the method page, which you check for your learner with `result.diagnostics.nuisance_models()`,
the `refute` simulated-outcome and plasmode checks, and `CoverageStudy`". The support record
points to those tools. The direct Riesz learner, its dictionary, its tuning and the
`riesz_fixed_dictionary_plugin` status are the estimator's own construction and theory conditions,
not a nuisance the user supplies, so they stay tracked (X129: only fundamental parts of an
estimator, or estimators that do not accept arbitrary nuisances, are tracked). The direct support
row's condition text is 2.7's support condition, naming each CNS assumption in 2.7's table, the
approximation-rate product, and that both nuisances must be consistent (no study claims that a
direct fit survives a misspecified outcome: `riesz-regimen`'s D-Qwrong cells are reported, 5.4),
and it states the
evidenced dimension: "studied with two continuous history columns and two joint categorical levels
(point, MTP and weak-overlap laws), and one continuous column and two levels (regimen node 2), so
`p <= 51` per stage; the default dictionary has `p = 1 + L J^{d_c}` columns
and refuses (R-D4) above 4,096, which at `J = 4` means six continuous columns, or five with four
categorical levels, and at `J = 5` (3,125 to 7,775 training rows) five continuous columns with two
levels, or four with seven". A direct fit
within the 4,096 limit but beyond the evidenced dimension ships with that condition text, not as
experimental, because the theory of 2.7 does not depend on `d_c` beyond the column bound; the text
tells the reader the studies did not reach it. Analytic fits whose parity
with a shipped engine is exact (point covariate = `TMLE` default; point weighted =
`TMLE(target_weights=True)`; longitudinal weighted = `LTMLE`, including the clustered and weighted
cases of T-PAR-L) take the shipped engine's row for the same key, because the fits are identical
(T-PAR-*). That row is the shipped one as X129 re-keys it, so an in-sample analytic point fit whose
nuisances are not Donsker reads experimental with the Donsker reason (B2), exactly as the `TMLE`
fit does; R1 adds no learner key of its own. Direct in-sample fits are refused (R-D1) and
longitudinal Riesz fits require cross-fitting (R-L1), so B2 has no other R1 key to reach. Everything else that ships is experimental with its reason: provided, custom,
saturated, weighted with a direct representer, clusters and weights on direct fits, repeats on
direct fits, MTP with a missing outcome under direct, and under direct every MTP policy whose
support option `policy_form` is not `single_covering_piece`.

**The direct MTP label.** The Riesz support-key builder sets the option `policy_form` only on
`riesz_tmle` point MTP keys with `representer="direct"`. Shipped TMLE MTP keys and analytic Riesz
keys never carry it, because `SupportKey.differing_axes` (`S _support.py:441-470`) treats keys
whose options differ as not matching, so carrying it there would stop rows T21 and T22 covering
existing MTP fits and break the analytic keys' lookup of the TMLE row's label (beside the shipped MTP rows' `ratio` and `density_learner_family` options,
`S _support_rows.py:595-615`). It is computed at fit from the policy object and the data's
declared `treatment_support=` (`S data/causal_data.py:1688`; `check_continuous_policy`,
`S interventions/policy.py:2406`). Its value is `single_covering_piece` when all of the following
hold, and `other` otherwise:

- a `Support` is declared, and both of its bounds are finite numbers;
- the policy is a `ModifiedPolicy` whose `pieces` hold exactly one `Piece`, with no `randomizer`;
- that piece is not an identity piece and has no `to_atom`;
- its `lower` and `upper` are numbers with `lower <= Support.lower` and `upper >= Support.upper`.

The supported direct MTP row requires `single_covering_piece`. P-smooth satisfies it. Its condition
text adds the assumption the engine cannot check: "the declared map is smooth on the support and
maps the support onto itself (Díaz et al. 2023, Assumption 4), so the density ratio is bounded
(Remark 2 (i), CNS Assumption 9)". Smoothness of a callable is not decidable from the object.
Every other policy reads experimental under direct, with its reason:

- an uncapped `Shift` or `Scale`: "the ratio is not shown bounded (Remark 2 (i), CNS Assumption
  9): no bounded support is mapped into itself";
- a capped `Shift` or `Scale`, `Piecewise`, and a `ModifiedPolicy` with several pieces or an
  identity piece: "the ratio can jump at a cap or a breakpoint, outside the approximation-rate
  condition";
- no declared `Support`, an infinite `Support` bound, callable piece bounds, or a piece narrower
  than the `Support`: "the policy's map of the support cannot be checked, so the ratio bound is
  not established".

T-MTP-LABEL (4.5) pins each of these labels. `riesz_fixed_dictionary_plugin` and `riesz_score_unsolved` withhold.

### 6.5 Diagnostics

Default cheap validation (computed at fit, stored): stage scores and solver status, curve mean,
direct objective improvement and held-out moments, representer tails and leverage, regression loss,
fold and provenance integrity, and **clipping**: per stage, the share of targeted observed and
plug-in predictions at the solver's bounds `[1 - a, a]`, and the share of outcomes the
`OutcomeScaler` maps to a bound. Analytic fits add mechanisms and truncation share; direct fits add
representer loss, balance, tails, leverage, regularization (tuning, `c1`, `l(n)`, `r`, active set), dictionary
kind, knot count and size; composed fits add components and products. Direct fits never construct
a `Propensity`; the diagnostic code has no path from a representer to a mechanism (T-NOPROP).

As delivered (C6; impl review 5, D-C6-6): `result.diagnostics.nuisance_models()` reports the
regressions as for TMLE and an analytic fit's mechanisms, and its representer rows
(`riesz/report.py`) carry per stage the score and convergence, tails (largest value, 99th
percentile), ESS share, leverage, the three clipping shares, the components, and for a direct fit
the held-out loss against the zero and cell-only baselines, held-out balance, dictionary kind and
columns, tuning, `c1`, `r`, `l(n)`, active set and solve status. Two items wait: the truncation
share of an analytic fit (its truncation operations are refused, R2, 6.2), and a tailored support
reason, which arrives with the study rows (7.1); until then a Riesz fit reads the generic
"no registered study covers this configuration", which is true.

### 6.6 Persistence

`RieszResult` saves through `cleverly.estimators.serialize` (cloudpickle; version warning unchanged,
`S _saved_version.py`). `_validate_loaded()` runs after unpickling and raises `CleverlyError` when:
a stage lacks `alpha_star`, a row set or any declared array; `storage != "innermost_first"`; stage
names or paper indices are out of order; recomputed `omega_observed`/`omega_plugin` from stored
components differ from the stored products beyond `rtol=1e-12`; the recomputed curve mean or a
stage score differs from the stored one; or the artifact tree contains a type outside the checked
set (numpy arrays and scalars, builtins, the `cleverly.riesz` artifact classes, and the result
classes and records it embeds). This is a **post-load validity check** on the current format, not
an allowlist decoder: cloudpickle has already executed the stream when it runs, so it is not a
security boundary, and the docs say so. It is not migration code: it reads no old format and
backfills nothing. Custom callables are stored descriptively and marked non-reconstructible;
cache-only operations stay available when stored predictions suffice. A library-wide restricted
unpickler stays in the R2 list (7.2).

## 7. Docs

### 7.1 Pages

| page | change |
| --- | --- |
| `docs/technical-reference/riesz-tmle.md` (new) | estimand table, storage order and row sets, Algorithm 1 in storage order, direct learner, penalty scale (an empirical choice, with the grid) and `l(n)`, scaling and the tensor cosine dictionary with its schedule, its column count `1 + L J^{d_c}` with a table of when R-D4 refuses by `d_c`, `L` and training size, and the evidenced dimension (`d_c = 2` with `L = 2`, `p <= 51`; at regimen node 2 `d_c = 1` with `L = 2`, `p = 9`), Assumption 1 table, support condition (the CNS assumption table) and linear-remainder verdict, catalog and refusals (linking `scope-and-refusals.md`), discrepancy table D1-D24, evidence, with the label text of 6.4 (supported means the estimator and configuration passed a registered study; the interval assumes nuisance fits that meet 2.7's rate and product condition, which the user checks with the library's tools, linked from `nuisance-learners.md`), and what each study arm shows: the correctly specified arms isolate the estimator, the `FLEX` arm (R1's adaptive arm) shows it in the rate regime with its nuisance error reported, `riesz-regimen`'s claim is stated for its correctly specified arms and its analytic A-Qwrong arm, with no outcome-misspecification robustness claim for the direct arm, and none certifies a learner (`guide/studies.md`, "Nuisances in estimator studies") |
| `docs/api/riesz.md` (new) | API page for the `cleverly.riesz` namespace (contracts, representers, `RieszResult`), added to the `docs/api/index.md` toctree |
| `docs/api/methods.md` | `cleverly.RieszTMLEMethod` in the autosummary list (from line 10) and a row in the engine table (from line 40) |
| `docs/api/object-index.rst` | entries for `RieszTMLEMethod` and the `cleverly.riesz` public objects |
| `docs/user-guide/methods-learners.md` | a row in the method table (lines 8-16): `RieszTMLEMethod`, `"riesz_tmle"`, its plain-words purpose, link to the technical reference |
| `docs/technical-reference/index.md` | implementation matrix rows for the four studies |
| `docs/technical-reference/method-evidence/` | four study pages, `validation-grid.md` rows, `index.md` new "Riesz TMLE" caption |
| `docs/technical-reference/evidence.md` | instrument rows per (estimand, `riesz_tmle`) in both directions (`tests/unit/test_registry.py` `TestEvidenceManifest`). C6 added the instrument table; the evidence-manifest rows and the method-evidence links here and in `riesz-tmle.md` land with the study PR, because they name registered studies (progress, C6 follow-up) |
| `docs/technical-reference/scope-and-refusals.md` | line 790 and the refusal table: new records, including R-G0's default deny |
| `docs/technical-reference/inference.md` | `riesz_fixed_dictionary_plugin`, `riesz_score_unsolved` |
| `docs/technical-reference/validation-methods.md` | doubly robust `nu^2` on Riesz fits |
| `docs/technical-reference/natural-extension-verdicts.md` | verdicts: direct MTP and MAR stages, nested direct stage-wise learning (chain rule over fixed stages), weighted submodel, dense-dictionary support condition, the finite `c1` grid chosen by inner CV (the selected fit inherits the rate common to the candidates) |
| `docs/technical-reference/conditional-effects.md:861` | unchanged: the `riesz_tmle` refusal it states stays true |
| `docs/user-guide/capabilities.md:146-147` | `riesz_tmle` available for the catalog, with its plain-words purpose and a link, and one sentence on when the default direct representer refuses: a stage whose history gives the default dictionary more than 4,096 columns (six continuous columns, or five with four categorical levels), with the two alternatives R-D4 names |
| `docs/workflow.md:312-313`, `docs/architecture-invariants.md:465-476` (persistence) | the Riesz post-load validity check, worded as in 6.6: it runs after cloudpickle has executed the stream, so loading stays limited to trusted files |
| `docs/architecture-invariants.md` | line 209 (Riesz now implemented for the catalog); new invariants: innermost-first storage, row sets `A_j` and `R_j`, `omega_plugin` construction, direct fits fit no mechanism, post-load validity check; line 201 unchanged (still true for `ConditionalContrast`) |
| `docs/development/method-benchmarking.md` | rule 4 family list gains Riesz TMLE |
| `docs/references.md:2060-2082` | Balkus v2 locators; CNS arXiv v5 locators marked "published numbering unchecked"; RieszCML 892c9b0 |
| `tests/prose-report.md` | refreshed by `python -m tests.prose --update` |

`python -m tests.docs_impact --worktree --body-file <draft body>` decides the final list; any page
it adds is fixed or waived with a true reason in the PR body.

### 7.2 Roadmap edit

R1 leaves `docs/roadmap.md` (the section at lines 1893-2058 and its table row at line 171) and joins
`docs/roadmap-delivered.md`. The delivered entry states the persistence contract exactly:
cloudpickle plus a post-load validity check of the artifact tree's types and invariants, which runs
after the stream has executed and is not allowlist decoding. R2 stays; its row's "depends on"
reads "the delivered Riesz engine and a target-specific derivation", and its section lists the
R1-deferred items each R2-tagged refusal names: ATT/ATC, natural course and attributable targets,
stochastic regimes, MSM projections, point regimes, policies outside the initial catalog
(longitudinal, atom-valued, tuned caps, vector doses), learned and optimal rules, controlled direct
effects, survival, competing risks, horizons and separable targets, dose-response, single-fold
longitudinal and in-sample direct fits, direct cumulative representers, scalable sieves beyond
4,096 columns, bootstrap, fold evaluation and targeting, independent nuisance folds, truncation
curves, generated-outcome and simulated confounding refutations, missingness tilt and marginal
sensitivity bounds, the default-deny adapter gap, and a restricted unpickler. The tier legend's
"4 | one engine for the Riesz representer of later targets" becomes "4 | Riesz catalog expansion".

## 8. Order of work and dependencies

### 8.1 Commits (one PR, no commit merges alone)

| commit | contents | gate before the next |
| --- | --- | --- |
| C1 | contracts (with row sets), method class, the ordered availability table with default deny, every refusal of 1.3, support/status scaffolding | T-REF, T-REF-ALL, fast suite |
| C2 | analytic single stage: mean, ATE, RR, OR, MTP; targeting with the clipped guard and failure routing; curve; stacking | T-PAR-P, T-PAR-PW, T-PAR-MTP, T-GATEAUX/T-REMAINDER single stage, T-D8, T-CONV |
| C3 | direct single stage: tensor cosine dictionary and schedule, scaling, R-D4, the theorem and appendix tunings, minimum distance with inner-fold `c1`, diagnostics | 4.3 (T-DIRECT, T-PENSCALE, T-ELL, T-APPENDIX, T-SCALE, T-DICT, T-DENSE, T-LEAK and the rest), T-D7-T-D10, T-MTP-LABEL |
| C4 | nested and missingness composition: `ComposedRepresenter`, generic custom recursion, MAR, `SHIFT2` | T-PAR-MAR, `NESTED3` and `SHIFT2` exact laws, T-MASK, T-ORDER, T-STAR, T-STAR-INERT, T-DMAP-ROWS |
| C5 | longitudinal adapters, repeats, folds | T-PAR-L (clustered and weighted cases), T-PAR-LC, T-CAT, T-CENS, T-FOLDS, T-UNEQUAL, T-REPEATS |
| C6 | persistence, assessment, plots, docs, RieszCML fixture (pending), study records and results | T-PERSIST, sweep, plot matrix, `nox -s docs`, docs impact |

### 8.2 Branches, pilots and studies

- Row branch `claude/r1-riesz-engine` in cleverly-tmle holds C1-C6 and is the PR head.
- **Freeze 1** after C4: tag the commit `r1-freeze-1`; branch `r1-studies/point` from it adds the
  drafts of `riesz-point`, `riesz-direct`, `riesz-weak-overlap` (records, laws, design tests).
  **Pilot step:** the pilots of 5.1 and the weak-overlap threshold pilot run on that branch
  (about 32 CPU-h estimated, 42 budgeted, plus up to 30 estimated and 39 budgeted of extensions
  from the 5.7 contingency), their results are committed, and the design tests read
  them to fix R, the power checks and the thresholds. Then design review, the declaration commit,
  smoke, and the runs; runners push results to `r1-studies/<slug>-results`.
- **Freeze 2** after C5: `r1-studies/regimen` for `riesz-regimen`. Its pilot step, including the
  re-pilot on the retuned law, is done and committed (about 3.4 CPU-h; cleverly-tmle 5ed1cb3c,
  67a093b2), and the design test sizes R at 3,200 (5.4). Then the declaration commit, smoke and
  the run.
- C5 and C6 must not change a module that freeze-1 studies hash (checked with
  `git diff r1-freeze-1 -- <manifest module list>` and the engine modules on the point path); if
  one does with a result-determining change, the affected pilots and study rerun. C6 is
  result-neutral by construction (persistence, assessment, docs); a result-neutral edit to a hashed
  module is declared in `tests/canonical/provenance-revisions.md`.
- Results branches merge into the row branch; the PR opens once the four Python studies are
  committed there and C6 is done (guide/process.md, "A row's path", step 7). RieszCML follows in a
  later change, which adds the reference and regenerates `riesz-point` and `riesz-regimen` (5.6).
- **Handoff** (with the pull-request checklist of `docs/development/pull-requests.md`): the
  study list with each study's verdicts; a path-based reason for every validation study the
  change could touch and does not rerun (each shipped engine's studies: the R1 diff touches no
  module their manifests hash, shown by `git diff main -- <manifest module list>` per study); the
  later RieszCML change and the CNS published-locator read as open items.

### 8.3 Dependencies

- X5 (mediation) builds on R1's contracts: `NestedFunctional`, analytic cumulative
  `ComposedRepresenter`, stage targeting and the stored-array curve. Its natural-effect
  `M`-functional needs Remark 1's direct `omega` (v2 section 5.3), which R1 refuses (R-D2); X5
  either uses analytic cumulative weights through the R1 contract or extends R-D2 with a reviewed
  source. R1 does not wait for X5.
- R2 starts after R1 merges.
- The CNS published-locator read (sources.md section 6) is not a dependency (decision 6).
- No fix row in flight touches `S fluctuation/`, `S longitudinal/sequential.py` targeting or
  `S estimators/serialize.py` as far as this plan can see; the row thread syncs with main before
  each freeze.

## 9. Open questions

| # | question | recommendation |
| --- | --- | --- |
| Q1 | Default representer of `riesz_tmle`: direct or analytic? | Direct. The analytic estimator already is `method="tmle"`; a user choosing `riesz_tmle` wants the direct fit, and analytic is one argument away. A history whose dense dictionary exceeds 4,096 columns is refused with R-D4, which names both alternatives, and never falls back silently; the studies evidence at most two continuous columns, and the support row says so (6.4). If the pilots show the default direct learner cannot meet the representer-level, separation or calibration gates at the study sizes, the default and the schedule are revisited before the first declaration |
| Q2 | Should `submodel="weighted"` with a direct or provided representer be refused instead of experimental? | Experimental. It solves the same score and preserves bounds; only study coverage is missing |
| Q3 | Dictionary and schedule: keep, or let the design review tune before declaration? | Keep the full tensor cosine sieve with `J(n) = max(4, floor(n_train^{1/5}))`: dense (B1) and bounded uniformly in `p` (CNS Assumptions 4 and 8), at the B-spline tensor's cost and about 40% above the fixed cubic tensor's fitted error at n = 4,000 on NA, the price of bounded columns (2.4). The design review may change the schedule before the first declaration only, never after a run, and never to a non-dense or unbounded structure |
| Q4 | Offer a route that ships intervals for a fixed dictionary when the outcome learner is a GLM on the same basis (Assumption 1 literally)? | No. The route would key an interval on the outcome learner's class, which X129 rules out (`guide/decisions.md` 2026-11-29). `riesz_fixed_dictionary_plugin` stays a property of the dictionary, the estimator's own construction, whatever the learner |
| Q5 | "Unknown types fail allowlist decoding": is the post-load type walk enough, or does R1 owe a restricted unpickler? | The post-load validity check, described as such (6.6, 7.2), not as allowlist decoding. A restricted unpickler is a library-wide persistence change for every result class and stays in R2 |
| Q6 | Does R1 add a tutorial? | No. The capabilities page and the technical reference carry it; a tutorial is a separate docs item once R2 widens the catalog |
| Q7 | Should analytic fits inherit the shipped support row when parity is exact? | Yes, for keys whose T-PAR-* identity is exact, including the weighted and clustered variants. The arrays are identical, so separate evidence would measure the same numbers twice. The inherited row is the shipped one as X129 re-keys it (6.4) |
