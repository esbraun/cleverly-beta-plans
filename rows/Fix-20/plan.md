# Fix-20 plan (rev 2): treatment-model covariate screening

Owner: cloud thread "Fix correlation screening defaults". Code: esbraun/cleverly-tmle at main
49d57a71. One cleverly-tmle PR. No registered study, canonical artifact, notebook or published
table uses `screen_treatment`, `screen_threshold`, `min_retain`, `CorrelationScreener` or
`screen_by_correlation` (grep of `tests/studies`, `tests/canonical`, `docs/examples`,
`docs/user-guide`, `docs/getting-started` on main), so no published result moves.

## Findings

F1 (reported by X109). `screen_by_correlation` sets `floor = p` when `min_retain is None`, so the
fallback branch always keeps every column. `ModelSpec(screen_treatment=True)` and
`TMLE(screen_treatment=True)` at defaults are a no-op. Docstrings said `None` "keeps only what
clears it" and called `threshold` an absolute correlation; the code uses it as a p-value cut.

F2 (found here, the larger defect). The screen tests each covariate's marginal association with
the **treatment** (`CorrelationScreener.fit(X, A)` inside the treatment pipeline;
`_retained_covariates` passes `data.treatment`). Both the module docstring and R's
`prescreenW.g`, which the API cites, screen on the **outcome**:

- R `tmle` 2.1.1 (CRAN 2025-08-30, `R/tmle.R`, `.prescreenW.g`, read first-hand from the
  `cran/tmle` mirror): `cv.glmnet(W[Delta == 1, ], Ystar[Delta == 1], family, weights)`, keep the
  covariates with nonzero coefficients at `lambda.min`; if fewer than `min.retain`, fill with the
  columns of largest `|cor(A, W)|`. Default `min.retain = min(ceiling(n.effectiveG / 20), ncol(W))`
  with `n.effectiveG = min(5 * min(table(A)), n)`. `tmle` 1.5.0-1 is the same with
  `min.retain = 2`. Screening is skipped when `ncol(W) < min.retain` or a `gform` is given.
- The rationale in our own module docstring: covariates that predict treatment but not the
  outcome (instruments) inflate the variance of the clever covariate without reducing bias
  (Brookhart et al. 2006; Schisterman, Cole and Platt 2009). A screen on association with `A`
  *keeps* exactly those covariates and drops pure outcome predictors, which are the ones that cost
  nothing in `g`. At large n a p < 0.1 screen on `A` keeps every non-null predictor of `A`, so it
  approaches a no-op; at small n it is the wrong selection. Either way it does not do what the
  documentation promises.

F3. Inside the pipeline the screen never sees observation weights: `fit_learner` routes
`sample_weight` only to the final step (`_qualified("sample_weight", step_name)`), while
`_retained_covariates` (the reported set) passes weights. So the reported retained set can
differ from what each fold fits even on the full sample.

## Decision (on statistical merits)

Screen on the outcome, conditional on treatment, with a cross-validated lasso; drop the p-value
threshold.

1. **Target.** Fit the screen on the rows with a recorded outcome (and recorded treatment) of the
   training fold: a squared-error lasso of `Y` on standardized `W` with the treatment partialled
   out (Frisch–Waugh–Lovell: regress `Y` and each column of `W` on the treatment's design, with
   intercept and weights, then lasso the residuals). For squared loss this equals a lasso with the
   treatment terms unpenalized. Treatment design: the treatment column for binary or continuous
   treatment; indicator columns (reference dropped) for a categorical treatment; the columns of a
   vector treatment.
   - Why conditional on `A`, which deviates from R (R lassos `Ystar` on `W` alone): an instrument
     is marginally associated with `Y` through `A`, so a marginal outcome screen keeps it when the
     treatment effect is large. Conditional on `A` (and the measured confounders in the same
     lasso) an instrument has coefficient zero. This is the outcome-model step of the
     outcome-adaptive lasso (Shortreed and Ertefaie 2017), which conditions on treatment for the
     same reason. Source reading for Shortreed and Ertefaie goes to the local research thread
     before the PR cites it; the R source above is read already.
   - Squared loss for every outcome type (binary included): this is a screen, not the outcome
     model; FWL makes the unpenalized treatment exact only under squared loss, and the selected set
     is what matters. R uses the outcome family; the difference is recorded in the docs.
