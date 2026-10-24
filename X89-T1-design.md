# X89 T1 design note: point-estimate summaries (group B)

Thread T1 ("Point-estimate summaries"), plans branch `claude/project-thread-8wj1qh`, against
cleverly-tmle main 49465d9 (after #477, the T0 summary layer). Scope: X89-plan.md rev 2.2 section
3 group B, 3.1, 8.1 row T1, 8.3. Builds on X89-T0-design.md and the "Write a summary" section of
`docs/development/contributing.md`. Every label and note text lives in
`cleverly._summary.vocabulary`; every estimates table goes through `estimates_table`.

## 1. Rows of 3 and 3.1 checked against the code (8.3 step 1)

| object | where | decision | note |
| --- | --- | --- | --- |
| `TMLE`, `CTMLE`, `DRTMLE`, `AdaptiveIPTW` `_summary_facts` | `estimators/tmle.py`, `ctmle.py`, `drtmle.py`, `iptw.py` | overrides | T0's base hook prints their method records verbatim under "Method details"; T1 replaces those with plain facts (section 3) |
| IPSI, g-computation, IPW, parametric g-formula | `methods.py` (`IPSIMethod`, `_BaselineMethod` subclasses) | not T1 | each refuses a point-treatment functional (`BASELINE_POINT_REFUSAL`, `IPW_POINT_REFUSAL`, IPSI "A point-treatment functional refuses the method"), so they only return `LongitudinalResult`, which T2 renders. Told to T2 through the planning thread |
| `TMLEResultSet` | `estimators/base.py` | Summary | multi-level controlled direct effects (section 4) |
| `ParameterEstimate` | `inference/influence.py` (not `results.py`) | Summary | also what `ratio()` and `contrast()` return |
| `WaldTest` | `inference/influence.py` | Summary (new, missed by 3.1) | `estimate.wald_test(null=)` returns it: a test result, as statsmodels prints one |
| `BootstrapResult` | `inference/bootstrap.py` | Rename + Summary | `summary(name, alpha, ...)` becomes `interval(...)` (one src caller, `inference/results.py:1051,1059`, one test) |
| `BootstrapSummary` | `inference/influence.py` | Repr | it does not know its own inference status, so its summary describes the replicates only |
| `SimultaneousBands` | `inference/multiplier.py` | Repr (new, missed by 3.1) | `result.simultaneous`; the parent prints the bands table |
| `repeat_spread()` | `inference/results.py:510` (shared by `TMLEResult` and `LongitudinalResult`) | Object | `RepeatSpread`, a `Mapping[str, float]`; the longitudinal method calls the shared function, so T2's result gets the object with no edit to T2's files |
| `CVTargeting` | `estimators/base.py` | Summary | |
| `CTMLESelection` | `estimators/ctmle.py` | Summary | |
| `CTMLEOutcomeAdaptiveFit`, `CTMLEDerivativeFit` | `estimators/ctmle.py` | Repr | both already have a text `summary()`; it moves onto the shared layer |
| `ReducedFit` | `estimators/drtmle.py` | Repr | |
| `AdaptiveIPTWFit` | `estimators/iptw.py` | Repr | |
| `VariableImportanceResult` | `variable_importance.py` | Summary | |
| `SuperLearnerDiagnostics` | `learners/super_learner.py` | Repr | `SuperLearner`'s own repr is configuration and stays |
| `coefficients()`, `influence_frame()` | `estimators/base.py` | unchanged frames | |
| `_support_rows.py` user text | | ids out | 40 `limits=` strings and the `SHORTFALLS`/`_PLUGIN_LIMIT` sentences carry `(F28)`, `(X8)`, `(RM18)`, `(X20)` ... at their end; each id moves to a comment above its string, wording otherwise kept. No test matches these strings |

"Repr" objects still get a `summary()` on the shared layer: contract item 8 (T6) requires a fixture
for every Summary and Repr class and the contract calls `summary()` on every fixture, and
`_repr_html_` renders that summary. So every object in the table gets `summary(detail=)`, a
`short_repr` one-line repr, and `_repr_html_`.

Not T1, left as they are: the learners' internal fit records (`ParametricFitDiagnostics`,
`DensityDiagnostics`, `L1Fit`, `MechanismFit`) are reached only through fitted learner attributes,
not returned by a result seam, and define no `to_frame`/`to_dict`. `BootstrapBand` is built by the
longitudinal fit and printed by T2's parent summary.

