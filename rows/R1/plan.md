# R1 plan: nested Riesz engine and initial catalog

Rev 1, 2026-11-29

cleverly-tmle base `305c37c` (main). Every `file:line` below is at that commit; `S` is
`src/cleverly/`. Roadmap: `docs/roadmap.md` R1 (lines 1893-2058), R2 (2059-2065), "Eligibility"
(233-371), "Definition of done" (372-412). Sources: `rows/R1/sources.md` (Rev 1). Code survey:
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
| direct learner | CNS minimum-distance Lasso, eqs (3.3), (3.6), (3.7), Appendix A tuning, c1 by CV **inside each outer training fold** | the only sourced learner with a rate theorem (CNS Theorems 1-2) (2.4) |
| default dictionary | a declared sieve: intervention-cell indicator times ECDF-transformed cubic B-splines plus pairwise products, knots growing as `n^{1/5}` | Assumption 1 for a flexible outcome learner needs a dictionary that grows (2.4) |
| nested direct learning | each stage `alpha_t` (Theorem 2), never `omega_t` directly (Remark 1) | each stage is a single bounded linear functional with CNS's rate theorem; no rate theorem for direct `omega_t` was read (2.5) |
| submodel | Algorithm 1 clever-covariate submodel by default; `submodel="weighted"` (sign regressor, magnitude in the loss weight) as an option | Algorithm 1 is the source and handles signed representers; the weighted form is exactly the shipped LTMLE update and makes LTMLE parity an identity (2.6, 4.2) |
| fluctuation coefficient | one pooled `epsilon` per stage group on cross-fitted predictions | Algorithm 1 and the shipped convention; CNS (3.2)'s per-fold `epsilon` is not adopted (D9) |
| standard error | the targeted influence curve, recomputed from stored arrays | Remark 2; RieszCML's untargeted curve is refused (D5) |
| default representer | `DirectRiesz()` | `method="tmle"` already is the analytic estimator; analytic Riesz is the parity route (3.3) |
| linear remainder | analytic: product at every stage. Direct with the default sieve: product, under CNS Assumptions 1-2. Direct with a fixed non-saturated dictionary: a term linear in the regression error, so the interval is withheld (`riesz_fixed_dictionary_plugin`) | 2.7 |
| catalog | ships the eight initial "yes/yes" cells for analytic and direct; every gated and refused cell keeps a named pre-fit refusal | 1.2 |
| studies | four Python studies, 103 CPU-hours budgeted; one RieszCML comparator phase, local and pending | 5 |
| PR | one cleverly-tmle PR, six gated commits; studies start on two frozen heads | 8 |

## 0. Sources read

All read first-hand for `rows/R1/sources.md` on 2026-11-29; this session re-read the Algorithm 1
and Remark 2 text of v2 (`b2.txt` lines 700-830) and CNS Appendix A (`cns.txt` lines 1749-1850),
and diffed RieszCML `45e8d277..892c9b0`.

| source | locator | what it gives |
| --- | --- | --- |
| Balkus, Testa and Hejazi, arXiv:2604.21721**v2** (18 Nov 2026) | Theorem 1 and Corollary 1 (section 3.1) | single-stage Riesz EIF `h(O;Q) - psi + alpha(A,L){Y - Q(A,L)}` |
| same | Theorem 2 (section 3.2) | sequential EIF indexed outermost first; weight on residual `t` is the prefix product `omega_t = prod_{k<=t} alpha_k`; each stage map must be a bounded linear functional |
| same | Remark 1 | the `omega_t` form, valid under weaker conditions; coincides with the product when the `alpha_k` exist; "may be more numerically stable" to estimate directly. No estimator or rate is given |
| same | section 3.3; Theorem 3 | delta method for smooth functions; coarsened-at-random EIF |
| same | Algorithm 1 (lines 1-8) | fit `Q_T..Q_1` and `alpha_1..alpha_T`; for `t = T..1` a one-dimensional GLM with outcome `h_{t+1}(.;Q*_{t+1})`, offset `link Q_t`, covariate `omega_t`, no intercept; estimate `mean h_1(.;Q*_1)`. Double robust in the all-`Q` or all-`alpha` sense (text after it) |
| same | Remark 2 | `R = sum_t E[(omega_{n,t} - omega_t)(Qtilde_{n,t} - Q*_{n,t})]`; conditions: bounded representers, empirical process `o_P(n^{-1/2})` by Donsker or cross-fitting, rate product per stage |
| same | section 5.1 (eq. 7) | MAR mean as one stage with `alpha = 1(A=a)1(C=1)/{g(a|L) pi(a,L)}` |
| same | section 5.2 (eqs 9, 10) | longitudinal static regimen `alpha_t = 1(A_t=a_t)/g_t`, `omega_t` the product; MTP `alpha_t = g^d_t/g_t` (used here at `T = 1`) |
| same | section 5.3 | mediation fits Remark 1 only; R1 refuses it, X5 cites it |
| same | section 8 | nonlinear functionals of a nuisance and the incremental intervention are outside the framework |
| same, v1 (23 Apr 2026) | Theorem 2, Algorithm 1, sections 5.2-5.3 | read only to record D1-D4 |
| Chernozhukov, Newey and Singh, arXiv:1809.05224**v5** (Econometrica 90(3), 967-1027) | eqs (2.1)-(2.6) | representer existence; projection `alpha-bar` onto the regression class (2.3); orthogonal moment (2.4); product-bias identity (2.5); double robustness (2.6) |
| same | eq. (3.1), (3.2), Corollary 4 | cross-fit Auto-DML and variance; Auto-TML with per-fold `epsilon` (identity fluctuation) |
| same | eqs (3.3), (3.6), (3.7), (3.8) | minimum-distance Lasso `rho-hat = argmin{-2M'rho + rho'G rho + 2r||rho||_1}` on training folds; ATE dictionary `(d q(z)', (1-d) q(z)')'` |
| same | Assumptions 1, 2, 7, 9, 11; Theorems 1-3 | dictionary in and spanning the regression class; approximate sparsity; rates; asymptotic normality; `V-hat -> V` needs Assumption 7 (trimming route: proof omitted) |
| same | Appendix A.1.1-A.1.2, A.2 | tuning: `b^low` initialisation, `D-hat` loadings, `r_L = c1 (n - n_l)^{-1/2} Phi^{-1}(1 - c2/2p)`, `(c1,c2,c3) = (1, 0.1, 0.1)`, `D-hat + 0.2I`, at most 10 iterations, warm start; CV of `c1 in {5/4, 1, 3/4, 1/2}` by held-out Riesz loss summed over the **outer** folds; coordinate descent with soft thresholding |
| RieszCML (`nshlab/RieszCML`) | `R/riesz_tmle.R`, `R/ComposedRieszCurve.R`, `R/RieszCurve.R`, `R/catalog.R`, `tests/testthat/test-double-robustness.R` at **892c9b0** | analytic route only, no cross-fitting, innermost-first storage, suffix products, `omega_star_j = alpha*_j prod_{k>j} alpha_k`, missing `alpha_star` falls back with a warning, untargeted SE, default `fluctuation_method="weighted"` |

All CNS locators are arXiv v5 locators. The published *Econometrica* locators are pending a
first-hand read by the local research thread (sources.md section 6). Until it reports, every
CNS citation in code, docs and this plan reads "arXiv:1809.05224v5, <locator>" and the references
entry says the published numbering is unchecked. This does not block implementation.

Not read, not relied on (sources.md section 4): RieszNet/ForestRiesz (Chernozhukov, Newey,
Quintas-Martinez and Syrgkanis 2022), Chernozhukov, Newey and Singh (2022c), Williams, Hines and
Rudolph (2026), Luedtke et al. (2017). No neural, forest or sequential-loss direct learner ships.

### 0.1 Discrepancies (carried from sources.md section 5, plus D12-D17 found here)

Each row has a test in section 4 where it is testable.

