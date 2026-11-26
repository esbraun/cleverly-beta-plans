# Review: impl-e follow-up (in-sample calibration note, plug-in study support rows)

Worktree `/home/user/wt-support`, branch `claude/project-thread-t386m6-support`, diff
`cf3ab0fe..HEAD` (commits `6121824e`, `9c7d465d` merge, `321928b6`).

## What I ran

- `pytest tests/unit/test_support_rows.py tests/unit/test_support_dispositions.py
  tests/unit/test_calibration_slope_rule.py tests/unit/test_plotting_diagnostics.py
  tests/unit/test_omitted_variable_plugin_refusals.py`: 807 passed.
- `pytest tests/unit/test_documentation_runtime.py -k msm-projections -m slow`: 1 passed.
- `pytest tests/unit/test_documentation_prose.py tests/unit/test_study_provenance.py`:
  **1 failed** (`test_every_finding_carries_a_judgment`), 206 passed.
- Probe scripts, all in-sample with `LogisticRegression(C=np.inf, solver="newton-cholesky",
  tol=1e-12)` unless noted. The table gives the flag and the slope the report reads:

| configuration | report | `slope_one_in_sample` | in-sample slope |
| --- | --- | --- | --- |
| TMLE, estimated g | propensity, outcome | True | 1.0000000000 |
| TMLE, `class_weight="balanced"` | propensity | **True** | 1.000378 |
| TMLE, `LogisticRegression(C=np.inf)` (lbfgs, default `max_iter`, `tol`) | propensity | True | 0.999830 |
| TMLE, `treatment_probabilities=g` (declared known mechanism), LR treatment learner | propensity | **True** | **1.094982** |
| TMLE, sample weights | propensity, outcome | True | 1.0000000000 |
| TMLE, missing Y (`delta=`) with `missingness_learner` | propensity, missingness, outcome | True | 1.0000000000 |
| TMLE, `cleverly.learners.glm.GLM(family="binomial")` for both models | propensity, outcome | **False** | 1.0000000000 |
| TMLE, three arms, unpenalized LR | `propensity[*]` | False | 0.9935, 1.0494, 1.0003 |
| CTMLE `strategy="derivative"`, LR treatment learner | propensity | **True** | **1.014424** |
| CTMLE `strategy="lasso"` | propensity | True (role `collaborative_working_model`) | 1.0 on this draw |

- Support labels after the change: an in-sample continuous-outcome TMLE with a declared known
  mechanism prints `experimental` for every estimand. The same fit with an estimated g prints
  `supported` (T01.continuous keeps its other evidence). An in-sample three-arm
  continuous-outcome fit prints `experimental`.

## Blocker

### B1. The fast tier fails: the rewritten method-evidence paragraph is seven sentences and unjudged

`docs/examples/msm-projections.ipynb:1186-1204` (cell `method-evidence`, first paragraph).
`tests/unit/test_documentation_prose.py::test_every_finding_carries_a_judgment` fails with
`Finding(file='docs/examples/msm-projections.ipynb', rule='paragraph-length', line=248,
text='7 sentences: Two simulation studies check the methods on this page, ...')`. The commit did
not run `python -m tests.prose` and did not refresh `tests/prose-report.md`. CLAUDE.md also caps
reader paragraphs at six sentences.

Fix: split the paragraph. A natural break is before "The lesson on treatment plans repeated over
time prints `supported` ...". Then run `python -m tests.prose`, judge any remaining finding, and run
`python -m tests.prose --update`. This also fixes Minor m4 if the split is done there.

## Major

### M1. A declared known treatment mechanism is called "an unpenalized logistic regression ... slope 1 by construction"

`src/cleverly/validation/nuisance.py:1181-1194` (`_slope_one_reports`). The flag reads only the
estimator's configured `treatment_learner`. It never checks whether that learner produced the
propensity the report reads. With `treatment_probabilities=` the propensity is a
`KnownPropensity` (`fits_treatment` is still True), so the `propensity` report reads the
declaration. The flag is still True. On the probe the slope is 1.095, and the summary note says:
"The treatment model and outcome model are an unpenalized logistic regression with an intercept,
whose in-sample slope is 1 by construction." That is the false statement this change was meant to
remove, now on a declared law. The same applies to a `TiltedPropensity`
(`mechanism_law="target"` with weights). There the learner is fitted with weights
`w / g_0(A | W)` and then combined with `g_0`, so its score equations are not those of the
reported mechanism.

The same flaw puts a True flag on C-TMLE. `CTMLE(strategy="derivative")` reports an in-sample
propensity slope of 1.0144 with the flag True. With `strategy="lasso"` the reported mechanism is a
penalized working model whose slope is 1 only when the selected penalty happens to be 0, and the
flag is True regardless.