Fold: `TMLEConfig.describe()` has no caller in `src` or `tests`; it is deleted. The `describe()`
sentences of `CTMLESelection`, `CTMLEOutcomeAdaptiveFit`, `CTMLEDerivativeFit`, `ReducedFit` and
`AdaptiveIPTWFit` are no longer printed by any T1 summary, but `assessment.py:3328` and
`validation/nuisance.py:592` (T3 files) embed `selection.describe()` in their report lines, so they
stay as internal sentence builders (as plan 3.1 keeps `CalibrationScope.describe()`). Their texts
lose the roadmap pointer ("No stacked interval (X58)") in T1; T3 decides how its reports word them.

## 2. Shared-layer additions (in T1's PR, with tests)

Superseded after review (finding 9) and the agreement with T3: no production `sources` field and
no `estimates_table(labels=)`. Fidelity for a table without an `estimand` frame is a per-fixture
reader, `Case(build, names=(), fidelity=None)` in `tests/unit/summary_fixtures/__init__.py` (T3
commit 146121f8, which T1 cherry-picks; whoever merges first lands it). The label-to-column map
lives in the test, so the builder cannot certify itself. `Case.names` supplies the user names
(candidates, covariates) the id and escaping checks read for objects without `.data`.

- Vocabulary additions (each used by a T1 summary, each fired by a fixture): the header labels,
  titles, column labels and note codes of sections 3 to 9, in one "point-estimate objects (T1)"
  block of `vocabulary.py`; spread labels for `cv_std_err`, `cv_plugin_std_err`,
  `pooled_std_err`, `pooled_plugin_std_err` with no "pooled" in the printed text.
- `inference/multiplier.py` (no owning thread) is claimed by T1 for `SimultaneousBands`.

## 3. Method hooks (`_summary_facts` overrides)

All four keep T0's header and notes; they change the Method value, the model facts and the
"Method details" section, which becomes plain sentences (no `Qbar`, `epsilon`, `fluctuation`,
`psi*`, `g_bounds`, roadmap ids).

