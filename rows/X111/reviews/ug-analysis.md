# Docs review: user-guide analysis pages

Scope: `docs/user-guide/estimands.md`, `data-design.md`, `reading-output.md` and
`results-assessment.md` in `esbraun/cleverly-tmle` at `origin/main` d30703e (PR #750). Method:
read each page end to end, then check each claim against the source, the owner pages of
`docs/technical-reference/`, and a local install of that SHA (a venv with the declared
dependencies, `PYTHONPATH=src`). Nothing was edited. Where a finding rests on a run, the run is
named. A **guess** is marked as such.

Counts: **STALE 10, MISSING-USE 9, MISSING-PAGE 3** (22 findings). Sizes: S under half a day,
M about a day, L several days.

## Suggested roadmap groups

| group | findings | why one row |
| --- | --- | --- |
| G1 Intervals, bootstrap and bands (point treatment) | UG-01, UG-02, UG-03, UG-04, UG-13, UG-20 | one new "Confidence intervals" section plus corrections to the same paragraphs |
| G2 Assessment and refutation | UG-05, UG-06, UG-07, UG-14, UG-15, UG-16, UG-21 | all in `results-assessment.md`; the page is 1,433 lines and the split (UG-21) decides where the rest land |
| G3 Design page | UG-08, UG-09, UG-17 | all in `data-design.md`; one pass over the `PointTreatment` fields |
| G4 Estimands page | UG-10, UG-11, UG-12, UG-18, UG-19 | all in `estimands.md` |
| G5 Front door and examples | UG-22 | cross-links from the four pages to the notebooks that use the feature; best done after G1 to G4 land so the links point at final sections |

IDs below are stable.

## STALE

### UG-01 Few-cluster floors stated as universal

- **kind** STALE, **size** S
- **where** `data-design.md:46-49`; `results-assessment.md:237-243`. `results-assessment.md:204-210`
  does state the exception, so the two paragraphs of one page disagree.
- **evidence** `src/cleverly/_inference_status.py:108-190`: `FEW_CLUSTER_THRESHOLD = 40`,
  `DEFAULT_POINT_INTERVAL_CLUSTERS = 10`, `DEFAULT_LONGITUDINAL_INTERVAL_CLUSTERS = 20`, and
  `CLUSTER_INTERVAL_FLOORS` with in-sample TMLE 6, fold-evaluated TMLE 8, cross-fitted DR-TMLE
  with a declared mechanism 8, in-sample LTMLE 6, cross-fitted LTMLE 4 (the measured contrast
  only). The "below 3 gives no interval" and "t with J-2" parts are right
  (`MINIMUM_T_REFERENCE_CLUSTERS = 3`).
- **fix** Say "10 clusters for most fits, 20 for longitudinal ones, and lower for the one contrast
  a registered study measured", and link the floor table. Do not repeat the numbers on two pages.
  The owner page `technical-reference/inference.md:525` has the same simplification
  ("J below 10 (20 for LTMLE)") and needs the same edit.

### UG-02 The simultaneous band is on by default

- **kind** STALE, **size** S
- **where** `results-assessment.md:246-251` ("Use `Inference(simultaneous=True)` when ... the band
  it adds"); the examples at `:1129`, `:1183`, `:1225` pass `simultaneous=False` with no
  explanation.
- **evidence** `src/cleverly/methods.py:788-791`: `simultaneous=None` is "a band everywhere
  else". Run: `study.estimate(CounterfactualMean(), ...)` on `make_linear_ate` prints a
  "Simultaneous 95% bands" block and `result.simultaneous` is
  `SimultaneousBands(rows=2, ...experimental)` with no request.
- **fix** Open the paragraph with "A result with several estimates carries a band by default;
  `Inference(simultaneous=False)` turns it off." Explain once why the examples turn it off.

### UG-03 Interval-scale paragraph omits the exceptions and the column that reports the scale

- **kind** STALE, **size** S
- **where** `results-assessment.md:35-43`.
- **evidence** `technical-reference/inference.md:39-110`: a difference gets the MOVER interval only
  when its components are recorded; `att`, `atc`, a contrast over more than two arms, a median
  over repeated splits and a survival risk difference keep `interval_scale == "identity"`. The
  scale is in `estimate.interval_scale` and `to_frame()`; `effective_df` carries the t degrees of
  freedom. Run (n = 400, continuous outcome): the summary shows the "widened on the side where a
  skewed outcome ..." note and no `df` column, because the df is 250 or more
  (`technical-reference/inference.md:109`: the column appears below 250). The page says "the `df` column of the
  summary says how much" without that condition.
- **fix** Add the exception list in one sentence, name `interval_scale` and `effective_df`, and say
  the `df` column appears below 250 degrees of freedom.

### UG-04 `reading-output.md` never mentions the note that most continuous summaries print

- **kind** STALE (incomplete against current output), **size** S
- **where** `reading-output.md:120-140` ("Labels, warnings and notes").
- **evidence** Run at n = 400: the first note of nearly every
  continuous-outcome summary is the skew-widened interval note quoted in UG-03. The page lists
  the notes a reader meets and omits the most common one.
- **fix** One sentence and a link to `results-assessment.md#reading-a-summary`.

### UG-05 Cost classes of `assess()` list the wrong refit operations

- **kind** STALE, **size** S
- **where** `results-assessment.md:519-523`: "`refute()` and `benchmark()` refit nuisance models.
  Point-treatment `truncation_curve()`, `missingness()`, and `tipping_gamma()` retarget".
- **evidence** `src/cleverly/assessment.py:5490-5510`: the `marginal_bounds` capability row declares
  `execution="refit"`. Run: `result.assess()` lists "worst-case bounds: not run by default because
  it refits the models" and the next step "pass `include_refits=True`". `simulated_confounding`
  also refits (it needs a grid, so the page's reason differs).
- **fix** Add `marginal_bounds()` to the refit class, or replace the list with "read the cost class
  from the capability row", which the page already says two paragraphs later.

### UG-06 Generated-outcome scope sentence is too narrow

- **kind** STALE, **size** S
- **where** `results-assessment.md:667-668`: "Generated outcomes apply only to identified additive
  contrasts for binary point treatments."
- **evidence** The refusal table in `technical-reference/validation-methods.md:3996-4025`
  (backed by `refute.py:_GENERATED_TESTS` and the process classes) admits arm levels, ratios,
  natural-course targets, regimes, incremental, policy and MSM targets, Gaussian, bounded and
  Bernoulli outcomes, continuous-dose policy targets, and longitudinal held-history fits with
  `LogisticHazardOutcome` and `MultinomialHazardOutcome`. `survival.md:775` already uses them.
- **fix** Replace with the sentence "what each fit admits is in the refusal table" plus a short
  table by fit type. See UG-14 for the process classes.

### UG-07 Counts of simulated-confounding stops disagree with the code and with the owner page

- **kind** STALE, **size** S
- **where** `results-assessment.md:1289-1296` ("Two stops ... A third ... Twelve ... all fifteen").
- **evidence** `src/cleverly/sensitivity/_simulated_confounding_request.py:516-534`
  `_FIT_WIDE_RULES` has 18 entries (longitudinal, result_type, projection, risk_ratio_tilt,
  missing_estimator, repeat_provenance, optimal_rule, learned_rule_level, learned_rule_splits,
  binary_estimator, continuous_estimator, outcome_family, weight_kind, weight_provenance,
  undeclared_weights, identification, functional, provider). The owner page
  (`validation-methods.md:2210-2232`) says "twelve" and "fourteen". Three numbers, none match the
  list. No test pins a count.
- **fix** Drop the counts on the reader page and link the table. Fix the owner page to match
  `_FIT_WIDE_RULES` and, ideally, test that the table lists every rule name.

### UG-08 Fold evaluation with strata now runs

- **kind** STALE, **size** S
- **where** `data-design.md:61-63`: "Fold targeting and fold evaluation refuse them".
- **evidence** `roadmap.md:1033-1090` (X28, delivered); `point-treatment-tmle.md:557`;
  `tests/unit/test_fold_evaluated_strata_exact.py`. Run: `CrossFitting(n_folds=5,
  fold_evaluation=True)` with `strata=("V",)` and `ATE()` returns `ate`, `ate[V='hi']`,
  `ate[V='lo']`, all labelled `supported`. `targeting_scheme="fold"` still refuses and names X61.
- **fix** Split the sentence: fold targeting refuses strata (X61); fold evaluation runs for the arm
  means, their contrasts, regime means and the learned-rule value, supported for the arm means
  and ATE with `repeats=1` and pointwise intervals. Link the X28 contract.

### UG-09 Public name of the fold-evaluation setting

- **kind** STALE (naming), **size** S, low severity
- **where** `data-design.md:52` (`cv_evaluation=True`). `estimands.md` uses
  `CrossFitting(fold_evaluation=True)` throughout.
- **evidence** `methods.py:974` maps the estimator keyword `cv_evaluation` to
  `CrossFitting.fold_evaluation`; the typed API reads `fold_evaluation`.
- **fix** Use `CrossFitting(fold_evaluation=True)` on reader pages. The owner pages still use
  `cv_evaluation` for the estimator keyword, which is correct there.

### UG-10 Dose-response support label is incomplete, and the page does not say `CausalStudy` is not wired

- **kind** STALE, **size** S
- **where** `estimands.md:640-649` and the section start at `:594`.
- **evidence** `technical-reference/dose-response.md:197-232` and
  `estimators/dose_response.py:728-850`: a continuous outcome needs `q_bounds=`; a binary outcome
  with baseline strata has supported pairs but an experimental band; the continuous band is
  experimental; in-sample and weighted fits run under the experimental label. The same page says
  "`CausalStudy`: not wired. Fit `DoseResponseTMLE` directly", so a reader of an "Estimands" page
  will try `study.estimate(...)`.
- **fix** One sentence on how to call it, a three-row label table or a link, and a pointer to
  `result.assess()` (see UG-19).

## MISSING-USE

### UG-11 Learned-rule section claims a 25x cost with no source

- **kind** MISSING-USE (unverified claim), **size** S, **guess**
- **where** `estimands.md:271-272` ("a fit takes about 25 times as long as the default rule").
- **evidence** None found in `point-treatment-tmle.md`, `learned-rule-ep.md` or the roadmap; no
  timing in the study pages. This may be true, but a reader page may not carry a number that no
  owner page states.
- **fix** Cite the study's timing, or say "slower, because the curve picks its flexibility inside
  each fold".

### UG-12 Policy declarations the page never shows

- **kind** MISSING-USE, **size** M
- **where** `estimands.md:462-545` (modified treatment policies).
- **evidence** Exported and tested, absent from the four pages and from `docs/user-guide/`:
  `cleverly.interventions.Randomizer` and `ModifiedPolicy(randomizer=...)`
  (`point-treatment-tmle.md:2644`, `:2808`); `Support` for a declared dose support and
  `PointTreatment(treatment_support=, dose_atoms=)` (`point-treatment-tmle.md:2775`,
  `validation-methods.md:944`); the policy-mean estimand `ModifiedTreatmentPolicy` (only the
  contrast `ModifiedTreatmentPolicyEffect` is shown, though `results-assessment.md:1239` uses
  the mean); `IncrementalMean`; `RegimeMean` only through `RegimeContrast`. `ratio="classifier"`
  at `:487` does not say it is `ModelSpec(ratio=...)` (`methods.py:456-461`).
- **fix** Add to the policy table: `Randomizer`, dose `Support`, and the mean-level estimands.
  Name `ModelSpec(ratio="classifier")` where `ratio=` first appears.

### UG-13 Point-treatment bootstrap, confidence level and band options are not on any reader page

- **kind** MISSING-USE (and MISSING-PAGE for the section), **size** M
- **where** `results-assessment.md:176-181`, `:169-170` mention `bootstrap sd` and
  `estimate.bootstrap.support` but no page says how to ask for them; the confidence level
  (`Inference(alpha=)`) is never shown.
- **evidence** `methods.py:777-841`: `alpha`, `n_bootstrap`, `bootstrap_resampling`,
  `n_multiplier`, `multiplier_kind`, `band_scale`, `band_reference`. `point-treatment-tmle.md:353,
  :392`: `n_bootstrap > 0` runs under the experimental label (X55, F2); only the default band
  (Mammen, logit, normal, 10,000 draws) is measured. `grep n_bootstrap docs/examples/*.ipynb`
  returns nothing, so no tutorial shows it either. Longitudinal and survival pages do
  (`longitudinal.md:392-443`, `survival.md:692`).
- **fix** A "Confidence intervals, the bootstrap and bands" section with one example and the
  support label of each option. Link the owner rows rather than copying them.

### UG-14 Generated-outcome examples show only the Gaussian process

- **kind** MISSING-USE, **size** S
- **where** `results-assessment.md:587-621`.
- **evidence** `cleverly.validation` exports `BernoulliAdjustmentOutcome`,
  `BoundedAdjustmentOutcome`, `LogisticHazardOutcome`, `MultinomialHazardOutcome`;
  `GaussianIndependentOutcome` is the `dummy_outcome` default. The tech-ref requires the process
  family to match the fit's outcome family (`validation-methods.md:4009`). Binary outcomes are
  the usual case in the tutorials; the notebooks use `BernoulliAdjustmentOutcome` and
  `BoundedAdjustmentOutcome`, the page does not name them.
- **fix** A table: outcome family to process class, with the `q_bounds` rule for the bounded
  one.

### UG-15 Refutation arguments and four tests are undocumented on the page

- **kind** MISSING-USE, **size** M
- **where** `results-assessment.md:587-713`.
- **evidence** `refute.py:848-859` `_KNOWN_TESTS` has ten names. The page explains placebo,
  random_common_cause, subset, dummy_outcome, simulated_outcome and bootstrap_measurement_error.
  `negative_control_outcome`, `future_treatment`, `plasmode` (only in a checkpoint list) and
  `bootstrap_stability` (same) get no explanation. Arguments not on the page:
  `negative_control_outcome`/`negative_control_kind`/`negative_control_floor`,
  `future_treatment_control`/`future_treatment_node`, `subset_fraction`, `placebo_mode`,
  `seed_spread`, `noise_nodes`, `outcome_bands` (`EquivalenceBands`), `measurement_error_rule`
  (`EmpiricalInclusionRule`), `sampling="units"|"clusters"` (the page covers `sample_limit` only).
  Owner: `validation-methods.md:2970-2992`, which says "seven operations" (line 2976) above a nine-row table
  that omits `future_treatment`, so fix that sentence too.
- **fix** See UG-21 (a refutation page).

### UG-16 `CoverageStudy` is the reader's tool to check their own configuration and is not mentioned

- **kind** MISSING-USE, **size** M
- **where** `results-assessment.md` (no section); only `examples/plots.ipynb` uses it.
- **evidence** `cleverly.validation.CoverageStudy`, `summarize_replications`
  (`validation-methods.md:4073-4113`): coverage, root-n bias, SE ratio, retained failures,
  mixed-status summaries. The page's own advice for an `experimental` label is "no study covers
  this"; this is the way to run one on your own law.
- **fix** A short section under the support-label material: when to run it, what the three
  numbers mean, and that its result does not change the label.

### UG-17 `PointTreatment` fields missing from the design page

- **kind** MISSING-USE, **size** M
- **where** `data-design.md:18-115`.
- **evidence** `study.py:489-640`. Not on the page: `treatment_adjustment` (only in
  `methods-learners.md:536`, under "Targeting and bounds"), `outcome_family`, `weights_estimated`
  (named in `results-assessment.md:205` before any page defines it; the inference-status effect
  is in `_inference_status.py`), `treatment=[...]` with `continuous_treatment=` and
  `treatment_support=`/`dose_atoms=` (a vector treatment; `estimands.md:515` shows `JointPolicy`
  but the page that declares the design does not show the declaration; `test_vector_study_spine.py`
  shows the study spine runs it). The docstring also lists in-sample per-arm outcome-adaptive
  C-TMLE as a method that takes `treatment_missingness`; `data-design.md:201-204` names only
  TMLE and DR-TMLE.
- **fix** One short subsection per field group, linking the owner contracts.

### UG-18 `ControlledDirectEffect` section has no example and omits its arguments

- **kind** MISSING-USE, **size** S
- **where** `estimands.md:658-662`.
- **evidence** `study.py:3003-3028`: `contrast=` accepts ATE, ATT, ATC, RiskRatio, OddsRatio or
  `ConditionalContrast`; `intermediate` is 0 or 1. The design side is one bullet in
  `data-design.md:64-65`. `datasets.make_cde` exists.
- **fix** A five-line example with the design declaration, the estimand, and the sentence on the
  two levels.

### UG-19 `MSMProjection` section has no example, and the dose-response section omits assessment

- **kind** MISSING-USE, **size** S
- **where** `estimands.md:581-592`; `:594-649`.
- **evidence** `msm-projections.ipynb` exists and is not linked from the page (see UG-22).
  `dose-response.md:235-245`: `result.assess()`, `support()`, `score_equations()`, `nuisance_models()`
  and `influence()` all run on a dose-response fit; no reader page says so.
- **fix** One example for the MSM section and one sentence for the assessment of the curve.

## MISSING-PAGE

### UG-20 No page for the confidence-interval choices of a point-treatment fit

- **kind** MISSING-PAGE, **size** M
- **where** n/a; fold into UG-13 as one section.
- **evidence** Four places each say a piece of the answer (`results-assessment.md:35-43`, `:176-181`,
  `:237-263`, `data-design.md:46-57`), none links the others. A reader who wants "which interval do
  I get and how do I change it" assembles it from three pages and the owner page.
- **fix** Deliver UG-13 as a section that the other three paragraphs link to, and delete the
  repeated cluster paragraph from `results-assessment.md:237-243`.

### UG-21 No refutation page, and `results-assessment.md` carries owner-page material

- **kind** MISSING-PAGE, **size** L
- **where** `results-assessment.md` (1,433 lines; the next-longest user-guide page is
  `longitudinal.md` at 1,096).
- **evidence** The page covers reading, the battery, support labels, result structure, contrasts,
  diagnostics, sensitivity, simulated confounding, persistence and cache memory. Lines 311-455
  (support and load tables), `:976-1353` (simulated-confounding replay contracts) and
  `:357-385` (named tests) are contract text that `technical-reference/validation-methods.md`
  owns, and the writing guide asks reader pages to link such facts rather than restate them
  (`writing-for-readers.md`, "Facts a reader page borrows"). The `unlinked-claim` rule does not
  catch these because they are not study-status claims.
- **fix** Split into: read and save results; the assessment battery; sensitivity; refutation (UG-14,
  UG-15, UG-06); and move the contract paragraphs behind links. Run the reader review the guide
  requires for a rewritten page.

### UG-22 The four pages link almost no tutorial that uses the feature they explain

- **kind** MISSING-PAGE (cross-links), **size** S
- **where** `estimands.md` (links 2 of 22 notebooks), `data-design.md` (0), `reading-output.md`
  (0), `results-assessment.md` (1: `plots`).
- **evidence** `grep examples/<name>` over the four pages. Applicable and unlinked: `interventions`,
  `dose-response`, `msm-projections`, `population-impact`, `conditional-effects` and `schedules-and-intensity`
  for `estimands.md`; `randomized-pilot`, `survey-nonresponse` (weights and missing outcomes) and
  `trial-with-external-data` for `data-design.md`; `point-treatment-tmle`, `cross-fitting` and
  `collaborative-tmle` (refutation, simulated confounding, marginal bounds) for
  `results-assessment.md`. `covariate_balance` and `marginal_bounds` appear in `plots.ipynb`
  and `point-treatment-tmle.ipynb` only.
- **fix** One "See it run" line per section. Also add a link-check that a notebook that exercises
  a typed estimand is linked from the page of that estimand.

## Observations that are not findings

- `estimands.md:200-460` copies about twenty coverage numbers from study pages (0.8938, 0.9465,
  0.942, 0.943 to 0.949, and others). Each matches its study page today (checked by grep), and each
  is linked, so the `unlinked-claim` guard passes, but they will drift. The writing guide's
  borrowed-facts rule suggests "see the study" and a verdict word. Not raised as a finding because
  the numbers are accurate.
- The stacked report of `LearnedRuleValue` is described as supported-by-study on
  `estimands.md:300-308`; the docstring at `study.py:2591-2595` still says it "reads experimental
  until its study registers". One of the two is stale; I did not run the label check (the
  docstring is code, so it is a code-docs finding for whoever owns X11).
- Checked and consistent with code: the `StudyProtocol` fields and printed labels
  (`reading-output.md:14-43`, run), the `identify()` summary sections and methods table
  (`:70-93`, run), the support label surfaces (`results-assessment.md:146-181`, `Support`
  fields and `result.config.support_key` run), the `assess()` summary layout (`:82-118`, run),
  the seven default-`"ate"` operations (`:471-481`), `DEFAULT_OUTCOME_REPLICATES = 400`,
  the 20-replication default and the checkpoint test list (`refute.py`, `_refute_checkpoint.py`),
  the C-TMLE strategy list (`ctmle.py:437`), roadmap anchors X10, X11, X57, F26, F27, and the
  PAR/PAF, `treatment_missingness` and `mechanism_law` statements against the `PointTreatment`
  docstring.
- Not checked: the numbers in the learned-rule study paragraphs beyond a grep for the leading
  figure of each; the longitudinal-only stops of simulated confounding; the support-key claims
  for `DRTMLE` with `weights_estimated`.
