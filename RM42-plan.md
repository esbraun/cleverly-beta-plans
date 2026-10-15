# RM42 plan: acceptance status and refusal reasons (rev 2.1)

Row: TRACKER row 17, milestone B0. Roadmap contract: `docs/roadmap.md` "RM42. Acceptance status and
refusal reasons" (line 566) and "Classify the analysis and its inference" (line 434), at
cleverly-tmle `bb7a0ce`. Branch `claude/project-thread-3qebl2` in both repos. Owner: cloud
session 3qebl2. Rev 1 is kept as `_rm42_plan_rev1.md`; its review is `RM42-plan-review.md`.

## Rev 2: what changed

The review found 4 blockers, 11 majors and 11 minors. Rev 2 adopts all of them. The main change
is a split, which the review proposed (M11):

| part | ships in | why |
| --- | --- | --- |
| (b) reason codes, (d) refusal persistence and round trips, (e) comparator-backed label | **RM42a**, this plan in full | no open decision; no output changes except error texts and documentation labels |
| (a) experimental status, (c) support rows and the gate, (d) for the new fields | **RM42b**, section 9 | needs three decisions from Eric (Q1 opt-in scope, the red-cell disposition table of B4, the withholding rule of M1) and a measurement first (M2). Its design must absorb B1 to B3 |

| finding | resolution | section |
| --- | --- | --- |
| B1 predicate drops the label | adopted in RM42b: a second predicate, `precedent_status` reads every record, the `to_dict` contract changes | 9.2 |
| B2 key misses estimator options | adopted in RM42b: rows pin option values | 9.3 |
| B3 hand-transcribed rows | adopted in RM42b: explicit tuples, runner and property-cell mapping to a row citing the same study | 9.3 |
| B4 red-cell rule not computable | adopted in RM42b: a declared disposition table for Eric, positive-role cells only | 9.4 |
| M1 withholding and below-floor fits | RM42b decision for Eric | 9.4 |
| M2 blast radius | RM42b step 1: a classify-only switch, count recorded before the gate raises | 9.1 |
| M3 property modules meet the gate | RM42b: the measurement runs the property modules and studies #67, #68 too | 9.1 |
| M4 retarget and refit paths | RM42b: classification at every fit and refit entry | 9.3 |
| M5 class moves break predicates | adopted: the code is decoupled from the class; classes move only where every `except` on the path is listed | 3.1 |
| M6 class moves change failure accounting | adopted: `targeting.py:342` stays `DataError`; no move that changes `validation/_failures.py` classification | 3.1 |
| M7 `_EValueRefusal` | adopted | 3.1 step 2 |
| M8 wrong codes | adopted: per-site table in `RM42-refusal-codes.md` (plan appendix) | 3.1 step 3 |
| M9 per-kind label carrier | RM42b | 9.2 |
| M10 parity wording | adopted, with a declared comparison kind | 3.3 |
| M11 in-flight conflicts | adopted: the split, a merge checklist, and a construction rule that fails in tests rather than at a user's call | 7 |
| m1 pages | adopted | 6 |
| m2 Q4 fallback | adopted: each gap with no roadmap item goes to Eric before merge | 8 |
| m3 Q5 scan | adopted | 3.1 step 5 |
| m4, m5, m6, m9, m11 | RM42b | 9 |
| m7 developer invariants | adopted: each keeps the class its callers catch, and its text names a package defect | 3.1 step 4 |
| m8 stale text at `validate.py:117` | adopted | 3.1 step 4 |
| m10 citation drift | adopted (`CVTargeting.summary` at `base.py:484`; `"repeated"` at `crossfit.py:1507`) | - |

Rev 1 sections 3.2 and 3.3 are superseded by section 9. Rev 1 Q3 is superseded by 9.4.

## Rev 2.1: the rev 2 review

`RM42-plan-review-rev2.md`: 0 blockers, 5 majors, 4 minors, 1 nit. All adopted.

