# X123 part (b): the dose-response curve in `CausalStudy` (plan, rev 2)

Row X123, part (b). Findings: dose-response P2 (`rows/X121/reviews/ex-dose-response.md:74`) and
UG-10 (`rows/X110/reviews/ug-analysis.md:141`). Code anchors are at cleverly-tmle main `d30703e`
(0.2.8). No backward compatibility is kept (cleverly-tmle `CLAUDE.md`, "Compatibility").
Rev 2 is implemented on `origin/main` `95b494c`, where `study.py`, `methods.py` and
`estimators/dose_response.py` are unchanged since `d30703e`.

## Rev 2 changes

Review: `rows/X123/plan-b-review.md` (0 blockers, 0 majors, 9 minors, 3 nits).

| finding | fix in rev 2 |
| --- | --- |
| 1 label witnesses vacuous at n = 400 | label tests declare `support_floor=0.0` and first assert the baseline band reads `supported`, so the `n_multiplier` flip is observed (Section 4) |
| 2 `learner_folds` needs a Super Learner | witnessed through `planned_fits` candidate counts with a two-candidate Super Learner (Section 4) |
| 3 preview not registered with its gate | `DoseResponseTMLE._planned_fits` mirrors `fit`'s parameters; `DoseResponseTMLE` joins `engine_classes()` in `tests/unit/_planned_fits_support.py` and `DISPATCHED` in `test_planned_fits_refit.py`; the route count in `test_planned_fits_parity.py` goes from 5 to 6 (Sections 3, 4) |
| 4 stale continuous-dose texts, missing page | `_continuous_dose_refusal`'s `ipsi`, `rr_tilt` and fallback branches name `DoseResponseCurve`; `docs/user-guide/data-design.md` "Continuous treatment" added to Section 7 |
| 5 notebook shows refusals, word budget | the notebook shows no refusal; the "not wired" paragraphs go, the refute cell links the technical reference's assessment list in one sentence, and the main path stays under 2,000 words (Section 7) |
| 6 observed dose outside a declared support | the preflight first refuses an observed dose outside the declared support with the policy route's `DataError` wording (`check_observed_support`), then runs the kernel check; a test each |
| 7 continuous MSM ignores `treatment_support` | fixed here: the shared helper `refuse_unsupported_doses` runs in the continuous-MSM preflight of `TMLE` and in `identify` for `MSMProjection`, checking the observed doses and every grid dose (item 8, Section 3) |
| 8 band options misclassified | `inference.multiplier_kind` and `band_reference` are forwarded to `simultaneous_bands`; `dose_response_support` adds a band reason so any band other than Mammen with the normal reference reads `experimental`; `band_scale` stays does-not-apply, its text says the band is on the identity scale |
| 9 `randomized=True` not addressed | a test fits a randomized continuous-dose study with no adjustment columns, reads the randomized condition words and the label (Section 4) |
| nit a | the label flag compares data-level names, as `_point_identification` compares design-level names; noted in Section 3 |
| nit b | assumption 4's plain words say "inside the declared range" once |
| nit c | the monkeypatch control is replaced by an equal-set subset (reads `supported`) and an empty tuple (reads `experimental`) |
| Q1-Q6 | the reviewer agrees with each recommendation; adopted as written. The new X95 part is written in `docs/roadmap.md` in the same PR |

## 0. Sources read

- Plans: `rows/X123/scope.md`, `rows/X123/progress.md`, `guide/science.md`, `guide/studies.md`
  ("Sizing", "Design rules"), the two findings above with their adjacent rows (A1 to A3, P3).
- cleverly-tmle `CLAUDE.md`.
- Engine: `src/cleverly/dose_response.py` (declaration `DoseResponse` at :185-320, `pair_name` at
  :169, `target_pair` at :516) and `src/cleverly/estimators/dose_response.py` (whole file:
  `DoseResponseResult` :150-404, `_refuse_unsupported` :673-720, `DOSE_RESPONSE_MEASURED` and
  `DOSE_RESPONSE_BAND_MEASURED` :729-744, `dose_response_support` :747-853, `_pair_support`
  :856, `_experimental_notes` :872, `DoseResponseTMLE` :886-1268, the observed-range check
  :1036-1042, the label call :1071-1078, the band label :1096-1105).
- Study API: `src/cleverly/study.py`: `PointTreatment` :489-900, `CausalStudy` :5189-5438,
  `IdentifiedEffect` :5441-7296, `ExplicitAdjustmentProvider.identify` :4801-4825,
  `_identify_continuous` :4827, `_identify_trial` :4870, `_identify_point` :4898-5077 (the
  continuous-dose axis rule at :5005-5006), `_trial_identification` :4740,
  `_continuous_dose_refusal` and `_CONTINUOUS_DOSE_ALTERNATIVE` :4175-4259, `PointEstimand`
  :3054-3076, `BackdoorMeanContrast` :3259-3493 (`expression` :3356), `ParameterKey` :3496,
  `available_methods` :5945-6092, `_continuous_methods` :6094, `_trial_methods` :6121,
  `estimate` :6520-6595, `planned_fits` :6597-6677, `_checked_method` :6679, `_method`
  :6820-6860, `_estimate_effect_curve` :6697 and `_estimate_point` :6862-6887 (protocol
  fingerprint stamping), `assess_score` refusal :5712-5718, `targeting_curve` refusal
  :5887-5893.
- `src/cleverly/protocol.py` (whole file; `fingerprint` :177-182, `protocol_summary_lines`
  :240-268). `src/cleverly/provenance.py:301-325` (`record`), `:198` (`protocol_fingerprint`).
- `src/cleverly/methods.py`: config groups :431-875, `SHORTCUTS` :949-1017, `TMLEMethod`
  :1091-1360, `ATMLE_FIELDS` and `AdaptiveTMLEMethod` :2023-2276 (the read-set pattern this plan
  copies, field loop at :2201-2213).