2. **Penalty.** Weighted K-fold cross-validated lasso on the training fold's rows, `lambda.min`
   as R uses, deterministic inner folds (contiguous `KFold` with a fixed split, no RNG), K = 5
   capped by rows. Implemented with scikit-learn `LassoCV` on the residualized, standardized
   design (`sample_weight` supported since 1.x; check the floor in `pyproject.toml`).
3. **Floor.** `min_retain=None` resolves to R's default `min(ceil(n_eff / 20), p)`, with `n_eff =
   min(5 * smallest arm count, n)` for a binary or categorical treatment (weighted counts are not
   used, as in R) and `n_eff = n` otherwise; never below 1. An explicit integer is clipped to
   `[1, p]` as now. If the lasso keeps fewer than the floor, fill in order of entry on the lasso
   path (the largest `lambda` at which each coefficient first becomes nonzero), then by
   `|partial correlation with Y given A|` for columns that never enter. This replaces R's
   `|cor(A, W)|` fill, which re-admits the strongest treatment predictors (instrument-prone),
   contradicting the screen's purpose. Recorded as a deviation.
4. **Remove `screen_threshold`** everywhere (`ModelSpec`, `TMLE`, `DRTMLE` and every engine that
   takes it, `CausalStudy` routing tables in `methods.py`, `screen_by_correlation`'s `threshold`,
   `DEFAULT_THRESHOLD`). No compatibility per CLAUDE.md. Callers, tests and docs updated in the
   same PR.
5. **Rename the public objects** to say what they do: `CorrelationScreener` →
   `OutcomeLassoScreener`, `screen_by_correlation` → `screen_by_outcome`. `correlation_strength`
   stays (CTMLE uses it for ordering). Exports in `cleverly.learners`, `docs/api/learners.md`,
   `docs/api/object-index.rst` updated.
6. **Plumbing.** The screen step needs `Y` and the outcome-recorded mask per training fold.
   - Pass them as fit parameters routed to the pipeline's screen step (`screen__outcome`,
     `screen__outcome_recorded`, and `screen__sample_weight`, fixing F3). Extend `fit_learner`
     with an optional `screen_inputs` mapping (or equivalent) that it qualifies to the step named
     `"screen"`; `cross_fit_predictions` subsets those arrays by the fold's fit rows exactly as it
     subsets `groups`. Every call site that fits a screened treatment learner passes them:
     `_nuisance.py` (point plan and the vector/policy plan at ~3120), `drtmle.py` (slab
     mechanisms at ~1110 and the targeting mechanism at ~1383), and any `tmle.py` path that refits
     the treatment learner (bootstrap, influence refits). The implementation enumerates them by
     grep for `_screened(` and `screen_treatment`.
   - Predictions use only `X` (the selector's `transform`), so held-out rows never need `Y`.
   - `_retained_covariates` (the reported full-sample set) calls the same function with the same
     inputs and weights, so the report matches a no-fold fit exactly (test below).
   - A fit where the outcome is not available to the treatment model at that point refuses
     `screen_treatment=True` explicitly with the reason, rather than falling back to the
     treatment screen. Implementation lists each such route (e.g. engines that fit `g` before or
     without an outcome, if any).
7. **Refusals unchanged in scope:** known mechanism, CTMLE derivative strategy, ATMLE and the
   plug-in robustness-value `screened` key keep their refusals; their messages are reworded only
   where they name the correlation screen or the threshold.

## Tests (fast tier)

- Nonzero witnesses (CLAUDE.md "exact-law checks are blind"): a law with confounder `C`
  (affects `A` and `Y`), instrument `Z` (affects `A` only, strong), precision variable `P`
  (affects `Y` only), noise `N`; large treatment effect. At n = 2,000 the screen keeps `C` and
  `P`, drops `Z` and `N`. Deliberate-mutation controls, each must fail the test: screening on `A`
  (keeps `Z`, drops `P`); marginal `Y ~ W` without partialling `A` (keeps `Z` under the large
  effect); `floor = p` at `None` (keeps all).
- Default floor: `min_retain=None` resolves to `min(ceil(n_eff/20), p)` on a binary treatment
  with a rare arm, and to `ceil(n/20)` capped by `p` on a continuous treatment.
- Fill order: when the lasso keeps nothing, the floor is filled by path-entry order (constructed
  case with known order).
- Weights: duplicating rows equals integer weights (screen output identical); the reported set
  equals the pipeline's support on a single all-rows fit (F3 control: fails if the screen step
  drops the weights).
- Fold leakage: per-fold support depends only on training rows (perturbing held-out `Y` leaves
  every fold's support unchanged).
- Categorical and vector treatment designs partialled correctly (a covariate associated with `Y`
  only through a non-reference arm is dropped).
- Missing outcome: rows with unrecorded `Y` are excluded from the screen.
- Determinism: two fits give identical supports.
- Existing tests that use `screen_threshold`/`min_retain` (listed by grep: `test_learners.py`,
  `test_causal_study.py`, `test_drtmle_crossfit.py`, `tests/e2e/test_variants.py`,
  `test_treatment_covariates.py`, refusal tests) are rewritten for the new API. The DRTMLE slab
  test's `gap(plain) > 1e-3` vacuity guard stays and must still bite.
- End-to-end: `TMLE(screen_treatment=True)` on the witness law reports retained `(C, P)` and its
  ATE stays within the usual fast-test tolerance of the unscreened fit's truth; a mutation
  control is not needed here (the unit witnesses carry it).

## Docs

- Docstrings: `screeners.py` (module, functions, class), `methods.py` `ModelSpec`, `tmle.py`,
  `drtmle.py`, `_nuisance.py` parameter docs.
- `docs/technical-reference/point-treatment-tmle.md` (settings row ~623, `W_g` ~1085, refusal
  ~1464), `validation-methods.md` (`screened`, `pipeline` rows), `scope-and-refusals.md` (~809),
  `collaborative-tmle.md`, `dr-tmle/supported-estimands.md`, `dr-tmle/targeting.md`: state the
  estimand-neutral selection rule, the R deviations (conditional on `A`, squared loss, fill
  order) and the bias condition: dropping a confounder from `g` costs nothing when the outcome
  model is consistent, and biases the estimate when it is not.
- X109 PR B (`claude/x109-b`, thread "Add user guide capability map") adds
  `docs/user-guide/settings.md` and `methods-learners.md` rows that describe the current
  (correlation-with-treatment) screen. This PR builds on X109 B after it merges, and rewrites
  those rows. If X109 B is still open when this PR is ready, coordinate through the coordinator
  so the later PR carries the settings rows.
- Prose procedure: `python -m tests.prose`, judge findings, `--update`, ledger reasons.

## Studies

None required. No registered study uses screening; this is a correctness fix of an optional
preprocessing step whose properties are pinned by the unit witnesses above. If review asks for
evidence on the variance claim, the plan adds a small registered property study (n ladder,
instrument strength), but that is not a claim this PR makes: the docs state the rule and its
bias condition, not a variance gain.

## Rev 2: remediation of review 1 (`plan-review.md`)

Rev 2 supersedes rev 1 wherever they differ.

- **B1 (default floor).** Keep R's default `min(ceil(n_eff / 20), p)`. It means the default screens
  only when `p > n_eff / 20`, which is R's intent: `prescreenW.g` is a high-dimensional device, and
  R's automate mode turns it on only when `p >= n_eff / 4` (tmle.R:1777). The docs say so in plain
  words, with the threshold. Witness tests pass `min_retain=1`; one test pins that the default floor
  equals `p` at small `p` and drops covariates once `p > n_eff / 20`. The end-to-end test uses
  `min_retain=1`. F1 is then a documentation fix plus a principled default, not "screen harder".
- **B2 (non-point designs).** One unit-level support per training set, applied as a fixed column
  mask. `screen_support(train_units) -> bool over W_g` runs on the training units' `(W_g, A, Y,
  outcome recorded, weights, clusters)`; it is memoized per training set and reused by every
  treatment-side fit of that set (propensity, dose hazard table, policy classifier, vector chain
  rule), so all of them and the report read the same covariates. `cross_fit_predictions` gains
  `column_masks` (one mask over the design's columns per fold, plus one for the in-sample fit),
  and the learner is wrapped per fold with a stateless `ColumnMask` step. The mask covers the
  `W_g` columns only: bin blocks, shifted-treatment and earlier treatment-component columns are
  always kept. DRTMLE `fit_inner_designs` computes the support of each leave-two-out training set.
  The `CorrelationScreener` pipeline step is removed; `_screened` becomes the mask wrapper.
- **B3.** Citation corrected: R fills with `order(abs(cor(A, W)))` ascending, the weakest treatment
  predictors (likely unintended; no rationale in the source). The fill here is lasso path-entry
  order (the covariates the outcome model would admit next), then `|partial correlation with Y
  given the treatment basis|`. Justified on its own terms: it extends the same outcome criterion.
- **S1 (witness).** Before committing, measure keep rates over 200 seeds at the chosen n. Primary
  assertion: path-entry ranking (C and P enter before Z and N), which is robust under lambda.min.
  Exact-selection assertion on a constructed sample where Z and N are exactly orthogonal to the
  outcome residual after partialling (Gram-Schmidt on the sample). Each mutation control (screen on
  A; marginal Y ~ W; floor = p at the default with `p > n_eff/20`) is checked to fail on all 200
  seeds; the seed sweep is a one-off script recorded in `rows/Fix-20/`, not a test.
- **S2.** Treatment basis: binary, one column; categorical, arm indicators (reference dropped);
  continuous, a natural cubic spline (`SplineTransformer`, 4 interior quantile knots, degree 3,
  intercept removed); vector, a spline per component. The witness set gets a nonlinear-dose case.
- **S3.** The lasso design is `[W, W x T_lin]` where `T_lin` is the linear treatment term (the
  binary column, the arm indicators, or the centred continuous dose). A covariate is kept if its
  main or any interaction coefficient is nonzero. Witness: `Y = (2A - 1) C`, C -> A, C kept.
- **S4.** The weights test compares at a fixed penalty (path coefficients) with duplication
  against integer weights, not the CV choice.
- **S5.** Inner folds: `GroupKFold` on cluster codes when present, otherwise a permutation seeded
  from the fit's `random_state` (the same seed source the fold builder uses). Five folds, capped
  by the number of groups or rows.
- **FWL nit.** Partialling is done once on the training set; the CV choice of penalty then runs on
  residuals. Stated in the docs as a property of the rule, not equivalence to glmnet.
- **S6.** Routes: `fit_nuisances` propensity (point, dose hazard table, policy classifier, vector
  chain rule), DRTMLE `fit_inner_designs` (drtmle.py:1100-1112; drtmle.py:1383 is the fit-count
  planner and only needs the signature), `plan_nuisances` (signature), `cross_fit_companion`
  (refused today, stays refused), IPSI (reuses the propensity). No `tmle.py` route fits g outside
  `fit_nuisances`.
- **S7.** Add to the rewrite list: `test_adaptive_iptw_api.py`, `test_oat_per_arm_support.py`,
  `test_composite_missing_data.py`, `test_known_treatment_mechanism.py`,
  `test_omitted_variable_plugin_refusals.py`, `test_ctmle_derivative_strategy.py`.
  `_mechanism_stack.py` stops string-matching the class name and reads the recorded support
  instead (the `screened` key fires when the support kept every covariate, as now). The screen runs
  on `W_g` only.
- **S8.** Recorded deviation: the missingness model is not screened (R screens `g.Delta` with the
  same set). The outcome-missingness model enters the clever covariate the same way; leaving it
  unscreened keeps it consistent whenever its learner is, and adds no instrument variance from the
  screen's point of view. Docs say so.
- **S9.** Recorded deviation: `n_eff = n` for a continuous or vector treatment. R's
  `5 * min(table(A))` is a binary-treatment rule (`tmle` takes binary A only); applied to a
  continuous A it gives 5 and a floor of 1, which is an artefact.
- **Nits.** Docs reword validation-methods.md (`screened`) and `sensitivity/_summaries.py:68`.
  Canonical R runners set `prescreenW.g=FALSE`; nothing to change there.

## Decision for Eric

None expected: no published result changes. If review finds a published table or notebook that
uses screening, that becomes a decision card.