| finding | resolution |
| --- | --- |
| Major 1 mis-codes and plan/table conflicts | fixed in the appendix `RM42-refusal-codes.md`; where this plan and the appendix differ on a site's code or class, the appendix governs, and 3.1 step 4 now defers to it |
| Major 2 missing alternatives | the appendix gives an alternative for every non-default row before code starts, or the exact text "none in this package" with a reason. For `IMPLEMENTATION_GAP` and `DIFFERENT_ESTIMAND`, "none in this package" is allowed, and the condition text then names the outside route if one exists. `refuse_inference` and `inference_refusal` take the alternative from the status record (a new `StatusRecord.alternative` field) |
| Major 3 Q4 | decision card to Eric (2026-10-14): open about 8 grouped roadmap items (recommended) or amend the rule. RM42a does not merge before his answer. `Refusal.message()` appends "docs/roadmap.md <id> tracks this." when the condition does not already name the id. A test requires every `IMPLEMENTATION_GAP` message to contain its id (or, under the amend option, the fixed sentence) |
| Major 4 comparison kinds | `RM42-comparison-kinds.md` (appendix): the decision rule, and a study default plus per-estimand overrides keyed by the equivalence rows. `StudyRecord.comparison` is the default and `comparison_overrides: Mapping[str, str]` the overrides; the agreement block prints the kind per row |
| Major 5 AST enforcement | the subclass set is built from the AST (closure over `ClassDef` bases in `src/cleverly`), not at import time; a helper whose body constructs a `CapabilityError` with `reason=<parameter>` must take that parameter keyword-only with no default (checked by the AST); the text parameter of `refuse_after_repeats` and `repeats_refusal` is renamed `text`; every module-level `*_REFUSAL` text constant raised at a site becomes a `Refusal` record raised with `from_refusal`; the roadmap test collects every `roadmap=` keyword in the AST, requires a string literal, and checks its heading |
| m-a one word, two meanings | the error carries `error.refusal` (a `Refusal`), and the code is `error.refusal.reason`; `str(error)` is always `error.refusal.message()`. The text attributes of rows stay `reason` (a sentence), as in `StatusRecord` |
| m-b base class | `CleverlyError` itself defaults to `INVALID_DECLARATION`; the direct raises at `study.py:3504-3717` keep it |
| m-c scan | the vocabulary adds "are not combined", "does not support", "not pathwise", "has no", "only" and flags a built-in raise whose argument is a `Name` ending in `REFUSAL` |
| m-d RM42b | 9.1, 9.3 and 9.4 gain the missing lines |
| nit | fixed in the appendix |

## 0. Sources read

No statistical source. RM42 adds no estimator, influence curve, or interval. Readiness "no new
theory" (roadmap line 213). Governing texts: roadmap Eligibility (lines 328 to 445),
`docs/architecture-invariants.md` "Theory and comparators", method-benchmarking lines 404 to 448,
Eric's `BETA_ROADMAP_UPDATE_PLAN.md` (project upload, "Classify the analysis" and "B0").

## 1. Scope of RM42a

| part | ships |
| --- | --- |
| (b) | a `RefusalReason` on every `CleverlyError`, with the failed condition and, for every code but `invalid_declaration`, an alternative in the message; structured `Refusal` records in capability rows |
| (d) | refusal records survive a save and load inside capability rows and assessment items; round-trip tests for the status, policy definitions, folds and assumptions that already persist |
| (e) | the comparator-backed label in every generated agreement block and in the grid, a declared comparison kind per study, and the grid rule for a comparator-backed study without property cells |

RM42a changes no estimate and no interval. It changes error texts, adds attributes, and relabels
documentation. No study result moves.

## 2. Theory

None. No linear-remainder check applies, because RM42a ships no interval.

## 3. Code

### 3.1 Part (b): reason codes, decoupled from the class

1. New leaf module `src/cleverly/_refusal.py`, standard library only:
   - `class RefusalReason(StrEnum)` with `INVALID_DECLARATION`, `DIFFERENT_ESTIMAND`,
     `IMPLEMENTATION_GAP`, `INFERENCE_GAP`, `API_REDIRECTION`.
   - `@dataclass(frozen=True) class Refusal(reason, condition, alternative=None, roadmap=None)`.
     `__post_init__` requires `alternative` for every code except `INVALID_DECLARATION`.
     `roadmap` is optional (Q4). `message()` returns `condition`, then `alternative` when
     present. A `Refusal` is what a capability row stores and what a raise is built from.