**TMLE**: unchanged (T0's base).

**CTMLE** (`CTMLE._summary_facts`), by `result.extra["ctmle"]`:

| record | Method | Treatment model | extra header | Method details (full) |
| --- | --- | --- | --- | --- |
| `CTMLESelection`, covariate strategies (`greedy`, `ordered`, `discrete`) | "collaborative TMLE (C-TMLE), {strategy words}" | "{learner} on {chosen covariates}" or "{learner}, intercept only" | Chosen: "candidate {k} of {m}, by cross-validated risk" | "The search built {m} candidate treatment models {how} and chose the one with the lowest cross-validated {loss} risk{, with a variance penalty}."; "Left out of the chosen model: {dropped}. The search chose by risk; it does not show why a covariate was left out." (only when some are); patience and final-step sentences; restricted-pool sentence "The search drew only from {pool}, as the design declares." |
| `CTMLESelection`, `lasso` | same | "lasso logistic regression at the chosen penalty" | same | same, with "along a lasso penalty path" |
| `CTMLESelection`, `learners` | same | the chosen candidate's learner name | same | same, plus "The declared learners {do / do not} get steadily better at predicting treatment along the declared order." |
| `CTMLEOutcomeAdaptiveFit` | "collaborative TMLE (C-TMLE), outcome-adaptive" | "built from the outcome model's predictions, one model per arm" (per arm) or "one model on the outcome model's predictions" (shared) | | per-arm factors and strata in words; on an admitted stacked fit: "Its intervals come from one stacked estimating equation of the declared parametric outcome and treatment models. Each interval covers the arm mean when the outcome model is correct; otherwise it covers the value the estimate settles at, which can move with the sample size while a probability limit binds." Refusal: "No stacked interval: {reason without ids}" |
| `CTMLEDerivativeFit` | "collaborative TMLE (C-TMLE), derivative form" | "lasso logistic regression at penalty {p}" / "two declared learners" / "two declared probability arrays" | | "A second, partner treatment model {at penalty q} adds one more equation per arm, which the fit solves along with the usual one." |

Strategy words (vocabulary `CTMLE_STRATEGIES`): greedy "adding covariates one at a time",
ordered "adding covariates in a fixed order ({preorder words})", discrete "over declared covariate
sets", lasso "along a lasso penalty path", learners "over declared learners".

**DRTMLE**: Method "doubly robust TMLE (DR-TMLE)". Extra header: none. Method details: guard empty:
"No extra equations were solved, so the estimate is the ordinary TMLE." Otherwise: "The fit solved
extra equations from {reduction words} so that the interval stays valid when {guard words}, under
conditions on the other model that the fit cannot check." Guard words: Q "the outcome model is
wrong and the treatment model is right"; g "the treatment model is wrong and the outcome model is
right"; both joined by "or". Reduction words: univariate "three one-dimensional regressions"
(Benkeser et al. 2017), bivariate "one two-dimensional treatment regression" (van der Laan 2014),
missing_outcome "five regressions for missing outcomes" (Díaz and van der Laan). Composite route:
"Missing treatments and outcomes enter through one combined recording indicator." The source
sentence (drtmle `guard`: "guards against misspecification of the outcome regression") is checked
in the implementation review.

**AdaptiveIPTW**: Method unchanged; Method details: "The treatment model was adjusted in {rounds}
rounds, {stopped words}." with stopped words tolerance "until the weighted score of every estimate
met its tolerance", cap "and stopped at the round limit before every score met its tolerance".
Form one_step: "The estimate is the one-step correction of the weighted mean." A cap stop also adds
a note `rounds_capped` (warning): "The weight adjustment stopped at its round limit before the
weighted score of {keys} met its tolerance, so the estimate may keep a bias the adjustment was
meant to remove." Keys in plain row names.

## 4. `TMLEResultSet.summary()`

One entry keyed `None`: the result's summary (unchanged). Several levels (a controlled direct
effect at each value of the intermediate):

- Title "Controlled direct effects ({method})".
- Header: the facts that are equal at every level, plus Question "effect of {A} on {Y} with {Z}
  held at each level below for every unit" and `INTERMEDIATE` "{Z}: {levels}".
- One estimates table over all levels, built by `estimates_table` with row labels "{name} at
  {Z} = {z}" (`vocabulary.LEVEL_ROW`), sourced from the stacked `to_frame()` (rows matched on
  estimand and the `intermediate` column).
- Notes: each level's notes; a code whose text is equal at every level prints once, otherwise one
  note with "At {Z} = {z}: {text}" per level. One note `levels_separate` (note): "Each level is a
  different parameter. The levels do not split the total effect into direct and indirect parts,
  and their difference is an interaction contrast, not a mediated effect." (the class docstring's
  statement).
- Full detail: each level's sections, titled "{section} ({Z} = {z})" when they differ.
- Repr: `TMLEResultSet(levels=2, Z=[0, 1], method=TMLE)`; a single-entry set's repr is its
  result's repr.

## 5. `ParameterEstimate` and `WaldTest`

`ParameterEstimate.summary()`: title "Estimate: {name}". Header: `ESTIMAND` name, `ROWS` n,
`CLUSTERS` when `n_clusters != n`, `SCALE` (difference, level, fraction, or "ratio (interval on the
log scale)", "transformed ({transform})"), `REFERENCE` "normal" or "t, {df} df". Table: one row
from `estimates_table({name: self})`, with its notes (`no_inference`, `experimental`,
`spread_scale`, `t_reference`). Full section "Settings": the support reason in plain words when
experimental, and "The interval and p-value are computed at level {1 - alpha}." Repr:
`ParameterEstimate(ate=1.513, 95% CI [1.422, 1.603], n=2000)`, or `ate=1.513 (no interval)`, plus
`experimental` when experimental (plan 6.3: the mark stays in the repr). Gains `to_frame()` (the
`to_dict()` row, pandas when installed, else the dict of lists) as the fidelity source; it is the
data interface statsmodels' `summary2` would give.