- `src/cleverly/targets/base.py:213-277` (`Interpretation`, `Identification`), `:184-196`
  (nuisance names). `src/cleverly/data/treatment_covariates.py:37-70`.
  `src/cleverly/data/causal_data.py:360-400` (`treatment_covariate_names`, `treatment_support`),
  `:1102-1110` (`declares_estimated_weights`). `src/cleverly/interventions/policy.py:5834-5854`
  (`declared_support_bounds`). `src/cleverly/estimators/_nuisance.py:2478-2497` (the density reads
  `data.mechanism_covariates`), `:2987` (`plan_nuisances`). `src/cleverly/estimators/tmle.py:3035-3075`
  (`_prepare` on a `CausalData`). `src/cleverly/data/weighting.py:115-135`,
  `src/cleverly/_inference_status.py:629` (`estimated_weight_plugin`).
- Assessment: `src/cleverly/assessment.py:350` (`_FAMILY_METHODS`), `:864-930` (dose rows),
  `:1101` (`assessment_capabilities`), `:2024` (replayability), `:5661-5666`, `:5741-5769`,
  `:5846`, `:6522`. Plotting: `src/cleverly/plotting/_curves.py:398-405`,
  `src/cleverly/plotting/_overlap.py:495-505`. `src/cleverly/estimators/serialize.py:53-70`.
  `src/cleverly/_support_rows.py:7099-7104` (the study's support-row exemption).
- Summaries: `src/cleverly/_summary/_setup.py:189-212, 636-669`,
  `src/cleverly/_summary/vocabulary.py:2580-2740` (`CONDITION_WORDS`),
  `src/cleverly/estimators/_atmle_summary.py:114-155`.
- Tests: `tests/studies/dose_response.py:340-400` (the registered study's estimator and
  `CONFIGURATION`, `n_folds: 5`), `tests/unit/test_plotting_result_matrix.py:1-100, 341-353,
  418-441, 795-806`, `tests/unit/_capability_sweep_support.py:1286-1305, 2581, 2884-2885`,
  `tests/unit/test_documentation_api.py:39-80`.
- Docs: `docs/technical-reference/dose-response.md` (whole), `docs/user-guide/estimands.md:594-649`,
  `docs/technical-reference/scope-and-refusals.md:273-293`, `docs/examples/dose-response.ipynb`
  (cells `identify`, `estimate`, `refute`), `docs/examples/index.md:157-161`,
  `docs/roadmap.md:110, 1781-1810`, `docs/technical-reference/index.md:57`.
- Probes (venv, scratchpad): (1) a continuous-dose `PointTreatment` study prints its method
  records and identification summary; (2) `DoseResponseTMLE(...).fit(frame, ...)` and
  `DoseResponseTMLE(...).fit(study.data)` on the same rows and settings give bit-identical
  estimates, standard errors, band limits and labels (n = 400, binary outcome, three pairs).

## 1. Scope

### What ships

1. **A typed estimand `cleverly.DoseResponseCurve`** in `study.py`, beside `MSMProjection`,
   following the wrapper pattern of `MSMProjection(model=MSM)` and
   `ConditionalContrast(modifiers, model=...)`:

   ```python
   @dataclass(frozen=True)
   class DoseResponseCurve:
       curve: DoseResponse
       name: str = field(default="dose_response", init=False)
       # definition: property, "kernel-smoothed dose-response curve at 3 doses and 2
       # bandwidths on [0.5, 4.5]"
   ```

   `__post_init__` refuses a `curve` that is not a `DoseResponse` (`DataError`, text:
   `"DoseResponseCurve(curve=...) takes a cleverly.dose_response.DoseResponse, not {curve!r}"`).
   It joins `PointEstimand` (`study.py:3054`), `study.__all__` and `cleverly.__all__`. The
   strata stay on the design (`PointTreatment(strata=)`), as for every other point estimand.
   A later X95 part can add `DoseResponseContrast(curve, pairs=...)` beside it, as
   `RegimeContrast` sits beside `RegimeMean`.

   The declaration a user writes:

   ```python
   from cleverly import CausalStudy, DoseResponseCurve, PointTreatment, StudyProtocol
   from cleverly.dose_response import DoseResponse

   study = CausalStudy(
       frame,
       design=PointTreatment(
           outcome="renewed",
           treatment="discount",
           adjustment=("usage", "tenure"),
           treatment_kind="continuous",
       ),
       protocol=protocol,  # a StudyProtocol
   )
   curve = DoseResponse(doses=(0.05, 0.15, 0.25), bandwidths=(0.05, 0.08), support=(0.02, 0.35))
   effect = study.identify(DoseResponseCurve(curve))
   result = effect.estimate(
       outcome_learner=..., treatment_learner=..., density_bins=12, n_folds=5, random_state=0
   )
   ```

   `result` is the existing `DoseResponseResult`, now carrying `identified_effect`, `method`,
   `parameter_keys` and a `provenance` whose `protocol_fingerprint` is the protocol's.

2. **Identification** (`ExplicitAdjustmentProvider._identify_dose_response`): dispatched first
   in `identify` (`study.py:4801`), before the trial and longitudinal branches, so every design
   gets the dose-specific refusal. It binds a `BackdoorMeanContrast` with
   `target="dose_response"`, `axis="dose_response"`, `interventions=curve.pairs`, no
   `treatment_levels`, and an `Identification` record (Section 2), and runs the engine's data
   refusals before any learner (Section 3, `dose_response_preflight`).

3. **Methods**: `available_methods()` returns `tmle` available and every other method refused
   (records in Section 1, refusals). `estimate()` and `planned_fits()` dispatch on
   `axis == "dose_response"` to `DoseResponseTMLE` with the `TMLEMethod` fields the curve reads;
   every other field at a non-default value is refused by name before any learner.

4. **Labels**: the route calls the same `DoseResponseTMLE.fit` on the study's `CausalData`, so
   each pair's `support` and the band's support come from the unchanged
   `dose_response_support` and `_pair_support`. No support row is added; the exemption text at
   `_support_rows.py:7099` stays true. Two label/refusal defects that the route would otherwise
   inherit silently are fixed in the engine, for both routes (items 6 and 7).

5. **Result surface**: `DoseResponseResult` gains `identified_effect`, `method`,
   `parameter_keys`, `provenance` (all defaulted, so a direct fit fills `provenance` and leaves
   the rest empty) and a `summary(detail=)` with `_repr_html_`. The assessment family stays
   `"dose_response"`, so every diagnostic, validation, refutation and sensitivity row and every
   plot behaves as on a direct fit (Section 6).

6. **Restricted treatment mechanism (defect fix).** `PointTreatment(treatment_adjustment=)`, or
   a `CausalData` with `treatment_covariate_names`, makes the dose density read the subset
   (`_nuisance.py:2478-2497` reads `data.mechanism_covariates`), and today the pair still reads
   `supported`, although the registered study never fit a restricted density. Add
   `restricted_mechanism: bool = False` to `dose_response_support`; when true it adds the reason
   `"No registered study measures a dose-response curve whose dose density reads a declared
   subset of the adjustment columns (treatment_adjustment=)."`, so pairs and band read
   `experimental`. Every configuration the study measured keeps its label. The identification
   record prints the restriction (`treatment_mechanism_restriction`), as `_point_identification`
   does (`study.py:4119-4123`).

7. **Declared conditional dose support.** `PointTreatment(treatment_support=)` is read today
   only by policy fits (`causal_data.py:389-392`); a dose-response fit ignores it. A declared
   support that excludes, for some row, a dose inside a pair's kernel support declares that
   positivity fails for that pair. `dose_response_preflight` reads
   `declared_support_bounds(data)` (`interventions/policy.py:5834`). It first refuses an observed
   dose outside its row's declared support, as a policy fit does (`check_observed_support`,
   `interventions/policy.py:2677`), then refuses a pair whose kernel the support cuts (text
   below). A declared support that covers the observed doses and every pair's kernel on every
   row changes nothing.

