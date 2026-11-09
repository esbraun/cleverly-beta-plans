# X90 plan: adaptive TMLE for a trial augmented with external data (rev 2.2)

## Rev 2.2

T1 found the rev 2.1 CV form unstable (X90-progress.md). The CV form now refits beta on the
training fold and targets it on the validation folds along one direction with a pooled epsilon
(SR(1) step 4(b), section 2.5 step 3), and both forms screen dictionary columns by external
and trial support (3.3). Theory is unchanged; T1 remeasures on scratch draws, and the T3 design
review covers the change.

## Rev 2.1

Resolves X90-plan-review-2.md (0 blockers, 2 majors, 7 minors, 4 nits; verdict amend then
implement, T1 and T2 may start). All adopted: X1 K5b replaced by the section-4 witness (5); X2
K2 unpenalized, criterion from sd(D_w) at P0 (5); n1 (2.5); n2, t1 (2.8); n3 quadrature breaks
(5); n4 family branches and namespace-enumerated test (3.5); n5 citation wording (0, 6); n6 B1y
law (5); n7 K3 fallback and positive control (5); t2 cv.glmnet weight normalization (sum to n)
and lambda_max in the comparator parity (5); t3 corrections and refute texts (3.5); t4 E1 is a
label test (5). No theory or scope change, so no third review; the T3 design review checks
section 5 again before any run.

Flexible learner (Eric 04:21-04:22Z: "doesn't have to be HAL... pick a best alternative flexible
learner that's compatible with cleverly"). Decision: no hapc wrapper in this row (the card closed on
"Docs only"). The flexible nuisance learner for X90's docs, example and the S6 cell is the shipped
`cleverly.SuperLearner` with a compact library: a spline GLM (`SplineTransformer` + logistic or
linear regression), a shallow regularized `HistGradientBoosting` (max_depth 3, learning_rate 0.05,
l2_regularization 1.0, early stopping off), and the lasso; `meta_learner="nnloglik"` for the
probability models and `clip` from `g_bounds`. Reason: the Super Learner's oracle inequality makes
it as good as its best candidate up to a log term, the boosted candidate covers the wiggly laws
where Karim (2026) saw GLM nuisances fail, the spline GLM keeps the probabilities calibrated at a
few thousand rows (AGENT-BRIEF "Coverage readings": a bare booster propensity is miscalibrated
below 10k rows), and it adds no dependency. The docs also say any scikit-learn-compatible learner
(XGBoost, LightGBM, a HAL wrapper) can be passed. The note below is kept for the record.

