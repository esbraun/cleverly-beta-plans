# RM42 (b): refusal reason codes, site inventory

This inventory assigns a reason code to each refusal site in `src/cleverly` at commit `bb7a0ce`
(branch `claude/project-thread-3qebl2`). It follows plan revision 2: the code is independent of
the exception class, and no class changes except where the last sections recommend it.

Scope of the rows:

- every construction of `CapabilityError` and `_EValueRefusal` (raise, returned error, message
  constant, and each text a builder or a `_refuse_*` predicate returns);
- every `DataError`, `MethodConfigurationError`, `LongitudinalError`, `NotFittedError` and
  `CleverlyError` site whose code is not `invalid_declaration` (the default for those classes);
- the capability refusals that raise a plain `ValueError`, `TypeError` or `NotImplementedError`.

The inventory came from an AST pass over `src/cleverly` (every `Call` of the six classes and of
`refuse_inference`, `refuse_after_repeats`, `repeats_refusal`, `inference_refusal`), then a
read of each builder, closure and predicate that supplies the text. Line numbers are those of the
constructor call or of the `return` that yields the text. A row marked `propagate` passes another
row's text through, so its code is that row's code and the plan must carry the code with the text.

Code key: `invalid_declaration` (the declared sample or design cannot run the request),
`different_estimand` (the option changes the question), `implementation_gap` (valid method, no
implementation; needs a roadmap item), `inference_gap` (the estimate exists, the uncertainty does
not), `api_redirection` (the feature exists through another argument or object).


## Counts per code

Each count is a table row below. A row can group several lines with one text, so the site count is slightly higher. Rows that only pass another site's text through are counted apart.

| code | rows |
| --- | --- |
| `invalid_declaration` | 162 |
| `different_estimand` | 26 |
| `implementation_gap` | 172 |
| `inference_gap` | 41 |
| `api_redirection` | 47 |
| propagates or structural | 35 |
| total | 483 |

Rev 2.1 changes, against the rev 2 appendix: `invalid_declaration` 151 to 162, `different_estimand` 30 to 26, `implementation_gap` 176 to 172, `inference_gap` 39 to 41. The `study.py:2805` row became six axis rows. Three `different_estimand` rows moved to `invalid_declaration` (the `KNOWN_TREATMENT_DELTA_REFUSAL` raises), one moved to `implementation_gap` (`_simulated_confounding_incremental.py:39`). Seven `implementation_gap` rows moved to `invalid_declaration`. Three are guards that no public request reaches (`_simulated_confounding_request.py:181`, `:322`, `validation/refute.py:1375`), and four are the `study.py` developer guards (`:1968`, `:2180`, `:2188`, `:2216`). The split of `study.py:2805` adds two `inference_gap`, two `invalid_declaration` and two `implementation_gap` rows in place of one `invalid_declaration` row. The counts are computed from the per-file tables.

## Implementation gaps with no roadmap item (owner decision)

Each row is an `implementation_gap` whose text names no roadmap item, and for which no heading or future-investigations row in `docs/roadmap.md` owns the stop. The table is generated from the per-file rows with code `implementation_gap` and roadmap `NONE`. The last column names the proposed item in the next section. The owner opens that item, names an existing one, or re-codes the site.

| site | current text | alternative today | alternative to add | proposed item |
| --- | --- | --- | --- | --- |
| `assessment.py:4428 (text from assessment.py:1480 `_tipping_natural_course_reason`)` | "tipping_gamma answers for one estimand ... needs a natural-course sensitivity parameter that is not implemented" | yes (an explicit arm estimand; a different question) |  | G4 |
| `data/known_mechanism.py:281` | `CONTINUOUS_REFUSAL` "treatment_probabilities= gives arm probabilities ... A known density is not supported" | yes (fit without treatment_probabilities=) |  | G6 |
| `data/known_mechanism.py:543` | `CONTINUOUS_REFUSAL` | yes |  | G6 |
| `data/known_mechanism.py:553` | `CONTINUOUS_REFUSAL` | yes |  | G6 |
| `estimators/composite.py:490` | "This fit is not one of those compositions." | yes (TMLE or DRTMLE arm means) |  | G6 |
| `estimators/composite.py:509` | "No derivation of the composite indicator for a controlled direct effect is written here" | yes (drop rows missing completely at random; arm means) |  | G6 |
| `estimators/composite.py:576` | composite CDE (study design) | yes |  | G6 |
| `estimators/ctmle.py:1022` | "CTMLE does not support cv_evaluation=True: canonical CV-TMLE selection requires a separate fold-specific collaborative derivation" | yes (cv_evaluation=False; text does not say so) | name cv_evaluation=False | G5 |
| `estimators/ctmle.py:1084` | "CTMLE implements the published pooled collaborative estimator only; targeting_scheme='fold' ..." | yes (targeting_scheme='pooled') |  | G5 |
| `estimators/ctmle.py:1856` | `_DISCRETE_TREATMENT_REFUSAL` "CTMLE strategies require a discrete treatment" | no | TMLE(policies=...) on the continuous dose | G5 |
| `estimators/ctmle.py:1861` | `_DISCRETE_TREATMENT_REFUSAL` | no | TMLE(policies=...) on the continuous dose | G5 |
| `estimators/drtmle.py:742` | "DRTMLE supports the canonical cvFolds mapping only ... targeting_scheme='fold' ... cv_evaluation=True" | yes (targeting_scheme='pooled', cv_evaluation=False) |  | G5 |
| `estimators/drtmle.py:1158` | "missing-outcome DRTMLE requires guard=('Q', 'g') ... no partial-guard theorem is claimed" | yes (guard=('Q','g')) |  | G5 |
| `estimators/drtmle.py:1176` | "missing-outcome DRTMLE is not certified for a weight-tilted target law" | yes (drop weights=, or plain TMLE) |  | G5 |
| `estimators/reduced.py:159 (refuse_unsupported("continuous"), called at reduced.py:560, drtmle.py:1116, 1133)` | "the reduced-dimension regressions read a per-arm mechanism g(a ∣ W), and a continuous dose has no arms" | no | TMLE on the continuous dose | G5 |
| `estimators/tmle.py:947` | "targeting_scheme='fold' is not implemented for incremental interventions" | yes (targeting_scheme='pooled') |  | G7 |
| `estimators/tmle.py:1454` | "baseline strata are not combined with targeting_scheme='fold'" | yes (pooled targeting) |  | G7 |
| `estimators/tmle.py:1496` | "{targets} do not yet support intermediate=: combining the natural course with a controlled mediator intervention needs a separately identified ... parameter" | no | fit the natural-course target without intermediate= | G7 |
| `estimators/tmle.py:1506` | "cv_evaluation=True does not yet support {rr/or/msm}" | yes (cv_evaluation=False) |  | G7 |
| `estimators/tmle.py:2235` | "intermediate= is not implemented" | no | fit the natural-course target without intermediate= | G7 |
| `interventions/policy.py:533` | "policy {name} draws a continuous randomizer ... discretize it" | yes (a finite Randomizer) |  | G6 |
| `interventions/policy.py:1961` | "a modified treatment policy on a categorical treatment reads the level each unit received, and this fit declares a missing treatment ... not derived" | no | drop the rows with a missing treatment (MCAR) and fit TMLE(policies=) | G6 |
| `learners/crossfit.py:191 (`fold_strata_refusal`, raised as CapabilityError at estimators/tmle.py:1892, as MethodConfigurationError at methods.py:256/646, as ValueError at estimators/tmle.py:1059)` | "stratify_folds={...} requests stratification of {where} on {reads} ... No shipped result covers that split" | yes (stratify_folds='none') |  | G7 |
| `longitudinal/estimator.py:4550 (`tilt_mix_message`, longitudinal/regimen.py:1352)` | "regimen {label} sets node {node} by {kind}. IPSI estimates no density ratio for a modified treatment policy or a risk-ratio tilt" | yes (that plan without a tilt by LTMLE or SDR) |  | G8 |
| `methods.py:902` | "collaborative TMLE has no longitudinal derivation" | no (text) | method='tmle' (LTMLE) or 'sdr' | G5 |
| `methods.py:1006` | "DR-TMLE has no longitudinal derivation" | no (text) | method='sdr' (sequentially doubly robust) | G5 |
| `sensitivity/_derived.py:76` | "derived risk ratios require an arm contrast, not the {axis} axis" | no | evalue(result, 'rr') on an arm-indexed fit that requests rr, TMLE(estimands=('ate', 'rr')) | G3 |
| `sensitivity/_derived.py:78` | "derived risk ratios require an unconditioned marginal arm contrast" | no | evalue(result, '<marginal alias>') on the same fit, or evalue on a fit of the stratum's rows as their own study | G3 |
| `sensitivity/_derived.py:85` | "derived risk ratios are unavailable for fitted method {method}; only ordinary TMLE has a same-seed equality witness" | yes (fit rr as an estimand) |  | G3 |
| `sensitivity/_derived.py:90` | "derived risk ratios are unavailable for CV-evaluated fits" | yes (fit rr as an estimand) |  | G3 |
| `sensitivity/evalue.py:414` | "this package requires an unconditioned marginal arm contrast; this contrast is conditional on a baseline stratum" | no | evalue(result, '<marginal alias>') on the same fit, or evalue on a fit of the stratum's rows as their own study | G3 |
| `sensitivity/evalue.py:442` | `_STANDARDISED_MISSING_REFUSAL` | yes (reported rr/or E-value) |  | G3 |
| `sensitivity/evalue.py:445` | "{ATT/ATC} needs a conditional baseline risk and a supported conditional ratio target; neither is available" | no | evalue(result, 'ate') for the marginal ATE of the same arms (a different population); on a gaussian outcome the standardized ATT/ATC E-value runs (evalue.py:432-437) | G3 |
| `sensitivity/missingness.py:125` | `NATURAL_COURSE_TILT_REFUSAL` (targets/population_intervention.py:43) "NaturalCourseMean needs a natural-course sensitivity parameter, which is not implemented" | no | missingness_tilt on a fit of the same data that requests the arm means, estimands=('ey0', 'ey1', 'ate'); truncation_curve(result, mechanism=True) on this fit (positivity.py:1427 names it) | G4 |
| `sensitivity/missingness.py:178` | "missingness_tilt is written for the arm-indexed estimands; this fit declared incremental interventions ... has not been derived" | yes (support(); truncation_curve(mechanism=True)) |  | G4 |
| `sensitivity/missingness.py:203` | "missingness_tilt re-mixes the arm-indexed means ... + natural_course_tilt_refusal" | yes (name the arm means) |  | G4 |
| `sensitivity/missingness.py:208` | "missingness_tilt re-mixes the arm-indexed means ... A ratio, a regime mean, and an MSM coefficient have no derived tilt." | no | a ratio-only fit: request the arm means beside the ratio, estimands=('ey0', 'ey1', 'ate', 'rr'), and tilt them; a regime mean or an MSM coefficient: truncation_curve(result, mechanism=True) | G4 |
| `sensitivity/missingness.py:338` | `natural_course_tilt_refusal(natural)` (targets/population_intervention.py:166) | yes (request the arm means) |  | G4 |
| `sensitivity/missingness.py:342` | `stratum_refusal(result, name, "the MNAR tilt")` (sensitivity/_parameters.py:130) | yes (marginal alias; stratum as its own study) |  | G4 |
| `sensitivity/omitted_variable.py:479` | "omitted-variable sensitivity is not defined for median-combined repeats. A coordinatewise median of the bound's influence terms ..." | yes (fit one split) |  | G3 |
| `sensitivity/omitted_variable.py:685` | `stratum_refusal(result, estimand, "the omitted-variable bound")` | yes (marginal alias) |  | G3 |
| `sensitivity/omitted_variable.py:1696 (benchmark_refusal)` | "benchmark cannot drop every covariate of this fit ... Name a proper subset" | yes (a proper subset) |  | G3 |
| `sensitivity/positivity.py:842` | `NATURAL_COURSE_SUPPORT_REFUSAL` "NaturalCourseMean with missing outcomes fits no treatment propensity, and a response-only support report is not implemented" | yes (missingness row of diagnostics.nuisance_models()) |  | G4 |
| `sensitivity/_simulated_confounding_request.py:256` | "simulated_confounding does not cover a risk-ratio tilt fit ... this package has not derived that replay. Fit the static arms (ate) or an incremental odds tilt (ipsi)" | yes (ate or ipsi fit) |  | G2 |
| `sensitivity/_simulated_confounding_request.py:298` | "simulated_confounding supports ordinary TMLE, collaborative TMLE, and complete-outcome DR-TMLE; got {type}" | yes (TMLE, CTMLE, DRTMLE fit) |  | G2 |
| `sensitivity/_simulated_confounding_request.py:310` | "continuous simulated_confounding supports exact ordinary TMLE only; got {type}" | yes (TMLE) |  | G2 |
| `sensitivity/_simulated_confounding_request.py:1099 (text to check_only_declared_axis)` | "simulated_confounding supports an arm-indexed parameter, not a regimen, stochastic, incremental, modified-policy, or MSM parameter" | no | simulated_confounding on a binary fit that declares only the arm axis, TMLE(estimands=('ate',)) with no other counterfactual keyword | G2 |
| `sensitivity/_simulated_confounding_request.py:1103` | "simulated_confounding supports only an ATE, ATT, ATC, ... other parameters are outside its source boundary" | no | simulated_confounding(result, estimand=...) for an ATE, ATT, ATC, arm mean, rr, or, par or paf of a fit of the same data | G2 |
| `sensitivity/_simulated_confounding_request.py:1114 (text to check_only_declared_axis)` | "continuous simulated_confounding supports a modified-treatment-policy parameter, not an arm, regimen, ..." | no | simulated_confounding on a continuous fit that declares policies= alone, TMLE(policies=[Shift(delta, cap=...)]) | G2 |
| `sensitivity/_simulated_confounding_request.py:1118` | "continuous simulated_confounding supports only an ey_policy policy mean or ate_policy contrast" | no | simulated_confounding(result, estimand='ate_policy[...]') or an ey_policy mean other than the natural course | G2 |
| `sensitivity/_simulated_confounding_fixed.py:61` | "simulated_confounding supports exact MSM with identity, log, or logit link only" | yes (identity/log/logit link) |  | G2 |
| `sensitivity/_simulated_confounding_fixed.py:63` | "simulated_confounding supports exact Static, Rule, and Stochastic regimes only" | no | write the regime as Static, Rule(..., rule_kind='known') or Stochastic(..., density_kind='known') | G2 |
| `sensitivity/_simulated_confounding_fixed.py:349 (text to check_only_declared_axis)` | "simulated_confounding cannot replay this fixed-policy composition; only a point-treatment fixed regime or MSM without ... other counterfactual axes is supported" | no | fit the fixed regime or the MSM alone, with no other counterfactual keyword, intermediate= or horizons=, and call simulated_confounding on it | G2 |
| `study.py:2805` axis `regime`, item `Stochastic` (known density) | rewrite: "{Estimand} sets the continuous dose by a known stochastic density. That target is well posed, and this package has no estimator for a stochastic intervention on a continuous dose. A randomized modified policy with a finite known randomizer is supported." | no | ModifiedTreatmentPolicy([ModifiedPolicy(name, pieces={...}, randomizer=Randomizer(values, probabilities), policy_kind='known')]) (interventions/policy.py:437, :480), or MSMProjection | G6 |
| `validation/refute.py:1459` | "{name} has no outcome process or effect derivation for {functional}; use a backdoor-identified effect" | yes (a backdoor-identified effect) |  | G1 |
| `validation/refute.py:1471` | "{name} cannot replace an original outcome family={family} with the registered {process} process; the first catalog requires matching Gaussian outcome configurations" | no | refute(result, estimand=..., tests=('random_common_cause', 'subset')), the stability tests, on the same fit | G1 |
| `validation/refute.py:1502` | "{name} has no longitudinal outcome process or sequential effect derivation" | no | none in this package | G1 |
| `validation/refute.py:1506` | "{name} has no effect derivation for a non-binary treatment; the first process catalog covers code one against code zero" | no | refute(result, estimand=..., tests=('random_common_cause', 'subset')), the stability tests, on the same fit | G1 |
| `validation/refute.py:1511` | "{name} has no controlled-direct-effect outcome process or effect derivation" | no | refute(result, estimand=..., tests=('random_common_cause', 'subset')), the stability tests, on the same fit | G1 |
| `validation/refute.py:1515` | "{name} has no missing-outcome process or observation-model effect derivation" | no | refute(result, estimand=..., tests=('random_common_cause', 'subset')), the stability tests, on the same fit | G1 |
| `validation/refute.py:1519` | "{name} has no MSM outcome process or coefficient derivation" | no | refute(result, estimand=..., tests=('random_common_cause', 'subset')), the stability tests, on the same fit | G1 |
| `validation/refute.py:1521` | "{name} has no intervention-indexed outcome process or effect derivation" | no | refute(result, estimand=..., tests=('random_common_cause', 'subset')), the stability tests, on the same fit | G1 |
| `validation/refute.py:1532` | "{name} has no {kind} effect derivation; choose an additive mean contrast (ate, att, or atc)" | yes (ate, att, atc) |  | G1 |
| `validation/refute.py:1735` | "bootstrap_measurement_error supports point-treatment CausalData results; got {result family}" | no | none in this package | G1 |
| `validation/refute.py:1745` | "bootstrap_measurement_error cannot perturb selected strata variables while preserving target metadata" | no | BootstrapMeasurementError(variables=<the adjustment variables other than the strata>) | G1 |
| `data/validate.py:117` | "{name} must be binary; found {k} distinct values. Multi-valued treatments are not supported by the classic TMLE estimator." (reached only from data/causal_data.py:548 for the intermediate variable) | no | a binary intermediate (text names the wrong variable) | G6 |
| `data/validate.py:508` | "no covariates supplied. TMLE needs at least one covariate ... use ... a simple difference in means instead." | no | none in this package | G7 |
| `data/causal_data.py:1453` | "a missing treatment is supported for an arm-coded treatment only; {A} is declared {kind}, and a conditional density ... has no composite indicator" | no | drop rows with a missing dose (MCAR) | G6 |
| `utils/bounds.py:153` | "LTMLE has no automatic cumulative-bound selection procedure ... Pass a scalar lower bound or an explicit (lower, upper) pair." | yes (an explicit bound) |  | G8 |

## Proposed roadmap items for unplanned gaps

Each item states the gap only. It makes no claim about the theory that a fix needs. The item text in `docs/roadmap.md` must say which missing piece blocks each row: an estimator, an influence curve, or a validation study.

