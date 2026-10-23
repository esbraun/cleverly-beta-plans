# X89 plan: readable result summaries (statsmodels-style output for every result seam)

Revision 1, 2026-10-23. Planning thread: cloud thread pxm3c4 ("Readable result summaries"),
plans branch `claude/project-thread-pxm3c4`. Base: cleverly-tmle main b276350 (after #471).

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
- The second is the parameter table: `coef`, `std err`, `z`, `P>|z|`, `[0.025`, `0.975]`.
- Notes follow under "Notes:" or "Warnings:", numbered `[1]`, `[2]`, each a sentence about a
  condition that applies to this fit (for example, a covariance assumption or a quasi-separation
  warning). Python warnings raised during the fit are separate.
- Secondary results (`get_margeff().summary()`, test results) reuse the same `Summary` class, so
  every printed object looks alike.
- `summary2()` gives the same content with the tables as DataFrames.

We take: the `Summary` object with `tables`, notes, `as_text()` and `as_html()`; the two-column
header; one parameter table layout everywhere; numbered notes that apply to this fit only; one
class for every seam. We change three things for our reader (`docs/development/writing-for-readers.md`,
a data scientist new to causal inference): plain column labels (`estimate`, `std. error`,
`95% CI`, `p-value`) instead of `coef`/`P>|z|`; notes in plain words with the library words of
that guide replaced; and cleverly-specific facts in the header (what is estimated, the comparison,
the support label, whether predictions are out of fold). We also record fit-time cleverly warnings
on the result and show them as notes, so a summary printed later still carries them.

## 3. Inventory of the seams (cleverly-tmle main b276350)

Observed by running the README quickstart, the longitudinal user-guide example, and every
`result.diagnostics.*` and `result.sensitivity.*` call on the quickstart fit
(scripts in the planning thread's scratch; outputs quoted in section 4).

| group | objects | today | main problems |
| --- | --- | --- | --- |
| A. setup | `CausalStudy`, `IdentifiedEffect`, `effect.available_methods()` (`MethodAvailability` tuple), `StudyProtocol`, `CausalData`, `LongitudinalData`, `SplitPlan`, `CrossFitPlan`, `Provenance` | `IdentifiedEffect.summary()` is a bare line list; `repr(IdentifiedEffect)` dumps every dataclass field on one 1,400-character line; `CausalStudy` has the default `<object at 0x...>` repr; `available_methods()` is a bare tuple of dataclasses | no header, no table of methods, no readable repr |
| B. point estimates | `TMLEResult` (TMLE, C-TMLE, DR-TMLE, adaptive IPTW, IPSI, g-computation, IPW, parametric g-formula), `TMLEResultSet`, `ParameterEstimate`, `CVTargeting`, `CTMLESelection`, `CTMLEDerivativeFit`, `CTMLEOutcomeAdaptiveFit`, `BootstrapResult`, `result.ratio(...)`/`contrast(...)` returns, `coefficients()`, `VariableImportanceResult` | `TMLEResult.summary()` prints 12 header lines as a run-on list (all four assumptions on one line, fold and data hashes, outcome scaling) before a one-row table; `repr()` is the whole summary; no support label in the table; `VariableImportanceResult` has no summary | the answer is at the bottom; long lines (up to 330 characters); jargon (fluctuation, nuisances); support label missing |
| C. longitudinal estimates | `LongitudinalResult` (LTMLE, SDR, survival, MSM, incremental, regimes), `StructuralNestedMeanResult`, `StructuralModelCheck`, `GFormulaReport`, `HazardBounds`, `LearnedRuleValue` output, `SupportReport`, `PolicySupport`, `IncrementalSupport`, `curve()`, `rmst()`/`rmtl()`, `bootstrap_band()` | layout differs from group B: the table comes first, then indented facts; column names differ (`estimate`/`std. error`/`p-value` here, `psi`/`std_err`/`p_value` in B); `support_limits` text carries a roadmap id "(X20)" | two layouts for one kind of object |
| D. checks of the fit | `AssessmentReport`, `ValidationReport`, `DiagnosticReport`, `ScoreCheck`, `CorrectionCheck`, `NuisanceDiagnostics`, `PositivityReport`, `WeightReport`, `InfluenceReport`, `truncation_curve()` (a bare DataFrame), `LongitudinalDiagnostics`, `LongitudinalNuisanceDiagnostics`, `LongitudinalScoreDiagnostics` | most have a summary with a title, tables and a `VERDICT:` line; the support table has 12 columns and a 300-character footnote; `InfluenceReport`, `truncation_curve()` and the three longitudinal diagnostics have no summary; `repr(AssessmentReport)` dumps nested dataclasses | inconsistent verdict wording (`VERDICT:`, `PASS:`, `Validation: PASS`); unexplained columns (`cal_slope`, `reg_slope`, `Kish / target`) |
| E. refutations | `RefutationResult`, `RefutationTest`, `PlaceboReading`/`SubsetReading`/`BandReading` text | a table with `rung` and `ok` columns, then one paragraph per test, then `VERDICT: none` | library words (`rung L0`, `ok -`, scatter ratio rho); paragraph lines of 250+ characters |
| F. sensitivity | `SensitivityBounds`, `BenchmarkResult`, `robustness_value()` (bare dict), `elements()` (`SensitivityElements`, no summary), `contour()` (bare DataFrame), `EValue`, `MarginalSensitivityBounds`, `tipping_gamma()`, `missingness()`, `SimulatedConfoundingResult` | mixed: some summaries, some bare dicts and frames; `MarginalSensitivityBounds` prints `breakdown gamma (bounds): None`; symbols (`cf_y`, `nu^2`, Riesz representer) in the main text | no common layout; the question each analysis answers is never stated |
| G. simulation and tooling | `StudyResult` (`cleverly.validation.simulation`), `EstimandSummary`, `PhaseProfile` | summary exists | lower priority; follow the shared layout |

Out of scope: exception and refusal messages (RM37, RM42a own their wording and codes), the
`warnings` text itself beyond recording it on the result (X88 (L) owns the current wording pass),
and plotting.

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

The same quickstart fit, default detail (section 7, decision D2):

```text
                         Effect estimate (TMLE)
==========================================================================
Question:      average effect of A    Rows:                         2,000
               (1 compared with 0)    Treated share:                0.507
Outcome:       Y (continuous)         Out-of-fold predictions:         no
Adjusted for:  W1, W2, W3, W4         Support label:            supported
Method:        targeted maximum       Date:                   23 Oct 2026
               likelihood (TMLE)      cleverly:                     0.1.6
==========================================================================
          estimate   std. error         95% CI        p-value
--------------------------------------------------------------------------
ate          1.513       0.0461   [1.422, 1.603]       <0.0001
==========================================================================
Notes:
[1] The outcome and treatment models were fitted and evaluated on the same
    rows. With flexible learners this can make the interval too narrow; pass
    cross_fit=True for out-of-fold predictions.
[2] The estimate is causal only if W1, W2, W3, W4 include every common cause
    of A and Y. result.sensitivity shows how strong a missing one would need
    to be to change the answer.
```

`summary(detail="full")` adds sections after the notes, each a two-column block or a bullet
list: Assumptions (one per line), Settings (outcome scaling, weight caps, fluctuation, learners),
Study description (the protocol fields or its fingerprint), and Record (data and fold hashes,
timestamp). Nothing that prints today is lost; it moves to the full detail.

The exact header labels and note wording are set per seam by the implementing thread under the
rules in section 6, and checked by the reviews in section 9. The mock-up fixes the layout.

## 6. The shared layer: `cleverly._summary` (thread T0)

A new private module, public through the returned objects only.

### Objects

```python
@dataclass(frozen=True)
class Note:
    code: str          # stable id, e.g. "in_sample_nuisances"; tests and users match on it
    text: str          # plain-language sentence(s); no markup
    kind: Literal["warning", "note"]   # warning: changes how to read a number

@dataclass(frozen=True)
class SummaryTable:
    columns: tuple[str, ...]
    rows: tuple[tuple[Cell, ...], ...]  # Cell holds the raw value and its display string
    title: str | None = None
    index: str | None = None            # name of the first (row label) column
    def to_frame(self) -> Any: ...      # raw values, caller's backend (pandas when installed)

@dataclass(frozen=True)
class Summary:
    title: str
    header: tuple[tuple[str, str], ...]          # (label, value) facts, rendered in two columns
    tables: tuple[SummaryTable, ...]
    notes: tuple[Note, ...] = ()
    reading: str | None = None                   # one verdict sentence, for checks only
    sections: tuple[SummarySection, ...] = ()    # detail="full" extras
    def as_text(self, width: int = 78) -> str: ...
    def as_html(self) -> str: ...
    def __str__(self) -> str: ...                # as_text()
    def _repr_html_(self) -> str: ...            # as_html()
    def __repr__(self) -> str: ...               # one line: <Summary: title, k tables, m notes>
    def __contains__(self, text: str) -> bool    # substring of as_text(), so `"x" in summary` reads naturally in tests
```

Decision D1 (Eric's card) fixes the return type. If Eric picks "keep a plain string", `summary()`
returns `as_text()` and each result gains `_repr_html_` from the same `Summary`; the module is
unchanged.

### Rendering rules (T0 implements, one place)

- Width 78 by default (statsmodels' width). Header facts and notes wrap to the width with
  `textwrap`; a value that is too long wraps inside its column. Tables never wrap; a table wider
  than the width widens the rules to the table's width.
- Numbers: one formatter, `format_number(value, kind)`, kinds `estimate` (4 significant figures),
  `std_error` (3 significant figures), `p_value` (`format_pvalue`: 4 decimals, floor `<0.0001`),
  `count` (thousands separator), `share` (3 decimals), `ratio`. Numeric cells right-aligned,
  labels left-aligned. Every cell keeps its raw value for `to_frame()`.
- Intervals print as `[lower, upper]` with the estimate's figures; the column label names the
  level (`95% CI`, or `90% CI` when `alpha=0.1`).
- A withheld value prints `-` and the summary adds the note that says why (the existing
  `inference_status` text, reworded under section 6.4).
- Rules: `=` above and below the header and around the parameter table, `-` under column labels,
  as statsmodels.
- HTML: one `<table>` per block, `html.escape` on every string, no CSS beyond `text-align` and a
  class name (`cleverly-summary`), so it reads in light and dark notebook themes. Notes are an
  `<ol>`.
- `utils/text.py` keeps its helpers (`format_table` and the residue formatters); T0 moves the
  table drawing into `_summary` and leaves thin wrappers only where a caller still needs them,
  then deletes the wrappers when the last seam thread migrates (T6 checks).

### Note rules

- A note appears only when its condition holds for this fit (statsmodels' rule). No standing
  caveat prints on every summary.
- Each note is in plain words under the replacement table in `writing-for-readers.md` ("outcome
  model", "treatment model", "out-of-fold predictions", "a cap on extreme weights"). It names the
  API argument that changes the situation when one exists.
- No roadmap or registry ids (`X20`, `F19`, `RM42`, `G39`, `T18`), no `" -- "`, no em dash, no
  repeated caveat within one summary.
- Every statistical claim in a note is checked against code, tests or a source by the Opus
  statistical-claim review of the thread that writes it (section 9). A note never claims more than
  the result's own fields support.
- Notes are data: `summary.notes` and a `notes()` method on each result return the same tuple, so a
  program can test `"in_sample_nuisances" in {n.code for n in result.notes()}`.

### Fit-time warnings

The estimators raise `PositivityWarning`, `ConvergenceWarning`, `WeightingWarning`,
`SparseInfluenceWarning` and others through `warnings.warn`. T0 adds a small recorder: the fit
entry points (`IdentifiedEffect.estimate`, `CausalStudy.estimate`, the estimator `.fit()`s) record
each cleverly warning class and message issued during the fit on the result, deduplicated by
(class, message). The warnings still go through `warnings.warn` unchanged. Each result's summary
shows the recorded ones as `warning` notes. T0 implements the recorder and wires it for
`TMLEResult`; T2 wires it for the longitudinal results. The recorder must not swallow, filter or
reorder the user's own warning filters (`warnings.catch_warnings(record=True)` is not usable for
this, because it hides the warnings from the user; use a `showwarning`-preserving wrapper or record
at the cleverly call sites; T0 chooses and tests both "user still sees it" and "result records it").

### One-line repr (decision D3)

`short_repr(obj, **facts)` renders `ClassName(key=value, ...)` within 100 characters, for example
`TMLEResult(ate=1.513, 95% CI [1.422, 1.603], n=2000, method=TMLE)`. Every result and report class
in section 3 uses it for `__repr__` and uses `Summary._repr_html_` for notebooks. Dataclasses that
are configuration (methods, specs) keep their generated repr.

### Detail levels (decision D2)

`summary(detail="short" | "full")`, default `"short"`. The existing `protocol="full" |
"fingerprint"` argument on `TMLEResult`, `LongitudinalResult`, `CausalResult` and
`IdentifiedEffect` folds into the full detail: `detail="full"` prints the protocol fields, and the
short detail prints the support label and, when a protocol is attached, one line naming its
fingerprint. The keyword `protocol=` is removed (alpha: no compatibility), with its callers,
tests and notebooks updated in the same PR.

## 7. Decisions for Eric (cards posted 2026-10-23 23:47Z)

| id | question | recommended | plan follows |
| --- | --- | --- | --- |
| D1 | What should `summary()` return? | a `Summary` object with text and HTML | recommended until Eric answers |
| D2 | How much should `summary()` print by default? | short default, `detail="full"` on request | recommended until Eric answers |
| D3 | What should typing a result's name show? | notebook: HTML summary; console: one line | recommended until Eric answers |

Decisions the plan takes without a card, because one option is clearly better on the merits or
the project rules settle it:

- Plain column labels, not `coef`/`P>|z|` (the reader rule in `writing-for-readers.md`).
- No `z` column. The p-value already carries it, and `z` is one more symbol for a reader who knows
  p-values. The `to_frame()` data keeps every field it has today; T1 adds `z` there only if it is
  missing and cheap.
- `to_frame()` keeps today's column names. It is the data interface, and its consumers are
  programs; renaming it would churn about 120 tests for no reader gain. (The `Summary` tables'
  own `to_frame()` uses the printed labels.)
- No LaTeX output in this row. `as_latex()` can follow later inside `_summary` without touching
  any seam.

## 8. Threads

All threads start from main after the X88 (L) library-wording PR (branch
`claude/project-thread-2awiof`, expected to merge 2026-10-24 01:00 to 02:00Z) and build on its
wording. T0 merges first; T1 to T5 then run in parallel; T6 runs last.

| thread | model | scope | files (main) |
| --- | --- | --- | --- |
| T0 foundation and pilot | Opus medium | `cleverly._summary` (section 6), the warning recorder, `short_repr`, the contract test (below), the pilot migration of `TMLEResult.summary()` and `__repr__`, `docs/architecture-invariants.md` entry "Printed summaries", a contributor section in `docs/development/contributing.md` ("Write a summary") | new `src/cleverly/_summary.py`, `utils/text.py`, `estimators/base.py` (TMLEResult only), `tests/unit/test_summary_contract.py` |
| T1 point estimates (rest of group B) | Opus medium | `TMLEResultSet`, `ParameterEstimate.__repr__`, `CVTargeting`, C-TMLE selection and fits, `BootstrapResult`, `ratio`/`contrast`/`coefficients` views (return a small result object with `summary()` and `to_frame()`), `VariableImportanceResult`; method-specific header facts and notes for C-TMLE, DR-TMLE, adaptive IPTW, IPSI, g-computation, IPW and parametric g-formula | `estimators/base.py` (not TMLEResult's summary), `estimators/ctmle.py`, `drtmle.py`, `iptw.py`, `inference/bootstrap.py`, `inference/results.py`, `inference/influence.py`, `variable_importance.py` |
| T2 longitudinal (group C) | Opus medium | `LongitudinalResult` into the group B layout, `StructuralNestedMeanResult` and `StructuralModelCheck`, `GFormulaReport`, `HazardBounds`, `LearnedRuleValue` results, `SupportReport`/`PolicySupport`/`IncrementalSupport`, `curve()`/`rmst()`/`rmtl()` views, warning recorder wiring | `longitudinal/estimator.py`, `structural.py`, `gformula.py`, `hazard.py`, `interventions/support.py`, `policy.py`, `incremental.py`, `study.py` (LearnedRuleValue output only) |
| T3 checks and refutations (groups D, E) | Opus medium | assessment, validation and diagnostic reports, score, correction, nuisance, positivity, weight and influence reports, `truncation_curve()` as an object, the three longitudinal diagnostics, `RefutationResult`; one verdict vocabulary across all of them (`reading` field: "passes", "fails", or "no pass or fail: no simulation study covers this kind of fit"); the `rung` and `ok` columns become a plain "backed by a simulation study" column | `assessment.py` (report classes), `validation/*.py`, `sensitivity/positivity.py`, `data/weighting.py`, `inference/sparse.py` |
| T4 sensitivity (group F) | Opus medium | every `result.sensitivity.*` return gets a `Summary`: the header states the question the analysis answers ("How strong would a missing confounder need to be to change the answer?"), the table gives the numbers, the notes give the assumptions in plain words; `robustness_value()` and `contour()` return small result objects (with `to_frame()` and mapping access to their current keys where a program reads them); `elements()` gets a summary; symbols move to `detail="full"` | `sensitivity/*.py` (not positivity), `assessment.py` facade return annotations only |
| T5 setup and tooling (groups A, G) | Sonnet medium | `CausalStudy` repr and a `summary()` (data rows, columns by role, design), `IdentifiedEffect.summary()` and repr, `available_methods()` returning a `MethodAvailabilityTable` with a summary, `StudyProtocol`/`Provenance`/`SplitPlan` summaries or reprs, `CausalData`/`LongitudinalData` repr, `StudyResult`, `PhaseProfile` | `study.py` (not LearnedRuleValue), `protocol.py`, `provenance.py`, `learners/crossfit.py`, `data/causal_data.py`, `longitudinal/data.py`, `validation/simulation.py`, `utils/phases.py` |
| T6 docs and notebooks | Sonnet medium, Opus medium accuracy review | re-execute every notebook and doc page whose printed output changed; `docs/user-guide/results-assessment.md` gets a "Reading a summary" section; README quickstart output; where a notebook hand-builds a print that the library summary now gives with the same plain labels, replace it with the summary call and run the X88 reader review on that page; delete leftover `utils/text.py` wrappers | `docs/`, `README.md`, notebooks |

T3 and T4 both touch `assessment.py`: T3 owns the report classes, T4 changes only facade return
annotations. Whichever merges second rebases. T1 and T2 share nothing but `_summary`. A thread that
needs a new feature in `_summary` adds it in its own PR with a test; a second thread needing the
same feature takes it from main (serialize, per the parallel-agents rule).

Each seam thread (T1 to T5):

1. Lists every object in its row of the section 3 table and checks the list against the code (new
   objects since b276350 join the scope).
2. Writes a short design note on its plans branch (header facts per object, table columns, every
   note with its trigger condition and plain wording), gets an Opus medium review on the branch,
   and fixes the findings.
3. Implements, registers each object in the contract test's fixture registry, updates every
   test that asserts on its old strings (assert on `Note.code`, table cells and header values
   rather than whole lines where possible), and runs the checks in CLAUDE.md.
4. Gets the Opus medium implementation review (statistical claims in notes included), fixes the
   findings, opens its PR once ready to merge, and admin-merges on green.

T1 to T5 do not re-execute notebooks (their code cells are unchanged, so the notebook gate passes);
T6 re-executes all of them once at the end, after the last seam merges.

### The contract test (T0, extended by each seam thread)

`tests/unit/test_summary_contract.py` holds a registry of fixtures, one per object in section 3,
each built on compact data with explicit learners (fast tier). For every entry it checks:

1. `summary()` returns a `Summary` (or a string, under D1's alternative) with a non-empty title,
   at least one table, and `as_text()` lines no wider than the width outside tables.
2. Fidelity: every number in the estimates table equals the object's own attribute at display
   precision (the test parses the cell's raw value; it does not reformat). A deliberate-mutation
   control swaps two rows' values and must fail this check.
3. `as_html()` parses with `html.parser`, and a string field containing `<script>` comes out
   escaped.
4. No `" -- "`, em dash, or roadmap or registry id (regex `\b(X|F|RM|G|T|S)\d+[a-z]?\b` outside
   the record section) in `as_text()` at either detail level.
5. `repr()` is one line of at most 100 characters.
6. Each `Note.code` is unique within the summary, and each note's text appears once.
7. `detail="full"` contains every header fact of `detail="short"`.

T0 seeds the registry with `TMLEResult`; each seam thread adds its objects. T6 adds a check that
the registry covers every public class in section 3 that has a `summary()` (an AST scan like the
one used for this inventory), so a new result class without a summary fails the fast suite.

## 9. Reviews and gates

- This plan: Opus medium review on the plans branch before the plans PR.
- Each seam thread: design note review and implementation review, both Opus medium. The
  implementation review reads every note for statistical accuracy (CLAUDE.md "Keep every
  statistical claim accurate"; `writing-for-readers.md` R7).
- No study runs or reruns. No threshold, seed, study artifact, or verdict changes: summaries
  display existing fields only. Any change that moves a registered study's result is out of scope
  and is a defect in the thread that made it.
- Validation tests are never weakened to fit a new layout. A test that asserted a whole line is
  rewritten to assert the same fact on the structured object (`Note.code`, a table cell, a header
  value), not deleted.
- Fast suite, ruff, mypy, `python -m tests.prose` (for doc changes), `nox -s docs` before each
  handoff, per CLAUDE.md.

## 10. Risks

| risk | handling |
| --- | --- |
| 512 `summary()` calls across 125 test files assert old strings | each seam thread rewrites its own; assertions move to structured fields where possible |
| a note simplifies a statistical condition into something false | Opus statistical-claim review per thread; the note rules in section 6; notes only state conditions the result's fields support |
| conflicts with X88 (L) and with notebooks | start after (L) merges; seam threads leave notebooks to T6 |
| header facts that are wrong for some method (for example "Treated share" on a continuous dose) | each header fact is computed by the seam's own code with a "not applicable, omit" rule; the contract fixtures cover each method |
| HTML that breaks in a dark theme or leaks unescaped user strings | no colors; `html.escape` everywhere; contract check 3 |
| fit-time warning recording changes what the user sees | contract test in T0 checks the user still receives each warning once with filters respected |

## 11. Done when

Every object in section 3 returns a `Summary` from `summary()`, renders in notebooks, has a one-line
repr, and is in the contract registry; the coverage check passes; notebooks and docs are
re-executed and reviewed; X89 leaves `docs/roadmap.md` if it was added there.