2. `src/cleverly/exceptions.py`:
   - `CleverlyError.__init__(self, message, /, *, reason=None, alternative=None, roadmap=None)`.
     A subclass declares a class default `default_reason`. `DataError`,
     `MethodConfigurationError`, `LongitudinalError` and `NotFittedError` default to
     `INVALID_DECLARATION`. `CapabilityError` declares none, and its constructor raises
     `TypeError` when `reason` is missing. That failure appears in the fast suite at the first test
     that reaches the site, and the AST test of step 6 finds it before any test runs.
   - `CleverlyError.from_refusal(refusal)` builds the error from a record and stores the record.
   - `__reduce__` rebuilds through the keyword state, so the code survives `pickle` and a joblib
     worker's re-raise. Exceptions pickle only their `args` by default.
   - `_EValueRefusal(CapabilityError)` (`sensitivity/evalue.py:263-278`, 20 raises): rename its
     second parameter from `reason` to `text`, pass the code, and make it pickle (it does not
     unpickle today, since `args` holds one value and `__init__` takes two).
   - Every wrapper that re-raises one `CleverlyError` as another carries the inner `reason`,
     `alternative` and `roadmap` (`_simulated_confounding_common.py:105-108`,
     `_simulated_confounding_fixed.py:119,146,360-361`, and any other the code table lists).
   - The helpers take the code as an argument rather than fixing one:
     `refuse_inference` and `inference_refusal` fix `INFERENCE_GAP` (every status record is an
     inference gap); `refuse_after_repeats` and `repeats_refusal` take `reason=`, because
     `contrast()` and `ratio()` after repeats (`base.py:996-1001,1085-1090`) are
     `API_REDIRECTION`; `_refuse_replay` (`longitudinal/estimator.py:521`) takes the code per
     replay sub-code, because an unseeded or non-integer random state and an unclonable learner
     are `INVALID_DECLARATION`.
3. The per-site code table is the plan appendix `RM42-refusal-codes.md`: every `CapabilityError`
   construction site, every non-default code on another class, every built-in raise that refuses a
   capability, every `except` clause on a `CleverlyError` path, and every wrapper. The implementer
   applies it as written, and changes a row only with a reason recorded in `RM42-progress.md`.
   The "wrong by construction" rows of `scope-and-refusals.md:335-404` are mapped one by one
   there, and each keeps its warning that the naive version returns a wrong number.
