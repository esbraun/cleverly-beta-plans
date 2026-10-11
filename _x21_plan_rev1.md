# X21 plan: adaptive-propensity IPTW (rev 1)

Row: roadmap priority 1.17 (1.18 after X32 lands), `#x21-adaptive-propensity-iptw`. Worktree
`cleverly-tmle-beta-x21`, branch `agent/beta-x21`, read at `d7727727`. Implementation starts
after X33 merges (step A0). Every file:line below is a reading aid at `d7727727`; step A1
re-reads each site after the merge, because X12, X13, X15, X16, X17, X22, X29, X30, X32 and X33
land first.

Sources read first-hand for this plan (copies in `_x21_src/`):

| source | file | what it fixes |
| --- | --- | --- |
| van der Laan (2012), *Statistical Inference when using Data Adaptive Estimators of Nuisance Parameters*, U.C. Berkeley Division of Biostatistics Working Paper 302 | `_x21_src/wp302_wb.pdf`, `wp302.txt` (Wayback copy; bepress is behind Cloudflare) | Section 2, Theorem 1, pp. 5-6: the targeted IPTW, its submodel, its score equation, its conditions and its influence curve. Section 2.1, pp. 6-8: comparison with a parametric `g`. Appendix, "Proof of Theorem 1", Lemmas 1 and 2, pp. 26-28 |
| van der Laan (2014), *Int J Biostat* 10(1):29-57, DOI 10.1515/ijb-2012-0038 | not readable (closed; De Gruyter refuses; not in PMC; Unpaywall says closed) | the journal version of WP302. Its theorem numbering matches WP302: Benkeser et al. (2017), Section 3.1 cites the double-robust recursion as "Theorem 3 of van der Laan (2014)", and WP302's Theorem 3 is that recursion (WP302 Section 4, p. 10). The repository already cites this article without a locator for the same reason (`docs/references.md:940-945, 1886-1892`) |
| `drtmle` 1.1.2 at `538a3a2` (the pinned comparator) | `_x21_src/drtmle-538a.../R/` | `adaptive_iptw.R` (whole file), `fluctuate.R:93-131` `fluctuateG`, `estimate.R:1053-1200` `estimateQrn` with `Qn=NULL`, `inf_functions.R:118-159` `eval_Diptw`, `eval_Diptw_g`, `estimate.R:587-596` `tolg` floor, `confint.R:247-330` `ci.adaptive_iptw`, `vignettes/using_drtmle.Rmd:1296-1354` |

---

## 1. Scope, contract, definition of done, parity

### 1.1 Scope

X21 adds one estimator, `AdaptiveIPTW`, and its study-API method `AdaptiveIPTWMethod`. It
reports the Horvitz-Thompson IPTW estimate of each arm mean with a propensity that is targeted
along the reduced regression of the outcome on the fitted propensity. It reports the contrasts
the package builds from arm means.

| path | X21 status |
| --- | --- |
| binary treatment, complete data, `ey0`, `ey1`, `ey`, `ate`, `rr`, `or`, arm contrasts and the X20 contrast and test conveniences | supported. `form="targeted"` (drtmle `iptw_tmle`, default) and `form="one_step"` (drtmle `iptw_os`) |
| several treatment arms, `(n, K)` mechanism | supported (indicator reduction + fixed-dimension stack) |
| missing outcome (`delta=`), missing treatment (`treatment_delta=`), observational MAR | supported through the shipped composite indicator `Delta_A * Delta * 1{A = a}` (`estimators/composite.py:211-255`) |
| known treatment mechanism (X15 carrier `data.known_treatment`) | supported: the initial `g` is the known array, and targeting still moves it (drtmle `gn=`) |
| `cross_fit=True` with pooled targeting (drtmle `cvFolds`) | supported under the shipped DR-TMLE cross-fit argument (1.2, step S5) |
| `screen_treatment=True`, any arm-coded treatment learner, `g_bounds` | supported (they are part of the estimator `g_n` that Theorem 1 takes as given) |
| untargeted IPTW (drtmle `iptw`) | point estimate in the fit record only, no `std_error`, as drtmle's `ci` refuses it |
| refused, with the messages in 2.6 | continuous treatment; every intervention axis (shift, incremental, regime, stochastic, learned rule, `policies=`); ATT, ATC, PAR, PAF, MSM; intermediate variable (CDE); `weights=`; `id=`; `strata=`; `n_bootstrap`; `targeting_scheme="fold"`; `cv_evaluation=True`; `reduced_crossfit="nested"`; longitudinal data; X22 `treatment_adjustment=` and `outcome_by_arm=`; outcome-fluctuation keywords that do not apply |

`weights=`, `id=` and `strata=` each qualify under Eligibility (a known weight by the chain rule,
a cluster as the unit, a finite partition). No pinned comparator offers them, so X21 refuses them
and adds roadmap row X34 for them (Q1).

### 1.2 Contract