8. **Continuous MSM and a declared support (review finding 7).** A continuous-dose
   `MSMProjection` (or `TMLE(msm=)`) evaluates the outcome regression at each grid dose on every
   row and ignores `treatment_support` too. The same helper,
   `refuse_unsupported_doses(data, intervals, subject=...)` in `interventions/policy.py`,
   runs in `TMLE._preflight_fit_configuration` beside `refuse_continuous_msm_mechanisms`
   (`tmle.py:4053`) and in `_identify_point` beside its call (`study.py:5058`), with one
   degenerate interval per grid dose.

### What is refused, with exact text

Each raise is `CapabilityError` unless marked, built from a `Refusal` constant in
`study.py` (design and method records) or `methods.py` (method fields).

| request | code | condition | alternative | roadmap |
| --- | --- | --- | --- | --- |
| `DoseResponseCurve` on `TrialWithExternalData` | `invalid_declaration` | `"DoseResponseCurve is a curve over a continuous dose, and a trial pooled with external data compares two arms; it declares no dose."` | none | none |
| on `LongitudinalTreatment`, `TimeToEvent` or `LongPanel` | `implementation_gap` | `"DoseResponseCurve is a curve over one continuous dose given once. A smoothed curve over a dose in a {design} design is not implemented."` (`{design}` is the class name) | `"Declare PointTreatment(treatment_kind='continuous') with the dose given once."` | X95, new part (Section 9, Q2) |
| `PointTreatment` with a discrete treatment | `invalid_declaration` | `"DoseResponseCurve is a curve over a continuous dose, and treatment {A!r} is declared discrete."` | `"Declare PointTreatment(treatment_kind='continuous'), or fit the levels as arms with CounterfactualMean()."` | none |
| `PointTreatment` with a vector treatment | `invalid_declaration` | `"DoseResponseCurve is a curve over one dose, and treatment {name!r} is a vector."` | `"A vector design supports ModifiedTreatmentPolicy with policies=[JointPolicy(...), ...]."` | none |
| clustered rows, a missing outcome, missing treatment, intermediate, declared mechanism, dose atoms, fewer than 20 distinct doses | as today | the engine texts at `estimators/dose_response.py:673-720`, unchanged, now raised at `identify` | as today | as today (X95, X10) |
| a dose interval outside the observed dose range | `DataError` | the text at `estimators/dose_response.py:1038-1042`, unchanged, now also raised at `identify` | | |
| an observed dose outside its row's declared support (dose curve and continuous MSM) | `DataError` | the policy route's text: `"the declared support of node {A!r} excludes {k} observed dose(s) (first: {a} against [{l}, {u}]). The declaration contradicts the data; widen it or correct the dose"` | | |
| a declared support that excludes a continuous MSM's grid dose on some rows | `invalid_declaration` | `"{k} rows have a declared dose support that excludes grid dose(s) {doses} of the MSM integration grid: the projection averages the outcome regression at doses those rows cannot receive, so positivity fails by declaration."` | `"Declare MSM doses inside every row's declared support."` | none |
| a declared conditional support that excludes part of a pair's kernel | `invalid_declaration` | `"{k} rows have a declared dose support that excludes doses inside the kernel of pair(s) {names}: the smoothed curve at those pairs averages the outcome regression over doses those rows cannot receive, so positivity fails by declaration."` | `"Narrow the bandwidths or move the doses so every pair's kernel lies inside each row's declared support."` | none |
| method `collaborative_tmle`, `drtmle` | `implementation_gap` | `"no collaborative or reduced-dimension score is derived for the kernel-smoothed dose-response curve."` | `"Fit method='tmle'."` | F5 |
| method `adaptive_iptw` | `invalid_declaration` | `"AdaptiveIPTW weights each row by the probability of its own treatment arm, and a continuous dose has no arms."` | | |
| `sdr`, `ipsi`, `gcomp`, `ipw`, `parametric_gformula`, `riesz_tmle`, `ep`, `atmle` | as today | the existing records of `available_methods` (probe 1), reused unchanged | | |
| `TMLEMethod` field the curve does not read (models, targeting, inference groups) | `invalid_declaration` (`MethodConfigurationError`) | `"{why}; {group}.{field} does not apply. Remove it."`, with `{why}` per group: models `"the dose-response curve fits an outcome regression and a conditional dose density and reads nothing else of ModelSpec"`; targeting `"each declared pair takes one pooled one-dimensional fluctuation solved to its score, and no mechanism bound enters its clever covariate"`; inference (`band_scale` only) `"the curve's estimates carry no range, so its band is built on the identity scale"` | | |
| `cross_fitting.repeats > 1`, `split_plan`, `stratify_by`, `inference.n_bootstrap`, `bootstrap_resampling`, `models.screen_treatment` (and its `screen_threshold`, `min_retain`) | `implementation_gap` (`MethodConfigurationError`) | `"the dose-response curve does not yet take {group}.{field}: {why}."`, `{why}`: repeats `"a median over repeated splits of each pair's CV-TMLE is not implemented"`; split_plan `"the curve draws its own folds"`; stratify_by `"the curve draws unstratified folds"`; bootstrap `"the curve reports influence-curve intervals and a multiplier band, and no bootstrap"`; screening `"the dose density reads every adjustment column, or the declared treatment_adjustment= subset"` | `"Fit with the default of this field."` | X95, new part |
| `cross_fitting.targeting_scheme="fold"`, `fold_evaluation=True` | `inference_gap` (`MethodConfigurationError`) | `"each declared pair is fluctuated once over every row's out-of-fold predictions, the pooled CV-TMLE of Zheng and van der Laan (2011); a fold-specific fluctuation or a fold-evaluated report of a smoothed pair has no reviewed interval."` | `"Keep targeting_scheme='pooled' and fold_evaluation=False."` | none |
| `inference.simultaneous=False` | `invalid_declaration` (`MethodConfigurationError`) | `"the curve always reports its band over the declared pairs; simultaneous=False would not remove it."` | | |
| `assess_score`, `targeting_curve` on the effect | as today | `study.py:5713-5717`, `:5888-5892`, unchanged | | |