Fix: gate the treatment entry on the mechanism actually being the ordinary in-sample fit of
`treatment_learner`, that is `nuisance.treatment_mechanism == "estimated"`, not
`TiltedPropensity`, and not a collaborative or C-TMLE fit. A sturdier fix is to read the fitted
model instead of the configured one. `cross_fit_predictions(models=...)` already keeps the
in-sample fitted learner. Add a witness: a known-mechanism fit with an unpenalized
`LogisticRegression` passed as `treatment_learner` must have `slope_one_in_sample` False and no
"by construction" sentence.

### M2. `class_weight` is not checked; the score equations are then class-weighted

`src/cleverly/validation/nuisance.py:1166-1178` (`_unpenalized_logistic`). With
`class_weight="balanced"` or a dict, the fitted model solves `sum c_y w (y - p)(1, x) = 0`, not
`sum w (y - p)(1, x) = 0`. The recalibration slope on the rows is then not 1 (probe: 1.000378,
and it grows with class imbalance). The flag is True. The docstring condition "same rows and
weights" is violated.

Fix: require `learner.class_weight is None` (or a dict whose weights are all equal). Add the case
as a control in `test_w10b`.

### M3. The multinomial control in `test_w10b` does not test the one-vs-rest exclusion

`tests/unit/test_calibration_slope_rule.py:716-741`. The three-arm control uses
`LogisticRegression(max_iter=1000)`, which is penalized (`C=1`). `_unpenalized_logistic` already
returns False for it, so the control passes even if `_TWO_CLASS_LEARNERS` is removed or replaced
by `name.startswith("propensity")`. The docstring says the control shows "one-vs-rest slopes that
are not 1", but the deviation it asserts (`> 1e-3`) could come from the penalty alone. The
mutation that the `_TWO_CLASS_LEARNERS` comment guards against is unwitnessed.

Fix: use an unpenalized multinomial,
`LogisticRegression(C=np.inf, solver="newton-cholesky", max_iter=1000, tol=1e-12)`. On
`make_multi_arm(n=600, seed=0)` the arm slopes are 0.9935, 1.0494 and 1.0003, so
`max |slope - 1| > 1e-3` still holds, and the control then fails if the multi-class guard is
removed. Also assert that the plain two-class witness's outcome model (`_logistic()`) is named, so
both dictionary entries are exercised. The witness already does this.

## Minor

### m1. "By construction" also depends on convergence

`src/cleverly/validation/nuisance.py:1166-1178`, `src/cleverly/_summary/vocabulary.py:1628-1631`.
The slope is 1 only at the solved score equations. `LogisticRegression(C=np.inf)` with the
default lbfgs `tol=1e-4` and `max_iter=100` gives 0.99983 on the probe and is flagged. That is
close to 1, but the docs say "exactly 1" (`docs/user-guide/assessment.md:340-343`,
`docs/technical-reference/validation-methods.md:605`).

Fix: either flag only a converged fit (`n_iter_ < max_iter` on the in-sample model, which needs
the fitted model, see M1), or soften the user-guide wording to "is 1, up to the solver's
tolerance".

### m2. The package's own unpenalized logistic `GLM` is never flagged

`src/cleverly/validation/nuisance.py:1175`. `type(learner) is not LogisticRegression` excludes
`cleverly.learners.glm.GLM(family="binomial")`. That learner is documented as an unpenalized
maximum-likelihood fit with an intercept, and its in-sample slope is 1.0000000000. The note then
omits the sentence for the one learner the package ships as "the declared parametric model". This
is conservative (no false claim), but `docs/user-guide/assessment.md:341-343` says "the summary
note names such models".

Fix: accept a two-label `GLM` whose family resolves to binomial and whose `interactions` setting
leaves the logit linear in its design (it always has an intercept). Otherwise, say in the user
guide and in the field docstring that only scikit-learn `LogisticRegression` is recognised.

### m3. A stale rationale remains in the `NuisanceDiagnostics.evaluation` docstring

`src/cleverly/validation/nuisance.py:527-529` still reads: "The calibration-slope rule tests
out-of-fold predictions only, because an unpenalized logistic model with an intercept has an
in-sample slope of exactly 1." That is the old over-general reason the change replaced everywhere
else.

Fix: "... only, because a slope read on the rows a model was fitted to says nothing about new
rows (for an unpenalized logistic regression with an intercept it is exactly 1)."

### m4. The notebook overstates what no study checks, and the next paragraph contradicts it