| item | contract |
| --- | --- |
| base result | van der Laan (2014), Theorem 1, read in WP302, Section 2, pp. 5-6, with its proof pp. 26-28. Treatment-specific mean `psi_0 = E_0 E_0(Y | A = 1, W)`. IPTW `Psi(g) = P_n D(g)`, `D(g) = Y I(A = 1)/g(1 | W)` (Horvitz-Thompson, not Hajek) |
| reduced regression | `Qr_0 = E_0(Y | A = 1, g_0(W))`. The estimator `Qr_n` regresses `Y` on `g_n(W)` among rows with `A = 1`, "treating `g_n` as a fixed covariate". `H_n = Qr_n / g_n` |
| targeting | the submodel `logit g_n(eps) = logit g_n + eps H_n`, fitted by maximum likelihood, so `P_n H_n (A - g*_n) = 0` |
| influence curve | `IC = D(g_0) - psi_0 - H_0 (A - g_0)`. WP302 prints the last term with a **plus** sign in the theorem display. The proof's own algebra (Lemma 1: `P_0(D(g_n) - D(g_0)) = P_0 Q_0 (g_0 - g_n)/g_0`, Lemma 2: `Psi_1(g_n) - Psi_1(g_0) = (P_n - P_0) D_{H_0}(g_0)`), `drtmle`'s `eval_Diptw - eval_Diptw_g`, and the `drtmle` vignette (`using_drtmle.Rmd:1319-1321`) all give **minus**. The planning probe confirms minus: on the paper law, arm 1, the Monte Carlo SD of `sqrt(n)(psi* - psi_0)` is 0.78; the minus curve gives 0.762; the plus curve gives 1.228. The package uses minus. A nonzero witness and mutation M2 pin it (3.2, 3.3) |
| steps beyond Theorem 1 | S1 indicator reduction: `1{A = a}` with `g(a | W)`, for each arm. S2 fixed-dimension stack: the arm curves are stacked on the same rows, so contrasts, RR and OR follow by linearity and the delta method. S3 composite indicator: `Delta_A * Delta * 1{A = a}` with the composite mechanism, under the MAR identification that X23 records. S4 known mechanism: Theorem 1 at `g_n = g_0`. The theorem's rate and consistency conditions then hold trivially, and targeting still applies (as X15 claim C5 records for DR-TMLE). S5 cross-fitting: Theorem 1 assumes a Donsker class. With `cross_fit=True`, the one reduced regression is the DR-TMLE `qr` family. `docs/technical-reference/dr-tmle/targeting.md`, "Reduced-regression cross-fitting", supplies the argument for the pooled construction: term [A] by conditional independence, term [B] under conditions (E) and (S). X21 inherits that argument and its two conditions unchanged. It adds no new step. Each of S1-S4 is a standard step in the Eligibility table. S5 reuses a shipped, written argument |
| data-adaptive choices | Theorem 1 takes `g_n` as any estimator. It names the super learner, with its cross-validated weights, as the example (pp. 4-5). So learner selection inside `g_n` is published support, not a new selection step. `Qr_n` is "nonparametric estimation", so any learner that meets the consistency and rate conditions is covered. The theorem needs only that the score equation holds. The number of fluctuation rounds and the stopping tolerance therefore select nothing. No step in X21 selects anything outside `g_n` and `Qr_n` |
| inherited conditions (state each one in the contract page) | C1 Donsker: `D(g*_n)` and `D_{H_n}(g*_n)` in a `P_0`-Donsker class w.p. -> 1 (in sample), or (E) and (S) under `cross_fit=True`. C2 consistency: `P_0{D(g*_n) - D(g_0)}^2 = o_P(1)` and `P_0{D_{H_n}(g*_n) - D_{H_0}(g_0)}^2 = o_P(1)`. C3 second order: `P_0 Q_0 (g_0 - g_n)^2/(g_0 g_n)`, `P_0 (Qr_{0,n} - Qr_0)(g_0 - g_n)/g_0` with `Qr_{0,n} = E_0(Y | A = 1, g_0(W), g_n(W))`, and `P_0 (H_n - H_0)(g_0 - g_n)` are each `o_P(n^(-1/2))`. This holds when `g_n` converges at `o_P(n^(-1/4))` and `g_n > delta > 0`. C4 the targeted score `P_n D_{H_n}(g*_n) = o_P(n^(-1/2))`, which the fit's score check reports. C5 identification: consistency, no unmeasured confounding, positivity, and for S3 MAR of `Delta_A` and `Delta`. The page also states what fails: a wrong `g_n` makes the estimator inconsistent (single robustness), and a `Qr_n` that does not converge to `Qr_0` leaves a first-order term `P_0[(H_0 - H_infinity)(g_n - g_0)]`, which the reported curve omits |
| objection search | WP302 and Benkeser et al. (2017) record no step above as open. The only defect found is the sign in WP302's display, and it is a print error that the proof itself corrects. Benkeser's vignette calls `iptw_os` "not recommended" relative to `iptw_tmle` and asks for further study. That is a finite-sample remark, not a defect. X21 ships both forms and reports the one-step cells under the declared policy |
| status | `influence_curve` for both forms. No new `InferenceStatus` member |

Write the contract to a new page `docs/technical-reference/adaptive-iptw.md`. Record S1-S5 as
verdict rows in `natural-extension-verdicts.md`, as X15 did for C6.

### 1.3 Definition of done

- `AdaptiveIPTW` is exported from `cleverly.estimators`. `AdaptiveIPTWMethod` is exported from
  `cleverly`, has a `SHORTCUTS` entry, and has an `available_methods` row. Assessment reports
  run on it.
- The exact-law, witness, mutation and refusal tests in section 3 pass. Each refusal has a pre-fit
  test that pins its message. A spy learner asserts zero `fit` calls.
- The registered study `adaptive-iptw` is committed with `publication_policy="reporting"`. Each
  red cell has an owner in "Red-cell owners".
- A default fit of every shipped estimator is bit-identical before and after X21 (3.6 replay).
- The docs, references, evidence row, validation-grid row, method-evidence page, scope and
  refusals rows and natural-extension verdicts are updated. The X21 row leaves the roadmap, and
  X34 enters it if Q1 is accepted.
- `ruff format` and `ruff check` (whole tree), mypy, the fast suite, `python -m tests.prose` with
  `--update` and judged findings, and `nox -s docs` pass. CI is green.

### 1.4 Parity table (target state)