`simultaneous=None` and `True` are accepted. `multiplier_kind` and `band_reference` are
forwarded to `simultaneous_bands` (review finding 8); a band other than the Mammen band with the
normal reference reads `experimental` with the reason `"The registered dose-response study
measured the Mammen multiplier band with the normal reference; this band uses the {kind}
multiplier with the {reference} reference."`. The training-fold refusal is science.md's rule
("a training-fold fluctuation replacing the pooled one" needs new theory), so it is an
`inference_gap` with no roadmap item rather than an implementation gap.

### Out of scope

- Contrasts between declared dose pairs (dose-response U4): X95, new part (scope.md).
- Refutation, the omitted-variable and marginal bounds (X82 part K) and the simulated common
  cause (X66 part (l)). Their rows stay refused with today's records.
- Clustered rows, declared mechanism and atoms, second mechanisms (X95 (b), (c); X10).
- The unsmoothed curve (F39).
- Replayability: a study-bound result could in principle rerun, but no dose-response operation
  refits, so `replayability` stays "summaries only" (`assessment.py:2024`).
- `docs/workflow.md`, `getting-started/` and `README.md` mentions (finding A3), and
  `example-notebooks.md` P3: X121/X110 docs rows. This part edits only pages its code change
  makes false (Section 7).

## 2. Theory

**Estimand.** Unchanged: for each declared pair $(h, a_0)$,
$\theta_h(a_0) = \int_D w_{h,a_0}(a)\,E\{\bar Q(a, W)\}\,da$, and within a baseline stratum
$E\{\int_D w(a)\bar Q(a, W)\,da \mid V = v\}$ (`dose-response.md`, "Estimand"). The study route
adds no estimand; it binds the same declaration to a design.

**Identification** (the record `_dose_response_identification(design, curve)`). Assumptions,
worded so `CONDITION_WORDS` maps each recurring one:

1. `"consistency: Y = Y^a when A = a, for every dose a in the declared interval D"`
2. `"no interference: one unit's potential outcome does not depend on other units' doses"`
3. `"no unmeasured confounding: Y^a is independent of A given W for every dose a in D"`
4. `"positivity over the dose interval: g(a | W) >= c > 0 for every dose a inside a declared
   pair's kernel, almost surely, so units at every covariate value receive doses near each
   declared dose"`; a new `CONDITION_WORDS` entry, placed before `"positivity: "`, gives it
   the plain row (`"overlap"`, `"Every group of units that share the adjusted-for values had
   some chance of every dose near each declared dose inside the declared range."`,
   `"partly"`).
5. Full summary only: `"the dose interval, the doses, the bandwidths and the kernel are
   declared without reading the data: an interval read from sample quantiles of the dose moves
   the target at boundary pairs by a term the interval omits"`.
6. Full summary only: `"each pair's target is the curve averaged over doses near a0 with the
   declared kernel weight, not the curve at a0; the two differ by O(h^2) where the curve is
   twice differentiable"`.
7. With strata: `"each stratum's curve conditions on the baseline stratum V = v, and positivity
   holds within each stratum"`.

`required_nuisances=(OUTCOME_REGRESSION, TREATMENT_MECHANISM)`; `dr_condition`: `"the remainder
is the kernel-weighted integral of the density error times the outcome-regression error; the
interval needs both consistent, with the product small next to the pair's standard error,
about (nh)^(-1/2); with one inconsistent the estimate stays consistent and the interval is not
claimed"`; `references`: Bibaut and van der Laan (2017), Section 1.3; Zheng and van der Laan
(2011), Theorems 1 and 2 (the two sources `technical-reference/index.md:57` cites);
`model_restrictions`: the treatment-mechanism restriction when `treatment_adjustment` is a
proper subset. These are the conditions `dose-response.md` "Estimand" and "Influence function
and remainder" already state; the record restates them, it does not add theory.

**Influence curve and remainder.** Unchanged (`dose_response.py:19-27`;
`dose-response.md:93-127`): $D = \frac{w(A)}{g(A\mid W)}\{Y - \bar Q(A,W)\} + \int_D w\bar Q(a,W)da
- \theta_h$, exact remainder
$E_0\int_D w\,\frac{g-g_0}{g}(\bar Q - \bar Q_0)\,da$.

**Restricted mechanism (item 6).** $\theta_h$ depends on $P$ only through $(P_W, \bar Q)$. $D$'s
first term lies in the outcome tangent space and its second in the covariate tangent space, so
$D$ lies in the tangent space of a model that restricts only $g$; it stays the efficient
influence function there. The remainder keeps its product form with the restricted $\hat g$.
The step is a standard projection argument; no study measures it, so it reads experimental.

**Declared support (item 7).** Positivity (assumption 4) needs $g_0(a\mid W) > 0$ on each pair's
kernel. A declared $[l(W), u(W)]$ asserts $g_0 = 0$ outside it, so a kernel reaching past it
violates positivity by declaration. Refusing is the only honest outcome.

