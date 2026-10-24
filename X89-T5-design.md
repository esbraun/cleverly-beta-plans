# X89 T5 design note: study setup and simulation summaries

Revision 2, 2026-10-24 (review in X89-T5-design-review.md: REVISE, 22 findings; handling in
section 12, which governs where it differs from sections 1 to 11). Thread T5 ("Study setup summaries"), plans branch `claude/project-thread-6b6pte`, against
cleverly-tmle main 49465d9c (after #477). Scope: X89-plan.md rev 2.2 groups A and G, plan 8.1 row
T5, 8.2, 8.3 steps 2 to 4; built on T0's layer (X89-T0-design.md, sections 1 to 4 and 13). No
studies. Files T5 owns (plan 8.1): `study.py` (except `LearnedRuleValue` output and the T0
signature change), `methods.py` (`MethodAvailability`, `available_methods`), `protocol.py`,
`provenance.py`, `learners/crossfit.py`, `data/causal_data.py`, `longitudinal/data.py`,
`validation/simulation.py`, `utils/phases.py`, `tests/unit/summary_fixtures/setup.py`.

## 1. Inventory check (plan 3 and 3.1 against main 49465d9c)

| object | today | decision |
| --- | --- | --- |
| `CausalStudy` | default `<object at 0x...>` repr, no summary | Summary |
| `IdentifiedEffect` | `summary()` a string of 9+ lines with notation, nuisance names and `identified by explicit-adjustment`; generated repr of 1,237 characters | Summary |
| `IdentifiedEffect.summary_lines()` | facts for result summaries; one src caller left, `longitudinal/estimator.py:3366` (T2) | Fold (section 7) |
| `available_methods()` | bare tuple of `MethodAvailability` | Object: `MethodAvailabilities(tuple)` with `summary()`, `to_frame()` |
| `MethodAvailability` | generated repr, which embeds the whole `Refusal` | Repr |
| `StudyProtocol` | generated repr; `summary_lines()` with the fingerprint line | Summary; `summary_lines()` stays an internal builder (T0's `_point_summary._study` and `protocol_summary_lines` read `[1:]`) |
| `Provenance` | generated repr | Repr; `describe()` stays an internal builder (T2's two callers) |
| `CausalData`, `LongitudinalData` | hand-written repr, unbounded length | Repr |
| `SplitPlan` | hand-written repr, 110+ characters with two digests | Repr |
| `CrossFitPlan` | generated repr | **Unchanged**: a configuration dataclass (plan 6.7 keeps the generated repr, which the assessment cache keys by); its `describe()` is read by `TMLEConfig.describe()` |
| `StudyResult` | `summary()` string with `VERDICT:`; repr is the whole summary | Summary |
| `EstimandSummary` | generated repr prints four arrays of every replicate | Repr |
| `PhaseProfile` | `summary()` hand-formatted table; generated repr | Summary |
| `CausalResult` (Protocol) | `summary(*, detail) -> str` | annotation becomes `Summary` (a `str`, so implementers stay valid) |
| `Replayability` | in `assessment.py` | **T3**: plan 3.1 lists it in group A, but 8.1 gives `assessment.py` (report classes, `Replayability`) to T3. T5 leaves it |

New objects since b276350: none in T5's files.

**Repr-only objects get no `_repr_html_`.** Plan 3.1 says "one-line repr and notebook HTML". A
Repr object has no summary to render, so a notebook shows its one-line repr, which is the
statsmodels behaviour for component records. Giving `Provenance` an HTML table would print
exactly the internals Eric excluded from summaries. Raised for the review (R1).

## 2. Shared helpers and vocabulary

A new private module `cleverly/_summary/_data.py` (T5) holds the data-level header facts that
read a `CausalData` or `LongitudinalData` directly: outcome kind and observed share, treatment
name and kind, treated or arm shares, adjustment list with the 8 / 6-and-more rule, rows,
clusters, weights. T0's `_point_summary` keeps its own result-level copies; T1 can switch to
these helpers later without a change of text (they return the same strings; a test pins the
equality on the canonical point fixture so the two cannot drift).

`vocabulary.py` additions (one block, appended after T0's entries, with tests):

- Header labels: `DESIGN = "Design"`, `TREATMENT = "Treatment"`, `BASELINE = "Baseline"`,
  `CENSORING = "Censoring"`, `STRATA = "Strata"`, `INTERMEDIATE = "Held fixed"`,
  `PROTOCOL = "Study protocol"`, `IDENTIFIED_BY = "Identified by"`, `METHODS_AVAILABLE =
  "Methods available"`, `POPULATION = "Population"`, `ELIGIBILITY = "Eligibility"`,
  `TIME_ZERO = "Time zero"`, `INTERFERENCE_UNIT = "Interference unit"`, `REPLICATIONS =
  "Replications"`, `ROWS_PER_REPLICATION = "Rows per replication"`, `COVERAGE_LEVEL =
  "Interval level"`, `TOTAL_TIME = "Total time"`, `ACCOUNTED = "Accounted for"`. All join
  `HEADER_LABELS`.
- Design words, keyed by design class: `PointTreatment` "one treatment decision",
  `LongitudinalTreatment` "treatment at {T} times", `TimeToEvent` "time to an event, {T} time
  points", `LongPanel` "one row per unit and time, {T} times".
- Method names: entries for `sdr`, `ipsi`, `gcomp`, `ipw`, `parametric_gformula`,
  `riesz_tmle`, `ep` in `METHOD_NAMES` (T1 adds the same keys for its summary titles; whichever
  PR merges second keeps one entry per key, and I tell T1 the wording now):
  `sdr` "sequentially doubly robust regression (SDR)", `ipsi` "incremental propensity score
  intervention (IPSI)", `gcomp` "sequential g-computation", `ipw` "sequential inverse
  probability weighting", `parametric_gformula` "parametric g-formula", `riesz_tmle` "TMLE with
  a learned Riesz representer", `ep` "efficient plug-in learner".
- Provider words: `explicit-adjustment` on a point design "adjustment for measured
  covariates", on a longitudinal design "adjustment for the recorded history at each time".
- Condition plain words (section 4), keyed by the statement's label prefix.
- Note codes and texts (sections 3 to 6).

## 3. `CausalStudy.summary(detail="short" | "full")` and repr

Title "Study design". Header (each omitted when it does not apply):

| label | value |
| --- | --- |
| Design | the design word (2) |
| Rows | count |
| Outcome | `{Y} (binary)` / `(continuous)`, plus `; k of n observed` with missing outcomes; longitudinal survival: `{Y1}, ..., {YT} (event by each time)` |
| Treatment | name(s) and kind: `A (levels 0, 1)`, `A (levels a, b, c)`, `A (continuous dose)`, `A (vector: D, K)`; longitudinal: `A1, A2` |
| Treated share / Arm shares / Dose | point designs, as T0 |
| Adjusted for / Baseline | point: covariate sources; longitudinal: baseline names |
| Time points | longitudinal: `T` |
| Censoring | longitudinal with censoring: `C1, C2; {share} remain observed to the end` |
| Treatment model | `known (declared)` with declared probabilities; `randomized (declared)` with `randomized=True` |
| Clusters, Strata, Weights, Held fixed | when declared |
| Study protocol | `recorded` or `none` |

Table "Columns by role" (`kind="other"`): role and its columns (the last column wraps):
outcome, treatment, adjusted for, missingness indicator, intermediate, weights, clusters,
strata; longitudinal: baseline, `time-varying at {node}` per node with columns, censoring,
outcome per time.

Notes: one `fit_warning_<category>` note per category of `data.validation_warnings`, with a new
template `data_warning`: "When cleverly read the data it warned: {messages}" (quoted messages
and the 3-message cap as T0's fit-warning notes). These are the warnings a fit later shows; the
study shows them before any fit.

Full detail adds "Study description": the protocol fields (`protocol_summary_lines`), or "No
study protocol was recorded."

Repr: `CausalStudy(one treatment decision, n=400, outcome=Y, treatment=A, covariates=4)`;
longitudinal `CausalStudy(treatment at 2 times, n=300, outcome=Y, treatments=2)`. `_repr_html_`
renders the summary.

## 4. `IdentifiedEffect.summary(detail=...)` and repr

Title "Causal question ({short})", `short` the estimand name (`ate`, `ate_regime`).

Header: Question (point arm targets: T0's `QUESTION_PHRASES` filled from the functional's
outcome, treatment, value and reference; several comparison levels: `v` is "each other level";
every other axis: the estimand's `definition`), Outcome, Treatment, Adjusted for (point) or
Baseline plus "and the recorded history at each time" (longitudinal), Identified by (provider
words), Rows, Methods available (`k of m`).

Table 1 "Conditions" (`kind="other"`), one row per identification assumption, three columns:
`condition` (a plain name), `checkable` and `what it says` (wraps). For the recurring families
the plain name and sentence come from the vocabulary, matched by the statement's label prefix:

| prefix | name | what it says | checkable |
| --- | --- | --- | --- |
| `consistency:` | consistency | Each unit's observed outcome is the outcome it would have had under the treatment it received, so there is one version of each treatment. (longitudinal: "under the regimen it followed") | no |
| `no interference:` | no interference | One unit's treatment does not change another unit's outcome. | no |
| `no unmeasured confounding:` | no unmeasured confounding | Within groups of units that share the adjusted-for values, treatment is as good as randomly assigned: no other cause of both {A} and {Y} is left out. | no |
| `positivity:` | positivity | Every group of units that share the adjusted-for values had some chance of each compared treatment level. | partly |
| `sequential exchangeability` | sequential exchangeability | At each time, among units with the same recorded history, treatment is as good as randomly assigned. | no |
| `sequential positivity` | sequential positivity | At each time, units with each recorded history had some chance of following each compared regimen and of staying under observation. | partly |

Every other statement (the policy, tilt, learned-rule, missing-data and MSM conditions; 32 of the
38 statements in the package today) prints verbatim as its own "what it says", with the text
before its first colon (or its first clause) as the name and `-` as checkable: these are
conditions on the declared intervention or on a model, and their wording is the
statistician's. The full detail prints every statement verbatim, so the plain sentence never
replaces the exact one. A statement whose prefix contains "no positivity" never matches the
positivity row.

Table 2 "Methods" (`kind="other"`): `method` (the `estimate(method=...)` name), `available`
(`yes`/`no`), `name` (plain method name, wraps).

Notes (each only when its trigger holds):

| code | kind | trigger | text |
| --- | --- | --- | --- |
| `checkable` | note | a condition is marked partly | "No condition can be confirmed from the data. A condition marked partly can show a failure in the data: after a fit, result.diagnostics.support() shows where the estimated treatment probabilities come close to 0 or 1." (wording checked against the longitudinal capability in implementation; if `support()` is not offered on a longitudinal fit the note names the operation the fit does offer) |
| `model_restriction` | note | `identification.model_restrictions` is not empty | "The design restricts the model of the data: {restrictions} The question is unchanged; the interval of a fit is claimed only under this restriction." |
| `several_readings` | note | `identification.interpretations` is not empty | "The question has {k} causal readings, each resting on its own condition; the full summary states each." |
| `unbound_effect` | warning | the effect has no bound study | "This question is not bound to data, so it cannot be estimated, and the methods table reads the question alone." |
| `no_method` | warning | no method is available | "No method fits this question; the full summary says why each one does not." |

Full detail adds: "Assumptions" (T0's lead "The estimate equals {functional} when these hold:",
each statement verbatim, each reading as "{label}: {meaning} (needs ...)", each model
restriction), "Why a method is unavailable" (one line per unavailable method: "{method}: {reason}"
with `without_roadmap` applied), "Study description".

No nuisance names (`outcome_regression`, `treatment_mechanism`) print at either detail: "nuisance"
is an internal term, and the Methods table says what will be fitted only through the method.

Repr: `IdentifiedEffect(ate of A on Y, methods=4 of 11)`. The dataclass keeps `repr=False` on
`_study`; the generated repr is replaced (the effect is not a configuration object and never an
assessment cache argument; checked by grep in implementation).

## 5. `available_methods()`: `MethodAvailabilities` and `MethodAvailability`

`MethodAvailabilities(tuple)`: iteration, indexing, `len`, `==` with a tuple and every existing
test call keep working. It holds the records and an optional plain question (set by
`available_methods()` from the effect). `summary()`: title "Estimation methods", header
Question (when known) and Methods available `k of m`, the Methods table of section 4, the
`no_method` note, full detail "Why a method is unavailable". `to_frame()`: columns `method`,
`available`, `reason_code`, `reason` (raw text). Repr: `MethodAvailabilities(available: tmle,
adaptive_iptw, collaborative_tmle, drtmle; 7 not)`, cut at 100.

`MethodAvailability` repr: `MethodAvailability(tmle, available)` or `MethodAvailability(sdr,
unavailable: {reason code})`.

Docs cells that read the return (grep `available_methods()` in `docs/`): all iterate, index or
read `.name`/`.available`; none call a tuple-only method other than iteration. The slow notebook
test runs for each notebook stem that calls it (implementation step).

## 6. Other objects

**`StudyProtocol.summary(detail=...)`**: title "Study protocol"; header Population, Time zero,
Outcome, Horizon, Interference unit; table "Treatment strategies" (`strategy`, `version`);
table "Eligibility" (`criterion` numbered `1`, `2`, ...; the text wraps). Full detail adds
sections "Intercurrent events" and "Rationale for the assumptions". No schema version, no
fingerprint. Repr `StudyProtocol(population=..., outcome=..., horizon=...)` cut at 100, and a
`_cache_token()` returning the fingerprint, so the shorter repr never merges two records in a
cache key. `_repr_html_` renders the summary.

**`Provenance`** repr: `Provenance(n=300, cleverly 0.1.6, created 2026-10-24T19:40:00+00:00)`.
The record's purpose is the bookkeeping, so its repr may name it; it is not a summary.

**`CausalData`** repr: `CausalData(n=400, outcome=Y (continuous), treatment=A, covariates=4,
P(A=1)=0.472)`, the existing facts through `short_repr`; **`LongitudinalData`**
`LongitudinalData(n=300, times=2, outcome=Y (binary), baseline=2, uncensored=0.843)`. Both drop
`pragma: no cover` and get tests.

**`SplitPlan`** repr: `SplitPlan(n=120, folds=4, repeats=1, generator=cleverly.random_partition/1,
fingerprint={16 hex})` with `bound` appended when a source digest is set (the source digest
itself no longer prints, keeping the line under 100). A `_cache_token()` returns `(fingerprint,
source_fingerprint, generators)`. `test_split_plan.py`'s two repr tests change to the new line.

**`StudyResult.summary(detail=...)`**: title "Simulation study: {label}". Header Rows per
replication, Replications (`200`, or `200 (3 failed)`), Interval level (`95%`). Table
(`kind="other"`): `estimand`, `truth`, `mean`, `bias`, `MC SD` (spread of the estimates),
`mean SE` (mean reported spread; label from `spread_name` through `SPREAD_LABELS`, so a
diagnostic study prints `mean plug-in SE (diagnostic)`), `SE ratio`, `{level} coverage`,
`rejection rate`; numbers at 4 decimals, ratios and rates at 3. Reading: the plain verdict,
"Coverage and bias are consistent with a correctly working estimator." or the failure
sentences (`verdict()` returns the same sentences without the `VERDICT:` prefix). Notes:
`failed_replications` (warning: "{k} of {n} replications raised an error and are left out; the
full summary lists the errors."), `measures_diagnostic` (warning: today's diagnostic sentence in
plain words), `mixed_statuses` (note, per estimand), `experimental` (note, T0's code, text "At
least one replicate's estimate of {names} has no validation study behind its kind of fit.").
Full detail adds "Per estimand" (root-n bias, bias SE, coverage SE, RMSE per estimand, one line
each) and "Failed replications" (seed and error per failure, first 10, then "and k more").
Repr `StudyResult({label}, n=500, replications=200, estimands=ate, ey1)`.

**`EstimandSummary`** repr: `EstimandSummary(ate, coverage=0.948, bias=+0.0012,
replications=200)`.

**`PhaseProfile.summary(detail=...)`**: title "Time by phase"; header Total time (seconds),
Accounted for (share); table phase, calls, `own s` (exclusive), share, `with nested s`
(inclusive), ordered by own time; a second table "In parallel workers (processor time)" when
workers reported; note `worker_time` (note): "The parallel workers' times are processor time
summed across workers, not wall time, so they are not added to the table above." Full detail
adds "Reading the columns" (one line each on own and nested time). Repr `PhaseProfile(total=1.234 s,
phases=5)`. Phase names are the profiled code's names and print as they are (a developer
diagnostic; the contract test's name hook treats them as data, section 8).

## 7. Folding `IdentifiedEffect.summary_lines()`

Callers: `longitudinal/estimator.py:3366` (T2's file) and five test files. T5 removes
`summary_lines()` and moves its tests to the structured summary. Its one src caller belongs to
T2, who rewrites that summary on the shared layer. Agreement sent to T2: whichever PR merges
second removes the call; if T5 merges first, T5 replaces the call with the effect's new
`_assumption_lines()` builder (a one-line edit in T2's file, which T2 then takes from main). The
same builder serves `IdentifiedEffect`'s Assumptions section; T0's `_point_summary._assumptions`
builds identical lines and can call it later (T1).

## 8. Contract test and fixtures

`tests/unit/summary_fixtures/setup.py` exports `FIXTURES`:

| fixture | object | fires |
| --- | --- | --- |
| `point_study` | `CausalStudy` on `make_linear_ate(n=200)` | (none) |
| `study_with_protocol` | the same with a `StudyProtocol` | full-detail protocol fields |
| `study_dropped_column` | a constant covariate in the frame | `fit_warning_other` via `data_warning` |
| `longitudinal_study` | `make_longitudinal(n=200)` with censoring | longitudinal header and roles |
| `markup_study` | columns named `<script>Y</script>`, `W&1` | escaping |
| `ate_effect` | `identify(ATE())` | `checkable` |
| `restricted_effect` | `treatment_adjustment=` declared | `model_restriction` |
| `mtp_effect` | a modified treatment policy effect | `several_readings`, verbatim rows |
| `regime_effect` | longitudinal `RegimeContrast` | sequential conditions |
| `unbound_effect` | an `IdentifiedEffect` rebuilt without a study | `unbound_effect` |
| `methods` | `available_methods()` | Methods table |
| `protocol` | `StudyProtocol` | strategies, eligibility |
| `simulation` | a `StudyResult` built from `summarize_replications` on synthetic records (no fit) with one undercovering estimand and one failure | reading, `failed_replications`, `experimental` |
| `diagnostic_simulation` | records with a withheld status | `measures_diagnostic`, diagnostic SE label, `mixed_statuses` |
| `phases` | a `PhaseProfile` built directly, with workers | `worker_time` |

`no_method` gets a literal check (no compact design leaves every method unavailable).

The contract test reads TMLE-result fields in three places (`_user_names`, `_authored`'s
`fit_warnings`, the fidelity and header-count checks). The planning thread fixed the shared
convention (2026-10-24 19:43Z): T3's first PR adds `Case(build, names=(), fidelity=None)` to
`summary_fixtures/__init__.py`; a `FIXTURES` value is a callable or a `Case`, and a fixture
without an estimates table must supply its own `fidelity` checker, so no fixture passes item 2
vacuously. T5's fixtures are `Case`s: `names` lists the user-supplied strings (column names,
protocol texts, the study label, phase names) that the house-style check replaces, and
`fidelity` is the per-object checker below. If T5 merges before T3, T5 lands the same `Case`
shape (coordinated with T3) and T3 rebases; otherwise T5 rebases on T3.

The fidelity checkers (in `setup.py`, each with its mutation control in
`tests/unit/test_setup_summaries.py`): every printed number of the
simulation table equals `to_frame()` within half a unit of its last place, matched by estimand,
with a row-swap mutation control; the Methods table equals `available_methods()` record by
record, with a flipped-flag control; the study header's Rows, shares and observed counts equal
the data, with an off-by-one control; the Conditions table has one row per assumption and the
full section prints every statement verbatim, with a dropped-row control; the phases table
equals the profile's dicts.

## 9. Tests that assert old strings

`test_causal_study.py`, `test_summary_and_message_accuracy.py`, `test_treatment_covariates.py`,
`test_mtp_interpretations.py`, `test_datasets_pricing.py`, `test_support_surfaces.py`,
`test_study_protocol.py`, `test_simulation_summary.py`, `test_split_plan.py`,
`tests/e2e/test_causal_workflow.py`, and the two tutorial-semantics modules
(`msm_projections.py`, `survey_nonresponse.py`) move each old-line assert to the structured
fact, with a positive witness beside each negative. Equality asserts on whole summaries
(`restored.identified_effect.summary() == effect.summary()`) stay. No validation test is
weakened; no study, threshold, seed or artifact changes.

## 10. Docs

`docs/` code that calls these summaries: `effect.summary()` in `docs/workflow.md`,
`docs/user-guide/*` and notebooks; `available_methods()` in six pages. Code cells do not change
(the return types keep their access), so notebook outputs wait for T6. The slow notebook test
runs for each stem whose code reads `available_methods()` or `summary_lines`. The prose check
runs if a doc page changes.

## 11. Open points for the review

- R1: Repr-only objects without `_repr_html_` (section 1).
- R2: `CrossFitPlan` unchanged against plan 3.1 (section 1).
- R3: `Replayability` left to T3 (section 1; confirmed by the planning thread).
- R4: plain condition sentences (section 4): accuracy of each, and whether `checkable` is right.
- R5: the `Case` fidelity checkers (section 8): does each one measure the printed numbers?

## 12. Revision 2: review remediation

Every finding is adopted; where a section above says otherwise, this section governs.

| # | handling |
| --- | --- |
| 1 | Short-detail Conditions table prints only the rows with a vocabulary sentence (finding 4 keying), columns `condition`, `checkable`, `what it says` (wraps; the name column holds plain names of at most 30 characters). The other statements are counted in a `further_conditions` note: "{k} further conditions on the declared intervention, missing data or model; the full summary states them." Full detail prints every statement verbatim as section lines (which wrap). Internal terms removed at the source: `targets/builtin.py:286` "The fluctuation updates Qbar" becomes "The final update of Qbar is a function of the dose"; `RESTRICTION_TEMPLATE` "both nuisances consistent" becomes "both fitted models consistent"; `markov_restriction` "nuisance(s)" becomes "fitted model(s)". Their pinned tests change with them. T5 claims these two unowned files in its PR description. Fixtures `mtp_effect`, `restricted_effect` and a Markov-order `markov_effect` run items 1 and 4 at both details. |
| 2 | Simulation table: `estimand`, `truth`, `bias`, `MC SD`, `mean SE`, `SE ratio`, `coverage`, `rejected` (rendered: 76 characters at a 10-character estimand). `mean` moves to the full "Per estimand" section with RMSE, root-n bias, bias SE and coverage SE. The column stays `mean SE`; the `measures_diagnostic` warning says what it measures. The diagnostic fixture checks the width. |
| 3 | "Failed replications" prints the replicate index, the error class and the quoted message, at most 10, then "and k more". No seed, no module path. A mutation control adds a failure's seed to the section and the new seed check fails; the check (`seed` values of `result.failures` absent from the text) runs on both details. |
| 4 | Plain sentences keyed by an ordered list of `(match, design)` entries in `vocabulary.CONDITION_WORDS`, most specific first, each matched on the statement's start with exclusions ("no positivity", "in the form the chosen interpretation names"). A test builds every registered identification (point: ATE, ATT, ATC, means, PAR/PAF, rr/or, continuous dose, vector, regime, MTP, tilt; longitudinal: regimen, MTP, tilt; missing outcome; intermediate) and asserts each statement maps to exactly the expected entry or to none. Positivity variants each get a sentence (arm, reference arm among a group, rule, dose shift, tilt, over time with follow-up), all `partly`. The MTP exchangeability statement maps to none (full detail only). |
| 5 | Sentences as the review words them: consistency (well-defined treatment; with a held intermediate, "and the value of {Z} it was held at"); no hidden confounding (unrelated to potential outcomes among equal adjusted-for values; holds when the columns account for the common causes and none is affected by {A}; randomized with no adjustment: "as in a randomized trial"); sequential exchangeability adds "and whether a unit stays in follow-up"; sequential overlap "for every history that following the regimen can produce". Plain names: "well-defined treatment", "no interference", "no hidden confounding", "overlap", "no hidden confounding at each time", "overlap at each time", with the term of art (consistency, exchangeability, positivity) in parentheses in the full section lead. |
| 6 | `checkable` note: "None of these conditions can be confirmed from the data. Overlap (marked partly) can be probed: after a fit, result.diagnostics.support() shows where the estimated treatment probabilities come close to 0 or 1, which means some units had little chance of a compared treatment. That check reads a fitted model, and a clean result does not show that overlap holds." Implementation confirms `support()` on point and longitudinal fits (`assessment.py:2635`). |
| 7 | Readings: pass "Coverage is not below {level} and the bias is not distinguishable from zero, beyond Monte Carlo error."; diagnostic pass "The bias is not distinguishable from zero beyond Monte Carlo error. The coverage column measures a {noun}, so it certifies no confidence interval."; failure sentences keep today's facts, with "the standard error looks right, so the shortfall points to bias or a skewed sampling distribution". `verdict()` returns the reading. Negative asserts move to the new words with a positive witness. |
| 8 | `spread_scale` (T0's code) fires when any row has inference-scale estimates: "For {names}, mean SE and SE ratio are on the log scale; truth, bias and MC SD are on the ratio scale." A ratio fixture fires it. |
| 9 | One `mixed_statuses` note listing each estimand: "The replicates took more than one inference status: {list}. Each column reads {what}." with `{what}` "the plug-in diagnostic" or "the interval each replicate reported", per today's two branches. `measures_diagnostic`: "One or more estimates supply no interval{some}, so mean SE, SE ratio, coverage and rejected describe the {noun} and not a confidence interval." |
| 10 | `StudyProtocol.summary_lines()` stays public and drops its schema-and-fingerprint line (the fields only); `protocol_summary_lines` and `_point_summary._study` drop their `[1:]` (a one-line edit in T1's file, told to T1). Code cells stay as they are, so no notebook re-executes here; their stored first line (the fingerprint) goes stale until T6 re-executes, and `tutorial_semantics/sequential_pricing.py:312` changes to the new first line. `docs/api/study-design.md` and `docs/development/example-notebooks.md` lose "with it". `docs/workflow.md:103` becomes `print(effect.available_methods().summary())`, and its two lines that print assumptions and required nuisances become `print(effect.summary(detail="full"))`. T6 gets the stale notebook prose by name: `msm-projections.ipynb:414` ("required nuisances") and every notebook that prints `effect.summary()`. |
| 11 | Every checker parses `str(summary)` (the rendered text) and compares with the object's own fields; every control monkeypatches the summary builder or `_render._table_lines`, never the source object. Controls: simulation row swap and bias/MC SD column swap; Methods flag flip in the builder; Rows off by one in the study header builder; two Conditions sentences swapped (each row's sentence must equal the vocabulary entry its statement maps to); two protocol versions swapped; one column moved to another role; two phase rows swapped. `Case` needs `quoted=()` for the data-warning messages; asked of T3, else T5 adds it. `_check_header_counts` runs only for objects with `.data` and a treatment, which T3's `Case` gate covers; T5's study checker checks Rows and shares itself. |
| 12 | `randomized=True` prints "Adjusted for: none (randomized, as declared)"; "Treatment model: known (declared)" only with `treatment_probabilities`. |
| 13 | Nine T5 codes join `NOTE_CODES` (`further_conditions`, `checkable`, `model_restriction`, `several_readings`, `unbound_effect`, `no_method`, `failed_replications`, `measures_diagnostic`, `mixed_statuses`, `worker_time`; `data_warning` is a template) with a `SETUP_CODES` test that each fires (`no_method` by literal check). `IdentifiedEffect`, `MethodAvailabilities`, `StudyResult`, `PhaseProfile`, `CausalStudy`, `StudyProtocol` get `_repr_html_`. |
| 14 | One parametrized test: each Repr object's repr is one line of at most 100 characters starting with its class name. |
| 15 | `SplitPlan(n=50000, folds=10, repeats=12, random_partition/1, fingerprint={16 hex}, bound)`: 97 characters at n = 50,000, fingerprint kept. |
| 16 | Worker note: "The parallel workers' times are each worker's own elapsed time, added across workers, so they can pass the time the fit waited and are not added to the table above." `PhaseProfile` is a developer diagnostic whose rows are code names: it stays out of the shared contract fixtures, and `test_setup_summaries.py` runs items 1, 3, 5, 6 and 7 on it by name, without the internal-term item, with the reason in the test. |
| 17 | Header label "Answered by" replaces "Identified by" (value "adjustment for the listed columns" or "adjustment for the recorded history at each time"); unbound text: "This question is not bound to data, so it cannot be estimated, and the methods table is worked out from the question without the study's design." |
| 18 | Header "Methods that fit": the available method names, and "({k} others do not)"; the Methods table keeps every row. |
| 19 | `MethodAvailabilities(tuple)`: `question` keyword with a default, `__getnewargs_ex__` for pickling, equality is tuple equality (the question is not compared), slicing and `+` give plain tuples, `print` shows the one-line repr. Tests: pickle round trip, `== tuple(...)`, indexing. `IdentifiedEffect.__repr__` catches nothing and computes `available_methods()`, which raises nothing and warns nothing on any built effect (tested under `simplefilter("error")`). |
| 20 | `_assumption_lines(fitted_method=None)` keeps the `adaptive_iptw` branch (reduced regression wording, restriction left out); `test_treatment_covariates.py:610` becomes a structured assert on it. |
| 21 | R2 reason: `CrossFitPlan` is a configuration dataclass, which plan 6.7 keeps on its generated repr; deviation from plan 3.1 recorded here. |
| 22 | Count dropped. Caveats keyed on a keyword the design does not declare (`with delta=:`, `with intermediate=:`, `MISSINGNESS_CAVEAT_PREFIX`, `INTERMEDIATE_CAVEAT_PREFIX`) are left out of both details when the data has no missing outcome or intermediate. |

R1 accepted as a plan 3.1 amendment: Repr-only objects show their one-line repr in a notebook and
get no `_repr_html_`.