| `drtmle::adaptive_iptw` 1.1.2 | cleverly after X21 | note |
| --- | --- | --- |
| `a_0 = c(0, 1)` | arms of a binary treatment | per-arm fluctuation (D1) |
| `a_0` with several levels | `(n, K)` mechanism | yes |
| `DeltaY` | `delta=` | composite indicator |
| `DeltaA` | `treatment_delta=` | composite indicator |
| `stratify` (missingness regression per arm) | the missingness learner's own design | no keyword |
| `SL_g`, `glm_g` | `treatment_learner` | yes |
| `SL_Qr`, `glm_Qr` | `reduced_outcome_learner` | default as DRTMLE (Q4) |
| `gn=` | X15 `treatment_probabilities=` | yes |
| `cvFolds` | `cross_fit=True`, pooled targeting, unstratified folds | yes |
| `maxIter`, `tolIC` | `Targeting(max_iter=, tol=)` | the shipped relative score rule (D3) |
| `tolg` | `g_bounds=(tolg, 1 - tolg)` | two-sided here, floor only there (D2) |
| `iptw_tmle` | `form="targeted"` | default |
| `iptw_os` | `form="one_step"` | yes |
| `iptw` (no `ci`: "Theory does not support inference for naive IPTW with super learner.") | `result.extra["adaptive_iptw"].untargeted` point estimates, no SE | yes |
| `ci(contrast=c(1, -1))`, `ci(contrast=list(f, f_inv, h, fh_grad))`, `wald_test` | `ate`, `rr`, `or`, X20 contrasts and tests | yes |
| covariance `stats::cov(D)/n` (n - 1, centred) | `make_estimate` convention | D4 |

---

## 2. Design

### 2.1 API

- Engine: `class AdaptiveIPTW(TMLE)` in a new `src/cleverly/estimators/iptw.py`, built the way
  `DRTMLE(TMLE)` overrides hooks (`drtmle.py:283`, `_nuisances` l.779, `_inference_status`
  l.579). `_assessment_method = "adaptive_iptw"`. Constructor keywords: `form="targeted"`,
  `reduced_outcome_learner=None`, and the inherited `TMLE` keywords that apply
  (`treatment_learner`, `missingness_learner`, `g_bounds`, `cross_fit`, `n_folds`, `targeting`
  `max_iter` and `tol`, `alpha`, `n_jobs`, `random_state`, `screen_treatment`).
- Study API: `AdaptiveIPTWMethod(TMLEMethod)` in `methods.py`, `name="adaptive_iptw"`, fields
  `form` and `reduced_outcome_learner`. `estimator_kwargs(longitudinal=True)` raises
  `MethodConfigurationError("adaptive IPTW has no longitudinal derivation")`, mirroring
  `DRTMLEMethod` (`methods.py:861-959`). It has a numpydoc docstring with an Examples block that
  runs in the fast tier. Add it to `EXAMPLE_TARGETS` only if the orchestrator puts it on the task
  spine.
- `IdentifiedEffect.available_methods` (`study.py:2675-2740`) gains
  `MethodAvailability("adaptive_iptw", ...)`. It uses the `variants` predicate, plus the clustered,
  weighted and stratified blockers of 2.6, so the row never reads available and then raises. Add
  the constructor-map entry (`study.py:2882-2886`), the dispatch (`study.py:2913-2922`), and the
  assessment method tuples (`assessment.py:306, 356`).
- `extra["adaptive_iptw"]` holds a frozen `AdaptiveIPTWFit`. Its fields are `form`, `arms`,
  `untargeted` (arm to float), `epsilon` (arm to the tuple of steps), `rounds`, `stop`
  (`"tolerance"` or `"cap"`), `score` (arm to `P_n D_g`), `reduced_learner` (a repr), and
  `bound_active` (the count of rows clipped by `g_bounds`, per arm). Register it in
  `estimators/serialize.py`.

### 2.2 Nuisances

- Add an internal `fit_outcome: bool = True` to `fit_nuisances` (`_nuisance.py:1031`).
  `False` returns an `UnfittedOutcome` marker, like `UnfittedPropensity` (`_nuisance.py:272`).
  Its accessors raise, and no outcome learner runs. The default branch is the unmodified old code
  (`if fit_outcome: <old code>`), so every shipped fit stays bit-identical (3.6).
- The mechanism: the ordinary `(n, K)` propensity for complete data. Under `delta=` or
  `treatment_delta=`, the composite product from `composite_mechanism` (`composite.py:211-255`)
  with its `composite_bounds`. A binary fit uses the `(n, 2)` form (`complement_form`), because
  the fluctuation is per arm.
- The reduced regression: `Qr_a` regresses the outcome on the propensity of arm `a` among rows
  with `Delta_A * Delta * 1{A = a} = 1`. It predicts on every row. Under `cross_fit=True` it uses
  the primary folds, as `reduced_crossfit="pooled"` does. Reuse `reduced._pooled_column`
  (`reduced.py:952`) with `design=g_a`, `target=Y` on the **original** outcome scale (IPTW has
  no outcome bound), `task="classification"` when `Y` is binary and the learner is a classifier,
  else `"regression"`. Call it directly. `fit_reduced(families=("qr",))` refuses a partial refit
  (`reduced.py:572-578`). The design is the **current** `g` (untruncated, as `reduced_designs`
  does), which matches `estimateQrn(gn = gnStar)`.
- Default `reduced_outcome_learner`: the fit's outcome learner, as `DRTMLE._fit_reduced` does
  (`drtmle.py:1113-1176`). The docs say this is a one-dimensional regression and recommend a
  fixed-basis learner (Q4).

### 2.3 Targeting (the `drtmle` loop, as published)

For each arm `a` separately (D1), with `I_a = Delta_A Delta 1{A = a}` and `g = g_n(a | W)`
clipped to `g_bounds`:

