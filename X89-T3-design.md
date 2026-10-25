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

## 10. Review and remediation (rev 2, 2026-10-24)

Opus medium review of rev 1: **REVISE**, 25 findings (2 blocking). Each is handled below. Where
this section and sections 1 to 9 differ, this section governs.

| # | finding | handled |
| --- | --- | --- |
| 1 | `TruncationCurve` wrapper breaks the cache (`_pack_cached` packs frames by module name) and `_truncation_item`'s `_frame_payload` | Frames stay everywhere inside: the cache, the interpreter and `AssessmentItem._report` hold the frame. The wrapper is built only on the way out, in `DiagnosticsFacade.truncation_curve` after `_cached`, and in `AssessmentItem.report`/`DiagnosticReport.reports()`/`AssessmentReport.report` for that operation's payload. `sensitivity.positivity.truncation_curve` and `longitudinal_truncation_curve` (T2's file) keep returning frames. No raising `__eq__`: the wrapper defines no `__eq__` (identity), and forwarding covers attribute access, `[]`, `len`, iteration. The PR classifies every call site (about 200 in 60 test files): attribute and item access keep working; `isinstance(..., DataFrame)`, `assert_frame_equal`, and polars-only functions that take a frame move to `.to_frame()`. The change moves to PR 3 (finding 25). |
| 2 | DR-TMLE `theorem_scope` drops cross-fitting; `cap_binding` keyed on exit rows only; lost sentences | Notes keyed on `contract` and `cross_fitted`, triggered by `truncations_active` (all witnesses). `theorem_in_sample`: "No cap binds, so this in-sample fit is the estimator the DR-TMLE theorem covers, under the theorem's conditions." `theorem_cross_fitted`: "No cap binds, so this fit uses the theorem's construction, but the theorem does not cover out-of-fold predictions when the reduced regression selects its form from the data." `cap_active` (note, not warning): "A cap is active ({which}, in plain words: the initial treatment model, the initial recording model, the treatment model at the end, the recording model at the end, the reduced regression). Simulation studies support such fits, but the theorem does not cover them. This is not a failure, and the result above does not read it." `unsolved_guard` (note): "{equations} is not among the equations this fit's guard= solves, so the reported standard error does not subtract it; its row is a description and is held to nothing." |
| 3 | Strings the contract rejects: call names with `nuisance`, replay parts, `L3` text, grammar | (a) `vocabulary.PUBLIC_CALL` regex matches a public call path (`result.diagnostics.<op>()`, `report.<name>(...)`, `result.sensitivity.<op>()`), and `_authored` replaces each match with `CALL` before the house-style check; a witness test shows "nuisance" outside a call still fails. (b) Replayability rows in plain words (5.5 rev 2 below). (c) `EVIDENCE_WORDS` become verb phrases without ids: L0 "gives a description only, with no pass or fail"; L1 "compares the refits with a stated reference, but how often it fails a correct fit is not measured, so it gives no pass or fail"; L2 "gives a pass or fail backed by an exact reference or by a simulation study of this kind of fit"; L3 "gives a pass or fail backed the same way, with an external package's result beside it". Note form: "For this kind of fit the test {words}." |
| 4 | Failed refutation reading overstates | "{names} failed. A failure points to the kind of defect the test is built to find, but a correct fit also fails by chance at about the rate its simulation study measured; the note for each failed test says what a failure suggests." |
| 5 | Wrong null for ratios, arm means and rule values; negative-control conditions | Every purpose takes its null from the test: the `expected` column and the notes print "about {null}, the value with no effect" from the test's own expectation (`~ 0`, `~ 1`, the outcome mean, or "no exact value"). Negative control: "cleverly refits with the control outcome you gave, which you assume the treatment cannot affect. Under negative-control assumptions this report does not check (a valid control, comparable to the main outcome), an estimate far from {null} can reveal bias that adjustment left; it can also mean the control is a poor one. An estimate near {null} does not show that unmeasured confounding is absent." |
| 6 | Per-test conditions in `detail` and `scope_sentence` lost at short detail | `RefutationTest` gains `conditions: tuple[str, ...] = ()`, filled where the test is built with the condition sentences it carries today (`_PLACEBO_SENTENCE`, `_NOISE_SENTENCE`, `_SUBSET_SENTENCE`, `_NEGATIVE_CONTROL_SENTENCE`, `_PRE_TREATMENT_SENTENCE`, `_FUTURE_TREATMENT_SENTENCE`, `_STABILITY_SENTENCE`, `BAND_SENTENCE`, the Markov-kernel and known-mechanism clauses, the measurement-error and generated-outcome sentences). A test's short-detail note = plain lead (purpose) + every condition sentence + the evidence sentence. `detail` and `scope_sentence` stay unchanged as data. Condition constants that use internal terms are reworded at their definition (none of the listed ones do today; the PR checks). |
| 7 | `weak_treatment_model` note false | "The treatment model predicts treatment barely better than chance (AUC {auc}). If the model captures how treatment was assigned, treated and untreated rows look alike on these covariates, which favours overlap." No confounding claim. The tests in `test_ctmle.py` that pin today's finding move to the note code and the AUC number. |
| 8 | `ScoreCheck` wording | `Allowed error` "{tolerance} x std. error / sqrt(rows)" on the default rule (the code's bar); declared rule as before. Pass reading: "The correction step solved every estimating equation to within its allowed error. That is needed for the {spread} to describe this estimate, but it does not show that it does." ({spread} = "standard error" or the diagnostic label.) Labelled status note `equations_only`: "This fit reports no interval, so the check verifies the equations only." DR-TMLE note `dr_curve`: "The standard error comes from the doubly robust estimator's own curve. Under the method's conditions its interval is valid; with one of the two models wrong it holds only in the cases cleverly.estimators.drtmle lists." (no efficiency claim). |
| 9 | Overlap Result word reads as a clearance; adequate mechanism case; symbols | `Result` names the cap only: "at most 1% of units capped" (adequate), "1% to 5% of units capped" (strain), "over 5% of units capped" (serious), from `severity` and the fraction the tier reads. Adequate reading: "{pct} of units were capped at {limits}, so the estimate does not lean on the cap. This check grades the cap only; the tables show the overlap itself." Mechanism branch, reading by trigger: clipping "{pct} of the {plain name} values were capped at {limits}; they divide the weights as the treatment probability does, so those rows carry outsized weight whatever the treatment overlap looks like. Check {curve}."; low effective share only "The {plain name} falls to {min} and leaves an effective {share} of the rows it weights, so a few rows carry much of the weight. Check {curve}." Plain names (`vocabulary.MECHANISM_NAMES`): `P(Delta=1|A,W)` "probability that the outcome is recorded", `P(Z=z|A,W)` "probability of the held intermediate value", the derived rows "joint probability of the treatment and a recorded outcome" (and the other compositions likewise); unknown names print as written. |
| 10 | `ValidationReport.passed` semantics | `Result` from the statuses: "failed" when any FAILED; "needs attention" when any WARNING; "incomplete" when a required check is DEFERRED or UNAVAILABLE; "passed" otherwise. Reading per value: failed "{names} failed."; attention "{names} need attention; each row says why."; incomplete "{names} did not run, so validation is incomplete."; passed "Every quick check passed or gave a description." `passed` itself is unchanged. |
| 11 | Nuisance trigger and finding texts | `Result` "needs attention" exactly when `findings` is non-empty (what `_nuisance_item` reads), else "no pass or fail". Each finding gets its own note code and plain text: `separation` "The treatment model separates the arms almost perfectly (AUC {auc}). That signals an overlap problem, not a good fit."; `recording_separation` "The recording model predicts almost perfectly (AUC {auc}): some units had almost no chance of a recorded outcome, so their weights are extreme. See result.diagnostics.support()."; `calibration` (the existing calibration finding, plain); `mean_only` "{model} put {pct} of its weight on the overall mean: no candidate beat predicting the average."; `weak_outcome_model` "The outcome model explains little of the outcome (R2 {r2}), so the estimate behaves like inverse-probability weighting and is correspondingly noisy." The `findings` property (data) keeps today's strings. |
| 12 | Influence advice | The note never advises an interval on its own; it says "The fit's warning names the interval to prefer for this kind of fit." Flag text: "{names}: a few units carry much of the variance, so the standard error is itself uncertain (relative SD {v}) and a Wald interval can miss its level." Coverage-loss note: "Coverage loss is predicted from the skew: positive means the interval covers less than its level, negative more." "Units" means clusters when the fit has clusters (note `cluster_unit`). |
| 13 | Fidelity readers could pass vacuously | `_check_fidelity.py` readers take expected values only from `to_frame()` or documented attributes, never from `Cell.value`; each asserts every numeric cell of every table is matched to an expected value (a cell left unmatched fails). The row-swap mutation is parametrized over every check fixture whose first table has two rows. The contract asserts each `Case.names` entry occurs in the summary text. |
| 14 | Full sections missing | Each object has one: Influence "How these are measured" (the definitions); TruncationCurve "Limits tried" (the full grid with both bounds); longitudinal objects "Details" (SDR and IPSI columns, policy-node meaning); Replayability "What each action needs"; battery reports "Rows in full" (every row with its full detail text through `without_roadmap`, plus omissions' reasons), always non-empty. |
| 15 | Battery sensitivity findings written by T3 | No `finding` field. The battery's finding cell is computed at print time from the row's retained report: its `summary().reading` when the report has a summary with a reading (T3's checks; T4's if it adds readings); for a sensitivity row without one, "done; report('{op}').summary() shows it". Omissions print the refusal's first sentence through `without_roadmap`. T3 writes no sensitivity claims. |
| 16 | Disclaimer pins | Every disclaimer a test pins today (for example "not estimator effective sample size") stays pinned as note code plus the exact vocabulary text. Section 7's "facts not words" applies to verdict sentences only, never to disclaimers. |
| 17 | `WeightReport` gaps | The weights table is always printed (`measure`, `value`: effective rows, design effect, range relative to the mean, CV, top 1% share, top 5% share, rows with zero weight), so constant weights still give a table. `weights_fixed` fires for fixed weights only; `weights_estimated` (note) for estimated weights, today's paragraph in plain words with the roadmap id removed; `zero_weights` (note) when any row has zero weight. `weighted_population` is not reused here (finding 23); the note `weights_population` says what the weights' population is without pointing at this report. |
| 18 | Refutation Method fact; result column; example | No Method fact (the report holds no method). Result column prints "no pass or fail" (same words as `CHECK_RESULTS`). The 3.1 example follows the spec. |
| 19 | Unwritten purposes | plasmode: "cleverly replaces the outcome with one simulated from models fitted to your data, with a known effect, and checks the bias, the std. error and the coverage against it."; future_treatment: "cleverly estimates the effect of a later treatment on a control measured before it, which the later treatment cannot cause, so the estimate should be about {null}."; bootstrap_stability: "cleverly resamples units, keeping their folds, and refits, to show how far the estimate moves." Each followed by its condition sentences (finding 6). |
| 20 | Longitudinal under-specified | Columns appear when present: `cause` (competing risks), `horizon` (horizon-indexed), `assigned shares` (categorical), `share trimmed`, `converged` when any node did not. Policy nodes: the assignment column header becomes "mean assigned probability" and a note `policy_nodes` says so. SDR (`target outside`, `prediction outside`, `bound binding`) and IPSI (`tilt range`, `mechanism share`, `degenerate`) columns print at full detail in a "Details" table. |
| 21 | TruncationCurve summary details | Table kind "other"; rows per (estimand, limits) with each estimand's own fitted pair; "change in std. errors" only when the frame's spread column is a standard error by its `spread_name`, otherwise the change alone; `share capped` as a share. |
| 22 | `CorrectionCheck` without rows | Header `Result` "no pass or fail"; one-row table `corrections` / "none reported"; reading "This fit reports no corrections." |
| 23 | Reused T0 notes do not fit | New codes `no_inference_check` ("This fit reports no interval, so the {label} here is a diagnostic, not a standard error.") and `weights_population` (17). |
| 24 | Docs list | Adds `msm-projections.ipynb` (cell 27, `assessment.report("truncation_curve")`), `scope-and-refusals.md:135`, and the facade docstring's Returns. |
| 25 | PR split | Each vocabulary entry lands with the PR that uses it. PR 1 refutations (+ `PUBLIC_CALL`, `EVIDENCE_WORDS` rewrite, the fidelity reader); PR 2 single checks (score, corrections, nuisance, overlap, weights, influence, longitudinal); PR 3 battery reports, item and capability reprs, facades, Replayability, and `TruncationCurve`. |

Replayability rows (finding 3): "show the stored checks", "re-estimate from the stored models
without refitting them", "evaluate other quantities from the stored weighting function", "refit
the models", "score new data", "rerun the same settings on changed data"; `missing_parts` lists
`unreconstructible` items, each mapped to plain words by a small table (`estimator
configuration` "the estimator's settings", the declaration constants "a declaration the refit
needs").

### 10.1 Re-review of rev 2 (APPROVE WITH CHANGES) and rev 2.1

| # | finding | handled |
| --- | --- | --- |
| N1 | Overlap Result words wrong for the mechanism branch; literal thresholds | The Result is worded from the branch that fired, with numbers from the constants the tiers read (positivity.py gains named constants `STRAIN_SHARE = 0.01`, `SERIOUS_SHARE = 0.05`, `MECHANISM_ESS_SHARE = 0.6` in place of the literals, values unchanged): treatment branch "{share} of units capped" (the fraction the tier reads, marginal or group, with its limits in the reading); mechanism branch "{share} of {plain name} values capped" or "{plain name} weights concentrated". |
| N2 | Plasmode purpose false | Adopted the reviewer's sentence: "cleverly resamples your covariates, draws treatment from a frozen treatment model and the outcome from the process you declared, with a known effect, and checks the bias, the std. error and the coverage against it." |
| N3 | Battery "Rows in full" prints details with internal terms | The interpreter strings in `assessment.py` are rewritten in plain words (alpha: the `detail` data column may change; tests that pin them move to the new facts). The next step `result.repeats[*].fluctuations['mean'].reduction.ill_conditioned` becomes "inspect result.diagnostics.score_equations() for the reduced regression's conditioning". A battery fixture on a DR-TMLE fit and one on a missing-outcome fit reach the nuisance, correction and conditioning rows. |
| N4 | `PUBLIC_CALL` broad | Matches only `result.diagnostics.<op>(...)` and `result.sensitivity.<op>(...)` with `<op>` in the declared capability operation names, and `report.<m>(...)` with `<m>` in {`to_frame`, `next_steps`, `report`, `reports`, `draws_frame`, `summary`}. |
| N5 | Failed reading assumes a simulation study | "...a correct fit also fails by chance, at about the rate its evidence measured or its exact reference sets." |
| N6 | `dr_curve` vs `equations_only` | Exclusive: `equations_only` on a status that withholds inference, `dr_curve` otherwise. |
| N7 | Influence pointer and flag wording | Pointer only when the result recorded a `fit_warning_sparse_influence` record (the facade passes the flag into the report's summary context; the report gains `warned: bool = False`, set by the facade). Flag text: "{names}: the variance estimate is itself noisy (relative SD {v}, above the {threshold} that triggers the warning), so a Wald interval can miss its level." |
| N8 | Row-swap mutation can run on nothing; effective-share wording | A witness asserts at least one fixture per check family reaches the mutation with two differing rows. Mechanism wording: "...leaves an effective {share} of the rows it weights, below the {threshold} share at which this check reports it." |
| 9, 10, 19 | partly | 9 by N1; 10: "incomplete" when any check is DEFERRED or UNAVAILABLE (every item counts, as `_BLOCKING`); 19 by N2. |

## 11. As built (PR 3)

Where the code departs from sections 5 and 4.7, the code and its tests decide. The departures:

- **Assessment order.** `AssessmentReport.summary()` prints `Results`, then `Checks`, then `Not
  run`, keeping the recorded result-first decision of cleverly-tmle PR 198. The header's `Need
  attention` count and the reading name every failed or warned check.
- **Finding.** A table prints the first sentence of the retained report's reading; `Rows in full`
  prints it whole. A row that retained no report, and an omission, print the first clause of
  `detail`. The interpreter `detail` texts are not printed, so their terms of art stay in
  `to_frame()`.
- **Words.** `STATUS_WORDS` are "done", "on request", "not available"; `CHECK_NAMES` are shorter
  ("refutation tests", "influential rows", "robustness value", "covariate benchmark",
  "worst-case bounds", "missing not at random", "missing-data tipping point") so the three-column
  table fits 78 characters.
- **Labelled inference.** A retained nuisance report under a labelled inference status adds the
  status's `plain_reason` as the note `inference_status`.
- **Facades.** The display's `available` column is yes/no; the note `why_not` names each check
  that cannot run with its status words and points at `capability(name).reason`.
- **Replayability.** The reading names only what the record cannot redo.
- **TruncationCurve.** Identity equality, dunder lookups stay on the object, `run_all()` and the
  cache keep the frame. The reading divides by the fitted pair's `std_err` and prints the change
  alone for `plugin_std_err` or a longitudinal curve (note `no_spread`).
