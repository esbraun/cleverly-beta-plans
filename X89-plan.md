# X89 plan: readable result summaries (statsmodels-style output for every result seam)

Revision 2.2, 2026-10-24 (Eric 00:17Z: no library internals in summaries, section 5). Rev 2.1, 2026-10-24 (rev 1 2026-10-23, review REVISE; rev 2 re-review APPROVE WITH CHANGES,
new findings N1 to N5 and minors applied here; both in X89-plan-review.md). Planning thread: cloud thread pxm3c4 ("Readable
result summaries"), plans branch `claude/project-thread-pxm3c4`. Base: cleverly-tmle main b276350
(after #471). X89 is a TRACKER row (row 36), not a `docs/roadmap.md` row.

## 1. The ask

Eric, 2026-10-23 23:44Z: "consider the outputs from model fits, summaries, tests, refutations etc.
the output should not only include relevant objects (like the results) but also intelligible human
readable output with context like statsmodels
(https://www.statsmodels.org/v0.10.2/examples/notebooks/generated/discrete_choice_overview.html).
have different threads assess the different seams which return results to users and add this
structured guided context so users arent simply staring at matrices with column names. ask me for
clarifications where appropriate. generally follow statsmodels approaches".

Reading: every object a user gets back (fits, reports, tests, refutations, sensitivity analyses,
setup objects) gets one consistent printed form: a title, a header block of facts, one or more
tables, and numbered plain-language notes. The objects keep every value they hold today, and
`to_frame()` stays the data interface. This row changes how results are shown, never what is
computed.

## 2. What statsmodels does, and what we take

statsmodels (0.10 to 0.14) `results.summary()` returns a `Summary` object, not a string:

- `Summary.tables` is a list of `SimpleTable`; `Summary.extra_txt` holds the notes.
- `as_text()`, `as_html()`, `as_latex()`, `as_csv()`; `__str__` is `as_text()`, and
  `_repr_html_` makes a notebook render the HTML.
- The first table is a two-column header of `label: value` facts (Dep. Variable, Model, Method,
  Date, Time, No. Observations, Df Residuals, converged, Pseudo R-squ., Log-Likelihood, LLR p-value).
- The second is the parameter table: `coef`, `std err`, `z`, `P>|z|`, `[0.025`, `0.975]`, with
  fixed decimals per column.
- Notes follow under "Notes:" or "Warnings:", numbered `[1]`, `[2]`, each about a condition that
  applies to this fit. Python warnings raised during the fit are separate.
- Secondary results (`get_margeff().summary()`, test results) reuse the same class, so every
  printed object looks alike. `summary2()` gives the tables as DataFrames.

We take: the summary object with `tables`, notes, `as_text()` and `as_html()`; the two-column
header; one parameter-table layout everywhere with fixed decimals per column; numbered notes that
apply to this fit only; one class for every seam. We change four things for our reader
(`docs/development/writing-for-readers.md`, a data scientist new to causal inference): plain
column labels instead of `coef`/`P>|z|`; notes in plain words with that guide's library words
replaced; cleverly-specific header facts (what is estimated, the comparison, whether predictions
are out of fold); and fit-time cleverly warnings recorded on the result and shown as notes, so a
summary printed later still carries them. The one-line console repr replaces statsmodels'
`<object at 0x...>`.

## 3. Inventory of the seams (cleverly-tmle main b276350)

Observed by running the README quickstart, the longitudinal user-guide example, and every
`result.diagnostics.*` and `result.sensitivity.*` call on the quickstart fit, plus an AST scan of
classes defining `summary`, `to_frame`, `__repr__` or `describe`. 486 `.summary(` calls in 123
test files assert on today's strings.

| group | objects | today | main problems |
| --- | --- | --- | --- |
| A. setup | `CausalStudy`, `IdentifiedEffect` (`summary`, `summary_lines`), `CausalResult` (Protocol), `effect.available_methods()` (tuple of `MethodAvailability`, `methods.py`), `StudyProtocol`, `CausalData`, `LongitudinalData`, `SplitPlan`, `CrossFitPlan`, `Provenance`, `Replayability` (`assessment.py:1328`) | `IdentifiedEffect.summary()` lists assumptions one per line but has no header; `repr(IdentifiedEffect)` dumps every field on one 1,231-character line; `CausalStudy` has the default `<object at 0x...>` repr; `available_methods()` is a bare tuple | no header, no table of methods, no readable repr |
| B. point estimates | `TMLEResult` (TMLE, C-TMLE, DR-TMLE, adaptive IPTW, IPSI, g-computation, IPW, parametric g-formula), `TMLEResultSet`, `ParameterEstimate` (also what `ratio()`, `contrast()` return), `BootstrapSummary`, `CVTargeting`, `CTMLESelection`, `CTMLEDerivativeFit`, `CTMLEOutcomeAdaptiveFit`, `AdaptiveIPTWFit`, `ReducedFit`, `coefficients()`, `influence_frame()`, `repeat_spread()` (dict), `VariableImportanceResult`, `SuperLearnerDiagnostics` | `TMLEResult.summary()` prints 11 fact lines as a run-on list (all four assumptions on one line, fold and data hashes, outcome scaling) before a one-row table; `repr()` is the whole summary; `BootstrapResult.summary(name, alpha, ...)` is a computation, not a printout; `VariableImportanceResult` has no summary | the answer is at the bottom; lines up to 330 characters; jargon (fluctuation, nuisances) |
| C. longitudinal estimates | `LongitudinalResult` (LTMLE, SDR, survival, MSM, incremental, regimes), `MSMRegimenFit`, `StructuralNestedMeanResult`, `StructuralModelCheck`, `StructuralDiagnostics`, `GFormulaReport`, `HazardBounds`, `LearnedRuleValue` results, `SupportReport`, `RegimeSupport`, `PolicySupport`, `IncrementalSupport`, `curve()`, `rmst()`/`rmtl()`, `incidence_total()`, `bootstrap_band()`, `repeat_spread()` | layout differs from group B: the table comes first, then indented facts; column names differ (`estimate`/`std. error`/`p-value` here, `psi`/`std_err`/`p_value` in B); `support_limits` text carries "(X20)" from `_support_rows.py:2203, 2234` | two layouts for one kind of object |
| D. checks of the fit | `AssessmentReport`, `ValidationReport`, `DiagnosticReport`, `AssessmentItem`, `AssessmentCapability` (`result.diagnostics.capabilities`), the two facades (`DiagnosticsFacade`, `SensitivityFacade`, default repr), `ScoreCheck`, `CorrectionCheck`, `NuisanceDiagnostics`, `NuisanceModelReport`, `PositivityReport`, `WeightReport`, `InfluenceReport`, `truncation_curve()` (bare DataFrame), `LongitudinalDiagnostics`, `LongitudinalNuisanceDiagnostics`, `LongitudinalScoreDiagnostics` | most have a title, tables and a verdict line; the overlap table has 12 columns and a 300-character footnote; `InfluenceReport`, `truncation_curve()` and the three longitudinal diagnostics have no summary; `repr(AssessmentReport)` dumps nested dataclasses | inconsistent verdict wording (`VERDICT:`, `PASS:`, `Validation: PASS`); unexplained columns (`cal_slope`, `reg_slope`, `Kish / target`) |
| E. refutations | `RefutationResult`, `RefutationTest`, the reading texts (`validation/_readings.py`) | a table with `rung` and `ok` columns, then one long paragraph per test, then `VERDICT: none` | library words (`rung L0`, `ok -`, scatter ratio rho); lines of 250+ characters |
| F. sensitivity | `SensitivityBounds`, `BenchmarkResult`, `robustness_value()` (dict), `elements()` (`SensitivityElements`, no summary), `contour()` (DataFrame), `EValue`, `MarginalSensitivityBounds`, `tipping_gamma()` (bare `float \| None`, `sensitivity/missingness.py:917`), `missingness()`/`missingness_tilt()` (DataFrame, `:432`), `SimulatedConfoundingResult` | some summaries, some bare dicts, floats and frames; `MarginalSensitivityBounds` prints `breakdown gamma (bounds): None`; symbols (`cf_y`, `nu^2`, Riesz representer) in the main text | no common layout; the question each analysis answers is never stated |
| G. simulation and tooling | `StudyResult`, `EstimandSummary` (`validation/simulation.py`), `PhaseProfile` | summary exists | follow the shared layout |

Out of scope: exception and refusal messages (RM37 and RM42a own them), the wording of warning
messages beyond recording them (X88 (L) owns the current pass), and plotting.

### 3.1 Per-object decision

"Summary" means `summary()` returns the shared summary and the class gets the one-line repr and
the notebook HTML. "Repr" means one-line repr and notebook HTML only (a component reached through
a parent whose summary shows it). "Object" means the bare return becomes a small result object
that keeps the old access (mapping keys, `float()`, or frame methods the docs use) and adds
`summary()` and `to_frame()`. "Fold" means the parallel text API is removed and its callers read
the summary.

| decision | objects |
| --- | --- |
| Summary | `CausalStudy`, `IdentifiedEffect`, `TMLEResult`, `TMLEResultSet`, `ParameterEstimate`, `CVTargeting`, `CTMLESelection`, `VariableImportanceResult`, `LongitudinalResult`, `StructuralNestedMeanResult`, `StructuralModelCheck`, `GFormulaReport`, `HazardBounds`, `SupportReport`, `PolicySupport`, `IncrementalSupport`, every group D report, `RefutationResult`, every group F result, `StudyResult`, `PhaseProfile`, `StudyProtocol`, `Replayability` |
| Repr | `MethodAvailability`, `CTMLEDerivativeFit`, `CTMLEOutcomeAdaptiveFit`, `AdaptiveIPTWFit`, `ReducedFit`, `SuperLearnerDiagnostics`, `MSMRegimenFit`, `StructuralDiagnostics`, `RegimeSupport`, `NuisanceModelReport`, `AssessmentItem`, `AssessmentCapability`, `RefutationTest`, `BootstrapSummary`, `EstimandSummary`, `CausalData`, `LongitudinalData`, `SplitPlan`, `CrossFitPlan`, `Provenance`, the two facades (repr lists the operations available on this fit) |
| Object | `available_methods()` (tuple subclass `MethodAvailabilities`, so iteration and indexing keep working), `robustness_value()` (mapping access to `rv`, `rva`, `max_bias`), `contour()`, `truncation_curve()`, `missingness_tilt()` (each a frame-holding object with `to_frame()`; the thread that changes the return type fixes the doc cells that call frame methods on them, per 8.3), `robustness_value()` mapping keeps its full status-dependent key set (the second key is `spread_name("rva", status)`, for example `rv_plugin_interval`, `sensitivity/omitted_variable.py:3236`), `repeat_spread()` (mapping access) |
| Unchanged return | `tipping_gamma()` keeps returning `float | None` (statsmodels returns bare scalars for scalar tests; `docs/examples/survey-nonresponse.ipynb` and `test_post_fit_assessment_battery.py` read `is None` and format it), and the parent sensitivity report's summary explains the value and the no-crossing case; `ratio()`, `contrast()`, `rmst()`, `rmtl()` keep returning `ParameterEstimate` (which gains `summary()`); `curve()`, `incidence_total()`, `influence_frame()`, `coefficients()`, `bootstrap_band()` keep returning frames (their parent summary shows them at `detail="full"`) |
| Fold | `IdentifiedEffect.summary_lines()`, `CTMLESelection.describe()`, `GFormulaReport.describe()`, `TMLEConfig.describe()`, `LongitudinalConfig.describe()`, `StructuralConfig.describe()`, `FittedTuner.describe()` (`interventions/tuning.py`, owned by T2) (folded into the owning summary's sections; `CalibrationScope.describe()` and the `Provenance.describe()` lines stay as internal builders) |
| Rename | `BootstrapResult.summary(name, alpha, ...)` becomes `BootstrapResult.interval(...)`, since it computes a `BootstrapSummary`; `BootstrapResult` gains a printing `summary()` |

A seam thread that finds an object this table misses (new since b276350, or overlooked) decides it
under the same rules in its design note.

## 4. Today's output, for reference

The quickstart fit (`make_linear_ate(n=2_000, seed=7)`, linear models, `cross_fit=False`):

```text
Targeted maximum likelihood estimation
======================================
n = 2000; covariates = 4; P(A=1) = 0.5065
causal estimand: average treatment effect, E[Y^a] - E[Y^reference]
identification: explicit-adjustment; E_W[E(Y | A=a, W)] - E_W[E(Y | A=0, W)] for a in [1]
required nuisances: outcome_regression, treatment_mechanism
identification assumptions: consistency: Y = Y^a when A = a; no interference: ... (one 330-character line)
causal study protocol: absent
outcome family: gaussian; fluctuation: logistic (iterative)
TMLE (in-sample nuisances): nuisances fitted in-sample (cross_fit=False)
propensity truncated to [0.01471, 0.9853]; ATT/ATC to [0.025, 0.975]
outcome scaled from [-5.073, 9.84] to [0, 1]
data aaec690cefdd63fa | folds 50bd136f9fb931cb | cleverly 0.1.6 | 2026-10-23T23:46:11+00:00

estimand  psi     std_err  95% CI            p_value
--------  ------  -------  ----------------  -------
ate       1.5129  0.04612  [1.4225, 1.6033]  <1e-4
```

The longitudinal example (`make_longitudinal(n=2_000, seed=11)`) prints the table first and the
facts after it, indented, with different column names.

## 5. Target output

The same quickstart fit, default detail (decision D2):

```text
                         Effect estimate (TMLE)
==========================================================================
Question:      average effect of A    Rows:                         2,000
               (1 compared with 0)    Treated share:                0.507
Outcome:       Y (continuous)         Out-of-fold predictions:         no
Adjusted for:  W1, W2, W3, W4         Outcome model:   linear regression
Method:        targeted maximum       Treatment model:          logistic
               likelihood (TMLE)                                regression
==========================================================================
           estimate   std. error           95% CI    p-value
--------------------------------------------------------------------------
ate           1.513        0.046   [1.422, 1.603]    <0.0001
==========================================================================
```

No note prints here, because no note's condition holds: the fit is supported, every estimate
supplies inference, no cleverly warning was raised, and no cap on extreme weights moved a unit.
Examples of conditional notes (T0 and the seam threads fix the final wording and triggers):

- `experimental` (an estimate is experimental): "No validation study covers this kind of fit, so
  `cleverly` marks ate experimental. The numbers are computed the same way; treat the interval with
  more caution." The row keeps its per-row mark (section 6.3).
- `in_sample_flexible` (cross-fitting off and a learner outside a parametric allow-list that T0
  defines in `_summary.vocabulary`, seeded from `PER_ARM_PARAMETRIC_OPTIONS`,
  `estimators/ctmle.py:699`, the only classification today; an unknown learner counts as flexible): "The outcome and treatment models were
  fitted and evaluated on the same rows. With flexible learners this can make the interval too
  narrow; pass cross_fit=True for out-of-fold predictions." It does not fire on the quickstart's
  linear and logistic regressions.
- `weights_capped` (the cap on extreme weights clipped at least one unit), `no_inference` (a
  status that withholds or replaces the interval; wording from `STATUS_RECORDS`), and one note per
  recorded fit-time warning.

The unmeasured-confounding assumption is not a note: it holds for every fit, so it prints in the
Assumptions section at `detail="full"`, one assumption per line, with a pointer to
`result.sensitivity` only when that fit's capability table reports an available sensitivity
operation.

`summary(detail="full")` adds sections after the notes: Assumptions (one per line, in plain
words), Settings that change how to read the numbers (the cap on extreme weights and how many rows
it touched, the outcome's declared range, the learners, the number of folds), and Study
description (the protocol fields themselves).

**No library internals in any summary, at either detail (Eric, 2026-10-24 00:17Z: "dont include
library arcana like hashes etc - just the parts relevant to the analysis").** A summary prints
only facts about the question, the data, the method choices a reader made, the numbers, and the
caveats that apply. It never prints data or fold hashes, protocol fingerprints, the cleverly
version, timestamps, seeds, internal names of the targeting step (fluctuation family,
"iterative", pooled targeting), registry or rung ids, or cache keys. These stay on the object
(`result.provenance`, `result.protocol`, `result.split_plan`, `replayability`) for programs and
for saving. The contract test (8.2 item 4) adds a check: no hex string of 12 or more characters,
no version string, no ISO timestamp, and no vocabulary-listed internal term in `as_text()` at
either detail.

## 6. The shared layer: `cleverly._summary` (thread T0)

A new private module. Users meet it through the returned objects only.

### 6.1 Objects

```python
@dataclass(frozen=True)
class Note:
    code: str          # stable id from the vocabulary (6.4); tests and programs match on it
    text: str          # plain-language sentence(s); no markup
    kind: Literal["warning", "note"]   # warning: changes how to read a number

@dataclass(frozen=True)
class SummaryTable:
    columns: tuple[str, ...]
    rows: tuple[tuple[Cell, ...], ...]  # Cell holds the raw value and its display string
    title: str | None = None
    index: str | None = None            # name of the first (row label) column
    def to_frame(self) -> Any: ...      # raw values; pandas when installed, else a dict of lists

class Summary(str):
    """The printed summary. Its str value is as_text() at the default width."""
    title: str
    header: tuple[tuple[str, str], ...]          # (label, value) facts, rendered in two columns
    tables: tuple[SummaryTable, ...]
    notes: tuple[Note, ...]
    reading: str | None                          # one verdict sentence, for checks only
    sections: tuple[SummarySection, ...]         # detail="full" extras
    def as_text(self, width: int = 78) -> str: ...
    def as_html(self) -> str: ...
    def _repr_html_(self) -> str: ...            # as_html()
    def __repr__(self) -> str: ...               # the text, as statsmodels' Summary
```

`Summary` subclasses `str` (review finding 15): `print(result.summary())`, `in`, `re.search`,
`.splitlines()` and `==` on text keep working, so the 486 test calls change only where the text
changes, and a user who wants a string has one. Under decision D1's alternative ("keep a plain
string") the same class serves, minus `_repr_html_` on the summary itself. `Summary.__repr__` returns the text, so typing `result.summary()` in a
console prints the table rather than one quoted, escaped line; contract item 5 (one-line repr)
applies to result objects, not to `Summary`. Attributes are set once in `__new__` and kept
read-only through properties over a private tuple; `__getnewargs_ex__` makes it pickle, and T0
tests a pickle round trip and equality. In docs the object is
called "the summary"; the class name stays private to avoid a clash with `BootstrapSummary` and
`EstimandSummary`.

### 6.2 Rendering rules

- Width 78 by default (statsmodels' width). Header facts and notes wrap to the width with
  `textwrap`; a long value wraps inside its column. Tables never wrap; a wider table widens the
  rules to the table's width.
- Numbers: fixed decimals per column, as statsmodels. For an estimates table the decimals of the
  estimate, the interval and the spread come from the spread's magnitude (enough decimals to show
  two significant figures of the smallest spread in the table, within 2 to 6 decimals), so an
  estimate and its interval always share decimals. P-values use `format_pvalue` (4 decimals,
  floor `<0.0001`). Counts get a thousands separator. Diagnostic residue keeps the existing
  `format_negligible`/`format_within` rules pinned by `tests/unit/test_diagnostic_summary_stability.py`.
  Every cell keeps its raw value for `to_frame()`.
- Spread columns take their names from `spread_name` and `spread_columns()`, mapped to plain words
  by one table in `_summary.vocabulary` (`std_err` to "std. error", `bootstrap_sd` to "bootstrap
  SD (diagnostic)", the plug-in interval to "plug-in range (diagnostic)", and so on). A table that
  mixes inferential and non-inferential estimates keeps the star rule of
  `docs/architecture-invariants.md` (inference status section): the non-inferential rows are
  starred, their spread prints under the diagnostic label, and a `no_inference` note gives the
  status text from `STATUS_RECORDS`. T0 amends that invariant's paragraph to name `_summary` as
  the single place that applies it.
- The interval column label names its level from the estimate (`95% CI`, `90% CI`). `summary()`
  takes no `alpha=` in this row.
- Rules: `=` above and below the header and around the parameter table, `-` under column labels.
- HTML: one `<table>` per block, `html.escape` on every string (labels, user column names,
  estimand names, notes), no CSS beyond `text-align` and the class `cleverly-summary`, so it reads
  in light and dark notebook themes. Notes are an `<ol>`.
- `_repr_html_` renders a summary built from fields the result already holds. It computes no new
  diagnostic and raises no warning (the current `TMLEResult.summary()` calls `score_verdict`,
  `estimators/base.py:1808`; T0 caches that verdict at fit time or reads the stored check).
- `utils/text.py` keeps the residue formatters; T0 moves table drawing into `_summary`, and T6
  deletes `format_table` once nothing calls it.

### 6.3 Support labels

The support-label contract stays (`docs/user-guide/results-assessment.md`, "support" section;
`tests/unit/test_support_label.py::TestAGoldenCopy`): a supported estimate is unmarked, an
experimental one carries its mark in its row and in `repr(estimate)`, and its explanation prints
as an `experimental` note. No header fact states the label, because one fact is wrong for a
result that mixes supported and experimental estimates. T0 restates the golden witness on the
structured summary (same numbers; no label cell or note on a supported fit; label cell and note on
an experimental one). It does not regenerate the golden file to fit new text. The user-guide table
changes in the same PR.

### 6.4 Shared vocabulary

`_summary.vocabulary` holds every shared string as constants: header labels ("Question",
"Outcome", "Adjusted for", "Method", "Rows", "Out-of-fold predictions", "Outcome model", "Treatment model", and
the longitudinal and sensitivity additions T0 can foresee), the spread-label map (6.2), the note
codes with their kinds, and the evidence words for checks (6.6). Seam threads use these constants
and add new ones only through a PR that changes `vocabulary` and its test, which the next thread
takes from main. This keeps parallel threads from inventing two words for one thing (AGENT-BRIEF,
"Parallel agents").

### 6.5 Fit-time warnings

cleverly raises 45 `warnings.warn` calls in 22 files, some as its own classes (`PositivityWarning`,
`ConvergenceWarning`, `WeightingWarning`, `SparseInfluenceWarning`, `MonteCarloWarning`,
`ParameterSpaceWarning`) and some as plain `UserWarning`. A `showwarning` wrapper cannot record
them reliably (filters and the once-per-location registry hide repeats, it is process-global, and
warnings raised in joblib workers never reach it). T0 instead:

1. Adds `cleverly._warnings.warn(message, category, *, stacklevel)`. It appends
   `(category, message)` to the recorder in a `ContextVar` when one is active, then calls
   `warnings.warn` with the stack level adjusted so the location users see is unchanged. It reuses
   `_caller_outside_package()` (`inference/sparse.py:422`) where that site uses it today.
2. Converts every `warnings.warn` in `src/cleverly` to the helper and keeps each warning's
   category unchanged (reclassifying plain `UserWarning` sites is out of scope). All 45 sites count; a site whose warning is not about the fit (an import
   or configuration warning) is marked `record=False`.
3. Activates the recorder in the fit entry points (`IdentifiedEffect.estimate`,
   `CausalStudy.estimate`, each estimator's `fit`) and stores the deduplicated records on the
   result.
4. In `utils/parallel.py:map_parallel`, runs each task under its own recorder and returns the
   records with the result, and the parent merges them in task order, so `n_jobs=1` and `n_jobs=2`
   record the same set.

5. Adds `_warnings.suppressed()`, a context that both silences warnings and suspends recording, and
   uses it at the four places that silence warnings on purpose today: bootstrap replicates
   (`inference/bootstrap.py:758`, reached inside `TMLE.fit`), simulation replications
   (`validation/simulation.py:898`), structural refits on perturbed panels
   (`longitudinal/structural.py:1744`, `:2538`), and the re-draw in `learners/crossfit.py:838`. A
   nested fit (a bootstrap replicate, a C-TMLE inner fit, a refutation or sensitivity refit)
   records only on its own result, never on the parent's.

Tests (T0): a bootstrap fit whose replicates warn records only the main fit's warnings; the same fit twice under default filters records the same notes; `n_jobs=1` and
`n_jobs=2` record the same notes; under `simplefilter("ignore")` the result still records and the
user sees nothing; under `simplefilter("error")` the fit raises as today; the warning's reported
file and line are unchanged; a deliberate-mutation control that drops the recorder call fails the
"records" test.

### 6.6 Checks and refutations vocabulary (used by T3)

One mapping from rung to plain evidence words, for the column that replaces `rung` and `ok`:
L0 "description only, no pass or fail", L1 "compared with a stated reference; how often it fails a
correct fit is not measured, so no pass or fail" (a verdict needs L2 or above,
`validation/refute.py:508`), L2 "pass or fail from an exact reference or a simulation study of this kind of fit",
L3 "as L2, with an external package's result beside it". The reading sentence of a test is worded
per rung from the same mapping (`validation/refute.py:12-14`).

### 6.7 One-line repr (decision D3)

`short_repr(obj, **facts)` renders `ClassName(key=value, ...)` within 100 characters, for example
`TMLEResult(ate=1.513, 95% CI [1.422, 1.603], n=2000, method=TMLE)`. Every class marked Summary or
Repr in 3.1 uses it. Configuration dataclasses (methods, specs, grids, learner settings) keep their
generated repr, because `_assessment_cache.py:86` keys operation arguments by `repr(value)`; T0
adds a test that two different argument objects of every type the cache sees produce different
keys.

### 6.8 Detail levels (decision D2)

`summary(detail="short" | "full")`, default `"short"`. The `protocol="full" | "fingerprint"`
argument on `TMLEResult`, `LongitudinalResult`, `CausalResult` and `IdentifiedEffect` is removed in
T0, in one PR for all four so the Protocol stays consistent, with its 25 call sites in src, tests
and docs: `detail="full"` prints the protocol fields, and the short detail prints none of it (no
fingerprint at either detail; section 5).

## 7. Decisions

### 7.1 Eric's decisions (cards answered 2026-10-24 00:16Z to 00:17Z, all as recommended)

| id | question | recommended | Eric chose |
| --- | --- | --- | --- |
| D1 | What should `summary()` return? | a summary object with text and HTML | the recommended option |
| D2 | How much should `summary()` print by default? | short default, `detail="full"` on request | the recommended option |
| D3 | What should typing a result's name show? | notebook: HTML summary; console: one line | the recommended option |

### 7.2 Taken in the plan

- Plain column labels, not `coef`/`P>|z|` (`writing-for-readers.md`).
- No `z` column in the printed table; the p-value carries it. `to_frame()` keeps every field it
  has today.
- `to_frame()` keeps today's column names. It is the data interface for programs.
- No LaTeX output in this row; `as_latex()` can follow inside `_summary` alone.
- Reviews are Opus medium. AGENT-BRIEF's merge rule names an Opus high implementation review, but
  Eric's project instructions, which are newer and govern, assign implementation reviews to Opus
  medium and forbid Opus high (review finding 13).

## 8. Threads

All threads start from main after the X88 (L) library-wording PR (branch
`claude/project-thread-2awiof`, expected to merge 2026-10-24 01:00 to 02:00Z) and build on its
wording. T0 merges first; T1 to T5 then run in parallel; T6 runs last, after T1 to T5 merge.

### 8.1 Ownership

| thread | model | scope | files it owns |
| --- | --- | --- | --- |
| T0 foundation and pilot | Opus medium | `_summary` (6.1 to 6.4, 6.7, 6.8), `_warnings` and the conversion of all 45 warning sites with recorder wiring in every fit entry point and `map_parallel` (6.5), `protocol=` removal in all four signatures, the contract test framework (8.2), the `TMLEResult` summary and repr including the hook `_summary_facts()` on the estimator side (`estimators/*.py`, which T1 owns) that each estimator overrides, the support-label witness restatement and the user-guide support table, the invariant amendment, a contributor section "Write a summary" in `docs/development/contributing.md` | new `src/cleverly/_summary.py`, `src/cleverly/_warnings.py`, `utils/text.py`, `utils/parallel.py`; in `estimators/base.py` the `TMLEResult` output methods; the warning call sites and fit entry points wherever they sit (one-line edits only); the `summary` signatures in `study.py` and `longitudinal/estimator.py`; `tests/unit/test_summary_contract.py`, `tests/unit/summary_fixtures/__init__.py` and `.../point_tmle.py` |
| T1 point estimates (group B) | Opus medium | the rest of group B per 3.1: method-specific `_summary_facts()` overrides (in `estimators/*.py`, not `methods.py`) and notes for C-TMLE, DR-TMLE, adaptive IPTW, IPSI, g-computation, IPW and parametric g-formula; `TMLEResultSet`; `ParameterEstimate.summary()` and repr; `BootstrapResult` rename and summary; `repeat_spread()`; `VariableImportanceResult`; `SuperLearnerDiagnostics`; the roadmap ids in `_support_rows.py` user text (moved into code comments, wording kept) | `estimators/*.py` except `TMLEResult` output, `inference/bootstrap.py`, `inference/results.py`, `inference/influence.py`, `variable_importance.py`, `learners/super_learner.py`, `_support_rows.py` (user-facing text only), `summary_fixtures/point_methods.py` |
| T2 longitudinal (group C) | Opus medium | group C per 3.1, in the group B layout | `longitudinal/*.py` (except `data.py`), `interventions/support.py`, `policy.py`, `incremental.py`, `learned.py`, `tuning.py`, `study.py` (`LearnedRuleValue` output only), `summary_fixtures/longitudinal.py` |
| T3 checks and refutations (D, E) | Opus medium | group D and E per 3.1, one verdict vocabulary (6.6), `truncation_curve()` object, facade and capability reprs | `assessment.py` (report classes, items, capabilities, facades, `Replayability`), `validation/*.py` except `simulation.py`, `sensitivity/positivity.py`, `data/weighting.py`, `inference/sparse.py`, `summary_fixtures/checks.py` |
| T4 sensitivity (F) | Opus medium | group F per 3.1: each summary states the question the analysis answers, the table gives the numbers, the notes give the assumptions in plain words; symbols at `detail="full"` | `sensitivity/*.py` except `positivity.py`; in `assessment.py` only the facade methods' return annotations; `summary_fixtures/sensitivity.py` |
| T5 setup and tooling (A, G) | Opus medium (identification wording and simulation verdicts are statistical-claim judgment) | group A and G per 3.1: `CausalStudy` summary (rows, columns by role, design), `IdentifiedEffect` summary in plain words (the question, the conditions, which the data can check), `available_methods()` object, protocol and provenance summaries, data and plan reprs, `StudyResult`, `PhaseProfile` | `study.py` (except `LearnedRuleValue` output and the T0 signature change), `methods.py` (`MethodAvailability` and `available_methods` only), `protocol.py`, `provenance.py`, `learners/crossfit.py`, `data/causal_data.py`, `longitudinal/data.py`, `validation/simulation.py`, `utils/phases.py`, `summary_fixtures/setup.py` |
| T6 docs and notebooks | Sonnet medium, Opus medium accuracy review | re-execute every notebook and doc page whose printed output changed; `docs/user-guide/results-assessment.md` gets a "Reading a summary" section; README quickstart output; where a notebook hand-builds a print that the library summary now gives with the same plain labels, replace it with the summary call and run the X88 reader review on that page; remove `format_table`; add the coverage check (8.2 item 8) | `docs/`, `README.md`, notebooks, `utils/text.py` |

T3 and T4 meet in `assessment.py` only at facade annotations; whichever merges second rebases. A
thread that needs a new `_summary` feature or vocabulary entry adds it in its own PR with a test,
and the others take it from main.

### 8.2 The contract test

`tests/unit/test_summary_contract.py` discovers fixtures from the modules in
`tests/unit/summary_fixtures/`, one module per thread, so parallel PRs do not edit one file. Each
fixture builds its object on compact data with explicit learners (fast tier). Every estimates
table fixture has at least two rows with distinct values. For every fixture:

1. `summary()` returns the summary with a non-empty title and at least one table, and every
   `as_text()` line outside tables fits the width.
2. Fidelity: the test parses each displayed number from the display string and compares it with
   the value read independently through the object's `to_frame()` (or the documented attribute),
   within half a unit of the displayed last place, matching rows by estimand name. Two
   deliberate-mutation controls must fail it: a renderer that swaps two rows' values, and one that
   swaps the estimate and spread columns.
3. HTML: `as_html()` parses with `html.parser`; a fixture whose covariate and estimand names
   contain `<script>` shows them escaped in the HTML and verbatim in the text.
4. House style on cleverly-authored strings only (title, labels, note texts, reading, section
   headings, with user-supplied names replaced by a placeholder before the check): no `" -- "`, no
   em dash, no roadmap, registry or rung id (pattern covering `X`, `F`, `RM`, `G`, `T`, `S`, `B`
   and `L` followed by digits, and `BP`). A fixture with a user covariate named `X1` passes.
   No library internals (section 5): no hex string of 12 or more characters, no version string,
   no ISO timestamp, no vocabulary-listed internal term, at either detail. A mutation control that
   adds the data hash to the header fails it.
5. `repr()` is one line of at most 100 characters.
6. Each `Note.code` is unique within a summary and comes from the vocabulary; each note text
   appears once.
7. `detail="full"` contains every header fact of `detail="short"`.
8. (T6) Coverage: every class in `cleverly.__all__` and every public class in `src/cleverly`
   that defines `to_frame` or `to_dict` or is marked Summary or Repr in 3.1 has a fixture; every
   `Note` code in the vocabulary is produced by at least one fixture, so a note's text is checked
   by items 4 and 6.

Rewritten tests: a test that asserted a whole line now asserts the same fact on the structured
summary (`Note.code`, a table cell, a header value). Each negative assertion (`"x" not in s`) is
paired with a positive witness in the same test that would fail if the summary lost the section
the negative looks in. Validation tests are never weakened.

### 8.3 Each seam thread (T1 to T5)

1. Checks its rows of 3 and 3.1 against the code; new objects join under the same rules.
2. Writes a short design note on its plans branch: header facts per object, table columns, every
   note with its trigger condition and plain wording, and any return-type change with the docs
   cells it breaks. Gets an Opus medium review on the branch and fixes the findings.
3. Implements, adds its fixtures, updates the tests that assert its old strings, and runs the
   CLAUDE.md checks. A thread that changes a return type greps `docs/` and runs
   `pytest -q tests/unit/test_documentation_runtime.py -k <stem> -m slow` for each notebook that
   calls it, and fixes the doc code in the same PR. Otherwise it leaves notebook outputs to T6.
4. Gets the Opus medium implementation review (every note read for statistical accuracy), fixes
   the findings, opens its PR when ready to merge, and admin-merges on green.

## 9. Reviews and gates

- This plan: Opus medium review on the plans branch (done, X89-plan-review.md), then the plans PR.
- No study runs or reruns. No threshold, seed, study artifact, or verdict changes. Any change that
  moves a registered study's result is a defect in the thread that made it.
- Fast suite, ruff, mypy, `python -m tests.prose` for doc changes, `nox -s docs` before each
  handoff, per CLAUDE.md.

## 10. Risks

| risk | handling |
| --- | --- |
| 486 `summary()` test calls assert old strings | `Summary` is a `str`; each seam thread rewrites only the asserts its text change breaks, moving them to structured fields |
| a note simplifies a statistical condition into something false | Opus statistical-claim review per thread; notes state only conditions the result's own fields support |
| a printed spread reads as inference when it is a diagnostic | labels from `spread_name`/`STATUS_RECORDS` (6.2); diagnostic-status fixture |
| the warning recorder changes what users see or depends on `n_jobs` | call-site helper, worker records returned as data, four tests and a mutation control (6.5) |
| conflicts with X88 (L) and between threads | start after (L) merges; ownership table; shared vocabulary; per-thread fixture modules |
| header facts wrong for some method (a treated share on a continuous dose) | each fact computed by the seam's `_summary_facts()` with an omit rule; fixtures per method |
| HTML that leaks user strings or breaks in dark themes | `html.escape` everywhere; no colors; contract item 3 |
| return-type changes break doc cells | 3.1 keeps old access; slow notebook tests per affected stem in the changing thread |

## 11. Done when

Every object in 3.1 has its decided form; every summary-bearing object is in the contract fixtures
and the coverage check passes; notebooks and docs are re-executed and pass their reader and
accuracy reviews; TRACKER row 36 reads DONE.
