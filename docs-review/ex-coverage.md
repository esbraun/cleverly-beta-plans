# Examples coverage map (ex-coverage)

Library at `esbraun/cleverly-tmle` `origin/main` d30703e (PR #750). Scope: `docs/examples/index.md`
and a library-wide map of which shipped methods, targets, interventions, survival methods, plots,
assessment, refutation and sensitivity tools appear in no example notebook. Notebook prose is not
reviewed here. No docs or code were changed.

## How the map was built

- I extracted the code cells of all 22 notebooks under `docs/examples/` and searched them for each
  public name (the `__all__` of every `cleverly` subpackage, the fields of the design and method
  classes, the methods of the `diagnostics` and `sensitivity` facades, and the refutation test
  names).
- A tool counts as **shown** when a code cell of a notebook calls it. A mention in prose only does
  not count, which is the rule `docs/development/example-notebooks.md` states for its "Worked
  examples by method family" table. Prose-only mentions are noted in the evidence.
- `twins-causal-inference` downloads its data, so the offline tier does not execute it. I count its
  calls as shown, and note when a gap's only use is there.
- Every claim of the form "no notebook calls X" was checked by search of the extracted code text;
  the evidence column gives the code location that defines X. Claims marked **GUESS** are my
  reading of intent or of what a fix needs, and were not tested.

## Counts

| kind | count |
| --- | --- |
| STALE | 3 |
| MISSING-USE | 26 |
| MISSING-PAGE | 4 |
| total | 33 |

Sizes: S 22, M 10, L 1.

## What is already covered

So that the gaps below read against the whole.

- **Estimands:** `ATE`, `ATT` (twins), `TrialATE`, `CounterfactualMean`, `NaturalCourseMean`,
  `PopulationAttributableRisk`, `PopulationAttributableFraction`, `RiskRatio`, `OddsRatio`,
  `RegimeMean`, `RegimeContrast`, `LearnedRuleValue`, `ConditionalContrast`,
  `ModifiedTreatmentPolicyEffect`, `IncrementalEffect`, `MSMProjection` (point),
  `ControlledDirectEffect`.
- **Methods:** `TMLEMethod`, `EPMethod` (conditional-effects, as `"ep"`), `CollaborativeTMLEMethod`
  (strategy `"oat"` only), `DRTMLEMethod` (point), `AdaptiveTMLEMethod`, `AdaptiveIPTWMethod`,
  `SDRMethod`, `GComputationMethod`, `ParametricGFormulaMethod`, `IPSIMethod`,
  `StructuralNestedMean`, `Separable` regimens.
- **Designs:** `PointTreatment`, `TrialWithExternalData`, `LongitudinalTreatment`, `LongPanel`,
  `TimeToEvent` (binned grid), `Repeated`.
- **Sensitivity:** every method of `result.sensitivity` except `run_all` is called somewhere:
  `omitted_confounding`, `robustness_value`, `elements`, `benchmark`, `contour`,
  `simulated_confounding`, `evalue`, `marginal_bounds`, `missingness`, `tipping_gamma`.
  Sensitivity has no gap beyond `run_all`.
- **Refutation:** `placebo`, `subset`, `random_common_cause`, `dummy_outcome`, `simulated_outcome`,
  `plasmode`, `bootstrap_stability`.
- **Plots drawn by a notebook:** `forest`, `curve`, `overlap`, `balance`, `confounding`,
  `sensitivity`, `targeting` (conditional-effects), `repeats` (cross-fitting), `zipper`.
- **Learners and inference:** `CrossFitting` (clusters, repeats, `split_plan`), `Inference(alpha=)`,
  `simultaneous=True` (plots), simultaneous bands (dose-response), `Targeting` with `q_bounds`,
  `algorithm="one_step"`, `step_bound`, `iterate="best"`, `stopping`.

## Findings

Columns: id, kind, location, evidence, proposed fix, size. "Home" is the notebook that is the
natural place for a MISSING-USE. A notebook's main path has a 2,600-word budget
(`docs/development/example-notebooks.md`), so a fix that adds more than a short section to a notebook
near that budget goes in a Details dropdown or a new page. Word counts of the current notebook text
are in the notes at the end.

### STALE

| id | location | evidence | fix | size |
| --- | --- | --- | --- | --- |
| EC-01 | `docs/examples/index.md:174` "The methods behind each example" | The table has 20 rows for 22 notebooks: `conditional-effects.ipynb` and `plots.ipynb` have none (checked by matching each stem against the table). The conditional-effects page fits the EP learner, a curve, a calibration check and a targeting curve, the matrix rows "Conditional effects on a declared basis", "Targeting curves of a priority score" and "External scores" in `docs/technical-reference/index.md`. | Add a row for conditional-effects naming the EP learner of a conditional effect curve and linking `../technical-reference/conditional-effects.md`. Add a plots row only if the section is meant to list every page; otherwise say in one sentence that `plots` is a tour of figures, not a method. | S |
| EC-02 | `docs/examples/index.md:48` and `:135` | "Fourteen examples follow one imaginary health program" and "Four examples follow a subscription retailer". By data and story I count 15 health-program pages (the 14 that print "navigation" plus `schedules-and-intensity`, which uses `navigation_protocol()` and `make_navigation_doses`), 4 subscription-retailer pages (offers, pricing, weekly orders, renewal discounts), and three pages in neither: `conditional-effects` (a coupon retailer, no subscription), `separable-effects` (a heart-failure medicine) and `twins-causal-inference`. **GUESS** on whether `plots` and `msm-projections` count as health-program pages (`plots` mixes three generators; `msm-projections` calls `navigation_protocol()`), so the true count is 14 or 15. | Drop the two counts, and add one sentence for the coupon page and the heart-failure page so that every page belongs to a program or is named as standing alone. | S |
| EC-03 | `docs/development/example-notebooks.md:321-366` "Worked examples by method family" | The table promises "each row but the last is one family of the implementation matrix" and has 34 matrix rows of 41. Seven matrix rows have no line: "Conditional effects on a declared basis", "Targeting curves of a priority score", "External scores" (the first two are shown by conditional-effects), and "Hazard targeting beyond a held baseline treatment", "Collaborative TMLE of a risk curve", "Drift-corrected survival TMLE", "Continuous-time survival and competing risks" (shown by no tutorial, see EC-10 and EC-30 to EC-33). | Add the seven rows, with "No tutorial fits ..." where true, and update the table when each gap below closes. This page is for contributors and sits outside `docs/examples/index.md`; list it for the roadmap item that owns the gaps. | S |

### MISSING-PAGE

| id | kind | location | evidence | fix | size |
| --- | --- | --- | --- | --- | --- |
| EC-10 | MISSING-PAGE | continuous-time survival and competing risks | `TimeToEvent(grid="continuous")` (`src/cleverly/study.py:1549` onward) runs `ContinuousSurvivalTMLE` (`src/cleverly/survival/engine.py:416`). Only `plots.ipynb` calls it, to make a curve and an overlap figure (cells after "What is each group's risk when event times are exact?"); no page estimates, interprets or checks it. The user guide has the section (`docs/user-guide/survival.md:156-333`) and the reference has `docs/technical-reference/continuous-time-survival.md`. The matrix row "Continuous-time survival and competing risks" has no tutorial (EC-03). | A new tutorial on exact event times with simulated data of a known answer: the risk curve for two causes, the support labels, restricted means, the reading of a risk ratio, and what the fit refuses (clusters, weights, doses, declared mechanisms: `study.py` refusal citing roadmap X6). Reuse the generator that `plots.ipynb` builds inline, moved to `cleverly.datasets`. | L |
| EC-11 | MISSING-PAGE | sampling weights, strata, and missing treatment values on a point treatment | `PointTreatment(weights=, weights_type=, weights_estimated=, strata=, treatment_missingness=, mechanism_law=)` (`src/cleverly/study.py:510-553`) is shown by no notebook (searched for each keyword: no hits; `weights=` in `msm-projections` is a lambda inside an MSM, not a design field). `make_biased_sample` (`src/cleverly/datasets/synthetic.py:1500`) and `make_longitudinal_weighted` ship with known answers and no page. The user guide documents it (`docs/user-guide/data-design.md:29-126`). The neighbour, `survey-nonresponse`, handles missing outcomes only and is near its word budget. | A new page for a sample drawn with unequal known probabilities: the weighted effect for the population the weights describe, the stratum-specific effects beside it, the known-chances caveat for weights that read the treatment, and the refusals. **GUESS:** one page is enough for weights and strata; missing treatment values may need a Details dropdown. | M |
| EC-12 | MISSING-PAGE | `variable_importance` | `variable_importance`, `variable_importance_plan`, and `VariableImportanceResult` are public in `cleverly.__all__` (`src/cleverly/__init__.py`) and defined at `src/cleverly/variable_importance.py:608`. No notebook calls them (prose mentions only in the user guide, `docs/user-guide/methods-learners.md`). It answers a different question ("which recorded variable matters causally?") from every existing page, so it has no natural host. | A new tutorial that ranks candidate exposures with explicit adjustment sets, reads the rows as separate fits, and states the multiplicity limit. Check the support rows first (**GUESS:** the result's labels are mostly experimental). | M |
| EC-13 | MISSING-PAGE | the default learner library and stacking | `SuperLearner` is called only in `twins-causal-inference.ipynb` (not executed offline). No executed page calls `SuperLearner`, `default_library`, `screen_by_correlation` or `ModelSpec(screen_treatment=...)`, or draws `plotting.learners`. Every other page passes explicit sklearn learners for speed (`CLAUDE.md`: the default library costs 30 to 120 seconds per fit). A reader who follows the examples never fits the default. `src/cleverly/learners/super_learner.py:115` has `SuperLearner.plot`, which draws the weights. | A tutorial page on choosing learners: the default library, a small declared `SuperLearner`, what the weights and cross-validated risks say, and screening for many covariates. It must run in the slow tier or use stored output, because the default fit is expensive. **GUESS:** it can sit beside cross-fitting under "One treatment, other designs". | M |

### MISSING-USE

Plots and diagnostics.

| id | kind | location | evidence | fix | size |
| --- | --- | --- | --- | --- | --- |
| EC-20 | MISSING-USE | `plotting.weights` | `src/cleverly/plotting/_weights.py:102` draws a longitudinal fit's cumulative weights by time. Search of all 22 notebooks: no call. `plots.ipynb` draws node overlap for a longitudinal fit, not weights. Home: `sequential-offers` or `discharge-to-readmission`, where the weights are the diagnosed problem. | One figure and its reading in the longitudinal weights section of the home page. | S |
| EC-21 | MISSING-USE | `plotting.calibration` | `src/cleverly/plotting/_diagnostics.py:354`; reached by `curve.diagnostics.calibration().plot()` (`src/cleverly/_curve_assessment.py:103`) and by the nuisance report (`src/cleverly/validation/nuisance.py:234`). `conditional-effects` prints the calibration line and bins (`calibration.intercept`, `.slope`) but draws no figure. Home: `conditional-effects`, then `cross-fitting` for the nuisance report. | Draw the calibration figure beside the table that is already printed. | S |
| EC-22 | MISSING-USE | `plotting.learners` | `src/cleverly/plotting/_diagnostics.py:778`; reached by `SuperLearner.plot` and the C-TMLE selection (`src/cleverly/estimators/ctmle.py:1369`). No notebook draws it, including `collaborative-tmle`, whose subject is the search it draws. Home: `collaborative-tmle`. | One figure of the covariates the search added, with the one it chose marked. | S |
| EC-23 | MISSING-USE | `plotting.bootstrap` | `src/cleverly/plotting/_diagnostics.py:1368`; reached by `BootstrapResult.plot` (`src/cleverly/inference/bootstrap.py:201`). No notebook calls it or sets `n_bootstrap` (see EC-27). Home: wherever EC-27 lands. | Draw it where the bootstrap interval is first shown. | S |
| EC-24 | MISSING-USE | `plotting.influence` | `src/cleverly/plotting/_diagnostics.py:1719` ("how few rows or clusters carry the uncertainty"). No notebook calls it, although `cross-fitting` and `discharge-to-readmission` are about shared teams. Home: `cross-fitting`. | One figure and its reading in the shared-teams section. | S |
| EC-25 | MISSING-USE | `result.diagnostics` methods | `DiagnosticsFacade` has `influence` (`src/cleverly/assessment.py:3596`), `corrections` (`:3729`) and `planned_refits` (`:3951`); no notebook calls any of them. Home: `point-treatment-tmle` for `influence`, `randomized-pilot` for `corrections` (DR-TMLE solves the correction identities it reports, `src/cleverly/assessment.py` capability `corrections`, `methods=("drtmle",)`). `diagnostics.run_all()` is called once (cross-fitting). | Add `corrections` to the DR-TMLE comparison and `influence` to the point-treatment diagnostics section. `planned_refits` is for batch planning: **GUESS** that it stays reference-only. | S |
| EC-26 | MISSING-USE | refutation tests `negative_control_outcome`, `future_treatment`, `bootstrap_measurement_error` | `_KNOWN_TESTS` at `src/cleverly/validation/refute.py:848`. No notebook calls them (the only mention is a prose line in `sequential-pricing`: `future_treatment` needs a 0-or-1 treatment). The contributor guide asks pages to add `negative_control_outcome` "where the data hold a pre-treatment measure" (`docs/development/example-notebooks.md`, check table). No shipped generator has a pre-treatment measure (searched `src/cleverly/datasets/`). Home: `point-treatment-tmle` Go deeper, once a generator or a column supplies a pre-treatment measure. | Add a pre-treatment measure to one generator, and add the negative-control check where the data hold it. **GUESS:** the other two tests have a natural home in `sequential-offers` (a repeated binary treatment) and `cross-fitting` (measurement error in the outcome). | M |

Survival and competing risks (binned grid), beyond EC-10.

| id | kind | location | evidence | fix | size |
| --- | --- | --- | --- | --- | --- |
| EC-30 | MISSING-USE | restricted mean survival time, ratios | `rmst` / `rmtl` (`src/cleverly/survival/result.py:1735,1793`; `src/cleverly/longitudinal/estimator.py:2580,2720`) and `ratio(..., view="survival")` are in the user guide (`docs/user-guide/survival.md:114`). No notebook calls `rmst`, `rmtl` or `ratio`. Home: `discharge-to-readmission` (it already holds the risk curves at days 30, 60, 90). | A short section: the average event-free time up to day 90, the risk ratio at day 90, each with its reading. | S |
| EC-31 | MISSING-USE | a risk curve that cannot dip | `Targeting(isotonic=True)` (`src/cleverly/methods.py:702`) and `ModelSpec(survival_model="hazard")` with `targeting="one_step"` (user guide `docs/user-guide/survival.md:487`). Only `separable-effects` sets `survival_model="hazard"` (cell at `separable-effects` line 98 of its code), and no page uses `isotonic`. Home: `discharge-to-readmission` (**GUESS**: its three-day-grid curve is where a dip would appear). | Show the hazard fit beside the default on the readmission page, and say when the curve dips. | S |
| EC-32 | MISSING-USE | covariates measured after baseline on `TimeToEvent` | `TimeToEvent(time_varying=...)` (`src/cleverly/study.py:1529` onward) and user guide `docs/user-guide/survival.md:543`. Both `TimeToEvent` pages (`discharge-to-readmission`, `separable-effects`) declare baseline covariates only; the `time_varying=` calls in other notebooks belong to `LongitudinalTreatment`. Home: `separable-effects` (**GUESS**: a heart-failure patient's later measurements are natural). | One extra fit with a later measurement, and the reading. | S |
| EC-33 | MISSING-USE | survival C-TMLE (`CollaborativeTMLEMethod` on `TimeToEvent`) | `SurvivalCTMLE` at `src/cleverly/longitudinal/collaborative.py:1608`; contract at `docs/technical-reference/collaborative-tmle.md:506-600`; user guide `docs/user-guide/survival.md:648`. No notebook runs it. It reports points only, never an interval, so the reading must say that. Home: `collaborative-tmle` Go deeper (the page's lesson, a strong predictor of treatment, carries over) or `discharge-to-readmission`. | A Go deeper section on the survival version, with points and no interval. | M |
| EC-34 | MISSING-USE | survival DR-TMLE (`DRTMLEMethod` on `TimeToEvent`) | `SurvivalDRTMLE` at `src/cleverly/longitudinal/drift.py:1509`; user guide `docs/user-guide/survival.md:668`; reference `docs/technical-reference/dr-tmle/theorem.md#time-to-event-outcomes`. Only the point-treatment DR-TMLE is shown (`randomized-pilot`). The page would need a binary treatment, one event type, and cross-fitting (the study reports the loop hits its cap in about 11% of fits at 1,000). Home: `randomized-pilot` or `discharge-to-readmission`. | A section with the known-probabilities form, which is the form that has a clean story. | M |

Estimands, rules and interventions.

| id | kind | location | evidence | fix | size |
| --- | --- | --- | --- | --- | --- |
| EC-40 | MISSING-USE | `OptimalRuleValue` | `src/cleverly/study.py:2653`. No notebook or notebook prose mentions it (`treatment-rules` has no "optimal"). Its supported fit needs `treatment_probabilities=` (docstring). Home: `treatment-rules`, whose random-offer section already declares known chances. | A short section: the best achievable value, its conditions, and its warning at an exceptional law. | S |
| EC-41 | MISSING-USE | `LearnedRule` losses `blip`, `weighted_classification`, `ep` | `LOSSES` at `src/cleverly/interventions/learned.py:120`. `treatment-rules` calls `LearnedRuleValue()` with the default rule and never sets `loss=` (no hit for `loss=` or `LearnedRule(` in any notebook). The EP loss pairs with the EP learner already shown in `conditional-effects`. Home: `treatment-rules`. | Compare the default rule with one other loss on the same data, and read the difference as not a ranking. | M |
| EC-42 | MISSING-USE | a rule learned over time | `LTMLE(regimens=LearnedRegimen())` for two nodes (`src/cleverly/longitudinal/learned.py:131`, `docs/user-guide/longitudinal.md:302`). `CausalStudy` redirects to it (`src/cleverly/study.py:5091`); no notebook uses it. Beyond two nodes is blocked (`docs/roadmap.md:823`, item (b2)). Home: `discharge-to-readmission` (two decisions). | A section on the learned two-decision rule. **GUESS:** needs the direct `LTMLE` class, which no tutorial shows. | M |
| EC-43 | MISSING-USE | `ATC` | `src/cleverly/study.py:2322`. Only prose mentions in `collaborative-tmle` and `population-impact`. `docs/development/example-notebooks.md:328` states "No tutorial fits `ATC`". Home: `population-impact`, which already compares the whole population with those currently untreated. | One fit and a sentence on who the target population is. | S |
| EC-44 | MISSING-USE | `IncrementalMean`, `ModifiedTreatmentPolicy` (the means), `RiskRatioTilt`, `Scale`, `Piecewise`, `Randomizer` | `study.py:2833,2911`; `src/cleverly/interventions/policy.py:350,582,643,792`. Notebooks use only the `...Effect` forms and `Shift`, `Incremental`, `Static`, `Rule`, `Stochastic`, `JointPolicy`. Home: `interventions`, which is at about 4,100 words, so use a Details dropdown. | One dropdown that lists the other policy types with a one-line fit of each. **GUESS:** `Randomizer` may be redundant with `Stochastic`. | S |
| EC-45 | MISSING-USE | `MSMProjection(regimens=...)` over time | `src/cleverly/study.py:2980` (field `regimens`) and `:5002`. No notebook fits one: the contributor guide says the supported rows need a two-decision binary law with dropout (`docs/development/example-notebooks.md`, Worked examples table). Home: `msm-projections`, or `sequential-offers` once a supported law exists. | Add a second section to the trend page that fits the over-time projection on a generator that meets the supported row. The generator may need to be new. | M |
| EC-46 | MISSING-USE | `IPWMethod` / `SequentialIPW` | `src/cleverly/methods.py:2519`. `sequential-pricing` mentions it in a table where it refuses the plan (`sequential-pricing` prose, "IPW ... refuses it"). Its supported row needs a bounded outcome with dropout (contributor guide). Home: `sequential-offers`, which already fits g-computation as the other baseline. | Add the weighting-only baseline where it is supported, beside g-computation. | S |
| EC-47 | MISSING-USE | end-of-study `SDRMethod` | `SDRMethod` appears only in `weekly-outcomes` on a repeated outcome (`src/cleverly/methods.py:2279`); the contributor guide says "no tutorial fits end-of-study SDR". Home: `sequential-offers` or `discharge-to-readmission`. | One fit beside LTMLE on a three-node end-of-study outcome, with the reading of when SDR helps. | S |

Conditional effects.

| id | kind | location | evidence | fix | size |
| --- | --- | --- | --- | --- | --- |
| EC-50 | MISSING-USE | `heterogeneity_test` and the external-score check | `heterogeneity_test` (`src/cleverly/effect_curves.py:136`), `IdentifiedEffect.assess_score` (`src/cleverly/study.py:5560`) with `compare=`. No notebook code calls either; the user guide has both (`docs/user-guide/conditional-effects.md:28,217`). `conditional-effects` shows `targeting_curve` and the held-out curve checks. Home: `conditional-effects` (2,694 words, room). | One cell for the test of whether the effect changes at all, and one for scoring an external score against the best constant. | S |

Methods, inference and fitting options.

| id | kind | location | evidence | fix | size |
| --- | --- | --- | --- | --- | --- |
| EC-27 | MISSING-USE | full-refit bootstrap and multiplier-band settings | `Inference(n_bootstrap=, bootstrap_resampling=, n_multiplier=, multiplier_kind=, band_scale=, band_reference=)` (`src/cleverly/methods.py:777-841`). No notebook sets any of them (only `alpha=`); `result.bootstrap` (`src/cleverly/estimators/base.py:601`) is never read. The cluster bootstrap is the natural check of the cluster-robust interval in the teams pages. Home: `cross-fitting` (shared teams), then `discharge-to-readmission`. | Add a cluster-bootstrap interval beside the influence-curve interval on the teams page, and draw it (EC-23). A bootstrap refits the model, so it is a slow-tier cell. | M |
| EC-28 | MISSING-USE | `Targeting` and `CrossFitting` fields | Unused fields: `Targeting.fluctuation`, `nuisance_bound`, `submodel_alpha`, `target_weights`, `step_size`, `conditional_form`, `node_bounds`, `ratio_trim` (prose only in `sequential-pricing`); `CrossFitting.stratify_by`, `targeting_scheme`, `fold_evaluation`; `ModelSpec.hazard_pooling`, `outcome_by_arm`. `g_bounds` appears only in `point-treatment-tmle`. **GUESS:** most should stay on `docs/user-guide/methods-learners.md` and the technical option table (`docs/technical-reference/evidence.md#targeting-and-fitting-options`); `fold_evaluation` and `ratio_trim` are the two that change what a page reports. | Show `fold_evaluation` (learned-rule value) and `ratio_trim` (pricing) in their pages. Leave the rest reference-only unless a reader review finds a need. | S |
| EC-29 | MISSING-USE | collaborative TMLE strategies other than `"oat"` | The strategies are `greedy`, `ordered`, `discrete`, `lasso`, `learners`, `derivative`, `oat` (`src/cleverly/methods.py:1547`); `collaborative-tmle` fits `strategy="oat"` only (its cell at line 140 of the extracted code). The default is `"greedy"`. Home: `collaborative-tmle` Go deeper. | One dropdown that fits the default `greedy` strategy and says how it differs. | S |
| EC-36 | MISSING-USE | saving, loading and planning | `result.save()`, `cleverly.load` (`src/cleverly/estimators/serialize.py:201`), `available_methods()` (`src/cleverly/study.py:5945`), `planned_fits()` (`:5406`), `result.validate()` and `replayability`. No notebook calls them; `point-treatment-tmle` mentions `save` in prose only. Home: `point-treatment-tmle` (the first page every reader opens). | A short closing section: save a fit, load it, ask which methods the study supports before fitting. | S |
| EC-37 | MISSING-USE | `sensitivity.run_all` | `SensitivityFacade.run_all` (`src/cleverly/assessment.py:6740`); the only facade method no notebook calls. Home: `point-treatment-tmle`, next to `diagnostics.run_all()` that `cross-fitting` already calls. | One call and a line on the report it prints. | S |

## Suggested groups for roadmap items

Each group is a natural roadmap item, ordered by how much a reader loses without it. Eric's earlier
priority (plots, refutation and sensitivity coverage) puts groups 1 and 2 first. The row titles
describe the methods in general terms, as Eric asked.

1. **Figures not yet drawn in any example** (EC-20 to EC-24, plus EC-13's learner figure and EC-23's
   bootstrap figure). Size M in total; seven small additions to pages that already carry the
   tables. Fits the "plots and refutation coverage" priority.
2. **Checks not yet shown** (EC-25, EC-26, EC-37; EC-50's two checks). The sensitivity tools are
   otherwise complete, so this is a short list: three refutation tests, three diagnostics, and
   `run_all`. EC-26 needs a generator with a pre-treatment measure first.
3. **Survival beyond the default fit** (EC-10, EC-30 to EC-34, and the bootstrap of EC-27). The largest gap:
   continuous-time survival has no estimation page, and the survival options that the user guide
   documents (restricted means, curves that cannot dip, later covariates, collaborative and doubly
   robust variants) appear in no notebook. Split into a new continuous-time page (L) and one
   "choose a survival estimator" addition to `discharge-to-readmission` or a new page (L).
4. **Design options of a point treatment** (EC-11, with `make_biased_sample` and
   `make_longitudinal_weighted`). One new page, M.
5. **Learned rules and the remaining estimand and intervention types** (EC-40 to EC-44). All
   additions to `treatment-rules`, `population-impact` and `interventions`; M in total.
6. **Longitudinal estimators that need a supported law** (EC-45 to EC-47). Each needs a generator
   that meets the supported row, so these are the most costly for their size; M.
7. **Learners, inference options and workflow** (EC-13, EC-27, EC-28, EC-29, EC-36, EC-12). One new
   learner-library page (M), `variable_importance` page (M), and small additions.
8. **Index and ledger upkeep** (EC-01 to EC-03). Do first; each is S and they make the index
   describe all 22 pages.

## Checked and not a gap

- `BackdoorMeanContrast` (`src/cleverly/study.py:3259`) is an internal normalized form that
  `identify()` returns; users do not request it.
- Instrumental-variable effects (`make_instrument`) and graph identification are out of scope
  (`docs/user-guide/capabilities.md`, "Explicitly unimplemented").
- PyTorch learners are roadmap item X94 and ship nothing yet.
- The examples index's counts of 22 pages, 21 simulated, and the shared-protocol claims (`longitudinal_navigation_protocol()`
  is the base of `team_readmission_protocol()` and `recovery_score_protocol()`) match the code
  (`src/cleverly/datasets/readmission.py:293`, `recovery.py:323`).
- Generators that no notebook calls and that I did not tie to a feature gap: `make_binary_outcome`,
  `make_heterogeneous`, `make_linear_ate`, `make_missing_outcome_binary`, `make_longitudinal_repeated`,
  `make_longitudinal_survival`, `make_cde`. **GUESS:** they serve the test suite and the study
  harness, not a missing tutorial.

## Notes

- Word counts of the extracted notebook text (code excluded), for the budget remark above:
  `interventions` 4,138; `sequential-pricing` 4,310; `point-treatment-tmle` 4,290;
  `sequential-offers` 4,165; `weekly-outcomes` 3,964; `discharge-to-readmission` 3,971;
  `treatment-rules` 3,711; `conditional-effects` 2,694; `plots` 2,418. These count all markdown
  cells, not only the main path.
- The full per-name search results are in the thread scratch (not committed). Rerun by extracting
  the code cells of `docs/examples/*.ipynb` and searching for the names in the evidence column.