1. `psi_naive(a) = P_n[I_a Y / g]`. Fit `Qr` on `g`. `D_g = (Qr/g)(I_a - g)`.
2. `form="one_step"`: `psi_os(a) = psi_naive(a) - P_n D_g`, with curve `I_a Y/g - D_g - psi_os(a)`.
   This curve is centred by construction, so it equals `drtmle`'s `cov` input up to the centring
   constant.
3. `form="targeted"`: loop while `max_a |P_n D_g| > tol` (the shipped relative rule, D3) and
   `round < max_iter`:
   - `H = Qr/g`. Fluctuate `logit g* = logit(clip(g)) + eps H` by logistic MLE on `I_a` with
     offset. Reuse `solve_armwise_bounded_mechanism` (`fluctuation/mechanism.py:576`) with the
     `(n, K)` covariate `reduced_mechanism_covariate` builds (`fluctuation/reduced.py:179-247`).
   - Clip `g*` to `g_bounds`.
   - Refit `Qr` on `g*`. Recompute `D_g = (Qr/g*)(I_a - g*)`.
4. `psi_t(a) = P_n[I_a Y / g*]`, with curve `I_a Y/g* - psi_t(a) - D_g(Qr, g*)`. Both use the
   **refitted** `Qr`, as `adaptive_iptw.R:286-296` does.
5. Build the arm estimates and the stacked curves through `make_estimate`
   (`inference/influence.py:1049`). Contrasts, RR and OR come from the shipped target machinery
   over arm means (`targets/builtin.py:553-610`). The implementer adds no new delta-method code.

Theorem 1 needs only one MLE step: the score equation holds exactly with `H` fixed. The loop is
`drtmle`'s, and it refits `Qr` after each step. Both satisfy C4. X21 follows `drtmle` for parity,
and the contract page says so.

### 2.4 Declared differences from `drtmle` (each pinned by a test)

| id | `drtmle` | cleverly | pin |
| --- | --- | --- | --- |
| D1 | one fluctuation per arm, so `g*_0 + g*_1 != 1` | the same, also at two arms (not the shared tilt DRTMLE uses for a one-column binary mechanism) | witness W5, mutation M4 |
| D2 | `tolg`: floors an estimated `g` (`estimate.R:593-595`), not a supplied one. Trims the offset to `[tolg, 1 - tolg]` (`trimLogit`). Floors the fluctuated prediction only | `g_bounds` clips both sides at every step | the study asserts that no bound binds (as `run_drtmle.R:61-63`). A unit test pins the clip where it binds |
| D3 | stop on `max |P_n D_g| <= tolIC` (default `1/n`), `maxIter = 2` | the shipped relative score rule and `Targeting.max_iter` | the paired runner passes `tolIC = 1e-8`, `maxIter = 100` |
| D4 | `stats::cov(D)/n`: `n - 1` denominator, centred | `make_estimate`'s convention | the equivalence study compares SEs within the shipped margin. The ratio `sqrt(n/(n-1))` is 1.00017 at n = 3000 |
| D5 | the GLM `glm_Qr` path keeps rows with `A == a & DeltaY == 1` (it repeats `trainDeltaY` and omits `DeltaA`, `estimate.R:1146-1150`) | `Delta_A * Delta * 1{A = a}` | equal in effect, because `A` is `NA` wherever `Delta_A = 0` and `Aeqa[is.na] <- FALSE`. A test with missing `A` pins it |
| D6 | the fluctuation GLM retries without `start`, and sets `eps = 0` when `|eps| > 1e3` or the fit fails | the shipped solver, which reports `stop` | the record states the stop reason |
| D7 | a constant `gn` gives `Qr` as the arm mean | the learner on a constant design | a unit test checks the arm mean |

### 2.5 Inference and status

- The reported curve of each arm is the Theorem 1 curve (minus sign) at the final nuisances. The
  arm curves stack. Wald intervals use the shipped reference.
- The status is `influence_curve` for both forms. `_inference_status` returns it unless a later
  row's precedent applies through `precedent_status`. No refused composition reaches a status.
- `untargeted` carries no SE, matching `ci.adaptive_iptw`'s refusal.

### 2.6 Refusals (pre-fit; a spy learner shows zero `fit` calls; one test per row with `pytest.raises(match=re.escape(...))`)