`docs/examples/msm-projections.ipynb:1192-1193` says: "No study checks the intervals of a
three-schedule fit with a continuous outcome". Row `T26.three_arm_continuous`
(`stacked-mar-arm-indexed-cvtmle`) does check the Wald interval of a cross-fitted three-arm fit
with a bounded continuous outcome and missing outcomes. It does not match this page's fit, which
is in sample with no missing outcomes, so the label is right but the sentence is false as
written. The next paragraph then opens "Two parts of the page have no study." That now reads as a
contradiction, because the previous paragraph has just listed several more unstudied fits.

Fix: "No study checks the intervals of a fit like this one (three schedules, a continuous
outcome, fitted without cross-fitting), ...". Change "Two parts of the page have no study" to
"Two more parts of the page have no study", or fold those two items into the list. This can
share the paragraph split from B1.

### m5. Line length and wording in `docs/user-guide/assessment.md`

`docs/user-guide/assessment.md:340-343`. The reflowed line 343 is about 120 characters, against
the page's roughly 100-character wrap. The sentence "the summary note names such models, and
their reports have `slope_one_in_sample` set to `True`" inherits the M1, M2 and m2 inaccuracies
until those are fixed. Fix: rewrap the paragraph, and once M1 is fixed, keep the claim to
"unpenalized scikit-learn logistic regressions with an intercept that the fit estimated".

## Nit

### n1. Number agreement in the new note sentence

`src/cleverly/_summary/vocabulary.py:1628-1631`. With two models the note reads "The treatment
model and outcome model are an unpenalized logistic regression with an intercept, whose in-sample
slope is 1". Fix: pluralise the complement as well ("are unpenalized logistic regressions with an
intercept, whose in-sample slopes are 1"), or phrase it as "Each of the treatment model and the
outcome model is ...".

### n2. The plot note duplicates the condition and does not say which panel

`src/cleverly/plotting/_diagnostics.py:322-326`. If any model is flagged, the note states the
general fact without saying which panels it applies to. Since the flag is per model, naming them
(as the summary note does) would be consistent. This is optional.

## Part 2: support labels (no findings)

- **The OVB-limit path does not need the removed rows.**
  `src/cleverly/sensitivity/omitted_variable.py:1663-1684`: `_limit_reading` returns `None`
  before calling `resolve` for the shipped (featureless) bound, and `resolve(OVB_LIMIT_INSTRUMENT,
  ...)` reads the `ovb_limit` rows built from `ovb-limit-coverage`
  (`src/cleverly/validation/_interpretation.py:1420-1496`), not from
  `omitted-variable-bound-plugin-se`. The plug-in limits are admitted by their own refusal rules
  (`tests/unit/test_omitted_variable_plugin_refusals.py`, passing). Nothing else in `src/`, `tests/`
  or `docs/` names `T36`, `_plugin_limit_rows` or `_plugin_evidence`.
- **No other row honestly covers these fits.** Support keys match exactly on every axis except
  family and soft qualifiers (`SupportKey.differing_axes`). The only other non-binomial `arms3`
  TMLE row is `T26.three_arm_continuous` (stacked, missing outcome, bounded), which does not cover
  an in-sample, fully observed, unbounded three-arm fit. The known-mechanism TMLE rows (`T31`,
  `T31.incremental`, `T32`, `T55`) are binomial-outcome. `experimental` is the correct label, per
  the owner's instruction.
- **The exempt reason is accurate.** `summary.csv` of the study has only
  `plugin_<parameter>_{lower,upper}` estimands, and its property cells are only bound
  `interval_calibration` cells. "Its validation-methods page states the limits it calibrates" is
  true: `validation-methods.md:1635` links the study page, whose Limitations table states them.
- **The red-cell owners and the roadmap.** `X26-plugin-conservative` and `X26-refusal-limited`
  remain in `tests/studies/evidence/red_cells.py`, `docs/roadmap.md:565-617` and
  `method-evidence/red-cells.md`. They are the study's red-cell register, independent of support
  dispositions, and still accurate. The support-disposition tests pass without `_X26`.
- **No doc claims these fits are supported.** The method-evidence page's "row" in its Limitations
  table means the validation-grid row, not a support row. The only doc that claimed support was
  the MSM notebook, which is now fixed (modulo m4).

## Part 3: docs edits

- `docs/technical-reference/validation-methods.md:605`: accurate, and it cites the new test (but
  see M3 on what the test actually witnesses).
- `docs/user-guide/assessment.md:340-343`: see m1, m2 and m5.
- Notebook callback `tests/unit/tutorial_semantics/msm_projections.py:446-450`: the assertion
  matches the prose, and the slow refit passes.