4. Class changes. The appendix governs each site's code and class. The code is decoupled from the class (M5), so a site keeps its class unless it is
   not a refusal at all or a caller-visible type is wrong and every `except` on its call path is
   listed in the table and updated in the same change. Specifically:
   - No `CapabilityError` moves to `DataError`. A misfiled invalid-data refusal keeps its class and
     takes `INVALID_DECLARATION`. This keeps `validation/_failures.py` (`CapabilityError` stops a
     study, `DataError` records a replicate failure) and the predicates at
     `_simulated_confounding_request.py:984-987`, `validation/refute.py:1168,1209` and
     `assessment.py:1970` unchanged.
   - `estimators/targeting.py:342` stays `DataError` (it depends on each draw's estimated support).
   - `data/validate.py:117` keeps `DataError` with `IMPLEMENTATION_GAP` only if its text is a gap;
     its stale "Multi-valued treatments" wording is rewritten for the intermediate that reaches it
     through `encode_binary` (`causal_data.py:548`).
   - Developer-facing invariants (`study.py:1968,2180,2188,2216`, `sensitivity/_derived.py:47`)
     are not refusals. They stay `CapabilityError` with `INVALID_DECLARATION` where an `except` on
     the path relies on the class (`study.py:2611` catches `CapabilityError` from
     `_point_identification`, `study.py:2354`), and their text says that this is a package defect
     to report. The table records each decision.
   - Capability refusals raised as `TypeError` or `ValueError` (`longitudinal/estimator.py`
     `_REFUSED` via `refuse_unsupported` at `:503-512`, `:4243`, `:4462`; `crossfit.py:1507`;
     `msm.py:292` non-link branch) become `CapabilityError` with their code, after the table lists
     every `except (TypeError, ValueError)` that could catch them. `CapabilityError` subclasses
     `ValueError`, so a `ValueError` handler still catches it; a `TypeError` handler does not, and
     the table checks each.
5. Built-in errors (Q5, m3). Malformed arguments (a wrong type, a value out of range) stay
   built-in `ValueError` and `TypeError`. The scope page states that a built-in error means an
   invalid declaration. A new test scans `src/cleverly` with the AST for built-in raises whose
   text matches the refusal vocabulary (`is not supported`, `is refused`, `not implemented`,
   `cannot be estimated`, `no derivation`, `use .* instead`) and requires each hit to be on a
   reviewed allow list with a reason. `crossfit.py:1515` ("splitting a cluster across folds is
   refused") and `targets/__init__.py:265` are classified in the table.
6. Static enforcement. An AST test over `src/cleverly` finds every call that constructs a
   `CleverlyError` subclass (resolved by class name through the subclass tree at import time, so
   `_EValueRefusal` and any later subclass are covered) and requires: a `reason=` keyword on a
   `CapabilityError` subclass, or a `from_refusal` call. A second test imports every
   `IMPLEMENTATION_GAP` refusal reachable from the table's constants and capability rows and
   checks that its `roadmap` id has a heading in `docs/roadmap.md` or a row in its future
   investigations grid.
7. Texts. Each refusal with a code other than `INVALID_DECLARATION` becomes condition plus
   alternative. About 76 of 228 already carry one; the table gives the rest. A
   `DIFFERENT_ESTIMAND` text names both questions. Texts that call a stochastic or continuous policy
   an inappropriate question are rewritten (the table lists them). Every
   `pytest.raises(..., match=...)` that pins a rewritten text is updated in the same change.
8. Structured rows. The str-returning predicate helpers listed in the table return
   `Refusal | None`. `AssessmentCapability.reason` (`assessment.py:278`) and
   `MethodAvailability.reason` (`methods.py:89`) become `refusal: Refusal | None`, with a `reason`
   property for the text, so a row and its raise share one record. `AssessmentItem`
   (`assessment.py:660`) gains `refusal: Refusal | None`, filled from the error caught at
   `assessment.py:1970`. `study.py:3406-3428`, which re-raises a `MethodAvailability`, uses
   `from_refusal`.
9. Public surface: export `RefusalReason` and `Refusal` from `cleverly.exceptions` and document
   them in `docs/api/exceptions.md`.

### 3.2 Part (d): persistence in RM42a

Facts: `serialize.py:52-68` pickles the whole result. Status per estimate, folds
(`repeats[i].nuisance.folds`, `LongitudinalResult.folds`), policy definitions
(`result.estimator`, `replay_recipe.plans`) and identification assumptions
(`identified_effect.assumptions`, `study.py:2357-2425`) already persist, and
`test_serialization.py:330,516` walks the whole graph.

RM42a adds:
1. A `Refusal` in a capability row or an assessment item pickles as a frozen dataclass. A test
   saves a result whose assessment holds an unavailable item, loads it, and compares the record.
2. Explicit round-trip tests that name what the roadmap lists, so a later refactor cannot drop one
   silently: a point fit with a `ModifiedPolicy` and a stratified known regime, and a longitudinal
   fit with a `DynamicRegimen` rule and cross-fitting, each saved and loaded; the test compares the
   inference status of every estimate, the policy and regimen objects, the fold assignment, the
   identification assumptions, and the summary text.
3. The experimental status, the configuration key, the support row and the inference-assumptions
   record are RM42b fields (section 9.5).

### 3.3 Part (e): comparator-backed label

1. `StudyRecord` gains `comparison: Literal["matching implementation", "different estimator",
   "related target"] | None`, from the roadmap's Comparisons table (`roadmap.md:409-421`).
   `__post_init__` requires it exactly when `reference is not None`. The implementer sets it for
   each of the 55 comparator-backed studies from the study page's "What was compared" table and
   the roadmap's notes (for example, the cross-fitted `LTMLE` comparisons with `lmtp` are a
   different estimator of a shared target, `roadmap.md:665`; `shift-policies` uses a different
   density representation, red-cell owner `RM18-comparator-density`). The table of 55 values is
   recorded in `RM42-progress.md` for the implementation review.
2. `agreement_table` (`tests/studies/evidence/document.py:183`) opens with one line that names
   what the block measures: "Comparator-backed, <comparison>: a paired comparison with
   `<reference>` on the same samples. It reports estimate equivalence within the declared margin,
   the RMSE ratio and the coverage difference." Regenerate with
   `python -m tests.studies.evidence.document` (it rewrites generated blocks only); check that
   `git diff --stat` touches only `docs/`.
3. The grid's "`cleverly` vs canonical" cell of each comparator-backed row starts with
   "comparator-backed". A new test requires the word exactly when `reference is not None`,
   modelled on `_matrix_policy_findings` (`tests/unit/test_method_evidence.py:2470-2546`), with a
   mutation control that drops it from one cell.
4. `VALIDATION_STUDIES` (`test_method_evidence.py:53`) becomes
   `study.property_cells or study.reference is not None`. Such a row reads "0/0 cells; the row
   rests on the comparison and the truth tests". `test_a_study_without_property_cells_is_a_reporting_study_off_the_grid`
   (`:2259`) narrows to `reference is None`. A synthetic record in the test exercises the new
   branch, since no real study takes it today.
5. Prose that states a comparison's result outside the generated blocks (7 study pages with text
   after the block; `point-treatment-tmle.md:1110-1115`, `cv-tmle.md:618-627`,
   `longitudinal-tmle.md:1297-1308`, `msm-projections.md:140`, `collaborative-tmle.md:343-374`,
   `technical-reference/index.md:41-43`) gains the label where a sentence claims what a comparison
   showed.