| id | trigger | type | message |
| --- | --- | --- | --- |
| R1 | continuous treatment | CapabilityError | `AdaptiveIPTW weights each row by the probability of its own treatment arm, so it needs an arm-coded treatment. A continuous dose has no arm probability. Use TMLE with shift= or incremental=` |
| R2 | any intervention axis: `shift=`, `incremental=`, `regimes=`, `interventions=`, `learned_rule=`, `policies=` | CapabilityError | `AdaptiveIPTW estimates arm means and the contrasts built from them. van der Laan (2014), Theorem 1, targets the propensity for one treatment-specific mean, and no reviewed result targets it for {axis}. Use TMLE` |
| R3 | `att`, `atc`, `par`, `paf`, an MSM | CapabilityError | `AdaptiveIPTW reports arm means and their contrasts. {target} needs a different weight and a different targeting equation, which no reviewed result gives for this estimator. Use TMLE` |
| R4 | `intermediate=` | CapabilityError | the shipped `available_methods` blocker text (`study.py:2701-2703`) |
| R5 | `weights=` | CapabilityError | `AdaptiveIPTW does not accept weights= yet. A known weight enters the targeting equation by the chain rule, and roadmap item X34 holds that work` |
| R6 | `id=` | CapabilityError | `AdaptiveIPTW does not accept id= yet. Clusters as the sampling unit qualify as a natural extension, and roadmap item X34 holds that work` |
| R7 | `strata=` | CapabilityError | `AdaptiveIPTW does not accept strata= yet. A finite partition of baseline strata qualifies as a natural extension, and roadmap item X34 holds that work` |
| R8 | `targeting_scheme="fold"` | MethodConfigurationError | `AdaptiveIPTW targets the propensity once on all rows, as drtmle does. targeting_scheme='fold' replaces that pooled update with fold-local ones, and no reviewed result covers it` |
| R9 | `cv_evaluation=True` | MethodConfigurationError | `AdaptiveIPTW reports the pooled estimate. cv_evaluation=True evaluates each fold on its own, and no reviewed result covers that for the targeted propensity` |
| R10 | `n_bootstrap > 0` | MethodConfigurationError | `AdaptiveIPTW reports a Wald interval from its influence curve. No registered study measures a bootstrap of the targeted propensity, so n_bootstrap= is refused` |
| R11 | `form` not in the set | ValueError | `form must be 'targeted' or 'one_step'; got {form!r}` |
| R12 | longitudinal data or `longitudinal=True` | MethodConfigurationError | `adaptive IPTW has no longitudinal derivation` |
| R13 | a keyword that only acts on an outcome regression: `outcome_learner` when `reduced_outcome_learner` is given, `q_bounds`, `fluctuation`, and the X22 options `outcome_by_arm`, `iterate`, `stopping`, `step_bound` | MethodConfigurationError | `AdaptiveIPTW fits no outcome regression, so {keyword}= does not apply. Remove it` |
| R14 | X22 `treatment_adjustment=` | CapabilityError | `AdaptiveIPTW is consistent only when its treatment mechanism is. treatment_adjustment= restricts that mechanism to a subset, which makes the estimate rest on an exclusion the data cannot check. Omit treatment_adjustment=` |
| R15 | `reduced_crossfit="nested"` (if the keyword is exposed) | not exposed | the keyword is absent from `AdaptiveIPTW`, so an unknown-keyword `TypeError` is the shipped behaviour |

Each row gets a `scope-and-refusals.md` row. Each message passes the STE prose check.

---

## 3. Evidence

### 3.1 Exact-law construction

The test module is `tests/unit/test_adaptive_iptw_exact.py`. It uses a discrete law in which
`W` takes 6 to 8 support points and `A` is binary or has three arms. Expected values are exact
sums. The pattern follows `tests/unit/test_remainder.py`. For a fixed `g~` (not `g_0`), compute
`Qr~ = E_0(Y | A = a, g~(W))` exactly. Group the support points by the value of `g~`. Choose `g~`
so that two support points share a value and `Q_0` differs between them, so `Q_0 != Qr~` and C3's
second term is nonzero.

### 3.2 Exact tests and nonzero witnesses

| id | test | nonzero by construction |
| --- | --- | --- |
| W1 remainder identity | population targeting: the solved `eps*` gives `P_0 H~ (I_a - g*) = 0` and `psi(g*) - psi_0 = P_0[(Q_0 - Qr*)(g_0 - g*)/g*]` exactly (tolerance 1e-12) | `eps* != 0` (asserted `> 1e-3`) and the remainder `!= 0` (asserted above a named floor of 1e-6) |
| W2 score solved | on a finite sample: `|P_n D_g(Qr, g*)|` is below the fit's tolerance after targeting, and above it at round 0 | the initial score is asserted `> 1e-3` |
| W3 curve sign | on the paper law with oracle `g_0` and exact `Qr_0` on a 2e5-row draw: the curve's SD equals the closed form (arm 1: 0.7623; arm 0: 0.7472; tolerance 1e-2), and the plus-sign curve's SD (1.228, 2.140) is outside it | the difference between the two curves is `2 D_g`, with SD > 0.5 |
| W4 one-step | `psi_os = psi_naive - P_n D_g` with the initial `Qr` and `g`. Its curve has mean zero to 1e-12 | `P_n D_g != 0` |
| W5 per-arm tilt | binary: after targeting, `max |g*_0 + g*_1 - 1| > 1e-6` | asserted |
| W6 composite | missing `Y` and `A`: the indicator is `Delta_A Delta 1{A = a}`. `Qr` is fitted only on those rows, and the exact-law W1 holds with the composite mechanism | rows with `Delta = 0` and `A = a` exist and would change `Qr` |
| W7 known mechanism | with X15's known array on the paper law, `eps != 0`, and the targeted SE is below the known-`g` IPTW SE (0.762 against 0.901 for arm 1) | asserted |
| W8 bound | `g_bounds` binds on a constructed row. The clip is applied at every step, and `bound_active` counts it | asserted |
| W9 `drtmle` fixtures | three small fixtures printed from the pinned image: binary complete, three arms, and missing `Y` with missing `A`. Each has supplied `gn`, `glm_Qr = "qlogis(gn)"` with `family = binomial()`, `tolIC = 1e-10` and `maxIter = 100`. Pin `iptw_tmle`, `iptw_os`, `iptw` and the covariances (rtol 1e-6 in CI; bit-level checks local only, per the CI trap). The Python side uses a test learner that applies `logit` to its one design column, then an unpenalized logistic | the fixture's `iptw_tmle` differs from `iptw` by more than 1e-3 |

### 3.3 Mutation controls

Take a hash-verified backup first. Run one mutation process at a time in the worktree. Record each
result in `X21-progress.md`.

| id | mutation | must fail |
| --- | --- | --- |
| M1 | drop the targeting (`eps = 0`) | W1, W2, W9 (`iptw_tmle`) |
| M2 | flip the sign of `D_g` in the curve | W3, W9 (cov) |
| M3 | fit `Qr` on every row, not on `I_a = 1` | W1, W6, W9 |
| M4 | one shared tilt of `g1` at two arms | W5, W9 |
| M5 | keep the initial `Qr` (no refit after each step) | W9 |
| M6 | the one-step form evaluated at `g*` | W4, W9 (`iptw_os`) |
| M7 | the composite indicator without `Delta_A` | W6, W9 (missing data) |
| M8 | no clip after the fluctuation | W8 |

