# Docs review: user guide capability pages (ug-inventory)

Pages reviewed: `docs/user-guide/index.md` (33 lines), `capabilities.md` (100) and
`methods-learners.md` (561) of `esbraun/cleverly-tmle` at `origin/main` d30703e (package 0.2.8).
Nothing was edited and no PR was opened.

## How this was checked

- I installed the package from d30703e (`pip install -e .`) and ran code against it. Every row marked
  **run** below was reproduced in a short script. Rows marked **read** rest on a docstring, a
  signature or a source line, and say which. Rows marked **guess** are my inference.
- The clone is shallow, so `git log` reaches back only to 2026-11-13. I therefore used the release notes
  (`docs/development/release-notes-0.2.3.md` to `0.2.8.md`) as the list of what shipped since
  2026-10-25 and checked each item against the guide.
- Claims that held: the planned-fit counts (`20 360`; DR-TMLE `3170` at most, `230` at least), the five
  refusal codes, `CleverlyError.refusal` on every raised error, the `SDRMethod` and baseline refusal
  lists, the EP refusal lists, the C-TMLE default `"greedy"` and its strategy list, the `GLM`
  family refusal, the default learner library, the per-arm `oat` fold cap (`MAX_STACK_FOLDS` 20,
  `MIN_STACK_FOLD_ROWS` 30), the adaptive-propensity IPTW status rule, the 17-scenario trial study, the
  EconML comparator label, and the support rows `T35`, `G42`, `G43`. These three pages are
  well kept. Most findings are omissions, not wrong sentences.

## Counts

| kind | findings | size S / M / L |
| --- | --- | --- |
| STALE | 3 | 3 / 0 / 0 |
| MISSING-USE | 11 | 6 / 5 / 0 |
| MISSING-PAGE | 4 | 0 / 4 / 0 |
| total | 18 | 9 / 9 / 0 |

Section 5 adds 4 observations about neighbouring pages that I came across and checked. They sit
outside the three pages and are not counted.

## 1. Inventory of the shipped public API

"Guide" says where a reader meets the item today. "3 pages" says whether `index.md`, `capabilities.md`
or `methods-learners.md` name it. The method names come from `effect.available_methods()`.

| area | public objects | guide | 3 pages |
| --- | --- | --- | --- |
| designs | `PointTreatment`, `LongitudinalTreatment`, `LongPanel`, `TimeToEvent` (`grid=` discrete or `"continuous"`, `causes=`, `eliminate=`), `TrialWithExternalData`, `Repeated` | data-design, longitudinal, survival, trial | only `TrialWithExternalData`, `TimeToEvent` (one clause) |
| estimands | `ATE ATT ATC CounterfactualMean NaturalCourseMean PopulationAttributableRisk/Fraction RiskRatio OddsRatio RegimeMean RegimeContrast LearnedRuleValue OptimalRuleValue ConditionalContrast ModifiedTreatmentPolicy(Effect) IncrementalMean/Effect MSMProjection ControlledDirectEffect TrialATE BackdoorMeanContrast` | estimands, conditional-effects | partial: no `ATT/ATC` rows, no learned rule, no natural course, no dose response |
| typed methods | `TMLEMethod CollaborativeTMLEMethod DRTMLEMethod AdaptiveIPTWMethod AdaptiveTMLEMethod EPMethod SDRMethod IPSIMethod GComputationMethod IPWMethod ParametricGFormulaMethod` (12 names in `available_methods()`, incl. the always-unavailable `riesz_tmle`) | methods-learners, longitudinal | 8 of 11 typed methods. `GComputationMethod`, `IPWMethod`, `ParametricGFormulaMethod` appear in no guide page (run: grep of `docs/user-guide`; they appear only in three example notebooks) |
| config groups | `ModelSpec` (15 fields), `CrossFitting` (8), `Targeting` (18), `Inference` (8), `Runtime` (3) | methods-learners | see U4, U5, U7, U12 |
| engines used directly | `LTMLE SDR IPSI SequentialGComputation SequentialIPW StructuralNestedMean ParametricGFormula SurvivalCTMLE SurvivalDRTMLE ContinuousSurvivalTMLE DoseResponseTMLE CTMLE TMLE DRTMLE AdaptiveIPTW` | longitudinal, survival, estimands | `SurvivalCTMLE` once; `SurvivalDRTMLE`, `ContinuousSurvivalTMLE`, `DoseResponseTMLE` never |
| learners | `SuperLearner GLM ParametricOutcome ParametricMechanism CorrelationScreener ConditionalDensity SplitPlan default_library set/get/refresh thread limit` | methods-learners | `SuperLearner`, `GLM`, `SplitPlan`, `ParametricOutcome/Mechanism`. Not: `CorrelationScreener`, `ConditionalDensity`, `default_library`, thread limits |
| survival hazard learners | `CoxHazard StratifiedNelsonAalen select_hazard HazardSelection` (read through `hazard_library=`, `censoring_library=` of `ContinuousSurvivalTMLE`) | none | none |
| interventions | `Static Rule Stochastic Shift Incremental Piecewise Randomizer LearnedRule(loss="plug_in"/"blip"/"weighted_classification"/"ep") ModifiedPolicy RiskRatioTilt` | estimands | `Incremental` only |
| assessment | `result.diagnostics.{support, nuisance_models, influence, score_equations, corrections, truncation_curve, refute, planned_refits, run_all}`, `result.sensitivity.{omitted_confounding, robustness_value, elements, benchmark, contour, simulated_confounding, evalue, marginal_bounds, missingness, tipping_gamma, run_all}`, `result.assess()`, `result.validate()`, `replayability` | results-assessment | no |
| effect modification | `assess_score(compare=)`, `targeting_curve`, `EffectCurveResult`, `HeterogeneityTest`, `ScoreAssessment`, `Sieve/Cosine/...` bases | conditional-effects | `EPMethod` only |
| variable importance | `variable_importance`, `variable_importance_plan`, `VariableImportanceResult` | none | one clause (the `variable_importance_plan` sentence under "Count the model fits before a long run") |
| plotting | `balance bootstrap calibration confounding curve forest influence learners notes overlap repeats sensitivity targeting weights zipper` + `style`, `PALETTE` | five pages, `plots.ipynb` | no |
| planning | `PlannedFits` (`study.planned_fits`, `effect.planned_fits`), `planned_refits`, `variable_importance_plan` | methods-learners, results-assessment | yes |
| persistence | `result.save()`, `cleverly.load`, `StudyProtocol`, `Provenance` | results-assessment, workflow | no |
| datasets | 40+ `make_*` generators and their `*_truth` | per page | no |