| id | between | what differs | R1 decision | test |
| --- | --- | --- | --- | --- |
| D1 | v1 / v2 Theorem 2 | v1 never defines the outermost `alpha_1`; v2 does and states boundedness | follow v2; the PR moves the roadmap and references pin to v2 | T-D1 |
| D2 | v1 / v2 Algorithm 1 | v1 loops `t = T-1..1` and never targets `Q_T` | every stage targeted, innermost first | T-D2 |
| D3 | v1 / v2 section 5.2 | v1 writes a cumulative, shifted stage index | stage factor, product formed by the engine | T-ORDER |
| D4 | v1 / v2 section 5.3 | v1 says mediation fits Theorem 2 | mediation refused, names X5 | T-REF |
| D5 | paper / RieszCML | RieszCML SE from the untargeted curve | targeted curve | T-D5 |
| D6 | Algorithm 1 / RieszCML | RieszCML default sign-weighted submodel | covariate default; fixture runs `fluctuation_method="covariate"` | T-D6, fixture |
| D7 | roadmap / RieszCML | missing `alpha_star` falls back to `alpha` | refuse | T-D7 |
| D8 | roadmap / RieszCML | degenerate fluctuation warns, `epsilon = 0` | `CleverlyError` | T-D8 |
| D9 | CNS (3.2) / Algorithm 1 | per-fold `epsilon` | pooled per stage group | T-D9 |
| D10 | CNS Theorem 3 / roadmap | `V-hat -> V` needs Assumption 7 (or trimming, proof omitted) | the direct interval's support row states Assumption 7; no trimming option ships | T-D10 |
| D11 | roadmap pin / arXiv | roadmap cites v1 | cite v2 at the locators above | docs review |
| D12 | CNS A.1.2 / roadmap | CNS picks `c1` by held-out loss over the outer cross-fitting folds, so row `i` helps tune the model that predicts it; the roadmap keeps tuning inside the outer training fold | A.1.2 runs on 5 inner folds of each outer training fold | T-LEAK |
| D13 | CNS A.1.1 / R1 dictionary sizes | CNS takes `dim(b^low) = dim(b)/40` "in practice", which is below 2 at R1's sizes (`p` about 30-60) | `b^low` = intercept and the ECDF main terms of the stage history | T-DIRECT (init invertible) |
| D14 | `docs/references.md:2073-2082` / sources.md | references pin RieszCML `45e8d277` (17 Aug 2026); sources read `892c9b0` (26 Oct 2026) | pin **892c9b0** (5.6) | fixture registry |
| D15 | shipped LTMLE / Algorithm 1 | `_fluctuate_node` (`S longitudinal/sequential.py:4048-4207`) is an intercept logistic with the cumulative weight in the loss (`ltmle::UpdateQ`), not Algorithm 1's covariate regression | covariate default; `submodel="weighted"` reproduces LTMLE exactly | T-PAR-L |
| D16 | Algorithm 1 line 6 / roadmap | v2 updates `Q_t` at the observed state only; the intervention-state update that the pseudo-outcome `h_{t+1}(.;Q*_{t+1})` needs is implicit | explicit `omega_plugin[j]` (roadmap; RieszCML `omega_star`) | T-STAR |
| D17 | Algorithm 1 line 8 / shipped weighting | Algorithm 1 averages with `1/n` | declared mean-one Hájek weights through the shipped `w * (...)` curve (`S inference/influence.py:3348-3399`) | T-PAR-P (weighted fit) |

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
4. **Direct representers** (CNS minimum-distance Lasso) for every catalog cell, stage by stage.
5. **Provided representers** with row identity, fold, provenance and intervention checks;
   label experimental.
6. **Custom linear `NestedFunctional`s** with a statistical label only (no causal prose, no
   evidence ID, label experimental).
7. **Inference**: targeted curve, Hájek weights, outcome scaling, clusters, smooth contrasts
   (`contrast`, `ratio`, delta-method RR/OR), simultaneous bands, repeats by the median rule, all
   through existing infrastructure.
8. **Persistence** with a post-load validator; **diagnostics** and the assessment answers of
   section 6; four registered studies; the RieszCML option fixture (pending).

### 1.2 The initial catalog

"Ships" means both strategies, with the support label decided in 6.4. Each refusal is raised by
`IdentifiedEffect.available_methods()` before any learner and pinned by a test (T-REF). The
`Refusal` fields are reason, condition text, alternative, roadmap.

| typed estimand or design | analytic | direct | R1 decision |
| --- | --- | --- | --- |
| point `CounterfactualMean` (discrete treatment, any arm count) | ships | ships | one stage per arm member |
| point `ATE` | ships | ships | stack of two members, joint fluctuation, `_difference_against_reference` |
| point `RiskRatio`, `OddsRatio` | ships | ships | stack of means, shipped log-scale delta (`S inference/delta.py:684,701`); binary outcome only, the shipped refusal otherwise |
| point outcome missing at random | ships | ships | one stage per arm with a composed representer (treatment and observation components); unobserved rows get the plug-in update |
| longitudinal static and dynamic `RegimeMean` (end-of-study outcome, censoring) | ships | ships | one stage per node, stored innermost first; cross-fitting required (refusal R-L1) |
| longitudinal `RegimeContrast` | ships | ships | stack of regimen members, one recursion each |
| point `ModifiedTreatmentPolicy` (the shipped invertible policies of `PolicySet`) | ships | ships | one member per policy, moment map `m(W,f) = f(d(A,W),W)` |
| smooth contrasts of the rows above | ships | ships | existing delta method |
| `ATT`, `ATC` | refused | refused | R-G1 |
| `NaturalCourseMean`, `PopulationAttributableRisk`, `PopulationAttributableFraction` | refused | refused | R-G2 |
| one-point stochastic `RegimeMean` | refused | refused | R-G3 |
| point or longitudinal `MSMProjection` | refused | refused | R-G4 |
| `IncrementalMean`, `IncrementalEffect` | refused | refused | R-X1 |
| `ControlledDirectEffect`; natural and interventional mediation | refused | refused | R-X2, R-X3 |
| survival and competing-risk results (`TimeToEvent`, discrete or continuous) | refused | refused | R-X4 (continuous keeps its shared refusal) |
| `DoseResponseCurve` | refused | refused | R-X5 |
| `ConditionalContrast` | refused | refused | unchanged: `no_projection_target("riesz_tmle")` (`S effect_modification.py:107`), API redirection |
| trial with external data | refused | refused | unchanged: `TRIAL_METHOD_REFUSAL` (`S study.py:7016-7040`) |
| custom nonlinear functional | refused | refused | R-X6, at `NestedFunctional` construction |

Compositions of shipped cells built only from standard steps (for example MTP with a missing
outcome, which the shipped `mtp_submodel` already carries, `S fluctuation/submodel.py:888-960`;
clusters; weights; repeats) ship with the label 6.4 assigns. They are not refused, because each
step (chain rule, indicator reduction, cluster as the unit) is in the Eligibility table and no
source records it open.

### 1.3 Refusal records

Condition texts are final wording for the code; each `IMPLEMENTATION_GAP` names its item.

| id | reason | condition | alternative | roadmap |
| --- | --- | --- | --- | --- |
| R-G1 | IMPLEMENTATION_GAP | "the ATT and ATC divide by an estimated arm share, and the Riesz engine has no ratio or conditional-functional stage; its variance audit is not done." | "Fit method='tmle'." | R2 |
| R-G2 | IMPLEMENTATION_GAP | "a natural-course or attributable target composes the observed mean with counterfactual means under one parameter key, and that composition and its parameter-key audit are not done for the Riesz engine." | "Fit method='tmle'." | R2 |
| R-G3 | IMPLEMENTATION_GAP | "a stochastic regimen's representer is density-valued, and the direct Riesz loss for it is not audited." | "Fit method='tmle'." | R2 |
| R-G4 | IMPLEMENTATION_GAP | "a marginal structural model projects several means onto a working model, and the Riesz engine has no projection stage or coefficient influence-curve adapter." | "Fit method='tmle' with msm=." | R2 |
| R-X1 | API_REDIRECTION | "an incremental intervention depends on the treatment mechanism, so the target is not a linear functional of the outcome regression and has no representer of the kind this engine fits (Balkus, Testa and Hejazi 2026, section 8)." | "Fit method='tmle' or method='ipsi'." | none |
| R-X2 | IMPLEMENTATION_GAP | "a controlled direct effect fixes an intermediate variable, and its Riesz stage is outside the initial catalog." | "Fit method='tmle'." | R2 |
| R-X3 | IMPLEMENTATION_GAP | "natural and interventional mediation effects satisfy only the cumulative-representer form (Balkus, Testa and Hejazi 2026, Remark 1 and section 5.3), and no direct learner of that form is reviewed." | "Fit a controlled direct effect with method='tmle'." | X5 |
| R-X4 | IMPLEMENTATION_GAP | "a survival or competing-risk target needs an at-risk and event audit of each Riesz stage, which is not done." | "Fit method='tmle'." | R2 |
| R-X5 | IMPLEMENTATION_GAP | "the kernel-smoothed dose-response curve is not a functional of the Riesz engine's initial catalog." | "Fit method='tmle'." | R2 |
| R-X6 | INVALID_DECLARATION | "a stage map must be a finite linear combination of evaluations of the stage regression with known weights; a nonlinear functional of the regression has no Riesz representer." | "Declare a linear stage map, or fit a registered estimand." | none |
| R-L1 | IMPLEMENTATION_GAP | "a single-fold longitudinal Riesz fit would run Algorithm 1 in sample, which differs from the shipped single-fold LTMLE that fits each node to the targeted later node, and neither parity nor a study covers it." | "Keep cross-fitting on, or fit method='tmle'." | R2 |
| R-D1 | INFERENCE_GAP | "a direct representer is a cross-fitted minimum-distance fit (Chernozhukov, Newey and Singh 2022, equation (3.7)); an in-sample fit has no rate or inference result." | "Keep cross-fitting on, or use representer=AnalyticRepresenter()." | R2 |
| R-D2 | IMPLEMENTATION_GAP | "learning the cumulative representer directly (Balkus, Testa and Hejazi 2026, Remark 1) needs the dictionary pushed through the earlier stages or the estimated earlier representer inside the moment, and no rate result for either was reviewed." | "Use DirectRiesz(target='stage'), the default." | R2 |
| R-D3 | INVALID_DECLARATION | "a direct representer fits no treatment, censoring or missingness model, so the declared learner would be ignored." | "Drop the mechanism learner, or use representer=AnalyticRepresenter()." | none |
| R-O1 | IMPLEMENTATION_GAP | "the full-refit bootstrap is not evidenced for the Riesz engine." | "Use the influence-curve interval, the default." | R2 |
| R-O2 | IMPLEMENTATION_GAP | "fold-evaluated and fold-targeted Riesz fits are not evidenced; the engine fits one pooled fluctuation per stage." | "Use the pooled fluctuation, the default." | R2 |
| R-O3 | INFERENCE_GAP | "independent nuisance folds for the regression and the representer change the remainder's empirical-process term, and no derivation of its diagnostic and variance consequences is reviewed." | "Use one fold plan, the default." | R2 |
| R-O4 | INVALID_DECLARATION | the existing `weighted_form` text (`S fluctuation/submodel.py:1565-1570`) for a weighted submodel with overlapping columns (several policies) | "Use submodel='covariate'." | none |
| R-P1 | INVALID_DECLARATION | "a provided representer must give alpha_star, the representer at the intervention state, for every stage; observed alpha is not a substitute." | "Supply alpha_star for each stage." | none |