### 3.4 Refusal, API and record tests

- `tests/unit/test_adaptive_iptw_refusals.py`: R1-R14, each message and type, with zero spy
  learner fits.
- `tests/unit/test_adaptive_iptw_api.py`: `AdaptiveIPTWMethod` round-trips through the study
  API. `available_methods` agrees with the fit for every capability cell: an available row fits,
  and a refused row raises the same reason. `extra["adaptive_iptw"]` pickles. `summary()` prints
  the form, the rounds and the stop reason. The assessment report runs.
- `test_registry.py` needs no new target row, because `ey`, `ey0`, `ey1`, `ate`, `rr` and `or` are
  registered targets. Add the `evidence.md` "Estimator variants" row that names the instruments
  above and the blind spots (no weights, clusters or strata; a fixed-basis `Qr`; laws with a
  bounded propensity).

### 3.5 Registered study `adaptive-iptw`

Modules: `tests/studies/canonical_adaptive_iptw.py` (runner),
`tests/studies/adaptive_iptw_properties.py`, and `tests/canonical/adaptive_iptw/` (`run_study.R`,
`regenerate.py`, `README.md`). It reuses the pinned image `cleverly-drtmle-reference:538a3a2` and
`tests/canonical/drtmle/Dockerfile` byte for byte. A new runner hash is recorded in
`reference_sha256`. Its own `StudyRecord` has its own seed, because the registry refuses shared
datasets. The laws are imported from their modules, not their samplers. Policy: `reporting`,
declared in the record before the run.

Laws (each reuses a DR-TMLE law, as the roadmap requires):

| scenario group | law | `g` learner(s) | `Qr` learner (both implementations) |
| --- | --- | --- | --- |
| P binary | Benkeser et al. (2017) paper law (`canonical_drtmle.draw_from_seed` law; W1 ~ U(-2, 2), W2 ~ Bern(0.5), `logit g = -W1 + 2 W1 W2`, `logit Q = 0.2 A - W1 + 2 W1 W2`). Truth by the existing quadrature `truth()` | `treatment_correct`: logistic GLM with W1:W2. `treatment_rate`: the same GLM plus a declared perturbation `2 n^(-1/3) (1 + W2)` on the logit, with `n` the cell's declared size (a stand-in for an adaptive learner that converges at `n^(-1/3)`). `treatment_wrong`: main-terms GLM (the control) | logistic GLM on `logit(g)`. This is exactly correct on this law, because `Q_0(1, W) = expit(0.2 + logit g_1(W))` and `Q_0(0, W) = 1 - g_0(W)` (Section 1.2, C3) |
| M three arms | `multi_arm_common.law()` (`MultiArmDGP`), as `canonical-multi-arm-drtmle` | `LogisticRegression(C=1e6)` multinomial | logistic GLM on `logit(g)`, `logit(g)^2` and `logit(g)^3` (R: `qlogis(gn) + I(qlogis(gn)^2) + I(qlogis(gn)^3)`). The design test reports this basis's exact-law L2 error to `Qr_0` |
| C composite | `mar_arm_indexed_laws` l1 (binary, missing `Y`) and l3 (three arms, missing `Y` and `A`), as `composite-missing-drtmle` | the laws' oracle mechanisms | the cubic basis above |

Cells (the property families reuse the shipped verdict functions; margins are the shipped
`Margins()` defaults unless a row says otherwise):

| family / cell | role | scenario, n, R | rule |
| --- | --- | --- | --- |
| paired equivalence, all scenarios | n/a | P (correct, rate, wrong; 10-fold cross-fit with supplied folds), P (`treatment_correct_insample`, `cvFolds = 1`), M, C: n = 3,000 (P) and 2,000 (M, C), R = 800 each | the shipped paired-difference rule (`paired_difference_margin_sd` 0.15) on `iptw_tmle` and `iptw_os` estimates and SEs |
| `interval_calibration/correctly_specified` | positive | P `treatment_correct`, n = 3,000, R = 2,400 | the shipped calibration bands (SE ratio [0.93, 1.07], coverage [0.92, 0.98]) for `ey0`, `ey1`, `ate` |
| `interval_calibration/adaptive_rate` | positive | P `treatment_rate`, n = 3,000, R = 2,400 | the same bands |
| `interval_calibration/wrong_mechanism` | control | P `treatment_wrong`, n = 3,000, R = 800 | must fail coverage. Probe: bias about 10 SD, coverage 0 |
| `targeting_necessity` (`ey0`, `ey1`, `ate`; `__targeted` against `__untargeted`) | positive and control | P `treatment_rate`, the same draws as the calibration cell (paired by replicate) | `necessity_verdicts` with a declared displacement threshold of 1.0 |
| `root_n_and_efficiency` (`n_500`, `n_1500`, `n_4500`) and `root_n_rate` | positive | P `treatment_rate`, R = 800 per size | the shipped families (the perturbation shrinks with each declared `n`) |
| `interval_calibration/one_step_*` | reporting | P correct and rate, M, C | the same bands, published under `reporting`. The probe shows the one-step arm-1 coverage at 0.916 to 0.933 under the rate learner. That is a finite-sample property of `iptw_os` that the `drtmle` vignette anticipates |
| `interval_calibration/three_arm`, `/composite_l1`, `/composite_l3` | positive | M, C, R = 800 | the same bands |

No cell is a rejection-rate cell, so no power cell is declared. The design test still computes
each control's discrimination probability (below).

Design test `tests/unit/test_adaptive_iptw_study_design.py` (it runs before the declaration
commit and does no fitting):

