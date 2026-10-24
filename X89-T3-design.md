# X89 T3 design note: check and refutation summaries

Thread T3 ("Check and refutation summaries"), plans branch `claude/project-thread-39l9xp`, against
cleverly-tmle main 49465d9 (after #477, the T0 summary layer). Scope: X89-plan.md rev 2.2 groups D
and E (section 3), their rows of 3.1, plan 6.6, 8.1 row T3, 8.2 and 8.3. This note fixes, per
object: the title, the header facts, the tables, the one reading sentence, every note with its
trigger and wording, the `detail="full"` sections, the repr, and each return-type change with the
doc cells it touches. It also fixes the contract-test hooks that a check object needs, because
`tests/unit/test_summary_contract.py` today assumes a `TMLEResult`.

Nothing here changes what is computed. Every verdict, tier, threshold and status stays as the code
decides it today; only the printed form and the `verdict()` sentences change.

## 1. Inventory, checked against main 49465d9

Objects T3 owns (files from plan 8.1: `assessment.py`, `validation/*.py` except `simulation.py`,
`sensitivity/positivity.py`, `data/weighting.py`, `inference/sparse.py`):

| object | where | today | decision (3.1) |
| --- | --- | --- | --- |
| `RefutationResult` | `validation/refute.py:671` | `summary()` str, repr = summary | Summary |
| `RefutationTest` | `refute.py:445` | dataclass repr | Repr |
| `ScoreCheck` | `validation/score.py:273` | `summary()` str, repr = summary | Summary |
| `CorrectionCheck` | `validation/drtmle.py:342` | `summary()` str, repr = summary | Summary |
| `NuisanceDiagnostics` | `validation/nuisance.py:383` | `summary()` str, repr = summary | Summary |
| `NuisanceModelReport` | `nuisance.py:159` | dataclass repr | Repr |
| `PositivityReport` | `sensitivity/positivity.py:202` | `summary()` str, repr = summary | Summary |
| `WeightReport` | `data/weighting.py:547` | `summary()` str, dataclass repr | Summary |
| `InfluenceReport` | `inference/sparse.py:121` | no summary, dataclass repr | Summary |
| `truncation_curve()` | `assessment.py:2882` | bare frame | Object: `TruncationCurve` |
| `LongitudinalDiagnostics` | `validation/longitudinal.py:202` | `to_frame` only | Summary |
| `LongitudinalScoreDiagnostics` | `longitudinal.py:389` | `to_frame` only | Summary |
| `LongitudinalNuisanceDiagnostics` | `longitudinal.py:517` | `to_frame` only | Summary |
| `DiagnosticReport` | `assessment.py:946` | `summary()` one wide table | Summary |
| `ValidationReport` | `assessment.py:1084` | `summary()` "Validation: PASS" + table | Summary |
| `AssessmentReport` | `assessment.py:1199` | `summary()` three inventories + footer | Summary |
| `AssessmentItem` | `assessment.py:821` | dataclass repr (dumps the detail) | Repr |
| `AssessmentCapability` | `assessment.py:239` | dataclass repr (14 fields) | Repr |
| `DiagnosticsFacade`, `SensitivityFacade` | `assessment.py:2478, 4202` | `<object at 0x...>` | Repr (+ notebook HTML of the capability table) |
| `Replayability` | `assessment.py:1328` | dataclass repr | Summary |

Found beyond the plan's list, decided under the same rules: `ScoreCheckRow`, `CorrectionRow`,
`InfluenceRow`, `LongitudinalStageRow`, the other longitudinal row records, `GroupScoreLoadRow`,
`RepeatSpreadRow` and `ScoreLoadRow` are row records reached only through a parent whose summary
shows them: unchanged. `PointBands`/`PanelBands` (`validation/_band_placebo.py`) are internal. The
calibration objects in `validation/_interpretation.py` (`VerdictEvidence`, `CalibrationScope`) are
not returned to users. `positivity_report(...)` called directly returns the same
`PositivityReport`. The policy and incremental support reports (`SupportReport`, `PolicySupport`,
`IncrementalSupport`) are T2's even though `diagnostics.support()` returns them.

`Replayability` is listed in group A (T5) and lives in `assessment.py` (T3's file in 8.1). T3 takes
it, so one thread edits that class; T5 is told.

## 2. Shared choices for every check

Checks are not estimates, so the layout differs from the TMLE pilot in three ways, all inside the
plan's shape (title, header, tables, notes, full sections):

1. **A Result fact.** Every check summary with a pass or fail carries a header fact `Result`
   whose value comes from one mapping, `vocabulary.CHECK_RESULTS`:

   | code (what the code decides) | printed |
   | --- | --- |
   | passed | `passed` |
   | failed | `failed` |
   | descriptive (`passed is None`, `COMPLETED`) | `no pass or fail` |
   | warning (`WARNING`, positivity tier `strain`) | `needs attention` |
   | serious (positivity tier `serious`) | `serious` |
   | adequate (positivity tier `adequate`) | `no strain found` |

   This replaces `VERDICT:`, `PASS:`, `FAIL`, `Validation: PASS`/`ATTENTION REQUIRED` and the
   `yes`/`NO`/`-` marks. A table column that holds one result per row uses the same words.
2. **One reading sentence.** `Summary.reading` holds what the result means for the reader's
   estimate, one or two sentences, with no `VERDICT:` prefix. The `verdict()` methods that exist
   today (`PositivityReport.verdict`, `NuisanceDiagnostics.verdict`) return the same sentence, so
   the battery rows, the summary and a caller read one text. Where today's verdict lists several
   findings (`NuisanceDiagnostics`), the reading is one sentence and each finding becomes a note.
3. **Plain names.** `vocabulary.CHECK_NAMES` maps each operation to the name a reader recognises
   (writing-for-readers table, "say instead"): `support` "overlap", `score_equations` "equations
   solved", `nuisance_models` "outcome and treatment models", `corrections` "DR-TMLE corrections",
   `truncation_curve` "cap on extreme weights", `refute` "attempts to break the result", `influence`
   "how much single rows move the estimate"; the sensitivity operations get the question each
   answers in a few words (`omitted_confounding` "unmeasured confounding", `robustness_value`
   "confounding needed to erase the effect", `elements` "inputs of the confounding bound",
   `contour` "confounding grid", `benchmark` "confounding as strong as a covariate", `evalue`
   "E-value", `simulated_confounding` "simulated confounder", `marginal_bounds` "worst case under
   limited confounding", `missingness` "outcomes missing not at random", `tipping_gamma` "tipping
   point for missing outcomes"). T4 owns the sensitivity summaries; these names are only the battery
   row labels, and T4 may change them through `vocabulary.py` with its test.

Status words for battery rows, `vocabulary.STATUS_WORDS`: `passed` "passed", `failed` "failed",
`warning` "needs attention", `completed` "done (no pass or fail)", `deferred` "not run (ask for
it)", `not_applicable` "does not apply", `unavailable` "not available for this fit".

New header labels (all in `vocabulary.py`, tested by `HEADER_LABELS`): `RESULT = "Result"`,
`ESTIMATE_TESTED = "Estimate tested"`, `TESTS_RUN = "Tests run"`, `REPEATS = "Repeats per test"`,
`CHECKS_RUN = "Checks run"`, `NEED_ATTENTION = "Need attention"`, `NOT_RUN = "Not run"`,
`EQUATIONS = "Equations"`, `ALLOWED_ERROR = "Allowed error"`, `SPLIT_SHOWN = "Split shown"`,
`MODELS = "Models"`, `PREDICTIONS = "Predictions"`, `WEIGHT_COLUMN = "Weight column"`,
`EFFECTIVE_ROWS = "Effective rows"`, `REGIMENS = "Regimens"`. Existing ones are reused: `ROWS`,
`METHOD`, `PROBABILITY_LIMITS`, `TIME_POINTS`.

Numbers: residues and thresholds keep the `format_negligible`/`format_within` rules that
`tests/unit/test_diagnostic_summary_stability.py` pins (plan 6.2). Probabilities and shares print
at 3 decimals (`share_text`), percentages at 1 decimal, counts with `count_text`. Every cell keeps
its raw value.

Internal terms: no check summary prints `fluctuation`, `targeting`, `nuisance`, `rung`, `registry`,
`L0`..`L3`, `clever covariate`, `Kish` (use "effective rows"), `h0`, `D*_Q`/`D*_g` (use "outcome
correction"/"treatment correction"), `B_clip`, `cf_y`/`cf_d`/`nu2`, `draw 01 of 01`, or a learner's
constructor repr, at either detail. T3 adds `"clever covariate"` and `"Kish"` to
`vocabulary.INTERNAL_TERMS` (the pilot prints neither; checked) so the contract test enforces it.
The technical names stay in `to_frame()` columns and on the objects.

## 3. Refutations (group E)

### 3.1 `RefutationResult.summary(detail="short")`

```text
                              Refutation tests
==============================================================================
Estimate tested:   ate = 1.606               Tests run:                       3
Method:            targeted maximum          Repeats per test:               20
                   likelihood (TMLE)         Result:            no pass or fail
==============================================================================
test                      refit mean   refit SD   expected        evidence   result
------------------------------------------------------------------------------
shuffled treatment            -0.045      0.091   about 0         description     -
added noise column             1.607      0.004   about 1.606     description     -
random 70% samples             1.599      0.036   SD about 0.052  description     -
==============================================================================
test                 statistic                         value   p-value
------------------------------------------------------------------------------
shuffled treatment   t of the refits against 0        -2.196    0.0407
...
==============================================================================
No test failed. None of the three gives a pass or fail for this kind of fit,
so compare each refit mean with the expected column.
Notes:
[1] Shuffled treatment: cleverly shuffles the treatment column, so the true
    effect is zero and the estimate should be about zero. ...
```

- Title: "Refutation tests". Header: `Estimate tested` "{estimand} = {original}" (decimals from
  the refit SDs by `decimals_for`), `Method` (the fit's method name, `vocabulary.method_name`, when
  the report holds a family), `Tests run`, `Repeats per test` (one value, or "10 to 200" when they
  differ), `Result` (from `passed`: True "passed", False "failed", None "no pass or fail").
- Main table (`kind="other"`): `test` (plain name, `vocabulary.REFUTATION_NAMES`: placebo
  "shuffled treatment", random_common_cause "added noise column", subset "random {share}
  samples" with the share from the test, negative_control_outcome "negative-control outcome",
  dummy_outcome "noise outcome", simulated_outcome "simulated outcome",
  bootstrap_measurement_error "measurement error", bootstrap_stability "bootstrap stability",
  plasmode "plasmode outcome", future_treatment "future treatment"), `refit mean` (`test.mean`,
  "refit geometric mean" header label when any row is geometric), `refit SD` (`test.spread`, "refit
  SD (log scale)" when any row's `spread_kind` is log), `expected` (today's `expectation` with `~`
  read as "about" and `scatter ~` as "SD about"), `evidence` (`EVIDENCE_SHORT`: L0 "description",
  L1 "reference only", L2 "pass or fail", L3 "pass or fail, with comparator"), `result`
  ("passed", "failed", or `-` when the test gives none).
- Statistics table (`kind="other"`, only when some test has a statistic, a reading or an extra):
  one row per number. Columns `test`, `statistic`, `value`, `p-value`. Statistic labels,
  `vocabulary.STATISTIC_NAMES`: `t` "t of the refits against {null}", `scatter ratio rho` "spread
  ratio (refit SD / expected SD)", `paired shift in standard errors` "shift in std. errors", `z`
  "z of the estimate against {null}"; extras keep their labels with the internal words replaced
  ("mean reported SE over SD of the draws" "reported std. error / refit SD"; "spread of the paired
  differences (SE units)" "SD of the shifts, in std. errors"; "shift against the original fit"
  unchanged). The p-value is `statistic_pvalue` with `pvalue_text`; "-" for extras.
- Readings table (`kind="other"`, generated-outcome tests only): `test`, `reading` (standardized
  bias, "std. error ratio", coverage), `estimate`, `95% interval`, `allowed band`, `inside` (yes/no).
- Reading sentence, one per `passed` value: True "Every test that gives a pass or fail passed."; False
  "{names} failed, so the fit shows a defect that test is built to find; the note for each failed
  test says what it suggests."; None "No test failed. {k} of the {n} tests give no pass or fail for
  this kind of fit, so compare each refit mean with the expected column." (k and n as words up to
  ten).
- Notes, one per test run, code `test_<name>` (10 codes). The note's kind is "warning" when
  that test failed and "note" otherwise; the vocabulary records "note" as the default kind.
  Each note text = the purpose sentence (`REFUTATION_PURPOSES`, below) + the evidence sentence of its
  rung (`EVIDENCE_WORDS`, 6.6), in the form "For this kind of fit this test {evidence}." Purposes,
  from the writing guide and the module docstring:
  - placebo: "cleverly shuffles the treatment column, so the true effect is zero and the estimate
    should be about zero. A failure points to leakage or an estimator that finds effects that are
    not there. It cannot show that the adjustment set removes confounding."
  - random_common_cause: "cleverly adds a column of pure noise to the adjustment set, so the
    estimate should barely move. The shift shows how much the learners move at this sample size."
  - subset: "cleverly refits on random {share} samples of the rows. If the standard error is right,
    the refits spread about as much as the expected SD. A larger spread says the standard error is
    too small; it cannot show bias."
  - negative_control_outcome: "cleverly refits with an outcome the treatment cannot affect. An
    estimate far from zero can reveal bias that remains after adjustment, a poor control, or a bias
    that does not reach the main outcome. An estimate near zero does not prove there is no
    unmeasured confounding."
  - dummy_outcome: "cleverly replaces the outcome with random noise unrelated to treatment and
    covariates, so the true effect is zero, and checks the bias, the std. error and the interval's
    coverage against that known answer."
  - simulated_outcome: "cleverly replaces the outcome with one simulated from a stated model with a
    known effect, and checks the bias, the std. error and the interval's coverage against it."
  - bootstrap_measurement_error: "cleverly resamples the rows, adds the stated measurement error to
    {variables} and refits. The refits show how far the estimate moves under that error; they do
    not test the fit."
  - bootstrap_stability, plasmode, future_treatment: worded the same way from the module docstring
    (plasmode "an outcome simulated to resemble yours, with a known effect"; future_treatment "a
    later treatment, which cannot cause an earlier outcome, so its effect should be about zero").
  Extra notes: `refit_failures` (warning) when some test has `n_failed > 0`: "{k} of {n} repeats of
  {test} failed and are left out of its row; report.draws_frame("{test}") lists why." `refit_spread_diagnostic`
  (warning) when a test's `inference` withholds inference: "The refits of {test} report no standard
  error, so the {label} used by its statistic is a diagnostic." (label from `SPREAD_LABELS`).
- Full sections: "What each test was compared with": per test the plain scope sentence (3.3);
  "Declarations": for generated-outcome tests the process name, the family and the declared
  effect; for measurement error the variables and the resampling; "Draws": successful and failed
  counts per test. No seed (Eric's no-internals rule; `random_state` stays on the object).

### 3.2 Repr

`RefutationResult(ate, 3 tests, no pass or fail)`; `RefutationTest(placebo, mean=-0.045,
sd=0.091, no pass or fail)`. `RefutationResult.__repr__` stops returning the summary; `_repr_html_`
returns `summary().as_html()`.

### 3.3 The scope sentence in plain words

`_interpretation.resolve` keeps `sentence` (it is data, read by tests and the registry). A new
pure function `plain_scope(resolution, fit)` in `_interpretation.py` builds the summary's sentence
from the same `Resolution`: licensed: "A simulation study of this kind of fit (or an exact
reference) sets its pass or fail."; descriptive with a nearest row: "The nearest fits studied used
{scope in words}; this fit differs in {mismatches in words}." `CalibrationScope.describe()` stays
an internal builder (plan 3.1 Fold row); `plain_scope` reads its fields: methods by
`method_short_name`, learners by `vocabulary.learner_name` (no constructor reprs), `n >= 2000` as
"2,000 rows or more", cross-fitting "folds=5" as "out-of-fold predictions (5 folds)". The
mismatch list uses the same words ("no out-of-fold predictions", "a different treatment model", "600
rows, fewer than 2,000"). The `RefutationTest.scope_sentence` field keeps today's text.

## 4. Single checks (group D)

### 4.1 `ScoreCheck` ("Equations solved")

- Title "Check of the estimating equations". Header: `Result` (passed/failed), `Equations`
  (count), `Allowed error` ("{tolerance} x std. error / sqrt(n)" in words: "{tolerance} of a
  standard error, per row" for the relative rule; "declared stopping rule ({name})" when
  `declared`), `Rows` (`n`).
- Table: `equation` (row name with internal words replaced: "mean" "outcome means", "(mechanism)"
  "treatment model", "(reduced)" "reduced regression", "(D*_g)" "treatment correction", "(D*_Q)"
  "outcome correction", "identity" "same expression", "[draw k]" "split k"), `kind`
  ("correction step", "standard error", "correction", "identity check", "diagnostic"), `remaining
  error` (|score|), `before` (`score_initial`), `allowed` (threshold), `ratio`, `result`. Number
  formats unchanged (the stability test keeps its substrings).
- Reading: today's PASS/FAIL sentence reworded: "The correction step solved every estimating
  equation to within its allowed error, so the interval rests on a solved equation." / "{k} of
  {n} equations were not solved within their allowed error ({names}); the interval may be wrong."
  / declared rule: "The correction step met its declared stopping rule on every equation it judges
  by that rule; those equations are solved to the rule's bound, not to machine precision."
- Notes: `stopping_rule` (reuses T0's code and text for the residual line), `identity_failure`
  (warning, today's identity lines in plain words: "{k} of the failed rows compares two
  computations of the same expression and they disagree. That is a defect in cleverly, not in your
  data; please report it."), `efficiency` (note, DR-TMLE: "The standard error comes from the
  doubly robust estimator's own curve, which keeps the interval valid under the method's
  conditions. It is not the most precise curve available."), `row_not_converged` (warning, per
  row with `failure`, `folds_converged` short, or a large Hessian condition, one sentence each,
  joined).
- Full section "Details": the per-row residual lines (`_notes()` today) in plain words.
- Repr: `ScoreCheck(passed, 2 equations, worst ratio 0.00)`.

### 4.2 `CorrectionCheck` (DR-TMLE)

- Title "Check of the DR-TMLE corrections". Header: `Result`, `Rows`, `Equations`, `Allowed
  error`, `Split shown`/"all splits" (cross-fitted or not as `Predictions`).
- Table: `split`, `arm`, `correction` ("treatment correction", "outcome correction"), `solved`,
  `reported`, `remaining error` (`format_within` as today), `bias from the cap` (B_clip; "-"
  where today prints "-").
- Reading: "Every correction is a negligible mean of the same expression the correction step
  solved." / failure sentence from `_verdict()`.
- Notes: `scale` ("Scores are on the outcome's own scale, {x} times the fitting scale."),
  `cap_binding` (warning when `truncations_active`: today's truncation sentence in plain words,
  "The cap on extreme weights binds on {k} of {n} rows at the end of a split, so the estimator is
  the capped one, not the one the theorem covers."), `theorem_scope` (note when not active: "No cap
  binds, so this fit is the estimator the DR-TMLE theorem covers.").
- Full section "Details": per-draw margins (`gr1_margin`, observation margin) in words.

### 4.3 `NuisanceDiagnostics` ("outcome and treatment models")

- Title "Outcome and treatment model check". Header: `Models` (count), `Predictions`
  ("out of fold" / "in sample", from `evaluation`), `Split shown` ("split 1 of 3") when
  `n_repeats > 1`, `Result` ("no pass or fail" unless a calibration finding fires, then "needs
  attention"; the code decides it as today).
- Main table: `model` ("treatment model", "outcome model", "missingness model", ...), then the
  metric columns that some row has, with plain headers: `AUC`, `Brier score`, `log loss`, `R2`,
  `MSE`, `calibration slope`, `slope SE`, `regression slope`.
- Second table "Super learner weights" when a model has learner weights: `model`, `learner`,
  `weight` (weights above 0.001, as today).
- Third table "Spread between splits" when `repeat_spread`: `estimand`, `splits`, `SD between
  splits`, the reported spread under its `SPREAD_LABELS` label, `ratio`.
- Reading: "The models show no problem these metrics can detect." / "{k} finding(s) about the
  models; see the warnings." / C-TMLE working model: "The treatment model here is the one the
  collaborative search chose, so its metrics describe that working model, not treatment given all
  covariates."
- Notes: `calibration` (note: in-sample or out-of-fold sentence of `_calibration_lines`, plain),
  `model_finding` (warning, today's `findings` texts, one sentence each, joined), `weak_treatment_model`
  (note, AUC < 0.55 on a binary propensity that is not a working mechanism: "The treatment model
  predicts treatment barely better than chance (AUC {auc}). Treated and untreated rows look alike on
  these covariates, so overlap is good and these covariates leave little room for confounding."),
  `working_model` (note, C-TMLE), `no_inference` (reuses T0's code; text from the status's
  `plain_reason`), `split_ratio` (note: "The ratio of the SD between splits to the reported spread
  is a description; no threshold applies."), `selection` (note: the C-TMLE selection in words,
  "The collaborative search chose candidate {k} of {m} for {estimand}.").
- Full section "Details": omissions (selection unavailable, outcome not fitted, split spread
  unavailable) with reasons through `without_roadmap`.
- `NuisanceModelReport` repr: `NuisanceModelReport(treatment model, AUC 0.597, Brier 0.242)`.

### 4.4 `PositivityReport` ("overlap")

- Title "Overlap check". Header: `Rows`, `Probability limits` ("[0.032, 0.968]"), `Result`
  (adequate "no strain found", strain "needs attention", serious "serious"), `Treatment model`
  ("known (declared)" when known), `Split shown` when repeated, `Units capped` ("{k} ({pct})").
- Tables, in order:
  1. "Treatment probabilities by group" (`kind="other"`): group (overall, treated, control, or arm
     labels), then the quantile columns (`0%` .. `100%`).
  2. "Weights by arm": `arm`, `rows`, `effective rows`, `effective share`, `top 1% share`, `top
     5% share`.
  3. "Rows near 0 or 1": `threshold`, `share below`, `share above 1 - t`.
  4. "Weight concentration in the estimating equation" (when `group_score_load`): `group`,
     `rows used`, `effective rows`, `effective share`, `top 1% share`, `top 5% share`, `largest
     weight`, `limits`, `capped`. The `equation` and `zero load` columns move to full detail.
  5. "Other probabilities in the weights" (when `mechanisms`): `probability`, `min`, `1%`, `5%`,
     `median`, `effective share`, `top 1% share`, `top 5% share`, `capped`.
- Reading: today's tier sentence, plain, keeping each condition: adequate "No more than {pct} of
  units were capped, so the cap on extreme weights does not drive this estimate."; strain "{pct} of
  units were capped at {limits}. Report truncation_curve() beside the estimate so readers see how
  much the answer depends on the cap."; serious "{pct} of units were capped at {limits}, so the
  estimate leans on the cap rather than the fitted model for those units. The cap does not change
  the question, but treat the estimate as sensitive to it and check truncation_curve() before you
  draw conclusions."; mechanism strain "{name} falls to {min} and leaves an effective {share} of
  the rows it weights, so a few rows carry outsized weight whatever the treatment overlap looks
  like. Check {curve}."
- Notes: `effective_share` (note, always when an arm ratio is finite: "The smallest arm keeps an
  effective {pct} of its rows after weighting. That share describes how concentrated the weights
  are; it is not a test, and no threshold applies."), `equation_concentration` (note, when group
  rows exist: "In the estimating equation the weights concentrate most for {group}: {eff}
  effective rows of {rows} ({pct}). This describes how unevenly rows are weighted; it is not the
  estimator's sample size or a test of overlap."), `simplex` (note, more than two arms and
  deviation > 0), `composed_excluded` (note, today's `_composed_note` in plain words),
  `group_omitted` (note, omissions), `first_split` (note when repeated: "Overlap is shown for
  split 1 of {R}; each split fits its own treatment model.").
- Full section "Details": the clever-covariate maxima as "largest weight in the correction step",
  the `equation` names and zero-load counts, the derived-row bound labels, the composite-tilt line.
- Repr: `PositivityReport(n=600, capped 0 (0.0%), no strain found)`.
- `verdict()` returns the reading; `severity` unchanged.

### 4.5 `WeightReport` ("observation weights")

- Title "Observation weights". Header: `Weight column` (name), `Kind` (plain kind: "probability
  weights, treated as fixed" / "estimated"), `Rows`, `Effective rows` ("{e} (design effect
  {d})"), `Weight range` ("{lo} to {hi} times the mean"), `Variation` (CV).
- Table: `largest share` rows "top 1%", "top 5%" with `share of total weight`.
- Reading (when the existing dominance verdict fires): "The weights dominate: the effective
  sample is under a quarter of the rows, so estimates rest on a few heavily weighted rows."
  Otherwise none.
- Notes: `weighted_population` (reuse T0's code), `weights_fixed` (note: "The standard error treats
  the weights as fixed known numbers. Stratification and finite-population corrections are
  ignored, which is conservative; a multi-stage design must give its sampling units with id=."),
  `outcome_adaptive_weighted` (note, today's C-TMLE sentence, plain).
- Full section "Estimand": today's dP_w and influence-curve lines (statistician detail is
  allowed at full detail, minus internal terms).
- Repr: `WeightReport(w, effective n=272.3 of 300)`.

### 4.6 `InfluenceReport` (new summary)

- Title "How single rows move the estimate". Header: `Rows`, `Estimates`.
- Table: `estimand`, `effective rows` (kish), `skewness`, `kurtosis`, `SE uncertainty`
  (variance_rel_sd), `coverage loss` (edgeworth_loss), flagged (`sparse`): "few rows dominate" /
  "-".
- Reading: none flagged "No estimate rests on a few rows."; flagged "{names}: a few rows carry much
  of the estimate, so a Wald interval can cover less often than its level; a bootstrap or a larger
  sample helps."
- Notes: `influence_terms` (note: what skewness and the coverage loss mean, one sentence each).
- Repr: `InfluenceReport(ate, effective rows 185.5)`.

### 4.7 `truncation_curve()` returns `TruncationCurve`

A frozen object in `assessment.py` holding the frame it returns today (`frame` attribute), with
`to_frame()` (the same frame), `summary()`, a one-line repr and `_repr_html_`. It keeps frame
access the docs and tests use: `__getattr__` forwards to the frame (`.columns`, `.loc`, `.iloc`,
`.to_dict`, `.shape`, polars methods), `__getitem__`, `__len__`, `__iter__`, `__eq__` against a
frame raises (`TypeError` "compare curve.to_frame()") so a silent truthiness mistake cannot pass.
`isinstance(curve, pd.DataFrame)` callers move to `curve.to_frame()`; grep finds them in tests and
in the cells of `point-treatment-tmle.ipynb`, `twins-causal-inference.ipynb`,
`docs/user-guide/results-assessment.md:195` and `docs/user-guide/longitudinal.md:1092`. Each
notebook that calls it runs its slow test in the PR (plan 8.3); text cells that print the frame
change to `curve.to_frame()` only where a frame method that is not forwarded is called.

Summary: title "Estimate under other caps on extreme weights"; header `Estimate` (estimand),
`Fitted limits`, `Fitted estimate`; table: `limits`, `estimate`, `change from fitted`, `units
capped`; reading: the largest move in fitted standard errors when the frame has the spread
("Across these caps the estimate moves by at most {d} ({k} std. errors)."), otherwise the largest
move alone. Longitudinal curves use the same summary on their own columns.

### 4.8 Longitudinal diagnostics

- `LongitudinalDiagnostics` ("Overlap over time"): header `Regimens`, `Time points`, `Split shown`;
  table: `regimen`, `time`, `rows followed`, `share assigned` (or `assigned shares`), `largest
  weight`, `effective rows`, `share capped`, plus `converged` when any node did not converge;
  reading: the time point with the fewest effective rows: "Overlap is thinnest for {regimen} at
  time {t}: {e} effective rows of {n} followed."; notes `cumulative_weights` (the cumulative product
  sentence of the docstring in plain words), `capped_nodes` (warning when any node caps every
  contributing row), `not_converged` (warning).
- `LongitudinalScoreDiagnostics` ("Equations solved over time"): header `Result`, `Equations`,
  `Allowed error` (relative tolerance in words); table: `regimen`, `time`, `component`,
  `remaining error` (relative score), `result`; reading as 4.1.
- `LongitudinalNuisanceDiagnostics` ("Models over time"): header `Models`, `Split shown`; table:
  `regimen`, `time`, `model` (plain role), `rows`, `loss` (name and value), `predictions`; second
  table "Spread between splits" as 4.3; notes for omissions (`model_omitted`).
- Each gets repr `Name(k rows, result)` and `_repr_html_`.

## 5. Combined reports and access objects

### 5.1 `ValidationReport` (`result.validate()`)

- Title "Quick checks of the fit". Header: `Result` (passed "passed", else "needs attention"),
  `Checks run`, `Need attention`, `Not run`.
- Table: `check` (`CHECK_NAMES`), `result` (`STATUS_WORDS`), `finding` (5.4).
- Reading: passed "Every quick check passed or gave a description; none needs attention." / "{names}
  need attention; see the finding beside each."
- Notes: `next_steps` (note: the distinct next steps, joined, when any).

### 5.2 `DiagnosticReport` (`diagnostics.run_all()`, `sensitivity.run_all()`)

- Title "Diagnostics of the fit" or "Sensitivity analyses of the fit" (from the items' surface,
  which `run_all` knows; a new field `surface: str = "diagnostics"` set by each facade's
  `run_all`). Header: `Checks run`, `Need attention`, `Not run`, `Refits allowed` (yes/no),
  `Re-estimates allowed` (yes/no).
- Table and notes as 5.1. Reading: none failed "No diagnostic failed." / "{names} failed."

### 5.3 `AssessmentReport` (`result.assess()`)

- Title "Assessment of the fit". Header as 5.1 over all three surfaces.
- Tables: "Checks" (rows of `_SUMMARY_CHECK_ORDER` statuses: check, result, finding), "Results"
  (completed rows: analysis, finding), "Not run" (omissions: check, why). The surface prefix
  (`validation.`, `diagnostics.`) moves to the check name only when a name repeats.
- Reading: "{k} checks need attention: {names}." or "No check needs attention."
- Notes: `next_steps`. The footer sentences ("Full ledger: call to_frame()...") become a note
  `report_access` ("to_frame() lists every row with its detail, next_steps() the suggested calls,
  and report(name) the full report of one check."). The contract in
  `test_post_fit_assessment_battery.py` that pins the footer text moves to that note's code and
  the three call names.

### 5.4 The finding column

`AssessmentItem` gains `finding: str = ""`, a plain one-sentence result each interpreter in
`assessment.py` writes beside today's `detail` (which stays the data column of `to_frame()`, with
its tests). The battery prints `finding`, or for an omission the refusal's plain reason
(`Refusal` text through `without_roadmap`, first sentence). Examples: support "{pct} of units
capped; the smallest arm keeps an effective {share} of its rows"; score_equations "{n} equations,
all solved" / "{k} of {n} not solved"; nuisance_models "{k} models; no finding" / "{k} findings";
refute "{n} tests; none failed; {k} give no pass or fail"; omitted_confounding "bias-adjusted
interval [{lo}, {hi}] at the default strengths"; robustness_value "a confounder explaining
{rv} of the remaining variation in both treatment and outcome would erase the effect"; evalue
"E-value {point} for the estimate, {limit} for the interval limit". Sensitivity findings use the
symbols' plain names and no `cf_y`/`nu2`. A to_frame column `finding` is added after `detail`.

### 5.5 `AssessmentItem`, `AssessmentCapability`, facades, `Replayability`

- `AssessmentItem` repr: `AssessmentItem(support, done (no pass or fail))`.
- `AssessmentCapability` repr: `AssessmentCapability(refute, available, refits the models)` or
  `(truncation_curve, not run (ask for it))`. Its fields keep their generated `__eq__`; the cache
  key test of T0 covers configuration objects only, and capabilities are not cache arguments
  (checked: `_assessment_cache._normalize` never sees one).
- Facades: `repr(result.diagnostics)` = `DiagnosticsFacade(support, nuisance_models, ...)` listing
  the available operations, cut at 100 characters; `_repr_html_` renders a Summary titled
  "Diagnostics available for this fit" with a table `check` (operation name, the call a user
  types), `what it answers` (`CHECK_NAMES`), `available` (yes / the status word), `cost` ("cheap",
  "re-estimates", "refits the models"). The facades get no public `summary()` (plan 3.1: Repr), so
  the contract fixtures do not list them; a test covers the repr and HTML.
- `Replayability`: title "What this saved result can redo"; table `action` (summarize stored
  checks, re-estimate from stored models, evaluate the stored representer in words "evaluate other
  quantities from the stored weights", refit the models, score new data, rerun on changed data),
  `possible` (yes/no); note `missing_parts` listing `unreconstructible` items. Repr
  `Replayability(summarize, refit)` naming the true fields.

## 6. Contract-test hooks

`tests/unit/test_summary_contract.py` reads TMLEResult fields in four places: `_user_names`
(`result.data`), `_authored` (`result.fit_warnings`), `_check_fidelity` (`to_frame()` keyed by
`estimand`) and `_check_header_counts` (`result.data.n`). T3 generalises them without loosening any
check on a TMLEResult:

- `summary_fixtures/__init__.py` gains `Case(build, names=(), fidelity=None)`; a module's `FIXTURES`
  value may be a callable (today's form) or a `Case`. `collect()` returns cases.
- `_user_names(case, obj)`: `obj.data` when the object has one (today's code), otherwise the
  case's `names` (the fixture states the user names it put in, for the escaping and placeholder
  checks).
- `_authored`: `getattr(obj, "fit_warnings", ())`.
- Fidelity: an object with an `estimates` table keeps today's check; any other fixture must give
  `fidelity(obj, text)`, a function that parses the printed text and compares each number with
  the value read independently from the object (`to_frame()` or the documented attribute). A
  fixture without either fails (`assert case.fidelity is not None or ...`), so a check fixture
  cannot pass vacuously. T3's checker module `tests/unit/summary_fixtures/_check_fidelity.py`
  reads a table back from the text by its title and compares each numeric cell with the raw value
  of the source attribute.
- `_check_header_counts` runs on objects with `data`; check fixtures that print `Rows` assert it
  in their own fidelity function against `obj.n`.
- Two deliberate-mutation controls for checks: a renderer that swaps two rows of the refutation
  table, and one that swaps the 25% and 75% quantile columns of the overlap table, each must fail
  the check fidelity.
- `test_the_full_summary_holds_every_short_fact` asks every summary for full sections. Every T3
  summary has at least one ("Details", "What each test was compared with", or for the battery
  reports "Rows not run", which lists each omission's full reason). Kept as is.

T1, T2, T4 and T5 hit the same four places; the planning thread is told when this lands so they
reuse `Case`.

## 7. Tests that assert today's text

`grep` finds today's strings in about 35 test calls on these summaries and in `.detail`-free asserts
of `VERDICT:` text in `test_refutation_gate.py`, `test_post_fit_assessment_battery.py`,
`test_rm18_*`, `test_adaptive_iptw_refute.py`, `test_bootstrap_measurement_error.py`,
`test_generated_outcome_refutation.py`, `test_structural_refutation.py`, `tests/e2e/`. Each moves
to the structured field (`facts["Result"]`, `reading`, `note_codes`, a table cell), each negative
paired with a positive witness (plan 8.2). Tests that read `verdict()`, `passed`, `rung`,
`scope_sentence`, `detail`, `severity` or frames are unchanged unless the `verdict()` sentence
they pin changed, in which case they pin the new sentence's facts (numbers and names), not its
words. No validation test loses an assertion about a number, a status or a tier.

`tests/studies/` and `tests/diagnostics/` do not parse summaries (checked: their `VERDICT` hits
are column names). No study, threshold, seed or artifact changes.

## 8. Docs

Per plan 8.3, T3 fixes doc code cells only where the `truncation_curve()` return type breaks
them, runs those notebooks' slow tests, and leaves printed outputs to T6. Two technical-reference
pages describe the battery footer and the refutation summary layout
(`docs/technical-reference/validation-methods.md`), and `docs/user-guide/results-assessment.md`
describes the refutation table columns; T3 updates those sentences and runs `python -m
tests.prose` and `nox -s docs`.

## 9. Delivery

Three PRs, each reviewed and merged on its own, in this order, so each review reads one coherent
diff:

1. Refutations (section 3), the shared vocabulary (section 2), the contract hooks (section 6).
2. Single checks (section 4, including `TruncationCurve` and its doc cells).
3. Combined reports and access objects (section 5).

Each PR: targeted tests (the contract test, the rewritten tests, the stability test, the slow
notebook tests for return-type changes), ruff, mypy, prose check; then push and let CI run the
full suite (Eric, 2026-10-24).