`WaldTest.summary()`: title "Wald test: {name}". Header: Estimate, Null value (as written), Scale,
Reference. Table (sourced from a new `to_dict()`): statistic, p-value. Notes: `null_scale` when
the scale is ratio or transformed: "The test compares the estimate with the null on the log (or
transformed) scale, where the interval is built." Repr: `WaldTest(ate, null=1, z=2.31, p=0.021)`.

## 6. Bootstrap objects

`BootstrapResult.interval(name, alpha, *, interval, estimate, acceleration)` is today's
`summary(...)`, renamed. New `BootstrapResult.summary()`: title "Bootstrap replicates". Header:
Resampling ("rows" or "clusters"), Replicates requested, Failed. Table (sourced from a new
`to_frame()`): row | usable replicates | mean of replicates | SD of replicates | smallest |
largest. No interval and no "SE" label: this object does not know whether its fit supplies
inference. Notes: `bootstrap_failed` (warning, when `n_failed > 0`): "{k} of {n} replicates failed
and are left out, so every interval from these replicates is conditional on the replicates that
ran." `bootstrap_describes` (note, always): "These describe the replicate estimates. The fitted
result's summary says whether they give a confidence interval for this fit."

`BootstrapSummary.summary()`: title "Bootstrap interval". Header: Interval ("percentile" or
"BCa"), Usable replicates, Failed. Table: SD of replicates, the two limits labelled "{kind} lower"
/ "{kind} upper". Same two notes (the describes note worded for one interval). Repr:
`BootstrapSummary(sd=0.046, percentile [1.42, 1.60], replicates=200)`, plus `experimental`.

`SimultaneousBands.summary()`: title "Simultaneous {level} bands". Header: Critical value, Rows,
Multiplier draws, Multiplier kind. Table: row | lower | upper. Note `simultaneous_bands` (T0's
text) plus `bands_experimental` when experimental. Repr: `SimultaneousBands(rows=5, level=95%,
critical=2.31)`.

## 7. `RepeatSpread` (the return of `repeat_spread()`)

`class RepeatSpread(Mapping[str, float])` in `inference/results.py`: keys and values as today's
dict (`spreads["ate"]`, `.items()`, `dict(spreads)` keep working), plus `n_repeats`,
`std_errors` (the spread the interval uses: the std. error, or the plug-in diagnostic at a
withholding status), `scales`. `to_frame()`: row, spread, std_err or plugin_std_err, ratio,
scale. Summary: title "Spread across cross-fitting splits". Header: Splits. Table: row | spread
(diagnostic) | std. error (or the diagnostic label) | spread / std. error | scale ("log" for a
ratio). Notes: `split_spread` (note): "Each spread is how much the estimate moved between {R}
random splits into folds. It is a diagnostic of how much the split matters, not a standard
error; the std. error already includes it." `spread_missing` (note) when a value is nan: "{rows}
{has/have} no spread: a split gave a value the {scale} scale cannot take." Repr
`RepeatSpread(ate=0.0065, ey1=0.0041, +3 more, splits=3)`. `print()` of the object gives its repr,
so the one doc cell that prints it (`docs/user-guide/longitudinal.md:1053`) changes output; T1
checks whether that page's output is asserted and updates it if so, otherwise T6 refreshes it.

## 8. `CVTargeting` and the C-TMLE records

`CVTargeting.summary()`: title "Cross-validated estimates". Header: Folds "{V} (sizes {a} to
{b})", Splits when repeats > 1. Table (sourced from `to_frame()`): row | fold-averaged | CV std.
error (or "CV SE (diagnostic)") | whole-sample | std. error (or plug-in label) | fold SD | fold
range. Notes: `cv_two_reports` (note): "The fold-averaged estimate evaluates each fold and averages
them, with the cross-validated standard error. The whole-sample estimate stitches the held-out
predictions together and evaluates them once. They agree for the means and the average effect at
equal fold sizes, and differ for ratios and for effects among the treated or untreated." (from the
class docstring); `cv_first_split` (note) when repeats > 1: "Both estimates combine {R} splits by
their median; the fold columns describe the first split." Plus `no_inference` / `experimental`
from the status, worded by T0's templates. The common and per-fold adjustment coefficients
(`epsilon`, `fold_epsilon`) are targeting internals and leave the printout; they stay on the
object.