- It computes the exact first-order bias slope `d psi / d delta` of the untargeted IPTW on law P by
  quadrature (probe: arm 0 about 0.31, arm 1 about -0.21 for a constant direction). With the
  declared direction `1 + W2`, it gives the control's expected displacement at each declared `n`.
  It asserts that the probability that the control is discriminated, and that the displacement
  passes 1.0 at R = 800, is at least 0.95. Probe: the untargeted bias is 4.2 SD (arm 0) and 3.1 SD
  (arm 1) at n = 3,000.
- It computes the Monte Carlo errors: coverage SE at R = 2,400 is 0.0044 (99% half-width 0.0115),
  the SE-ratio relative error is 1/sqrt(2R) = 1.44%, and the bias in SD units has a 99% half-width
  of 0.053. It asserts that each half-width fits inside its band around the probe values.
- It computes the second-order term `P_0(H_n - H_0)(g_0 - g_n)` at the declared perturbation, at
  each ladder size. It asserts that the term stays below 0.1 SD at n = 3,000, so the positive cell
  is not built to fail. Probe: the targeted bias is -0.04 to -0.07 SD.
- It asserts that `g_bounds = (0.01, 0.99)` never binds on law P under any declared learner:
  `g` lies in (0.119, 0.881), and the largest perturbation at n = 500 is 0.50 on the logit.
- It reports the cubic basis's exact L2 error to `Qr_0` on laws M and C.

Planning probe (not evidence; `_x21_sim_probe.py`, 1,400 draws per cell at n = 3,000, in sample):

| scenario | arm | bias/SD untargeted | bias/SD targeted | SE ratio | coverage targeted | coverage one-step |
| --- | --- | --- | --- | --- | --- | --- |
| correct | 0 | 0.02 to 0.04 | 0.02 to 0.04 | 1.009 to 1.020 | 0.941 to 0.953 | 0.941 to 0.954 |
| correct | 1 | 0.01 to 0.02 | 0.01 to 0.02 | 0.976 to 1.061 | 0.946 to 0.961 | 0.946 to 0.960 |
| rate (c = 2) | 0 | 4.19 to 4.27 | -0.04 to -0.07 | 1.028 to 1.038 | 0.949 | 0.969 to 0.971 |
| rate (c = 2) | 1 | -3.03 to -3.29 | 0.04 to 0.06 | 0.981 to 1.061 | 0.941 to 0.959 | 0.916 to 0.933 |
| wrong | 0 and 1 | about 10 | about 10 | 1.01 to 1.04 | 0.000 | 0.000 |

The SE ratios scatter by about ±4% at 700 draws per seed, which is the reason for R = 2,400 in
the calibration cells. Arm 0's ratio near 1.03 under the rate learner is the cell to watch.

Failure rule and pre-declared policy: `reporting`. A red cell stays red. Its owner row
`X21-<cell>` enters "Red-cell owners" with a declared diagnostic reading. No budget, margin, law,
learner or size changes after a verdict. The one-step cells are pre-routed: if one is red, it is
read as "finite-sample, one-step form". The orchestrator must accept that reading before the run
(Q5).

Budget: Python fits are cheap, because the `g` learners are GLMs and the oracle learners
are cheaper still. That is about 15,000 fits at an estimated 30 to 80 ms each. R `adaptive_iptw`
receives `gn` and uses a GLM `Qr`, so it does about 9,000 fits at an estimated 0.1 to 0.3 s each.
The whole run is estimated at under 2 CPU-hours. The smoke run measures it. If the measured
budget exceeds 1.5 times this estimate, report it before the run. The Python and R phases run
apart. Run nothing else heavy on the machine during the study.

---

## 4. Ordered checklist

- **A0** Wait until X33 merges. Then `git fetch` and `git merge origin/main` into `agent/beta-x21`.
  Create or refresh the worktree venv (`uv pip install -e ".[dev,docs]"`).
- **A1** Re-read every cited site after the merge: `fit_nuisances`, `reduced.py`
  (`_pooled_column`, `_roles`), `fluctuation/mechanism.py`, `fluctuation/reduced.py`,
  `composite.py`, `influence.py` (`make_estimate`, `reduced_correction_parts`), the X15 carrier
  (`data.known_treatment`, `KnownPropensity`), the X22 `Targeting` fields and
  `treatment_adjustment`, the X20 contrasts, `study.py` `available_methods`, `methods.py`,
  `assessment.py`, the status table, and `targeting.md`. Update this plan's file:line map in
  `X21-progress.md`.
- **A2** Baseline: run the fast suite, and record an A/B replay baseline. That is 20 draws each of
  canonical-drtmle, multi-arm DR-TMLE, composite DR-TMLE and canonical TMLE, pickled estimates and
  curves, with the `_x23_replay.py` pattern.
- **B1** `fit_nuisances(fit_outcome=False)` and `UnfittedOutcome`.
- **B2** `estimators/iptw.py`: `AdaptiveIPTW`, `AdaptiveIPTWFit`, the targeting loop (2.3), the
  curves, `serialize.py` registration, and the exports.
- **B3** `AdaptiveIPTWMethod`, `SHORTCUTS`, the top-level export, `available_methods`, the
  constructor map, dispatch, the assessment tuples, and the refusals R1-R14 in one
  `_check_iptw`, before any learner.
- **B4** Replay: the A2 draws must be bit-identical (local), or equal to 1e-12 (CI).
- **C1** W1-W8 and the refusal, API and record tests (3.2, 3.4).
- **C2** Print the W9 fixtures from the pinned image (a small `print_fixtures.R` under
  `tests/canonical/adaptive_iptw/`). Then add the W9 tests.
- **C3** Mutations M1-M8 (3.3), one at a time, from a hash-verified backup. Record each result.
- **D1** Write the study modules, the R runner, `regenerate.py`, the `StudyRecord`,
  `descriptions.py` keys, and the design test (3.5). Run the design test.
