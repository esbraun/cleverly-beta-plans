# X89 T2 design note: longitudinal result summaries

Thread T2 ("Longitudinal result summaries"), plans branch `claude/project-thread-nq62h3`, against
cleverly-tmle main 49465d9 (after #477, the T0 summary layer). Scope: X89-plan.md rev 2.2, group C
of sections 3 and 3.1, row T2 of 8.1, steps 8.3. Builds on the shared layer as T0 left it
(X89-T0-design.md) and on what T1 announced it adds (X89-T1-design.md section 2: `SummaryTable.sources`,
`estimates_table(labels=)`, the contract test generalised to objects without `.data`). T2 uses those
from main once T1 merges; if T2 is ready first, T2 adds the same two features with the same names and
signatures and T1 rebases on them.

The rule for every summary below is T0's: statsmodels shape (title, two-column header, estimates
table, numbered warnings then notes, sections only at `detail="full"`), every word from
`_summary.vocabulary`, every estimates table through `estimates_table`, no library internals at
either detail (no digests, fingerprints, seeds, versions, timestamps, run ids, roadmap or row ids,
"fluctuation", "targeting", "iterative", "pooled", "nuisance").

## 1. Objects (plan 3 and 3.1 checked against main 49465d9)

| object | where users meet it | decision | change from plan 3.1 |
| --- | --- | --- | --- |
| `LongitudinalResult` (LTMLE, SDR, IPSI, sequential g-computation, sequential IPW, parametric g-formula; survival, competing risks, repeated outcome, MSM projection, held baseline treatment, rules, policies, tilts, MTPs, repeats, bootstrap) | `study.estimate`, every `*.fit` | Summary | none. Per T1 (1), IPSI, g-computation, IPW and the parametric g-formula only return `LongitudinalResult`, so their facts are T2's |
| `StructuralNestedMeanResult` | `StructuralNestedMean.fit`, `snmm()` | Summary | none |
| `StructuralModelCheck` | `result.check_model()` | Summary | gains `to_frame()` (one row per contrast) so the contract can check its numbers |
| `GFormulaReport` | `result.simulation` | Summary | `describe()` folds into it |
| `SupportReport` | `result.diagnostics.support()` on a point fit with regimes | Summary | |
| `PolicySupport`, `IncrementalSupport` | the values of the dict `support()` returns on a policy or tilt fit | Summary | the dict itself is T3's facade return; unchanged here |
| `RegimeSupport` | `SupportReport.regimes[name]` | Repr (plus a small `summary()`, as T1 does for its Repr objects so contract item 8 can call it) | |
| `MSMRegimenFit` | `result.msm_fits` | Repr (plus small `summary()`) | |
| `StructuralDiagnostics` | `result.diagnostics` field of an SNMM result | Repr (plus small `summary()`) | |
| `HazardBounds` | nowhere public: built inside the hazard fit from `node_bounds=` | none | plan said Summary. It is an internal record; the parent summary prints the declared node bounds under Settings |
| `curve()`, `rmst()`/`rmtl()`, `incidence_total()`, `bootstrap_band` | result methods and field | unchanged returns (frames, `ParameterEstimate`, `BootstrapBand`) | the parent prints the band; `ParameterEstimate.summary()` is T1's |
| `repeat_spread()` | result method | T1's `RepeatSpread` object, through the shared function | no T2 edit (T1 (2)) |
| `LearnedRuleValue` output | `result.extra["learned_rule"]` (`LearnedRuleRecord`) on a point fit | wording only | `LearnedRuleRecord.describe()` keeps its role (T0's base hook prints it under Method details) and is reworded in plain words; no hook edit |
| `LongitudinalConfig.describe()`, `StructuralConfig.describe()`, `GFormulaReport.describe()` | summaries only | Fold | removed; their facts move into the summaries below |
| `FittedTuner.describe()` | no caller in src, tests or docs | Fold | deleted |

No return type changes in T2, so no doc code cell breaks. `summary()` keeps returning a `str`
(the summary object is a `str`), and the `detail=` keyword that T0 put on `LongitudinalResult.summary`
joins the other T2 summaries.

## 2. `LongitudinalResult.summary()`

Built by a new private module `src/cleverly/longitudinal/_summary.py`, called from
`LongitudinalResult.summary`, `__repr__` and `_repr_html_`. It reuses T0's point builders where
they read only fields both result types share: `_bands` (`result.simultaneous`, `result.estimates`),
`_bootstrap` (`result.bootstrap`, each estimate's `bootstrap`), `_warning_notes`, `_listed`,
`_decimals_of`. They stay in `estimators/_point_summary.py` and are imported; T2 does not move them,
so T1's edits there do not conflict.

### 2.1 Title and Method

Title `"Longitudinal estimate ({short})"`. Method names keyed by `config.estimator`:

| estimator | short | Method header value |
| --- | --- | --- |
| `tmle` | LTMLE | longitudinal targeted maximum likelihood (LTMLE) |
| `tmle` with an MSM | LTMLE, working model | longitudinal TMLE of a working model (MSM) |
| `sdr` | SDR | sequentially doubly robust estimator (SDR) |
| `ipsi` | IPSI | incremental propensity score estimator (IPSI) |
| `gcomp` | g-computation | sequential g-computation |
| `ipw` | IPW | inverse probability weighting (IPW), Hajek form / Horvitz-Thompson form |
| `parametric_gformula` | parametric g-formula | parametric g-formula (forward simulation) |

The citations the settings lines carry today ("Kennedy (2019) Algorithm 1", "Diaz, Williams,
Hoffman and Schenck 2023, Section 5.3", "Bang and Robins 2005", "Robins 1986; McGrath et al.
2020") move to the full-detail "Method details" section, in plain sentences.

### 2.2 Header (short detail)

Left column:

| label | value | omitted when |
| --- | --- | --- |
| Question | one row: the row's meaning (2.4); several rows: `"{Y} under each plan; each row is defined below"` (MSM: `"working-model projection of the plan means of {Y}; each row is defined below"`) | never |
| Outcome | end of study: `"{Y} (binary)"`/`"(continuous)"`, at the end of follow-up; survival: `"event at {Y1}, ..., {YT}"` (TimeToEvent: `"{event} by {time}"`); competing: `"{cause}: {cols}; ..."`; repeated: `"{Y1}, ..., {YT}, measured at each time"` | never |
| Treatment | treatment columns; held design: `"{A}, given at baseline"` | never |
| Adjusted for | baseline names, then `"; at later times: {names}"` for time-varying names, capped at 8 names as T0 does | no covariates |
| Method | 2.1 | never |
| Clusters | count, positive-mass clause (T0 wording) | no clusters |
| Weights | T0 wording | unweighted |

Right column:

| label | value | omitted when |
| --- | --- | --- |
| Rows | units, thousands separator | never |
| Time points | `n_times`; with a time grid, `"4 (at 1, 2, 3, 4)"` | never |
| Out-of-fold predictions | `"no"` or `"yes ({V} folds)"` | never |
| Outcome model | learner name (`_summary._learners.learner_name`) of `outcome_learner`; adds `"; {pseudo} for later steps"` when `pseudo_learner` differs and is used; hazard model: `"{name} (hazards)"` | IPW (fits none) |
| Treatment model | learner name, or `"known (declared)"` when every treatment factor is declared known | g-computation (fits none for the estimate) |
| Censoring model | learner name, or known | no censoring columns |
| Probability limits | `"[{low}, {high}]"`, the bound on each cumulative probability of staying on the plan | g-computation; parametric g-formula (the estimate reads no weight) |

Parametric g-formula: Outcome model and Treatment model come from `GFormulaReport.models`
(the outcome and hazard learners); one more fact, `Covariate models`, names the learner of the
time-varying covariate models (`"{learner} for {k} covariates"`). New header labels:
`TREATMENT = "Treatment"`, `COVARIATE_MODELS = "Covariate models"`; `TIME_POINTS` and
`CENSORING_MODEL` already exist.

### 2.3 Tables (short detail)

1. Estimates: `estimates_table(result.estimates, level=1 - alpha_sig)`, so the inference-status
   rule, the star, the support column, the df column and the `no_inference`, `experimental`,
   `spread_scale` and `t_reference` notes are T0's. A per-parameter status (constant node) is a
   starred row there, as on a point fit.
2. "What each row estimates" (kind `other`): row label and meaning (2.4), when the table has more
   than one row.
3. "What each plan assigns" (kind `other`): plan, plain plan words (2.5), units in the plan to the
   end, largest weight, effective sample size. One row per plan, from the deepest fit of each plan
   (the rule the current summary states: a horizon-k fit stops at k). Competing causes share the
   row when their numbers agree, as today; a cause whose numbers differ gets its own row
   `"{plan} ({cause})"`. With repeats the numbers are draw 1's, and the title says so:
   "What each plan assigns (split 1 of 3)". Column labels: `plan`, `assigns`,
   `in the plan to the end`, `largest weight`, `effective sample size`. Parametric g-formula:
   the count reads "in the data" (the simulation does not need followers), so the column label
   becomes `followed in the data`.
4. "Simultaneous 95% bands": T0's `_bands`.
5. "Bootstrap (...)": T0's `_bootstrap`.
6. "Bootstrap sup-t bands" (kind `other`): row and band, when `bootstrap_band` is set.
7. MSM: no extra table; the working model is in the row meanings and the `working_model` note.

### 2.4 Row meanings

From `parameter_index[name] = (regimen or "a vs b", cause, horizon)` and the name's prefix.
`{at}` is `" at time {t}"` (grid time when a grid exists, else node index); omitted for an
end-of-study fit. Vocabulary map `LONGITUDINAL_MEANINGS`:

| prefix | meaning |
| --- | --- |
| `ey_regimen` | `"mean {Y}{at} if every unit followed plan {d}"` (repeated: `"mean {Y_t}..."`) |
| `ate_regimen` | `"mean {Y}{at} if every unit followed {d}, minus the mean if every unit followed {r}"`; survival: `"risk of the event by time {t} under {d}, minus the risk under {r}"`; competing: `"... of {cause} ..."` |
| `risk_regimen` | `"probability of the event by time {t} if every unit followed {d}"` |
| `survival_regimen` | `"probability of no event by time {t} if every unit followed {d}"` |
| `cif_regimen` | `"probability of {cause} by time {t} if every unit followed {d}, with the other causes competing"` |
| `rr_regimen` | ratio form of `ate_regimen` |
| `rmst_regimen`, `rmtl_regimen` | `"mean event-free time up to time {t} under {d}"`, `"mean time lost to {cause} up to time {t} under {d}"` (node units, as the user guide states) |
| `msm_regimen` | `"coefficient of {term} in the working model of the plan means"` |

The single-row Question uses the same map (an `ate` row reads `"average effect on {Y} of plan
{d} instead of {r}"`). A name the map does not know prints itself, so a new parameter never
prints a wrong meaning.

### 2.5 Plain plan words

Per node, then joined: a constant `"{A_t} = {v}"`; a rule `"a declared rule"` (with the
function's name when it has one: `"rule responds"`); a known policy `"a known random draw"`
(`"policy marker"`); an odds tilt `"odds of treatment times {delta}"`; an MTP `describe_policy`
text. Runs of equal nodes collapse: `"A = 1 at every time"`, `"A1 = 1, then a declared rule"`.
A held design: `"A = 1 from baseline"`. The natural course tilt reads `"treatment as it
happened"`. This replaces `describe_plan`'s `1/d/q:/o:` code in the summary; `describe_plan`
stays for its other callers (refusal texts, replay). The assigned-arms digest is never printed.

### 2.6 Notes (short detail): triggers and wording

T0's codes and texts are reused where the condition is the same. New codes are marked new.

| code | kind | trigger | text |
| --- | --- | --- | --- |
| `no_inference`, `experimental`, `spread_scale`, `t_reference` | as T0 | from `estimates_table` | T0's |
| `in_sample_flexible` | warning | `n_folds <= 1`, some estimate supplies inference, and a learner the estimate reads is not in `PARAMETRIC_LEARNERS` (outcome; pseudo when used; treatment unless every treatment factor is known; censoring when censoring exists and is not known; g-formula: every model in `GFormulaReport.models` with `stacked=True`) | new template `in_sample_flexible_longitudinal`: "The models were fitted and evaluated on the same rows. With flexible learners this can make the interval too narrow; n_folds=2 or more gives out-of-fold predictions." |
| `weights_capped` | note (warning when a recorded warning says the same, T0's `RESTATED_WARNINGS` rule) | the largest share of units whose cumulative probability the lower limit raised is above 0 for some plan (`_max_truncated`) | new template `weights_capped_cumulative`: "cleverly raised the estimated probability of staying on plan {plan} to at least {low} for {share} of its units at time {t}." one sentence per plan with a positive share, then T0's `weights_capped_effect` sentence |
| `weighted_population` | note | weighted data | T0's |
| `repeated_splits` | note | `n_repeats > 1` | T0's (its "combined one at a time" sentence is the coordinatewise-median fact the current summary states) |
| `simultaneous_bands`, `bootstrap_diagnostic`, `bootstrap_experimental` | note | T0's builders | T0's |
| `bootstrap_bands` (new) | note | `bootstrap_band` set | "The bootstrap bands cover all {count} rows at once with {level} probability; they come from {replicates} resamples." plus T0's `bands_experimental` sentence when the band is experimental |
| `model_based_interval` (new) | note | g-computation, IPW or the parametric g-formula, and some estimate supplies inference | g-computation: "The interval holds only if every outcome model is correctly specified. Under a wrong model it covers the limit of that model, not the plan mean. LTMLE and SDR stay consistent when either all outcome models or all treatment and censoring models are right." IPW: same with "treatment and censoring model". Parametric g-formula: "The interval holds only if every covariate, outcome and treatment-free model the simulation reads is correctly specified, and it includes the simulation error." |
| `working_model` (new) | note | MSM fit | "Each coefficient comes from projecting the plan means onto the working model {terms} ({link} link). The coefficients are defined whether or not that model holds, and they are its causal coefficients only when it does." |
| `isotonic_moves` (new) | note | `config.isotonic` and `isotonic_moves` not empty | "cleverly made each curve non-decreasing, which moved {count} levels ({names}). The standard errors are unchanged; an interval at a moved level is valid only where the true curve strictly increases." |
| `stopping_rule` | note | a declared stopping rule | T0's wording and computation (largest score over std. error over the inferential rows, coverage bound from `wald_coverage_bound`) |
| `score_unsolved` | warning | `not result.converged` | new template `score_unsolved_longitudinal`: "At some time the fit did not solve its estimating equation within tolerance{in_split}, so the {spread} may be wrong. result.diagnostics.score_equations() gives each time." Under a declared rule the misses are named in plain words: "under the declared stopping rule the fit at {where} stopped at {ratio} times its threshold" ("the hazard update of every horizon", "{row} at time {t}") |
| `fit_warning_*` | warning | `result.fit_warnings` | T0's `_warning_notes` |

Not notes: the rule-follower caveat ("a rule's followers depend on the covariates, so the counts
describe this sample") goes to Settings; the odds-tilt definition goes to the plan words and
Method details; the Monte Carlo share goes to Settings (the fit's own warning above 10% becomes
`fit_warning_monte_carlo`).

### 2.7 Full detail

- "Assumptions": with an identified effect, `ASSUMPTIONS_LEAD` with its functional, then each
  `identification.assumptions` item on its own line (today they print on one 330-character line),
  interpretations and model restrictions as T0 does. Without one (a direct `LTMLE(...).fit`), a
  vocabulary tuple `LONGITUDINAL_ASSUMPTIONS` (consistency, no interference, sequential
  exchangeability given the recorded history, sequential positivity for treatment and remaining
  under observation), and for IPSI the tilt's positivity and dropout conditions. No sensitivity
  pointer (no longitudinal omitted-confounding operation exists; the capability table is read and
  the line prints only if it reports one).
- "Settings": probability limits and what they bound (the cumulative treatment-and-censoring
  probability; SDR the partial path; IPSI censoring and non-tilt treatment, the tilt factor
  unbounded) and whether they are the default; outcome range kept (`q_bounds`); declared node
  bounds; known factors (no limit moved one); folds; survival curve construction in plain words
  ("one regression sequence per horizon" or "from cause-specific hazards, one update for every
  horizon / each horizon updated on its own"); isotonic projection on or off; held treatment; the
  time grid; the long-panel line (`PanelLayout.describe()`, kept as a builder); the IPW
  normalisation; policy nodes resolved as rules; the rule-follower caveat; the hazard update
  record ("the hazard update took {k} steps over {p} rows and converged; largest relative score
  {s}") and the hazard node clipping share; the reason there is no simultaneous band
  (`NO_SIMULTANEOUS_BANDS`, `NO_T_REFERENCE_BANDS`, `NO_ISOTONIC_REPEAT_BANDS`); the t-reference
  rule (`T_REFERENCE_NOTE`); the per-row split spread with repeats; the parametric g-formula
  simulation (draws for the estimate and derivatives, covariate models, the draw-order caveat, the
  Monte Carlo share, the model reliance, the dose support rows); the experimental reasons
  (`plain_support_reason`).
- "Method details": the estimator's construction in one or two plain sentences with its citation.
- "Study description": T0's `_study` (protocol fields or "No study protocol was recorded.").

Never printed: data and fold digests, the assigned-arms digest, cleverly version, timestamps,
`random_state`, the multiplier seed, the simulation seed and stream numbers, `run_id`.

### 2.8 Repr and HTML

`repr(result)` through `short_repr`: `LongitudinalResult(ate_regimen[never vs always]=-0.337,
95% CI [-0.401, -0.274], n=2000, method=LTMLE)`, then `+{k} more`, `(no interval)` and
`experimental` as T0's `point_repr`. `_repr_html_` returns `summary().as_html()`; it computes
nothing new (every field is stored at fit time; `_max_truncated` reads stored arrays).

## 3. `StructuralNestedMeanResult.summary()`

Title "Structural blip estimates (SNMM)". Header: Question "effect of each treatment time on {Y}
under the blip model, and the plan means it implies"; Outcome; Treatment; Adjusted for; Method
"linear structural nested mean model (SNMM)"; Clusters, Weights; Rows; Time points; Out-of-fold
predictions; Outcome model; Treatment model. Tables: the estimates table (blip rows, `ey_reference`,
plan levels and contrasts); "What each row estimates" (a blip row: "change in {Y} per unit of
{A_t} = {level} at time {t}, for the feature {feature}"; `ey_reference`: "mean {Y} if every unit
had the reference level at every time"); "Blip features" (kind `other`: time, treatment, features,
coded levels). Notes: `structural_model` (new, note, always): "The intervals hold under the linear
structural nested mean model with the blip features declared for each time. A blip that depends on
an undeclared earlier treatment or covariate makes the coefficients answer a different question.
result.check_model() compares the plan contrasts with LTMLE."; T0's estimates notes,
`simultaneous_bands`, `weighted_population`, `in_sample_flexible_longitudinal` (in-sample with a
flexible learner), `fit_warning_*`. Full: Assumptions (sequential exchangeability, positivity, the
model), Settings (folds, outcome family in words, "smallest standardised eigenvalue of the
estimating equation's derivative {x}: near zero means the blip coefficients are close to
unidentified", "share of rows with a treatment probability within {margin} of 0 or 1: {share}",
no-band reasons, clusters with positive mass), Study description. `StructuralConfig.describe()`
folds in.

## 4. `StructuralModelCheck.summary()`

A check, so it carries a `reading`. Title "Structural model check". Header: Question "do the
model's contrasts agree with LTMLE on the same rows?"; Contrasts (count); Fold splits; Test
"joint Wald statistic, F reference with {df} and {df2} degrees of freedom" (chi-squared when the
covariance df is infinite). Table (kind `other`, `sources` from the new `to_frame()`): contrast,
`structural`, `LTMLE`, `difference`, `std. error of difference`. Second table "Joint test":
statistic, contrasts, covariance df, p-value. Reading: tested: "A small p-value says the model fails
for these contrasts; a large one does not confirm the model." untested: "No test: {reason}".
Notes: `experimental` (from the check's support: "No validation study covers this check for this
kind of fit, so cleverly marks it experimental."), `repeated_splits`-like `check_splits` (new,
note, `n_splits > 1`): "Each number is the mean over {k} fold splits, the first of them the fit's
own." `to_frame()` columns: `contrast`, `structural`, `nonparametric`, `difference`, `std_err`.

## 5. `GFormulaReport.summary()`

Title "Simulation report (parametric g-formula)". Header: Draws per unit (estimate),
Draws per unit (derivatives), Models (count), All models parametric (yes/no). Tables: "Models"
(model, role, response, learner, rows, read by the estimate); "Share of variance from the
simulation" (row, share), the estimates the result reports; "Dose support" (plan, column, dose or
"rule-set", share of simulated histories off support, share of observed doses in the window), when
the fit has a continuous dose. Notes: `draw_order` (new, note, when covariate models exist): "The
draw order of the covariates within a time defines the models, so at most one order is correctly
specified in general."; `simulation_share` (new, note, max share above 0.1, from the constant the
fit warns at): "The simulation contributes up to {share} of the variance ({name}); raise n_draws
to lower it."; `model_reliance` (new, note) with the stored statement. No seed, no stream numbers.
`describe()` is removed.

## 6. Support reports

- `SupportReport.summary()`: title "Overlap of each regime". Header: Rows, Regimes, Least
  supported (the worst regime). Table (sources from `to_frame()`): regime, smallest treatment
  probability, largest weight ratio, effective sample size of the ratios, score load
  (effective rows), rows with no support. Notes: `two_mechanisms` (new, note, always): "The first
  three columns read the estimated treatment model before any limit; the score load reads the
  limited model the fit used, counted as effectively contributing rows." `unsupported_rows` (new,
  warning, some `unsupported > 0`): "{regime} assigns {k} rows to an arm whose estimated
  probability is exactly zero, so the effect is not identified for those rows." Full detail adds
  "How to read" lines (the ratio quantiles, the tail mass at each threshold).
- `PolicySupport.summary()`: title "Overlap of policy {name}". Header: Policy (the
  `describe_policy` text), Rows moved, Rows held by the cap, Smallest density at an observed dose
  (or "not measured: the classifier fits no density"). Table: the ratio (or weight) quantiles
  and maximum, effective sample size and its share, the mean ratio overall and per fold. Notes:
  `mean_ratio` (new, note, always): "Under the true density the mean ratio equals the probability
  that the shifted dose stays in the conditional support, which is 1 when the policy preserves
  support; in a sample it also moves with sampling and density error." `unsupported_rows` with the
  policy wording ("estimated zero density at the assigned dose; this flags the density model, it
  does not prove the effect is unidentified"), `outside_declared_support` when positive.
  Full: atom masses, score load.
- `IncrementalSupport.summary()`: title "Overlap of tilt {name}". Header: Factors, Bound on the
  weight `"[{low}, {high}], whatever the treatment model"`, Smallest treatment probability. Table:
  largest weight, effective sample size, share of n, score load. Note `tilt_bound` (new, note,
  always): "An odds tilt keeps each weight inside the bound, so it needs no treatment probability
  away from 0 or 1; the smallest probability is shown for comparison with a fit on fixed arms."
- Reprs: `SupportReport(regimes=2, least supported=never, min g=0.031)`,
  `RegimeSupport(never, min g=0.031, effective n=345)`, `PolicySupport(shift, max ratio=4.2,
  ESS=210)`, `IncrementalSupport(odds x2, max=3.0, ESS=219)`. A small `summary()` on
  `RegimeSupport`, `MSMRegimenFit` and `StructuralDiagnostics` (one table each, no notes) so
  contract item 8 can reach them.

The score-load cell text keeps `format_score_load(style="cell")`; its wording is checked for
internal terms and reworded in place if it fails.

## 7. Vocabulary additions (in T2's PR, each with a fixture or literal check)

Header labels `TREATMENT`, `COVARIATE_MODELS`, `CONTRASTS`, `FOLD_SPLITS`, `TEST`, `DRAWS`,
`DERIVATIVE_DRAWS`, `MODELS`, `ALL_PARAMETRIC`, `REGIMES`, `LEAST_SUPPORTED`, `POLICY`, `MOVED`,
`CAPPED`, `SMALLEST_DENSITY`, `FACTORS`, `WEIGHT_BOUND`, `SMALLEST_PROBABILITY`; method maps
`LONGITUDINAL_METHOD_NAMES`, `LONGITUDINAL_SHORT_NAMES`; `LONGITUDINAL_TITLE`;
`LONGITUDINAL_MEANINGS`; `LONGITUDINAL_ASSUMPTIONS`; plan-word templates; note codes
`bootstrap_bands`, `model_based_interval`, `working_model`, `isotonic_moves`, `structural_model`,
`check_splits`, `draw_order`, `simulation_share`, `model_reliance`, `two_mechanisms`,
`unsupported_rows`, `outside_declared_support`, `mean_ratio`, `tilt_bound`, and templates
`in_sample_flexible_longitudinal`, `weights_capped_cumulative`, `score_unsolved_longitudinal`,
`score_rule_unmet_longitudinal`. Added at the end of each mapping so a parallel thread's additions
conflict only textually.

## 8. Tests

- `tests/unit/summary_fixtures/longitudinal.py`, compact (n = 300 or less) with linear and logistic
  learners or `GLM`: LTMLE contrast (cross-fitted), LTMLE means with bands, in-sample LTMLE with a
  flexible learner (`in_sample_flexible`), dynamic rule, known stochastic policy, SDR, IPSI (tilt,
  experimental), g-computation and IPW (`model_based_interval`, both forms), parametric g-formula
  (Monte Carlo share, draw order), survival curve, competing risks, repeated outcome, TimeToEvent
  hazard one-step fit, isotonic projection that moves a level (a constructed fit or a literal
  check if no compact sample moves one), repeats, bootstrap with BCa and sup-t band, MSM working
  model, clustered and weighted fit (`t_reference`, `weighted_population`), a constant-node row
  (starred), a fit with `<script>` and `&` in column and plan names, SNMM, its model check, the
  g-formula report, a regime `SupportReport`, a `PolicySupport`, an `IncrementalSupport`.
  Every T2 note code fires on a fixture or a literal check (`test_every_t2_note_fires`).
- Contract test: T3 generalises it first (`summary_fixtures.Case(build, names=(), fidelity=None)`;
  a non-estimates fixture supplies its own fidelity checker) and T1 adds `sources`. T2 uses `Case`:
  each longitudinal fixture passes its user names (outcome, treatment, baseline, time-varying,
  censoring, event and cause names, plan labels, levels, cluster and weight names) through
  `names=`, and the support reports, the model check and the g-formula report pass a fidelity
  checker that compares each printed number with `to_frame()` or the record's field. If T2 is
  ready before T3 merges, T2 adds `Case` with exactly that shape, and the second to merge
  rebases.
- `tests/unit/test_longitudinal_summary.py`: structured-field tests with positive witnesses: the
  header facts per variant equal the data (`Rows`, `Time points`, the learner names); the plan
  table equals `fits` (units in the plan, `max_weight`, `effective_n`); each note fires exactly
  when its trigger holds (each negative beside a positive); the plan words for constant, rule,
  policy, tilt, MTP and held plans; no digest, seed or version at either detail (a mutation control
  that adds the plan digest to Settings fails it); the row meanings of every prefix in 2.4; the
  model check's reading for tested and untested checks.
- Old-text asserts move to structured facts (header value, cell, note code, section line), each
  negative with a positive witness in the same test. The repeats golden
  (`tests/unit/_longitudinal_repeats_golden.py`, `describe` texts from 300df99) stays as it is: the
  old `LongitudinalConfig.describe()` formatter moves into `_longitudinal_repeats_support.py` as a
  test-local function, so the golden still witnesses that `repeats=1` records the same config
  fields; the summary's own facts are checked by the new tests. No validation test is weakened, no
  study, threshold, seed or artifact changes.
- Slow notebook tests are not needed (no return type changes). Notebook outputs that print a
  longitudinal summary go stale until T6 re-executes them, as for T0.

## 9. Docs

T6 owns notebook re-execution and the reader review. T2 fixes prose that its change makes false,
in the pages that state a longitudinal summary line: `docs/user-guide/longitudinal.md` ("adds a
`long panel:` line", "prints `[experimental]`", "prints `bootstrap sd`", "a `support` column and
the reason"), and the technical-reference pages that quote a removed line, each to the new place of
the fact (Settings line, support cell, note). Prose ledger per CLAUDE.md for each changed page.

## 10. Design review (Opus medium) and what changed

Verdict: approve with changes. Every MAJOR finding is taken; the MINOR ones are taken unless
listed otherwise.

- M1: `weights_capped` fires only for LTMLE, SDR, IPSI and IPW. G-computation and the g-formula
  print no weight columns in the plan table and no Treatment or Censoring model fact.
- M2: SDR and IPSI read `step.bound_binding` ("the probability limits moved {share} of the
  followed paths of plan {plan} that start at time {t}"). The others read the cumulative share,
  worded "limited ... to [{low}, {high}] for {share} of the units still following it then". The
  largest share over every split, with ", in one split" on a repeated fit. The fit's
  "Cumulative mechanism truncation exceeded" warning is restated by the note.
- M3: "so the estimate and its interval may be off".
- M4, M5 (SNMM wording), M6 (g-formula models), M7 (IPW with known factors), M10, M11: as the
  review says. `outside_declared_support` is dropped.
- M8: `two_mechanisms`, `mean_ratio` and `tilt_bound` become "How to read" lines in the full
  detail of the support reports, not notes.
- M9: the score-load cell is built in T2's code from the load row, as two numbers; no edit to
  `data/weighting.py`.
- Minor 7: the meanings drop `rr`, `survival`, `rmst` and `rmtl`, which never appear in
  `result.estimates`. Censoring and competing causes are stated once, in the header (Censoring:
  "{C}; each plan keeps every unit observed", Outcome: "... (competing causes)"), not in every
  row meaning.
- Minor 9: "Units" on a long-panel fit. Minor 10: Out-of-fold predictions reads "{V} folds" as
  T0's does; the repeats note says how splits combine.
- Shared layer, two small changes found while probing: `without_roadmap` also removes
  "(roadmap X20)" and "(roadmap X57 part d)"; the table renderer wraps a long row name (at
  spaces and after `[`, keeping "@ t=2" whole) when the table would pass the width, and the
  estimates table drops its support column when every row of several is experimental (the note
  then says "every row").

## 11. Two PRs

PR A: `LongitudinalResult` (sections 2, 7, 8 and 9 for it), `LongitudinalConfig.describe` folded
(its byte-for-byte copy moves to `tests/unit/_longitudinal_repeats_support.py` for the golden and
the configuration tests), `FittedTuner.describe` deleted. PR B: sections 3 to 6, with
`StructuralConfig.describe` and `GFormulaReport.describe` folded and `LearnedRuleRecord.describe`
reworded.