**Linear-remainder verdict.** Not linear in one nuisance's error. No regression or mechanism is
fitted on an estimated index $g_n$ or $\bar Q_n$: the outcome regression is fitted on
$(A, W)$, the density by pooled hazards on fixed bins of $A$ and $W$, and each pair's
fluctuation is one-dimensional along a clever covariate that is a known function of $\hat g$.
The remainder is the product above (`dose-response.md:110-117`; the guide's audit does not
apply). The route adds no estimation step, so the verdict carries.

## 3. Code

All edits in cleverly-tmle; file:line at `d30703e`.

### `src/cleverly/estimators/dose_response.py`

- `_refuse_unsupported(data)` (:673) becomes public `dose_response_preflight(data, curve)`:
  today's checks in today's order, then the observed-range check moved from `_fit_prepared`
  (:1036-1042), then the declared-support check (item 7). `fit` (:1023) calls it; `_fit_prepared`
  keeps no range check of its own.
- `dose_response_support(..., restricted_mechanism: bool = False)` (:747): the reason of
  item 6, appended after the weighted reason. `_fit_prepared` passes
  `restricted_mechanism=data.treatment_covariate_names is not None and set(...) != set(data.covariate_names)`.
  `_experimental_notes` (:872) adds `"experimental: a declared treatment-mechanism subset; no
  registered study measures a restricted dose density"`.
- `DoseResponseTMLE.__init__` gains `multiplier_kind="mammen"`, `band_reference="normal"`
  (forwarded to `simultaneous_bands`, and to `dose_response_support`, whose band reads
  `experimental` unless both are the defaults) and `run_id: str | None = None`. The restriction
  flag compares data-level names (`data.treatment_covariate_names` against
  `data.covariate_names`), as `_point_identification` compares the design's; they differ only
  when a constant column is dropped, which the record then still prints (review nit a). `_fit_prepared` builds
  `provenance.record(data, nuisance.folds, random_state=self.random_state, run_id=self.run_id)`.
- `DoseResponseTMLE._planned_fits(data, *, outcome, treatment, covariates, weights, id, strata)
  -> PlannedFits`, with `fit`'s exact parameters (the `_priced` gate,
  `tests/unit/test_planned_fits_refit.py:258-275`): the same prepare, `dose_response_preflight`,
  scale refusal, quadrature and memory preflight as `fit`, then `plan_nuisances` (`_nuisance.py:2987`) with the resolved learners, the folds
  `engine._folds(data, random_state)` and the resolved `density_bins`, wrapped as `PlannedFits`
  the way `TMLE._planned_fits` (`tmle.py:2093`) does.
