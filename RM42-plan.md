# RM42 plan: acceptance status and refusal reasons (rev 1)

Row: TRACKER row 17, milestone B0. Roadmap contract: `docs/roadmap.md` "RM42. Acceptance status and
refusal reasons" (line 566) and "Classify the analysis and its inference" (line 434), at
cleverly-tmle `bb7a0ce` (main after #296). Branch `claude/project-thread-3qebl2` in both repos.
Owner: cloud session 3qebl2.

Inputs this plan rests on (plans repo scratch, gitignored):
- `_rm42/support-inventory.md`: the configuration inventory, 68 studies mapped onto configuration
  axes, and a probe of about 2,650 small fits (`_rm42/probe/`).
- Three code maps written by readers this session (summarized in sections 3.1 to 3.5 below).

## 0. Sources read

No statistical source. RM42 adds no estimator, no influence curve, and no interval. Its readiness
label is "no new theory" (roadmap line 213). The governing texts are the repository's own:
`docs/roadmap.md` Eligibility (lines 328 to 445), `docs/architecture-invariants.md` "Theory and
comparators", `docs/development/method-benchmarking.md` lines 404 to 448, and Eric's
`BETA_ROADMAP_UPDATE_PLAN.md` (project upload, sections "Classify the analysis" and "B0").

## 1. Scope

RM42 delivers five parts. Every part is infrastructure and documentation. No committed study result
moves.

| part | ships |
| --- | --- |
| (a) | the `experimental` inference status and the `experimental=` opt-in on every estimator |
| (b) | a `RefusalReason` code on every `CleverlyError`, with the failed condition and an alternative in each message |
| (c) | a declared table of support rows, a classifier that maps a fit onto a row before fitting, and a test that each row's status matches what a fit reports |
| (d) | the configuration key, the support row, the opt-in, and the inference assumptions on the saved result, with round-trip tests that also cover status, policy definitions and folds |
| (e) | the comparator-backed label in each generated agreement block and in the grid, and the grid rule for a comparator-backed study without property cells |

Out of scope:
- Running or registering a study. Unregistered study modules (the longitudinal IPSI modules
  `canonical_longitudinal_incremental*.py`) stay with their owning row (X19).
- Changing a red cell's disposition. RM18 owns dispositions. RM42 only reads the disposition that
  exists (section 3.3, Q3).
- Reviewing the hard stops of the future investigations grid. RM43 owns it.

Decision pending with Eric (decision card in the thread, 2026-10-14): whether a shipped
configuration with no covering study requires the opt-in. This plan follows the recommended answer,
"opt-in required", and section 8 Q1 says what changes under the other two answers.

## 2. Theory

None. RM42 changes no estimate, influence curve, remainder, or interval formula. The linear-remainder
check does not apply: RM42 ships no new interval. An experimental interval is the interval the code
computes today for that configuration. The opt-in never releases an interval that a `*_plugin`
status withholds today, because those statuses record a known missing term or a measured failure
(roadmap line 400: "No route accepts an influence function that omits a required term").

## 3. Code

### 3.1 Part (b): refusal reason codes (do this first; (a) and (c) raise through it)

Facts (bb7a0ce): 228 `raise CapabilityError`, 434 `raise DataError`, 13
`raise MethodConfigurationError`, 5 `raise LongitudinalError`, 1 `raise NotFittedError`; 451 plain
`ValueError` and 34 plain `TypeError`. No exception class carries attributes
(`src/cleverly/exceptions.py:33-60`). About 43 CapabilityError sites raise a helper result, about
163 an inline literal, the rest a module constant. Existing taxonomy:
`docs/technical-reference/scope-and-refusals.md:7-25` ("Not written yet", "A different question",
"Wrong by construction", untyped data group) and `tests/unit/test_refusals.py` (ledger of the
longitudinal `_REFUSED` keys only).

Design:
1. New leaf module `src/cleverly/_refusal.py` (standard library only, like `_inference_status.py`):
   ```python
   class RefusalReason(StrEnum):
       INVALID_DECLARATION = "invalid_declaration"
       DIFFERENT_ESTIMAND = "different_estimand"
       IMPLEMENTATION_GAP = "implementation_gap"
       INFERENCE_GAP = "inference_gap"
       API_REDIRECTION = "api_redirection"
   ```
   with a frozen `Refusal(reason, condition, alternative, roadmap)` record and
   `Refusal.message()`. `alternative` is required for every code except `INVALID_DECLARATION`;
   `roadmap` is required for `IMPLEMENTATION_GAP` (Q4). `message()` is
   `f"{condition} {alternative}"`, so the alternative is in the text by construction.
2. `CleverlyError.__init__(self, message, /, *, reason=None, alternative=None, roadmap=None)` stores
   `reason`, `alternative` and `roadmap` as attributes, plus `CleverlyError.from_refusal(refusal)`.
   Class defaults: `DataError`, `MethodConfigurationError`, `LongitudinalError` and
   `NotFittedError` default to `INVALID_DECLARATION`. `CapabilityError` has no default: it raises
   `TypeError` when `reason` is missing, so an unclassified capability refusal cannot ship. Pickle
   support: implement `__reduce__` so the keyword attributes survive `pickle` (exceptions pickle
   their `args` only), because joblib workers re-raise across processes.
3. Classify every raise site. The reader's sample (section 3 of the refusal map, about 45 sites)
   gives the pattern; the implementer classifies all 228 and records the table in
   `RM42-progress.md`:
   - every `refuse_inference`, `refuse_after_repeats`, `repeats_refusal`, `inference_refusal` and
     the tipping-interval row at `assessment.py:4099` is `INFERENCE_GAP`; set it once in the helper.
   - the longitudinal replay refusals (`_refuse_replay`, `longitudinal/estimator.py:521`) are
     `IMPLEMENTATION_GAP` with their existing stable sub-codes kept.
   - "each candidate g defines a different parameter", ATT/ATC on C-TMLE, natural course equals
     E[Y], and similar are `DIFFERENT_ESTIMAND`.
   - "Fit IPSI(...)", "use reduction='univariate'", "Use kind='rr'", "pass ATE()" and similar are
     `API_REDIRECTION`.
   - The rest of "Not written yet" is `IMPLEMENTATION_GAP` with its roadmap id.
4. Fix misfiled types found by the map, so the code matches the class:
   - `CapabilityError` that is really invalid data or declaration (`study.py:3406` unknown method,
     `sensitivity/evalue.py:567,648`, `validation/refute.py:1710-1761`, `assessment.py:2702,2706`,
     `longitudinal/estimator.py:254,260,4949-4966`, `sensitivity/positivity.py:1726,1740`,
     `sensitivity/omitted_variable.py:691`, `longitudinal/msm.py:1175,1180`, `tmle.py:3031`)
     becomes `DataError` or `MethodConfigurationError`.
   - `CapabilityError` that reports corrupted saved metadata
     (`sensitivity/_simulated_confounding_request.py:663-797`, `validation/refute.py:1538`,
     `sensitivity/_derived.py:47`) becomes `DataError` (invalid declaration of a saved object).
   - Developer-facing invariants (`study.py:1968,2180,2188,2216`, "add its row to
     `_ARM_STATEMENTS`") become `RuntimeError`, because no caller can act on
     them and they are not refusals.
   - `DataError` that is really a capability gap (`data/validate.py:117`,
     `data/causal_data.py:1453`, `sensitivity/positivity.py:844`, `estimators/targeting.py:342`)
     becomes `CapabilityError` with its code.
   - Capability refusals raised as `TypeError` or `ValueError` (`longitudinal/estimator.py:503-512`
     via `_REFUSED`, `:4243`, `:4462`; `learners/crossfit.py:1505` for `"repeated"`;
     `msm.py:292` for the non-link case) become `CapabilityError`. No compatibility alias (CLAUDE.md).
   Plain `ValueError` and `TypeError` for a malformed argument (wrong type, value out of range) stay
   built-in, and the scope page states that a built-in error always means an invalid declaration
   (Q5).
5. Text: rewrite each `IMPLEMENTATION_GAP`, `INFERENCE_GAP`, `API_REDIRECTION` and
   `DIFFERENT_ESTIMAND` message into condition plus alternative. About 76 of 228 already carry an
   alternative. The rest (most `validation/refute.py` and simulated-confounding texts) gain one: the
   supported call, or the estimator that answers the request. A `DIFFERENT_ESTIMAND` text names both
   questions. Sweep for wording that calls a stochastic or continuous policy an inappropriate
   question (roadmap line 595) and rewrite it.
6. Structured rows: the str-returning predicate helpers (list in the refusal map: about 25 in
   `sensitivity/_simulated_confounding_request.py`, `omitted_variable.py:253-505`,
   `missingness.py:110-245`, `positivity.py:1388-1469`, `validation/refute.py:1025-1273`,
   `interventions/learned.py`, `learners/crossfit.py`, `ctmle.py:2799`, `tmle.py:1861,1894,1966`,
   `targets/population_intervention.py:145`, `data/known_mechanism.py:109`) return
   `Refusal | None`. A capability row stores the `Refusal`, and the call raises
   `CapabilityError.from_refusal`. `AssessmentCapability` (`assessment.py:230-278`) and
   `MethodAvailability` (`methods.py:89`) replace `reason: str | None` by `refusal: Refusal | None`
   with a `reason` property for the text. `AssessmentItem` (`assessment.py:660`) records the code
   of the `CapabilityError` caught at `assessment.py:1970`.
7. Public surface: export `RefusalReason` and `Refusal` from `cleverly.exceptions`.

### 3.2 Part (a): the experimental status

Facts: `_inference_status.py:46-53` (Literal of six), `StatusRecord` (`:119-166`),
`NON_INFERENTIAL` (`:174-322`, order is precedence), `supplies_inference` (`:337`) is
`status == "influence_curve"`. Consumers branch only on `supplies_inference` and the record
(reader map, section 1). `tests/unit/test_inference_status_registry.py:101-104` requires every
record's reason to withhold all three accessors.

Design:
1. `StatusRecord` gains `withholds_interval: bool`. The five `*_plugin` records set it `True`. The
   table is renamed `STATUS_RECORDS` (every non-`influence_curve` status), and `NON_INFERENTIAL`
   becomes the derived view of the records with `withholds_interval=True`, so every existing
   consumer keeps its meaning.
2. New record `"experimental"`, last in precedence, `withholds_interval=False`:
   - `reason`: one paragraph that says the caller opted in with `experimental=True`, that no
     registered study covers this configuration (the support row names the nearest covered one),
     that the estimate and interval follow the shipped construction, and that RM42's support table
     in the technical reference lists the evidence. `reopened_by="RM42"` is wrong once RM42 leaves
     the roadmap, so the record carries `reopened_by=None` and the test of the roadmap anchor reads
     only withholding records. The reopen route is the support row's evidence, not a roadmap item.
   - `summary_label`: `"experimental se"`. `diagnostic_noun`: `"experimental estimate"`.
3. `supplies_inference(status)` returns `True` for `influence_curve` and for a record with
   `withholds_interval=False`. New `is_experimental(status)` and `status_label(status)` serve the
   label. `std_error`, `ci`, `pvalue`, bands and the bootstrap answer at `experimental`.
4. The label reaches every surface the roadmap lists:
   - `ParameterEstimate.to_dict` (`inference/influence.py:934-976`) already adds an `inference`
     column at a non-`influence_curve` status; it also does so at `experimental`, and keeps the
     standard column names (`std_error`, `ci_lower`) because the interval is supplied.
   - `ParameterEstimate.__repr__` (`:978`) appends `[experimental]`.
   - `TMLEResult.summary` (`estimators/base.py:1477-1640`), `CVTargeting.summary` (`:526`),
     `LongitudinalResult.summary` (`longitudinal/estimator.py:2175-2208`) print the record's reason
     under the table and mark the spread column with the label.
   - The bootstrap line and the band header carry the label.
5. Composition with a withholding status (Q2): precedence puts every `*_plugin` record before
   `experimental`, so a plugin status still withholds. The estimate shows the plugin status. The
   result's support row (part c) reads `experimental` and `summary()` prints a first line "This fit
   is experimental: ..." from the row. The frame gains a `support` column from the row on every fit,
   so a plugin-status estimate of an experimental fit still carries the label in the table. This is
   the support row, not a second status field.
6. The opt-in: `experimental: bool = False` on `TMLE`, `DRTMLE`, `CTMLE`
   (`estimators/tmle.py:805`, `drtmle.py:532`, `ctmle.py:1002,1902`) and
   `_SequentialEstimator.__init__` (`longitudinal/estimator.py:2988`), and on the method records
   through `Inference` (`methods.py:322`), so `CausalStudy` routes it. It is recorded in
   `TMLEConfig` (`estimators/base.py:123`) and `LongitudinalConfig` (`longitudinal/estimator.py:775`).
   `experimental=True` on a fit whose configuration is supported changes nothing: the status is the
   supported one, and the row reads supported. It never turns a withheld interval into a reported
   one.
7. The status hooks (`TMLE._inference_status` at `tmle.py:732`, `DRTMLE` at `drtmle.py:563`,
   `CTMLE` at `ctmle.py:865`, longitudinal `_inference_status` at `estimator.py:2691`) add
   `"experimental"` to the statuses passed to `precedent_status` when the fit's row is experimental.
   The row comes from the classifier of part (c), so the status and the row cannot disagree.

### 3.3 Part (c): support rows

Facts (inventory section 3): about 74 distinct covered configurations (34 point TMLE, 10 DR-TMLE,
8 C-TMLE point-only, 26 longitudinal, after merges). The probe found 486 point and 404 longitudinal
runnable configurations that report an interval; a registered study covers 15% and 11% of them.
`LICENSED_BOOTSTRAP_DESIGNS` (`longitudinal/estimator.py:425`) and `bootstrap_design_kind()` already
apply this pattern to one inference kind; `POINT_BOOTSTRAP_INFERENTIAL = True` (`tmle.py:469`) does
not, and stamps every point bootstrap inferential although only `boot_ate_point_tmle` (TMLE, in
sample, iid, binary ATE) measures one (inventory U1).

Design:
1. New public module `src/cleverly/support.py`:
   - `Configuration`: frozen key with eight axes and three qualifiers (inventory section 1):
     engine, target family, outcome class, treatment class, weighting, splitting, dependence,
     inference kind; qualifiers strata, known mechanism, arm count. Each axis is a `StrEnum`.
     The value set and the result attribute that reveals each value are in inventory section 2.
     Learners, bounds, fluctuation, `n_folds` and `multiplier_kind` are not on the key (Q6).
   - `SupportRow(configuration pattern, status, evidence, note)`: `status` in `supported`,
     `point_only` (a withholding status applies by design, as for C-TMLE), `experimental`,
     `unavailable`. `evidence` names the registered study slugs and the licensing cells.
   - `SUPPORT_ROWS`: the declared rows, one per covered configuration in inventory section 3,
     each a pattern over axis values (a row may cover a set of values on one axis, as "binary or
     bounded continuous" does).
   - `classify(estimator, data) -> Classification` runs before any learner, from the declared data
     and the estimator settings (every axis is known before fitting: the cluster count decides the
     dependence value as the existing floor rule does). It returns the matching row, or a
     synthesized row with status `experimental` and the nearest covered row named. A refusal that
     fires earlier keeps `unavailable` with its reason code.
   - `support(result)` returns the stored classification.
2. Inference kind is per estimate. The classifier classifies the fit's Wald kind. Bands and the
   bootstrap get their own row lookup: a band or bootstrap without a covering row stays diagnostic
   (bands skipped with the existing note, bootstrap `inferential=False`) unless the fit opted in, in
   which case it is supplied with the label. This replaces `POINT_BOOTSTRAP_INFERENTIAL` and
   `LICENSED_BOOTSTRAP_DESIGNS` by row lookups (the measured red cross-fit and cluster bootstrap
   kinds stay diagnostic under any opt-in, because a measured failure is not unresolved evidence).
3. The gate, at the shared preflight before the first learner: when the Wald row is
   `experimental` and `experimental=False`, raise
   `CapabilityError(reason=INFERENCE_GAP, ...)`. The condition names the configuration and the
   axis that differs from the nearest supported row. The alternative names `experimental=True` and
   the nearest supported configuration.
4. Rows with a red licensing cell (inventory "S/r"): a configuration stays supported for the
   inference kinds whose licensing cells are green. An inference kind whose only licensing cells are
   red is not supported. It is `experimental` when its red cells carry a finite-sample disposition
   with an owner in the red-cell ledger, and unavailable as an interval when the ledger records a
   defect or a withholding status (Q3).
5. Tests (new `tests/unit/test_support_rows.py`):
   - every `evidence` slug is a registered study (`tests.studies.evidence.registry.registered()`),
     and every registered study with property cells is named by at least one row (both directions);
   - for each row, a small representative fit (builders in the style of
     `tests/unit/_capability_sweep_support.py:KINDS`, parametric learners, n at most a few hundred)
     reports the status the row declares, and the classifier maps it back onto that row;
   - for each declared axis, a mutation that moves a fit off a row (for example weights added to a
     row declared unweighted) moves its classification to `experimental` and, without the opt-in,
     refuses before any learner. This is the nonzero witness that the axis is read;
   - each registered study's runner configuration classifies as supported or point-only, so no study
     driver meets the new gate (a study that measures an experimental configuration on purpose passes
     `experimental=True` and says so in its runner).
6. Docs: a generated support table in a new page `docs/technical-reference/support.md`, written
   from `SUPPORT_ROWS` by a small renderer and gated byte for byte by a test, like the evidence
   blocks.

### 3.4 Part (d): persistence

Facts: `serialize.py:52-68` pickles the whole result after a version header. Status per estimate,
folds (`repeats[i].nuisance.folds`, `LongitudinalResult.folds`), policy definitions
(`result.estimator`, `replay_recipe.plans`) and identification assumptions
(`identified_effect.assumptions`, `study.py:2357-2425`) already survive, and
`test_serialization.py:330,516` walks the whole graph. Missing: an engine key on `TMLEConfig`
(inventory 2.1), any structured refusal, and an inference-assumptions record.

Design:
1. `TMLEConfig` and `LongitudinalConfig` gain `experimental` and `configuration` (the key of part c).
2. `TMLEResult` and `LongitudinalResult` gain `support: Classification` and
   `inference_assumptions: tuple[str, ...]`. The assumptions come from the row and the status: the
   reference distribution (normal or t with its degrees of freedom), the conditioning on weights,
   the cluster unit, the fold construction, and the row's stated limits.
3. A `Refusal` stored in a capability row or an assessment item pickles as a dataclass.
4. Tests, added to `tests/unit/test_serialization.py` and `tests/unit/_inference_status_support.py`:
   a save and load of an experimental point fit, an experimental longitudinal fit, and a supported
   fit keeps the status, label, support row, configuration, opt-in, inference assumptions, policy
   definitions (a `ModifiedPolicy` and a `DynamicRegimen` with a rule) and fold assignment, and the
   loaded summary and frame equal the saved ones. `assert_round_trips` checks the label instead of a
   refusal at `experimental`.

### 3.5 Part (e): comparator-backed label and grid row

Facts: today no registered study is comparator-backed without property cells; the one study
without property cells (`learned-rule-cvtmle-boundary`) has no comparator
(`tests/studies/evidence/registry.py:237-241` forbids one when the truth varies by replicate). The
grid is hand-written and gated by `tests/unit/test_method_evidence.py:1723-2041`;
`VALIDATION_STUDIES` (`:53`) keeps only studies with property cells. Agreement blocks are rendered
by `agreement_table` (`tests/studies/evidence/document.py:183`) and gated byte for byte
(`test_method_evidence.py:2211-2224`). 55 studies have a comparator.

Design:
1. `agreement_table` opens with one line: "Comparator-backed: these rows compare `cleverly` with
   `<reference>` on the same samples. They support the numerical-parity and paired-sampling claims
   in this table only." Regenerate the 55 pages with `python -m tests.studies.evidence.document`.
   That rewrites generated blocks only; no artifact changes (check: `git diff --stat` touches only
   `docs/`).
2. The grid's "`cleverly` vs canonical" cell of each comparator-backed row starts with
   "comparator-backed:". A new test requires that word exactly when `reference is not None`,
   modelled on `_matrix_policy_findings` (`test_method_evidence.py:2470-2546`).
3. `VALIDATION_STUDIES` becomes `study.property_cells or study.reference is not None`. Such a row
   reads "0/0 cells; the row rests on the comparison and the truth tests" in its theory-properties
   cell. `test_a_study_without_property_cells_is_a_reporting_study_off_the_grid` (`:2259`) narrows
   to `reference is None`. A synthetic registry record in the test exercises the rule, since no
   real study instance exists.
4. Prose pages that state comparator claims outside the generated blocks (7 study pages with prose
   after the block; `point-treatment-tmle.md:1110-1115`, `cv-tmle.md:618-627`,
   `longitudinal-tmle.md:1297-1308`, `msm-projections.md:140`, `collaborative-tmle.md:343-374`,
   `technical-reference/index.md:41-43`) gain the label where a sentence claims what a comparison
   showed.

## 4. Tests (witnesses and controls)

| component that can vanish | witness |
| --- | --- |
| the opt-in gate | a fit of an uncovered configuration refuses with `INFERENCE_GAP` before any learner (a counting learner records zero calls), and the same fit with `experimental=True` reports the label |
| each support axis | the per-axis mutation of 3.3 step 5 |
| the label on every surface | one experimental fit checked in `summary()`, `to_frame()`, `repr`, the band header and the bootstrap line, before and after a save and load |
| withholding precedence | an experimental fit that also meets `few_cluster_plugin` withholds the interval and still shows `experimental` in its support column |
| reason codes | per code, a pre-fit test that pins the code, the message and the alternative (roadmap acceptance); an AST test that every `CapabilityError(` call passes `reason=` or goes through `from_refusal`; a test that every `IMPLEMENTATION_GAP` roadmap id has a heading in `docs/roadmap.md` |
| pickled exceptions | an exception with all three keywords survives `pickle` and a joblib worker re-raise |
| comparator label | the byte-for-byte block gate plus the grid word test, with a mutation that drops the word from one cell |

Every existing `pytest.raises(..., match=...)` that pins a rewritten text is updated in the same
change.

## 5. Studies

None. No registered study result moves:
- the comparator label edits generated documentation blocks, not artifacts;
- the opt-in and classification change no number. A study runner that measures an uncovered
  configuration gains `experimental=True`; Python module hashes are not gated
  (CLAUDE.md, "Tests and tooling"), so no provenance row is needed.
The pre-queue design review therefore has nothing to review, and the PR can open when the code and
docs are done.

## 6. Docs

| page | change |
| --- | --- |
| `docs/technical-reference/scope-and-refusals.md` | restructure "How to read a refusal" around the five codes; map "Not written yet", "A different question" and "Wrong by construction" entries onto codes one by one; state that a built-in `ValueError` or `TypeError` means an invalid declaration |
| `docs/technical-reference/inference.md` | status table (`:95-108`) gains the `experimental` row; the bootstrap section states the row lookup |
| new `docs/technical-reference/support.md` | the generated support table, the axes, the opt-in, and how to read a row |
| `docs/technical-reference/index.md` | link the support page; label comparator-backed claims |
| `docs/user-guide/` (methods-learners or estimands page) | the `experimental=True` opt-in, with a working example |
| evidence pages (55 agreement blocks) and `method-evidence/validation-grid.md` | the label; the rule at `:93-98` |
| `docs/development/method-benchmarking.md:13-15,438-448`, `docs/architecture-invariants.md:14`, `docs/technical-reference/method-evidence/index.md:17-19` | the label exists now; the RM42 links go |
| `docs/roadmap.md` | RM42 leaves the roadmap; line 213 grid row, lines 413, 444-445 and the details section go; "The `experimental` status does not exist in the package yet" becomes a link to the support page |
| notebooks and examples | any that fit an uncovered configuration either move to a covered one or pass `experimental=True` and say why; re-execute with `scripts/execute_notebook.py` |

Then `python -m tests.prose`, `--update`, judge each finding, and `nox -s docs`.

## 7. Order of work and dependencies

1. Part (b) types and codes, the misfiled-type fixes and the rewritten texts, with their tests.
2. Part (a) records and consumers, then part (c) classifier and rows, then the gate.
3. Part (d) fields and round-trip tests.
4. Part (e) label, grid rule and regeneration.
5. Docs, notebooks, roadmap removal, fast suite, docs build.

Dependencies: none on other open rows. Conflicts: every open row that adds a refusal or a status
(X14, X16, X19, X21, X30, X31, X33 are in flight) will meet the `CapabilityError` `reason=` rule
after RM42 merges. The coordinator should tell those threads when RM42 merges. Rows that add a study
also add a support row from then on; method-benchmarking.md says so.

## 8. Open questions

Q1. Opt-in for uncovered shipped configurations (decision card to Eric). Recommended: required, as
the roadmap rule "bounded-extension intervals need a registered study" says. Under "label only", the
gate of 3.3 step 3 is dropped and uncovered fits run labelled `experimental` without the keyword,
which contradicts "explicit opt-in". Under "intervals only", the gate withholds the interval of an
uncovered fit without the opt-in (a sixth withholding record, `unstudied_plugin`) instead of
refusing the fit.

Q2. A withholding status in an experimental fit. Recommended: the withholding status wins at the
estimate, and the support column carries the label (3.2 step 5). The alternative, two experimental
records, duplicates every plugin reason.

Q3. Rows with red licensing cells. Recommended: 3.3 step 4. It reads existing dispositions and
changes none.

Q4. An `IMPLEMENTATION_GAP` with no roadmap item. Recommended: require the roadmap id. If a gap has
no item, the implementer checks whether it is really an `API_REDIRECTION` or a
`DIFFERENT_ESTIMAND`. A real unplanned gap is listed in `RM42-progress.md` and named to Eric in the
thread, rather than given an invented id.

Q5. Plain `ValueError` and `TypeError`. Recommended: leave malformed-argument errors built-in, move
every capability refusal into `CapabilityError`, and document the reading. Converting all 485
built-in raises gains no information a caller can act on.

Q6. Granularity. Recommended: the eight axes and three qualifiers of inventory section 1. Learners
are off the key, although most studies use parametric learners and the default is a Super Learner.
The support page states this limit.