R2's roadmap section gains the list of R1-deferred items (7.2), so each R2-tagged refusal names a
live item; no new roadmap row is opened.

### 1.4 Out of scope

Sequentially doubly robust and two-phase Riesz TMLE (Algorithms 2 and 3); longitudinal MTP
(eq. 10 at `T > 1`); ridge, neural and forest direct learners (unread sources); trimming or
clipping of a direct representer (D10); a library-wide restricted unpickler (6.6); a tutorial
notebook (open question Q6).

## 2. Theory

### 2.1 Storage order and notation

Stages are stored innermost first, `j = 0..J-1`. Paper stage `t` (outermost first, `1..T`, `T = J`)
is stored stage `j = J - t`. The shipped `SequentialStep` tuple is time ascending
(`steps.reverse()` at `S longitudinal/sequential.py:5073` and `:5968`), so LTMLE node `time = J - j`
is stored stage `j`, and `steps[0]` is stored stage `J-1`. Every artifact, manifest, fixture and
diagnostic carries `storage="innermost_first"` and names the paper index beside the stored one.

For stage `j`: `Q_j` the stage regression, `X_j` its regressors (stage history and current
treatment/observation), `X*_j` the intervention state, `R_j` the rows the regression is trained on
and the score is summed over (at risk and residual observed), `alpha[j](X_j)` the representer,
`alpha_star[j] = alpha[j](X*_j)` (the same function at the intervention state), and the residual
source `Z_j` (`Y` for `j = 0`; the targeted plug-in of stage `j-1` otherwise).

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
- MTP (eq. 10 at `T = 1`): `psi = E[Q(d(A,W),W)]`, `alpha = g^d(A|W)/g(A|W)` for the invertible
  policies of `PolicySet` (`S interventions/policy.py:4216`), whose `ratio` and `ratio_at` are
  `alpha` and `alpha_star`.
- regimen mean (Theorem 2, eq. 9): `Q_t = E[h_{t+1}(.;Q_{t+1}) | H_t, at risk]` with
  `h_{t+1}(.;f) = f(C_{t+1} = 0, A_{t+1} = d_{t+1}(H_{t+1}), H_{t+1})`; stage representer
  `alpha_t = 1(C_t = 0)1(A_t = d_t(H_t)) / {g_t(d_t|H_t) c_t(H_t)}` on the at-risk rows. Each
  stage map is bounded under positivity (v2's hypothesis).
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

For stage `j` and a dictionary `b_j(X_j)` (`p` columns), on the at-risk rows of the outer
training fold `I_l^c`, with weights `w`:

```text
M_j = sum_i w_i m_j(W_i, b_j) / sum_i w_i,   m_j(W, b) = b(X*_j)          (CNS (3.3), (3.6))
G_j = sum_i w_i b_j(X_ij) b_j(X_ij)' / sum_i w_i
rho_j = argmin { -2 M_j' rho + rho' G_j rho + 2 r_L sum_k Dhat_k |rho_k| }   (CNS (3.7), A.1.1)
alpha[j](x) = b_j(x)' rho_j,  alpha_star[j] = b_j(X*_j)' rho_j
```

Both `alpha` and `alpha_star` of a held-out row come from the `rho_j` of that row's outer fold,
evaluated at its observed and intervention states. The unpenalized first-order condition is
`M_j = G_j rho`, the empirical Riesz identity on the dictionary; the loss reads the functional's
intervention map `m_j` and never a propensity. This is why it is not the forbidden "regression of
an estimated inverse propensity": no array `1/g-hat` exists in the fit, no mechanism learner runs
(spy T-NOPROP), and replacing `m_j` by an observed-state evaluation changes the solution (T-DMAP).

Tuning is CNS Appendix A.1.1 on `I_l^c`: `b^low` = intercept and ECDF main terms (D13),
`c2 = c3 = 0.1`, `Dhat + 0.2I`, at most 10 outer iterations, warm starts, coordinate descent with
the A.2 soft-threshold update. `c1` is chosen from `{5/4, 1, 3/4, 1/2}` by the A.1.2 held-out Riesz
loss `sum[-2 m(W,b)'rho + (b'rho)^2]` over **5 inner folds of `I_l^c`** (D12). Inner folds respect
clusters. `DirectRiesz(penalty=c1)` fixes `c1` instead.

**Default dictionary** (`DirectRiesz(dictionary=None)`). `b_j(x) = cell_j(x) * q_j(h)`, where
`cell_j` is the stage's intervention-cell indicator (`1(A=a)` for an arm mean, `1(C=1)1(A=a)` for
MAR, `1(C_t=0)1(A_t=d_t(H_t))` for a regimen node, and 1 for an MTP stage), and `q_j` is
intercept, ECDF-transformed main terms, cubic `cleverly.bases.BSpline` columns of each continuous
history column on domain `(0,1)` after the ECDF transform, indicators of categorical columns, and
pairwise products of the main terms. The ECDF transform is fitted on the outer training fold
(a nuisance construction, not an estimand basis, so `SAMPLE_BASIS_REFUSAL`, `S bases.py:73`, does
not apply) and is stored. Interior knots `k(n) = max(2, floor(n_train^{1/5}))`, declared through
`cleverly.bases.Sieve` with a callable schedule (`S bases.py:1633-1700`). For an MTP stage the
treatment is a history column, so `q` has splines in `A`. The cell factor is exact, not a
restriction: `alpha_0` vanishes off the cell, and an element off the cell has `m = 0`, so its
coefficient is zero at the population optimum.

**Assumption 1** (dictionary in and spanning the regression class) is honoured and reported as
follows. The fit records `dictionary_kind`:

| kind | when | Assumption 1 | interval |
| --- | --- | --- | --- |
| `sieve` | default, or a user `Sieve` with a schedule | approximation as `p` grows, under CNS Assumption 2 (approximate sparsity), the law-level condition the support row states | shown |
| `saturated` | a fixed dictionary equal to the full cell-indicator design of an all-categorical history with declared levels | holds exactly: `alpha_0` is in the span | shown |
| `fixed` | any other fixed `Basis`, or a `Sieve` with an integer size | not established: `alpha-bar != alpha_0` in general | withheld, `riesz_fixed_dictionary_plugin` (2.7) |

**Variants.** No ridge or other variant is offered: none was read with a rate theorem. A user with
another learner supplies a `ProvidedRepresenter` (experimental).

### 2.5 Nested direct learning: stage `alpha_t`, not cumulative `omega_t`

The stage-`j` problem above is the unconditional Riesz problem for `f -> E[h_j(O;f) | at risk]`
over functions of `X_j`. If `alpha_t` satisfies Theorem 2's conditional identity for every `f`, it
satisfies the unconditional one for every `f * k(H)`, so the unconditional representer over
`L^2(X_j)` is `alpha_t` itself. Each stage is therefore a single bounded linear functional to which
CNS Theorems 1-2 apply on the at-risk law, and `m_j` reads no other nuisance for the catalog's
static, dynamic and MTP stages. Products `omega_observed`, `omega_plugin` and every component are
formed and stored by the engine.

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
bounds. Before each solve the engine raises `CleverlyError` (D8) when, on `R_j`, a column of
`omega_observed[j]` is non-finite, is identically zero, or (logistic, non-constant target) the
score has no finite root: `s(-inf) <= 0` or `s(+inf) >= 0`, where
`s(+inf) = sum_{omega>0} w omega (Z-1) + sum_{omega<0} w omega Z` and symmetrically. The message
names the member, the stage (stored and paper index) and the failing condition.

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