## 4. Tests

| component that can vanish | witness |
| --- | --- |
| a code on each refusal | per code, a pre-fit test that pins the code, the message and the alternative (roadmap acceptance), each with a counting learner that records zero calls |
| construction rule | the AST test of 3.1 step 6, with a mutation control: a synthetic source string with a bare `CapabilityError("x")` fails it |
| roadmap ids | the roadmap-heading test of 3.1 step 6 |
| codes through wrappers | each wrapper in the table: the outer error keeps the inner code |
| pickled exceptions | every `CleverlyError` subclass, `_EValueRefusal` included, survives `pickle` with its code, and a joblib worker re-raise keeps it |
| row and call agree | for each capability row with a refusal, the predicate's `Refusal` and the raised error have the same class, code and text (extends `test_capability_row_predicates.py`) |
| built-in refusals | the AST allow-list scan of 3.1 step 5 |
| comparator label | the byte-for-byte block gate, the grid word test with its mutation, and the `comparison` requirement |
| round trips | 3.2 |

## 5. Studies

None. No registered study result moves. The agreement label edits generated documentation blocks
only. The `comparison` field is registry metadata; Python module hashes are not gated (CLAUDE.md,
"Tests and tooling"). No pre-queue design review is needed. The PR opens when the code and the
docs are done.

## 6. Docs

