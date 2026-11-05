# X90 plan: adaptive TMLE for a trial augmented with external data (rev 1)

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
| van der Laan, Qiu, Tarp, van der Laan, arXiv:2405.07186v2 (preprint, no journal) | Sec 2.1-2.4 | data, SCM, A1-A3, Psi and Psi_2 |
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
| a treatment with more than two levels, a continuous or vector treatment | "Adaptive TMLE for a trial with external data is derived for a binary treatment (arXiv:2405.07186v2, Sec 2)." (IMPLEMENTATION_GAP, roadmap none) |
| ratio scales | "Only the difference scale is derived; the source gives no working model for a ratio." (IMPLEMENTATION_GAP) |
| `weights=`, `cluster=`, `strata=`, `intermediate=`, `treatment_missingness=` (no such fields on the design; listed so the docs page names them) | not accepted by the design; the scope page says no source derives them |
| `CrossFitting(repeats > 1)` | "No source combines adaptive working-model fits across repeated splits; a median of fits with different working models has no derived variance." (INFERENCE_GAP) |
| `CrossFitting(enabled=False)` with `form="cv"` | "The adaptive CV-TMLE needs folds. Use n_folds of 2 or more, or form='pooled'." (INVALID_DECLARATION) |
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

When tau_A is in span(phi) and tau_S in span(psi), Psi_w = Psi and Psi_2,w = Psi_2.

### 2.4 Efficient influence functions of the projection parameters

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
3. beta_A and beta_S are refitted by least squares on the validation rows V_v, with T_v's
   nuisances evaluated there (the MLE option of SR(1) step 5). A refit whose selected columns are
   rank deficient on V_v, or exceed |V_v| / 10, raises a `CapabilityError` naming the fold and
   advising fewer folds or `form="pooled"`; the source requires that n/V suffice for the working
   model's parameters.
4. Pi is targeted by one epsilon pooled over all validation folds (SR(1) step 4 option (b)), each
   fold with its own C_v and T_v's initial Pi, alternating with the fold refits of beta_S as above.
5. psi*_n = (1/V) sum_v Psi_{M_{w,n,v}}(P*_{n,v}) (SR(1) step 6), with SE
   sqrt((1/V) sum_v sigma-hat^2_v / n), sigma-hat^2_v the validation-fold empirical variance of
   D_v (SR(1) step 7; the paper gives no estimator, and this plug-in matches its average-of-SDs
   normalization when the fold variances agree).

Remainder **[derivation]**: R = Psi_w(P) - Psi_w(P0) + P0 D_w(P) is a sum of products,
(g - g0)(theta - theta0), (g - g0)^2 tau_A, (Pi - Pi0)(Qt - Qt0), (Pi - Pi0)^2 tau_S,
(Pi - Pi0)(g - g0)/g tau_S, and squared beta errors, plus exact P_W terms. No regression is fitted
on an estimated index (g_n or Qbar_n): every nuisance conditions on (W) or (W, A). **Verdict: not
the linear-remainder pattern** (LINEAR-REMAINDER-AUDIT.md test: no reduced regression on a fitted
index, no conditioning on (index_n, index_0)). Intervals therefore need no H1/H2 restriction. The
section-4 remainder test checks the product form numerically.

The second gap is the working-model bias Psi_w(P0) - Psi(P0). Theorem 1 (Theorem 2 for the CV
form, SR(1)) makes it o_P(n^{-1/2}) under the oracle-approximation condition, which no data check
can verify. Ref [9] v2 supplies no lasso-specific theorem; with the fixed default dictionary the
interval is for the projection onto the limiting selected span, which equals Psi only when tau_A
and tau_S lie in that span (SR(7)). Theorem 10 of ref [9] covers the post-lasso R-learner step for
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