| item | title | gap | rows |
| --- | --- | --- | --- |
| G1 | Refute process catalog beyond the binary Gaussian backdoor ATE | The registered refute processes cover a binary treatment, a Gaussian outcome and an arm-indexed backdoor effect only. Other families, treatments, designs and the bootstrap measurement-error test have no process or effect derivation. | 11: `validation/refute.py:1459`, `validation/refute.py:1471`, `validation/refute.py:1502`, `validation/refute.py:1506`, `validation/refute.py:1511`, `validation/refute.py:1515`, `validation/refute.py:1519`, `validation/refute.py:1521`, `validation/refute.py:1532`, `validation/refute.py:1735`, `validation/refute.py:1745` |
| G2 | Simulated-confounding estimator and parameter boundaries | simulated_confounding replays ordinary TMLE, C-TMLE and complete-outcome DR-TMLE on a fixed list of parameter axes and regime kinds. Other estimators, axes, regime kinds and fixed-policy compositions have no replay. | 10: `sensitivity/_simulated_confounding_request.py:256`, `sensitivity/_simulated_confounding_request.py:298`, `sensitivity/_simulated_confounding_request.py:310`, `sensitivity/_simulated_confounding_request.py:1099`, `sensitivity/_simulated_confounding_request.py:1103`, `sensitivity/_simulated_confounding_request.py:1114`, `sensitivity/_simulated_confounding_request.py:1118`, `sensitivity/_simulated_confounding_fixed.py:61`, `sensitivity/_simulated_confounding_fixed.py:63`, `sensitivity/_simulated_confounding_fixed.py:349` |
| G3 | E-value, derived risk ratio and omitted-variable bound targets | The E-value and the omitted-variable bound read an unconditioned marginal arm contrast from one TMLE fit. Stratum contrasts, ATT and ATC ratios, other fitted methods, CV-evaluated fits and median-combined repeats are refused. | 10: `sensitivity/_derived.py:76`, `sensitivity/_derived.py:78`, `sensitivity/_derived.py:85`, `sensitivity/_derived.py:90`, `sensitivity/evalue.py:414`, `sensitivity/evalue.py:442`, `sensitivity/evalue.py:445`, `sensitivity/omitted_variable.py:479`, `sensitivity/omitted_variable.py:685`, `sensitivity/omitted_variable.py:1696` |
| G4 | Missingness tilt and natural-course sensitivity targets | missingness_tilt re-mixes the arm-indexed means. The natural-course mean, ratios, regime means, MSM coefficients, incremental fits and stratum rows have no tilt, and the natural-course fit has no support report. | 8: `sensitivity/missingness.py:125`, `sensitivity/missingness.py:178`, `sensitivity/missingness.py:203`, `sensitivity/missingness.py:208`, `sensitivity/missingness.py:338`, `sensitivity/missingness.py:342`, `assessment.py:4428`, `sensitivity/positivity.py:842` |
| G5 | C-TMLE and DR-TMLE options outside F5 | Fold-local targeting, CV evaluation, a continuous dose, partial guards on missing outcomes, a weight-tilted target law and a longitudinal design are refused by C-TMLE or DR-TMLE, and F5 does not list them. | 10: `estimators/ctmle.py:1022`, `estimators/ctmle.py:1084`, `estimators/ctmle.py:1856`, `estimators/ctmle.py:1861`, `estimators/drtmle.py:742`, `estimators/drtmle.py:1158`, `estimators/drtmle.py:1176`, `estimators/reduced.py:159`, `methods.py:902`, `methods.py:1006` |
| G6 | Missing-treatment, continuous-dose and composite compositions | A known density for a continuous dose, a missing continuous or MTP treatment, a randomizer with a continuous law, a stochastic intervention on a continuous dose, a non-binary intermediate and some composite-indicator compositions have no estimator. | 11: `data/known_mechanism.py:281`, `data/known_mechanism.py:543`, `data/known_mechanism.py:553`, `data/causal_data.py:1453`, `estimators/composite.py:490`, `estimators/composite.py:509`, `estimators/composite.py:576`, `interventions/policy.py:533`, `interventions/policy.py:1961`, `study.py:2805`, `data/validate.py:117` |
| G7 | Point TMLE fold, CV, intermediate and no-covariate options | Point TMLE refuses fold-local targeting for incremental and stratified fits, CV evaluation of ratios and MSMs, intermediate= with the natural course, stratified folds on some reads, and a design with no covariates. | 7: `estimators/tmle.py:947`, `estimators/tmle.py:1454`, `estimators/tmle.py:1496`, `estimators/tmle.py:1506`, `estimators/tmle.py:2235`, `learners/crossfit.py:191`, `data/validate.py:508` |
| G8 | Longitudinal options: automatic cumulative bounds and mixed tilt plans | LTMLE has no automatic cumulative-bound selection, and IPSI refuses a regimen that mixes an odds tilt with a modified policy or a risk-ratio tilt. | 2: `utils/bounds.py:153`, `longitudinal/estimator.py:4550` |

The eight items cover 69 rows. `study.py:2805` in G6 is the axis-`regime` row with a `Stochastic` item.

## Sites whose text frames a stochastic or continuous policy as the wrong question

The roadmap says a new refusal must not call a stochastic or continuous policy an inappropriate
question. No site in `src/` uses that word, or "meaningless", "ill-posed" or "nonsense". The sites
below put the obstacle in the question rather than in the implementation or the inference, so the
RM42 rewrite should review their wording.

| site | text | why it is listed |
| --- | --- | --- |
| `study.py:2805` | "{Estimand} is indexed by {axis}, which a continuous dose does not provide; a continuous-dose design supports modified treatment policies and MSM projections" | the strongest case. It refuses a `Stochastic` regime on a continuous dose as if the question had no meaning. A stochastic intervention with a known density on a continuous dose is a well-posed target, and the reason is an implementation and inference gap |
| `longitudinal/regimen.py:1137` | "A static dose on a continuous treatment is not pathwise differentiable" | true statement; it reads as "wrong question" unless the text names the inference gap and offers the policy alternative first |
| `interventions/policy.py:1208` | "That parameter is not pathwise differentiable ..., so no root-n interval exists" | same; it does name two alternatives |
| `interventions/policy.py:1280` | "A policy that collapses an interval of a continuous dose to one value is not pathwise differentiable" | same, and it names no alternative |
| `interventions/policy.py:1150` | "an apply= that maps an interval to one dose is not pathwise differentiable" | same; the fix is a declaration (`pieces=`) |
| `longitudinal/regimen.py:1133` (`tilt_continuous_message`) | "a continuous dose has no such odds" | names the missing object (odds) correctly; listed only because it refuses a stochastic policy on a continuous node |
| `estimators/ctmle.py:1856`, `:1861` (`_DISCRETE_TREATMENT_REFUSAL`) | "a continuous dose has no finite arm vector" | the stop is the C-TMLE implementation, not the dose |

Rev 2.1 resolves two items of review Major 1. The `study.py:2805` row is now six rows, one per
refused axis (see `### study.py`). The rewrite names the inference gap for a fixed dose and the
implementation gap for a known stochastic density, and it no longer refuses a well-posed target as
a wrong question. The `KNOWN_TREATMENT_DELTA_REFUSAL` rows (`data/known_mechanism.py:94`,
`estimators/composite.py:492`, `:573`) are now `invalid_declaration`, because the question is
unchanged and the declared mechanism does not identify it.

## Alternatives for `refuse_inference` and `inference_refusal`

`refuse_inference` (`exceptions.py:174`), `inference_refusal` (`assessment.py:4099`),
`_evalue_inference_refusal` (`sensitivity/evalue.py:427`) and `variable_importance.py:274` read one
`NON_INFERENTIAL` status (`_inference_status.py`). Plan rev 2.1 adds a
`StatusRecord.alternative` field, and each refusal takes its alternative from that field.

| status | diagnostic today | alternative for an interval | roadmap | note |
| --- | --- | --- | --- | --- |
| `working_mechanism_plugin` | `plugin_std_error`, `plugin_interval` | fit `TMLE` or `DRTMLE` on the same design | F18 | |
| `generated_design_plugin` | `plugin_std_error`, `plugin_interval` | fit `TMLE` (the status text says "For an interval, fit TMLE") | F19 | |
| `estimated_weight_plugin` | `plugin_std_error`, `plugin_interval` | `DRTMLE(guard=())` or `TMLE` (the status text names both) | F5 | |
| `few_cluster_plugin` | `plugin_std_error`, `plugin_interval` | none in this package | F28 | an interval needs at least `MINIMUM_INTERVAL_CLUSTERS` = 10 clusters (20 for a longitudinal fit). A fit without `id=` misstates the independent unit |
| `constant_node_plugin` | `plugin_std_error`, `plugin_interval` | none in this package | F31 | the status is per parameter; the other parameters of the same fit keep their intervals |

## Findings to read first

1. **`estimators/reduced.py:941` drops the class.** It catches `ValueError`, which includes
   `CapabilityError` and `DataError`, and re-raises a plain `ValueError` with a stratum prefix. Any
   code on the inner error is lost there, and a validation study then treats the error as fatal
   by type (`validation/_failures.py`). The re-raise must keep the class and the code.
2. **The `_ESTIMATED_DENSITY` site carries two plan codes.** The plan review assigns
   `inference_gap` to "estimated density" and `api_redirection` to "Stochastic odds tilt ->
   incremental=". Both reach the same raise (`_declarations.py:121` through
   `interventions/base.py:614`), and the code cannot tell an odds tilt from another estimated
   density. Rev 2.1: one `inference_gap` refusal at the site. The text names two alternatives:
   `TMLE(incremental=)` for an odds tilt, and `Stochastic(..., density_kind='known')` for a
   density that does not read the sample.
3. **"A fitted cap" has no raise site.** `Shift` and `Scale` require `cap=` with no default
   (`interventions/policy.py:189-198`), so the only failure is Python's own `TypeError` for the
   missing argument. No code can attach. The scope-and-refusals row stays a design statement.
4. **`data/validate.py:117` names the wrong variable.** `encode_binary` is reached only for the
   intermediate variable (`data/causal_data.py:548`), and its text says "Multi-valued treatments
   are not supported by the classic TMLE estimator". Multi-valued treatments are supported. The
   stop is a binary-only intermediate.
5. **Exception class decides study fate.** `validation/_failures.py` stops a study on
   `CapabilityError`, `MethodConfigurationError` and `TypeError`, and records a replicate failure
   for `DataError` and `LongitudinalError`. So the two multi-arm tilt refusals
   (`interventions/incremental.py:116`, `longitudinal/regimen.py:1067`), which are
   `implementation_gap` but raise `DataError`, are recorded per replicate instead of stopping the
   study. Converting a plain refusal to `DataError` has the same effect, which is why the
   recommendations below avoid `DataError` for a configuration refusal.
6. **Rows and caches carry text only.** `AssessmentCapability.reason`, `MethodAvailability.reason`,
   the `_EValueRefusal` selection cache (`assessment.py:3956`), the replay omission list
   (`assessment.py:1207`, `:1211`) and every `str | None` predicate return a sentence. RM42 must
   carry the code beside each of them, or `assessment.py:1733` and `study.py:3410`/`:3427` cannot
   re-raise with the right code.
7. **69 `implementation_gap` rows have no roadmap item** (list above). The section "Proposed
   roadmap items for unplanned gaps" groups them into eight items, G1 to G8.

## Plan-review corrections, as verified against the code

| correction | verified result |
| --- | --- |
| `refuse_after_repeats` for `contrast()` and `ratio()` (`estimators/base.py:996`, `:1085`) is `api_redirection` | confirmed. Both texts say "Request the contrast as an estimand before fitting" |
| other `refuse_after_repeats` calls are `inference_gap` | `covariance()` (`estimators/base.py:931`) and `simultaneous=True` (`estimators/tmle.py:1472`, `:1730`) are `inference_gap` |
| `omitted_variable.py:479` judged separately | `implementation_gap`, roadmap NONE. The median-combined report has no bound at all, not only no interval, because "a coordinatewise median of the bound's influence terms would not be the influence function of the median bound". Fitting one split is the alternative |
| `_refuse_replay` codes | every code is `invalid_declaration`. See the replay-code table below |
| wrong-by-construction rows | see the wrong-by-construction table below |
| NON_INFERENTIAL status refusals (`refuse_inference`) are `inference_gap` | confirmed at all nine call sites, and at `inference_refusal` (`assessment.py:4099`) and `_evalue_inference_refusal` (`sensitivity/evalue.py:427`) |

### Replay codes (`longitudinal/estimator.py:206-211`, scope-and-refusals.md:268-300)

| code | where it is set | code |
| --- | --- | --- |
| `longitudinal_replay_learner_unclonable` | `longitudinal/estimator.py:741`, raised at `:4702` | `invalid_declaration` |
| `longitudinal_replay_random_state_unseeded` | replay recipe | `invalid_declaration` |
| `longitudinal_replay_random_state_non_integer` | replay recipe | `invalid_declaration` |
| `longitudinal_replay_fitted_bound_mismatch` | `longitudinal/estimator.py:4976` | `invalid_declaration` (the retained learners do not reproduce the stored fit) |
| `longitudinal_replay_regimen_declaration` | `assessment.py:1208` | `invalid_declaration` |
| `longitudinal_replay_msm_declaration` | `assessment.py:1212` | `invalid_declaration` |
| `point_replay_function_declaration` (scope-and-refusals.md:292) | `assessment.py` replayability | `invalid_declaration` |
| `point_replay_refit_configuration` | `estimators/tmle.py:1926` | propagates the refit preflight's code |

### Wrong-by-construction rows (scope-and-refusals.md:335-404)

| row | site | class | code |
| --- | --- | --- | --- |
| `g_bounds=` on an `incremental=` fit | `estimators/tmle.py:985` | plain `ValueError` | `different_estimand` |
| `truncation_curve()` on an `incremental=` fit | `sensitivity/positivity.py:1409` | `CapabilityError` | `different_estimand` |
| C-TMLE on an `incremental=` fit | `estimators/ctmle.py:1822` | `CapabilityError` | `different_estimand` |
| a fitted `cap=` | none (required argument) | none | none; see finding 3 |
| estimated `Stochastic` density | `_declarations.py:121` via `interventions/base.py:614` | `CapabilityError` | `inference_gap`; alternatives `TMLE(incremental=)` and `Stochastic(..., density_kind='known')` |
| a population odds tilt as a `Stochastic` density | the same site | `CapabilityError` | `inference_gap`; one refusal with the estimated-density row. The text names both alternatives (finding 2) |
| user `Intervention` with an estimated density | `_declarations.py:121` via `interventions/base.py:692` | `CapabilityError` | `inference_gap` |
| learned `Rule` or `DynamicRegimen` | `_declarations.py:121` via `interventions/base.py:653` | `CapabilityError` | `inference_gap` |
| estimated MSM design or weight | `_declarations.py:121` via `msm.py:382`, `:343` | `CapabilityError` | `inference_gap` |
| frequency weights | `data/weighting.py:404` | `DataError` | `invalid_declaration` |
| off-grid censoring | `longitudinal/data.py:810` | `DataError` | `invalid_declaration` |
| splitting a cluster across folds | `learners/crossfit.py:1514` | plain `ValueError` | `invalid_declaration` |
| `ratio(..., kind="or")` on a non-binary outcome | `inference/results.py:582` | `CapabilityError` | `api_redirection` (names `kind="rr"`) |
| joint covariance, contrasts, bands after `repeats=` | `estimators/base.py:931`, `:996`, `:1085`; `estimators/tmle.py:1472` | `CapabilityError` | see the first table |
| a one-shot non-identity-link MSM | no refusal; the alternation always runs | none | none |
| a binary-only target on a multi-arm fit | `targets/__init__.py:250` | plain `ValueError` | `invalid_declaration` |
| `LTMLE` outcome missing for a reason other than censoring | `longitudinal/estimator.py:512` (`_REFUSED["delta"]`) | plain `TypeError` | `api_redirection` |
| supplied `SplitPlan` labels, or reuse on other rows | `learners/crossfit.py:836`, `:934` | `DataError` | `invalid_declaration` |

## `except` clauses in `src/` that catch a cleverly error

| clause | catches | what it does with the error |
| --- | --- | --- |
| `_declarations.py:146` | `(CapabilityError, DataError)` | returns `False`; code dropped by design (a predicate) |
| `assessment.py:1207` | `(CapabilityError, DataError)` | appends `longitudinal_replay_regimen_declaration` |
| `assessment.py:1211` | `(CapabilityError, DataError)` | appends `longitudinal_replay_msm_declaration` |
| `assessment.py:1970` | `CapabilityError` | turns the refusal into an `UNAVAILABLE` `AssessmentItem` with "the operation declined this request: {error}"; the item must carry the code |
| `assessment.py:3956` | `_EValueRefusal` | caches `(status, str(error))`; re-raised at `:3961`. The cache must store the code |
| `assessment.py:3973` | `_EValueRefusal` | builds the E-value capability row from status and text |
| `study.py:2611` | `(AttributeError, CapabilityError, DataError, KeyError, TypeError, ValueError)` | returns `False` (an identification-equality predicate) |
| `validation/refute.py:1168` | `CapabilityError` | returns `str(error)` as a refute rule's text |
| `validation/refute.py:1209` | `CapabilityError` | returns `str(error)` as a refute rule's text |
| `sensitivity/_simulated_confounding_request.py:984` | `CapabilityError` | returns `str(error)` from `simulated_confounding_refusal` |
| `sensitivity/_simulated_confounding_common.py:105` | `DataError` | re-raises `CapabilityError(f"{error}: {cause}")` |
| `sensitivity/_simulated_confounding_fixed.py:360` | `DataError` | re-raises `CapabilityError(f"{error}: {cause}")` |
| `sensitivity/omitted_variable.py:1691` | `DataError` | returns `None` (the call reports the malformed request itself) |
| `estimators/_strata.py:327` | `DataError` | re-raises `DataError` with a stratum prefix |
| `learners/crossfit.py:829` | `(ValueError, DataError)` | re-raises `DataError` naming the split-plan repeat |
| `longitudinal/regimen.py:1272`, `:1296`, `:1325`, `:1398` | `DataError` | `continue` (predicates skip a malformed plan) |

No clause in `src/` names `CleverlyError`, `MethodConfigurationError`, `LongitudinalError` or
`NotFittedError`. These broader clauses also catch cleverly errors, because `CapabilityError`,
`DataError` and `MethodConfigurationError` subclass `ValueError`:

| clause | catches | what it does |
| --- | --- | --- |
| `estimators/tmle.py:1926` | `ValueError` | `_refit_configuration_refusal` returns `str(error)`; the `refit_nuisances` slot needs the code |
| `estimators/drtmle.py:637` | `ValueError` | `_reduction_configuration_refusal` returns `str(error)` |
| `estimators/reduced.py:941` | `ValueError` | re-raises a plain `ValueError`; see finding 1 |
| `estimators/tmle.py:4586` | `ValueError` | swallowed when the target declares `undefined_when` and `drop_undefined` is set |
| `longitudinal/estimator.py:4946` | `(TypeError, ValueError)` | re-raises `CapabilityError` (`:4949`) |
| `longitudinal/estimator.py:4961` | `(KeyError, ValueError)` | re-raises `CapabilityError` (`:4966`) |
| `sensitivity/_simulated_confounding_fixed.py:119`, `:146` | `ValueError` | re-raise `CapabilityError` |
| `sensitivity/_simulated_confounding_request.py:688` | `ValueError` | re-raises `CapabilityError` |
| `sensitivity/_simulated_confounding_request.py:986` | `(TypeError, ValueError)` | returns `None` (malformed request) |
| `validation/refute.py:1628`, `:1649` | `Exception` | records a `ReplicationFailure` with `error_type` and `message`; add the code |
| `validation/simulation.py:923` | `Exception` | records a `ReplicationFailure` when `recordable(error)`; otherwise re-raises |
| `sensitivity/simulated_confounding.py:1011` | `Exception` | records a cell `ReplicationFailure` |
| `longitudinal/regimen.py:455`, `:486` | `Exception` from a user callable | re-raise `DataError`; a cleverly error raised inside a user rule would be re-classed |
| `longitudinal/estimator.py:741` | `Exception` from `clone` | records `longitudinal_replay_learner_unclonable` |

## Wrappers that re-raise one cleverly error as another (the code must propagate)

| wrapper | from | to | code to carry |
| --- | --- | --- | --- |
| `sensitivity/_simulated_confounding_common.py:105-108` | `DataError` | `CapabilityError` | the `DataError`'s code (`invalid_declaration`) |
| `sensitivity/_simulated_confounding_fixed.py:119-120` | `ValueError` (from `tuple.index`) | `CapabilityError` | `invalid_declaration` |
| `sensitivity/_simulated_confounding_fixed.py:146-147` | `ValueError` (from `tuple.index`) | `CapabilityError` | `invalid_declaration` |
| `sensitivity/_simulated_confounding_fixed.py:360-361` | `DataError` | `CapabilityError` | the `DataError`'s code |
| `sensitivity/_simulated_confounding_request.py:688-689` | `ValueError` | `CapabilityError` | `invalid_declaration` |
| `estimators/_strata.py:327` | `DataError` | `DataError` | the inner code |
| `learners/crossfit.py:829` | `ValueError` or `DataError` | `DataError` | the inner code, else `invalid_declaration` |
| `estimators/reduced.py:941` | `ValueError` (any subclass) | plain `ValueError` | the inner code; keep the class |
| `longitudinal/estimator.py:4946-4949` | `TypeError` or `ValueError` | `CapabilityError` | `invalid_declaration` |
| `longitudinal/estimator.py:4961-4966` | `KeyError` or `ValueError` | `CapabilityError` | `invalid_declaration` |
| `assessment.py:1733` | a capability row's reason | `CapabilityError` | the row's code |
| `assessment.py:3961` | a cached `_EValueRefusal` | `_EValueRefusal` | the cached code |
| `study.py:3410`, `:3427` | a `MethodAvailability` reason | `CapabilityError` | the record's code |
| `estimators/composite.py:437` (`_message`) and the `refuse` closures at `estimators/tmle.py:2049`, `:2188` | a reason string | `CapabilityError` | the caller's code; give each builder a `code` argument |