| page | change |
| --- | --- |
| `docs/technical-reference/scope-and-refusals.md` | "How to read a refusal" around the five codes, with `error.reason`; the three old sections mapped row by row (the replay section too); a built-in error means an invalid declaration |
| `msm-projections.md#variations`, `longitudinal-tmle.md#variations`, `validation-methods.md` | their `kind` columns name the new codes (M8) |
| `docs/user-guide/capabilities.md:24` | the error types and the code attribute |
| `docs/api/exceptions.md` | `RefusalReason`, `Refusal` |
| evidence pages (55 agreement blocks), `method-evidence/validation-grid.md:93-98`, `method-evidence/index.md:17-19` | the label and the grid rule |
| `docs/development/method-benchmarking.md:13-15,438-448`, `docs/architecture-invariants.md:14` | the label exists; `comparison` is declared per study; RM42 links point at RM42b |
| `docs/technical-reference/index.md:41-43` and the prose pages of 3.3 step 5 | the label |
| `docs/roadmap.md` | the RM42 section keeps parts (a) and (c) and the experimental parts of (d) as RM42b; parts (b), (e) and the refusal round trip leave it. Grid row line 213 and lines 413 and 445 follow |
| `README.md:126` | the roadmap bullet keeps only the experimental status |
| `tests/unit/test_refusals.py` | the ledger's `kind` values become the codes |

Then `python -m tests.prose`, `--update`, judge each finding, and `nox -s docs`.

## 7. Order of work, and the in-flight rows

1. `_refusal.py`, the exception changes, `__reduce__`, the AST tests (they fail on every site).
2. Apply the code table file by file until the AST test passes. Rewrite texts and their tests.
3. Structured rows and the row-and-call test.
4. Round-trip tests.
5. Part (e): `comparison`, the renderer, regeneration, the grid test.
6. Docs, roadmap, prose ledger, fast suite, docs build.

In-flight rows X14, X16, X19, X21, X30, X31 and X33 add refusals. After RM42a merges, each must pass
`reason=` on every new `CapabilityError` and declare `comparison` on every new study with a
reference; the AST test and `StudyRecord.__post_init__` fail their CI until they do. When RM42a
merges, this thread adds a two-line merge checklist to `TRACKER.md` and tells the coordinator, which
asks each thread with an open branch to re-sync.

## 8. Open questions

Q1 (RM42b): Eric's decision card on the opt-in scope stays open.

Q4: an `IMPLEMENTATION_GAP` with no roadmap item. The code table (`RM42-refusal-codes.md`) finds
71 such rows after classification (refute catalog, simulated-confounding limits, E-value and derived
ratios, some C-TMLE, DR-TMLE and TMLE options, missingness-tilt cases, and others listed at its
top). Inventing 71 roadmap ids would misstate the plan of work. Decision: `roadmap` is optional on
`IMPLEMENTATION_GAP`. When it is absent, `Refusal.message()` appends the fixed sentence "No roadmap
item plans this." so the text states the fact instead of implying planned work. When present, the
heading test of 3.1 step 6 checks it. Each of the 71 is first rechecked as an API redirection or a
different estimand while the table is applied. The remaining list goes to Eric in the thread with
the PR as information, not as a blocker; adding an item is his call.

Code-table findings adopted:
- `estimators/reduced.py:941` catches a `ValueError` and re-raises a plain `ValueError`, which
  drops the class and the code. It re-raises the caught error's class with its code.
- `_ESTIMATED_DENSITY` (`_declarations.py:121`, via `interventions/base.py:614`) serves two
  cases. Split it into two refusals: an estimated density (`INFERENCE_GAP`) and a `Stochastic` odds
  tilt (`API_REDIRECTION` to `incremental=`).
- The "fitted cap" wrong-by-construction row has no raise site (`cap=` is required,
  `interventions/policy.py:189-198`). The scope page keeps it as a warning without a code.
- The two multi-arm tilt refusals that raise `DataError` (`interventions/incremental.py:116`,
  `longitudinal/regimen.py:1067`) keep their class under 3.1 step 4 and take
  `IMPLEMENTATION_GAP` with roadmap `X43`.
- The 8 candidate texts that frame a stochastic or continuous policy as the wrong question
  (`study.py:2805` first) are rewritten.

Q5: answered by 3.1 step 5.

## 9. RM42b (next row; requirements carried from the review)

RM42b ships the experimental status, the support rows, the gate, and their persistence. It
branches after RM42a merges. Its plan starts from this section and gets its own review.

### 9.1 Measure first (M2, M3)