`CTMLESelection.summary()`: title "Collaborative treatment-model search". Header: Search (strategy
words), Estimand ("{estimand} ({components})" when joint), Criterion "cross-validated {loss}
risk{, penalized}", Candidates m, Chosen "candidate {k}", Folds V, Covariates searched (the pool,
"declared" when restricted). Table (sourced from `to_frame()`): candidate number | treatment model
(covariates or label) | in-sample risk | CV risk | chosen ("chosen", "final", or empty). Notes:
`left_out` (note) when the chosen model drops covariates: as section 3; `search_stopped` (note)
with patience: "The search stopped after candidate {k} because the cross-validated risk had not
improved for {p} candidates; later candidates were {not fitted / fitted but not scored}." or
"The stopping rule never triggered, so every candidate was scored."; `risk_order` (warning) on
`learners` when `treatment_risk_increases` is not empty: "The declared learners are not ordered
from least to most adaptive: treatment risk rises at candidates {list}. The search assumes that
order." The targeting step counts (`n_steps`) leave the printout.

`CTMLEOutcomeAdaptiveFit.summary()`: title "Outcome-adaptive treatment model". Header: Design (per
arm / shared), Strata when present. Table: arm (or factor) | treatment-model negative
log-likelihood. Note `stacked_interval` or `stacked_refused` with the section 3 sentences.

`CTMLEDerivativeFit.summary()`: title "Derivative C-TMLE". Header: Source, Training sets. Tables:
training set | penalty | partner penalty (lasso only); arm | derivative score before | after
(the equations the partner model adds; the fit drives "after" to zero). The epsilon coefficients
leave the printout.

`ReducedFit.summary()`: title "DR-TMLE extra regressions". Header: Guard (words), Reduction
(words), Probability limits. Table: regression (plain name from a vocabulary map of the keys
`qr`, `gr1`, `gr2`, `gamma_a`, ...) | learner result (the super learner's best candidate and its
CV risk when diagnostics exist). Empty guard: one-row table "none" and the "ordinary TMLE"
sentence as a note.