## 2. Findings

Format: id, kind, page:line, evidence, fix, size, status (**run**, **read**, **guess**).

### STALE

**UG-S1. `id=` is the engine spelling, not the study spelling.** STALE.
`methods-learners.md:426` ("*clusters* under `id=`") and `:455` ("accept `id=` under cross-fitting.
C-TMLE refuses `id=` ...").
Evidence (run): `inspect.signature(PointTreatment)` has `cluster=` and no `id=`. `id` is an argument of
`TMLE.fit` and `CausalData` (`src/cleverly/estimators/tmle.py:1916`, `:1673`). A reader who uses
`CausalStudy` never writes `id=`. `longitudinal.md:98` already maps `cluster=` to "`id=` of the cluster
contract", which this page does not.
Fix: say "a declared cluster (`cluster=` on the design)" in both sentences, and name `id=` once as the
engine spelling. S.

**UG-S2. `repeats` combines by the median only for some fits.** STALE.
`methods-learners.md:398` ("reports the median of the draws").
Evidence (read): `CrossFitting` docstring, `src/cleverly/methods.py:549-553`: "combine by their
median, on a point-treatment or a longitudinal design. A learned-rule value combines them by their
mean."
Fix: add the learned-rule exception and link the cross-fitting technical page. S.

**UG-S3. "Explicitly unimplemented" is imprecise about what ships and what is tracked.** STALE.
`capabilities.md:80-81`: "mediation decompositions ... are proposals or outside the current scope".
Evidence (read, run): the separable direct and indirect effects of a treatment on an event ship
(`cleverly.longitudinal.Separable`, `survival.md:441`, `separable-effects.ipynb`), and
`ControlledDirectEffect` ships. The roadmap tracks mediation as X5 and Riesz as R1 and R2
(`docs/roadmap.md:147,162-163`), but has no row for graph identification, front-door adjustment,
instrumental variables or transport (grep of `docs/roadmap.md`: transport appears only inside two
unrelated rows). `available_methods()` also prints an always-unavailable `riesz_tmle` row (run, all
three designs I tried), which a reader will meet before reading this page.
Fix: say which of the six have a roadmap row (mediation X5, Riesz R1) and which do not, state that
separable effects and controlled direct effects ship, and explain the `riesz_tmle` row. S.

### MISSING-USE

**UG-U1. The family list leaves out the whole time-to-event family.** MISSING-USE.
`capabilities.md:6-10` (the "In brief" sentence) and the table at `:36-44`.
Evidence (run): on a `TimeToEvent` design `available_methods()` reports `tmle`, `collaborative_tmle`,
`drtmle`, `sdr`, `ipsi`, `gcomp`, `ipw` and `parametric_gformula` as fitting. On
`TimeToEvent(grid="continuous")` only `tmle` fits and the others refuse. The technical matrix
(`docs/technical-reference/index.md`) has six survival rows: point-treatment survival, hazard targeting
beyond a held baseline treatment, collaborative TMLE of a risk curve, drift-corrected survival TMLE,
continuous-time survival and competing risks, and longitudinal survival and competing risks. The
guide page `survival.md` covers them. `capabilities.md` names none, and its estimator table lists seven
engines but not `SurvivalCTMLE`, `SurvivalDRTMLE`, `ContinuousSurvivalTMLE` or `Separable` regimens.
Fix: add a "time-to-event" paragraph and three table rows (which method object reaches each engine,
what it reads, which interval it gives), linking `survival.md` and the technical matrix. M.

**UG-U2. Other shipped families are missing from the same sentence.** MISSING-USE.
`capabilities.md:6-10`.
Evidence (read): the technical matrix lists these rows and the guide covers each, but the capabilities
sentence does not: ATT and ATC, known treatment mechanism, natural-course mean with PAR and PAF, value of
a learned treatment rule (`LearnedRuleValue`, `OptimalRuleValue`), smoothed dose-response curve
(`DoseResponseTMLE`), targeting curves and external-score assessment (`assess_score`, `compare=`),
variable importance, and the trial design (named later on the page).
Fix: rewrite the paragraph as a table "question you ask | estimand | where to read" that covers each
matrix row once, and keep the matrix as the source (the page already calls it authoritative). M.

**UG-U3. Three typed methods and the continuous-time route are not in "Method presets".** MISSING-USE.
`methods-learners.md:3-145`.
Evidence (run): `GComputationMethod`, `IPWMethod` and `ParametricGFormulaMethod` are exported by
`cleverly.__init__` and fit longitudinal and `TimeToEvent` functionals, and none appears in any guide
page. The page documents the other eight typed methods. It also never says that
`DRTMLEMethod` fits a `TimeToEvent` design through `SurvivalDRTMLE` (release notes 0.2.4), though it says
it for `CollaborativeTMLEMethod` (`:115`), and never says that a continuous-time fit takes
`TMLEMethod` only.
Fix: add a short table "method object | what it fits | designs it accepts" from
`available_methods()`, with the three baseline objects, then link `longitudinal.md` for their detail. S.

**UG-U4. `Inference` and `Runtime` have no explanation.** MISSING-USE.
`methods-learners.md:229-251`.
Evidence (run): `Inference` has `alpha, n_bootstrap, bootstrap_resampling, simultaneous, n_multiplier,
multiplier_kind, band_scale, band_reference`, and `Runtime` has `random_state, run_id, n_jobs`. None of
`n_bootstrap`, `bootstrap_resampling`, `n_multiplier`, `multiplier_kind`, `band_scale`, `band_reference`,
`run_id` appears on any of the three pages. The example passes `simultaneous=False` without saying the
default is `None`, which means "a band for every fit with several parameters except `SurvivalCTMLE`".
I confirmed that default by fitting `CounterfactualMean()` with default `Inference`: the summary prints
"Simultaneous 95% bands".
Fix: add an "Intervals and bands" subsection that states the defaults, what `n_bootstrap` costs, and
when to use `band_scale="identity"` or `band_reference="t"`. M.

**UG-U5. No slot-by-slot table of which learner each fit reads.** MISSING-USE.
`methods-learners.md:253-282` ("Learner choices").
Evidence (run): `ModelSpec` has seven learner slots (`outcome`, `treatment`, `missingness`,
`intermediate`, `pseudo`, `censoring`, `competing`) plus `density_bins`, `ratio`, `screen_treatment`,
`screen_threshold`, `min_retain`, `survival_model`. Grep: none of `missingness_learner`,
`intermediate_learner`, `competing_learner`, `density_bins`, `ratio=`, `screen_treatment`,
`survival_model` is on the three pages. `missingness_learner` appears in `data-design.md` and
`estimands.md`, `intermediate_learner` in `conditional-effects.md`, `competing_learner` and
`survival_model` in the survival and longitudinal pages, `density_bins` and `ratio=` in `estimands.md`.
`screen_treatment`, `CorrelationScreener` and `ConditionalDensity` appear in no guide page. Each
other page names a slot where its design needs it, so the full list is nowhere.
Fix: a table "slot | read by | default" and one paragraph for screening and the density ratio. M.

**UG-U6. Engine-only options are presented as if the method object carried them.** MISSING-USE.
`methods-learners.md:229-251`, `:247-251`.
Evidence (run): `effect.estimate(..., bootstrap_interval="bca")`, `variance="policy_weighted"`,
`cluster_variance="jackknife"` and `max_memory_bytes=...` on a longitudinal fit, and `hazard_library=`,
`censoring_library=`, `variance=`, `max_memory_bytes=` and `bootstrap_interval=` on a continuous-time
fit, all raise `MethodConfigurationError: unsupported tmle option(s)`. `TMLEMethod.estimator_kwargs()`
does not pass them (checked against the `LTMLE`, `SDR`, `IPSI` signatures). `n_jobs` and `n_bootstrap`
do pass. The page says "A method object makes the normalized configuration serializable and
reviewable" and never says which options need the engine class instead. `longitudinal.md` and
`survival.md` document the engine route for some of them.
Fix (docs): add a short list "options only the engine classes take". Fix (code, guess about intent): route
them through `TMLEMethod` or state in the API that they are engine-only. S for the docs, a separate
code row for the routing.

**UG-U7. Most `Targeting` fields are never described.** MISSING-USE.
`methods-learners.md:519-556`.
Evidence (run, grep): `fluctuation="linear"`, `algorithm="one_step"`, `nuisance_bound`,
`target_weights`, `step_size`, `tol`, `max_iter` and `isotonic` get no explanation on the page, and
`nuisance_bound`, `target_weights` and `step_size` appear in no guide page. The page says "Five
`Targeting` options choose how the targeting step runs", which reads as the full list.
Fix: one table of all 18 fields with default, what it changes, and which engines read it (the
`Targeting` docstring, `src/cleverly/methods.py:626-760`, already holds this). M.

**UG-U8. `CrossFitting.targeting_scheme="fold"` and `fold_evaluation=True` are unexplained on the cross-fitting page.** MISSING-USE.
`methods-learners.md:392-465`.
Evidence (run, grep): `targeting_scheme` appears once, as a refused setting of `EPMethod`.
`cv_evaluation` appears once on the page, also as an EP refusal, and `fold_evaluation` not at all. `estimands.md` explains the
fold-evaluated report for learned rules only. The matrix row "Cross-fitting and CV-TMLE" lists
the fold-specific update as shipped, and `roadmap.md` X61 builds on it.
Fix: add a "pooled or fold-wise update" subsection with when to choose each, and link
`technical-reference/cv-tmle.md`. S.

**UG-U9. `CollaborativeTMLEMethod` strategies and selection settings are not explained.** MISSING-USE.
`methods-learners.md:115-228`.
Evidence (run): seven strategies (`greedy ordered discrete lasso learners derivative oat`) and ten
selection fields (`preorder ordering candidates selection_folds selection_inner_folds loss penalty
selection_estimand oat_design selection_split`). The page says `"greedy"` is the default and never
says what it does, and describes four of the other six (`ordered` and `discrete` are named only as
refusing the interval). Grep: `preorder`, `ordering`, `selection_folds`, `selection_inner_folds`,
`selection_split` and `selection_estimand` appear on no guide page, and `oat_design` only in
`estimands.md`.
Fix: a one-row-per-strategy chooser table (what it selects, interval or not, cost) with a link to the
technical page. S.

**UG-U10. Options of the other typed methods are unmentioned.** MISSING-USE.
`methods-learners.md:3-145`.
Evidence (run, read): `DRTMLEMethod` has `guard, reduction, reduced_treatment_learner,
reduced_mechanism_residual_learner, update_order, evaluation, randomized`. `AdaptiveIPTWMethod` has
`form="targeted"|"one_step"` (`adaptive-iptw.md:92` documents it). `AdaptiveTMLEMethod` has
`working_basis`, `source_learner`, `force_arm` (named only in `trial-with-external-data.md`). None is on
these pages.
Fix: one sentence and a link per option group. S.

**UG-U11. The longitudinal-only settings list is incomplete.** MISSING-USE.
`methods-learners.md:554-557` ("four more settings").
Evidence (run): `Targeting.isotonic` and `ModelSpec.survival_model` are also longitudinal-only
(a point fit refuses `isotonic=True` and `survival_model="hazard"`; `methods.py` docstrings). The page
lists `ratio_trim`, a shorter history, `hazard_pooling` and `node_bounds`.
Fix: add the two, or say "settings such as". S.

### MISSING-PAGE

**UG-P1. Variable importance has no guide section and no example.** MISSING-PAGE.
Nothing in `index.md` or the toctree.
Evidence (grep, run): `variable_importance`, `variable_importance_plan` and `VariableImportanceResult`
appear in `methods-learners.md` once (the plan clause) and in no example. They are top-level exports.
`keep_fits=False`, the fit-count preview and the assessment surface (X104) shipped in 0.2.7.
Fix: a guide page or section "Rank candidate exposures" with one runnable example, a PRELUDES entry,
and a link from `capabilities.md`. M.

**UG-P2. Run time, memory and parallelism are scattered over five pages.** MISSING-PAGE.
`methods-learners.md` (`planned_fits`, fold layers), `longitudinal.md:266`, `survival.md:212`,
`results-assessment.md` (`planned_refits`, `sample_limit`, `assessment_cache`).
Evidence (grep): `set_thread_limit`, `thread_limit`, `get_thread_limit` and `refresh_thread_pools`
appear in no guide page or example (only `docs/api/learners.md` and contributor pages). X106
delivered the memory guards, `max_memory_bytes`, `n_jobs` on the continuous-time walk, the checkpointed
`refute`, `sample_limit`, `keep_fits` and the plan counters, and a reader meets them one at a time.
Fix: one page "Run time and memory" that orders them as a decision: preview, shrink, parallelize, limit
memory, resume. M.

**UG-P3. There is no plots page.** MISSING-PAGE.
Nothing in `index.md`.
Evidence (grep): `cleverly.plotting` exports 14 plots plus `notes`, `style` and `PALETTE`. Plots are
shown in `estimands`, `longitudinal`, `results-assessment`, `survival`, `trial-with-external-data` and
`plots.ipynb`. The display limits `max_points`, `max_rug_points`, `max_intervals` and `page` (0.2.7,
0.2.6) appear in no guide page or example, and `X92` plots work is open.
Fix: a "Which plot answers which question" page keyed by result family, with the display limits. M.

**UG-P4. Continuous-time hazard learners have no page or section.** MISSING-PAGE.
`survival.md:156-285` is the home, but I list it here because `capabilities.md` and
`methods-learners.md` are where a reader looks for the learner slot.
Evidence (run): `ContinuousSurvivalTMLE(hazard_library=, censoring_library=)` with `CoxHazard`,
`StratifiedNelsonAalen` and `select_hazard` is the only way to choose the hazard learners, and
`study.estimate(..., hazard_library=...)` refuses (see U6). Zero mentions of the three classes or the
two arguments in any guide page or example (the API pages list them).
Fix: add a "choose hazard models" section, after the code decision in U6 settles whether the facade
routes them. M.

## 3. Methods merged since 2026-10-25 that no guide page covers

From the release notes 0.2.3 to 0.2.8. "None" means no `docs/user-guide` page or example mentions it
(grep). Items the guide does cover were checked and left out.

| shipped in | item | coverage |
| --- | --- | --- |
| 0.2.4, 0.2.5 | `band_scale`, `band_reference="t"`, `kish_count`, `satterthwaite_df` | result prose covers the logit band. None for the options (U4) |
| 0.2.5 | `ContinuousSurvivalTMLE` hazard libraries, `CoxHazard`, `StratifiedNelsonAalen` | none (P4) |
| 0.2.5 | `stopping=`, `outcome_by_arm=True`, `treatment_adjustment=`, `ratio_trim=` | covered in `methods-learners.md` and `longitudinal.md` |
| 0.2.6 | `LTMLE`/`SDR` `variance="policy_weighted"` | `longitudinal.md:426,443` only; engine-only (U6) |
| 0.2.6 | plot display limits and `balance(page=)` | none (P3) |
| 0.2.7 | `ContinuousSurvivalTMLE(n_jobs=)`, `max_memory_bytes=` | `survival.md` only; `max_memory_bytes` engine-only (U6) |
| 0.2.7 | `variable_importance(keep_fits=False)`, its fit preview | one clause (P1) |
| 0.2.7 | `CTMLESelection.candidate_fits`, `mechanism_fits`, `target_solves` per branch | one mention (`methods-learners.md`) |
| 0.2.7 | assessment surface of effect curves, `StructuralNestedMean`, `DoseResponseTMLE`, `variable_importance` | `results-assessment.md` covers effect curves and SNM; none for dose response and variable importance (P1) |
| 0.2.8 | `LTMLE(cluster_variance="jackknife")` | none, engine-only (U6) |
| 0.2.8 | `refute(sample_limit=)`, `checkpoint=`, `progress=`, `planned_refits` | covered in `results-assessment.md` |
| 0.2.8 | projection TMLE of a controlled direct effect | covered in `conditional-effects.md` |
| 0.2.8 | removal of `l1_solver` / `glmstar` | `docs/technical-reference/collaborative-tmle.md` still mentions `glmstar` (grep, not read in detail, **guess** that the text is a history note) |

## 4. Where the examples do not use available methods

Input for the examples reviewer. From a grep of `docs/examples/*.ipynb`, `getting-started`,
`workflow.md` and `README.md` (whole word):

- No example, and no guide page apart from the line noted: `EPMethod` (guide: `conditional-effects.md`),
  `OptimalRuleValue` (`estimands.md` only), `IncrementalMean` (guide only), `StructuralNestedMean`,
  `SequentialGComputation`, `SequentialIPW`, `ParametricGFormula` (the method objects are used instead),
  `SurvivalCTMLE`, `SurvivalDRTMLE`, `assess_score`, `variable_importance`, `planned_fits`.
- One example only: `DRTMLEMethod` (`randomized-pilot`), `SDRMethod` and `IPSIMethod` (`weekly-outcomes`),
  `CollaborativeTMLEMethod`, `AdaptiveTMLEMethod`, `LearnedRuleValue`, `ConditionalContrast`,
  `ControlledDirectEffect`, `NaturalCourseMean`, `PopulationAttributable*`, `TrialATE`,
  `ContinuousSurvivalTMLE` (`plots` only), `LongPanel`, `covariate_balance` (`plots` only).
- `TimeToEvent` appears in two examples (`discharge-to-readmission`, `separable-effects`). `getting-started`
  and `workflow.md` use no survival design, no `RegimeContrast`, no `DRTMLEMethod`.

## 5. Observations outside the three pages

Checked by running code. Passed on for the reviewers of those pages.

1. `results-assessment.md` "Contrasts and simultaneous inference" (around line 245): "Use
   `Inference(simultaneous=True)` when the reported family ... needs error control. The band it adds ...".
   (run) `Inference().simultaneous` is `None`, and a default `CounterfactualMean()` fit prints
   "Simultaneous 95% bands". The band is on by default for a fit with several parameters. The sentence
   reads as opt-in. This also bears on U4.
2. `estimands.md:307` and `longitudinal.md:504` use `id=` in the same engine spelling as U1.
3. `estimators/ctmle.py` has `ctmle_estimand` where `CollaborativeTMLEMethod` has `selection_estimand`
   (run: signatures). The guide uses neither. A reader who moves from the method object to the engine
   meets a rename. Low priority, **guess** that it is intended.
4. `capabilities.md` restates fact blocks that the writing guide says to borrow by link (`:12-33` the
   adaptive IPTW contract, the `T35`/`G43`/`G42` rows, "17 simulated settings"). They are correct today
   (run, read). They are the sentences most likely to drift, so a fix for U1 and U2 could replace them
   with links.

## 6. Suggested roadmap groups

For the managing thread. Sizes add the findings above.

| group | findings | note |
| --- | --- | --- |
| A. Rebuild `capabilities.md` as a task and method map | U1, U2, S3, section 5 item 4 | one PR, M to L; owner of the matrix links |
| B. Complete the configuration reference in `methods-learners.md` | U3, U4, U5, U7, U8, U9, U10, U11, S1, S2 | one PR, L as a single page, splits cleanly into learners (U5), inference and runtime (U4), targeting and folds (U7, U8, S2), methods (U3, U9, U10, U11) |
| C. Engine-only options | U6, P4 | code row first (route or declare), then a docs section |
| D. New guide pages | P1 variable importance, P2 run time and memory, P3 plots | three PRs, each M, each needs PRELUDES entries and a runnable example |
| E. Example gaps | section 4 | for the examples reviewer |

Group C is the only one that needs a code decision. The rest are documentation only.