Add a classify-only switch that records each fit's classification and raises nothing. Run the fast
suite, every notebook, every study runner and property module (including the default-band study
#67 and the bootstrap study #68) with it. Record the count of fits that the gate would refuse, by
group, in `RM42b-progress.md`, and give Eric the count with the Q1 decision. Tests pass
`experimental=True` only where they test an uncovered configuration's mechanics; no global
default. Examples move onto covered configurations (AGENT-BRIEF: examples show working
workflows). The measurement also covers withheld quantities (bands, bootstraps, plug-in spreads) and
runs a classify-only smoke of each study's subject and control fits (M3).

### 9.2 Status design (B1, M9)

- `StatusRecord.withholds_interval`; `supplies_inference` keeps meaning "an interval is supplied";
  a second predicate `is_labelled`; `precedent_status` reads every record, not only withholding
  ones; the `to_dict` "exactly one of `std_err` and `inference`" contract changes for a labelled
  supplying status. Every consumer listed in the review's B1 is updated.
- A withholding status wins at the estimate. The fit stamps a support label string on each
  `ParameterEstimate` (a label, not a status), so `to_dict`, `repr` and a saved estimate carry it.
- `BootstrapSummary` and the band carry their own support label.

### 9.3 Rows (B2, B3, M4, m5, m6, m9)

- Rows are explicit tuples of axis values plus pinned estimator options (DR-TMLE guard, reduction,
  reduced cross-fit, update order; `multiplier_kind`; C-TMLE strategy and design), not patterns.
- A test maps each study runner's and property module's configuration onto a row whose evidence
  names that same study.
- Classification runs at every fit, refit and retarget entry: a retarget reclassifies and keeps
  the opt-in, a refit inherits it, and a refit whose configuration changes refuses with
  `INFERENCE_GAP` without the opt-in; witness: the `_derived.py` risk-ratio retarget (M4).
- Studies outside the key (`omitted-variable-bound-se`, `calibration-slope-warning`) are an
  explicit exemption list or a row kind of their own.
- Known mechanisms are a per-factor qualifier on longitudinal fits.
- Learner class is an axis, matched by exact class (X58 request, 2026-10-14): the per-arm OAT row
  admits a fit only when its outcome and mechanism learners are exactly `ParametricOutcome` and
  `ParametricMechanism` (X58-plan.md 3.3, 3.5, 7).
- A status whose refusal comes from one sample's numerical failure (X58's `stack_failure_plugin`)
  declares `code=INVALID_DECLARATION` on its `StatusRecord`; RM42a added the field (default
  `INFERENCE_GAP`).
- The support page states how a mixed-family fit is classified.
- A target family needs an exact-law or theory row in `evidence.md` before the classifier can call
  a fit of it experimental; otherwise the fit is refused (m4).

### 9.4 Decisions for Eric

- Q1: the opt-in scope. DECIDED 2026-10-15 13:59 (Eric, card): opt-in required. A shipped
  configuration with no registered study fits only with `experimental=True`.
- B4: a declared disposition table, red key to (row, inference kind, disposition), with the
  dispositions "supported with a stated limit", "experimental" and "withheld", over positive-role
  cells only. The `X20-bootstrap` kinds are withheld. A test requires one entry per red positive
  cell of each row's evidence study.
- M1 (default since Q1, Eric may override: refused without the opt-in): whether an unstudied withholding configuration (C-TMLE paths outside the six studied rows,
  DR-TMLE with estimated weights, clustered fits below the floor) is refused without the opt-in, or
  keeps its point estimate as today. A `point_only` row exists only for a studied configuration.
- If Q1 goes to "intervals only", the withholding record it needs has no roadmap anchor (m11), so
  the anchor test reads only records with a `reopened_by`.

### 9.5 Persistence for RM42b

`TMLEConfig` gains an engine key (inventory 2.1), `experimental` and `configuration`; results gain
the support classification and `inference_assumptions`; the round-trip tests of 3.2 extend to an
experimental point and longitudinal fit, and `assert_round_trips` checks the label at
`experimental`.