**Direct fits.** Write `alpha-bar_n` for the population projection of `alpha_0` onto the
dictionary at the fit's size. Then
`omega_n - omega_0 = (omega_n - omega-bar_n) + (omega-bar_n - omega_0)`, and the second part
contributes `A_n = sum_j E_0[(omega-bar_n[j] - omega_0[j])(Qtilde_{n,j} - Q*_{n,j})]`, which is
**linear in the regression error** whenever the approximation error does not vanish. It vanishes
exactly when `alpha_0` is in the span (`saturated`), or when the regression error lies in the span
(CNS Assumption 1 read literally; `alpha-bar - alpha_0` is orthogonal to the span by (2.3)). With
the default growing sieve, CNS Theorems 1-3 make `||alpha_n - alpha_0||` a rate under Assumption 2,
so `A_n` is part of a product of two rates and is `o_P(n^{-1/2})` under the same rate product.
Verdict for direct fits:

| dictionary | remainder | interval |
| --- | --- | --- |
| `sieve` (default) | product, under CNS Assumptions 1-2 and Remark 2 (i)-(iii); variance consistency under Assumption 7 (D10) | shown; support from `riesz-direct` |
| `saturated` | product; `A_n = 0` exactly (the analogue of a known mechanism) | shown; experimental until a study covers it |
| `fixed` | contains `A_n`, linear in the regression error | **withheld**: new fit-level status `riesz_fixed_dictionary_plugin` in `STATUS_RECORDS` (`S _inference_status.py:525`), point estimate only |

Per guide/science.md, `riesz-direct` carries a control cell on a law where `alpha_0` is outside a
fixed dictionary and the regression is consistent but slow, so the evidence sees `A_n` (5.3).

**Provided representers.** The remainder is Remark 2's product if the supplied representer is
consistent at a rate, which the engine cannot check: label experimental, interval shown with it.

## 3. Code

### 3.1 New package `S riesz/`

| module | contents |
| --- | --- |
| `contracts.py` | `FunctionalStage` (frozen: `name`, `regression` role/learner/rows, `plugin_map` as a finite linear combination `sum_s c_s(O) f(x_s(O))` with known weights, `intervention` state builder, `residual_source`, `representer` strategy, `identification` metadata, `targeting` map, `history`); `NestedFunctional` (stages innermost first, `evidence_id`, `output_shape=()`, `parameter_key`, causal metadata); internal `FunctionalStack` (members sharing data and the fold plan, stage groups); construction-time validation of roles, shapes, histories, intervention evaluation, identification metadata, R-X6, R-P1 |
| `representers.py` | `AnalyticRepresenter()`, `DirectRiesz(dictionary=None, penalty="cv", c2=0.1, c3=0.1, max_iter=10, inner_folds=5, target="stage")`, `ProvidedRepresenter(alpha, alpha_star, folds, row_index, provenance)` per stage, internal `ComposedRepresenter(components, cumulative=None)` |
| `dictionary.py` | default sieve, ECDF transform per training fold, cell indicators, `dictionary_kind` |
| `min_distance.py` | A.1.1 tuning, A.2 coordinate descent, inner-fold A.1.2 CV of `c1`, held-out loss and moments |
| `targeting.py` | stage-group fluctuation (2.6) building a `Submodel` (`S fluctuation/submodel.py:197`) with `observed = omega_observed`, `arms = {member: omega_plugin}` and calling `solve_fluctuation`; degenerate checks |
| `engine.py` | `RieszTMLE`: regression phase through adapters, representer phase, targeting, curve, repeats (`median_estimates`, `S inference/influence.py:3133`) |
| `adapters.py` | built-in estimand to `FunctionalStack` (3.4) |
| `result.py` | `RieszStageFit`, `RieszResult`, `_validate_loaded` |
| `diagnostics.py` | stage scores, curve mean, held-out loss and moments, tails, leverage, balance, regularization, product components |

`S riesz/__init__.py` exports the contracts and `RieszResult`. The package joins a new area
"Riesz TMLE" in `tests/docs_map.py` (`AREAS`, line 201) mapped to the new technical-reference page.

### 3.2 Fitted artifacts

`RieszStageFit` (frozen, per member and stage): stored and paper index, stage name, `rows` (`R_j`),
at-risk mask, observed and intervention regression predictions (initial and targeted), residual
source, `alpha`, `alpha_star`, components and their names, `omega_observed`, `omega_plugin`,
`epsilon`, the `Fluctuation` (`S fluctuation/iterative.py:345`), fold ids, row fingerprint,
training provenance (learner fingerprints; for direct: dictionary spec, ECDF knots, `rho` per fold,
chosen `c1`, iterations, convergence; for provided: the declared provenance), losses, balance.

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
  construction where the design is known, else at `identify`-time availability.
  Default representer is direct: `method="tmle"` already fits the analytic estimator, and the
  analytic Riesz route is the parity route.
- `S study.py`: in `available_methods` the point/longitudinal record (`S study.py:6925-6935`)
  becomes `self._riesz_availability()`, which returns available or the record of 1.3 for the
  functional; the dose-response record (`S study.py:7000-7010`) becomes R-X5; `_method`'s
  `constructors` (`S study.py:7853-7865`) gains `"riesz_tmle": RieszTMLEMethod` (its annotation
  widens to the method protocol); `estimate` (`S study.py:7544-7556`) dispatches
  `isinstance(normalized, RieszTMLEMethod)` to a new `_estimate_riesz`, which builds the stack,
  fits and stamps `identified_effect`, `parameter_keys` through the existing `_point_parameter_keys`
  (`S study.py:7992`) or the longitudinal keys, as `_estimate_point` does (`S study.py:7880-7911`).
  `planned_fits` counts Riesz fits (stages times folds times `(4 c1 x 5 inner + 1)` minimum-distance
  solves for direct).
- `S _summary/vocabulary.py:208`: display name stays.
- `S estimators/serialize.py:53-71`: `_check_result` adds `RieszResult`; `_read` then calls
  `result._validate_loaded()` for a `RieszResult` (6.6).
- `S _support.py`, `S _support_rows.py`: engine value `riesz_tmle`; options `representer`
  (`analytic`, `direct`, `provided`, `custom`), `submodel` (`covariate`, `weighted`),
  `dictionary` (`sieve`, `saturated`, `fixed`, `none`); rows per 6.4.
- `S _inference_status.py:525`: `riesz_fixed_dictionary_plugin` (withholds interval, p-value and
  band; reason text names CNS Assumption 1 and the remedy "use the default sieve dictionary").
- `S assessment.py`: family `"riesz"` in `_FAMILY_METHODS` (`S assessment.py:351`) with
  `("riesz_tmle",)` and its rows in `ASSESSMENT_CAPABILITIES` (6.2); `Replayability` field
  `evaluate_stored_representer` (`S assessment.py:2212-2240`) reads true for direct fits.

### 3.4 Adapters (regression phase reused, representer normalized)

| estimand | regressions | analytic representer | direct stage map |
| --- | --- | --- | --- |
| point mean/ATE/RR/OR, MAR | `fit_nuisances` (`S estimators/_nuisance.py:2420`) outcome half with the method's learners, folds and seeds, as `TMLE._nuisances` (`S estimators/tmle.py:6288`) | `submodel_for` / `mean_submodel` (`S fluctuation/submodel.py:399-482`) on the same `NuisanceEstimates`: column `a` at observed = `alpha`, arm block = `alpha_star`; MAR adds `1(C=1)` to `alpha` and records components `g`, `pi` | `m(W,f) = f(1, a, W)` (MAR) or `f(a, W)` |
| point MTP | as above | `PolicySet.ratio`, `ratio_at` from `resolve_ratio` (`S _ratio_route.py:130`) | `m(W,f) = f(d(A,W), W)` |
| regimen mean / contrast | the shipped untargeted cross-fit recursion and stitch of `_fit_regimen_crossfit` (`S longitudinal/sequential.py:5708`), up to but not including the per-node `_fluctuate_node` loop (`:5920-5967`) | `ComposedRepresenter` declared cumulatively from the bounded cumulative mechanism (`Mechanism.cumulative`, `S longitudinal/sequential.py:447`): `omega_observed[j]` = the node's `clever` (`numerator / cumulative[:, t-1]`), stage factor `alpha_t = 1(followed at t) Gbar_{t-1}/Gbar_t` recorded as derived | `m_t(W,f) = f(C_t=0, d_t(H_t), H_t)` on node `t`'s at-risk rows |

The regression phase is the shipped code because direct Riesz learning replaces the representer,
not the outcome regression (roadmap purpose). The analytic representer calls the shipped builders
on the same arrays, so parity tests the new targeting, curve, stacking, ordering and inference,
not the representer arithmetic. A custom `NestedFunctional` uses a generic regression phase
(`cross_fit_predictions`, `S estimators/_nuisance.py:1139`) with its declared learner and rows.

