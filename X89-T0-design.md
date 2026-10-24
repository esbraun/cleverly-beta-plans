# X89 T0 design note: summary layer, warning recorder, TMLEResult pilot

Thread T0 ("Summary layer and TMLE pilot"), plans branch `claude/project-thread-f82vgb`, against
cleverly-tmle main 6b58cc0 (after #472). Scope: X89-plan.md rev 2.2 sections 5, 6, 8.1 row T0,
8.2 and 8.3 steps 2 to 4. This note fixes the parts the plan leaves to T0: the module shape, the
rendering details, the vocabulary, every TMLEResult header fact and note with its trigger and
wording, the warning recorder and its tests, and how the `protocol=` removal reaches the docs.

## 1. Module shape

`cleverly._summary` is a package, so seam threads edit `vocabulary.py` without touching the
renderer:

| file | holds |
| --- | --- |
| `_summary/__init__.py` | `Cell`, `SummaryTable`, `Note`, `SummarySection`, `Summary`, `short_repr`, `estimates_table`, `Detail = Literal["short", "full"]`, `check_detail` |
| `_summary/_render.py` | text and HTML rendering, number formatting (`decimals_for`, `pvalue_text`, `count_text`) |
| `_summary/vocabulary.py` | every shared string (section 4) |

`cleverly._warnings` is one module (section 6). Neither is public; users meet them through the
returned objects. `utils/text.py` keeps `format_table` and `format_pvalue` for the summaries T1
to T5 have not migrated yet (T6 deletes `format_table`).

## 2. Objects

As plan 6.1, with these choices:

- `Cell(value, text)`: `value` is the raw number, string or `None`; `text` the display string.
  `SummaryTable(columns, rows, title=None, index=None, kind="estimates" | "other")`. `kind`
  tells the contract test which tables carry estimates for the fidelity check. `to_frame()`
  returns raw values (pandas when importable, else a dict of lists), index column first.
- `Note(code, text, kind)`: `kind` is `"warning"` (changes how to read a number) or `"note"`.
  Notes render under the heading "Warnings:" or "Notes:" as statsmodels does, numbered `[1]`,
  `[2]` across both lists, warnings first.
- `SummarySection(title, lines)`: one `detail="full"` block, each line one fact or sentence.
- `Summary(str)`: built by `Summary.build(title=, header=, tables=, notes=, reading=None,
  sections=())`. Its `str` value is `as_text(78)`. Fields live in one private tuple read by
  properties (no setters), `__getnewargs_ex__` makes it pickle, `__repr__` returns the text.
  Equality is `str` equality (two summaries with the same text are equal); a round-trip test
  checks the fields too.

## 3. Rendering

Text, width 78 (statsmodels' width):

```text
                         Effect estimate (TMLE)
==============================================================================
Question:      average effect of A on Y   Rows:                         2,000
               (1 compared with 0)        Treated share:                0.507
Outcome:       Y (continuous)             Out-of-fold predictions:         no
Adjusted for:  W1, W2, W3, W4             Outcome model:    linear regression
Method:        targeted maximum           Treatment model:           logistic
               likelihood (TMLE)                                   regression
==============================================================================
                estimate   std. error           95% CI    p-value
------------------------------------------------------------------------------
ate                1.513        0.046   [1.422, 1.603]    <0.0001
==============================================================================
```

- Title centred. Header: the first `ceil(n/2)` facts in the left half, the rest in the right;
  left values left-aligned after the widest left label, right values right-aligned; a long value
  wraps inside its half with `textwrap`. Rules: `=` above and below the header and below the
  last table, `-` under column labels. A table wider than the width widens all rules.
- Tables: row labels left, numbers right. No wrapping.
- Decimals (plan 6.2): for an estimates table, `d = clamp(1 - floor(log10(s)), 2, 6)` where `s`
  is the smallest finite positive spread shown in the table (std. error or diagnostic spread);
  `d = 4` when no spread is finite. Estimate, interval and spread share `d`. P-values print 4
  decimals with the floor `<0.0001` (a new formatter in `_render`; `utils.text.format_pvalue`
  keeps `<1e-4` for the unmigrated summaries). Counts get thousands separators. Shares print 3
  decimals.
- Notes wrap at the width with a hanging indent after `[k] `. Sections print after the notes:
  the title, a `-` rule, then each line wrapped.
- HTML: a `<div class="cleverly-summary">` with `<h4>` title, one `<table>` for the header
  (four columns), one `<table>` per summary table with `<thead>`, an `<ol>` of notes under a
  `<p>` heading, and each section as `<p><b>title</b></p><ul>`. Every string passes through
  `html.escape`. Only `text-align` styles. No colours.

## 4. Vocabulary (`_summary/vocabulary.py`)

Constants, each with a docstring comment saying who uses it:

- Header labels: `QUESTION = "Question"`, `OUTCOME = "Outcome"`, `ADJUSTED_FOR = "Adjusted
  for"`, `METHOD = "Method"`, `ROWS = "Rows"`, `TREATED_SHARE = "Treated share"`, `ARM_SHARES =
  "Arm shares"`, `DOSE = "Dose"`, `OUT_OF_FOLD = "Out-of-fold predictions"`, `OUTCOME_MODEL =
  "Outcome model"`, `TREATMENT_MODEL = "Treatment model"`, `MISSINGNESS_MODEL = "Missingness
  model"`, `CLUSTERS = "Clusters"`, `WEIGHTS = "Observation weights"`; foreseen for T2/T4:
  `TIME_POINTS = "Time points"`, `HORIZON = "Horizon"`, `CENSORING_MODEL = "Censoring model"`,
  `ANALYSIS = "Analysis"`.
- Column labels: `ESTIMATE = "estimate"`, `P_VALUE = "p-value"`, `DF = "df"`, `SUPPORT =
  "support"`, `interval_label(level)` giving `"95% CI"`.
- Spread labels, keyed by the name `spread_name`/`spread_columns()`/`bootstrap_column` return:
  `std_err` "std. error", `plugin_std_err` "plug-in SE (diagnostic)", `plugin_interval` "plug-in
  range (diagnostic)", `bootstrap se` "bootstrap SE", `bootstrap sd` "bootstrap SD (diagnostic)".
  A test runs every `_DIAGNOSTIC_NAMES` key and value through the map, so a new spread name fails
  until it gets a label.
- Method names, keyed by `fitted_method`: `tmle` "targeted maximum likelihood (TMLE)",
  `collaborative_tmle` "collaborative TMLE (C-TMLE)", `drtmle` "doubly robust TMLE (DR-TMLE)",
  `adaptive_iptw` "adaptive-propensity inverse probability weighting"; unknown names fall back to
  the TMLE entry. Titles: `"Effect estimate ({short})"` with `short` TMLE, C-TMLE, DR-TMLE,
  adaptive IPTW. T1 adds the rest.
- Learner names, keyed by class name: LinearRegression "linear regression", LogisticRegression
  "logistic regression", Ridge "ridge regression", Lasso and LassoCV "lasso", ElasticNet
  "elastic net", PoissonRegressor "Poisson regression", GammaRegressor "gamma regression",
  TweedieRegressor "Tweedie regression", GLM "generalized linear model", ParametricOutcome and
  ParametricMechanism "parametric logistic model", L1Logistic "lasso logistic regression",
  RandomForestRegressor/Classifier "random forest", HistGradientBoostingRegressor/Classifier and
  GradientBoosting* "gradient boosting", SuperLearner "super learner (k candidates)", the default
  (`None`) "super learner (default library)", a `Pipeline` "<final step> after <steps>" when
  every step is named, otherwise the class name as written.
- Parametric allow-list `PARAMETRIC_LEARNERS` (plan section 5, `in_sample_flexible`): exactly
  `ParametricOutcome`, `ParametricMechanism` (the two `PER_ARM_PARAMETRIC_OPTIONS` names), `GLM`,
  `LinearRegression`, `LogisticRegression`, `Ridge`, `PoissonRegressor`, `GammaRegressor`,
  `TweedieRegressor`, by exact type; a `Pipeline` counts when its final step does and every
  other step is `StandardScaler` or `"passthrough"`. Everything else counts as flexible,
  including `None` (the default super learner), lasso-type learners (data-adaptive selection)
  and any unknown class.
- Estimand meanings, keyed by target name, for the Question fact and the key table (5.2):
  `ate` "average effect: mean {Y} if every unit had {A} = {v}, minus the mean if every unit had
  {A} = {r}"; `att` the same "among units that had {A} = {v}"; `atc` the same "among units that
  had {A} = {r}"; `ey`, `ey1`, `ey0` "mean {Y} if every unit had {A} = {v}"; `ey_obs` "mean {Y}
  as the data occurred"; `rr` "ratio of the mean {Y} if every unit had {A} = {v} to the mean if
  every unit had {A} = {r}"; `or` "odds ratio of those two means"; `par` "mean {Y} as observed
  minus the mean if every unit had {A} = {r}"; `paf` "share of the observed mean {Y} that would
  go if every unit had {A} = {r}". Other targets fall back to the target's `description` up to
  its first comma; T1 and T2 add entries. A stratum key adds "within {stratum}".
- Note codes, each with its kind (section 5.3): `experimental` note, `no_inference` warning,
  `in_sample_flexible` warning, `weights_capped` note, `weighted_population` note,
  `t_reference` note, `repeated_splits` note, `simultaneous_bands` note, `bootstrap_diagnostic`
  note, `score_unsolved` warning, `stopping_rule` note, `folds_reduced` note, and one
  `fit_warning_<category>` warning per warning category (`positivity`, `convergence`,
  `weighting`, `sparse_influence`, `monte_carlo`, `parameter_space`, `data`, `other`).
- Internal terms (contract item 4): "fluctuation", "iterative", "pooled", "fingerprint",
  "schema", "nuisance", "registry", "rung", "cache", "targeting step", "submodel", "Levy".
- Evidence words for T3 (plan 6.6), the four rung sentences, keyed L0 to L3.

## 5. TMLEResult summary

### 5.1 The hook

`TMLE._summary_facts(self, result) -> SummaryFacts` in `estimators/tmle.py`, inherited by
CTMLE, DRTMLE and AdaptiveIPTW until T1 overrides it. `SummaryFacts` (in `_summary`) holds the
title, the method name, the outcome-model and treatment-model descriptions (`None` when the fit
fits none), extra header facts, extra notes and extra full-detail sections. `TMLEResult.summary`
calls `result.estimator._summary_facts(result)` when the result has an estimator, and the same
base function otherwise (a direct construction or a loaded artifact without one). The base hook
puts the method-specific lines that today's summary prints (the C-TMLE selection, the DR-TMLE
reduced fit and restriction, the adaptive IPTW fit and restriction, the learned-rule target)
into a full-detail section "Method details", minus internal terms, so nothing is lost before T1
rewrites them. One exception: a learned-rule fit also gets a short-detail header value in
Question ("value of a rule learned from the data"), because it changes what the number is.

### 5.2 Header facts and tables (short detail)

| label | value | omitted when |
| --- | --- | --- |
| Question | the estimand meaning (4) when the table has one row; otherwise "effect of {A} on {Y}" | never |
| Outcome | "{Y} (binary)" when the outcome takes only 0 and 1, else "{Y} (continuous)"; plus "; {k} of {n} observed" with missing outcomes | never |
| Adjusted for | covariate source names, comma-separated; above 8 names, the first 6 and "and {m} more" | no covariates |
| Method | from the hook | never |
| Rows | count, plus "({k} with a recorded treatment)" with missing treatment | never |
| Treated share / Arm shares / Dose | binary: share treated (weighted when weighted); categorical: "label=share" per arm; continuous: "mean m, range [lo, hi]"; vector: per component | never |
| Out-of-fold predictions | "no", or "yes ({V} folds)", or "yes ({V} folds, median of {R} splits)" | never |
| Outcome model | learner name (4) | AdaptiveIPTW (no outcome model) |
| Treatment model | learner name, or "known (declared)" | a fit that fits no treatment mechanism |
| Missingness model | learner name | no missing outcomes |
| Clusters | count, "fewest in one stratum {k}" with strata | no clusters |
| Observation weights | "{name}, fixed" or "estimated"; "effective rows {e:,.0f}" | unweighted |

With an intermediate (controlled direct effect) the Question reads "effect of {A} on {Y} with
{Z} held at {z} for every unit".

Estimates table: index column without a heading, then `estimate`, the spread label, the
interval label, `p-value`, `df` (only with a t reference), `support` (only when an estimate is
experimental, with `experimental` on those rows and nothing on supported rows). A fit whose
status withholds inference prints `estimate` and `plug-in SE (diagnostic)` only. A row whose own
status withholds inference in an otherwise inferential table gets `*` after its label and `-`
in the inference columns; its diagnostic spread is in its `no_inference` note.

More tables at short detail, each only when it applies:

- "What each row estimates" (`kind="other"`): row label and meaning, when the estimates table has
  more than one row.
- "Simultaneous 95% bands": row and band, when the fit built one.
- "Bootstrap ({resampling}, {k} usable replicates)": row, bootstrap SE or SD label, and the
  percentile or BCa interval, or the range under the diagnostic label.

### 5.3 Notes: triggers and wording

Each note fires only when its condition holds on the result's own fields. `{names}` lists the
rows it covers ("ate" or "ate, att").

| code | kind | trigger | text |
| --- | --- | --- | --- |
| `no_inference` | warning | an estimate's status withholds inference (`not supplies_inference`) | "No confidence interval or p-value for {names}: {plain_reason} The {label} column is a diagnostic, not a standard error." (the plain reason carries the alternative). Per row (starred) the diagnostic spread is listed: "Plug-in SE (diagnostic): ate 0.12." |
| `experimental` | note | an estimate's support label is experimental | status shown with a label (`estimated_weight_plugin`, `few_cluster_plugin`): "{plain_reason}" from the record. Otherwise: "No validation study covers this kind of fit, so cleverly marks {names} experimental. The numbers are computed the same way; read the interval with more caution." |
| `in_sample_flexible` | warning | `cross_fit=False` and the outcome or treatment learner is not in `PARAMETRIC_LEARNERS` (treatment learner skipped when the mechanism is known; outcome learner skipped for AdaptiveIPTW) | "The outcome and treatment models were fitted and evaluated on the same rows. With flexible learners this can make the interval too narrow; pass cross_fit=True for out-of-fold predictions." |
| `weights_capped` | note | the propensity bound clipped at least one unit in some draw (`propensity.truncate(g_bounds).units`) | "cleverly limited the estimated treatment probabilities to [{lo}, {hi}] for {k} of {n} rows, which caps their weights. This steadies the estimate, and it can move it if the true probabilities lie outside those limits." Repeated fits: "for up to {k} of {n} rows in one split". |
| `weighted_population` | note | weighted data | "The estimate describes the population that the observation weights represent, not the sample as drawn." |
| `t_reference` | note | an estimate has a t reference | "With fewer than 40 clusters, intervals and p-values use a t distribution with the degrees of freedom in the df column, which widens them. The full summary gives the rule and its sources." (full section "Settings" keeps `T_REFERENCE_NOTE`) |
| `repeated_splits` | note | `n_repeats > 1` | "Each row is the median over {R} random splits into folds, and its std. error includes the spread between splits. Rows are combined one at a time, so a difference of two rows need not equal a third." |
| `simultaneous_bands` | note | bands table printed | "The bands cover all {k} rows at once with {level} probability; use them when you read several rows together." |
| `bootstrap_diagnostic` | note | a bootstrap row prints under a diagnostic label | "The bootstrap range is a diagnostic, not a confidence interval: {bootstrap_note}." |
| `score_unsolved` | warning | `score_verdict.passed` is false | "The fit did not solve its estimating equation for {names} within tolerance, so the interval may be wrong. result.diagnostics.score_equations() gives the numbers." |
| `stopping_rule` | note | `score_verdict.rule_line()` is not empty | the rule line in plain words: "Under the declared stopping rule the largest remaining error is {b:.2f} standard errors (on {name}); a 95% interval then still covers at least {bound:.1%} of the time." |
| `folds_reduced` | note | `crossfit.n_folds != n_folds` | "The fit asked for {d} folds and used {v}, because the rarest group or the cluster count allowed no more." |
| `fit_warning_<category>` | warning | the recorder holds warnings of that category | "During the fit cleverly warned: {message}" (messages of one category joined by spaces, in first-seen order) |

Draft `plain_reason` per status (the summary's text; the long `reason` stays the refusal text):

| status | plain_reason |
| --- | --- |
| `working_mechanism_plugin` | "The collaborative search chose the treatment model from the data, and no result shows that the reported spread is a valid standard error after that choice. For an interval, fit TMLE or DR-TMLE on the same design." |
| `generated_design_plugin` | "The outcome-adaptive collaborative fit builds its treatment model on fitted outcome predictions, and the reported spread leaves out the uncertainty of that step (a validation study of the per-arm design found it 8 to 24 percent too small). For an interval, fit TMLE, or the per-arm design with ParametricOutcome and ParametricMechanism learners." |
| `estimated_mechanism_plugin` | "Adaptive IPTW with an estimated treatment or missingness model can carry a bias of the same order as that model's error, under conditions no fit can check, so no valid standard error is available. For an interval, pass known treatment probabilities on complete data, or fit TMLE or DR-TMLE." |
| `estimated_weight_plugin` (shown) | "The interval treats the estimated observation weights as fixed, so it leaves out the uncertainty of estimating them, and cleverly marks it experimental." |
| `trimmed_ratio_plugin` | "Trimming the density ratios (ratio_trim=) leaves a bias of the size of the outcome-model error at every sample size, and no result gives an interval for the trimmed fit. ratio_trim=None fits the untrimmed estimator, which has one." |
| `adaptive_baseline_plugin` | "This fit reads a regression from a learner other than cleverly.learners.GLM, and no result makes that learner's error negligible for this estimator, so no valid standard error is available. For an interval, use GLM models, or fit LTMLE or SDR." |
| `no_cluster_variance_plugin` | "The fit reads fewer than 3 clusters, in the whole fit or in one reported stratum, which is too few for any cluster-based standard error." |
| `few_cluster_plugin` (shown) | "With 3 to 9 clusters (3 to 19 on a longitudinal fit) the interval uses a t distribution with clusters minus 2 degrees of freedom, and no validation study measures intervals at so few clusters, so cleverly marks it experimental." |
| `constant_node_plugin` | "A regression in this estimate's recursion saw a single outcome value at some time point (for example, no events there), so the reported spread leaves out that point's variance and can be too small." |
| `stack_failure_plugin` | "The stacked estimating equation of an arm this estimate reads failed on this sample, and the fit's warning says why, so no standard error is available." |

The plain reasons and the `stopping_rule` wording are read for accuracy in the implementation
review. `plain_reason` is a new `StatusRecord` field (one or two sentences without roadmap ids),
so "a text that names a status reads it from `STATUS_RECORDS`" still holds; a test asserts every
record has one and that it contains no id. The record's long `reason` stays the refusal text.

No note fires on the quickstart fit: supported, inferential, linear and logistic learners, no
recorded warning, and the bounds clip no row there (checked when implementing; if the auto bound
clips a row on that fit, the `weights_capped` note prints, which is correct).

### 5.4 Full detail

`summary(detail="full")` adds, after the notes:

- "Assumptions": "The estimate equals {functional} when these hold:" then each identification
  assumption on its own line, then each interpretation as "{label}: {meaning} (needs ...)", then
  the model restrictions. Without an identified effect, the targets' own identification records.
  When `result.sensitivity.capability("omitted_confounding").available`, a last line:
  "result.sensitivity.omitted_confounding() shows how strong an unmeasured cause would need to be
  to change the conclusion."
- "Settings": the propensity bounds and the row count they clipped; the ATT/ATC bounds when they
  differ; other bounded mechanisms; the outcome range used ("outcome range [lo, hi]") when
  scaled; the declared fold count; the reason for no simultaneous band when one would have been
  built (`NO_SIMULTANEOUS_BANDS`, `NO_T_REFERENCE_BANDS`, the fewer-than-two sentence); the
  t-reference rule (`T_REFERENCE_NOTE`); the split-noise lines for repeated fits.
- "Method details": from the hook (5.1).
- "Study description": the protocol fields (`StudyProtocol.summary_lines()[1:]`, which drops the
  schema and fingerprint line), or "No study protocol was recorded."

Never printed (Eric, 2026-10-24): hashes, fingerprints, version, timestamps, seeds, run ids,
fluctuation family and algorithm, targeting scheme, registry or rung ids, cache keys. They stay on
`result.provenance`, `result.config`, `result.split_plan`.

### 5.5 Repr and HTML

`repr(result)` uses `short_repr`: `TMLEResult(ate=1.513, 95% CI [1.422, 1.603], n=2000,
method=TMLE)`; more rows add `+{k} more`; a withheld first row prints `ate=1.513 (no interval)`;
an experimental fit adds `experimental`. Truncated to 100 characters. `_repr_html_` returns
`summary().as_html()`. `summary()` reads `score_verdict`, a cached property that reads stored
fluctuations, so the fit entry point reads it once before returning; a loaded result recomputes
it on first read (silent, no refit). A test renders `_repr_html_` under
`simplefilter("error")`.

## 6. Warning recorder (`cleverly._warnings`)

- `warn(message, category=UserWarning, *, stacklevel=1, record=True)`: records `(category,
  message)` on the active recorder unless recording is suspended for that category, then calls
  `warnings.warn(message, category, stacklevel=stacklevel + 1)`. Sites that compute
  `_caller_outside_package()` keep computing it in their own frame.
- `FitWarning(category: str, message: str)` frozen record; `category` is the class's qualified
  name, so a record pickles without importing the class.
- `recording()` context: installs a fresh recorder in a `ContextVar` and yields it; on exit the
  previous recorder is restored, so nested fits keep separate records.
- `records_fit(func)` decorator for fit entry points: runs `func` under `recording()`, then
  attaches the deduplicated records to the returned result (each result of a `TMLEResultSet`)
  as `fit_warnings`, merged with any records the result already holds (a subclass `fit` that
  calls the parent's decorated `fit` returns one object; its records are not overwritten).
- `suppressed(category=Warning)`: `catch_warnings` + `simplefilter("ignore", category)`, and
  suspends recording for that category, at the four silencing sites (bootstrap replicates,
  simulation replications, the two structural refits, the cross-fit re-draw, which silences
  `UserWarning` only).
- `map_parallel`: each task runs through a wrapper that records under its own recorder and
  returns `(value, records)`; the parent merges the records into its active recorder in task
  order (dropping categories suspended in the parent). `n_jobs=1` takes the same wrapper, so the
  two paths record the same set.
- Entry points: `TMLE.fit`, the two longitudinal `fit` methods (`longitudinal/estimator.py`),
  `StructuralNestedMean.fit` (`longitudinal/structural.py`), and the `AdaptiveIPTW` and `iptw.py`
  fit at line 446 if it is a public fit. `CausalStudy.__init__` records the data-validation
  warnings of the study's own data and `IdentifiedEffect.estimate` adds them to the result, so
  "dropped 2 constant covariates" reaches the summary.
- Result fields: `fit_warnings: tuple[FitWarning, ...] = ()` on `TMLEResult`,
  `LongitudinalResult` and `StructuralNestedMeanResult` (T2 renders the last two).
- All 45 sites convert; categories unchanged. `record=False` only at `_saved_version.py` (a load
  warning). An AST test asserts no `warnings.warn(` call outside `_warnings.py`.

Tests (`tests/unit/test_fit_warnings.py`):

1. A fit that warns (a constant-propensity positivity case, or `n_folds` reduced by a rare arm)
   records the warning on the result and shows it as a `fit_warning_*` note.
2. Same fit twice under default filters: equal records (the once-per-location registry does not
   hide the second).
3. `n_jobs=1` and `n_jobs=2` (process backend) record the same set, on a fit whose warning is
   raised inside a `map_parallel` task.
4. Under `simplefilter("ignore")` the result records and nothing is shown; under
   `simplefilter("error")` the fit raises the same category as before.
5. The reported filename and line equal those `warnings.warn` reports at the same site: a helper
   call from a test function at `stacklevel=1` and `2`, and one package site through a fit (the
   warning names the test file).
6. A bootstrap fit whose replicates warn records only the main fit's warnings; a nested fit's
   records stay on its own result.
7. Mutation control: monkeypatching the recorder append to a no-op makes test 1 fail (asserted
   inside the test with `pytest.raises(AssertionError)` on the shared check).

## 7. `protocol=` removal

`TMLEResult.summary`, `TMLEResultSet.summary`, `LongitudinalResult.summary`, `CausalResult`
(Protocol) and `IdentifiedEffect.summary` take `detail: Detail = "short"` instead.
`IdentifiedEffect.summary_lines(detail=..., fitted_method=...)` and
`protocol_summary_lines(record, detail)` follow: short gives no protocol line, full gives the
protocol fields without the schema and fingerprint line, or "causal study protocol: absent". The
longitudinal and identification summaries stay strings (T2, T5 migrate them).

Docs: the 21 notebook cells that call `summary(protocol="fingerprint")` (10 notebooks) become
`summary()`, and `docs/workflow.md`, `docs/api/study-design.md`,
`docs/development/example-notebooks.md` lose the keyword. Changed code cells need re-execution
(the execution stamp covers code cells and outputs), so T0 re-executes those 10 notebooks with
`scripts/execute_notebook.py`, runs their slow tests and the narration check, and fixes each
narrated number that the new output no longer prints, with the prose ledger. Other notebooks keep
stale summary text until T6, as the plan says.

## 8. Golden witness restatement

`TestAGoldenCopy` keeps the golden file as is and reads it differently:

- `parse_golden(summary)` reads the old table rows (psi, std_err, CI, p, df) and the facts line
  (`n`, `P(A=1)`, `clusters`) from the golden text.
- Canonical: every row's raw `estimate`, spread and interval cell equals the golden frame at
  `rel=1e-10`; each displayed value agrees with the golden display within half a unit of the
  coarser last place; `Rows` and `Treated share` agree with the golden facts; no `support`
  column and no `experimental` note. The deletion control (no registered rows) must show the
  support column and the note.
- Clusters 10 to 40: same numbers; `df` cells equal the golden df column; the `t_reference` note
  present exactly when the golden has the t paragraph; the `Clusters` fact equals the golden
  count; the label cell and note present (these fits are experimental now).
- `TestTheLabelAtEverySurface` reads the note code and the support cell instead of the old
  `experimental: {reason}` line.

The user-guide support table in `docs/user-guide/results-assessment.md` changes to the new
places (a `support` column cell and an `experimental` note).

## 9. Invariant amendment

`docs/architecture-invariants.md`, the inference-status paragraph: "`summary()` stars them"
becomes "`cleverly._summary.estimates_table` is the one place a summary applies this rule: it
stars a row whose estimate supplies no inference, prints its spread under the diagnostic label
from `spread_name`, and adds a `no_inference` note whose text reads the status's `plain_reason`
from `STATUS_RECORDS`." Unmigrated summaries keep their own tables until their seam thread moves
them, which the paragraph says.

## 10. Contract test

`tests/unit/test_summary_contract.py` collects `FIXTURES` from every module in
`tests/unit/summary_fixtures/` (each exports `FIXTURES: dict[str, Callable[[], Any]]`), with items
1 to 7 of plan 8.2, each a parametrized test over fixtures, and the mutation controls as separate
tests that patch the renderer. Fidelity reads raw values through `obj.to_frame()` and the
documented column map (`psi`, `std_err`, `ci_lower`, `ci_upper`, `p_value`). `point_tmle.py`
fixtures, compact (`n=300`), explicit linear learners: the canonical ATE fit with 5 estimands; an
experimental clustered fit (t reference); a C-TMLE greedy fit (withheld status, diagnostic
column); a bootstrap fit; a fit whose covariate and outcome names contain `<script>`; a fit with
a covariate named `X1`; a flexible in-sample fit (`in_sample_flexible`); a weighted fit; a
repeated cross-fit.

## 11. Tests that assert old strings

Every test that asserts an old TMLEResult summary line moves to the structured fact (a header
value, a cell, a `Note.code`), with a positive witness beside each negative. Tests of the
longitudinal and identification summaries change only for the protocol lines. No validation test
is weakened, and no study, threshold, seed or artifact changes.

## 12. Review and remediation (Opus medium, 2026-10-24)

Verdict APPROVE WITH CHANGES, 19 findings (none blocking). Handling:

| # | finding | handled |
| --- | --- | --- |
| 1 | `weights_capped` misfires (unfitted propensity raises, ATT/ATC bound, targeted mechanism, missingness bound, dose policy) | guard on `fits_treatment`, known mechanism and the dose-policy case; count through `sensitivity/positivity.py`'s own truncation helpers per reported group, using `g_bounds_conditional` for att/atc; say "not retained" where positivity omits; the missingness bound gets its own sentence in the note |
| 2 | ratio rows show a log-scale std. error | `spread_scale` note on ratio and transformed rows; rr fixture |
| 3 | generic `experimental` text drops facts in `support.reason` | plain sentence chosen by reason kind (no row, family-limited row, shortfall, condition, shown status); the full reason with ids removed prints under Settings at full detail; user-guide row updated |
| 4 | `stopping_rule` level, precision and rounding | level from `1 - alpha_sig`; `b` at `.3g`; bound floored to one decimal of a percent; says it assumes the standard error is right |
| 5 | fit-warning messages contain internal terms and repeat | one note per category, one sentence per distinct message with "(k times)", at most 3 messages then "and m more"; warning texts are X88's wording, so the internal-term check exempts the quoted message (the contract test strips it before checking) |
| 6 | "Method details" lines | kept verbatim at full detail; the C-TMLE fixture's full-detail internal-term check is an `xfail(strict=True)` owned by T1 with the reason |
| 7 | fixtures leave note codes unexercised | a fixture or literal-text check per T0 code; a mixed table (one withheld row); each fixtures module asserts non-empty `FIXTURES`; the three mutation controls named (row swap, estimate/spread swap, data hash in header); fidelity parses the rendered text against `result.to_frame()` |
| 8 | missing "Write a summary" contributing section and the cache-key test | both added in T0 |
| 9 | band and bootstrap labels lost | band experimental and left-out rows in the `simultaneous_bands` note; bootstrap experimental note; one plain sentence per bootstrap diagnostic source |
| 10 | `iptw.py:446` is a learner; data warnings outside `CausalStudy` | line 446 dropped; validation warnings recorded on the data object at construction and merged by every fit; no `CausalStudy` special case |
| 11 | recorder tests need witnesses | adopted as worded |
| 12 | frozen results, `score_verdict` order, no-estimator case | `object.__setattr__` on each result before the verdict read; no learner record means no model facts and no `in_sample_flexible` note |
| 13 | `in_sample_flexible` gaps | missingness and intermediate learners checked; `penalty` l1/elasticnet counts as flexible |
| 14 | `plain_reason` and note wording | revised as asked; numbers in notes come from constants |
| 15 | `or`, `ey_obs`, Question form | fixed; short form in the header, long form in the key table |
| 16 | label test scope | only the spread names `TMLEResult` renders |
| 17 | golden facts | propensity bounds and `NO_T_REFERENCE_BANDS` asserted in Settings against the parsed golden |
| 18 | `protocol=` removal cost | adopted: split. PR 1 removes `protocol=` (four signatures, `summary_lines`, `protocol_summary_lines`, the 19 notebook cells, the three docs pages, the `protocol="short"` refusal tests dropped) and re-executes the 10 notebooks against today's summaries, checking that no estimate moved. PR 2 is the summary layer and pilot. `protocol.py` is a T5 file; the edit is to `protocol_summary_lines` only |
| 19 | weighted share label, treatment restriction, recording model, `<script>` arm label | adopted |

PR 1 detail: `summary(detail="short" | "full")` replaces `protocol=`. Short prints no protocol line; full prints the protocol fields without the schema-and-fingerprint line, or "causal study protocol: absent". The fingerprint line no longer prints anywhere in a summary.

## 13. Implementation notes (PR 2)

Where PR 2 departs from or adds to the sections above:

- A note that states what a recorded warning says replaces it: `vocabulary.RESTATED_WARNINGS`
  maps `weights_capped` to the positivity truncation warning and `folds_reduced` to the fold
  reduction warning. When the note prints, the warning leaves the Warnings block and the note
  prints there in its place. `weights_capped` now points to `result.diagnostics.truncation_curve()`.
- `_assessment_cache._normalize` keys an object with a `_cache_token()` by that content.
  `TMLEResult` and `ParameterEstimate` define one, so two results with one rounded repr key
  apart. Configuration objects still key by their generated repr.
- Tables narrow to fit 78 columns (drop the 8-character number minimum, then close the gap to 2).
  HTML left-aligns text columns.
- Plain words for support axes (`vocabulary.SUPPORT_AXES`), per-stratum row meanings, and an
  all-diagnostic bootstrap table labelled `bootstrap SD (diagnostic)` and `percentile range
  (diagnostic)`.
- Shared texts reworded: `T_REFERENCE_NOTE` takes `{stratum}` (`T_REFERENCE_STRATUM` on a fit
  with strata, empty otherwise); `NO_SIMULTANEOUS_BANDS` and `NO_T_REFERENCE_BANDS` start with a
  capital and drop "reads"; the ATT/ATC positivity assumption drops `g_ref(W)` and states the
  fixed 0.025 automatic bound.
- The C-TMLE full-detail internal-term check passes as written ("greedy" is not an internal term),
  so it is a plain test, not an `xfail`.
- Plan 8.2 asks for two distinct rows in every estimates fixture. Single-row fixtures stay (they
  pin the one-row header question); the row-swap control runs on the five-row canonical fit.
- `fit_warning_positivity` no longer fires on a point fit (its warning is restated by
  `weights_capped`), so the pilot's fit-warning code witness is `fit_warning_other` (a dropped
  constant covariate).