- **D2** Run a disposable smoke study (R = 20 per cell) to measure the budget and check the
  schema. Report the budget against 3.5.
- **D3** Declaration commit: the record, margins, policy, sizes and seeds. Push `agent/beta-x21`,
  because the run guard needs a pushed upstream.
- **D4** Run the study once with `python -m tests.canonical.adaptive_iptw.regenerate`, at full
  cores, with nothing else running.
- **D5** Read the verdicts. Add any red owner rows. Commit the artifacts with LF line endings, and
  verify their hashes.
- **E1** Docs:
  - Add the new page `docs/technical-reference/adaptive-iptw.md` (contract 1.2 and design 2.3-2.5).
  - Add the new page `docs/technical-reference/method-evidence/adaptive-propensity-iptw.md`. It
    quotes measured values through `claims.py`, and its tables are generated.
  - Add rows to `validation-grid.md`, the `evidence.md` "Estimator variants" section,
    `technical-reference/index.md` (implementation matrix), `scope-and-refusals.md` (R1-R14) and
    `natural-extension-verdicts.md` (S1-S5).
  - In `references.md`, add WP302 with its locators. Extend both van der Laan (2014) entries to
    record the Theorem 1 sign correction and the numbering evidence. Pin `drtmle`
    `adaptive_iptw`.
  - In the user guide, add the method to `methods-learners.md` and a row to `capabilities.md`.
  - Add the `AdaptiveIPTWMethod` docstring example.
- **E2** Roadmap edits:
  - Delete the X21 row and the X21 section.
  - Add X34 "IPTW compositions: weights, clusters and strata" (readiness: "natural extension:
    chain rule, cluster as the unit, finite partition"; dependency: X21), if Q1 is accepted.
  - Update the cross-references to `#x21-adaptive-propensity-iptw`. Grep `docs/`, `src/` and
    `tests/` for them.
- **E3** Run `python -m tests.prose`, review every finding, then run `python -m tests.prose
  --update` and judge each finding in `tests/prose-report.md`. Run `nox -s docs` with `-W`.
- **E4** Run `ruff format .`, `ruff check .`, mypy, and the fast suite
  (`pytest -q -n auto --dist loadgroup`). Do not run the fast suite beside a study.
- **F1** `git merge origin/main` again. Confirm `gh pr view --json mergeable` is `MERGEABLE`.
  Hand off to the implementation review.

---

## 5. Risks and open questions (with proposed decisions)

| id | item | proposed decision |
| --- | --- | --- |
| Q1 | `weights=`, `id=`, `strata=` qualify under Eligibility, but no comparator has them | refuse in X21 (R5-R7). Add roadmap row X34 after X21 (reserve the ID in TRACKER). This keeps X21 at `drtmle` parity |
| Q2 | the journal version of van der Laan (2014) cannot be read | cite WP302 with its locators. Record the numbering evidence (Benkeser 2017 Section 3.1 against WP302 Theorem 3). Ask the user for the journal PDF if library access exists. If it arrives, the implementer confirms Theorem 1's number and its sign before E1 |
| Q3 | the sign of the `H` term in WP302's display | follow the proof and `drtmle` (minus). Record the print error on the contract page. W3 and M2 pin it |
| Q4 | the default `reduced_outcome_learner` | fall back to the fit's outcome learner, as `DRTMLE` does, for one package rule. The docs recommend a fixed-basis one-dimensional learner (entropy condition (E)). Alternative: refuse without one, as `drtmle` does (`stop("Specify Super Learner library or GLM formula for Qr")`) |
| Q5 | the one-step form under-covers at arm 1 under the rate learner in the probe (0.916 to 0.933) | publish under `reporting`, with the pre-declared reading "finite-sample, one-step form". Ship `form="targeted"` as the default, as `drtmle` recommends |
| Q6 | `treatment_rate` is a declared perturbation, not a real adaptive learner | keep it as the instrument for the rate condition, because it is the only one with an exact first-order bias. Optionally add a reporting cell with a fixed-hyperparameter `HistGradientBoostingClassifier` `g` on law P, paired with `drtmle` through `gn`. Cost: one cell, R = 800 |
| Q7 | laws M and C use a cubic `logit(g)` basis for `Qr`, which is not exactly `Qr_0` there | accept for those laws. The design test publishes the basis error. Their calibration cells read the remaining first-order term if one exists. Alternative: reproduce R's `splines::ns` in Python, which is more parity code for a small gain |
| Q8 | merge drift: nine rows land first and touch `fit_nuisances`, targeting and `available_methods` | A1 re-reads every site. Pin numbers only after the merge |
| Q9 | Windows fixtures against Linux CI | rtol 1e-12 for internal pins and 1e-6 for the R fixtures in CI. Bit-exact checks run only locally |
| Q10 | memory and contention while other studies run | probes at n <= 8,000 and < 4 GB. The X21 study runs alone |
| Q11 | `form="targeted"` with a known mechanism moves the known `g` | intended, as with `drtmle` `gn=` and X15 C5. W7 shows the efficiency gain. The docs say that the reported mechanism is the fluctuated one |

## Orchestrator decisions (2026-10-07)
- Q1: weights (weighted estimating equation), clusters (cluster as the unit) and strata (finite partition) are standard steps. Include each in X21 if the reviewer finds it cheap (code + one study cell each). Reserve X34 only for what is genuinely not cheap.
- Q4: accepted (the reduced learner falls back to the fit's outcome learner).
- Q5: the reviewer must judge whether the one-step under-coverage is a finite-sample property or a defect in the transcription. Pre-route it as reporting only if it is not a defect. This is declared before the run.
- Q6: add one reporting cell with a real flexible propensity learner (honest evidence for the adaptive claim).
- Q7: accepted, with the approximation disclosed on the page.
- Never send user identifiers (email) to external services. Use anonymous access only.