### 3.5 Folds

One `SplitPlan` (`S learners/crossfit.py:526`) per draw, shared by regressions and representers;
`validate` (`:964`) and `check_integrity` (`:1082`) gate a supplied plan (coverage, disjointness,
grouping, cluster integrity, row fingerprint, `missing_training_support` at `:1045` per stage's at
risk rows). Learner tuning (Super Learner CV, the `c1` CV) stays inside the outer training fold.
Repeats are positional draws as in the shipped engines; the report is the coordinatewise median
with `_median_adjusted_variance` (`S inference/influence.py:2992`), each draw keeps its repeat id,
and `covariance()` and any operation needing one draw's joint object refuse through
`refuse_after_repeats` (`S exceptions.py:332`) when `repeats > 1`.

## 4. Tests

New exact laws: `tests/discrete_law_riesz_nested.py`, a finite-support three-node law (baseline
`W` with 3 levels, binary `A_t`, binary `L_t`, censoring at nodes 2 and 3, binary `Y`) whose stage
representers are nonconstant at every node and whose third node has a three-level treatment for the
categorical mutation; existing laws `tests/discrete_law.py`, `discrete_law_mar.py`,
`discrete_law_multi.py`, `discrete_law_shift.py`, `discrete_law_policy_point.py`,
`discrete_law_longitudinal*.py` for single-stage and two-stage cells. "Floor" below is a named
absolute floor (`RIESZ_FLOOR = 1e-10`); every mutation must move its statistic by at least `1e3`
times the floor.

### 4.1 Exact-law instruments (`tests/unit/test_riesz_exact.py`)

| test | what | nonzero witness or mutation |
| --- | --- | --- |
| T-GATEAUX | for each catalog functional (mean, ATE, RR, OR, MAR, MTP, static, dynamic, contrast) and the 2- and 3-stage laws, the stored-array curve at oracle nuisances equals the numerical Gateaux derivative to `rtol=1e-8` | flipped sign of one stage's residual term fails |
| T-REMAINDER | with both regression and representer errors nonzero at every stage, `Psi(P*) - Psi_0 + P_0 D(P*)` equals the storage-order remainder of 2.7 to `rtol=1e-12` | reversed storage, prefix-in-storage (reversed) product, all-starred product (`prod alpha_star`), and observed-state plug-in each break the identity by more than the floor (T-ORDER, T-STAR) |
| T-UNION | regression wrong, representer right; regression right, representer wrong: bias zero at the truth for each functional | both wrong: bias nonzero |
| T-DMAP | population minimum-distance with a saturated dictionary (`G rho = M`, unpenalized) returns `alpha_0` and `alpha_star_0` to `1e-12` for every stage map | `m` evaluated at the observed state returns a different `alpha`; `cell_j` dropped changes MAR `alpha` off `C=1` |
| T-SIGN | ATE with arm 0's representer sign flipped | curve mean and score move off zero |
| T-MASK | MAR law with observation depending on `A` and `W`: unobserved rows receive `P*` (the plug-in update) and contribute no residual | zeroing the plug-in update on `C=0` rows moves `psi*`; summing the score over `C=0` rows with `Y=0` moves `eps` |
| T-CF | intervention state at the wrong arm / unshifted dose / wrong dynamic history (`L_{t-1}` for `L_t`) | each moves `psi` at the truth |
| T-CAT | third-arm categorical node: arm 2 mapped to arm 1's representer | fails Gateaux and remainder |
| T-CENS | treatment and censoring components multiply; product with the censoring factor dropped | fails |

### 4.2 Analytic parity (`tests/unit/test_riesz_parity.py`)

Parity means equality, per parameter, of targeted observed and plug-in predictions, the influence
curve, SE, interval and p-value, on finite-sample fits with nonzero `epsilon` (a test asserts
`|eps| > 1e-4` at every stage). Equality is `np.array_equal` where the Riesz path calls the same
functions on the same arrays; the curve is summed in the shipped association
(`w * (h * residual + prediction - psi)`, `S inference/influence.py:3384-3393`; time-ascending sum
for longitudinal, `S longitudinal/sequential.py:4742-4747`). A step that cannot reproduce the
association falls back to `rtol=1e-14` with the floor, recorded in the test.

| test | Riesz configuration | shipped engine (normalized) |
| --- | --- | --- |
| T-PAR-P | analytic, covariate; ATE, 3-arm means, RR, OR; cross-fit and single fit; Hájek weights; clusters | `TMLE` default (`target_weights=False`), same learners, folds, seeds |
| T-PAR-PW | analytic, weighted | `TMLE(target_weights=True)` |
| T-PAR-MAR | analytic, covariate | `TMLE` with `missingness` |
| T-PAR-MTP | analytic, covariate; two shifts (joint columns) | point MTP TMLE (`mtp_submodel`) |
| T-PAR-L | analytic, `submodel="weighted"`; static, dynamic, contrast, censoring, cross-fit | `LTMLE` cross-fit default. Normalization: stored stage `j` = node `J-j`; `omega_observed[j]` = `clever`; `R_j` = `fitted_on`; the weighted form's regressor `sign(omega) = 1` and weight `w omega` equal `_fluctuate_node`'s intercept and `loss_weights` |
| T-PAR-LC | analytic, covariate (default) vs `LTMLE` | targeted predictions **differ** by more than the floor when `eps != 0`, both score equations solve, and point estimates agree to `O(1/n)` on the law (D15 witness) |

### 4.3 Direct-fit instruments (`tests/unit/test_riesz_direct.py`)

| test | what |
| --- | --- |
| T-DIRECT | coordinate descent matches a reference solve of the same penalized quadratic (`scipy.optimize` on the dual or a cvxpy-free projected solve) to `1e-8`; `b^low` Gram invertible (D13); KKT residual below tolerance |
| T-LOSS | held-out Riesz loss at `rho-hat` is below the loss at `rho = 0` and at the `b^low` initialisation on a law with nonconstant `alpha_0`; mutation: `M` from shuffled rows gives no improvement and the diagnostic flags it |
| T-HELD | held-out moment `max_k |mean_held (b_k(X*) - alpha-hat b_k(X))| / sd` below a declared bound; mutation: a representer of a different functional (wrong arm) fails |
| T-SAMEFOLD | spy: row `i`'s `alpha` and `alpha_star` come from one `rho`, that of `fold(i)` |
| T-LEAK | spies on regression, representer and `c1`-CV fits record training rows: no fit predicting row `i` saw row `i`, inner CV folds lie inside the outer training fold (D12) |
| T-NOPROP | a direct fit calls no treatment, censoring or missingness learner and builds no `Propensity` (spy on `fit_nuisances`' mechanism half; `UnfittedPropensity`, `S estimators/_nuisance.py:358`, is the precedent); declaring one raises R-D3 |
| T-PROV | stored `rho`, ECDF knots and dictionary reproduce `alpha`, `alpha_star` bit for bit after save/load (`evaluate_stored_representer`) |
| T-TAIL | extreme-representer diagnostic: on laws with shrinking overlap, max `|alpha|`, the 99th percentile, Kish ESS share of `omega` and leverage move monotonically and the declared flag fires at the severe law and not at the moderate one; mutation: diagnostic computed from `alpha_star` alone misses an observed-state tail |
| T-DICT | `dictionary_kind` is `sieve` / `saturated` / `fixed` per 2.4 and the status `riesz_fixed_dictionary_plugin` withholds the interval for `fixed` only |
| T-RATE | on a smooth law, held-out `||alpha-hat - alpha_0||` falls with `n` across three sizes (unit-scale, seeded, deterministic) |

### 4.4 Discrepancy tests

| test | assertion |
| --- | --- |
| T-D1 | a 2-stage functional's outermost stage has a representer and the innermost residual carries the full product; paper index recorded |
| T-D2 | every stage records `eps`; skipping stage 0's fluctuation leaves its score above tolerance (mutation) |
| T-D5 | on a fit with `eps != 0`, reported SE equals the targeted-curve SE and differs from the untargeted-curve SE by more than the floor |
| T-D6 | default submodel is covariate; on the MTP law the weighted form's targeted plug-in differs from the covariate form's |
| T-D7 | `ProvidedRepresenter` without `alpha_star` raises R-P1 before any learner |
| T-D8 | zero, non-finite and rootless directions raise `CleverlyError` naming member and stage |
| T-D9 | one `eps` per stage group on unequal folds (sizes 50, 150, 300); a per-fold `eps` mutation differs |
| T-D10 | the direct support row's condition text names CNS Assumption 7 |

### 4.5 Folds, repeats, persistence, refusals

- T-FOLDS: supplied plans with overlap, a missing row, a split cluster, a wrong fingerprint, or a
  stage with no training support raise before any learner.
- T-UNEQUAL: on folds of sizes 50, 150, 300 the estimate is the weighted row mean of `P*`, not the
  mean of fold means (an equal-fold-average mutation differs).
- T-REPEATS: `repeats=3` reports marginal medians and `_median_adjusted_variance`; repeat ids kept;
  `covariance()` refuses; a contrast is the median of per-draw contrasts.
- T-PERSIST: round trip compares every artifact, score, diagnostic, estimate, curve, metadata
  record and cached assessment; load errors when `alpha_star`, stage order, `storage`, a component
  or a product is removed or reordered, or when an artifact type is outside the allowlist (6.6).
- T-REF: every refusal of 1.3 raised pre-fit with its exact record (spy: no learner constructed);
  `tests/unit/test_refusal_codes.py` sees the roadmap ids.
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
observed-state plug-in, all-starred) to fail.