`AdaptiveIPTWFit.summary()`: title "Adaptive IPTW fit". Header: Form, Rounds, Stopped ("score
tolerance met" / "round limit"). Table: row | initial weighted mean | adjusted estimate | rows at
a probability limit. The plug-in SEs of the two forms are omitted (the parent prints the
diagnostic spread under its label). Note `rounds_capped` as section 3.

## 9. `VariableImportanceResult` and `SuperLearnerDiagnostics`

`VariableImportanceResult.summary()`: title "Variable importance". Header: Question "effect of each
candidate on {Y}, each with the other variables held as adjustment", Outcome, Method and models
(from the first fit's hook), Rows, Candidates k, Adjustment "{method} over {k} tests". Table:
`estimates_table` over the entries with labels "{candidate}" (or "{candidate}: {parameter}" with
several parameters) and one appended column "adjusted p-value" (source `p_value_adjusted`), rows
in entry order (sorted by adjusted p-value). Notes: estimates_table's; `multiple_testing` (note):
"The adjusted p-values control the false discovery rate over the {k} tests (Benjamini-Hochberg).
The intervals and the unadjusted p-values are not adjusted."; `separate_fits` (note): "Each row
comes from its own fit with that candidate as the treatment. Each needs its own no-unmeasured-
confounding and positivity conditions, and a row is not the candidate's share of an effect."
Full: each candidate's adjustment set. Repr: `VariableImportanceResult(candidates=4,
top=W2 adj. p=0.003)`.

`SuperLearnerDiagnostics.summary()`: title "Super learner". Header: Loss (plain: "squared error" /
"negative log-likelihood"), Candidates, Best candidate, Ensemble CV risk. Table (sourced from
`to_dict()`): candidate | CV risk | weight. Note `learners_failed` (warning) when some failed:
"These candidates failed to fit and were left out: {names}." Repr: `SuperLearnerDiagnostics(best=
LinearRegression, candidates=3)`.

## 10. Tests and docs

- Fixtures: `tests/unit/summary_fixtures/point_methods.py`, compact (n <= 300, explicit learners):
  CTMLE greedy, ordered with patience, lasso, learners (with a risk rise), outcome-adaptive per
  arm, derivative; DR-TMLE (both guards, and guard g only); adaptive IPTW (tolerance and a capped
  stop); a two-level CDE result set; a ratio `ParameterEstimate` from `ratio()`; a `contrast()` with
  a transform; a `WaldTest`; a bootstrap `BootstrapResult` with a failed replicate and its
  `BootstrapSummary`; `SimultaneousBands`; `RepeatSpread`; `CVTargeting` (fold scheme, repeats 2);
  `VariableImportanceResult` with two candidates; `SuperLearnerDiagnostics`. Each new note code
  fires on a fixture (`test_every_point_methods_note_fires`).
- Old-string tests move to structured fields, each negative with a positive witness: about 30
  asserts in `test_ctmle.py`, `test_ctmle_candidate_sequences.py`, `test_patience.py`,
  `test_treatment_covariates_collaborative.py`, `test_outcome_adaptive_per_arm*.py`,
  `test_ctmle_derivative_strategy.py`, `test_cv_targeting.py`, `test_repeated_crossfit.py`,
  `test_derived_scale_and_bootstrap.py`, `test_bootstrap_*`, and the T0 tests that read the old
  "Method details" lines. No validation test is weakened; no study, threshold, seed or artifact
  changes.
- Mutation controls: a hook that drops the dropped-covariates sentence fails the `left_out`
  witness; `RepeatSpread` with the spread and std. error columns swapped fails fidelity.
- Docs: grep `docs/` for every changed return type (`repeat_spread`, `BootstrapResult.summary`);
  run the slow notebook test for any notebook that calls them (none found so far). Printed outputs
  of other notebooks stay for T6. Docstrings numpydoc; `python -m tests.prose` if a doc page
  changes.

## 11. Review (Opus medium, 2026-10-24): APPROVE WITH CHANGES, and what changed

| # | change |
| --- | --- |
| 1 | DR-TMLE: guard Q reads "The fit solved extra equations meant to keep the interval valid when the outcome model is wrong. That protection is shown only for a known or correctly specified parametric treatment model, not for a flexible learner." Guard g adds "When the treatment model is wrong, no result shows the interval keeps its coverage." (drtmle.py:96-105) |
| 2 | C-TMLE criterion: "the candidate whose adjusted outcome predictions had the lowest cross-validated {loss}{, penalized for variance and bias}". Header Chosen uses `reported`; with a final step it reads "candidate {k} (final step)". |
| 3 | Outcome-adaptive stacked sentence keeps "pointwise", the weights condition, and says "while a limit on the treatment probabilities binds". |
| 4 | VI: BH note adds "if the tests are independent or positively dependent, which these fits do not guarantee"; count is the entry count; header "Multiple testing". |
| 5 | VI: note `fit_cautions` names the candidates whose fit carries a warning note and points to `result.fits[c].summary()`. |
| 6 | `cv_two_reports` and `split_spread` are worded from the inference status; withheld-status fixtures for both. |
| 7 | `bootstrap_failed`: "{k} of {n} replicates gave no usable estimate and are left out. If those were the resamples where a treatment group was rarest, the remaining spread, and any interval from it, is too narrow." |
| 8 | `BootstrapSummary` labels its limits as a diagnostic range when `diagnostic` or `below_floor`. |
| 9 | Section 2 rewritten (Case.fidelity, map in the test). |
| 10 | Every object gets a full Settings section; fidelity is per-Case; a single-entry `TMLEResultSet` repr is `TMLEResultSet(TMLEResult(...))`; `Case.names` for user names. |
| 11 | test_support_label.py, test_structural_support.py:139 and test_derived_scale_and_bootstrap.py:157 restated on `to_dict()` numbers and the new repr's mark; the golden file is not regenerated. |
| 12 | `RepeatSpread` is a `dict[str, float]` subclass, so T2's annotation holds with no edit. Contract hooks via T3's commit. multiplier.py claimed. Plain method facts dispatch on `result.extra` records (`estimators/_method_summary.py`), so the estimator-less path prints the same summary. |
| 13 | Rename callers: results.py:828, 838, 1051, 1059; test_bootstrap_intervals.py; test_derived_scale_and_bootstrap.py; e2e/test_public_api_parity.py; tests/studies/known_mechanism_properties.py (Python module hashes are not gated; result-neutral, no regeneration). |
| 14 | `WaldTest` gains `transform`; repr prints `statistic=`. |
| 15 | Wording fixes (bivariate = two regressions; "equal fold weight mass", "can differ"; spread_missing covers non-finite values; "The interval is at level"; ensemble risk labelled "(same folds as the weights)"; learners order from `treatment_risk_increases`). |
| 16 | `rounds_capped` joins `RESTATED_WARNINGS`; keys printed through a key-to-row map. |
| 17 | Labels go into note texts; one note per code, "At Z = z: ..." parts joined. |
| 18 | New frames use `emit_frame`; `RepeatSpread.__str__` is its summary text, so the longitudinal.md print shows the table; methods-learners.md:91 listed under describe(); `SimultaneousBands.to_frame()`; CVTargeting frame gains `fold_min`/`fold_max`. |
| 19 | `NuisanceEstimates`, `RepeatFit`, `LogisticPlugin`: unchanged data holders (reached for programs, not printed). ReducedFit prints, per regression, the best candidate of the first diagnostics entry and the count of entries. Refusal reasons are paraphrased through `plain_support_reason`. |

## 12. Where the implementation departs from this note

- **`rounds_capped` names no rows.** `AdaptiveIPTWFit` stores the rounds and the stop reason,
  not each key's last score, so the warning names the round limit and the rounds run.
- **The CV report prints two tables.** The fold SD and fold range would push one table past
  78 characters, so they print in a second table, "Estimates of the single folds, first
  split".
- **DR-TMLE regression names are shorter** (for example "outcome error on treatment
  probability"), for the same width reason. The header names the guard as "wrong outcome
  model, wrong treatment model".
- **Missing numbers are stored as `None`.** A table cell holding `nan` never equals another
  cell, so the contract's short-equals-full check failed. `_summary/_cells.number_cell` (a new
  T1 file) stores `None` and prints the missing mark.
- **The ensemble's optimism is a note** (`ensemble_risk`) rather than a parenthesis in the
  header, which wrapped to four lines.
- **The withheld `RepeatSpread` column reads "plug-in SE"**, without "(diagnostic)", to fit
  the width. The note already says it is a diagnostic.
- **Fixtures:** 23 in `tests/unit/summary_fixtures/point_methods.py`, number readers in
  `_point_readers.py`, witnesses and mutation controls in
  `tests/unit/test_point_method_summaries.py`.

## 13. Implementation review (Opus medium, 2026-10-24), and what changed

| finding | change |
| --- | --- |
| DR-TMLE regression names wrong (gr1 and the missing-outcome five) | Names rewritten from `reduced.py` (`reduced_designs`, `_roles`); a bivariate gr1 name; fixtures for the bivariate and randomized missing-outcome fits; the reader keeps its own map |
| Guard header contradicted the note; Q sentence overstated | Header "Extra equations for: a wrong outcome model or a wrong treatment model"; Q sentence now says valid for known probabilities, conservative for a correct parametric model, not established for a flexible learner |
| "neg log likelihood" on every classification super learner | `neg_log_likelihood` in `LOSS_WORDS`; the fixture is a fitted classification super learner |
| One-level `TMLEResultSet` repr over 100 characters | Falls back to `TMLEResultSet(levels=1, method=...)`; one-level fixture added |
| Readers never checked header facts | `check_header` compares each count with the object and checks it prints; a control shows a wrong count fails |
| "Replicates" meant two counts | Both bootstrap summaries print "Replicates asked for" and "Failed"; the failed note says "can be too narrow" |
| Arm labels made up from indices | `CTMLEDerivativeFit.arm_labels` (new field) and IPTW keys labelled by axis |
| Best candidate's scope unstated | Table title when a regression has more than one fit |
| `left_out`, band and p-value wording | "cross-validated criterion"; band sentence only when a band exists; a transformed estimate without a default test says so |
| Jargon ("score", raw keys) | "converged"; derivative table "Each arm's extra equation, before and after the adjustment (0 = solved)"; constant-design line uses arm labels |