## Recommendations for the plain `ValueError` and `TypeError` refusals

`validation/_failures.py` makes `CapabilityError`, `MethodConfigurationError` and `TypeError`
fatal in a study, and `DataError` recordable. A plain `ValueError` raised in `cleverly` is fatal.
Every class recommended here keeps the study behaviour fatal, and each is a `ValueError` subclass,
so the `except ValueError` clauses at `estimators/tmle.py:1926` and `estimators/drtmle.py:637`
still collect the refusal into the replay slot.

| site | today | code | recommended class | `except` clauses checked on the call path |
| --- | --- | --- | --- | --- |
| `longitudinal/estimator.py:512` (`refuse_unsupported`, `_REFUSED`; called at `:3043`, `:3270`) | `TypeError` | per key: `api_redirection`, except `intermediate` and `eliminate` (`different_estimand`) | `CapabilityError` | no clause on the constructor or `fit` path catches `TypeError` or `ValueError`. `validation/simulation.py:923` treats both classes as fatal. Tests that expect `TypeError` change. The unknown-keyword branch at `:508` stays `TypeError` |
| `longitudinal/estimator.py:4243` (`SDR_NO_FLUCTUATION`) | `TypeError` | `api_redirection` | `MethodConfigurationError` | no clause on the path. `methods.py:1097` already raises `MethodConfigurationError` with this text |
| `longitudinal/estimator.py:4462` (`IPSI_NO_FLUCTUATION`) | `TypeError` | `invalid_declaration` | `MethodConfigurationError` | no clause on the path; `methods.py:1178` raises the same class |
| `longitudinal/estimator.py:4516` (`IPSI_POINT_REFUSAL`) | `TypeError` | `api_redirection` | `MethodConfigurationError` | no clause on the path; `methods.py:1172` raises the same class |
| `learners/crossfit.py:1507` ("repeated") | `ValueError` | `api_redirection` | `MethodConfigurationError` | `refuse_scheme` has no caller in `src/`, so no clause applies. `tests/unit/test_learners.py` calls it |
| `learners/crossfit.py:1514` ("splitting a cluster across folds") | `ValueError` | `invalid_declaration` | `MethodConfigurationError` | as `:1507` |
| `msm.py:297` (`refuse_unsupported("link")`, reached from `msm.py:255`) | `ValueError` | `invalid_declaration` | `MethodConfigurationError` | callers of `link_for`: `msm.py:669`, `:855`, `:945`, `:1065`, `:1076`, `:1094`, `:1242`; `inference/influence.py:2118`; `longitudinal/msm.py:237`, `:304`, `:323`, `:336`, `:421`, `:931`, `:1173`. The clauses at `msm.py:786`, `:800` and `longitudinal/msm.py:440` are not on the path. `msm.py:311` stays `ValueError` (internal guard) |
| `targets/__init__.py:239` (off-axis estimands) | `ValueError` | `api_redirection` | `CapabilityError` | `resolve_estimands` is called at `estimators/tmle.py:1442`, `:2085`, `:2173` and `estimators/drtmle.py:1194`. `estimators/tmle.py:1926` catches `ValueError` and still catches the subclass. `estimators/tmle.py:4586` wraps `target.build` only. The `Exception` clauses (`validation/refute.py:1628`, `:1649`, `sensitivity/simulated_confounding.py:1011`, `validation/simulation.py:923`) record a new `error_type`; the class stays fatal |
| `targets/__init__.py:250` (binary-only target, multi-arm fit) | `ValueError` | `invalid_declaration` | `CapabilityError` | as `:239` |
| `targets/__init__.py:264` (rr/or on a continuous outcome) | `ValueError` | `invalid_declaration` | `CapabilityError` | as `:239` |
| `estimators/tmle.py:985` (`g_bounds=` with `incremental=`) | `ValueError` | `different_estimand` | `CapabilityError` | the refit preflight path is caught at `estimators/tmle.py:1926` as `ValueError`, which still catches. The sibling `truncation_curve` refusal is `CapabilityError` |
| `estimators/tmle.py:1059` (cross-fit policy reason, engine) | `ValueError` | `invalid_declaration`; stratified folds `implementation_gap` | `MethodConfigurationError` | caught at `estimators/tmle.py:1926`, which still catches. `methods.py:256`, `:646` raise the same sentence as `MethodConfigurationError` |
| `estimators/tmle.py:1552` (`KNOWN_SCREEN_REFUSAL`) | `ValueError` | `invalid_declaration` | `MethodConfigurationError` | caught at `estimators/tmle.py:1926`, which still catches |
| `estimators/_nuisance.py:1589` (`_check_companion`, called at `:1239` in `fit_nuisances`) | `NotImplementedError` | `implementation_gap` (F5) | `CapabilityError` | no clause on the path. `estimators/reduced.py:941` wraps `_pooled_column` only. The public refusal at `estimators/drtmle.py:1181` is `CapabilityError` |
| `estimators/targeting.py:320` (`build_submodel`) | `NotImplementedError` | `implementation_gap` (X10) | `CapabilityError` | no clause on the path. The public refusal at `msm.py:446` is `CapabilityError` |
| `estimators/targeting.py:2245` | `ValueError` | `implementation_gap` | keep `ValueError` | internal backstop; `estimators/drtmle.py:742` refuses first |
| `estimators/_nuisance.py:1298` | `ValueError` | `invalid_declaration` | keep `ValueError` | internal backstop; the public refusal runs first |
| `estimators/base.py:1421`, `:1427` | `ValueError` | `api_redirection` / `different_estimand` | `CapabilityError` | result accessors; no clause on the path |
| `longitudinal/estimator.py:2108`, `:2114` | `ValueError` | `api_redirection` / `different_estimand` | `CapabilityError` | result accessors; no clause on the path |
| `longitudinal/estimator.py:1275`, `:1360`, `:1368`, `:1372`, `:1972`, `:1981`, `:1995` | `ValueError` | `different_estimand` | `CapabilityError` | result accessors; no clause on the path. The sibling complement refusal (`:481`) is already `CapabilityError` |
| `longitudinal/estimator.py:1810` | `ValueError` | `invalid_declaration` | `CapabilityError` | post-fit accessor; no clause on the path |
| `longitudinal/estimator.py:3647` (`_horizons` in `fit`) | `ValueError` | `invalid_declaration` | `MethodConfigurationError` | an argument value checked in `fit`; no clause on the path |
| `longitudinal/regimen.py:1598` (multi-node plan on a held design) | `ValueError` | `different_estimand` | `CapabilityError` | no clause on the path. `longitudinal/regimen.py:455`, `:486` wrap user callables only |
| `inference/influence.py:1111`, `inference/results.py:99`, `inference/multiplier.py:475` | `ValueError` | `inference_gap` | `CapabilityError` | no clause on the path. `inference/results.py:378`, `inference/influence.py:749` and `estimators/_nuisance.py:1257` are not on it. The band refuses other statuses with `CapabilityError` (`inference/multiplier.py:468`, `:470`) |
| `inference/cluster.py:677` | `ValueError` | `inference_gap` (F28) | keep `ValueError` | a guard; the status gate runs first, as its text says |
| `utils/bounds.py:153` (no automatic `LTMLE` bound) | `ValueError` | `implementation_gap`, NONE (G8) | `MethodConfigurationError` | `longitudinal/estimator.py:4946` catches `(TypeError, ValueError)` and re-raises `CapabilityError`; that wrapper must carry the inner code |
| `study.py:1004` (`TimeToEvent` with time-varying covariates) | `TypeError` | `api_redirection` | `CapabilityError` | design construction; no clause on the path |

Each row names one class. The "keep" rows are internal guards that a public refusal precedes.

## Sites by file

Columns: site; exception class; current text (or the constant name); code; roadmap item the text names or should name (`-` when the code needs none, `NONE` when no item exists); whether an alternative exists today; the alternative to add when none is named.

### _declarations.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `_declarations.py:119` | CapabilityError | `self.undeclared` (FunctionDeclaration.refuse) | per instance: invalid_declaration (see the seven instances below) | - | - |  |  |
| `_declarations.py:121` | CapabilityError | `self.estimated` (FunctionDeclaration.refuse) | per instance: inference_gap (see below) | - | - |  |  |
| `_declarations.py:97` | DataError | "{field} must be 'known', 'estimated' or None" | invalid_declaration (default) | - | - |  |  |

### FunctionDeclaration instances (texts raised by _declarations.py:119/121; code belongs on the instance, two codes per instance)

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `msm.py:343 (_WEIGHTS_DECLARATION.undeclared = _UNDECLARED_WEIGHTS)` | CapabilityError | `_UNDECLARED_WEIGHTS` "MSM weights= needs a declaration..." | invalid_declaration | - | yes |  |  |
| `msm.py:343 (_WEIGHTS_DECLARATION.estimated = _ESTIMATED_WEIGHTS)` | CapabilityError | `_ESTIMATED_WEIGHTS` "an estimated MSM projection weight (a 'stabilised' MSM) is refused" | inference_gap | NONE (RM27-style witness, no open item) | yes | fixed weights= with weights_kind='known', or unweighted MSM |  |
| `msm.py:382 (_DESIGN_DECLARATION.undeclared)` | CapabilityError | `_UNDECLARED_DESIGN` "MSM design= needs a declaration of what the callable is" | invalid_declaration | - | yes |  |  |
| `msm.py:382 (_DESIGN_DECLARATION.estimated)` | CapabilityError | `_ESTIMATED_DESIGN` "an estimated MSM design is refused" | inference_gap | NONE | yes (centre chosen independently, design_kind='known'; MSM.linear) |  |  |
| `longitudinal/msm.py:162 (_EVALUATED_FUNCTIONS_DECLARATION.undeclared)` | CapabilityError | "the saved longitudinal MSM projection has no proof that its design and projection weights were declared known" | inference_gap | - | yes (refit with design_kind='known') |  |  |
| `longitudinal/msm.py:162 (_EVALUATED_FUNCTIONS_DECLARATION.estimated)` | CapabilityError | "the saved longitudinal MSM projection does not declare known design and projection weights" | inference_gap | - | yes (refit) |  |  |
| `interventions/base.py:614 (_DENSITY_DECLARATION.undeclared)` | CapabilityError | `_UNDECLARED_DENSITY` | invalid_declaration | - | yes |  |  |
| `interventions/base.py:614 (_DENSITY_DECLARATION.estimated)` | CapabilityError | `_ESTIMATED_DENSITY` "A sample-derived density is refused" | inference_gap | NONE | yes (TMLE(incremental=[...]) for an odds tilt) | add the second alternative to the same text: a Stochastic(..., density_kind='known') whose density does not read the sample | one refusal, as appendix finding 2 says: FunctionDeclaration.refuse sees only density_kind == 'estimated' and cannot tell an odds tilt from another estimated density. Plan section 8's two-refusal split is withdrawn |
| `interventions/base.py:653 (_RULE_DECLARATION.undeclared)` | CapabilityError | `_UNDECLARED_RULE` | invalid_declaration | - | yes |  |  |
| `interventions/base.py:653 (_RULE_DECLARATION.estimated)` | CapabilityError | `_ESTIMATED_RULE` "a treatment rule learned from the analysis sample is refused" | inference_gap | X11 (longitudinal), F27 | yes (LearnedRuleValue, point treatment) |  |  |
| `interventions/base.py:692 (_INTERVENTION_DECLARATION.undeclared)` | CapabilityError | `_UNDECLARED_INTERVENTION` | invalid_declaration | - | yes |  |  |
| `interventions/base.py:692 (_INTERVENTION_DECLARATION.estimated)` | CapabilityError | `_ESTIMATED_INTERVENTION` | inference_gap | NONE | yes (Incremental / incremental=) |  |  |
| `interventions/policy.py:160 (_POLICY_DECLARATION.undeclared)` | CapabilityError | "a modified treatment policy d(a, h) can close over any estimate... Declare policy_kind='known'" | invalid_declaration | - | yes |  |  |
| `interventions/policy.py:160 (_POLICY_DECLARATION.estimated)` | CapabilityError | "A policy fitted to the analysis sample makes the estimand data-dependent" | inference_gap | NONE | yes (IPSI(regimens=[Incremental]) for an odds tilt) |  |  |

### assessment.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `assessment.py:1733` | CapabilityError | "{kind} {operation!r} is {status}: {item.reason or item.interpretation}" | propagate: the capability row's code (rows need a code field) | - | - |  |  |
| `assessment.py:2702` | CapabilityError | "a longitudinal truncation curve requires an explicit bounds grid" | invalid_declaration | - | - |  |  |
| `assessment.py:2706` | CapabilityError | "a longitudinal fit has one cumulative treatment-and-censoring bound; mechanism=True is a point-treatment option" | invalid_declaration | - | - |  |  |
| `assessment.py:3652` | CapabilityError | "the validation battery owns {owned} and runs each one argument-free, so assess() cannot apply arguments" | api_redirection | - | yes (result.diagnostics.<name>(...), run_all(arguments=...)) |  |  |
| `assessment.py:3961` | _EValueRefusal | re-raise of a cached `(status, str)` selection | propagate: the cached refusal's code (cache must store it; 3956 stores only status and text) | - | - |  |  |
| `assessment.py:4099` | inference_refusal (row reason) | `inference_refusal(_TIPPING_INTERVAL_OPERATION, status)` | inference_gap | - | yes (tipping_gamma(use_ci=False)) |  |  |
| `assessment.py:4428 (text from assessment.py:1480 `_tipping_natural_course_reason`)` | CapabilityError | "tipping_gamma answers for one estimand ... needs a natural-course sensitivity parameter that is not implemented" | implementation_gap | NONE | yes (an explicit arm estimand; a different question) |  |  |

### data/known_mechanism.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `data/known_mechanism.py:281` | CapabilityError | `CONTINUOUS_REFUSAL` "treatment_probabilities= gives arm probabilities ... A known density is not supported" | implementation_gap | NONE | yes (fit without treatment_probabilities=) |  |  |
| `data/known_mechanism.py:543` | CapabilityError | `CONTINUOUS_REFUSAL` | implementation_gap | NONE | yes |  |  |
| `data/known_mechanism.py:553` | CapabilityError | `CONTINUOUS_REFUSAL` | implementation_gap | NONE | yes |  |  |
| `data/known_mechanism.py:94 (`KNOWN_TREATMENT_DELTA_REFUSAL`, raised at estimators/composite.py:492, 573)` | CapabilityError | "treatment_probabilities= and treatment_delta= are not combined" | invalid_declaration | - | yes (fit without treatment_probabilities=) |  | rev 2.1: was different_estimand. The question (the ATE) is unchanged; the declared mechanism does not identify P(A = a ∣ treatment recorded, W) (review Major 1a) |
| `data/known_mechanism.py:101 (`KNOWN_EVALUATION_REFUSAL`, raised at estimators/drtmle.py:1156)` | CapabilityError | "evaluation= evaluates every nuisance on an independent draw, and that draw declares no known treatment mechanism" | invalid_declaration | - | - |  |  |
| `data/known_mechanism.py:109 (`moved_known_values_refusal`, raised at estimators/tmle.py:1593)` | CapabilityError | "treatment_probabilities has {count} values outside the truncation bounds" | invalid_declaration | - | - |  |  |
| `data/known_mechanism.py (`KNOWN_CTMLE_REFUSAL`, raised at estimators/tmle.py:1548)` | CapabilityError | "CTMLE selects the treatment mechanism, and the data declares it known" | different_estimand | - | yes (TMLE or DRTMLE) |  |  |
| `data/known_mechanism.py (`KNOWN_POLICY_CLASSIFIER_REFUSAL`, raised at estimators/tmle.py:1550)` | CapabilityError | "ratio='classifier' learns each policy's density ratio ... treatment_probabilities= declares the mechanism" | api_redirection | - | yes (ratio='density') |  |  |

### estimators/base.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `estimators/base.py:407` | CapabilityError via refuse_inference | "CVTargeting.std_error is not defined here. {status reason}" | inference_gap | - | yes (plugin_std_error as a diagnostic) |  |  |
| `estimators/base.py:931` | CapabilityError via refuse_after_repeats | "covariance() is not defined for median-combined repeats" | inference_gap | X46 (longitudinal only); point-treatment NONE | yes (fit one split; result.repeats) |  |  |
| `estimators/base.py:996` | CapabilityError via refuse_after_repeats | "contrast() is not defined for median-combined repeats" | api_redirection | - | yes (request the contrast as an estimand before fitting) |  |  |
| `estimators/base.py:1085` | CapabilityError via refuse_after_repeats | "ratio() is not defined for median-combined repeats" | api_redirection | - | yes (request rr/or as an estimand before fitting) |  |  |

### estimators/composite.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `estimators/composite.py:437 (`_message` builder)` | CapabilityError | "{A} is missing on {n} row(s). A missing treatment is supported for arm means ..." | per caller (rows below) | - | - |  |  |
| `estimators/composite.py:481` | CapabilityError via _message | "The C-TMLE selector strategies have no collaborative score for the composite indicator (roadmap F5) ... (roadmap F19)" | implementation_gap | F5, F19 | yes (TMLE, DRTMLE, CTMLE oat per_arm) |  |  |
| `estimators/composite.py:490` | CapabilityError via _message | "This fit is not one of those compositions." | implementation_gap | NONE | yes (TMLE or DRTMLE arm means) |  |  |
| `estimators/composite.py:492` | CapabilityError | `KNOWN_TREATMENT_DELTA_REFUSAL` | invalid_declaration | - | yes (fit without treatment_probabilities=) |  | rev 2.1: was different_estimand. The question (the ATE) is unchanged; the declared mechanism does not identify P(A = a ∣ treatment recorded, W) (review Major 1a) |
| `estimators/composite.py:494` | CapabilityError via _message | "randomized=True selects the Díaz and van der Laan (2017) construction, which observes the treatment on every row" | invalid_declaration | - | - |  |  |
| `estimators/composite.py:502` | CapabilityError via _message | "The composite construction uses the in-sample (Donsker) theorem ... (roadmap F21)" | implementation_gap | F21 | yes (cross_fit=False) |  |  |
| `estimators/composite.py:509` | CapabilityError via _message | "No derivation of the composite indicator for a controlled direct effect is written here" | implementation_gap | NONE | yes (drop rows missing completely at random; arm means) |  |  |
| `estimators/composite.py:518` | CapabilityError via _message | "When the missingness of A may depend on A, P(A = a ∣ W) is not identified ... {keyword}= reads P(A ∣ W)" | invalid_declaration (not identified on this design) | - | - |  |  |
| `estimators/composite.py:520` | CapabilityError via _message | `_LEARNED_RULE_REASON` "no composite derivation for a rule learned from the fit ... (roadmap F27)" | implementation_gap | F27 | yes (drop MCAR rows) |  |  |
| `estimators/composite.py:528` | CapabilityError via _message | "{identification} att/atc/ey_obs/par/paf read the treatment law of every row" | invalid_declaration (not identified) | - | - |  |  |
| `estimators/composite.py:541` | CapabilityError via _message | `COMPOSITE_NESTED_REFUSAL` "The nested construction and the evaluation companion carry one fold-free treatment mechanism" | implementation_gap | F5 | yes (pooled reductions, no evaluation=) |  |  |
| `estimators/composite.py:573` | CapabilityError | `KNOWN_TREATMENT_DELTA_REFUSAL` (study design) | invalid_declaration | - | yes (fit without treatment_probabilities=) |  | study-design raise of the same constant; rev 2.1: was different_estimand. The question (the ATE) is unchanged; the declared mechanism does not identify P(A = a ∣ treatment recorded, W) (review Major 1a) |
| `estimators/composite.py:576` | CapabilityError via _message | composite CDE (study design) | implementation_gap | NONE | yes |  |  |
| `estimators/composite.py:584` | CapabilityError via _message | `_LEARNED_RULE_REASON` (study design) | implementation_gap | F27 | yes |  |  |
| `estimators/composite.py:586` | CapabilityError via _message | "{identification} A {axis} target reads P(A ∣ W)" (study design) | invalid_declaration | - | - |  |  |
| `estimators/composite.py:588` | CapabilityError via _message | "{identification} {target} reads the treatment law of every row" (study design) | invalid_declaration | - | - |  |  |