## 5. Studies

### 5.1 Shared design

- Python studies gate the PR; the RieszCML phase is `pending_reference` and never blocks.
- Calibration cells use `Margins` defaults (`calibration_se_ratio = (0.93, 1.07)`,
  `calibration_coverage = (0.92, 0.98)`, 99% intervals; `tests/studies/evidence/registry.py:25-67`).
  Pass probability per row under perfect calibration, from the guide's rule with SD inflation
  `c = 1.07` fitted to its published points (0.95 at R = 2,400), times the exact coverage-band
  probability (1.000 at R >= 2,800):

  | R | row | family, K = 3 | K = 4 | K = 6 |
  | --- | --- | --- | --- | --- |
  | 2,400 | 0.949 | 0.856 | 0.812 | 0.732 |
  | 2,800 | 0.980 | 0.940 | 0.921 | 0.884 |
  | 3,200 | 0.992 | 0.977 | 0.969 | 0.954 |

  Every gated study uses **R = 3,200**, the smallest multiple of 400 with family-wise pass
  probability at least 0.95 for its calibration family (arm-pooled rule; products are conservative
  because rows share fits). The design test recomputes these numbers and fails below 0.95.
- Bias cells: standardized bias within 0.25 SD; at R = 3,200 the 99% CI half-width is 0.046 SD.
  Coverage-floor cells: exact 99% lower bound at least 0.90; at true 0.95 it is about 0.940.
- Controls are their own scenarios with distinct named seed streams. Truths are exact (finite
  enumeration times 64-point Gauss-Legendre quadrature in each continuous coordinate, two
  independent routes in the design test).
- Learners are declared: correct and misspecified parametric GLMs, and one flexible but cheap
  consistent learner `FLEX` = logistic (or linear) regression on tensor cubic B-splines with
  `k(n) = max(3, floor(n^{1/5}) + 1)` knots and fixed L2 penalty, which is consistent and slower
  than root-n. No default Super Learner (90 s per fit at n = 2,000, measured).
- Red-cell reading, declared before each run: guide/studies.md "Red cells" verbatim. A calibration
  row is a finite-sample red only if its SE-ratio 99% interval contains 1, its coverage is
  consistent with 0.95, and the diagnosis finds no defect; it then goes to `reporting` with an owner
  row. Any other red is a defect suspect. A control that passes is a defect in the study.
- Family placement: a new caption "Riesz TMLE" in `method-evidence/index.md`, by rule 4 (estimator
  family), with the rule's list extended in `method-benchmarking.md` (L688+).
- Per-fit costs used below, single thread: analytic point 0.2 s (measured 0.08-0.21 s at
  n = 2,000-4,000, GLM learners, 10 folds); direct point 0.8 s (420 minimum-distance solves of
  `p` about 30-60 per arm); longitudinal analytic 1.5 s, direct 3 s; budgets double the estimate.

### 5.2 `riesz-point`: point means and ATE under both union-model halves (gated)

- **Law PL.** `W1, W2 ~ U(-1,1)`, `W3 ~ Bern(0.5)`;
  `g(W) = expit(0.3 + 0.9 W1 - 0.7 W2 + 0.8 W1 W2 + 0.3 W3)` (g in about `[0.11, 0.90]`);
  `Y ~ Bern(expit(-0.4 + 0.8 A + 0.7 W1 + 0.9 W2^2 - 0.7 A W2 + 0.4 W3))`. The design test may tune
  the interaction coefficients, before the declaration, so that the both-wrong limit bias
  `E[(alpha-bar - alpha_0)(Q-bar - Q_0)]` is at least 0.6 SD at n = 4,000 (computed exactly by
  quadrature-weighted projections).
- **Estimands:** `ey1, ey0, ate, rr, or`.
- **Ladder:** n = 500, 1,000, 2,000, 4,000 (scenarios `pl_n<size>`); smallest rung has about 55
  treated rows per fold at g's floor, enough for the GLMs and for a 20-60-column dictionary.
- **Arms and gates** (each a cell):

  | cell | Q | representer | gate | failure it targets |
  | --- | --- | --- | --- | --- |
  | A-both | correct GLM | analytic, correct GLM `g` | calibration at n = 2,000 (`ate`, `rr`); bias all rungs >= 1,000 | wrong targeting or curve |
  | A-Qwrong | main terms | analytic correct `g` | bias (n >= 1,000); coverage floor | union half 1 |
  | A-gwrong | correct | analytic main-terms `g` | bias (n >= 1,000) | union half 2 |
  | D-both | correct GLM | direct sieve | calibration at n = 2,000 (`ate`, `rr`); bias | direct representer or moment map |
  | D-Qwrong | main terms | direct sieve | bias; coverage floor | union half 1, direct |
  | D-alphawrong | correct | direct, fixed main-terms dictionary (status withholds interval) | bias only | union half 2, direct (CNS (2.6)) |
  | C-bothwrong-A, C-bothwrong-D | main terms | main-terms `g` / fixed dictionary | must **fail** bias at n = 4,000 | an inert bias gate |
  | C-invalid | correct | analytic | plug-in-only SE (variance of `P*(1) - P*(0)`) must **fail** calibration | an inert calibration gate |

- **Calibration family** K = 4 rows: pass probability 0.969 at R = 3,200.
- **Control power:** both-wrong standardized bias >= 0.6 by design gives 99% CI lower bound
  >= 0.55 > 0.25: power about 1. Plug-in-only SE ratio is about 0.3-0.6 on PL (design test
  computes it exactly from the efficient variance): power about 1.
- **Comparator:** RieszCML 892c9b0 on A-both at n = 2,000, same realized rows, supplied
  out-of-fold predictions and folds, `fluctuation_method="covariate"`, logistic, bounds matched;
  kind "matching implementation" for point estimates; SE excluded (D5). Pending until the local R
  run.
- **Budget:** 9 cells (8 fitting) x 4 rungs (relative cost 3.8 at the n = 2,000 rate) at 0.2 s
  analytic, 0.8 s direct: about 15 s per replicate, 13 CPU-h; **budget 30 CPU-h**. R phase: about
  1 CPU-h, local.

### 5.3 `riesz-direct`: direct consistency and coverage (gated)

- **Laws.** DL-point: as PL with `g` adding `0.6 sin(pi W1)` and `Q` adding `0.6 W1 W2`; DL-mar: DL-point
  plus `C ~ Bern(expit(1.2 - 0.6 A + 0.5 W2))`; DL-mtp: `A | W ~ N(0.5 W1 - 0.4 W2, 1)`, additive
  shift `d(a,w) = a + 0.5`, `Y = 1 + A + W1 - 0.5 W2^2 + 0.3 A W1 + N(0,1)`, identity fluctuation
  (closed-form Gaussian density ratio `alpha_0`). Outcome learner `FLEX` throughout.
- **Estimands:** DL-point `ate`; DL-mar `ate`; DL-mtp policy mean.
- **Ladder:** n = 1,000, 2,000, 4,000.
- **Cells:** D-sieve on each law: calibration at n = 4,000 (K = 3 rows: pass probability 0.977);
  bias at every rung; representer-rate cell: slope of log held-out `||alpha-hat - alpha_0||`
  against log n over the three rungs, gate: 99% upper bound below -0.125 (a predeclared slower
  rate, `n^{-1/8}`, excluded); root-n spread slope cell (existing harness statistic).