hapc (Eric 04:14Z; hapc-sources.md, plans PR #475): not wrapped in this row.
The source read says hapc fits as an optional nuisance learner and, through its kernel PC scores,
as a basis generator for `working_basis`; cleverly's lasso, refit, EIF and targeting stay. It has
no sample weights or offsets, wheels for 3.8-3.12 only, and pins numpy<2.3, so it cannot join
the `dev` extra and needs its own CI job (contributing.md, "Add an optional dependency").
`ate_hapc` is not a comparator (no coverage claim).

## Rev 2

Resolves X90-plan-review.md (rev 1: 2 blockers, 6 majors, 11 minors, 4 nits). Rev 1 is kept as
`_x90_plan_rev1.md`. All findings adopted; none rejected.

| finding | change | section |
| --- | --- | --- |
| B1 projection equals Psi on App B laws | product form of the projection bias; separating law E1 with a pre-declaration exact-law check of >= 3 SE; K2, K4 on E1; A2c/A2d relabelled | 2.3, 5 |
| B2 Psi_2 gate blind | heterogeneous-effect law H2 with |Psi - Psi_2| >= 3 SE; mutation K5; A3 row fixed | 5 |
| M1 rank-deficient dictionary | splines without a main term, indicators for few-valued covariates, pivoted QR, psi without the duplicated constant; full-rank unit test | 3.3, 4 |
| M2 V = 2, refit cap, refused replicates | n_folds >= 3 for the CV form; V = 5 declared; refused replicate = failed, reported; pilot refusal rate | 1, 5 |
| M3 family wiring | every family branch named, six diagnostic operations mapped, contract test, entry-point refusal test with a "point" mutation | 3.5 |
| M4 publication status, Karim (2026) | third source read requested 2026-11-05 04:10Z; citation and the F1 red reading follow it | 5, 6, 7 |
| M5 truth cost, fold transformers | quadrature truths on stored fold transformers; truth seconds in the budget | 3.3, 5 |
| M6 binomial without a cell | cell B1y | 5 |
| m1 | joint perturbations; exact slope-1 mutation | 4 |
| m2 | MAR wording | 2.8 |
| m3 | option refusals by allowlist | 3.3, 4 |
| m4 | method catalog and vocabulary | 3.3 |
| m5 | status registry fields, doc pages | 6 |
| m6 | K3 power from the SE ratio | 5 |
| m7 | efficiency contrast declared before the pilot | 5 |
| m8 | lasso scaling | 3.3 |
| m9 | psi constant duplicated | 3.3 |
| m10 | few external treated rows | 3.6 |
| m11 | p and pi per validation fold | 3.6 |
| N1 | gradient, not the restricted model's EIF | 2.4 |
| N2 | remainder terms in beta form | 2.5 |
| N3 | per-fold targeting attribution | 2.5 |
| N4 | stopping-rule difference named | 5 |

Third source read (plans PR #474, `64b14b43`; X90-sources.md "Third read"), applied in rev 2:
- M4 citation: the paper is published, *Journal of Causal Inference* 14(1):20240025,
  DOI 10.1515/jci-2024-0025 (online 2026-02-02); `docs/references.md:1136-1145` is right and the
  first read was wrong. The journal text was not readable, so the docs cite the DOI and give
  locators as "arXiv:2405.07186v2, Sec X" until the PDF is read. No references.md fix is needed.
- Karim (2026), arXiv:2607.02787v2: atmle as shipped (Algorithm 1, no App C) with main-terms GLM
  nuisances under selective (W-dependent) enrollment and a large wiggly bias covers 0.81 falling
  to 0.47 as n_total grows from 500 to 3,200 (about -13% bias); Super Learner nuisances restore
  0.91 to 0.94; more knots or a smaller lambda do not. Reading here: that failure is the rate
  condition (misspecified g, Pi, theta, Qt), not a selection term, so `form="pooled"` keeps the
  shown status. Its block jackknife is for the efficiency-gain ratio, not the ATE interval.
  Plan changes: (i) cell S6, a selective-enrollment, large-wiggly-bias law in the (b) frame, with
  the Super Learner nuisances of the "Flexible learner" note, gates Psi coverage for both forms; control K6, the same law with
  main-terms GLM nuisances, must under-cover (power computed); (ii) no interval for an efficiency
  gain over the trial-only fit is reported in code or docs, since nothing here derives one;
  (iii) F1's red reading is the brief's ordinary rule.

Superseded: rev 1 section 5 entirely; the rev 1 default dictionary of 3.3; the "n_folds of 2 or
more" refusal text. Because the study laws and scope changed, rev 2 goes to a second review.

Row: TRACKER row 39, tier 1 rank 4 (PRIORITIES.md). Thread: cloud if3miw ("Add adaptive TMLE for
trials with real-world data"). Base: cleverly-tmle main `b7e799cb`; the roadmap section lands with
PR #556 (branch `claude/project-thread-r45xys` @ `61508c0e`, owned by r45xys). Source read:
`X90-sources.md` (first-hand, local session, 2026-11-05), including its section "Second read
(implementation details)" (plans PR #473, `4df950aa`), which settles App C, the Pi step, the EIF
beta-components, atmle's Psi_2 and defaults, and ref [9] v2. "SR(k)" cites item k of that read.

Notation. O = (S, W, A, Y), plus Delta when outcomes can be missing. S = 1 trial, S = 0 external.
g(a | W) = P(A = a | W) on the pooled data; theta(W) = E(Y | W); Pi(s | W, A) = P(S = s | W, A);
Qt(W, A) = E(Y | W, A); Q(S, W, A) = E(Y | S, W, A); pi(W) = P(S = 1 | W) = sum_a g(a | W) Pi(1 | W, a);
p = P(S = 1). tau_A(W) = Qt(W, 1) - Qt(W, 0); tau_S(W, A) = Q(1, W, A) - Q(0, W, A).

## 0. Sources read

| source | locator | gives |
| --- | --- | --- |
| van der Laan, Qiu, Tarp, van der Laan, *J. Causal Inference* 14(1):20240025, DOI 10.1515/jci-2024-0025 (journal text not read); read as arXiv:2405.07186v2 | Sec 2.1-2.4 | data, SCM, A1-A3, Psi and Psi_2 |
| same | Sec 2.5, Lemma 1 | EIFs of Psi and Psi_2 in the model that restricts at most g(A given S, W) |
| same | Sec 3, Lemma 2 | Psi = Psi~ - Psi# |
| same | Sec 4.1, Lemmas 3-5 | working model for tau_A, R-loss, EIF of beta and of Psi~_w |
| same | Sec 5.1-5.4, Lemmas 6-8 | working model for tau_S, its loss, EIF of beta_S and of Psi#_w; final Psi_w |
| same | Sec 6, Theorem 1 | oracle-approximation, rate, Donsker, asymptotic normality and super-efficiency |
| same | Sec 7, Algorithm 1 | the estimator, the Pi targeting step, the Wald interval |
| same | App B | missing outcomes (IPCW), simulation designs |
| same | App C, Theorem 2 | adaptive CV-TMLE |
| `tq21/atmle` @ `845280889d2fb7d929adb494759b1588ab776f43` (MIT) | X90-sources.md section 8 | comparator; lasso over a basis, relaxed refit; both Psi and Psi_2 |
| L. van der Laan, Carone, Luedtke, M. van der Laan, arXiv:2307.12544**v2** (ref [9]; the X90 paper cites v1) | Thms 3, 5, 6 (Sec 4.2, 5.1, 5.2); Thm 10 (App E.3, E2-E7); Example 5 | general ADML theory; Thm 10 covers the post-lasso R-learner (the Psi~ step); no lasso-specific theorem; a fixed dictionary gives inference for the limiting-span projection only; Psi# is covered only by the general Thms 3, 5, 6 (SR(7)) |

This session read only X90-sources.md (arxiv.org is blocked in cloud) and did not read the atmle
repository (outside this session's repository scope). Every locator is the source read's. The
App A proof of Lemma 8 swaps tau(W, 0) and tau(W, 1) in its last line (SR(3)); this plan uses
the main-text form, which Algorithm 1 line 14 and atmle share.
**[derivation]** marks this plan's own steps; each is a standard step (chain rule, delta method,
M-estimation with orthogonal nuisances) and is checked by an exact-law test in section 4.

## 1. Scope

### Ships

1. A design `TrialWithExternalData(outcome, treatment, adjustment, source, trial=1, missingness=None)`
   (name open, question Q1). It declares the pooled data: `source` is the column that marks trial
   rows (value `trial`), A1 (randomization in the trial) and A2 (treatment positivity in the
   trial) are its identification claims, and A3 (`P(S = 1 given W) > 0`) is checked after the fit
   (section 3.6). Binary treatment only; gaussian and binomial outcomes.
2. An estimand `TrialATE(population=...)`, `population` in `{"pooled", "trial"}` and required
   (Q2). `"pooled"` is Psi (Sec 2.4): the trial's conditional effect averaged over the pooled
   covariates. `"trial"` is Psi_2: the same averaged over the trial's covariates, i.e. the trial
   ATE. Alias `ate`. Difference scale only.
3. A method `AdaptiveTMLEMethod`, name `"atmle"`, the only method available on the design:
   - `form="cv"` (default): the adaptive CV-TMLE of App C (Theorem 2).
   - `form="pooled"`: Algorithm 1 of Sec 7 (Theorem 1), kept for the comparator and for users who
     want the paper's main algorithm.
   - `working_basis`: a scikit-learn transformer that maps W to the dictionary phi(W). `None` takes
     the default dictionary of section 3.3. The bias model's dictionary over (W, A) is built from
     the same transformer (section 3.3).
   - `source_learner`: the learner for Pi; `None` takes `models.treatment_learner`, then the
     default library. `models.outcome_learner` fits theta and Qt, `models.treatment_learner`
     fits g, `models.missingness_learner` fits the observation mechanism.
4. A result family `AdaptiveTMLEResult` (assessment family `"augmented_trial"`) with `estimates`,
   `summary()`, `assess()`, `save()`/`cleverly.load()`, the selected working models per fold,
   and the nuisance diagnostics of section 3.6.
5. A new shown inference status `working_model_projection` (section 2.6).
6. External data with both arms, or controls only (detected from the data, recorded and printed;
   Q4). Missing outcomes through `missingness=` (App B; section 2.8).
7. Registered Python property studies (section 5), the pending atmle comparator, and docs
   (section 6). The roadmap section X90 leaves `docs/roadmap.md`.

### Refused before any fit, with text

| request | refusal text (RefusalReason) |
| --- | --- |
| `ATE()`, `ATT()`, `RiskRatio()`, any other estimand on the design | "A trial pooled with external data identifies the trial's effect, not a population effect of the external rows. Request TrialATE(population='pooled') or TrialATE(population='trial')." (DIFFERENT_ESTIMAND) |
| `TrialATE` on `PointTreatment` | "TrialATE needs the trial-membership column. Declare TrialWithExternalData(source=...)." (INVALID_DECLARATION) |
| a treatment with more than two levels, a continuous or vector treatment | "Adaptive TMLE for a trial with external data is derived for a binary treatment (arXiv:2405.07186v2, Sec 2)." (IMPLEMENTATION_GAP, roadmap F39) |
| ratio scales | "Only the difference scale is derived; the source gives no working model for a ratio." (IMPLEMENTATION_GAP, roadmap F39) |
| `weights=`, `cluster=`, `strata=`, `intermediate=`, `treatment_missingness=` (no such fields on the design; listed so the docs page names them) | not accepted by the design; the scope page says no source derives them |
| `CrossFitting(repeats > 1)` | "No source combines adaptive working-model fits across repeated splits; a median of fits with different working models has no derived variance." (INFERENCE_GAP) |
| `CrossFitting(enabled=False)` with `form="cv"` | "The adaptive CV-TMLE selects and targets each fold's working models on the other folds, so it needs folds; cross-fitting is off." Alternative: three or more folds, or form='pooled'. (INVALID_DECLARATION; `form="pooled"` with `enabled=False` fits one fold that trains on every row) |
| `n_folds < 3` with `form="cv"` (no `split_plan`) | "The adaptive CV-TMLE selects each fold's working model with nuisances that read neither that fold nor the row's own fold, which needs at least three folds. Use n_folds=3 or more, or form='pooled'." (INVALID_DECLARATION) |
| `stratify_by` other than `"none"` | the package's existing fold-strata refusal (`learners/crossfit.py:155`) |
| a trial with one arm, or no external rows | DataError at design/data time |
| every TMLE-only option (fluctuation, isotonic, stopping, step_bound, node_bounds, ratio, density_bins, outcome_by_arm, screening, survival_model, hazard_pooling, targeting_scheme, fold_evaluation) | one refusal per field naming the field: "adaptive TMLE fits no outcome fluctuation; <field> does not apply." (INVALID_DECLARATION) |

### Out of scope (not refused by a dedicated check, named on the scope page)

- A regular TMLE for Psi and the trial-only TMLE as methods on this design. Both are exact
  reductions of shipped estimators (section 2.7); the docs show them through `PointTreatment`,
  and the studies use them as comparators.
- The variant of Sec 5.4 end (regular TMLE for Psi~, A-TMLE for Psi# only), the working model
  learned on an independent study (App D, Theorem 3), meta-HAL and the discrete super learner over
  working models (App C/D), the `n_lambda` sequence targeting of atmle, and undersmoothing options.
- HAL (outside the repo, Eric 2026-11-05).

## 2. Theory

### 2.1 Identification

Under A1 and A2, E(Y_a given S = 1, W) = Q(1, W, a), so Psi^F = E_W[Q(1, W, 1) - Q(1, W, 0)] = Psi
and Psi^F_2 = Psi_2 (Sec 2.3-2.4). Psi also needs A3 for Q(1, W, a) to be defined on the pooled
support of W. Psi_2 needs only A2. Nothing is assumed about the external outcomes.

### 2.2 Decomposition (Lemma 2) **[derivation of the pointwise form]**

Q~ = Qt(W, a) = Pi(1 | W, a) Q(1, W, a) + Pi(0 | W, a) Q(0, W, a), so
Q(1, W, a) = Qt(W, a) + Pi(0 | W, a) tau_S(W, a) and

    tau_1(W) := Q(1, W, 1) - Q(1, W, 0) = tau_A(W) - tau#(W),
    tau#(W)  := Pi(0 | W, 0) tau_S(W, 0) - Pi(0 | W, 1) tau_S(W, 1).

Psi = E[tau_1(W)] = Psi~ - Psi#, Psi_2 = E[S tau_1(W)] / p. Controls only: Pi(0 | W, 1) = 0, so
tau# = Pi(0 | W, 0) tau_S(W, 0) and tau_S(W, 1) is neither identified nor needed.

### 2.3 Working models and projection parameters (Lemmas 3, 6)

Dictionary phi(W) in R^J (phi_0 = 1), bias dictionary psi(W, A) in R^K (psi_0 = 1, psi_1 = A).
For a selected index set (J* subset, containing 0; K* containing 0 and 1):

    beta_A = argmin E[(Y - theta(W) - (A - g(1 | W)) b'phi(W))^2] = I_A^{-1} E[g(1-g) phi tau_A],
             I_A = E[g(1 | W) g(0 | W) phi phi'],
    beta_S = argmin E[(Y - Qt(W, A) - (S - Pi(1 | W, A)) b'psi(W, A))^2]
           = I_S^{-1} E[Pi(1 | W, A) Pi(0 | W, A) psi tau_S],  I_S = E[Pi(1 - Pi) psi psi'],

    Psi_w   = E[beta_A'phi(W)] - E[Pi(0 | W, 0) beta_S'psi(W, 0) - Pi(0 | W, 1) beta_S'psi(W, 1)],
    Psi_2,w = E[S {beta_A'phi(W) - tau#_beta(W)}] / p.

When tau_A is in span(phi) and tau_S in span(psi), Psi_w = Psi and Psi_2,w = Psi_2. That is
sufficient, not necessary (rev 2, B1): with w = g(1 | W) g(0 | W),
Psi~_w - Psi~ = E[w (Proj_w tau_A - tau_A)(1/w - Proj_w(1/w))], a product of the tau_A error and
the error of the representer 1/w, and Psi#_w - Psi# has the same form with its own representer
(the shape of ref [9] v2 Theorem 4, SR(7)). So the projection equals Psi whenever either factor
lies in the span. When g(1 - g) and Pi(1 - Pi) are nearly constant, as on every App B law with S
independent of W, the representer is nearly in any span and the two truths coincide for any
dictionary; they separate only where the mechanisms vary steeply with the same covariates as the
bias. The contract page states this, and section 5 uses it.

### 2.4 Influence functions of the projection parameters

These are the nonparametric-model gradients and the estimators' influence functions. The model
that knows the trial randomization has a smaller tangent space, and D_w is not orthogonal to its
scores, so D_w is a gradient there and not that model's EIF (N1).

**[derivation]**, matched term by term against Lemmas 4, 5, 7, 8 as transcribed in SR(3): the
beta-components E[phi]'D_beta^A and sum_j D_beta,j^S {E[Pi(0|W,0) phi_j(W,0)] - E[Pi(0|W,1) phi_j(W,1)]}
and the Pi-component C (S - Pi), g pooled, are the forms below. Write
r_A = Y - theta - (A - g) beta_A'phi, r_S = Y - Qt - (S - Pi) beta_S'psi,
U_A = I_A^{-1} (A - g(1 | W)) phi(W) r_A (EIF of beta_A, Lemma 4), U_S = I_S^{-1} (S - Pi(1 | W, A)) psi(W, A) r_S
(Lemma 7), C(W, A) = A / g(1 | W) tau_S,b(W, 1) - (1 - A) / g(0 | W) tau_S,b(W, 0) with
tau_S,b = beta_S'psi, m_A = E[phi(W)], m_S = E[psi(W, 0) Pi(0 | W, 0) - psi(W, 1) Pi(0 | W, 1)].

    D_A  = beta_A'phi(W) - Psi~_w + m_A'U_A                                       (Lemma 5)
    D_#  = tau#_b(W) - Psi#_w + (S - Pi(1 | W, A)) C(W, A) + m_S'U_S              (Lemma 8)
    D_w  = D_A - D_#
    D_2  = S/p (beta_A'phi - tau#_b - Psi_2,w) + E[S phi]'/p U_A
           - pi(W)/p (S - Pi(1 | W, A)) C(W, A) - E[S {psi(W,0) Pi(0|W,0) - psi(W,1) Pi(0|W,1)}]'/p U_S

Why no g, theta, Qt or Pi term from the beta equations: each beta solves an R-loss equation that
is Neyman orthogonal in its nuisances. For beta_S, d/dPi of E[(S - Pi) psi (Y - Qt - (S - Pi) b'psi)]
is E[-psi r_S] + E[(S - Pi) psi b'psi] = 0, because E(r_S given W, A) = E[(S - Pi)(tau_S - b'psi) given W, A] = 0
and E(S - Pi given W, A) = 0; d/dQt is E[-(S - Pi) psi] = 0. The same holds for beta_A in (g, theta).
The (S - Pi) C term is the only Pi term: it is the derivative of E_W[Pi(0 | W, a) f(W, a)] in
the conditional law of S given (W, A), whose EIF is -I(A = a)/g(a | W) f(W, a)(S - Pi(1 | W, a)).
For Psi_2 the factor pi(W)/p appears because the W-average is over S = 1; the mean of the observed
S h(W) contributes S h(W) - E[S h(W)] and no Pi derivative. atmle's Psi_2 (SR(4)) uses the same
S/mean(S) weights, S-weighted beta-component means and the Pi-bar(W)/mean(S) factor. The paper
derives nothing for Psi_2, so Psi_2 ships as a natural extension (pointwise Lemma 2, chain rule,
delta method for the ratio), with this derivation and the comparator agreeing in form. pi(W) is
fitted directly on W with `source_learner`, as atmle fits Pi-bar; the same fit gives the A3
diagnostic of section 3.6.

### 2.5 Estimator, remainder and the linear-remainder verdict

Pi targeting, both forms. The paper states neither the submodel nor whether the step iterates,
and Algorithm 1 leaves the beta_S score unsolved after Pi moves (SR(2)). This plan takes the
logistic submodel logit Pi_e = logit Pi + e C with the log-likelihood loss of S, whose score at
e = 0 is C (S - Pi), the Pi-component of D_# (so it is the least favorable submodel for that
component), with C built from the current beta_S. It alternates (i) the Pi step and (ii) the
relaxed refit of beta_S at the updated Pi (which re-solves P_n U_S = 0), as atmle's
`target_Pi_beta_S` does (SR(6)), until |P_n D| <= sd(D)/(sqrt(n) log n) or 50 passes; a fit that
reaches 50 passes without meeting the rule warns `ConvergenceWarning` and records the residual.
For Psi_2 the covariate is pi_n(W)/p_n C (SR(4)). atmle fits two epsilons (one per arm) with
weights; that spans C and solves the same combined score, so it differs from this plan's single
epsilon only at second order; the comparator section names the difference. Pi and pi are bounded
by `Targeting.g_bounds` (atmle clips at [1e-3, 1 - 1e-3]). No denominator bound is needed: the
R-loss is fitted as least squares of (Y - theta) on (A - g) phi, never by dividing by (A - g)
(atmle bounds |A - g| and |S - Pi| at 5/(sqrt(n) log n) only because it divides).

`form="pooled"` (Algorithm 1, Theorem 1): cross-fitted g, theta, Pi, Qt, pi (out-of-fold
predictions on every row; atmle with one learner predicts in sample, SR(6), which the
comparator section handles by exchanging inputs); lasso selection of J* and K* on all rows;
relaxed refit of beta_A and beta_S (solves P_n U_A = P_n U_S = 0); the Pi/beta_S alternation;
plug-in Psi_w(P_n*); Wald interval with variance P_n D_w^2 / n (Algorithm 1 line 18).

`form="cv"` (App C, Theorem 2; SR(1)). Outer folds v = 1..V (the package's unstratified folds).
For each v:
1. Nuisances g, theta, Pi, Qt, pi are fitted on the training rows T_v only.
2. The working model (lambda by inner CV and the selected J*_v, K*_v) is selected on T_v only. Its
   pseudo-responses need nuisance values on T_v's own rows; to avoid in-sample predictions of
   flexible learners there, a row of outer fold u != v takes nuisances fitted on the folds other
   than u and v. Every fit therefore reads training rows of fold v only (SR(1) step 3: the
   initial estimator is "based on P_{n,v}").
3. beta_A,v and beta_S,v are the relaxed least-squares refits on T_v of the columns selected on
   T_v (rev 2.2). On the validation rows each beta is then targeted along its one target
   direction, with one epsilon pooled over all validation folds (SR(1) step 4(b)):
   beta_A,v(e) = beta_A,v + e I_A,v^{-1} m_A,v with H_A = (A - g) phi' I_A,v^{-1} m_A,v and e_A the
   closed-form solution of sum_v sum_{i in V_v} H_A (r_A - e H_A) = 0; likewise beta_S with m_S,v
   (and the S-weighted m's for Psi_2). The direction (I_v, m_v) comes from T_v, so it is fixed
   before the validation rows are read. This solves (1/V) sum_v P^1_{n,v} D_v = 0 in the target
   directions, which is what Theorem 2 needs (SR(1)). Rev 2.1's full validation-fold refit
   (step 5, "if n/V is large enough") is dropped: the T1 scratch check (X90-progress.md) showed
   it unstable at n = 2,000, V = 5, with refit coefficients near -856 on columns that 1 to 3
   external treated rows support, coverage 0.63. A refit on T_v whose selected columns are rank
   deficient raises a `CapabilityError` naming the fold.
4. Pi is targeted by one epsilon pooled over all validation folds (SR(1) step 4 option (b)), each
   fold with its own C_v and T_v's initial Pi, alternating with the beta_S epsilon (m_S,v moves
   with Pi) until the stopping rule.
5. psi*_n = (1/V) sum_v Psi_{M_{w,n,v}}(P*_{n,v}) (SR(1) step 6), with SE
   sqrt((1/V) sum_v sigma-hat^2_v / n), sigma-hat^2_v the validation-fold empirical variance of
   D_v (SR(1) step 7; the paper gives no estimator, and this plug-in matches its average-of-SDs
   normalization when the fold variances agree).

Remainder **[derivation]**: R = Psi_w(P) - Psi_w(P0) + P0 D_w(P) is a sum of products,
(g - g0)(theta - theta0), (g - g0)^2 beta_A'phi, (Pi - Pi0)(Qt - Qt0), (Pi - Pi0)^2 beta_S'psi,
(Pi - Pi0)(g - g0)/g tau_S, and squared beta errors, plus exact P_W terms. No regression is fitted
on an estimated index (g_n or Qbar_n): every nuisance conditions on (W) or (W, A). **Verdict: not
the linear-remainder pattern** (LINEAR-REMAINDER-AUDIT.md test: no reduced regression on a fitted
index, no conditioning on (index_n, index_0)). Intervals therefore need no H1/H2 restriction. The
section-4 remainder test checks the product form numerically.

The second gap is the working-model bias Psi_w(P0) - Psi(P0). Theorem 1 (Theorem 2 for the CV
form, SR(1)) makes it o_P(n^{-1/2}) under the oracle-approximation condition, which no data check
can verify. Ref [9] v2 supplies no lasso-specific theorem; with the fixed default dictionary the
interval is for the projection onto the limiting selected span, which equals Psi for example when tau_A
and tau_S lie in that span (SR(7)), or when the representers do (2.3). Theorem 10 of ref [9] covers the post-lasso R-learner step for
Psi~ (conditions E2-E7, which typically need a finite-dimensional working class); Psi# is covered
only by the general Theorems 3, 5 and 6. The docs state both.

### 2.6 What the interval claims: status `working_model_projection`

A new shown status in `src/cleverly/_inference_status.py` (`InferenceStatus` at :57, records
dict, `StatusRecord` at :156). `shown_reason`: "The interval covers the working-model projection of
the trial effect. It covers the trial effect itself only when the selected working model
approximates the true conditional effect and bias well enough (the oracle-approximation condition
of arXiv:2405.07186v2, Theorem 1), and no data check can confirm that." `plain_reason` (summary
note, data-scientist wording): "The interval is valid for the effect within the model the fit
selected. It is valid for the trial effect itself only if that model is rich enough to describe
how the external data differ from the trial, which the data cannot confirm." Every `atmle`
estimate carries it; the regular TMLE reductions keep `influence_curve`. `reopened_by`: a new
future-investigation entry (Q6). Studies gate projection coverage everywhere and Psi coverage on
laws inside the dictionary's span.

### 2.7 Exact reductions used as comparators **[derivation]**

- Trial-only TMLE of Psi_2: `PointTreatment` on the S = 1 rows (the shipped engine).
- Regular TMLE of Psi (Lemma 1): `PointTreatment(missingness=<S as the observation indicator>)`
  on the pooled rows with Y set missing outside the trial. The shipped missing-outcome target is
  E_W[E(Y given A = 1, Delta = 1, W) - E(Y given A = 0, Delta = 1, W)] = Psi, and its clever
  covariate (2A - 1)/(g(A | W) P(Delta = 1 | A, W)) = (2A - 1)/(pi(W) g(A | S = 1, W)) is Lemma 1's
  Y-weight. A section-4 test checks the two EIFs agree on a finite law.

### 2.8 Missing outcomes (App B)

Delta = 1 when Y is recorded. Assumption: Y independent of Delta given (S = 1, W, A) in the trial,
which the design prints. App B as transcribed states (Y1, Y0) independent of Delta given (W, S = 1);
once Delta may depend on A neither implies the other, and the (W, A) form is what the fitted
g^Delta(S, W, A) uses, so the docs state this one and note the difference (m2). App B multiplies both R-losses and the Y-components of
the EIFs by Delta / g^Delta, with g^Delta(S, W, A) = P(Delta = 1 given S, W, A) fitted on the pooled
rows with `missingness_learner`. **[derivation]** The external rows need no MAR assumption: the
IPCW-reweighted law P^Delta keeps the trial's full-data regressions Q(1, W, a), Lemma 2 holds
pointwise for P^Delta, and Psi(P^Delta) = Psi, so any external missingness only changes the bias
term that the method estimates. theta and Qt are the P^Delta regressions, built as
Qt = sum_s Pi(s | W, A) Q(s, W, A) and theta = sum_a g(a | W) Qt(W, a) from Q fitted on recorded
rows. With an estimated g^Delta, the purely inverse-weighted residual Delta/g^Delta r_A leaves a
term E[(Delta/g^Delta - Delta/g^Delta_0)(Q(S, W, A) - theta - (A - g) beta_A'phi)] that is linear in
the error of g^Delta (the residual is not a nuisance error): plain non-orthogonality of IPCW in
g^Delta, not the index pattern of LINEAR-REMAINDER-AUDIT.md (t1). So this plan uses the augmented form: each residual r becomes
Delta/g^Delta (Y - Q(S, W, A)) + (Q(S, W, A) - theta - (A - g) beta_A'phi) in U_A, and likewise
Delta/g^Delta (Y - Q) + (Q - Qt - (S - Pi) beta_S'psi) in U_S and in the R-loss responses. Its
remainder gains only (g^Delta - g^Delta_0)(Q - Q0) products. This departs from App B's literal
IPCW form as transcribed; the review checks it, and the docs say so. The exact-law tests of
section 4 run once with Delta, including section 4's joint (g^Delta, Q) remainder-slope test and
its IPCW slope-1 mutation (n2).

## 3. Code (anchors at b7e799cb)

### 3.1 Design and data

- `src/cleverly/study.py`: new frozen dataclass `TrialWithExternalData` beside `PointTreatment`
  (:440). Fields: `outcome`, `treatment`, `adjustment`, `source`, `trial=1`, `missingness=None`,
  `outcome_family="auto"`. `__post_init__` checks distinct roles and refuses an empty adjustment
  set.
- `src/cleverly/data/causal_data.py:229`: add `source: BoolArray | None = None` and
  `source_name: str | None = None` (True on trial rows). `from_frame` (:335) reads it; `subset`
  (:1398) carries it. Every point-treatment reader that sees `source is not None` and is not the
  new engine refuses (one guard in the identification path is enough, since the design is the
  only producer).
- `CausalStudy` (:3999) accepts the design: validation (two arms within the trial, at least one
  external row, binary A), `identify` dispatch (:4097) to a new provider.

### 3.2 Identification

- `src/cleverly/study.py`: `TrialATE` beside `ATE` (:1729), `name="ate"`, `definition` per
  population. A new `_trial_identification` builds the `Identification` record (assumptions A1-A3
  in plain words, the functional, population) and the `IdentifiedEffect` (:4194).
  `available_methods()` (:4320-4378 pattern) on this design returns `atmle` available and every
  other method unavailable with the refusal of section 1. `_resolve_method` (:4740 dict) gains
  `"atmle": AdaptiveTMLEMethod`; `estimate` routes to a new `_estimate_trial`.
- `src/cleverly/targets/builtin.py`: register the target for `docs/technical-reference/evidence.md`
  (`tests/unit/test_registry.py:568` ties rows to `TARGETS`).

### 3.3 Method and working-model dictionary

- `src/cleverly/methods.py`: `AdaptiveTMLEMethod(TMLEMethod)` after `AdaptiveIPTWMethod`
  (:1648 pattern; `_ratio_refusal` class vars, `estimator_kwargs`). Fields: `form`,
  `working_basis`, `source_learner`, `name="atmle"`. Its `__post_init__` refuses every
  non-default TMLE-only field (section 1 table) and `repeats > 1`.
- Rev 2.2 dictionary change (T1, X90-progress.md decisions 20, 23, 24): per continuous covariate
  the standardized linear term plus first-order hinge columns (x - k_j)_+ at 5 interior quantile
  knots of the selection rows, replacing the cubic B-splines below. Reason: B-splines without a
  main term carry a linear function only through several penalized columns, so the lasso and the
  support screen shrank or broke the linear span, where the T1 law's bias lives. Linear terms,
  their A products, the constant and A are never screened; the screen counts nonzero rows.
  This is a declared single-covariate spline dictionary with a few knots, not HAL's tensor basis.
  The paragraph below is superseded where it says B-splines.
- Default dictionary (rev 2, M1, m9), new module `src/cleverly/estimators/_working_basis.py`,
  fitted on the selection rows: for a covariate with at least knots + degree + 1 = 9 distinct
  values, cubic B-splines with 5 quantile knots and `include_bias=False`, and no separate main
  term (the spline span already contains the linear function); for a covariate with fewer distinct
  values, indicator columns of its levels minus a reference level; pairwise products of the
  standardized covariates. Then a pivoted QR on the selection rows drops exactly collinear columns
  (relative tolerance 1e-10), and the fit records what was dropped. phi(W) = [1, those columns].
  The bias dictionary is psi(W, A) = [1, A, phi_-0(W), A phi_-0(W)], phi_-0 without its constant,
  then the same QR. Unpenalized: phi_0 = 1 in the tau_A model and psi_0 = 1 in the bias model; A is
  penalized like any other column by default; `force_arm=True` (rev 2.3) leaves A unpenalized like
  atmle's `force_A = TRUE` and makes `arm_hierarchy` a no-op (T3 design review: forcing A in,
  gives each external arm a free mean shift, so the efficiency bound equals the trial-only one;
  exact-law sd ratio on a0 is 0.996 forced against 0.484 penalized). A declared transformer replaces the columns of phi_-0; the same
  rule builds psi, and the QR still runs. Each fold stores its fitted transformer, its QR keep
  list and its selected column indices (needed for the study truth, M5). The dictionary is a
  declared function class, not HAL.
- Support screen (rev 2.2), both forms, before the lasso: a column of psi is kept only if its
  nonzero support holds at least k_min external rows and k_min trial rows within the arm it lives
  in (A columns: A = 1 rows; other columns: all rows), and a column of phi only if its support
  holds k_min rows of each arm, with k_min = max(10, ceil(sqrt(n_sel)/2)) and n_sel the selection
  rows. Dropped columns are recorded per fold. A column whose external variation rests on a
  handful of rows cannot identify tau_S there (a local positivity failure of the working model);
  this generalizes atmle's 1/sqrt(n) support screen (SR(6)) to the rows that inform the
  coefficient. The comparator names the difference.
- Lasso scaling (m8): the penalty applies to the coefficients of phi standardized by the
  (A - g)^2-weighted (bias model: (S - Pi)^2-weighted) SD of each phi column over the selection
  rows, as `cv.glmnet` does with those weights; the Frisch-Waugh partialling of the unpenalized
  columns is done after that scaling, so penalty scales are unchanged.
- `available_methods` (m4): `atmle` is listed on every design. On `PointTreatment` it is
  unavailable with "adaptive TMLE needs trial membership; declare TrialWithExternalData(source=)";
  on the new design it is the only available method and the default `method=`. Updates
  `_summary/vocabulary.py:186-209`, `tests/unit/test_capability_row_predicates.py:2236-2259` and
  `tests/unit/test_causal_study.py:948-957`.
- Field refusals by allowlist (m3): `AdaptiveTMLEMethod.__post_init__` compares every field of
  `ModelSpec`, `CrossFitting`, `Targeting`, `Inference` and `Runtime` with its default, except an
  allowlist of the fields the engine reads (`outcome_learner`, `treatment_learner`,
  `missingness_learner`, `enabled`, `n_folds`, `learner_folds`, `g_bounds`, `alpha`,
  `random_state`, `run_id`, `n_jobs`), and refuses each other changed field by name. A test
  enumerates `dataclasses.fields` of each group, so a new field is refused until allowlisted.

### 3.4 Engine

New module `src/cleverly/estimators/atmle.py` (numpy core, no dataframe):

- `select_working_model(design, response, unpenalized, folds, rng)`: weighted-free R-loss lasso.
  The R-loss is ordinary least squares of (Y - theta) on (A - g) phi, so no pseudo-outcome
  division and no denominator bound is needed. Unpenalized columns are partialled out exactly
  (Frisch-Waugh: the lasso with unpenalized columns U equals the lasso of M_U y on M_U X).
  Columns standardized as glmnet does. Lambda by K-fold CV on the selection rows (inner folds =
  `learner_folds`), `lambda.min` rule; grid as `cv.glmnet` (100 log-spaced, ratio 1e-4 when
  n > p). Solver: `sklearn.linear_model.lasso_path` (coordinate descent) with tolerance pinned and
  a KKT check on the returned solution (pattern: `learners/_l1_logistic.py:kkt_residual`).
- `relaxed_refit`: least squares of the response on the selected columns; returns beta and the
  score residual (checked at 1e-10 relative).
- `target_source(Pi, C, S)`: logistic fluctuation with offset logit Pi and covariate C, bounds
  from `Targeting.g_bounds`.
- `influence(...)`: D_w or D_2 per section 2.4.
- Class `AdaptiveTMLE(fit(data) -> AdaptiveTMLEResult)`: folds from `learners/crossfit.py`
  (`make_folds` :1210, `random_partition` :1273, unstratified per the package rule), nuisance
  fits through `estimators/_nuisance.py` helpers where they fit, the controls-only path
  (Pi(1 | W, 1) = 1, not fitted; bias model on A = 0 rows only), `form` dispatch.

### 3.5 Result, summary, persistence, assessment

- `AdaptiveTMLEResult` in `atmle.py`, implementing `CausalResult` (`study.py:182`): `estimates`
  (`ParameterEstimate` with status `working_model_projection`), `influence_curves`,
  `working_models` (per fold: selected column names, beta, lambda), `nuisance` diagnostics,
  `split_plan`, `provenance`, `parameter_keys`, `assessment_cache`, class constant
  `assessment_family = "augmented_trial"`.
- Summary through `src/cleverly/_summary` (X89 layer): header (rows in trial and external,
  external arms), estimate table, notes (status note, A3 overlap reading, working-model size).
- `src/cleverly/estimators/serialize.py` (`load` :188, `loads` :246): register the type.
- Family wiring (rev 2, M3). The code treats every family other than `"longitudinal"` and
  `"structural"` as point and reads `result.data`/`result.config`, so each branch gets an explicit
  `"augmented_trial"` case:
  - `src/cleverly/assessment.py`: `_FAMILY_METHODS` (:317) with `("atmle",)`; the six diagnostic
    operations that `tests/unit/test_assessment_contract.py:261-282` requires per family:
    `support` available (pi_n(W) on external rows, g_n in the trial), `score_equations` available
    (P_n U_A, P_n U_S, P_n C(S - Pi*)), `nuisance_models` available (the fold fits),
    `corrections` available with its own interpretation text ("the Pi fluctuation epsilon and
    the Pi/beta_S passes", t3), `truncation_curve` unavailable with a reason, and `refute`
    unavailable with the reason "no refutation is derived for an adaptive working-model fit" (t3); a sensitivity table modelled on `_STRUCTURAL_SENSITIVITY` in
    `_declared` (:4414-4417) with omitted-variable bounds, E-value and simulated confounding
    unavailable ("no bound is derived for an adaptive working-model fit"); a `replayability`
    record (:1486-1499: settings and split kept, reruns on changed data).
  - `src/cleverly/sensitivity/marginal.py:341-350` and
    `src/cleverly/validation/_interpretation.py:265-267`: explicit branches that refuse.
  - `tests/unit/test_assessment_contract.py`: the family set gains `"augmented_trial"`.
  - Further equality branches whose fall-through is point code (review 2, n4):
    `assessment.py:725`, `:2781`, `:2871`, `:2969`, `:3093`, `:5125`;
    `sensitivity/_simulated_confounding_request.py:218`, `:486`, `:493`;
    `sensitivity/simulated_confounding.py:1746`; `validation/refute.py:1098`;
    `validation/_structural_refute.py:81`.
  - A new test over every public sensitivity and validation entry point, enumerated from the
    package namespaces (not a hand list, so a missed branch fails): an
    `AdaptiveTMLEResult` is refused with a reason and never reaches point code; a mutation that
    sets the family to `"point"` must fail it.

### 3.6 Diagnostics recorded on every fit

pi_n(W) on external rows (min, quantiles, share below 0.01: the A3 reading), g_n in the trial,
the selected J* and K* sizes per fold, lambda per fold, the trial-only and pooled sample sizes,
and the share of external treated rows. A3 below a floor warns (`PositivityWarning`) and is
printed; it does not refuse (the source gives no floor).

Controls-only rule (m10): the external data are controls only when no external row has A = 1.
With between 1 and max(20, 1% of external rows) external treated rows, the fit warns
(`PositivityWarning`: "the bias of the external treated rows is learned from only k rows") and
prints the count; it keeps the both-arms path, because dropping those rows would change the data.

Psi_2 in the CV form (m11): p_v is the validation-fold mean of S and pi is T_v's fit evaluated
on V_v, so every fold quantity reads its own validation rows only.

## 4. Tests (exact-law witnesses and controls)

New `tests/unit/test_atmle_exact.py`, `test_atmle_refusals.py`, `test_atmle_workflow.py`.
Finite law F: W in {0, 1, 2} x {0, 1}, S given W non-constant, A given (S, W) with the external
arm share differing from the trial's, Y given (S, W, A) with nonzero tau_S(W, 0) != tau_S(W, 1). F declares its own non-saturated
dictionary, phi = [1, W1, W2] and psi = [1, A, W1, W2, A W1] (the default spline dictionary
does not apply to discrete W, M1).

| check | witness / control |
| --- | --- |
| Lemma 2 identity Psi = Psi~ - Psi# | exact on F with Psi# != 0 (|Psi#| > 0.1). Mutation controls: sign of Psi# flipped; Pi(0 given W, 0) and Pi(0 given W, 1) swapped (needs A to depend on S given W in F); each must fail by > 1e-3 |
| controls-only branch | F with P(A = 1 given S = 0) = 0: the formula drops tau_S(W, 1); a mutation that keeps it fails |
| projection at saturated dictionary | indicator dictionary of F's cells: Psi_w = Psi and Psi_2,w = Psi_2 exactly |
| EIFs D_w, D_2 | Gateaux derivative on F along three score directions (perturb Y, S given (W, A), A given W, W) at a fixed non-saturated dictionary: d/de Psi_w(P_e) = E[D_w h] to 1e-8. Each component checked nonzero: m_A'U_A, m_S'U_S, (S - Pi) C, pi(W)/p factor (S not independent of W in F). Mutation: drop each component in turn; each must break the identity |
| remainder is second order | on F, slope of log R on log t about 2 for joint perturbations along one t of (g, theta), (Pi, Qt), (g, Pi) and, with Delta, (g^Delta, Q) (a single nuisance alone gives R = 0 and no slope, m1). Mutations with slope 1: g(a given S = 1, W) in place of the pooled g(a given W) in C (the external arm share differs in F); App B's plain IPCW residual with g^Delta perturbed |
| relaxed refit solves the beta scores | P_n U_A, P_n U_S below 1e-10 relative on random draws |
| Pi targeting solves its score | P_n (S - Pi*) C below 1e-10; for Psi_2 with the pi weight |
| lasso with unpenalized columns | at lambda = 0 equals least squares; at lambda >= lambda_max only the unpenalized columns are nonzero; KKT residual below tolerance at every grid point; equals a direct coordinate-descent solve with the penalty factor 0 on U |
| Lemma 1 reduction | regular-TMLE EIF of Psi (Lemma 1) equals the shipped missing-outcome EIF with Delta = S on F |
| CV form fold roles | a spy learner records which rows each fit saw: no validation row of fold v enters fold v's nuisance or selection fits |
| defaults keep shipped paths | no shipped estimator changes: the A/B replay of `architecture-invariants.md` ("Option defaults keep the shipped code path") over the committed replay set, since `CausalData` gains a field |
| refusals | one pre-fit test per row of the section-1 refusal table; the allowlist test of 3.3 |
| default dictionary | a frame with a continuous, a binary and a three-level covariate: phi and psi have full column rank after the QR, and the binary and three-level covariates get indicator columns |
| family wiring | the parametrized entry-point refusal test and its `"point"` mutation (3.5) |
| persistence | save/load round-trip; `VersionMismatchWarning` contract unchanged |

## 5. Studies

Rewritten in rev 2 (B1, B2, M2, M5, M6, m6, m7, N4).

All Python. Learners in every study are explicit and fast: logistic GLMs with spline terms for g,
Pi and pi, and linear regression on spline terms for theta, Qt and Q. `form="cv"` cells use
V = 5 outer folds and 5 inner lambda folds; `form="pooled"` cells use V = 5 nuisance folds.

Truths.
- Psi and Psi_2 come from the law by quadrature: tensor Gauss-Legendre on the U(0,1)^3 and
  U(-1,1)^3 laws, with a node break at every indicator threshold, and Gauss-Hermite on the normal
  laws. On (a), (b) and the positivity law Psi = Psi_2 = 1.5; on (c) and (d) both are 4.2 (SR(5)).
  The design test checks both values.
- The projection truth Psi_w(P0) is computed per replicate. Each fold stores its fitted
  transformer (knots, standardization, QR keep list) and its selected column indices. The truth
  applies those to the same quadrature nodes, never refitting the transformer there, and solves
  the selected-column weighted Gram systems with the true g, Pi and tau. The CV form averages the
  fold projections. The quadrature places node breaks at every stored fold's spline knots and at
  each law's indicator thresholds (E1: W2 = 0.3 and W2 = 0), so the spline factors integrate
  exactly and only the smooth mechanisms carry rule error, which the design test bounds by
  doubling the node count (target below 0.01 SE) (n3).
- The truth's seconds per replicate enter the pilot's budget (M5).

Study A, `adaptive-tmle-trial` (gated, with reporting rows). Cell sizes: n_rct = 1,000 and
n_rwd in {1,000, 3,000} unless a row says otherwise. The paper does not state the S mechanism,
the split, the replication count or the truths (SR(5)), so this study sets them.

| cell | law | dictionary | rows that gate |
| --- | --- | --- | --- |
| A0 | (a) with B = 0 | default | Psi coverage and SE ratio; RMSE ratio to trial-only TMLE below 1 at 3x |
| A1a, A1b | (a), (b): bias linear in W | default | Psi coverage and SE ratio; RMSE ratio below 1 at 3x |
| A2c, A2d | (c), (d) as published | default | projection coverage gates. Psi coverage is reported, labelled "bias outside the span, projection bias below 0.1 SE (computed)", because on these laws the two truths coincide (B1) |
| E1 | **separating law** (below) | default | projection coverage gates; Psi coverage reported |
| A3 | positivity stress, alpha = 0.5 (S depends on W; constant effect, so Psi = Psi_2) | default | Psi coverage and SE ratio |
| A4 | (b) with controls-only external data | default | Psi coverage and SE ratio |
| A5 | (b) with missing outcomes: MAR given (W, A) in the trial, and an external mechanism that depends on Y | default | Psi coverage and SE ratio |
| B1y | binomial outcome (n6): W ~ N(0, 1)^2, S ~ Bern(0.4); trial P(Y = 1 given S = 1, W, A) = expit(-0.5 + 0.8 A + 0.5 W1 - 0.3 W2); external risk Q(0, W, a) = Q(1, W, 1) for a = 1 and 0.8 Q(1, W, 0) + 0.1 for a = 0, which stays in [0.1, 0.9]; the design test reports its projection bias | default | Psi coverage and SE ratio (M6) |
| H2 | **heterogeneous-effect law** (below), population "trial" and "pooled" | default | Psi_2 coverage and Psi coverage, each against its own truth |
| F1 | (a), (b) with `form="pooled"` | default | Psi coverage (Theorem 1 path); red reading declared below |

Separating law E1 (B1). S, the external treatment and the bias all vary steeply in the same
covariate: W ~ U(-1, 1)^3; S ~ Bern(expit(a_S (W2 - c_S))); external A ~ Bern(expit(a_A W2));
trial A ~ Bern(0.5); Y = 1 + 1.5 A + W1 + W2 + W3 + U_Y + I(S = 0) B with
B = b_0 + b_1 I(W2 > 0.3)(1 - A) + b_2 sign(W2) A. The design test chooses (a_S, c_S, a_A, b_0,
b_1, b_2) and n_rct before declaration, from exact-law computations only (never from estimator
runs), so that (i) inf pi(W) >= 0.02, (ii) |Psi_w(P0) - Psi| >= 3 sd(D_w)/sqrt(n) at K2's n for
K2's unpenalized main-terms working model, with sd(D_w) at P0 (the pilot only confirms it), and
(iii) the default dictionary's projection bias is computed and reported (whatever its size).
Review 2 found such points (e.g. a_S = 3, c_S = 0, a_A = -6, b = (-2, -2, 2): bias 0.322, sd(D_w)
4.85, 3 SE at n_total about 2,050; `/tmp/claude-0/x90-review/e1_probe.log`). On E1 the A-TMLE is
less efficient than the regular TMLE (sd 4.85 against 4.18), so E1 tests the status label, not
efficiency, and the evidence page says so (t4).

Heterogeneous-effect law H2 (B2). W ~ N(0, 1)^3; S ~ Bern(expit(-0.3 + 1.0 W1)); trial
A ~ Bern(0.5); external A ~ Bern(expit(0.5 W1)); Y = 2 + (1.5 + gamma W1) A + W1 + W2 + U_Y +
I(S = 0)(0.3 + 0.8 W1 (1 - A)). gamma is set in the design test so that |Psi - Psi_2| >= 3 SE
at the cell's n, by quadrature.

Controls, each with its power computed in the design test before declaration (at least 0.90):

- K1 naive pooled TMLE of the ATE on (b), which treats external rows as exchangeable. Psi
  coverage must fall below the floor. The reviewer measured Psi# of 0.100 at p = 0.5, about 2 SE
  at n = 2,000 (review "Checks with no finding"); the design test raises n or uses 3x until power
  reaches 0.90. Target: the bias term matters.
- K2 main-terms working model on E1, fitted unpenalized with no lasso step (a declared option of
  the study driver, not of the public method), so its projection is the one criterion (ii)
  computes (X2). Projection coverage passes, Psi coverage fails. Target: the status label.
- K3 "no Pi fluctuation" mutation on A3. With a near-correct Pi, the mutation moves the variance,
  not the bias (m6). The design test computes the expected SE ratio under the mutation (var D
  against var of D minus the projection of C(S - Pi) on the Pi model's score) and requires the
  SE-ratio rule to reject with probability at least 0.90. Otherwise K3 runs on a fallback law
  where only the Pi learner is misspecified (g and Qt stay correct, because the Pi step removes
  first-order bias only when g is consistent and beta_S is orthogonal only when Qt is), with power
  from the exact limit bias E[C (Pi0 - Pi_lim)], and a positive-control cell (the targeted A-TMLE
  on the same law) that must pass (n7).
- K4 ladder on E1 at three n_total values ending at the K2 size: |Psi bias| / SE grows like
  sqrt(n) while projection bias / SE stays bounded. Reporting rows.
- K5 Psi_2 mutation on H2: S/p replaced by 1 (pooled averaging) must fail Psi_2 coverage with
  power at least 0.90 (review 2: |Psi - Psi_2| = 0.233 at gamma = 0.5, 3 SE at n_total about
  1,600). The pi(W)/p factor moves the SE by under 0.2% and no bias on H2 (X1), so its evidence
  is section 4's Gateaux test with that component dropped, not a study control.

Replications. Calibration cells are sized with
`tests/studies/repeated_sizing.py:calibration_replicates` (family-wise pass at least 0.95,
smallest multiple of 400) from the pilot's SE ratios. The efficiency contrast is declared now
(m7): RMSE(A-TMLE) / RMSE(trial-only TMLE) < 1 on A0 and A1a/A1b at 3x. The pilot sizes R for it
through `tests/studies/evidence/property_verdicts.py:99` (`power_cell_pass_probability`) and
sets no margin.

Refusals and failures (M2). A replicate whose fit raises (for example the training-fold rank
check of 2.5 step 3) counts as a failed, non-covering replicate and is reported, never dropped.
The pilot measures the refusal rate per cell; above 1%, V and the n/V condition are revisited in
review on the source's condition ("n/V large enough"), not on study time.

Red-cell reading, declared before the run: AGENT-BRIEF "Reading a red calibration row", for every
cell including F1 (see the third-read note in Rev 2).

Comparator. atmle @ `845280889d2fb7d929adb494759b1588ab776f43`, R in Docker, local queue,
declared `pending_reference="atmle"` with `comparison="matching implementation"` for
`form="pooled"`. The runner writes its basis matrix, folds and nuisance predictions; the Python
side refits from those inputs, so parity checks selection, refit, targeting and variance on
identical inputs, then an end-to-end distributional comparison on shared draws. The Python side
copies cv.glmnet's weight normalization (weights rescaled to sum to n) and lambda_max formula
(t2). Pins (rev 2.3, canonical-diff closure):
`target_method = "relaxed"` (atmle's default `"tmle"` takes one step from the shrunken lasso
coefficients and solves only the target-direction score, SR(6); without this pin the run measures
atmle's shrinkage), `n_lambda = 1`, and `force_A` equal to `force_arm` on the cleverly side, on
both sides of every comparison (`force_A = FALSE` with `force_arm=False`, the shipped default;
`force_A = TRUE` with `force_arm=True`, which is atmle's own default and the setting that
reproduces it). Fold ids passed from Python (the engine's default outer split is now stratified by
S, and by S and Y for a binary outcome, as atmle's is). Nuisance predictions passed in, or a
multi-learner sl3 stack whose predictions are out of fold, or the in-sample difference noted:
atmle with a single learner predicts in sample. Declared differences that move numbers at second order: atmle's two-epsilon weighted Pi
step (`target_gwt = TRUE`) against one epsilon here; atmle's denominator bound and Pi clip;
atmle's dropping of basis columns with support below 1/sqrt(n); atmle's stopping rule
1e-4 sd/(sqrt(n) log n) against sd/(sqrt(n) log n) here (N4). atmle has no App C form, so
`form="cv"` has no comparator. Non-blocking.

Budget. To be replaced by the pilot's seconds per replicate, fit plus truth. Rough: about 3 s per
CV fit plus about 2 s of quadrature truth, about 14 gated cells x 3,000 plus controls, so about
70 CPU-hours, or about 18 to 20 hours on the 4-vCPU cloud VM. If the pilot puts the total above
24 cloud hours, the run goes to the local queue rather than shrinking a cell.

## 6. Docs

- New `docs/technical-reference/adaptive-tmle.md` (statistician): estimand, A1-A3, decomposition,
  working models, EIFs, Theorems 1-2 and the oracle condition, the status, the reductions, the
  refusals, the product form of the projection bias (2.3); the citation follows the third
  source read (M4): the JCI version (DOI 10.1515/jci-2024-0025) with its own locators if it
  was read; until then the published entry in `docs/references.md:1136-1145` stays, locators are
  given as "arXiv:2405.07186v2, Sec X", and the page records that the published text was not
  read (n5). If the published App C turns out to differ from SR(1), T1's CV engine changes; the
  T1 and T2 start accepts that risk.
- New `docs/technical-reference/method-evidence/adaptive-tmle-trial.md`, grid row in
  `validation-grid.md`, toctree in `method-evidence/index.md`, rows in `technical-reference/index.md`
  and `evidence.md`, `scope-and-refusals.md`, `natural-extension-verdicts.md` (Psi_2 EIF, the
  reductions).
- User guide (data scientist): a section "A trial with external data" in
  `docs/user-guide/data-design.md` and `estimands.md`; `methods-learners.md` entry; capabilities
  page row (`capabilities.md:73` names transport and EP as proposals; update). An example notebook
  `docs/examples/trial-with-external-data.ipynb` (working workflow: fit, trial-only comparison,
  reading the status note) with fast explicit learners.
- `docs/references.md`: settle the A-TMLE entry (M4) and record Karim (2026) with its reading.
  `docs/roadmap.md`: remove the X90 section and its rows; add the F-id heading of the new status
  (Q6), which stays.
- Also (m5): `docs/technical-reference/inference.md` (the "Inference status" table, in
  precedence order), `docs/api/methods.md`, `docs/api/estimands.md`,
  `docs/api/results-assessment.md`, `docs/examples/index.md`. The "transport" sentences in
  `capabilities.md:73-75`, `architecture-invariants.md:176-178`, `scope-and-refusals.md` and
  `point-treatment-tmle.md` stay (X90 is not transport); `capabilities.md` gains the new row.
- Status record (m5): `src/cleverly/_inference_status.py` gets every `StatusRecord` field
  (`bootstrap_note`, `diagnostic_noun`, `alternative`, `code`), a `reason` ending "<F id> in
  docs/roadmap.md" and an `assessment_note` naming "<F id> in the roadmap", and the `PRECEDENCE`
  and `SHOWN` tuples of `tests/unit/test_inference_status_registry.py:42-57`.
- Prose ledger, `nox -s docs`, numpydoc rules (CLAUDE.md).

## 7. Order of work and dependencies

1. After PR #556 merges (roadmap section). Plans: this plan, its review, remediation, and the
   third source read (M4), which must land before T4 (citations) and before the F1 reading is
   declared; T1 and T2 do not wait for it.
2. Stage T1 engine and exact tests (section 3.4, 4) on synthetic arrays.
3. Stage T2 public workflow (3.1-3.3, 3.5-3.6) and refusals.
4. Stage T3 study drivers, design test, pilot; Opus design review; runner thread; registration.
5. Stage T4 docs and notebook. PR opens once the Python study results are committed; merge on
   green. Comparator to the local queue afterwards.
No other row touches these files, except P1 part A (CATE contract) in `study.py` and `methods.py`:
X90 adds its own classes in their own sections to avoid conflicts.

## 8. Open questions (recommendations)

Review answers (X90-plan-review.md): the reviewer agreed with Q1-Q7, with Q3 conditional on B2,
Q5 on m1 and m2, Q7 on M1. All three conditions are adopted in rev 2.

- Q1 Design name. Recommend `TrialWithExternalData` (plain for the data-scientist reader).
- Q2 `population` default. Recommend required, no default: the two targets differ when S depends
  on W, and the choice is the analyst's.
- Q3 Ship Psi_2 now? Recommend yes, as a natural extension (chain rule and the ratio's delta
  method, section 2.4); atmle reports it, so it is comparator-backed once the runs land.
- Q4 External arms: declared or detected. Recommend detected from the data and printed; it is a
  fact of the data, not an identification claim.
- Q5 Missing outcomes in this row. Recommend yes, in the augmented form of section 2.8 (App B
  covers the setting; trials need it).
- Q6 `reopened_by` of the new status. Recommend a new future-investigation entry "a testable
  oracle-approximation condition for adaptive TMLE" (next free F id), since no source supplies
  one; the status is otherwise permanent theory, not a gap this row can close.
- Q7 Default dictionary. Recommend the spline + pairwise dictionary of 3.3 as revised (M1); main
  terms only is too small near the positivity edge, where the representer error is large (B1).