- `DoseResponseResult` (:150): new fields after `backend`, all `compare=False`:
  `identified_effect: Any = None` (`repr=False`), `method: Any = None`,
  `parameter_keys: dict[str, Any] = field(default_factory=dict)`, `provenance: Any = None`.
  Docstring entries under `Parameters` (numpydoc rule in `CLAUDE.md`).
  `summary(*, detail="short")` and `_repr_html_`, built in a new
  `src/cleverly/estimators/_dose_response_summary.py` on the `_atmle_summary.py` pattern:
  header (outcome, dose, rows, pairs, bandwidths, interval level), `estimates_table`
  (`_summary/_estimates.py:168`) of the pairs, a note with the band's support label and the
  fit's `warnings`; at `"full"` an Assumptions section (the bound effect's
  `identification.assumptions`, or the engine's four conditions on a direct fit), a Settings
  section, and the Study description section (`_summary/_setup.py:209-212`, "No study protocol
  was recorded." on a direct fit). New vocabulary strings in `_summary/vocabulary.py`.

### `src/cleverly/study.py`

- `DoseResponseCurve` (beside `MSMProjection`, :2980), `PointEstimand` (:3054), `__all__` (:167).
- `ParameterKey` (:3496) gains `bandwidth: float | None = None`. A pair's key is
  `ParameterKey(alias, "dose_response", axis="dose", value=a0, bandwidth=h, stratum=...)`, with
  `stratum` the stratum's level tuple as `_point_parameter_keys` writes it (:7032-7037).
- `BackdoorMeanContrast.expression` (:3356): a branch for `axis == "dose_response"` before the
  arm branch: `"int_D w_{h,a0}(a) E_W[E(Y | A=a, W)] da for each declared pair (h, a0), with D
  = [lo, hi]"`.
- `_CONTINUOUS_DOSE_ALTERNATIVE` (:4175): add `"DoseResponseCurve(DoseResponse(doses=[0.5],
  bandwidths=[0.2], support=(0.0, 1.0))) averages the dose-response curve over doses within
  0.2 of 0.5."`, so the fixed-dose refusal points at the curve.
- `ExplicitAdjustmentProvider.identify` (:4801): first line
  `if isinstance(estimand, DoseResponseCurve): return self._identify_dose_response(study, estimand)`.
  `_identify_dose_response`: the design refusals (Section 1), `dose_response_preflight(data,
  estimand.curve)`, the functional and `_dose_response_identification(design, curve)` (new,
  beside `_trial_identification`, :4740).
- `IdentifiedEffect.available_methods` (:5966): `if self.functional.axis == "dose_response":
  return self._dose_response_methods()`, beside `_continuous_methods` (:6094).
- `IdentifiedEffect.estimate` (:6585-6595) and `planned_fits` (:6657-6677): a
  `dose_response` branch after the trial branch. `_dose_response_estimator(method)` builds
  `DoseResponseTMLE(self.estimand.curve, **dose_response_estimator_kwargs(method))`.
  `_estimate_dose_response` fits it on `self._study.data` and returns
  `replace(result, identified_effect=self, method=method, parameter_keys=...,
  provenance=replace(result.provenance, protocol_fingerprint=...))`, the stamping of
  `_estimate_point` (:6874-6886).
- Return annotations and the two overloads of `CausalStudy.estimate` (:5368-5380) and
  `IdentifiedEffect.estimate` (:6520-6527) add `DoseResponseResult`; `CausalStudy.estimate`
  gets an overload `(estimand: DoseResponseCurve, ...) -> DoseResponseResult`.

### `src/cleverly/methods.py`

- `DOSE_RESPONSE_FIELDS` (beside `ATMLE_FIELDS`, :2023): `models.{outcome_learner,
  treatment_learner, density_bins}`, `cross_fitting.{enabled, n_folds, learner_folds}`,
  `targeting.{fluctuation, q_bounds}`, `inference.{alpha, n_multiplier, multiplier_kind,
  band_reference, simultaneous}`,
  `runtime.{random_state, run_id, n_jobs}`. `DOSE_RESPONSE_GAP_FIELDS` and
  `DOSE_RESPONSE_FOLD_FIELDS` as in Section 1.
- `dose_response_estimator_kwargs(method: TMLEMethod) -> dict[str, Any]`: refuses a method
  that is not exactly a `TMLEMethod` named `"tmle"`; walks the five groups against
  `TMLEMethod()`'s defaults with `_differs_from_default` (:1066), classifying each changed
  field as read, gap, fold, `simultaneous=False` or does-not-apply; returns `outcome_learner`,
  `treatment_learner`, `cross_fit`, `n_folds`, `learner_folds`, `density_bins`, `fluctuation`,
  `q_bounds`, `alpha`, `n_replicates` (`inference.n_multiplier`), `multiplier_kind`,
  `band_reference`, `random_state`, `run_id`, `n_jobs`. A field outside every set raises `RuntimeError` naming it, so a new config field
  cannot slip through unclassified.
- Default folds: `TMLEMethod`'s `CrossFitting` defaults to 10 folds and the engine to 5. The
  route keeps the method default (Section 9, Q3). The label does not read the fold count.

### Elsewhere

- `src/cleverly/__init__.py:95-173`: export `DoseResponseCurve`.
- `src/cleverly/_summary/vocabulary.py:2586`: the new `CONDITION_WORDS` entry.
- `src/cleverly/_support_rows.py:7099-7104`: "of DoseResponseTMLE, fitted directly or through
  CausalStudy".
- No change to `assessment.py`, the plotting modules or `serialize.py`: all key on the result
  class or its `assessment_family`.

## 4. Tests

New file `tests/unit/test_dose_response_study.py` (fast tier: n = 400, logistic learners,
two or three pairs, `density_bins=8`, `n_folds=2`), plus the edits named.

**Route equivalence (the evidence carry-over witness).** For each configuration in
{binary/logistic, binary/logistic with strata, continuous/linear with `q_bounds`, in-sample,
weighted}: `study.estimate(DoseResponseCurve(curve), ...)` equals
`DoseResponseTMLE(curve, ...).fit(frame, ...)` bit for bit in every `psi`, `std_error`,
influence curve, band limit, `pair_support` record and both support labels and reasons.
Probe 2 confirms this holds at `d30703e` for the first configuration.

**Field-forwarding mutation controls.** A forwarded field whose value equals the default is
invisible to the equivalence test. For each read field (`fluctuation`, `q_bounds`, `alpha`,
`n_multiplier`, `enabled`, `n_folds`, `learner_folds`, `density_bins`, `random_state`), set a
non-default value on the route and assert (i) the result equals the direct engine given the
matching keyword, and (ii) it differs from the default fit (a nonzero witness: estimate, interval
width, band, label or fold count moves). `n_multiplier=2_000` must flip the binary band from
`supported` to `experimental`, which also witnesses the draw-count branch of the label through
the route. `run_id` lands on `result.provenance.run_id`. Every label test declares
`support_floor=0.0` and first asserts that the baseline pairs and band read `supported`
(review finding 1). `learner_folds` is witnessed through `planned_fits`: with a two-candidate
Super Learner the candidate counts move with it (review finding 2). `multiplier_kind="rademacher"`
and `band_reference="t"` each equal the direct engine, move the band, and flip its label to
`experimental`.

**Labels unchanged.** The four rows of the label table (`dose-response.md:219-224`) read the
same through the route as `dose_response_support` returns, and a pair below the floor reads
`experimental` with status `low_dose_support_plugin` (declare `support_floor=1e9`, a nonzero
witness that the floor branch reaches the route).

**Restricted mechanism (item 6).** With `treatment_adjustment=("W1",)` on a two-covariate law,
every pair and the band read `experimental` and the reason names `treatment_adjustment=`; the
same fit without it reads `supported` (both sides of the new branch). An equal-set
`treatment_adjustment` reads `supported` and an empty tuple reads `experimental`, which pins the
proper-subset rule (review nit c). The density's design has one covariate column (read from the
fitted density's diagnostics).

**Declared support (item 7).** A covering `Support` gives a result identical to no declaration.
A support that cuts exactly one pair's kernel on some rows refuses, names exactly that pair and
the row count, and runs before any learner. Nonzero witness: moving the cut inside a second
pair's kernel adds that pair to the message. An observed dose outside the declared support
raises the policy route's `DataError` first. The same two refusals, and a covering support that
changes nothing, are tested on a continuous `MSMProjection` (item 8).

**Randomized design (review finding 9).** `PointTreatment(randomized=True)` with no adjustment
columns fits through the study, prints the randomized condition words, and carries the label of
its configuration.

**Identification.** The functional's target, axis and `interventions`; `expression`; each
assumption string; `effect.summary()`'s conditions table shows the four plain rows, overlap with
the new words (pinned in `tests/unit/test_setup_summaries.py`, which pins `CONDITION_WORDS`
reach); with strata the stratum statement; with `treatment_adjustment` the model restriction.
A fixed-dose `CounterfactualMean` on a continuous design names `DoseResponseCurve` in its
alternative.

**Methods.** `available_methods()`: `tmle` available, each other record's code, roadmap and
condition as in Section 1. One parametrized test per non-read field of the five config groups:
a non-default value raises `MethodConfigurationError` with the classified code and
`"{group}.{field}"`, before any learner (learners that raise on `fit`). A meta test asserts the
read, gap, fold and does-not-apply sets partition every field of `ModelSpec`, `CrossFitting`,
`Targeting`, `Inference` and `Runtime`.

**Design refusals before any learner.** Each row of the refusal table (trial, three
longitudinal designs, discrete, vector, cluster, missing outcome, missing treatment,
intermediate, dose atoms, 19 distinct doses, an interval outside the observed range) raises at
`identify`, with the stated code.

**Protocol and provenance.** `result.provenance.protocol_fingerprint == protocol.fingerprint`;
`None` without a protocol; two protocols that differ in one field give two fingerprints
(nonzero witness). `result.provenance.data_fingerprint` equals the direct fit's.
`result.summary(detail="full")` prints the Study description lines; a direct fit prints "No
study protocol was recorded."

**Planned fits.** `effect.planned_fits(...)` counts the fits the route then makes (the
counting-learner harness `tests/unit/_planned_fits_support.witness` and `check`), on a Super
Learner and a bare learner. `DoseResponseTMLE` joins `engine_classes()` and `DISPATCHED`, so
`test_every_engine_defines_a_preview_beside_its_fit` and the preview-parity replay of every
`assert_refused_before_any_call` refusal cover it; the refusal tests use that helper.

**Round trip.** `result.save` and `cleverly.load` keep `identified_effect`, `method`,
`parameter_keys`, `provenance` and every assessment row's status.

**Edits to existing tests.** `tests/unit/test_dose_response.py`: the refusal tests now reach
`dose_response_preflight`; the observed-range test asserts it runs before any learner.
Existing exact-law, Gateaux, remainder and targeting-mutation tests are unchanged: the
estimator's arithmetic does not change.

No sign, mask or guard is added to the estimator. The two new branches that can vanish (the
restricted-mechanism reason, the declared-support cut) each have the both-sides witness above.

## 5. Studies

None. The route calls `DoseResponseTMLE.fit` on the study's `CausalData`, which equals the one
the engine builds from the frame (probe 2: bit-identical output), and its labels come from the
unchanged `dose_response_support`. So the registered `dose-response` study (27/27 rows, 7/7
property cells) and the `dose-response-npcausal` comparator study cover the route exactly where
they cover the direct fit, and nowhere else. The 10-fold method default is within what the
label already licenses: the label does not read the fold count, and the direct engine accepts
`n_folds=10` under the same label today.

No registered study regenerates. The study runner (`tests/studies/dose_response.py:378-400`)
fits from a frame with no `treatment_adjustment`, no `treatment_support` and no `run_id`, so
items 6 and 7 and the provenance field are no-ops on its path; nothing result-determining moves.
The Python module hashes in its `manifest.json` are not gated, and no container or R-runner file
changes, so `tests/canonical/provenance-revisions.md` needs no entry. The restricted-mechanism
fits read `experimental` and make no new claim. CPU budget: 0.

## 6. Plots and assessment

The study-bound result is the same class with the same `assessment_family`, so each operation
keeps its direct-fit behaviour. The new kind and family below prove it on a fit made through
`CausalStudy` with a protocol.

| operation | on the study route | reason or test |
| --- | --- | --- |
| `diagnostics.support()`, `score_equations()`, `nuisance_models()`, `influence()` | supported, unchanged | `assessment.py:864-893`; sweep kind below |
| `validate()`, `assess()` | supported, unchanged | same |
| `corrections`, `truncation_curve` | not applicable, unchanged (`invalid_declaration`) | `assessment.py:894-920` |
| `refute` | refused, `implementation_gap`, X82 | `assessment.py:921-930` |
| `sensitivity.omitted_confounding`, `robustness_value`, `elements`, `benchmark`, `contour`, `marginal_bounds` | refused, `implementation_gap`, X82 part K | `_DOSE_RESPONSE_BOUND_REFUSAL`, `assessment.py:5741-5769` |
| `sensitivity.simulated_confounding` | refused, X66 part (l) | same |
| `sensitivity.evalue`, `missingness`, `tipping_gamma` | not applicable | same |
| `replayability` | summaries only, unchanged | Section 1, out of scope |
| `effect.assess_score`, `effect.targeting_curve` | refused, `invalid_declaration`, existing text | `study.py:5712-5718`, `:5887-5893`; test in Section 4 |
| `plotting.forest`, `curve` (with `by=` on strata), `influence`, `calibration` | draws | matrix row below |
| `plotting.overlap`, `weights`, `balance`, `repeats` | typed refusal, today's text | matrix row below |
| `plotting.learners`, `bootstrap` | `ValueError` naming what it takes, today's text | matrix row below |
| `plotting.sensitivity`, `confounding`, `targeting` | unchanged: each takes an object (a truncation curve, a bound, a targeting curve) that this result's refusals never produce | `OTHER_INPUTS` in the matrix |

- `tests/unit/_capability_sweep_support.py`: new builder `fit_dose_response_study()` (the
  `fit_dose_response` law at :1286, fitted through `CausalStudy` with a `StudyProtocol`) and
  `KINDS["dose_response_study"] = _kind(fit_dose_response_study, *_READ)` beside :2885.
- `tests/unit/test_plotting_result_matrix.py`: `FAMILIES["dose_response_study"]` and an
  `EXPECTED` entry equal to `"dose_response"` (:795-806). If a cell moves because the result
  now carries `identified_effect` (most likely `balance`, which reads a fit's data), pin the new
  typed refusal and say why in the entry's comment; a cell may not become a crash.
- `tests/unit/test_assessment_contract.py:279`: no new family.

## 7. Docs

Follow the cleverly-tmle documentation procedure: `python -m tests.prose`, judge every
finding, `python -m tests.prose --update`, `accepted: <reason>` rows in `tests/prose-report.md`,
`nox -s docs`, and the reader review for the rewritten user-guide section.

- `docs/user-guide/estimands.md`, "A curve over a continuous dose" (:594-649): lead with the
  study route (design with `treatment_kind="continuous"`, `DoseResponseCurve`, `estimate`),
  keep the plain explanation of smoothing and the band, and fix UG-10: link the label table in
  the technical reference instead of the incomplete sentence (a continuous outcome needs
  `q_bounds=`; with strata or a continuous outcome the band reads experimental), and point to
  `result.assess()` and `result.diagnostics.influence()`. Mention once that
  `DoseResponseTMLE(curve).fit(frame, ...)` is the same fit without a study.
- `docs/technical-reference/dose-response.md`: a "Study route" section after "The estimator":
  the declaration, the identification record, the method fields read and the refused fields
  (table), the provenance stamp, and the route-equivalence test. "Compositions": replace the
  `CausalStudy` row (:209) with "wired: `CausalStudy.identify(DoseResponseCurve(curve))`", add the
  declared-support and restricted-mechanism rows. "Support label": a sentence and a row for the
  restricted mechanism. "Validation": rows for the route-equivalence and forwarding tests; fix A1
  (:287-289, the npcausal study has reported) since the paragraph is touched.
- `docs/user-guide/data-design.md` "Continuous treatment" (:250): name the smoothed curve
  beside the modified treatment policy (review finding 4).
- `docs/technical-reference/msm-projections.md`: one row for the declared-support refusals of
  item 8.
- `docs/technical-reference/scope-and-refusals.md:273-293`: the design and method refusals of
  Section 1, by link to `dose-response.md` for the shared engine rows.
- `docs/technical-reference/index.md:57`: add `study.py` to the code column.
- `docs/api/estimands.md:32-37` and `docs/api/object-index.rst`: `cleverly.DoseResponseCurve`.
- Docstrings: `DoseResponseCurve` with Examples and See Also (add to `EXAMPLE_TARGETS` in
  `tests/unit/test_documentation_api.py`, since every other typed estimand is there), the new
  `DoseResponseResult` fields and `summary`, `ParameterKey.bandwidth`, `PointTreatment` and
  `CausalStudy` docstrings that list designs and estimands, `IdentifiedEffect.estimate` return
  type, `dose_response_support`'s new parameter, `DoseResponseTMLE(run_id=)`.
- `docs/examples/dose-response.ipynb`: cells `identify` (11), `estimate` (15) and `refute` (26):
  build the `StudyProtocol` and `CausalStudy`, print the identified question for the conditions,
  and estimate through the study. The notebook shows no refusal: the refute cell's "not wired"
  paragraph becomes one sentence that links the technical reference's "Assessing the curve".
  The markdown main path stays under 2,000 words (trim elsewhere if the study step adds words). Run `pytest -q tests/unit/test_documentation_runtime.py -k dose-response -m
  slow`. The notebook stamp refresh stays with the release (finding S6).
- `docs/examples/index.md:157-161`: drop "its estimator does not run inside `CausalStudy`".
- `docs/roadmap.md`: X95 gains a part, written in this PR, for the study-route gaps (other designs, repeats, split
  plans, stratified folds, bootstrap, treatment screening), each refusal of
  Section 1 that names X95 citing it; the X95 summary row (:110) mentions it.

## 8. Order of work

1. Engine: `dose_response_preflight` (move plus declared-support check), the restricted-mechanism
   reason, `run_id` and `provenance`, `_planned_fits`; their tests. The existing dose tests stay
   green.
2. `methods.py`: `DOSE_RESPONSE_*` sets and `dose_response_estimator_kwargs`; the partition and
   per-field tests.
3. `study.py`: `DoseResponseCurve`, identification, method records, `estimate` and
   `planned_fits` dispatch, `ParameterKey.bandwidth`, `expression`, the continuous-dose
   alternative; exports; route-equivalence and refusal tests.
4. Result surface: new fields, `summary`, vocabulary, `CONDITION_WORDS`; summary and round-trip
   tests.
5. Sweep kind and plotting-matrix family.
6. Docs and notebook; prose ledger; `nox -s docs`; the slow notebook test.
7. Fast suite (`pytest -q -n auto --dist loadgroup`).

Depends on nothing else in X123. Part (a) touches `methods.py` routing for other engines; if it
lands first, reuse any per-field classification helper it adds rather than a second one.

## 9. Open questions

Resolved in review: the reviewer agreed with each recommendation below, and rev 2 adopts them.

- **Q1. Wrapper or bare declaration?** Accept `DoseResponse` itself as the estimand (give it
  `name` and `definition`), or wrap it in `DoseResponseCurve`. Recommend the wrapper: it follows
  `MSMProjection(model=MSM)`, keeps `DoseResponse` a pure engine declaration, and leaves room for
  `DoseResponseContrast` (X95) beside it.
- **Q2. Roadmap id for the route's implementation gaps.** Recommend one new X95 part, lettered
  after the contrast part X123 sends there, covering the other designs and the method fields of
  Section 1. A gap refusal must name a live item.
- **Q3. Fold default on the route.** `TMLEMethod` defaults to 10 folds, the engine and the
  registered study to 5. Recommend keeping the method default: the label does not read the fold
  count, a hidden per-estimand default would surprise a reader of `TMLEMethod`, and the docs say
  that the study ran 5 folds. The user-guide example passes `n_folds=5`.
- **Q4. Items 6 and 7 change the engine for direct users.** They change the label of an
  unmeasured composition and refuse a declaration under which positivity fails. Recommend
  shipping both here (science.md, "Defects found along the way"); every measured configuration
  keeps its label, and the tests pin that.
- **Q5. `weights_estimated=True`.** A weighted curve already reads `experimental`, and the
  influence curve conditions on the weights as ordinary TMLE's does (`data/weighting.py:122-125`),
  so no `estimated_weight_plugin` status applies. Recommend no change, and one sentence in the
  technical reference.
- **Q6. `summary()` in this part.** `DoseResponseResult` has none today. Recommend adding it
  here: P2 asks that each result be tied to the study description, and the full summary is
  where every other study result prints it. The result does not become a `CausalResult`:
  `contrast` and `ratio` stay absent until X95's contrast part.

## Implementation notes (branch `claude/x123-b`)

- Finding 7 did not need a new check. `TMLE._preflight_fit_configuration` already refuses
  `treatment_support=` or `dose_atoms=` without `policies=` before any learner, so a continuous
  MSM never ignored a declared support. Item 8's MSM helper was dropped. A test witnesses the
  existing refusal on `MSMProjection`, and `msm-projections.md` states it in a row.
- `CrossFitting(stratify_by=...)` other than `"none"` is refused when the group is built (F32),
  for every fit, so it never reaches the curve's gap list. It stays classified there, and the
  docs give the F32 refusal rather than X95 (e).
- `learner_folds` is witnessed through `planned_fits` with the default library (counted
  unfitted), because a user-built Super Learner fixes its own folds.