- **Linear-remainder control** C-fixed (reporting): DL-point with the fixed main-terms dictionary,
  `FLEX` outcome (consistent, slow). The driver reads the stored curve to compute the would-be
  interval (study-only access). Declared expected reading: standardized bias grows with n and
  calibration fails at n = 4,000. Power: the design test runs a 200-draw pilot on a disjoint seed
  stream before the declaration and requires the projected standardized bias at n = 4,000 to be
  at least 0.5 (else the law's shared `W1 W2` term is strengthened before declaration). This cell
  is the guide's "non-H1 law with an estimated index" analogue for `A_n`.
- **Control** C-invalid on DL-point (plug-in-only SE) must fail calibration.
- **Comparator:** none exists for a direct minimum-distance representer in a TMLE; the record
  states the absence and the instruments that replace it (4.3).
- **Budget:** regression phase fitted once per replicate and law and reused by the D-sieve and
  C-fixed representers (driver entry point on the engine); about 9 law-rungs x 1.5 s plus controls,
  about 14 s per replicate, 12 CPU-h; **budget 30 CPU-h**.

### 5.4 `riesz-regimen`: static and dynamic regimen means (gated)

- **Law RL** (two nodes, censoring): `W ~ U(-1,1)`; `A1 | W ~ Bern(expit(0.2 + 0.8 W))`;
  `L1 | A1, W ~ Bern(expit(-0.3 + 0.7 A1 + 0.6 W))`; `C2 | ... ~ Bern(expit(-2.2 + 0.4 L1 - 0.3 A1))`;
  `A2 | ... ~ Bern(expit(-0.2 + 0.9 L1 + 0.5 A1 - 0.4 W))`;
  `Y ~ Bern(expit(-0.5 + 0.6 A1 + 0.8 A2 + 0.7 L1 + 0.5 W - 0.4 A2 L1))`. Truth by enumeration
  over `(A1, L1, C2, A2)` and quadrature over `W`.
- **Regimens:** static `(1,1)`, `(0,0)`; dynamic `d1 = 1(W > 0)`, `d2 = L1`. Estimands: the three
  means and the contrast `(1,1) - (0,0)`.
- **Ladder:** n = 1,000, 2,000, 4,000; at n = 1,000 the `(0,0)` followers at node 2 number about
  150 uncensored, enough for per-fold GLMs.
- **Cells:** analytic covariate (correct GLMs) and direct sieve (correct Q GLMs): calibration at
  n = 2,000 on `(1,1)` mean, dynamic mean, contrast for each strategy, K = 6, pass probability
  0.954; bias at every rung. C-invalid: plug-in-only SE must fail calibration.
- **Comparator:** RieszCML 892c9b0 two-stage composed curve on the analytic static `(1,1)` cell,
  pending, local. The shipped LTMLE parity is exact (T-PAR-L) and not repeated here.
- **Budget:** 3 rungs (relative cost 3.5) x (1.5 + 3) s + controls: about 18 s per replicate,
  16 CPU-h; **budget 35 CPU-h**.

### 5.5 `riesz-weak-overlap`: weak overlap with thresholds fixed before the final run (gated)

- **Law WO:** PL with the `g` linear predictor scaled by `s in {1, 1.8, 2.6}` (moderate, weak,
  severe; true `g` reaches about 0.10, 0.03, 0.01). n = 2,000.
- **Arms:** analytic (shipped default `g` bounds), direct sieve.
- **Pilot:** 200 draws per rung on the seed stream `riesz-weak-overlap-pilot`, disjoint from the
  declared stream, fixes the extreme-representer thresholds (max `|alpha|` relative to its median,
  share of `|alpha| > 20`, Kish ESS share of `omega`) and is committed with the declaration. The
  thresholds and margins are frozen in the declaration commit before the final run.
- **Gates:** diagnostic response: firing rate's exact 99% lower bound >= 0.80 at severe and upper
  bound <= 0.10 at moderate, both arms; coverage floor at moderate, both arms. Weak and severe
  rungs report bias, coverage and SE ratio under `reporting` cells (red allowed and narrated only
  after 3,200 draws). Pass probability of the gates: about 1 when the pilot rates are at least
  0.95 and at most 0.02 (design test computes it from the pilot).
- **Budget:** 3 x 2 x about 0.5 s x 3,200 = 2.7 CPU-h plus pilot; **budget 8 CPU-h**.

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

### 5.7 Totals and placement

| study | gated rows | R | budget (CPU-h) | where (provisional) |
| --- | --- | --- | --- | --- |
| `riesz-point` | 4 calibration, bias and coverage cells, 3 controls | 3,200 | 30 | cloud, 1 runner (about 8.5 h wall) |
| `riesz-direct` | 3 calibration, bias, rate, 2 controls | 3,200 | 30 | cloud, 1 runner |
| `riesz-regimen` | 6 calibration, bias, 1 control | 3,200 | 35 | cloud, 1 runner (about 10 h) |
| `riesz-weak-overlap` | diagnostic response, coverage floor, reporting | 3,200 | 8 | cloud, with `riesz-point` |
| RieszCML phases | pending comparator | 3,200 | 4 | local queue, after every merge-gating Python item |

Python total 103 CPU-h. Cloud estimate: about 10 h wall on three runners plus setup; local
estimate: 103/16 = 6.5 h plus the queue wait. The row thread re-estimates from the smoke rates and
the queue backlog in each brief (guide/studies.md "Where a study runs"); drivers take `--shard` so
no runner's share exceeds 24 h.

## 6. Plots and assessment

### 6.1 Added elements (sweep and matrix)

- Result class `RieszResult`; fitted method `riesz/riesz_tmle`; engine `riesz_tmle`; target
  families: none new (the catalog's estimands are registered targets); estimands: none new; support
  values: `representer` x4, `submodel` x2, `dictionary` x4; status `riesz_fixed_dictionary_plugin`.
- `KINDS` (`tests/unit/_capability_sweep_support.py:3199`): `riesz:analytic-ate`,
  `riesz:direct-ate`, `riesz:direct-rr`, `riesz:analytic-mar`, `riesz:direct-mar`,
  `riesz:analytic-mtp`, `riesz:direct-mtp`, `riesz:analytic-regimen-weighted`,
  `riesz:direct-regimen-dynamic`, `riesz:direct-contrast`, `riesz:direct-fixed-dictionary`,
  `riesz:provided-ate`, `riesz:custom-two-stage`, `riesz:direct-repeats`,
  `riesz:analytic-clustered`, each with its `must_run` rows from 6.2. No `UNSWEPT` exemption.
- Plot matrix (`tests/unit/test_plotting_result_matrix.py`, `FAMILIES` line 419, `EXPECTED` 593):
  families `riesz_point_analytic`, `riesz_point_direct`, `riesz_regimen_direct`, with `EXPECTED`
  per 6.3.

### 6.2 Refutation, validation and sensitivity (family `riesz`)

"Refit" operations run `RieszResult.refit()` on changed data with the stored configuration
(`refit_nuisances=True`). The implementer confirms each one reads only `refit()` and stored arrays;
one that reads an engine-private artifact of `TMLEResult` or `LongitudinalResult` instead is
refused with R2 and the table is amended in remediation.

| operation | analytic | direct | test |
| --- | --- | --- | --- |
| `score_equations` (`score_check`) | supported, from stored stage arrays | supported | sweep must_run; T-D2 |
| `nuisance_models` / `nuisance_diagnostics` | supported: regression losses, mechanism report | supported: regression losses, representer loss, balance, tails, leverage, regularization path, `c1`; no mechanism | sweep; T-NOPROP |
| `corrections` (`correction_check`) | supported (curve mean, stage scores) | supported | sweep |
| `support` | supported | supported | sweep |
| `truncation_curve` | refused IMPLEMENTATION_GAP, R2: "a bound sweep through the Riesz contract needs the representer rebuilt at each bound and its own replay test." | refused INVALID_DECLARATION: "a direct representer has no mechanism bound to vary." | T-REF |
| `planned_refits` | supported | supported | sweep |
| refute `placebo`, `random_common_cause`, `subset`, `negative_control_outcome`, `bootstrap_stability`, `future_treatment` (longitudinal) | supported by refit | supported by refit | sweep must_run |
| refute `dummy_outcome`, `simulated_outcome`, `plasmode` | refused IMPLEMENTATION_GAP, R2: "generated-outcome refutations read an outcome process from the point or longitudinal engine's artifacts, and the Riesz result's adapter is not built." | same | T-REF |
| refute `bootstrap_measurement_error` | refused, R2 (R-O1 text) | same | T-REF |
| `evalue`, `evalue_from_rr` | supported (reads estimate and interval) | supported; refused under the withholding status by the existing no-interval rule | sweep |
| `omitted_variable_bounds`, `robustness_value`, `contour_data`, `benchmark`, `sensitivity_elements`, `tipping_gamma` | supported for point arm means and linear contrasts with `nu2_estimator="doubly_robust"`, where `nu^2 = mean(2 m(W,alpha) - alpha^2)` and `m(W, alpha)` is the stored `alpha_star` combination; plug-in `nu^2` as for TMLE (F26 rule) | doubly robust only; plug-in refused INVALID_DECLARATION "the plug-in second moment reads a fitted mechanism, and a direct fit has none."; longitudinal keeps the F16 refusal | `tests/unit/test_riesz_sensitivity.py` (Riesz identity on an exact law) |
| `missingness_tilt` | refused, R2: "the tilt retargets the missingness mechanism, and the Riesz adapter for it is not built." | refused INVALID_DECLARATION (no missingness model) | T-REF |
| `marginal_sensitivity_bounds` | refused, R2 | refused INVALID_DECLARATION (no propensity) | T-REF |
| `simulated_confounding` | refused, R2 | refused, R2 | T-REF |
| `positivity_report` | supported (stored mechanism) | refused API_REDIRECTION: "a direct fit has no propensity; read the representer tails in nuisance_models()." | sweep; T-NOPROP |
| `covariate_balance` | supported, representer-weighted (CNS (3.9) balancing form) | supported, same | sweep |

### 6.3 Public plots (`cleverly.plotting`)

| plot | decision | reason |
| --- | --- | --- |
| `forest` | supported | estimates and intervals |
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
covariate submodel; analytic with correct parametric nuisances as studied; direct with the sieve)
for the estimands of 5.2-5.5. Analytic fits whose parity with a shipped engine is exact (point
covariate = `TMLE` default; point weighted = `TMLE(target_weights=True)`; longitudinal weighted =
`LTMLE`) take the shipped engine's row for the same key, because the fits are identical (T-PAR-*).
Everything else that ships is experimental with its reason: provided, custom, saturated,
weighted with a direct representer, clusters and weights on direct fits, repeats on direct fits,
MTP with a missing outcome under direct. `riesz_fixed_dictionary_plugin` withholds.

### 6.5 Diagnostics

Default cheap validation (computed at fit, stored): stage scores, curve mean, direct objective
improvement and held-out moments, representer tails and leverage, regression loss, fold and
provenance integrity. Analytic fits add mechanisms and truncation share; direct fits add
representer loss, balance, tails, leverage, regularization (`c1`, `r_L`, active set); composed fits
add components and products. Direct fits never construct a `Propensity`; the diagnostic code has
no path from a representer to a mechanism (T-NOPROP).

### 6.6 Persistence

`RieszResult` saves through `cleverly.estimators.serialize` (cloudpickle; version warning unchanged,
`S _saved_version.py`). `_validate_loaded()` runs after unpickling and raises `CleverlyError` when:
a stage lacks `alpha_star` or any declared array; `storage != "innermost_first"`; stage names or
paper indices are out of order; recomputed `omega_observed`/`omega_plugin` from stored components
differ from the stored products beyond `rtol=1e-12`; the recomputed curve mean or a stage score
differs from the stored one; or the artifact tree contains a type outside the allowlist
(numpy arrays and scalars, builtins, the `cleverly.riesz` artifact classes, and the result classes
and records it embeds). This is a validity check on the current format, not migration code: it
reads no old format and backfills nothing. Custom callables are stored descriptively and marked
non-reconstructible; cache-only operations stay available when stored predictions suffice. A
library-wide restricted unpickler is out of scope (cloudpickle is the shipped contract for every
result).

## 7. Docs

### 7.1 Pages

| page | change |
| --- | --- |
| `docs/technical-reference/riesz-tmle.md` (new) | estimand table, storage order, Algorithm 1 in storage order, direct learner and dictionary, Assumption 1 table, linear-remainder verdict, catalog and refusals (linking `scope-and-refusals.md`), discrepancy table D1-D17, evidence |
| `docs/technical-reference/index.md` | implementation matrix rows for the four studies |
| `docs/technical-reference/method-evidence/` | four study pages, `validation-grid.md` rows, `index.md` new "Riesz TMLE" caption |
| `docs/technical-reference/evidence.md` | instrument rows per (estimand, `riesz_tmle`) in both directions (`tests/unit/test_registry.py` `TestEvidenceManifest`) |
| `docs/technical-reference/scope-and-refusals.md` | line 790 and the refusal table: new records |
| `docs/technical-reference/inference.md` | `riesz_fixed_dictionary_plugin` |
| `docs/technical-reference/validation-methods.md` | doubly robust `nu^2` on Riesz fits |
| `docs/technical-reference/natural-extension-verdicts.md` | verdicts: direct MTP and MAR stages, nested direct stage-wise learning (chain rule over fixed stages), weighted submodel |
| `docs/user-guide/capabilities.md:146-147` | `riesz_tmle` available for the catalog, with its plain-words purpose and a link |
| `docs/architecture-invariants.md` | line 209 (Riesz now implemented for the catalog); new invariants: innermost-first storage, `omega_plugin` construction, direct fits fit no mechanism, post-load validation; line 201 unchanged (still true for `ConditionalContrast`) |
| `docs/development/method-benchmarking.md` | rule 4 family list gains Riesz TMLE |
| `docs/references.md:2060-2082` | Balkus v2 locators; CNS arXiv v5 locators marked "published numbering unchecked"; RieszCML 892c9b0 |
| `tests/prose-report.md` | refreshed by `python -m tests.prose --update` |

### 7.2 Roadmap edit

R1 leaves `docs/roadmap.md` (the section at lines 1893-2058 and its table row at line 171) and joins
`docs/roadmap-delivered.md`. R2 stays; its row's "depends on" reads "the delivered Riesz engine and a
target-specific derivation", and its section lists the R1-deferred items each R2-tagged refusal
names: ATT/ATC, natural course and attributable targets, stochastic regimens, MSM projections,
controlled direct effects, survival and competing risks, dose-response, single-fold longitudinal
and in-sample direct fits, direct cumulative representers, bootstrap, fold evaluation and
targeting, independent nuisance folds, truncation curves, generated-outcome and simulated
confounding refutations, missingness tilt and marginal sensitivity bounds. The tier legend's
"4 | one engine for the Riesz representer of later targets" becomes "4 | Riesz catalog expansion".

## 8. Order of work and dependencies

### 8.1 Commits (one PR, no commit merges alone)

| commit | contents | gate before the next |
| --- | --- | --- |
| C1 | contracts, method class, availability records and every refusal of 1.3, support/status scaffolding | T-REF, fast suite |
| C2 | analytic single stage: mean, ATE, RR, OR, MTP; targeting; curve; stacking | T-PAR-P, T-PAR-PW, T-PAR-MTP, T-GATEAUX/T-REMAINDER single stage |
| C3 | direct single stage: dictionary, minimum distance, diagnostics | 4.3, T-D7-T-D10 |
| C4 | nested and missingness composition: `ComposedRepresenter`, generic custom recursion, MAR | T-PAR-MAR, 3-stage exact law, T-MASK, T-ORDER, T-STAR |
| C5 | longitudinal adapters, repeats, folds | T-PAR-L, T-PAR-LC, T-CAT, T-CENS, T-FOLDS, T-UNEQUAL, T-REPEATS |
| C6 | persistence, assessment, plots, docs, RieszCML fixture (pending), study records and results | T-PERSIST, sweep, plot matrix, `nox -s docs`, docs impact |

### 8.2 Branches and studies

- Row branch `claude/r1-riesz-engine` in cleverly-tmle holds C1-C6 and is the PR head.
- **Freeze 1** after C4: tag the commit `r1-freeze-1`; branch `r1-studies/point` from it adds the
  declarations of `riesz-point`, `riesz-direct`, `riesz-weak-overlap` (records, laws, design tests);
  design review, smoke, runs; runners push results to `r1-studies/<slug>-results`.
- **Freeze 2** after C5: `r1-studies/regimen` for `riesz-regimen`.
- C5 and C6 must not change a module that freeze-1 studies hash (checked with
  `git diff r1-freeze-1 -- <manifest module list>` and the engine modules on the point path); if
  one does with a result-determining change, the affected study reruns. C6 is result-neutral by
  construction (persistence, assessment, docs).
- Results branches merge into the row branch; the PR opens once the four Python studies are
  committed there and C6 is done (guide/process.md, "A row's path", step 7). The RieszCML phase
  follows in a later PR.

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
| Q1 | Default representer of `riesz_tmle`: direct or analytic? | Direct. The analytic estimator already is `method="tmle"`; a user choosing `riesz_tmle` wants the direct fit, and analytic is one argument away |
| Q2 | Should `submodel="weighted"` with a direct or provided representer be refused instead of experimental? | Experimental. It solves the same score and preserves bounds; only study coverage is missing |
| Q3 | Sieve knot schedule `max(2, floor(n_train^{1/5}))` and the pairwise products: keep, or let the design review tune before declaration? | Keep as the declared default; the design review may change it before the first declaration only, never after a run |
| Q4 | Offer a route that ships intervals for a fixed dictionary when the outcome learner is a GLM on the same basis (Assumption 1 literally)? | No in R1. The engine cannot verify it for an arbitrary learner; leave it to R2 with a test of the orthogonality |
| Q5 | "Unknown types fail allowlist decoding": is the post-load type walk enough, or does R1 owe a restricted unpickler? | The post-load walk. A restricted unpickler is a library-wide persistence change for every result class, not a Riesz contract |
| Q6 | Does R1 add a tutorial? | No. The capabilities page and the technical reference carry it; a tutorial is a separate docs item once R2 widens the catalog |
| Q7 | Should analytic fits inherit the shipped support row when parity is exact? | Yes. The arrays are identical (T-PAR-*), so separate evidence would measure the same numbers twice |