### estimators/ctmle.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `estimators/ctmle.py:1020` | CapabilityError | `learned_rule_configuration_refusal(self)` | propagate from interventions/learned.py:331 (implementation_gap F27) | F27 | yes |  |  |
| `estimators/ctmle.py:1022` | CapabilityError | "CTMLE does not support cv_evaluation=True: canonical CV-TMLE selection requires a separate fold-specific collaborative derivation" | implementation_gap | NONE (F19 records the divergence; no item owns it) | yes (cv_evaluation=False; text does not say so) | name cv_evaluation=False |  |
| `estimators/ctmle.py:1084` | CapabilityError | "CTMLE implements the published pooled collaborative estimator only; targeting_scheme='fold' ..." | implementation_gap | NONE | yes (targeting_scheme='pooled') |  |  |
| `estimators/ctmle.py:1822` | CapabilityError | "CTMLE and incremental= are not combined ... selecting between estimands" | different_estimand | - | yes (plain TMLE) |  |  |
| `estimators/ctmle.py:1840` | CapabilityError | "C-TMLE has no clustered result ... F22 tracks this stop" | implementation_gap | F22 | yes (TMLE, or drop id=) |  |  |
| `estimators/ctmle.py:1856` | CapabilityError | `_DISCRETE_TREATMENT_REFUSAL` "CTMLE strategies require a discrete treatment" | implementation_gap | NONE | no | TMLE(policies=...) on the continuous dose |  |
| `estimators/ctmle.py:1861` | CapabilityError | `_DISCRETE_TREATMENT_REFUSAL` | implementation_gap | NONE | no | TMLE(policies=...) on the continuous dose |  |
| `estimators/ctmle.py:1863` | CapabilityError | "CTMLE does not compose either collaborative strategy with an intermediate outcome" | implementation_gap | F5 | yes (TMLE) |  |  |
| `estimators/ctmle.py:1871` | CapabilityError | "CTMLE does not support estimand(s) {conditional}: the ATT and ATC clever covariates condition on a random event" | implementation_gap | F5 | yes (plain TMLE) |  |  |
| `estimators/ctmle.py:1887` | CapabilityError | "ctmle_estimand={...} has no selector criterion ... ey_obs, par and paf ... require a separate collaborative derivation" | implementation_gap | F5 | yes (choose a supported ctmle_estimand; TMLE) |  |  |
| `estimators/ctmle.py:2882` | CapabilityError | `_LOGISTIC_PLUGIN_SCOPE + reason` "the logistic-estimation term of R ctmle's calc_varIC is defined for ..." | different_estimand (scope-and-refusals "A different question") | - | yes (estimate.plugin_interval) |  |  |

### estimators/drtmle.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `estimators/drtmle.py:603` | CapabilityError | `ONE_STEP_NESTED_REFUSAL` "targeting='one_step' and reduced_crossfit='nested' are not combined ... a cost decision" | api_redirection | - | yes (targeting='iterative') |  |  |
| `estimators/drtmle.py:719` | CapabilityError | "evaluation= and repeats= are not combined. Each draw of the split targets its own alternation" | invalid_declaration | - | - |  |  |
| `estimators/drtmle.py:727` | CapabilityError | "evaluation= and targeting='one_step' are not combined, on cost rather than on derivation" | api_redirection | - | yes (targeting='iterative') |  |  |
| `estimators/drtmle.py:734` | CapabilityError | "evaluation= and target_weights=True are not combined" | invalid_declaration | - | - |  |  |
| `estimators/drtmle.py:742` | CapabilityError | "DRTMLE supports the canonical cvFolds mapping only ... targeting_scheme='fold' ... cv_evaluation=True" | implementation_gap | NONE | yes (targeting_scheme='pooled', cv_evaluation=False) |  |  |
| `estimators/drtmle.py:753` | CapabilityError | "DRTMLE and {keyword}= are not combined. The reduced-dimension regressions are derived for ... static treatment" | implementation_gap | F5 | yes (plain TMLE) |  |  |
| `estimators/drtmle.py:1122` | CapabilityError | "DRTMLE and CTMLE are not combined, and the reason is a derivation rather than plumbing" | implementation_gap | F5 (by title only) | no (text names none) | fit DRTMLE or CTMLE alone |  |
| `estimators/drtmle.py:1135` | CapabilityError | "DRTMLE and intermediate= are not combined" | implementation_gap | F5 | yes (plain TMLE) |  |  |
| `estimators/drtmle.py:1144` | CapabilityError | "reduction='bivariate' is the complete-outcome construction ... use reduction='univariate'" | api_redirection | - | yes (reduction='univariate') |  |  |
| `estimators/drtmle.py:1156` | CapabilityError | `KNOWN_EVALUATION_REFUSAL` | invalid_declaration | - | - |  |  |
| `estimators/drtmle.py:1158` | CapabilityError | "missing-outcome DRTMLE requires guard=('Q', 'g') ... no partial-guard theorem is claimed" | implementation_gap | NONE | yes (guard=('Q','g')) |  |  |
| `estimators/drtmle.py:1169` | CapabilityError | "the published missing-outcome DR-TMLE theorem uses Donsker conditions and does not establish its cross-validated extension" | implementation_gap | F21 | yes (cross_fit=False) |  |  |
| `estimators/drtmle.py:1176` | CapabilityError | "missing-outcome DRTMLE is not certified for a weight-tilted target law" | implementation_gap | NONE | yes (drop weights=, or plain TMLE) |  |  |
| `estimators/drtmle.py:1181` | CapabilityError | "missing-outcome DRTMLE supports the published pooled construction only; evaluation= and nested reduced cross-fitting are not certified" | implementation_gap | F5 | no (text names none) | drop evaluation= and reduced_crossfit='nested' |  |
| `estimators/drtmle.py:1190` | CapabilityError | "the composite-indicator DR-TMLE ... does not take these settings. {COMPOSITE_NESTED_REFUSAL}" | implementation_gap | F5 | yes |  |  |
| `estimators/drtmle.py:1202` | CapabilityError | "DRTMLE does not support estimand(s) {outside}: ... ATT and ATC" | implementation_gap | F5 | yes (plain TMLE) |  |  |

### estimators/reduced.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `estimators/reduced.py:159 (refuse_unsupported("continuous"), called at reduced.py:560, drtmle.py:1116, 1133)` | CapabilityError | "the reduced-dimension regressions read a per-arm mechanism g(a ∣ W), and a continuous dose has no arms" | implementation_gap | NONE | no | TMLE on the continuous dose |  |

### estimators/targeting.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `estimators/targeting.py:441` | CapabilityError | `ONE_STEP_NESTED_REFUSAL` | api_redirection | - | yes (targeting='iterative') |  |  |

### estimators/tmle.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `estimators/tmle.py:486` | CapabilityError | "policies= holds RiskRatioTilt beside other policies ... one fit reports one parameter axis" | implementation_gap | F17 | yes (fit the tilts and the other policies separately) |  |  |
| `estimators/tmle.py:922` | CapabilityError | `learned_rule_configuration_refusal(self)` | propagate (interventions/learned.py:331/375) | F27, X11 (c), F17 | yes |  |  |
| `estimators/tmle.py:947` | CapabilityError | "targeting_scheme='fold' is not implemented for incremental interventions" | implementation_gap | NONE | yes (targeting_scheme='pooled') |  |  |
| `estimators/tmle.py:975` | CapabilityError | "interventions= and policies= ... each declare what this fit's counterfactuals are ... F17 tracks this stop" | implementation_gap | F17 | yes (fit them separately) |  |  |
| `estimators/tmle.py:1005` | CapabilityError | "msm= and {other} cannot be combined ... F17 tracks this stop" | implementation_gap | F17 | yes (separate fits; LTMLE(msm=) for policies) |  |  |
| `estimators/tmle.py:1056` | CapabilityError | `learned_rule_scheme_refusal(self)` | propagate (interventions/learned.py:449-474) | X11, F27 | yes |  |  |
| `estimators/tmle.py:1454` | CapabilityError | "baseline strata are not combined with targeting_scheme='fold'" | implementation_gap | NONE | yes (pooled targeting) |  |  |
| `estimators/tmle.py:1460` | CapabilityError | "baseline strata are not implemented with cv_evaluation=True ... X28 tracks it" | implementation_gap | X28 | yes (cv_evaluation=False) |  |  |
| `estimators/tmle.py:1472` | CapabilityError via refuse_after_repeats | "simultaneous=True is not defined for median-combined repeats" | inference_gap | NONE | yes (simultaneous=False, or one split) |  |  |
| `estimators/tmle.py:1496` | CapabilityError | "{targets} do not yet support intermediate=: combining the natural course with a controlled mediator intervention needs a separately identified ... parameter" | implementation_gap | NONE (F6 is incremental-intermediate only) | no | fit the natural-course target without intermediate= |  |
| `estimators/tmle.py:1506` | CapabilityError | "cv_evaluation=True does not yet support {rr/or/msm}" | implementation_gap | NONE | yes (cv_evaluation=False) |  |  |
| `estimators/tmle.py:1548` | CapabilityError | `KNOWN_CTMLE_REFUSAL` | different_estimand | - | yes (TMLE or DRTMLE) |  |  |
| `estimators/tmle.py:1550` | CapabilityError | `KNOWN_POLICY_CLASSIFIER_REFUSAL` | api_redirection | - | yes (ratio='density') |  |  |
| `estimators/tmle.py:1593` | CapabilityError | `moved_known_values_refusal(...)` | invalid_declaration | - | - |  |  |
| `estimators/tmle.py:1730` | CapabilityError via refuse_after_repeats | "simultaneous=True is not defined for median-combined repeats" | inference_gap | NONE | yes |  |  |
| `estimators/tmle.py:1892` | CapabilityError | `_fold_policy_refusal()` = cross-fit policy reason + "This fit was configured under a fold policy this version refuses" | propagate: implementation_gap for the stratified-fold reason (crossfit.py:191), invalid_declaration for the others | NONE (stratified) | yes (stratify_folds='none') |  |  |
| `estimators/tmle.py:1959` | CapabilityError | `_CROSS_FITTED_MISSING_CONTRACTS` + "no audited result covers {policy/regime/MSM/CDE} targets under cross-fitting with missing outcomes (F21)" | implementation_gap | F21 | yes (cross_fit=False) |  |  |
| `estimators/tmle.py:2019` | CapabilityError | `_outcome_scale_refusal`: "a cross-fitted fit of a continuous outcome ... needs a declared q_bounds" | invalid_declaration | - | - |  |  |
| `estimators/tmle.py:2049 (`refuse` closure, arm-indexed stacked contract)` | CapabilityError | `_ARM_INDEXED_CONTRACT + reason` | per call below | - | - |  |  |
| `estimators/tmle.py:2052` | CapabilityError via refuse | "the selector strategies and the shared outcome-adaptive design ... have no audited selection and inference result" | implementation_gap | F5, F21 | yes (TMLE; CTMLE oat per_arm) |  |  |
| `estimators/tmle.py:2060` | CapabilityError via refuse | "no audited result covers the linear fluctuation" | implementation_gap | F21 (title only) | yes (fluctuation='logistic') |  |  |
| `estimators/tmle.py:2065` | CapabilityError via refuse | "no audited result covers the one-step update" | implementation_gap | F21 (title only) | yes |  |  |
| `estimators/tmle.py:2070` | CapabilityError via refuse | "no audited result covers the weighted fluctuation" | implementation_gap | F21 (title only) | yes |  |  |
| `estimators/tmle.py:2075` | CapabilityError via refuse | "the fold-evaluated construction has no review of its fold plug-in and variance law" | implementation_gap | F21 (follow-up table) | yes |  |  |
| `estimators/tmle.py:2089` | CapabilityError via refuse | "no audited result covers ['att','atc'] ... Request estimands from {admitted}" | implementation_gap | F21 (title only) | yes |  |  |
| `estimators/tmle.py:2095` | CapabilityError via refuse | "a continuous outcome with q_bounds=None takes its scale ..." | invalid_declaration | - | - |  |  |
| `estimators/tmle.py:2101` | CapabilityError via refuse | "no audit covers the balance and weighting of a supplied split plan" | implementation_gap | F21 (follow-up table) | yes (split_plan=None) |  |  |
| `estimators/tmle.py:2106` | CapabilityError via refuse | "no direct interval result covers the repeated-split report after CV-TMLE targeting (F21)" | inference_gap | F21 | yes (repeats=1) |  |  |
| `estimators/tmle.py:2111` | CapabilityError via refuse | "no direct interval result covers fold-specific targeting (F21)" | implementation_gap | F21 | yes |  |  |
| `estimators/tmle.py:2116` | CapabilityError via refuse | "the contract covers unweighted iid rows. Drop weights=" | implementation_gap | F21 (title only) | yes (cross_fit=False) | name the in-sample fit |  |
| `estimators/tmle.py:2121` | CapabilityError via refuse | "the contract covers unweighted iid rows. Drop id=" | implementation_gap | F21 (title only) | yes (cross_fit=False) | name the in-sample fit |  |
| `estimators/tmle.py:2126` | CapabilityError via refuse | "no audited result covers baseline strata" | implementation_gap | F21 (follow-up table) | yes |  |  |
| `estimators/tmle.py:2131` | CapabilityError via refuse | "no audited result covers bootstrap inference" | inference_gap | F2 | yes (n_bootstrap=0, influence-curve interval) |  |  |
| `estimators/tmle.py:2188 (`refuse` closure, natural-course contract)` | CapabilityError | "NaturalCourseMean, PAR and PAF with missing outcomes currently support ordinary TMLE ... {reason}" | per call below | - | - |  |  |
| `estimators/tmle.py:2202` | CapabilityError via refuse | "use ordinary TMLE ... C-TMLE selector strategies, shared design and DR-TMLE need separate targeting and inference results" | implementation_gap | F5 | yes (TMLE) |  |  |
| `estimators/tmle.py:2204` | CapabilityError via refuse | "set repeats=1" | inference_gap | F21 | yes |  |  |
| `estimators/tmle.py:2206` | CapabilityError via refuse | "the cross-fitted estimator requires targeting_scheme='pooled'" | implementation_gap | F21 | yes |  |  |
| `estimators/tmle.py:2208` | CapabilityError via refuse | "the cross-fitted estimator requires cv_evaluation=False" | implementation_gap | F21 (follow-up table) | yes |  |  |
| `estimators/tmle.py:2210` | CapabilityError via refuse | "the cross-fitted estimator requires package-generated folds" | implementation_gap | F21 (follow-up table) | yes |  |  |
| `estimators/tmle.py:2214` | CapabilityError via refuse | "set fluctuation='logistic'" | implementation_gap | F21 (title only) | yes |  |  |
| `estimators/tmle.py:2216` | CapabilityError via refuse | "set targeting='iterative'" | implementation_gap | F21 (title only) | yes |  |  |
| `estimators/tmle.py:2218` | CapabilityError via refuse | "set target_weights=False" | implementation_gap | F21 (title only) | yes |  |  |
| `estimators/tmle.py:2220` | CapabilityError via refuse | "set n_bootstrap=0; no audited bootstrap result covers this fit (F2)" | inference_gap | F2 | yes |  |  |
| `estimators/tmle.py:2225` | CapabilityError via refuse | "the stacked contract covers unweighted iid rows. Drop weights=, or fit in sample" | implementation_gap | F21 (title only) | yes |  |  |
| `estimators/tmle.py:2230` | CapabilityError via refuse | "the stacked contract covers unweighted iid rows. Drop id=, or fit in sample" | implementation_gap | F21 (title only) | yes |  |  |
| `estimators/tmle.py:2235` | CapabilityError via refuse | "intermediate= is not implemented" | implementation_gap | NONE | no | fit the natural-course target without intermediate= |  |
| `estimators/tmle.py:2238` | CapabilityError via refuse | "the cross-fitted estimator requires a binary outcome" | implementation_gap | F21 (follow-up "bounded-continuous stacked natural-course mean") | yes (in sample with q_bounds) | name cross_fit=False |  |
| `estimators/tmle.py:2240` | CapabilityError via refuse | "continuous outcomes require fixed, analyst-declared q_bounds" | invalid_declaration | - | - |  |  |
| `estimators/tmle.py:2823` | CapabilityError | "incremental= and intermediate= are not combined ... F6 tracks it" | implementation_gap | F6 | no | fit incremental= without intermediate=, or interventions= with intermediate= |  |
| `estimators/tmle.py:3031` | CapabilityError | "{setting} needs at least 2 clusters in every validation fold" | invalid_declaration | - | - |  |  |
| `estimators/tmle.py:3476` | CapabilityError | "retarget cannot report {off_axis} from this fit's nuisances. {_off_axis_reason}" | api_redirection | - | yes (the fit that reports the axis) |  |  |