Delta = 1 when Y is recorded. Assumption: Y independent of Delta given (S = 1, W, A) in the trial
(the App B MAR, which the design prints). App B multiplies both R-losses and the Y-components of
the EIFs by Delta / g^Delta, with g^Delta(S, W, A) = P(Delta = 1 given S, W, A) fitted on the pooled
rows with `missingness_learner`. **[derivation]** The external rows need no MAR assumption: the
IPCW-reweighted law P^Delta keeps the trial's full-data regressions Q(1, W, a), Lemma 2 holds
pointwise for P^Delta, and Psi(P^Delta) = Psi, so any external missingness only changes the bias
term that the method estimates. theta and Qt are the P^Delta regressions, built as
Qt = sum_s Pi(s | W, A) Q(s, W, A) and theta = sum_a g(a | W) Qt(W, a) from Q fitted on recorded
rows. With an estimated g^Delta, the purely inverse-weighted residual Delta/g^Delta r_A leaves a
term E[(Delta/g^Delta - Delta/g^Delta_0)(Q(S, W, A) - theta - (A - g) beta_A'phi)] that is linear in
the error of g^Delta (the residual is not a nuisance error), which is the linear-remainder
pattern. So this plan uses the augmented form: each residual r becomes
Delta/g^Delta (Y - Q(S, W, A)) + (Q(S, W, A) - theta - (A - g) beta_A'phi) in U_A, and likewise
Delta/g^Delta (Y - Q) + (Q - Qt - (S - Pi) beta_S'psi) in U_S and in the R-loss responses. Its
remainder gains only (g^Delta - g^Delta_0)(Q - Q0) products. This departs from App B's literal
IPCW form as transcribed; the review checks it, and the docs say so. The exact-law tests of
section 4 run once with Delta, including a remainder-slope test with g^Delta perturbed (slope 2
for the augmented form, slope 1 for the IPCW mutation).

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
- Default dictionary, new module `src/cleverly/estimators/_working_basis.py`: per covariate the
  standardized main term and a cubic B-spline basis with 5 quantile knots fitted on the rows the
  model is selected on (`sklearn.preprocessing.SplineTransformer`), plus pairwise products of the
  standardized main terms; constant columns dropped. Bias dictionary psi(W, A) = [1, A, phi(W),
  A phi(W)]. Unpenalized: phi_0 = 1 in the tau_A model, psi_0 = 1 and psi_1 = A in the bias model
  (atmle's "A main effect unpenalized" guard, Sec 7 remark). A declared transformer replaces
  phi; the same rule builds psi from it. The dictionary is a declared function class, not HAL.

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
- `src/cleverly/assessment.py`: family `"augmented_trial"` in `_FAMILY_METHODS` (:317) with
  `("atmle",)` and a capability table following the `"structural"` entries (:493-571): overlap
  (the distribution of pi_n(W) on external rows, the trial g range) is available; omitted-variable
  bounds, E-value, simulated confounding, refutations and bootstrap are unavailable with reasons
  ("no bound is derived for an adaptive working-model fit").

### 3.6 Diagnostics recorded on every fit

pi_n(W) on external rows (min, quantiles, share below 0.01: the A3 reading), g_n in the trial,
the selected J* and K* sizes per fold, lambda per fold, the trial-only and pooled sample sizes,
and the share of external treated rows. A3 below a floor warns (`PositivityWarning`) and is
printed; it does not refuse (the source gives no floor).

## 4. Tests (exact-law witnesses and controls)

New `tests/unit/test_atmle_exact.py`, `test_atmle_refusals.py`, `test_atmle_workflow.py`.
Finite law F: W in {0, 1, 2} x {0, 1}, S given W non-constant, A given (S, W) with the external
arm share differing from the trial's, Y given (S, W, A) with nonzero tau_S(W, 0) != tau_S(W, 1).

| check | witness / control |
| --- | --- |
| Lemma 2 identity Psi = Psi~ - Psi# | exact on F with Psi# != 0 (|Psi#| > 0.1). Mutation controls: sign of Psi# flipped; Pi(0 given W, 0) and Pi(0 given W, 1) swapped (needs A to depend on S given W in F); each must fail by > 1e-3 |
| controls-only branch | F with P(A = 1 given S = 0) = 0: the formula drops tau_S(W, 1); a mutation that keeps it fails |
| projection at saturated dictionary | indicator dictionary of F's cells: Psi_w = Psi and Psi_2,w = Psi_2 exactly |
| EIFs D_w, D_2 | Gateaux derivative on F along three score directions (perturb Y, S given (W, A), A given W, W) at a fixed non-saturated dictionary: d/de Psi_w(P_e) = E[D_w h] to 1e-8. Each component checked nonzero: m_A'U_A, m_S'U_S, (S - Pi) C, pi(W)/p factor (S not independent of W in F). Mutation: drop each component in turn; each must break the identity |
| remainder is second order | on F, R(P0 + t delta) / t -> 0 as t -> 0 (slope of log R on log t about 2) for perturbations of g, theta, Pi, Qt, and a mutation that uses g in place of Pi's clever covariate denominator shows slope 1 |
| relaxed refit solves the beta scores | P_n U_A, P_n U_S below 1e-10 relative on random draws |
| Pi targeting solves its score | P_n (S - Pi*) C below 1e-10; for Psi_2 with the pi weight |
| lasso with unpenalized columns | at lambda = 0 equals least squares; at lambda >= lambda_max only the unpenalized columns are nonzero; KKT residual below tolerance at every grid point; equals a direct coordinate-descent solve with the penalty factor 0 on U |
| Lemma 1 reduction | regular-TMLE EIF of Psi (Lemma 1) equals the shipped missing-outcome EIF with Delta = S on F |
| CV form fold roles | a spy learner records which rows each fit saw: no validation row of fold v enters fold v's nuisance or selection fits |
| defaults keep shipped paths | no shipped estimator changes: the A/B replay of `architecture-invariants.md` ("Option defaults keep the shipped code path") over the committed replay set, since `CausalData` gains a field |
| refusals | one pre-fit test per row of the section-1 refusal table |
| persistence | save/load round-trip; `VersionMismatchWarning` contract unchanged |

## 5. Studies

All Python. Learners in every study: explicit and fast (GLM for g, Pi with spline terms; linear
regression with the default dictionary's spline columns for theta and Qt), so a fit costs a few
seconds. Truths: Psi = Psi_2 = 1.5 in (a), (b) and the positivity law and 4.2 in (c), (d), since B
enters only through I(S = 0) (SR(5), checked by quadrature in the design test); the projection truth Psi_w(P0) per
replicate from the replicate's selected columns, computed on a fixed truth panel of 10^6 draws from
a named seed stream (selected-column Gram matrices only; App C: average over folds of each fold's
projection). The panel error is below 0.1 SE at the declared sizes; the design test computes it.

Study A, `adaptive-tmle-trial` (gated). Laws from App B with the gaps filled (the paper states
neither the S mechanism nor replication counts nor truths): S independent of W in (a)-(d) with
n_rct = 1,000 and n_rwd in {1,000, 3,000}.

| cell | law | dictionary | gate |
| --- | --- | --- | --- |
| A0 | (a) with B = 0 | default | Psi coverage, SE ratio; RMSE ratio to trial-only TMLE below 1 |
| A1a, A1b | (a), (b): bias linear in W | default | Psi coverage, SE ratio; RMSE ratio below 1 at 3x |
| A2c, A2d | (c), (d): indicator and W2^2 W3 bias | default | projection coverage gates; Psi coverage reported |
| A3 | positivity stress, alpha = 0.5 (S depends on W, Psi != Psi_2) | default | Psi and Psi_2 coverage |
| A4 | (b) with controls-only external data | default | Psi coverage |
| A5 | (b) with missing outcomes: MAR given (W, A) in the trial, and an external missingness that depends on Y (allowed, section 2.8) | default | Psi coverage |
| P2 | Psi_2 on A1b and A3 | default | Psi_2 coverage |
| F1 | (a)/(b) with `form="pooled"` | default | Psi coverage (Theorem 1 path) |

Controls, each with power computed in the design test:

- K1 naive pooled TMLE of the ATE on (b) (treats external rows as exchangeable): coverage of Psi
  must fall below the floor. Targets: the bias term matters.
- K2 main-terms-only dictionary on (d): projection coverage passes, Psi coverage fails. Targets:
  the status label; the two truths separate.
- K3 mutation "no Pi fluctuation" on A3: coverage or SE ratio fails. Targets: the targeting step.
- K4 ladder on A2d at n_rct in {500, 1,000, 4,000}: |bias for Psi| / SE grows with n while
  projection bias / SE stays bounded. Targets: the convergence claim of each truth.

Replications: calibration cells sized with `tests/studies/repeated_sizing.py:calibration_replicates`
(family-wise pass at least 0.95, smallest multiple of 400) from a pilot's SE ratios; expected
about 2,400 to 4,000 per cell. The efficiency gate's margin is set from the pilot and powered at
0.90 or more (`property_verdicts.py:99`). Red-cell reading: AGENT-BRIEF "Reading a red
calibration row", declared before the run. A2c/A2d Psi coverage and K4 are `reporting` rows.

Comparator: atmle @ `845280889d2fb7d929adb494759b1588ab776f43`, R in Docker, local queue, declared
`pending_reference="atmle"` with `comparison="matching implementation"` for `form="pooled"`. The
runner writes its basis matrix, folds and nuisance predictions; the Python side refits from those
inputs, so parity checks selection, refit, targeting and variance on identical inputs, then an
end-to-end distributional comparison on shared draws. Pins: dictionary arguments,
`target_method = "relaxed"` (atmle's default `"tmle"` takes one step from the shrunken lasso
coefficients and solves only the target-direction score, SR(6)), `n_lambda = 1`, `force_A = TRUE`,
the fold ids passed from Python, and nuisance predictions passed in (atmle predicts in sample with
one learner). Declared differences that move numbers at second order: atmle's two-epsilon
weighted Pi step (`target_gwt = TRUE`) versus one epsilon here, atmle's denominator bound and
Pi clip, and atmle's dropping of basis columns with support below 1/sqrt(n). atmle has no App C
form, so `form="cv"` has no comparator. Non-blocking.

Budget (to be replaced by the pilot's measured seconds per fit): about 3 s per CV fit, about
12 gated cells x 3,000 + controls ~ 40 CPU-hours; on the 4-vCPU cloud VM about 10-12 hours, so it
runs in a Sonnet runner thread in the cloud.

## 6. Docs

- New `docs/technical-reference/adaptive-tmle.md` (statistician): estimand, A1-A3, decomposition,
  working models, EIFs, Theorems 1-2 and the oracle condition, the status, the reductions, the
  refusals; preprint citation arXiv:2405.07186v2 with v2 locators.
- New `docs/technical-reference/method-evidence/adaptive-tmle-trial.md`, grid row in
  `validation-grid.md`, toctree in `method-evidence/index.md`, rows in `technical-reference/index.md`
  and `evidence.md`, `scope-and-refusals.md`, `natural-extension-verdicts.md` (Psi_2 EIF, the
  reductions).
- User guide (data scientist): a section "A trial with external data" in
  `docs/user-guide/data-design.md` and `estimands.md`; `methods-learners.md` entry; capabilities
  page row (`capabilities.md:73` names transport and EP as proposals; update). An example notebook
  `docs/examples/trial-with-external-data.ipynb` (working workflow: fit, trial-only comparison,
  reading the status note) with fast explicit learners.
- `docs/references.md`: the preprint. `docs/roadmap.md`: remove the X90 section and its rows.
- Prose ledger, `nox -s docs`, numpydoc rules (CLAUDE.md).

## 7. Order of work and dependencies

1. After PR #556 merges (roadmap section). Plans: this plan, its review, remediation.
2. Stage T1 engine and exact tests (section 3.4, 4) on synthetic arrays.
3. Stage T2 public workflow (3.1-3.3, 3.5-3.6) and refusals.
4. Stage T3 study drivers, design test, pilot; Opus design review; runner thread; registration.
5. Stage T4 docs and notebook. PR opens once the Python study results are committed; merge on
   green. Comparator to the local queue afterwards.
No other row touches these files, except P1 part A (CATE contract) in `study.py` and `methods.py`:
X90 adds its own classes in their own sections to avoid conflicts.

## 8. Open questions (recommendations)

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
- Q7 Default dictionary. Recommend the spline + pairwise dictionary of 3.3; main terms only is too
  small for the oracle condition and would make the Psi claim rarely hold.