### interventions/base.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `interventions/base.py:557` | CapabilityError | "{holder} accepts {...}, and item {n}, {item}, is a learned rule ... LearnedRuleValue holds it" | api_redirection | - | yes (LearnedRuleValue; TMLE(learned_rule=)) |  |  |
| `interventions/base.py:569` | CapabilityError | "{holder} accepts {...}, and item {n}, {item}, is a bare value. Write it as an object" | api_redirection | - | yes (the object, e.g. Shift(...)) |  |  |
| `interventions/base.py:575` | CapabilityError | "{holder} accepts {...}, and item {n}, {item}, is {other kind} ... docs/roadmap.md F17 tracks a joint request" | api_redirection | - | yes (the item's own estimand in a CausalStudy, or its keyword on the estimator; the text names both) |  | rev 2.1: one code. The text keeps its F17 sentence for a joint request; that sentence is context, not the code |
| `interventions/base.py:refuse_regime_densities (raises through _declarations.py:119/121)` | CapabilityError | `_DENSITY_DECLARATION` / `_RULE_DECLARATION` / `_INTERVENTION_DECLARATION` texts | see instance rows | - | - |  |  |

### interventions/learned.py (str builders; raised at interventions/learned.py:530, estimators/tmle.py:922, 1056, estimators/ctmle.py:1020)

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `interventions/learned.py:331` | CapabilityError (text) | "{CTMLE/DRTMLE} does not estimate the learned-rule value ... (F27)" | implementation_gap | F27 | yes (ordinary TMLE learned_rule=) |  |  |
| `interventions/learned.py:375 (reasons from 359)` | CapabilityError (text) | "learned_rule= estimates one data-adaptive value ... A contrast with a known regime or an arm ... X11 (c)" | implementation_gap | X11 (c) | yes (fit the learned-rule value alone) |  |  |
| `interventions/learned.py:375 (reasons from 364)` | CapabilityError (text) | "Another parameter axis (...) needs a fit of its own ... (F17)" | implementation_gap | F17 | yes (separate fits) |  |  |
| `interventions/learned.py:389` | CapabilityError (text) | "a learned rule over a continuous treatment is refused ... (F27)" | implementation_gap | F27 | no | TMLE(policies=[ModifiedPolicy(..., policy_kind='known')]) for a fixed policy |  |
| `interventions/learned.py:395` | CapabilityError (text) | "a learned rule over a treatment with {K} arms is refused ... X11 (d)" | implementation_gap | X11 (d) | no | TMLE(interventions=[Rule(..., rule_kind='known')]) for a fixed rule |  |
| `interventions/learned.py:401` | CapabilityError (text) | "a learned rule with missing outcomes (delta=) is refused ... (F21)" | implementation_gap | F21 | no | a fixed Rule with delta= in sample |  |
| `interventions/learned.py:408` | CapabilityError (text) | "a learned rule with intermediate= is refused ... (F27)" | implementation_gap | F27 | no | a fixed Rule with intermediate= |  |
| `interventions/learned.py:413` | CapabilityError (text) | "a learned rule with observation weights (weights=) is refused ... (F27)" | implementation_gap | F27 | no | a fixed Rule with weights= |  |
| `interventions/learned.py:418` | CapabilityError (text) | "a learned rule with clusters (id=) is refused ... (F27)" | implementation_gap | F27 | no | a fixed Rule with id= |  |
| `interventions/learned.py:423` | CapabilityError (text) | "a learned rule with baseline strata (strata=) is refused ... (F27)" | implementation_gap | F27 | no | a fixed Rule with strata= |  |
| `interventions/learned.py:449` | CapabilityError (text) | "the learned-rule value needs cross-fitting with at least two outer folds ... a different target (X11 (a))" | implementation_gap | X11 (a) | yes (LEARNED_RULE_CONFIGURATION) |  |  |
| `interventions/learned.py:456` | CapabilityError (text) | "the learned-rule value needs the fold-evaluated CV-TMLE (cv_evaluation=True) ... (X11 (e))" | implementation_gap | X11 (e) | yes |  |  |
| `interventions/learned.py:463` | CapabilityError (text) | "the learned-rule value needs one pooled fluctuation ... is published for this target and is not implemented (X11 (h))" | implementation_gap | X11 (h) | yes |  |  |
| `interventions/learned.py:469` | CapabilityError (text) | "the learned-rule value needs one split (repeats=1). Each split defines a different target ... (F27)" | implementation_gap | F27 | yes |  |  |
| `interventions/learned.py:474` | CapabilityError (text) | "the learned-rule value refuses the full-refit bootstrap (n_bootstrap=0) ... (F27)" | inference_gap | F27 | yes (influence-curve interval of the fold-evaluated fit) |  |  |
| `interventions/learned.py:530` | CapabilityError | `reason` from the three builders above | propagate | - | - |  |  |

### interventions/policy.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `interventions/policy.py:533` | CapabilityError | "policy {name} draws a continuous randomizer ... discretize it" | implementation_gap | NONE | yes (a finite Randomizer) |  |  |
| `interventions/policy.py:647` | CapabilityError | "policy {name}: {_POLICY_DECLARATION.undeclared}" | invalid_declaration | - | - |  |  |
| `interventions/policy.py:649` | CapabilityError | "policy {name} is declared as estimated from the sample. {_POLICY_DECLARATION.estimated}" | inference_gap | NONE | yes (IPSI(regimens=[Incremental]) for an odds tilt) |  |  |
| `interventions/policy.py:1143` | CapabilityError | "policy {name} at {where} is a risk-ratio tilt, which sets a binary treatment. It has no density ratio on a continuous dose" | invalid_declaration | - | - |  |  |
| `interventions/policy.py:1150` | CapabilityError | "policy {name} at {where} declares apply= on a continuous treatment ... Declare pieces=" | api_redirection | - | yes (pieces=(Piece(...), ...)) |  |  |
| `interventions/policy.py:1208` | CapabilityError | "policy {name} maps the interval [...) to the single dose ... not pathwise differentiable ... so no root-n interval exists" | inference_gap | NONE | yes (categorical node; piecewise shift) |  |  |
| `interventions/policy.py:1280` | CapabilityError | "policy {name} sends {share} of rows to the single dose {value} ... not pathwise differentiable" | inference_gap | NONE | no | a piecewise shift, or a categorical node |  |
| `interventions/policy.py:1961` | CapabilityError | "a modified treatment policy on a categorical treatment reads the level each unit received, and this fit declares a missing treatment ... not derived" | implementation_gap | NONE | no | drop the rows with a missing treatment (MCAR) and fit TMLE(policies=) |  |

### interventions/incremental.py (non-default DataError)

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `interventions/incremental.py:116 (`multi_arm_tilt_message`, also longitudinal/regimen.py:1067)` | DataError | "an incremental propensity-score intervention tilts the *odds* of treatment, which names two arms; {A} has {K} ..." | implementation_gap | X43 | no | TMLE(interventions=[Stochastic(..., density_kind='known')]) |  |

### learners/crossfit.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `learners/crossfit.py:191 (`fold_strata_refusal`, raised as CapabilityError at estimators/tmle.py:1892, as MethodConfigurationError at methods.py:256/646, as ValueError at estimators/tmle.py:1059)` | text | "stratify_folds={...} requests stratification of {where} on {reads} ... No shipped result covers that split" | implementation_gap | NONE | yes (stratify_folds='none') |  |  |
| `learners/crossfit.py:293-322 (other `_cross_fit_policy_refusal` reasons: repeats<1, split_plan type, plan/bootstrap, repeats without cross-fit, one fold)` | MethodConfigurationError / ValueError / CapabilityError (tmle.py:1892) | "n_bootstrap cannot be combined with split_plan", "repeats takes the median over independent cross-fitting splits ...", "... leaves one fold" | invalid_declaration | - | - |  |  |
| `learners/crossfit.py:1486` | CapabilityError | "blocked temporal folds are not implemented" | implementation_gap | F7 | no | grouped folds through id= |  |
| `learners/crossfit.py:1497` | CapabilityError | "rolling-origin folds are not implemented, and not for want of a time index" | implementation_gap | F7 | no | grouped folds through id= |  |
| `learners/crossfit.py:1507 (plain ValueError)` | ValueError | "repeated cross-fitting is implemented, and it is not a scheme ... Pass repeats=" | api_redirection | - | yes (repeats=) |  |  |
| `learners/crossfit.py:1514 (plain ValueError)` | ValueError | "splitting a cluster across folds is refused" | invalid_declaration | - | - |  |  |

### longitudinal/data.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `longitudinal/data.py:394` | CapabilityError | "node {...} is a vector with continuous components ... (docs/roadmap.md, X31)" | implementation_gap | X31 | yes (own node, or categories) |  |  |

### longitudinal/estimator.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `longitudinal/estimator.py:254` | CapabilityError | "{name} is {value}, at or below 0 ... the log scale needs a positive level. Report the difference scale" | invalid_declaration | - | - |  |  |
| `longitudinal/estimator.py:260` | CapabilityError | "{name} is {value}, outside (0, 1) ... Report the difference scale" | invalid_declaration | - | - |  |  |
| `longitudinal/estimator.py:481` | CapabilityError | "a fit with one end-of-study outcome estimates a mean and not a cumulative risk, so it has no complement" | different_estimand | - | yes (one outcome column per time point) |  |  |
| `longitudinal/estimator.py:534 (`_refuse_replay`, called at 4702, 4930, 4976)` | CapabilityError | `_REPLAY_REFUSAL` + codes "longitudinal truncation replay is unavailable: {codes}" | invalid_declaration for every code (see the replay-code table) | - | - |  |  |
| `longitudinal/estimator.py:3131` | CapabilityError | `LTMLE_TILT_REFUSAL` "an odds tilt reads the estimated treatment mechanism ... Fit IPSI(regimens=[Incremental(2.0), ...])" | api_redirection | - | yes (IPSI) |  |  |
| `longitudinal/estimator.py:4292` | CapabilityError | `SDR_TILT_REFUSAL` "the SDR estimator needs a policy that does not depend on the observed-data law ... Fit IPSI" | api_redirection | - | yes (IPSI) |  |  |
| `longitudinal/estimator.py:4541` | CapabilityError | "IPSI fits one treatment decision per node, and this design holds one baseline decision ... fit TMLE(incremental=[...])" | api_redirection | - | yes |  |  |
| `longitudinal/estimator.py:4550 (`tilt_mix_message`, longitudinal/regimen.py:1352)` | CapabilityError | "regimen {label} sets node {node} by {kind}. IPSI estimates no density ratio for a modified treatment policy or a risk-ratio tilt" | implementation_gap | NONE | yes (that plan without a tilt by LTMLE or SDR) |  |  |
| `longitudinal/estimator.py:4949` | CapabilityError | "a longitudinal truncation curve cannot resolve the requested cumulative bound grid" | invalid_declaration | - | - |  |  |
| `longitudinal/estimator.py:4955` | CapabilityError | "a longitudinal truncation curve needs at least one cumulative bound pair" | invalid_declaration | - | - |  |  |
| `longitudinal/estimator.py:4966` | CapabilityError | "a longitudinal truncation curve cannot report the requested estimands" | invalid_declaration | - | - |  |  |
| `longitudinal/estimator.py:3864` | LongitudinalError | "a cross-fitted longitudinal fit of a continuous outcome ... needs a declared q_bounds" | invalid_declaration (default) | - | - |  |  |
| `longitudinal/estimator.py:508 (plain TypeError)` | TypeError | "{where} got an unexpected keyword argument {name}" | not a refusal (keep TypeError) | - | - |  |  |
| `longitudinal/estimator.py:512 `_REFUSED["weights"]` (plain TypeError)` | TypeError | "weights= is not supported by a longitudinal fit: observation weights are a column of the data" | api_redirection | - | yes (fit(frame, weights='w')) |  |  |
| `longitudinal/estimator.py:512 `_REFUSED["intermediate"]`` | TypeError | "a controlled direct effect fixes a mediator at one time point; over a sequence ... a different parameter" | different_estimand | - | no | TMLE(..., intermediate=) on one decision |  |
| `longitudinal/estimator.py:512 `_REFUSED["msm"]`` | TypeError | "a working model is a setting on the estimator ... LTMLE(regimens, msm=MSM(...))" | api_redirection | - | yes |  |  |
| `longitudinal/estimator.py:512 `_REFUSED["interventions"]`` | TypeError | "a regime is a density over the arms at one node ... Declare it in regimens=" | api_redirection | - | yes (DynamicRegimen) |  |  |
| `longitudinal/estimator.py:512 `_REFUSED["policies"]`` | TypeError | "a modified treatment policy is a node of a regimen ..." | api_redirection | - | yes |  |  |
| `longitudinal/estimator.py:512 `_REFUSED["incremental"]`` | TypeError | `LTMLE_TILT_REFUSAL` | api_redirection | - | yes (IPSI) |  |  |
| `longitudinal/estimator.py:512 `_REFUSED["delta"]`` | TypeError | "an outcome missing for a reason other than censoring ... encode it as a final censoring column" | api_redirection | - | yes (final censoring column) |  |  |
| `longitudinal/estimator.py:512 `_REFUSED["event"]`` | TypeError | "a survival outcome is declared by the outcome columns themselves" | api_redirection | - | yes |  |  |
| `longitudinal/estimator.py:512 `_REFUSED["competing"]`` | TypeError | "competing risks are declared by the outcome columns themselves" | api_redirection | - | yes |  |  |
| `longitudinal/estimator.py:512 `_REFUSED["eliminate"]`` | TypeError | "eliminating the competing events is a different estimand, not a setting on this one" | different_estimand | - | yes (cause-specific incidence) |  |  |
| `longitudinal/estimator.py:512 `_REFUSED["cross_fit"]`` | TypeError | "pass n_folds=1 for in-sample nuisance fits" | api_redirection | - | yes (n_folds=1) |  |  |
| `longitudinal/estimator.py:1274 (plain ValueError, `_refuse_curve_functional`)` | ValueError | "{what} sums a survival curve, and this fit reports {one end-of-study mean / MSM coefficients}" | different_estimand | - | yes (declare an outcome sequence) |  |  |
| `longitudinal/estimator.py:4243 (plain TypeError)` | TypeError | `SDR_NO_FLUCTUATION` "the SDR estimator fits no fluctuation ... LTMLE takes {name}=" | api_redirection | - | yes (LTMLE) |  |  |
| `longitudinal/estimator.py:4462 (plain TypeError)` | TypeError | `IPSI_NO_FLUCTUATION` "IPSI fits no fluctuation" | invalid_declaration | - | - |  |  |

### longitudinal/msm.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `longitudinal/msm.py:678` | CapabilityError | "every follower of regimen(s) {pinned} holds one outcome value, 0 or 1, at time {t} ... Fit without msm=, or report horizons at which ..." | invalid_declaration | - | - |  |  |
| `longitudinal/msm.py:1175` | CapabilityError | "the working model's {link} projection of the IPSI estimates did not converge ... Use the identity link" | invalid_declaration | - | - |  |  |
| `longitudinal/msm.py:1180` | CapabilityError | "the working model's {link} projection of the SDR transforms did not converge ... Use the identity link, or fit LTMLE(msm=...)" | invalid_declaration | - | - |  |  |
| `longitudinal/msm.py:356 (`refuse_evaluated_msm_functions`, through _declarations.py:119/121)` | CapabilityError | `_EVALUATED_FUNCTIONS_DECLARATION` texts | inference_gap (see instance rows) | - | yes (refit with design_kind='known') |  |  |

### longitudinal/regimen.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `longitudinal/regimen.py:1067 (`refuse_multi_arm_tilt_node`)` | DataError | `multi_arm_tilt_message(node ...)` | implementation_gap | X43 | no | a Stochastic node with density_kind='known' |  |
| `longitudinal/regimen.py:1133` | CapabilityError | `tilt_continuous_message` "regimen {label} sets the continuous node {node} by an odds tilt ... a continuous dose has no such odds. Declare a modified treatment policy" | invalid_declaration | - | yes (a modified treatment policy by LTMLE or SDR) |  |  |
| `longitudinal/regimen.py:1137` | CapabilityError | "regimen {label} sets the continuous node {node} to a fixed dose or rule. A static dose on a continuous treatment is not pathwise differentiable" | inference_gap | NONE | yes (a modified treatment policy at that node) |  |  |
| `longitudinal/regimen.py:1186 `refuse_regimen_rules` (through _RULE_DECLARATION)` | CapabilityError | `_UNDECLARED_RULE` / `_ESTIMATED_RULE` | invalid_declaration / inference_gap (X11) | X11 | - |  |  |

### longitudinal/sequential.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `longitudinal/sequential.py:1109` | CapabilityError | "the declared mechanism's cumulative probability under regimen {label} leaves the truncation bounds g_bounds" | invalid_declaration | - | - |  |  |
| `longitudinal/sequential.py:747, 1522, 1562, 2172` | LongitudinalError | positivity / horizon refusals | invalid_declaration (default) | - | - |  |  |

### methods.py (non-default MethodConfigurationError)

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `methods.py:676` | MethodConfigurationError | "unsupported tmle option(s): {unknown}. Study-design roles belong on PointTreatment; advanced method options require a typed method object." | api_redirection | - | yes (PointTreatment / typed method object) |  |  |
| `methods.py:902` | MethodConfigurationError | "collaborative TMLE has no longitudinal derivation" | implementation_gap | NONE | no (text) | method='tmle' (LTMLE) or 'sdr' |  |
| `methods.py:1006` | MethodConfigurationError | "DR-TMLE has no longitudinal derivation" | implementation_gap | NONE | no (text) | method='sdr' (sequentially doubly robust) |  |
| `methods.py:1087` | MethodConfigurationError | `SDR_POINT_REFUSAL` "the SDR estimator is the sequential regression of a longitudinal fit; a point-treatment functional fits tmle, drtmle or collaborative_tmle" | api_redirection | - | yes |  |  |
| `methods.py:1097` | MethodConfigurationError | `SDR_NO_FLUCTUATION` | api_redirection | - | yes (LTMLE) |  |  |
| `methods.py:1172` | MethodConfigurationError | `IPSI_POINT_REFUSAL` "IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...])" | api_redirection | - | yes |  |  |
| `methods.py:1178` | MethodConfigurationError | `IPSI_NO_FLUCTUATION` | invalid_declaration (default) | - | - |  |  |

### msm.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `msm.py:297 (plain ValueError, `refuse_unsupported("link")`, reached from msm.py:255 `link_for`)` | ValueError | "link={detail!r} is not a link this package knows; the registered ones are ..." | invalid_declaration | - | - |  |  |
| `msm.py:309` | CapabilityError | `_ESTIMATED_WEIGHTS` (refuse_unsupported("estimated_weights"); no source caller) | inference_gap | NONE | yes (weights_kind='known') |  |  |
| `msm.py:311 (plain ValueError)` | ValueError | "unknown refusal {kind!r}" | not a refusal (internal guard; keep ValueError) | - | - |  |  |
| `msm.py:446` | CapabilityError | "{subject} on a continuous dose does not yet support missing outcomes / intermediate= ... X10 tracks it" | implementation_gap | X10 | no | discretize the dose and fit the arm MSM with delta= |  |
| `msm.py:531` | CapabilityError | "MSM weights= must be a callable that returns one weight per row ... refused as an estimated weight would be" | invalid_declaration | - | - |  |  |
| `msm.py:457 `refuse_msm_functions` (through _declarations.py:119/121)` | CapabilityError | `_DESIGN_DECLARATION` / `_WEIGHTS_DECLARATION` texts | see instance rows | - | - |  |  |

### sensitivity/_derived.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `sensitivity/_derived.py:25` | CapabilityError | `refusal` from `_risk_ratio_refusal` (guard; evalue selects this branch only when it is None) | propagate (rows below) | - | - |  |  |
| `sensitivity/_derived.py:47` | CapabilityError | "retargeting did not produce the matching risk ratio {alias}" | invalid_declaration | - | - |  | developer guard: text adds "This is a package defect; report it." Keeps CapabilityError because assessment.py:1970 catches it when run_all reaches evalue |
| `sensitivity/_derived.py:68` | text | "derived risk ratios are unavailable for longitudinal results" | implementation_gap | F16 | no | none in this package | F16: no sensitivity analysis is registered for a longitudinal result (evalue.py:362, omitted_variable.py:176, missingness.py:117, _simulated_confounding_request.py:121); shadowed by evalue.py:362 |
| `sensitivity/_derived.py:71` | text | "derived risk ratios require structured parameter keys retained by the fitted result" | invalid_declaration | - | - |  |  |
| `sensitivity/_derived.py:74` | text | "derived risk ratios require an ATE or odds-ratio source, not {estimand}" | invalid_declaration | - | - |  |  |
| `sensitivity/_derived.py:76` | text | "derived risk ratios require an arm contrast, not the {axis} axis" | implementation_gap | NONE | no | evalue(result, 'rr') on an arm-indexed fit that requests rr, TMLE(estimands=('ate', 'rr')) | shadowed by evalue.py:404, which refuses the same axis first |
| `sensitivity/_derived.py:78` | text | "derived risk ratios require an unconditioned marginal arm contrast" | implementation_gap | NONE | no | evalue(result, '<marginal alias>') on the same fit, or evalue on a fit of the stratum's rows as their own study | shadowed by evalue.py:414; the route is the one sensitivity/_parameters.py:130 names |
| `sensitivity/_derived.py:80` | text | "derived risk ratios are unavailable for a continuous treatment" | invalid_declaration | - | - |  |  |
| `sensitivity/_derived.py:82` | text | "derived risk ratios require a binomial outcome" | invalid_declaration | - | - |  |  |
| `sensitivity/_derived.py:85` | text | "derived risk ratios are unavailable for fitted method {method}; only ordinary TMLE has a same-seed equality witness" | implementation_gap | NONE | yes (fit rr as an estimand) |  |  |
| `sensitivity/_derived.py:90` | text | "derived risk ratios are unavailable for CV-evaluated fits" | implementation_gap | NONE | yes (fit rr as an estimand) |  |  |
| `sensitivity/_derived.py:92` | text | "derived risk ratios are unavailable for controlled direct effects because cached-nuisance retargeting does not pass the fitted intermediate intervention level" | implementation_gap | F25 | no | none in this package | F25: no confounding sensitivity analysis covers a controlled direct effect (evalue.py:377; omitted_variable.py:284, X9; _simulated_confounding_request.py:141, F15). The total effect without intermediate= is a different parameter; shadowed by evalue.py:377 |
| `sensitivity/_derived.py:101` | text | "derived risk ratios require the fitted estimator's retarget path" | invalid_declaration | - | - |  |  |
| `sensitivity/_derived.py:103` | text | "derived risk ratios require cached repeat nuisances" | invalid_declaration | - | - |  |  |

### sensitivity/evalue.py (_EValueRefusal is a CapabilityError subclass carrying an AssessmentStatus)

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `sensitivity/evalue.py:319` | _EValueRefusal (DEFERRED) | "an E-value needs one contrast; choose an explicit estimand from {candidates}" | invalid_declaration | - | - |  |  |
| `sensitivity/evalue.py:325` | _EValueRefusal (NOT_APPLICABLE) | "an E-value needs a supported two-arm contrast; this fit reports no such parameter" | invalid_declaration | - | - |  |  |
| `sensitivity/evalue.py:362` | _EValueRefusal (UNAVAILABLE) | "no longitudinal sensitivity derivation is registered for an E-value" | implementation_gap | F16 | no | name F16 |  |
| `sensitivity/evalue.py:367` | _EValueRefusal (NOT_APPLICABLE) | "an E-value requires a discrete arm contrast" | invalid_declaration | - | - |  |  |
| `sensitivity/evalue.py:371` | _EValueRefusal (UNAVAILABLE) | "an E-value does not cover a learned-rule fit: " + `LEARNED_RULE_SENSITIVITY_REFUSAL` (F27) | implementation_gap | F27 | no | none in this package | F27: every sensitivity analysis refuses a learned-rule fit (evalue.py:371, missingness.py:136, omitted_variable.py:422, _simulated_confounding_request.py:247). A fixed Rule is a different parameter, and declaring the learned rule known misstates it |
| `sensitivity/evalue.py:377` | _EValueRefusal (UNAVAILABLE) | `_DIRECT_EFFECT_REFUSAL` "no implemented E-value bound for the fitted controlled direct effect ... F25" | implementation_gap | F25 | no | none in this package | F25: no confounding sensitivity analysis covers a controlled direct effect (evalue.py:377; omitted_variable.py:284, X9; _simulated_confounding_request.py:141, F15). The total effect without intermediate= is a different parameter |
| `sensitivity/evalue.py:382` | _EValueRefusal (UNAVAILABLE) | "estimand {source} was not requested in this fit" | invalid_declaration | - | - |  |  |
| `sensitivity/evalue.py:388` | _EValueRefusal (NOT_APPLICABLE) | "an E-value is defined for a two-arm risk ratio or contrast, and {par/paf} compares the natural course with one reference arm" | different_estimand | - | no | evalue(result, 'rr') or evalue(result, 'ate') on a fit that also requests the two-arm contrast, estimands=('par', 'ate', 'rr') |  |
| `sensitivity/evalue.py:394` | _EValueRefusal (NOT_APPLICABLE) | "... ey_obs is the natural-course mean, not a two-arm contrast" | different_estimand | - | no | evalue(result, 'rr') or evalue(result, 'ate') on a fit that also requests the two-arm contrast |  |
| `sensitivity/evalue.py:400` | _EValueRefusal (UNAVAILABLE) | "estimand {source} has no structured parameter key" | invalid_declaration | - | - |  |  |
| `sensitivity/evalue.py:404` | _EValueRefusal (NOT_APPLICABLE) | "an E-value needs an arm contrast, not the {axis} axis" | invalid_declaration | - | - |  |  |
| `sensitivity/evalue.py:409` | _EValueRefusal (NOT_APPLICABLE) | "an E-value needs a two-arm contrast; target {estimand} has no reference arm" | invalid_declaration | - | - |  |  |
| `sensitivity/evalue.py:414` | _EValueRefusal (NOT_APPLICABLE) | "this package requires an unconditioned marginal arm contrast; this contrast is conditional on a baseline stratum" | implementation_gap | NONE | no | evalue(result, '<marginal alias>') on the same fit, or evalue on a fit of the stratum's rows as their own study | the route sensitivity/_parameters.py:130 names for the other analyses |
| `sensitivity/evalue.py:427` | _EValueRefusal (UNAVAILABLE) | `_evalue_inference_refusal(status)` "an E-value is built from the reported estimate and its interval. {status reason}" | inference_gap | - | no | per status: the interval estimator of the status table ("Alternatives for refuse_inference and inference_refusal") | the status record supplies the alternative |
| `sensitivity/evalue.py:442` | _EValueRefusal (UNAVAILABLE) | `_STANDARDISED_MISSING_REFUSAL` | implementation_gap | NONE | yes (reported rr/or E-value) |  |  |
| `sensitivity/evalue.py:445` | _EValueRefusal (UNAVAILABLE) | "{ATT/ATC} needs a conditional baseline risk and a supported conditional ratio target; neither is available" | implementation_gap | NONE | no | evalue(result, 'ate') for the marginal ATE of the same arms (a different population); on a gaussian outcome the standardized ATT/ATC E-value runs (evalue.py:432-437) |  |
| `sensitivity/evalue.py:451` | _EValueRefusal (NOT_APPLICABLE) | "an E-value has no supported two-arm contrast for target {estimand}" | invalid_declaration | - | - |  |  |
| `sensitivity/evalue.py:463` | _EValueRefusal (UNAVAILABLE) | `_risk_ratio_refusal` text + "; a finite positive reported reference-arm mean is also absent" | propagate the _derived.py code; fall back to invalid_declaration | - | yes (fit rr as an estimand) |  |  |
| `sensitivity/evalue.py:482` | _EValueRefusal (UNAVAILABLE) | "{refusal}; the reported reference-arm mean ... is not separated from zero by its own standard error" | invalid_declaration | - | - |  |  |
| `sensitivity/evalue.py:490` | _EValueRefusal (UNAVAILABLE) | "{refusal}; the reported difference ... implies a nonpositive risk in the contrast arm" | invalid_declaration | - | - |  |  |
| `sensitivity/evalue.py:567` | CapabilityError | "cannot standardise the effect: a standard deviation needs at least two observed rows of positive weight" | invalid_declaration | - | - |  |  |
| `sensitivity/evalue.py:648` | CapabilityError | "cannot standardise the effect: the outcome has no variance" | invalid_declaration | - | - |  |  |

### sensitivity/missingness.py (fit-wide rules return text; raised at missingness.py:322 and 564)

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `sensitivity/missingness.py:117` | text | "no longitudinal missingness-tilt adapter is implemented" | implementation_gap | F16 (by title) | no | result.diagnostics.truncation_curve(bounds=[...]) for sensitivity to the cumulative treatment-and-censoring bound | a positivity analysis, as missingness.py:161 and :178 offer on a point fit; no longitudinal MNAR tilt exists (F16) |
| `sensitivity/missingness.py:125` | text | `NATURAL_COURSE_TILT_REFUSAL` (targets/population_intervention.py:43) "NaturalCourseMean needs a natural-course sensitivity parameter, which is not implemented" | implementation_gap | NONE | no | missingness_tilt on a fit of the same data that requests the arm means, estimands=('ey0', 'ey1', 'ate'); truncation_curve(result, mechanism=True) on this fit (positivity.py:1427 names it) |  |
| `sensitivity/missingness.py:136` | text | "missingness_tilt does not cover a learned-rule fit: " + LEARNED_RULE_SENSITIVITY_REFUSAL (F27) | implementation_gap | F27 | no | none in this package | a learned-rule fit refuses delta= (interventions/learned.py:401), so no observation mechanism exists to tilt; F27 |
| `sensitivity/missingness.py:147` | text | "the identified functional has no observation mechanism: missingness_tilt requires a fit with missing outcomes" | invalid_declaration | - | - |  |  |
| `sensitivity/missingness.py:161` | text | "missingness_tilt is written for the arm-indexed estimands; this fit declared a continuous dose ... has not been derived here" | implementation_gap | F6 | yes (truncation_curve(mechanism=True); diagnostics.support()) |  |  |
| `sensitivity/missingness.py:178` | text | "missingness_tilt is written for the arm-indexed estimands; this fit declared incremental interventions ... has not been derived" | implementation_gap | NONE | yes (support(); truncation_curve(mechanism=True)) |  |  |
| `sensitivity/missingness.py:203` | text | "missingness_tilt re-mixes the arm-indexed means ... + natural_course_tilt_refusal" | implementation_gap | NONE | yes (name the arm means) |  |  |
| `sensitivity/missingness.py:208` | text | "missingness_tilt re-mixes the arm-indexed means ... A ratio, a regime mean, and an MSM coefficient have no derived tilt." | implementation_gap | NONE | no | a ratio-only fit: request the arm means beside the ratio, estimands=('ey0', 'ey1', 'ate', 'rr'), and tilt them; a regime mean or an MSM coefficient: truncation_curve(result, mechanism=True) |  |
| `sensitivity/missingness.py:322` | CapabilityError | `fit_wide_tilt_refusal(result)` | propagate (rule rows above) | - | - |  |  |
| `sensitivity/missingness.py:325` | CapabilityError | "missingness_tilt requires a fitted missingness mechanism" (pragma: no cover) | invalid_declaration | - | - |  |  |
| `sensitivity/missingness.py:338` | CapabilityError | `natural_course_tilt_refusal(natural)` (targets/population_intervention.py:166) | implementation_gap | NONE | yes (request the arm means) |  |  |
| `sensitivity/missingness.py:342` | CapabilityError | `stratum_refusal(result, name, "the MNAR tilt")` (sensitivity/_parameters.py:130) | implementation_gap | NONE | yes (marginal alias; stratum as its own study) |  |  |
| `sensitivity/missingness.py:345` | CapabilityError | "no tiltable estimands requested; the tilt applies to the arm-indexed means and their contrasts" | invalid_declaration | - | - |  |  |
| `sensitivity/missingness.py:564` | CapabilityError | `fit_wide_tilt_refusal(result)` (tipping_gamma) | propagate | - | - |  |  |
| `sensitivity/missingness.py:586` | CapabilityError via refuse_inference | "tipping_gamma(use_ci=True) is not defined here. {status reason}" | inference_gap | - | yes (use_ci=False) |  |  |

### sensitivity/omitted_variable.py (fit-wide rules return text; raised at omitted_variable.py:628, 1770 and by the capability rows)

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `sensitivity/omitted_variable.py:176 (`_LONGITUDINAL_BOUND_REFUSAL`, returned at 330)` | text | "no longitudinal sensitivity derivation is registered" | implementation_gap | F16 | no | name F16 |  |
| `sensitivity/omitted_variable.py:186 (`_DRTMLE_BOUND_REFUSAL`, returned at 336)` | text | "the omitted-variable bound has no nu^2 estimate for a 'drtmle' fit" | implementation_gap | F5 | no | ordinary TMLE fit for the bound |  |
| `sensitivity/omitted_variable.py:194 (`_CTMLE_BOUND_REFUSAL`, returned at 352)` | text | "the omitted-variable bound has no nu^2 estimate for a 'collaborative_tmle' fit" | implementation_gap | F5 | no | ordinary TMLE fit for the bound |  |
| `sensitivity/omitted_variable.py:208 (`_CTMLE_FULL_CANDIDATE_BOUND_REFUSAL`, returned at 351)` | text | "the omitted-variable bound is not offered on a 'collaborative_tmle' fit ... equals the ordinary TMLE fit. Fit the ordinary TMLE" | api_redirection | - | yes (TMLE) |  |  |
| `sensitivity/omitted_variable.py:275 (`_RESPONSE_BOUND_REFUSAL`, returned at 390)` | text | "the omitted-variable bound is not implemented for a fit with a response mechanism" | implementation_gap | X9 | yes when the tilt admits the fit (missingness()/tipping_gamma()) | name X9 |  |
| `sensitivity/omitted_variable.py:384 (`_MISSING_TREATMENT_BOUND_REFUSAL`, returned at 397)` | text | "the omitted-variable bound is not implemented for a fit with a declared missing treatment ... Roadmap X9" | implementation_gap | X9 | no | evalue(result) on the same fit; it has no missing-treatment rule (evalue.py:357-463) |  |
| `sensitivity/omitted_variable.py:284 (`_INTERMEDIATE_BOUND_REFUSAL`, returned at 408)` | text | "the omitted-variable bound is not implemented for a fit with an intermediate variable" | implementation_gap | X9 | no | name X9 |  |
| `sensitivity/omitted_variable.py:422` | text | "the omitted-variable bound and its benchmark do not cover a learned-rule fit: " + LEARNED_RULE_SENSITIVITY_REFUSAL | implementation_gap | F27 | no | none in this package | F27: every sensitivity analysis refuses a learned-rule fit (evalue.py:371, missingness.py:136, omitted_variable.py:422, _simulated_confounding_request.py:247). A fixed Rule is a different parameter, and declaring the learned rule known misstates it |
| `sensitivity/omitted_variable.py:428` | text | "the omitted-variable bound does not cover a fit whose parameters are indexed by 'ipsi'" | invalid_declaration (the bound's hypothesis fails; X9 keeps ipsi refused) | - | - |  |  |
| `sensitivity/omitted_variable.py:437` | text | "the omitted-variable bound is not implemented for a fit whose parameters are indexed by {axis} ... well posed" | implementation_gap | X9 | no | name X9 |  |
| `sensitivity/omitted_variable.py:461` | text | "the omitted-variable bound applies to the arm-indexed linear estimands ..., and this arm-indexed fit reported none of them" | invalid_declaration | - | - |  |  |
| `sensitivity/omitted_variable.py:479` | text via repeats_refusal | "omitted-variable sensitivity is not defined for median-combined repeats. A coordinatewise median of the bound's influence terms ..." | implementation_gap (judged separately: the bound itself, not only its interval, is undefined for the median report) | NONE | yes (fit one split) |  |  |
| `sensitivity/omitted_variable.py:628` | CapabilityError | `fit_wide_bound_refusal(result)` with the tilt pointer stripped | propagate | - | - |  |  |
| `sensitivity/omitted_variable.py:673` | CapabilityError | "the omitted-variable bound applies to {LINEAR}, not {estimand}: ... is not one." [+ E-value pointer] | invalid_declaration | - | yes (E-value for rr/or) |  |  |
| `sensitivity/omitted_variable.py:685` | CapabilityError | `stratum_refusal(result, estimand, "the omitted-variable bound")` | implementation_gap | NONE | yes (marginal alias) |  |  |
| `sensitivity/omitted_variable.py:690` | CapabilityError | `_refuse_unbounded_parameters(result)` | invalid_declaration | - | - |  |  |
| `sensitivity/omitted_variable.py:691` | CapabilityError | "estimand {estimand} was not requested in this fit. The bound is available for {...}" | invalid_declaration | - | - |  |  |
| `sensitivity/omitted_variable.py:767` | CapabilityError | "the {method} estimator of nu^2 returned {nu2} for {name}, and a second moment cannot be negative" | invalid_declaration | - | - |  |  |
| `sensitivity/omitted_variable.py:1105` | CapabilityError via refuse_inference | "SensitivityBounds.{name} is not defined here. {status reason}" | inference_gap | - | yes (diagnostic accessors) |  |  |
| `sensitivity/omitted_variable.py:1108` | CapabilityError | "{operation} is not defined under {reason}" (reason = `_PLUGIN_LIMITS_REFUSAL` or `_ZERO_BIAS_LIMITS_REFUSAL`) | inference_gap | F26 (plugin); NONE (zero bias) | yes (nu2_estimator='doubly_robust'; X26 for a declared logistic mechanism) |  |  |
| `sensitivity/omitted_variable.py:1115` | CapabilityError | "{operation} was not stored on this bound" (pragma: no cover) | invalid_declaration | - | - |  |  |
| `sensitivity/omitted_variable.py:1429` | CapabilityError | "the equal-strength robustness threshold exists but is not representable inside [0, 1) at floating-point precision" | invalid_declaration | - | - |  |  |
| `sensitivity/omitted_variable.py:1465` | CapabilityError | "the confidence-limit robustness root exceeds finite precision" | invalid_declaration | - | - |  |  |
| `sensitivity/omitted_variable.py:1468` | CapabilityError | "the confidence-limit robustness root exceeds finite precision" | invalid_declaration | - | - |  |  |
| `sensitivity/omitted_variable.py:1683 (benchmark_refusal)` | text | "benchmark compares the treatment mechanism with and without the named covariates, and this fit's data declares the mechanism known" | invalid_declaration | - | - |  |  |
| `sensitivity/omitted_variable.py:1696 (benchmark_refusal)` | text | "benchmark cannot drop every covariate of this fit ... Name a proper subset" | implementation_gap (the docstring calls the unadjusted comparison well posed and unimplemented) | NONE | yes (a proper subset) |  |  |
| `sensitivity/omitted_variable.py:1759` | CapabilityError | "benchmark needs the fitted estimator that produced the result" | invalid_declaration | - | - |  |  |
| `sensitivity/omitted_variable.py:1770` | CapabilityError | `benchmark_refusal(result, names)` | propagate | - | - |  |  |

### sensitivity/positivity.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `sensitivity/positivity.py:842` | CapabilityError | `NATURAL_COURSE_SUPPORT_REFUSAL` "NaturalCourseMean with missing outcomes fits no treatment propensity, and a response-only support report is not implemented" | implementation_gap | NONE | yes (missingness row of diagnostics.nuisance_models()) |  |  |
| `sensitivity/positivity.py:845 (non-default DataError)` | DataError | "{A} is continuous, so there is no per-arm propensity to tabulate ... check_policy_support answers it" | different_estimand | - | yes (diagnostics.support() on a policies= fit; check_policy_support) |  |  |
| `sensitivity/positivity.py:1396` | text | "mechanism=True needs a fit with missing outcomes or an intermediate variable" | invalid_declaration | - | - |  |  |
| `sensitivity/positivity.py:1409` | text | "the propensity g is *inside* the estimand for an incremental intervention, so a propensity-bound curve would compare different parameters" | different_estimand | - | yes (diagnostics.support(); mechanism=True) |  |  |
| `sensitivity/positivity.py:1427` | text | "NaturalCourseMean with missing outcomes fits no treatment propensity ... Pass mechanism=True" | api_redirection | - | yes (mechanism=True) |  |  |
| `sensitivity/positivity.py:1503` | text | "a guarded DR-TMLE truncation curve refits the reduced regressions under this estimator's reduction settings, and it refuses those settings: {reason}" | propagate (the DR-TMLE settings reason) | - | - |  |  |
| `sensitivity/positivity.py:1591` | CapabilityError | "truncation_curve needs the fitted estimator that produced the result" | invalid_declaration | - | - |  |  |
| `sensitivity/positivity.py:1599` | CapabilityError | `truncation_refusal(result, mechanism)` | propagate | - | - |  |  |
| `sensitivity/positivity.py:1726` | CapabilityError | "estimands= selected no parameter" | invalid_declaration | - | - |  |  |
| `sensitivity/positivity.py:1740` | CapabilityError | "parameter(s) {unknown} were not reported by this fit" | invalid_declaration | - | - |  |  |

### sensitivity/_simulated_confounding_request.py (fit-wide rules return text; raised at 1008 and read by the capability row through simulated_confounding_refusal)

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `sensitivity/_simulated_confounding_request.py:121 (`_LONGITUDINAL_REFUSAL`, rule at 179)` | text | "simulated_confounding has no time-indexed latent law for longitudinal ... F13 tracks this stop" | implementation_gap | F13 | no | none in this package | F16: no sensitivity analysis is registered for a longitudinal result (evalue.py:362, omitted_variable.py:176, missingness.py:117, _simulated_confounding_request.py:121) |
| `sensitivity/_simulated_confounding_request.py:181` | text | "simulated_confounding has no perturbation law for assessment family {family}" | invalid_declaration | - | - |  | rev 2.1: was implementation_gap NONE. Unreachable guard: only 'point' (estimators/base.py:683) and 'longitudinal' (longitudinal/estimator.py:1122) families exist. Text names a package defect |
| `sensitivity/_simulated_confounding_request.py:126 (`_MULTI_ARM_REFUSAL`, rule at 188)` | text | "... no category-valued perturbation law for a multi-arm treatment; F8" | implementation_gap | F8 | no | evalue(result, '<one two-arm contrast>') or omitted_variable_bounds(result) on the same multi-arm fit |  |
| `sensitivity/_simulated_confounding_request.py:130 (`_MISSING_OUTCOME_REFUSAL`, rule at 194)` | text | "... missing-outcome refit semantics; F12" | implementation_gap | F12 | no | evalue(result) for unmeasured confounding on the same fit; missingness_tilt(result) for outcome missingness not at random |  |
| `sensitivity/_simulated_confounding_request.py:135 (`_MISSING_TREATMENT_REFUSAL`, rule at 200)` | text | "... missing-treatment refit semantics ... F12" | implementation_gap | F12 | no | evalue(result) on the same fit; it has no missing-treatment rule |  |
| `sensitivity/_simulated_confounding_request.py:141 (`_INTERMEDIATE_REFUSAL`, rule at 206)` | text | "... controlled-direct-effect contrast contract; F15" | implementation_gap | F15 | no | none in this package | F25: no confounding sensitivity analysis covers a controlled direct effect (evalue.py:377; omitted_variable.py:284, X9; _simulated_confounding_request.py:141, F15). The total effect without intermediate= is a different parameter |
| `sensitivity/_simulated_confounding_request.py:149 (`_ESTIMATED_WEIGHT_REFUSAL`, rule at 214)` | text | "simulated_confounding cannot replay estimated observation weights ... F11" | implementation_gap | F11 | no | evalue(result) or omitted_variable_bounds(result) on the same fit; neither has a weight rule |  |
| `sensitivity/_simulated_confounding_request.py:154 (`_CLUSTERED_REFUSAL`, rule at 220)` | text | "... row-level, cluster-level, and mixed latent causes for clustered fits; F9" | implementation_gap | F9 | no | evalue(result) or omitted_variable_bounds(result) on the same fit; neither has a cluster rule |  |
| `sensitivity/_simulated_confounding_request.py:236` | text | "simulated_confounding supports point-treatment TMLEResult objects only; got {type}" | invalid_declaration | - | - |  |  |
| `sensitivity/_simulated_confounding_request.py:247` | text | "simulated_confounding does not cover a learned-rule fit: " + LEARNED_RULE_SENSITIVITY_REFUSAL | implementation_gap | F27 | no | none in this package | F27: every sensitivity analysis refuses a learned-rule fit (evalue.py:371, missingness.py:136, omitted_variable.py:422, _simulated_confounding_request.py:247). A fixed Rule is a different parameter, and declaring the learned rule known misstates it |
| `sensitivity/_simulated_confounding_request.py:256` | text | "simulated_confounding does not cover a risk-ratio tilt fit ... this package has not derived that replay. Fit the static arms (ate) or an incremental odds tilt (ipsi)" | implementation_gap | NONE | yes (ate or ipsi fit) |  |  |
| `sensitivity/_simulated_confounding_request.py:269` | text | "simulated_confounding needs a replayable fitted estimator; this result stores no estimator configuration" | invalid_declaration | - | - |  |  |
| `sensitivity/_simulated_confounding_request.py:281` | text | "simulated_confounding needs consistent repeated-cross-fitting provenance" | invalid_declaration | - | - |  |  |
| `sensitivity/_simulated_confounding_request.py:298` | text | "simulated_confounding supports ordinary TMLE, collaborative TMLE, and complete-outcome DR-TMLE; got {type}" | implementation_gap | NONE | yes (TMLE, CTMLE, DRTMLE fit) |  |  |
| `sensitivity/_simulated_confounding_request.py:310` | text | "continuous simulated_confounding supports exact ordinary TMLE only; got {type}" | implementation_gap | NONE | yes (TMLE) |  |  |
| `sensitivity/_simulated_confounding_request.py:322` | text | "simulated_confounding has no perturbation law for outcome family={family}" | invalid_declaration | - | - |  | rev 2.1: was implementation_gap. Unreachable guard: CausalData.family is 'gaussian' or 'binomial' (_typing.py:42). Text names a package defect |
| `sensitivity/_simulated_confounding_request.py:330` | text | "simulated_confounding supports fixed probability weights only; got weight kind {kind}" | invalid_declaration (frequency weights are refused by construction) | - | - |  |  |
| `sensitivity/_simulated_confounding_request.py:341, 352, 362, 373, 383` | text | "found inconsistent observation-weight provenance" / "nonconstant observation weights without a declared weight column" / "needs identification metadata" / "supports a backdoor-identified parameter; got {type}" / "needs registered explicit-adjustment backdoor provenance" | invalid_declaration | - | - |  |  |
| `sensitivity/_simulated_confounding_request.py:495` | text (`_replay_refusal`) | "simulated_confounding supports ATT and ATC under exact ordinary TMLE only" | implementation_gap | F5 | yes (TMLE) |  |  |
| `sensitivity/_simulated_confounding_request.py:497` | text (`_replay_refusal`) | "simulated_confounding supports PAR and PAF under exact ordinary TMLE only" | implementation_gap | F5 | yes (TMLE) |  |  |
| `sensitivity/_simulated_confounding_request.py:548, 555, 559` | CapabilityError | "simulated_confounding found inconsistent baseline-stratum metadata" | invalid_declaration | - | - |  |  |
| `sensitivity/_simulated_confounding_request.py:626, 663, 675, 683, 705, 737, 751, 797, 806 (and the `error=` texts passed to check_registered_target / check_alias at 627, 636, 641, 807, 811, 818)` | CapabilityError | "... found inconsistent {binary parameter / attributable / ratio-scale / registered ratio / modified-policy / structured policy} metadata" | invalid_declaration | - | - |  |  |
| `sensitivity/_simulated_confounding_request.py:651` | CapabilityError | "simulated_confounding supports a population attributable fraction for a binary outcome only" | invalid_declaration | - | - |  |  |
| `sensitivity/_simulated_confounding_request.py:670` | CapabilityError | "simulated_confounding supports a risk ratio or odds ratio for a binary outcome only" | invalid_declaration | - | - |  |  |
| `sensitivity/_simulated_confounding_request.py:689` | CapabilityError | "simulated_confounding needs the stored log-scale estimate for a ratio contrast" (wraps ValueError) | invalid_declaration | - | - |  |  |
| `sensitivity/_simulated_confounding_request.py:693` | CapabilityError | "simulated_confounding needs a finite positive ratio and stored log-scale estimate" | invalid_declaration | - | - |  |  |
| `sensitivity/_simulated_confounding_request.py:829` | CapabilityError | "continuous simulated_confounding refuses the policy mean {estimand}; a zero-delta policy is the natural course ..." | invalid_declaration | - | yes (nonzero-delta ey_policy; ate_policy) |  |  |
| `sensitivity/_simulated_confounding_request.py:937 (`_calibration_refusal`, raised at 1126)` | text | "simulated_confounding cannot calibrate categorical covariate {name}" | implementation_gap | F10 | no | name F10 |  |
| `sensitivity/_simulated_confounding_request.py:943 (`_calibration_refusal`, raised at 1126)` | text | "simulated_confounding cannot calibrate constant covariate {name}" | invalid_declaration | - | - |  |  |
| `sensitivity/_simulated_confounding_request.py:1008` | CapabilityError | `_fit_wide_refusal(result)` | propagate | - | - |  |  |
| `sensitivity/_simulated_confounding_request.py:1046` | CapabilityError | "simulated_confounding refuses NaturalCourseMean; the natural-course mean is E[Y] ... Fit a supported PAR or PAF contrast" | invalid_declaration | - | yes (PAR or PAF) |  |  |
| `sensitivity/_simulated_confounding_request.py:1083` | CapabilityError | "simulated_confounding needs a structured parameter key for {estimand}" | invalid_declaration | - | - |  |  |
| `sensitivity/_simulated_confounding_request.py:1089` | CapabilityError | `_replay_refusal(estimator, key.estimand)` (fixed, incremental, ATT/ATC, PAR/PAF texts) | propagate | - | - |  |  |
| `sensitivity/_simulated_confounding_request.py:1099 (text to check_only_declared_axis)` | text | "simulated_confounding supports an arm-indexed parameter, not a regimen, stochastic, incremental, modified-policy, or MSM parameter" | implementation_gap | NONE | no | simulated_confounding on a binary fit that declares only the arm axis, TMLE(estimands=('ate',)) with no other counterfactual keyword |  |
| `sensitivity/_simulated_confounding_request.py:1103` | CapabilityError | "simulated_confounding supports only an ATE, ATT, ATC, ... other parameters are outside its source boundary" | implementation_gap | NONE | no | simulated_confounding(result, estimand=...) for an ATE, ATT, ATC, arm mean, rr, or, par or paf of a fit of the same data |  |
| `sensitivity/_simulated_confounding_request.py:1114 (text to check_only_declared_axis)` | text | "continuous simulated_confounding supports a modified-treatment-policy parameter, not an arm, regimen, ..." | implementation_gap | NONE | no | simulated_confounding on a continuous fit that declares policies= alone, TMLE(policies=[Shift(delta, cap=...)]) |  |
| `sensitivity/_simulated_confounding_request.py:1118` | CapabilityError | "continuous simulated_confounding supports only an ey_policy policy mean or ate_policy contrast" | implementation_gap | NONE | no | simulated_confounding(result, estimand='ate_policy[...]') or an ey_policy mean other than the natural course |  |
| `sensitivity/_simulated_confounding_request.py:1126` | CapabilityError | `_calibration_refusal(data, names)` | propagate | - | - |  |  |

### sensitivity/_simulated_confounding_common.py (each check raises the caller's `error` text)

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `sensitivity/_simulated_confounding_common.py:63, 74, 90, 92, 94, 102, 129` | CapabilityError | caller's `error` / `estimate_error` / `finite_error` | propagate the caller's code (all callers pass invalid_declaration "inconsistent ... metadata" texts, except check_only_declared_axis callers at request.py:1099/1114 and fixed.py:349, which are implementation_gap) | - | - |  |  |
| `sensitivity/_simulated_confounding_common.py:108` | CapabilityError | "{error}: {cause}" (wraps DataError) | invalid_declaration (propagate the DataError's code) | - | - |  |  |

### sensitivity/_simulated_confounding_fixed.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `sensitivity/_simulated_confounding_fixed.py:55 (`fixed_replay_refusal`)` | text | "simulated_confounding supports fixed regimes and MSMs under exact ordinary TMLE only" | implementation_gap | F5 (DRTMLE/CTMLE refuse these axes upstream) | yes (TMLE) |  |  |
| `sensitivity/_simulated_confounding_fixed.py:61` | text | "simulated_confounding supports exact MSM with identity, log, or logit link only" | implementation_gap | NONE | yes (identity/log/logit link) |  |  |
| `sensitivity/_simulated_confounding_fixed.py:63` | text | "simulated_confounding supports exact Static, Rule, and Stochastic regimes only" | implementation_gap | NONE | no | write the regime as Static, Rule(..., rule_kind='known') or Stochastic(..., density_kind='known') |  |
| `sensitivity/_simulated_confounding_fixed.py:83` | CapabilityError | "fixed-policy replay requires the original baseline rows and arms" | invalid_declaration | - | - |  |  |
| `sensitivity/_simulated_confounding_fixed.py:90` | CapabilityError | "fixed-policy replay requires the original baseline rows" | invalid_declaration | - | - |  |  |
| `sensitivity/_simulated_confounding_fixed.py:120` | CapabilityError | "fixed MSM replay requires the original treatment arms" (wraps ValueError) | invalid_declaration | - | - |  |  |
| `sensitivity/_simulated_confounding_fixed.py:139` | CapabilityError | "continuous MSM replay requires continuous treatment" | invalid_declaration | - | - |  |  |
| `sensitivity/_simulated_confounding_fixed.py:147` | CapabilityError | "continuous MSM replay requires its fixed dose grid" (wraps ValueError) | invalid_declaration | - | - |  |  |
| `sensitivity/_simulated_confounding_fixed.py:327, 334, 336, 353, 365` | CapabilityError | "simulated_confounding found inconsistent fixed-policy parameter metadata[: regime/MSM declarations disagree]" | invalid_declaration | - | - |  |  |
| `sensitivity/_simulated_confounding_fixed.py:349 (text to check_only_declared_axis)` | text | "simulated_confounding cannot replay this fixed-policy composition; only a point-treatment fixed regime or MSM without ... other counterfactual axes is supported" | implementation_gap | NONE | no | fit the fixed regime or the MSM alone, with no other counterfactual keyword, intermediate= or horizons=, and call simulated_confounding on it |  |
| `sensitivity/_simulated_confounding_fixed.py:361` | CapabilityError | "{error}: {cause}" (wraps DataError) | invalid_declaration | - | - |  |  |

### sensitivity/_simulated_confounding_incremental.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `sensitivity/_simulated_confounding_incremental.py:39 (`incremental_replay_refusal`)` | text | "simulated_confounding supports incremental targets under exact ordinary TMLE only" | implementation_gap | F5 | yes (TMLE) |  | rev 2.1: was different_estimand. Same construction as _simulated_confounding_fixed.py:55 (F5); the text names no second question (review Major 1c) |
| `sensitivity/_simulated_confounding_incremental.py:67, 88, 99, 115, 128, 133` | CapabilityError | "simulated_confounding found inconsistent incremental parameter metadata" | invalid_declaration | - | - |  |  |
| `sensitivity/_simulated_confounding_incremental.py:70` | CapabilityError | `incremental_replay_refusal(...)` | propagate | - | - |  |  |
| `sensitivity/_simulated_confounding_incremental.py:135` | CapabilityError | "simulated_confounding refuses a delta=1 incremental mean; it equals E[Y] ..." | invalid_declaration | - | yes (nontrivial incremental mean, or contrast) |  |  |

### inference/

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `inference/influence.py:804` | CapabilityError via refuse_inference | ".std_error is not defined here. {status reason}" | inference_gap | per status (F18, F19, F26, F31, F5) | yes (plugin_std_error diagnostic) |  |  |
| `inference/influence.py:838` | CapabilityError via refuse_inference | ".ci is not defined here. {status reason}" | inference_gap | per status | yes (plugin_interval) |  |  |
| `inference/influence.py:869` | CapabilityError via refuse_inference | ".pvalue is not defined here. {status reason}" | inference_gap | per status | yes (_plugin_pvalue diagnostic) |  |  |
| `inference/influence.py:907` | CapabilityError via refuse_inference | ".wald_test() is not defined here. {status reason}" | inference_gap | per status | yes |  |  |
| `inference/multiplier.py:468` | CapabilityError via refuse_inference | "simultaneous_bands() is not defined here. {status reason}" | inference_gap | per status | yes (pointwise plug-in spread) |  |  |
| `inference/multiplier.py:470` | CapabilityError | `T_REFERENCE_BAND_REFUSAL` "simultaneous_bands() has no joint result for an estimate with a Student t reference ... Report the pointwise intervals" | inference_gap | F28 | yes (pointwise t intervals) | name F28 |  |
| `inference/results.py:582 (`refuse_odds_ratio`)` | CapabilityError | "an odds ratio compares two probabilities, and this fit's outcome family is {family}. Use kind=\"rr\" for a ratio of means" | api_redirection | - | yes (kind="rr") |  |  |
| `exceptions.py:174 (`refuse_inference`)` | CapabilityError | `inference_refusal(operation, status)` | inference_gap (every NON_INFERENTIAL status) | - | per status | the status record's alternative ("Alternatives for refuse_inference and inference_refusal") | StatusRecord.alternative, plan rev 2.1 |
| `exceptions.py:200 (`refuse_after_repeats`)` | CapabilityError | `repeats_refusal(...)` | per caller: contrast()/ratio() api_redirection; covariance()/simultaneous=True inference_gap; omitted-variable implementation_gap | - | - |  |  |

### study.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `study.py:1551 (`_refuse_typed_tilts`)` | CapabilityError | "{holder} holds the risk-ratio tilt(s) {tilts} ... no typed study request reports them. Fit TMLE(policies=[RiskRatioTilt(1.0), RiskRatioTilt(delta)]) directly" | api_redirection | - | yes |  |  |
| `study.py:1968` | CapabilityError | "the arm-indexed target {target} has no identified expression; add one beside the estimands above" | invalid_declaration | - | - |  | rev 2.1: developer guard, not a refusal. Text adds "This is a package defect; report it." Keeps CapabilityError because study.py:2611 catches it on the _point_identification path (study.py:2354) |
| `study.py:2180` | CapabilityError | "the target {target} declares the two-arm positivity assumption but states no design-bound support of its own" | invalid_declaration | - | - |  | rev 2.1: developer guard, not a refusal. Text adds "This is a package defect; report it." Keeps CapabilityError because study.py:2611 catches it on the _point_identification path (study.py:2354) |
| `study.py:2188` | CapabilityError | "the row for {target} in _ARM_STATEMENTS states no treatment support" | invalid_declaration | - | - |  | rev 2.1: developer guard, not a refusal. Text adds "This is a package defect; report it." Keeps CapabilityError because study.py:2611 catches it on the _point_identification path (study.py:2354) |
| `study.py:2216` | CapabilityError | "the target {target} declares a conditioning event but names no population it conditions on" | invalid_declaration | - | - |  | rev 2.1: developer guard, not a refusal. Text adds "This is a package defect; report it." Keeps CapabilityError because study.py:2611 catches it on the _point_identification path (study.py:2354) |
| `study.py:2558` | CapabilityError | "{Estimand} is not an evidenced point estimand" | invalid_declaration | - | - |  |  |
| `study.py:2753` | CapabilityError | "{Estimand} is not an evidenced point estimand" | invalid_declaration | - | - |  |  |
| `study.py:2805` axis `arm` (CounterfactualMean, ATE, RR, OR, ATT, ATC, PAR, PAF on a continuous dose) | CapabilityError | rewrite: "{Estimand} is indexed by treatment arm, and on a continuous dose an arm is one fixed dose. The mean outcome under a fixed dose is not pathwise differentiable, so no root-n interval exists for it (longitudinal/regimen.py:1137 states the same fact). Ask for a modified treatment policy or an MSM projection of the dose-response curve." | inference_gap | NONE | yes (the current text names both) | ModifiedTreatmentPolicy([Shift(delta, cap=...)]) or MSMProjection(MSM.linear()) on the same design | rev 2.1: was one invalid_declaration row. The site reads TARGETS[target].parameter_axis (study.py:2797); the rewrite branches on it. Pre-fit test per axis |
| `study.py:2805` axis `regime`, items `Static` or `Rule` | CapabilityError | rewrite: "{Estimand} sets the continuous dose by a fixed value or a deterministic rule. That parameter is not pathwise differentiable, so no root-n interval exists for it. Ask for a modified treatment policy or an MSM projection." | inference_gap | NONE | yes | as the arm row | the branch reads the type of each item of the estimand's interventions |
| `study.py:2805` axis `regime`, item `Stochastic` (known density) | CapabilityError | rewrite: "{Estimand} sets the continuous dose by a known stochastic density. That target is well posed, and this package has no estimator for a stochastic intervention on a continuous dose. A randomized modified policy with a finite known randomizer is supported." | implementation_gap | NONE | no | ModifiedTreatmentPolicy([ModifiedPolicy(name, pieces={...}, randomizer=Randomizer(values, probabilities), policy_kind='known')]) (interventions/policy.py:437, :480), or MSMProjection | the review's case: the old text framed a well-posed target as the wrong question |
| `study.py:2805` axis `ipsi` | CapabilityError | rewrite: "{Estimand} tilts the odds of treatment, and a continuous dose has no odds. Declare a modified treatment policy." (the wording of longitudinal/regimen.py:1133) | invalid_declaration | - | yes (ModifiedTreatmentPolicy) |  |  |
| `study.py:2805` axis `rr_tilt` | CapabilityError | rewrite: "{Estimand} is a risk-ratio tilt, which sets a binary treatment; a continuous dose is not binary." (the fact of interventions/policy.py:1143) | invalid_declaration | - | - |  |  |
| `study.py:2805` axis `learned_rule` | CapabilityError | rewrite: "LearnedRuleValue over a continuous treatment is not implemented (F27)." (the text of interventions/learned.py:389) | implementation_gap | F27 | no | ModifiedTreatmentPolicy([ModifiedPolicy(..., policy_kind='known')]) for a fixed policy |  |
| `study.py:2811` | CapabilityError | "{Estimand}(horizons=...) selects follow-up times from a sequential fit ... declare LongitudinalTreatment" | invalid_declaration | - | - |  |  |
| `study.py:2817` | CapabilityError | "MSMProjection(regimens=...) projects over longitudinal regimen cells ... Drop regimens=, or declare LongitudinalTreatment" | invalid_declaration | - | - |  |  |
| `study.py:2835` | CapabilityError | "ControlledDirectEffect needs PointTreatment(intermediate=...)" | invalid_declaration | - | - |  |  |
| `study.py:2841` | CapabilityError | "a design with intermediate= must identify ControlledDirectEffect explicitly" | invalid_declaration | - | - |  |  |
| `study.py:2872` | CapabilityError | "LearnedRuleValue is a point-treatment target, and a learned longitudinal regimen has no supported path ... X11 (b)" | implementation_gap | X11 (b) | no | DynamicRegimen(..., rule_kind='known') for a fixed regimen |  |
| `study.py:2884` | CapabilityError | "{Estimand} is not a longitudinal regimen functional" | invalid_declaration | - | - |  |  |
| `study.py:3078` | CapabilityError | "{estimand} is not a typed causal estimand; pass one of the objects exported by cleverly, such as ATE()" | api_redirection | - | yes |  |  |
| `study.py:3390` | CapabilityError | "this effect is not bound to analysis data; construct a new CausalStudy to estimate it again" | invalid_declaration | - | - |  |  |
| `study.py:3406` | CapabilityError | "unknown estimation method {method}; declarations: {...}" | invalid_declaration | - | - |  |  |
| `study.py:3410` | CapabilityError | "method {method} cannot estimate {Estimand}: {record.reason}" | propagate the MethodAvailability reason's code (records need a code field) | - | - |  |  |
| `study.py:3427` | CapabilityError | "method {name} cannot estimate {Estimand}: {reason}" | propagate (as 3410); "the method does not declare support" -> implementation_gap NONE | - | - |  |  |
| `study.py:3193 (MethodAvailability reason)` | reason text | "a controlled direct effect fixes an intermediate variable, and neither variant's score is derived for that functional" | implementation_gap | F5 | yes (tmle) |  |  |
| `study.py:3196 (MethodAvailability reason)` | reason text | "no collaborative or doubly robust learned-rule result was reviewed (F27)" | implementation_gap | F27 | yes (tmle) |  |  |
| `study.py:3216 (MethodAvailability reason)` | reason text | `KNOWN_CTMLE_REFUSAL` | different_estimand | - | yes (tmle, drtmle) |  |  |
| `study.py:3218 (MethodAvailability reason)` | reason text | "C-TMLE has no clustered result: the search draws selection and nested folds of its own" | implementation_gap | F22 | yes (tmle) | name F22 |  |
| `study.py:3221 (MethodAvailability reason)` | reason text | "no collaborative score is evidenced for this functional" | implementation_gap | F5 | yes (tmle) | name F5 |  |
| `study.py:3236 (MethodAvailability reason)` | reason text | "no reduced-dimension correction is evidenced for this functional" | implementation_gap | F5 | yes (tmle) | name F5 |  |
| `study.py:3244 (MethodAvailability reason)` | reason text | "the direct-Riesz engine and intervention-state representer are not implemented" | implementation_gap | R1 | yes (tmle) | name R1 |  |
| `study.py:3249 (MethodAvailability reason)` | reason text | "EP requires a conditional-contrast estimand and its distinct result family" | different_estimand | P1 | no | PointTreatment(..., strata=['V']) with ATE(): the ATE inside each level of a discrete baseline modifier (study.py:414) |  |
| `study.py:3261, 3273, 3275 (MethodAvailability reasons)` | reason text | `SDR_POINT_REFUSAL`, `IPSI_POINT_REFUSAL`, `LTMLE_TILT_REFUSAL`, `SDR_TILT_REFUSAL` | api_redirection | - | yes |  |  |
| `study.py:3504, 3559, 3594, 3673, 3679, 3710, 3717` | CleverlyError | "selecting {treatment} kept none of the estimator's parameters", "the {axis} fit lost its structured state", "structured parameter keys disagree ..." | invalid_declaration (internal consistency guards; candidates for RuntimeError) | - | - |  |  |

### validation/refute.py (request rules return text; raised at refute.py:2027 and read by the refute capability row)

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `validation/refute.py:1029` | text | "refute needs the fitted estimator that produced the result" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1036` | text | `LEARNED_RULE_REFIT_REFUSAL` "a refutation refits the learned-rule value ... The refitted estimate therefore has a different target ... (F27)" | different_estimand | F27 | no | none in this package | every refute test refits, and a refit relearns the rule (F27). A fixed Rule is a different parameter, and declaring the learned rule known misstates it |
| `validation/refute.py:1042` | text | "estimand {estimand} was not requested in this fit" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1105` | text | "refutation test(s) {chosen} require a fixed no-effect value on the reported scale, but {label} has none" | invalid_declaration | - | yes (stability tests) |  |  |
| `validation/refute.py:1131` | text | "refutation test(s) {resampled} refit on rows this fit did not run, and this fit declared split_plan=" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1150` | text | "generated-outcome refutations require the exact registered EmpiricalInclusionRule declaration" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1168` | text | `_validate_generated_eligibility` CapabilityError text (rows 1370-1580) | propagate | - | - |  |  |
| `validation/refute.py:1178` | text | "bootstrap_measurement_error requires the exact registered BootstrapMeasurementError declaration" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1190` | text | "bootstrap_measurement_error requires the exact registered EmpiricalInclusionRule declaration" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1209` | text | `_validate_measurement_error_eligibility` CapabilityError text (rows 1710-1772) | propagate | - | - |  |  |
| `validation/refute.py:1220` | text | "bootstrap_measurement_error was asked for {draws} draw(s) under a rule that requires {floor}" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1234` | text | "a generated-outcome refutation was asked for {draws} draw(s) under a rule that requires {floor}" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1370` | CapabilityError | "{name} has no registered effect derivation and family validation for {process}; use the exact registered {expected} declaration" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1375` | CapabilityError | "{name} has family={family}; only the Gaussian process family has an implemented effect derivation" | invalid_declaration | - | - |  | rev 2.1: was implementation_gap NONE. Unreachable guard after the type check at :1370: both registered processes fix family='gaussian' with init=False (validation/refute.py:238, :276) |
| `validation/refute.py:1410` | CapabilityError | "{name} has no effect derivation for {role}={endpoint}; it is not an arm of {A}" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1453` | CapabilityError | "{name} needs identification metadata for a backdoor additive mean contrast; this result records none" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1459` | CapabilityError | "{name} has no outcome process or effect derivation for {functional}; use a backdoor-identified effect" | implementation_gap | NONE | yes (a backdoor-identified effect) |  |  |
| `validation/refute.py:1465` | CapabilityError | "{name} needs registered backdoor provider provenance" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1471` | CapabilityError | "{name} cannot replace an original outcome family={family} with the registered {process} process; the first catalog requires matching Gaussian outcome configurations" | implementation_gap | NONE | no | refute(result, estimand=..., tests=('random_common_cause', 'subset')), the stability tests, on the same fit | the generated-outcome tests need a gaussian outcome |
| `validation/refute.py:1479` | CapabilityError | "{name} cannot refit an estimator configured with family={family} under the declared {process} process" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1484` | CapabilityError | "{name} replaces the outcome with a draw from the registered Gaussian process ... this fit declares q_bounds=" | invalid_declaration | - | yes (q_bounds=None; cross_fit=False) |  |  |
| `validation/refute.py:1497` | CapabilityError | "{name} needs a regression-capable saved outcome learner for its Gaussian process" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1502` | CapabilityError | "{name} has no longitudinal outcome process or sequential effect derivation" | implementation_gap | NONE | no | none in this package | the longitudinal refute capability row is unavailable (assessment.py:445-456); no refutation of a non-CausalData result exists |
| `validation/refute.py:1506` | CapabilityError | "{name} has no effect derivation for a non-binary treatment; the first process catalog covers code one against code zero" | implementation_gap | NONE | no | refute(result, estimand=..., tests=('random_common_cause', 'subset')), the stability tests, on the same fit |  |
| `validation/refute.py:1511` | CapabilityError | "{name} has no controlled-direct-effect outcome process or effect derivation" | implementation_gap | NONE | no | refute(result, estimand=..., tests=('random_common_cause', 'subset')), the stability tests, on the same fit |  |
| `validation/refute.py:1515` | CapabilityError | "{name} has no missing-outcome process or observation-model effect derivation" | implementation_gap | NONE | no | refute(result, estimand=..., tests=('random_common_cause', 'subset')), the stability tests, on the same fit |  |
| `validation/refute.py:1519` | CapabilityError | "{name} has no MSM outcome process or coefficient derivation" | implementation_gap | NONE | no | refute(result, estimand=..., tests=('random_common_cause', 'subset')), the stability tests, on the same fit | placebo and negative_control_outcome refuse an MSM coefficient (refute.py:1053-1064) |
| `validation/refute.py:1521` | CapabilityError | "{name} has no intervention-indexed outcome process or effect derivation" | implementation_gap | NONE | no | refute(result, estimand=..., tests=('random_common_cause', 'subset')), the stability tests, on the same fit |  |
| `validation/refute.py:1526` | CapabilityError | "{name} needs a structured parameter key for {estimand}" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1532` | CapabilityError | "{name} has no {kind} effect derivation; choose an additive mean contrast (ate, att, or atc)" | implementation_gap | NONE | yes (ate, att, atc) |  |  |
| `validation/refute.py:1538` | CapabilityError | "{name} found inconsistent registered target provenance" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1556` | CapabilityError | "{name} needs the registered identification artifact for target {target}" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1572` | CapabilityError | "{name} has no effect derivation for a parameter key with no value arm" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1580` | CapabilityError | "{name} has no effect derivation for a parameter key whose value and reference are the same arm" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1710` | CapabilityError | "bootstrap_measurement_error cannot perturb {name}: its values are all 0 or 1 but it carries no CategoricalEncoding" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1719` | CapabilityError | "bootstrap_measurement_error cannot perturb {name}: the variable is constant" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1735` | CapabilityError | "bootstrap_measurement_error supports point-treatment CausalData results; got {result family}" | implementation_gap | NONE | no | none in this package | the longitudinal refute capability row is unavailable (assessment.py:445-456); no refutation of a non-CausalData result exists |
| `validation/refute.py:1742` | CapabilityError | "resampling='cluster' requires the data to carry cluster ids" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1745` | CapabilityError | "bootstrap_measurement_error cannot perturb selected strata variables while preserving target metadata" | implementation_gap | NONE | no | BootstrapMeasurementError(variables=<the adjustment variables other than the strata>) |  |
| `validation/refute.py:1757` | CapabilityError | "{indicator} is a generated indicator for original categorical variable {var}; select the original variable" | api_redirection | - | yes (the original variable) |  |  |
| `validation/refute.py:1761` | CapabilityError | "unknown adjustment variables {unknown}; choose from {...}" | invalid_declaration | - | - |  |  |
| `validation/refute.py:1772` | CapabilityError | "bootstrap_measurement_error cannot perturb categorical variable {name} because duplicate-column removal left its encoded block incomplete" | invalid_declaration | - | - |  |  |
| `validation/refute.py:2027` | CapabilityError | `_first_refusal(result, request)` | propagate | - | - |  |  |

### variable_importance.py

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `variable_importance.py:274` | CapabilityError via refuse_inference | "variable_importance() is not defined here. {status reason}" | inference_gap | per status | no | per status: the interval estimator of the status table | the status record supplies the alternative |

### other non-default DataError / LongitudinalError / MethodConfigurationError sites

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `data/validate.py:117` | DataError | "{name} must be binary; found {k} distinct values. Multi-valued treatments are not supported by the classic TMLE estimator." (reached only from data/causal_data.py:548 for the intermediate variable) | implementation_gap | NONE | no | a binary intermediate (text names the wrong variable) |  |
| `data/validate.py:508` | DataError | "no covariates supplied. TMLE needs at least one covariate ... use ... a simple difference in means instead." | implementation_gap | NONE | no | none in this package | TMLE needs at least one covariate, and cleverly has no unadjusted difference-in-means estimator; the text keeps naming that outside route |
| `data/causal_data.py:294` | DataError | "from_frame expects a pandas or polars DataFrame; use CausalData.from_arrays for numpy input" | api_redirection | - | yes (CausalData.from_arrays) |  |  |
| `data/causal_data.py:1453` | DataError | "a missing treatment is supported for an arm-coded treatment only; {A} is declared {kind}, and a conditional density ... has no composite indicator" | implementation_gap | NONE | no | drop rows with a missing dose (MCAR) |  |
| `estimators/tmle.py:2867` | DataError | "{A} was declared continuous, so it has no arms ... Say which doses to compare with policies=[Shift(delta, cap=...), ...]" | api_redirection | - | yes (policies=[Shift(...)]) |  |  |
| `longitudinal/data.py:2212` | DataError | "censoring column {name} marks {n} unit(s) as under observation after they had already been censored ... intermittent observation identifies a different parameter" | different_estimand | NONE | no | recode the censoring column to 0 at every node after a unit's first departure; LTMLE then estimates the regimen mean with follow-up ended at first loss | the parameter under monotone censoring at first loss |
| `longitudinal/data.py:2253` | DataError | "outcome column {name} marks {n} unit(s) as event-free after they had already had the event ... a recurrent event identifies a different parameter" | different_estimand | X32 (repeated outcomes) | no | carry the event indicator at 1 after the first event; LTMLE then estimates the risk of a first event | X32 tracks repeated outcomes |
| `longitudinal/regimen.py:146` | DataError | "regimen {label} holds a policy node. Write a plan with a policy node as DynamicRegimen(label, plan)" | api_redirection | - | yes |  |  |
| `longitudinal/regimen.py:1452` | DataError | "the plan of regimen {label} is a mapping. Pass its treatment nodes as a tuple ... or use DynamicRegimen" | api_redirection | - | yes |  |  |
| `study.py:1004 (plain TypeError)` | TypeError | "TimeToEvent reads one row per unit, so it has no covariate measured after baseline. Use LongitudinalTreatment(treatment='A', time_varying=...)" | api_redirection | - | yes |  |  |

### plain ValueError / TypeError / NotImplementedError capability refusals (also listed in the recommendation table)

| site | class | current text | code | roadmap | alternative today | alternative to add | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `estimators/tmle.py:985` | ValueError | "g_bounds= truncates the treatment mechanism, and on an incremental fit the mechanism is part of the *estimand*" | different_estimand | - | yes (leave g_bounds at its default) |  |  |
| `estimators/tmle.py:1059` | ValueError | `_cross_fit_policy_reason()` (engine) | invalid_declaration; stratified folds implementation_gap NONE | - | - |  |  |
| `estimators/tmle.py:1552` | ValueError | `KNOWN_SCREEN_REFUSAL` "screen_treatment= selects covariates for the treatment learner, and treatment_probabilities= replaces that learner" | invalid_declaration | - | - |  |  |
| `estimators/_nuisance.py:1298` | ValueError | "the fit declares a known treatment mechanism and the companion declares none; DRTMLE refuses this composition before any learner" (backstop of drtmle.py:1156) | invalid_declaration | - | - |  |  |
| `estimators/_nuisance.py:1589` | NotImplementedError | "an evaluation companion is not built for a fit with delta= or intermediate=" (backstop) | implementation_gap | F5 | yes |  |  |
| `estimators/targeting.py:320` | NotImplementedError | "continuous-treatment MSMs do not yet combine with delta= or intermediate=" (backstop of msm.py:446) | implementation_gap | X10 | no | discretize the dose and fit the arm MSM with delta= in sample, TMLE(msm=MSM(...), cross_fit=False) | backstop of msm.py:446, same alternative; tmle.py:1959 refuses the cross-fitted MSM with missing outcomes (F21) |
| `estimators/targeting.py:2245` | ValueError | "missing-outcome targeting does not support evaluation companions" (backstop of drtmle.py:1181) | implementation_gap | F5 | no | DRTMLE with delta= and no evaluation=, the pooled construction | backstop of drtmle.py:1181 |
| `estimators/base.py:1421` | ValueError | "this fit has no working model ... Declare msm= to project those means" | api_redirection | - | yes (msm=) |  |  |
| `estimators/base.py:1427` | ValueError | "an identity-link working model's coefficients are risk differences, and exp() of a difference is not a quantity anybody reports. Declare link='log'" | different_estimand | - | yes (link='log' or 'logit') |  |  |
| `inference/influence.py:1111, inference/results.py:99` | ValueError | `_SECOND_MOMENT_CLUSTER_REFUSAL` "the raw second-moment covariance rule is defined for independent rows only, and this result declares clusters" | inference_gap | NONE | no | fit in sample, TMLE(cross_fit=False) with id=; its estimates take the centered cluster rule | backstop: tmle.py:2230 refuses id= on the stacked natural-course contract first |
| `inference/multiplier.py:475` | ValueError | "simultaneous_bands cannot band {...}, which declare covariance_rule='second_moment'" | inference_gap | NONE | yes (pointwise intervals) |  |  |
| `inference/cluster.py:677` | ValueError | "a Student t reference needs at least {k} clusters with positive weight mass" | inference_gap | F28 | yes (plug-in diagnostic) |  |  |
| `longitudinal/estimator.py:1360` | ValueError | "this fit reports the coefficients of a working model, and a ratio of two coefficients is not a ratio of two regimen means. Use result.contrast()" | different_estimand | - | yes (result.contrast()) |  |  |
| `longitudinal/estimator.py:1368` | ValueError | "an end-of-study fit reports means, not a survival curve. Drop view=" | different_estimand | - | yes (the text says drop view=) | result.ratio(numerator, denominator) with view='risk', the ratio of end-of-study means |  |
| `longitudinal/estimator.py:1372, 1995` | ValueError | `SURVIVAL_VIEW_COMPETING_REFUSAL` "1 - one cause's incidence is not all-cause survival ... use incidence_total()" | different_estimand | - | yes (incidence_total()) |  |  |
| `longitudinal/estimator.py:1810` | ValueError | "this fit reports one parameter per regimen per horizon, so there is nothing to sum over. Declare competing risks" | invalid_declaration | - | - |  |  |
| `longitudinal/estimator.py:1972` | ValueError | "this fit reports the coefficients of a working model, and a coefficient has no horizon to index a curve by" | different_estimand | - | yes (the text names result.to_frame() and result.coefficients()) |  |  |
| `longitudinal/estimator.py:1981` | ValueError | "this fit has one end-of-study outcome ..., so its report is a number and not a curve" | different_estimand | - | yes (outcome=[...] per time point) |  |  |
| `longitudinal/estimator.py:2108` | ValueError | "this fit has no working model ... Declare msm=" | api_redirection | - | yes |  |  |
| `longitudinal/estimator.py:2114` | ValueError | "an identity-link working model's coefficients are risk differences ... Declare link='log'" | different_estimand | - | yes |  |  |
| `longitudinal/estimator.py:3647` | ValueError | "horizons= applies to a survival outcome, and this fit has one end-of-study outcome" | invalid_declaration | - | - |  |  |
| `longitudinal/estimator.py:4516` | TypeError | `IPSI_POINT_REFUSAL` | api_redirection | - | yes (TMLE(incremental=)) |  |  |
| `longitudinal/regimen.py:1598` | ValueError | "regimen {label} declares {k} nodes, but this design has one treatment decision, at baseline, held over every node" | different_estimand | - | yes (one-node plan; wide layout) |  |  |
| `utils/bounds.py:153` | ValueError | "LTMLE has no automatic cumulative-bound selection procedure ... Pass a scalar lower bound or an explicit (lower, upper) pair." | implementation_gap | NONE | yes (an explicit bound) |  |  |
