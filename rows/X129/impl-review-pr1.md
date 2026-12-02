# X129 PR 1 implementation review (esbraun/cleverly-tmle#933)

Branch `claude/project-thread-fkq1le`, reviewed against `origin/main...HEAD` (4 commits, 50 files),
the binding plan (`guide/x129-plan.md`, "PR 1"), and the owner's rule (`guide/decisions.md`,
2026-11-30). Targeted suites run locally and pass: `test_learner_reading`, `test_support_rows`,
`test_support_key`, `test_tuned_support_keys`, `test_structural_support`,
`test_point_density_learner_support` (830 passed), plus `test_duck_typed_learners`,
`test_continuous_survival_settings_table` and `test_learned_rule_refusals` (107 passed).

Checked and found correct (no finding):

- `_weakest` combines the readings correctly. `known`, `parametric` and `donsker` join as
  `donsker`, any `adaptive` wins, and an empty combination is `adaptive`. A Pipeline or Super
  Learner never reads `parametric`, so the stacked-score sites (`learner_family`, the jackknife at
  `cluster_jackknife.py:330`, the AdaptiveIPTW keys at `_support.py:1125-1130`) cannot widen.
  `nuisance_family` (the frozen `t` tier) still uses `_fixed_basis_transforms` and
  `learner_family`, so `SplineTransformer` and `LassoCV` do not move it.
- The penalized and selecting `linear_model` classes, `L1Logistic`, `SplineTransformer` with a
  fixed `n_knots` (knots read from X only), and a Super Learner with an explicit library and a
  fixed candidate count are Donsker under the docstring's conditions (bounded covariates and
  coefficients, fixed p). The default library (`library=None`) and a SuperLearner subclass read
  `adaptive`, which is conservative.
- Density keys. In sample, the 17 exact-density rows keep `known` and G40.tau*/G61.density declare
  `donsker`, so a known density and a learned one never share a row. The
  `test_support_rows` swaps (`G10.continuous` known to donsker, and so on) witness this. Out of
  fold, `known`/`learned` plus `density_bins` (`rule` or the count) keep the 320-bin known rows
  and the 40-bin learned row apart. `classify_key` raises on a double match. No remaining row
  declares `density_learner_family="parametric"`.
- C5a. `T43` (`_support_rows.py:1168-1169`), the optimal-compositions in-sample row (`:1618`), and
  the study modules (`_learned_rule_in_sample_law.py`, `learned_rule_in_sample.py`,
  `learned_rule_optimal_compositions.py`) all declare `donsker`. The three negative witnesses now
  use a depth-4 tree, and the polynomial pipeline is pinned on T43
  (`test_learned_rule_refusals.py`, `test_the_in_sample_fit_with_the_polynomial_pipeline_reads_t43`).
- Only `G29.*` set `stacked_score_learners` (checked at runtime: `G29.g1`, `G29.g2_g5`, `G29.g3`,
  `G29.g4`).
- No code still uses `density_learner_signature`, `USER_LEARNER_REASON`, `default_nuisances`,
  `_defaults`, `LEARNED_DENSITY_BOOSTER` or `SupportRow.learners`. The only mentions left are
  historical rows in `tests/canonical/provenance-revisions.md`, which is correct.
- Numbers. The 3.91 is `xfit_boost_notrim` in
  `reviews/notebook-review/probes/iv-n3/summary_ic.log` (+1.0 uncapped, 60 seeds, default
  `HistGradientBoostingClassifier` on 40 bins, booster outcome). The probe table in
  `point-treatment-tmle.md` explains that the untrimmed row is the shipped behavior. The
  0.0158 to 0.0173 bias (margin 0.0040) is the generated property row `treated_c1__both_wrong` in
  `method-evidence/continuous-time-survival.md`. The new G42 sentence about a fixed-size booster at
  n = 512,000 matches `structural-dynamic-effects.md:245`.
- `estimator_type` works on the supported scikit-learn versions (`>=1.8`). `is_classifier` raises
  `AttributeError` on a learner without tags, and the fallback catches it.

## Findings

### 1. should-fix: in-sample continuous-time survival with an arbitrary hazard library now reads `supported`

`src/cleverly/survival/result.py:474-476` (removed gate) and `:494-503` (in-sample cell).

Removing `default_nuisances` makes `continuous_survival_support` read no learner at all. Before
this PR, `ContinuousSurvivalTMLE(cross_fit=False, hazard_library=[<any user hazard class>])`
read experimental through the defaults gate. It now reads `supported` on the variance study's
in-sample cell (n = IN_SAMPLE_N, two causes). That includes a forest-type or other unmarked hazard
learner fitted on every row. `engine.py:601` refuses only a user `treatment_learner` in sample.
The hazard and censoring libraries are not refused. The longitudinal path is safe because C13
(`longitudinal.py:129-133`) refuses non-shipped classes in sample. The point path has no such
refusal.

This is B2 territory (PR 2), but PR 1 makes it worse: in the window between PR 1 and PR 2, an
in-sample adaptive hazard reads supported where it used to read experimental. The plan's PR 2
test ("continuous-time survival reads experimental in sample with an unmarked hazard class")
would fail on this branch.

Fix: pass `donsker((*hazard_library, *censoring_library))` (the tuple reading already exists, and
`CoxHazard`/`StratifiedNelsonAalen` already carry the marker) into `continuous_survival_support`.
Add an in-sample reason when it is false, with a witness (an unmarked hazard subclass in sample
reads experimental, and the default library stays supported). Alternatively, block the release on
PR 2 and say so in the PR body.

### 2. should-fix: four docs now state the removed pins as current behavior

PR 1 makes these pages false. Each needs a fix in PR 1, or a waiver that names the follow-up:

- `docs/technical-reference/structural-dynamic-effects.md:229-246`. The G42 table has a
  "learners: `GLM`" column. The page says "Each row also requires that the fit sets no
  `regression_learner`", that "a learner other than `GLM`, any `regression_learner`" reads
  experimental, and that "A row names a learner class and not its settings". After this PR a
  booster `regression_learner` lands on `G42.two_nodes`, which
  `test_a_booster_regression_learner_keeps_the_row` asserts.
- `docs/architecture-invariants.md:753-755`. The page says "The support rows `G56` cover the
  trimmed point only, with `LinearRegression` outcome and pseudo-outcome regressions". The pin is
  gone.
- `docs/technical-reference/method-evidence/option-ratio-trim.md:178-180`. The page says "The
  `G56` rows pin `LinearRegression` ... so another learner reads experimental". This is false now.
- `docs/technical-reference/method-evidence/point-shift-learned-density.md:147-148`. The page
  says "The row pins the density learner, its settings and the bin count". It now covers any
  learned density on 40 bins.

`tests.docs_impact` evidently did not route these pages from the changed files, and the PR body
neither lists nor waives them. Fix: correct the four passages, using the wording of the new row
limits. Also consider mapping `_support_rows.py` to these pages in `tests/docs_map.py`.

### 3. should-fix: the continuous-time longitudinal `both_wrong` limit the plan requires is missing

`src/cleverly/survival/longitudinal_result.py:117-131` (`LONGITUDINAL_LIMITS`).

Plan 1.4 says removing `USER_LEARNER_REASON` relabels the longitudinal study's `both_wrong`
control, and that "Its limits gain the same double-robustness condition and its measured bias".
`CONTINUOUS_LIMITS` gained that sentence (`result.py:90-94`). `LONGITUDINAL_LIMITS` did not. A
cross-fitted fit with a deliberately wrong user library now reads supported, and its limits say
nothing about the double-robustness condition. The PR body claims parity with the point path.

Fix: add the condition and the measured `both_wrong` reading from
`method-evidence/continuous-time-longitudinal.md:185` ("standardized bias up to 0.84 SD, coverage
down to 0.849", reported cells) to `LONGITUDINAL_LIMITS`. Add a test that the limit is present.

### 4. should-fix: a duck-typed learner still breaks on the library's own `screen_treatment` wrapper

`src/cleverly/learners/screeners.py:621` (`learner_for_rows` wraps the user's learner in
`sklearn.pipeline.Pipeline([("screen", ScreenMask(mask)), ("model", learner.learner)])`),
reached from `estimators/_nuisance.py:1641`.

Probe: `TMLE(outcome_learner=DuckClassifier(), treatment_learner=DuckClassifier(),
screen_treatment=True)` on the `test_duck_typed_learners` frame raises `AttributeError: 'DuckClassifier'
object has no attribute '__sklearn_tags__'`. scikit-learn's `Pipeline.predict_proba` calls
`check_is_fitted` and then `get_tags` on the final step. The owner's rule 3 says any
scikit-learn-compatible learner must be accepted, and `methods-learners.md` now says the same
("whether or not it comes from scikit-learn or derives from its `BaseEstimator`"). This
library-maintained wrapper breaks that rule.

Related: `estimator_type(make_pipeline(StandardScaler(), DuckClassifier()))` returns `None`, not
`"classifier"`, because `Pipeline.__sklearn_tags__` swallows the error, so the fallback never
runs. Also, a user's own sklearn `Pipeline` around a duck learner cannot predict at all. That is
scikit-learn's limit, but the docs should say so.

Fix: have `learner_for_rows` apply the mask with a small library wrapper (a column-select
`fit`/`predict_proba` shim with `get_params`/`set_params`) instead of `sklearn.Pipeline`. Add a
duck-learner case with `screen_treatment=True` to `test_duck_typed_learners.py`. In
`methods-learners.md`, note that scikit-learn's own meta-estimators (`Pipeline`, search wrappers)
need a `BaseEstimator`-derived learner.

### 5. should-fix: the EP-sieve justification is wrong, because a scheduled sieve also grows with n

`src/cleverly/_support.py:1143-1146` and `:1169-1172`, `docs/technical-reference/point-treatment-tmle.md:2141-2143`.

The code comment says that least squares on "a sieve of fixed or scheduled size is a
fixed-dimension class". The docstring and the docs say a CV-chosen size reads adaptive "because
that size grows with the sample". But a schedule n ↦ k(n) (`conditional-effects.md:257`) also
grows with n, so it is not a fixed-dimension class, and growth cannot be what separates the two.
The real difference is that a schedule is declared before the data, while a CV size is chosen
from the outcome. A growing linear sieve is VC with dimension k_n and is not a fixed Donsker
class. The empirical-process term is o_P(n^{-1/2}) only under a growth condition (roughly
δ_n·sqrt(k_n log n) → 0). The reading (`donsker` for fixed or scheduled) is the plan's and can
stay, but the stated theory is false.

Fix: reword. A fixed size is a fixed-dimension class. A size scheduled before the fit is a
non-random sieve that meets C5a under the stated growth condition. A size chosen by
cross-validation is selected from the outcome and reads adaptive. Apply this in the docstring, the
comment and `point-treatment-tmle.md`.

### 6. should-fix: the registry-wide stacked-score pin and two plan witnesses are missing

`tests/unit/test_structural_support.py:111-114`, `tests/unit/test_learner_reading.py`.

- Plan 1.3 and 1.5 ask for "a pinned test asserts that no other row [than G29] sets it".
  `test_no_study_row_names_a_learner` checks only the `G42.*` rows. A future row that sets
  `stacked_score_learners` (or a G56 or learned-density row that gets a pin back) passes. Fix:
  assert `{r.id for r in registered_rows() if r.stacked_score_learners}` contains only
  `G29.`-prefixed ids.
- Plan 1.5 asks for a Super Learner nested in a Super Learner, which needs the recursion. No such
  case exists. Fix: add `SuperLearner(library=[SuperLearner(library=[GLM()]), LassoCV()])` reading
  `donsker`, and the same with a nested forest reading `adaptive`.
- Plan 1.2 gives the in-sample density witness on the G40 law: "`SplineHazard` and a
  `LogisticRegressionCV` hazard both land on G40". The unit test checks
  `density_learner_family(LogisticRegressionCV()) == "donsker"`, but no case shows that a
  non-marker Donsker density lands on a real `donsker` row. Fix: add a case to the
  `test_support_rows` density swaps.
- Frozen-tier control: nothing asserts that `nuisance_family(make_pipeline(SplineTransformer(),
  LinearRegression()))` and `nuisance_family(LassoCV())` stay `adaptive`. Dropping
  `_donsker_basis` into `_fixed_basis_transforms` would move the `t` tier silently. Fix: add the
  two assertions.

### 7. nit: `StratifiedNelsonAalen`'s `donsker` marker holds only for finitely many strata

`src/cleverly/survival/cox.py:542-545`.

The marker is unconditional. The class does not refuse a continuous `by` column, and with one the
cells number O(n), which is a saturated fit and not a Donsker class. The comment also repeats the
Cox sentence on both classes. Fix: state in the class docstring that the marker assumes discrete
`by` columns with a fixed number of cells. Optionally refuse or warn when the cell count grows
with n. Give each class its own comment.

### 8. nit: the `estimator_type` fallback runs only on an exception

`src/cleverly/learners/_fitting.py:69-79`.

A `BaseEstimator` subclass without `ClassifierMixin` that has `predict_proba` reads `None`, while
a non-`BaseEstimator` duck with `predict_proba` reads `"classifier"`. The `BaseEstimator`-only
pattern is common (the study classes use it). It means the DRTMLE reduced-regression check
(`drtmle.py:1872`) and the IPTW R19 check do not see such a classifier. This is unchanged from
before the PR, but inconsistent. A class that sets `predict_proba = None` also reads
`"classifier"`. Fix: apply the `_estimator_type`/`predict_proba` fallback when the tags give
neither type as well, and use `callable(getattr(learner, "predict_proba", None))`.

### 9. nit: the classifier-check witnesses do not reach two of the changed sites

`tests/unit/test_duck_typed_learners.py`.

`test_adaptive_iptw_fits_with_duck_learners` fits without `interventions=`, so
`_check_regime_learner` (`iptw.py:1121-1130`, the only `_is_classifier` caller there) never runs.
The old code also returned `False` on a duck learner rather than raising. Nothing exercises the
`refute._classification_only_learner` change. Fix: add an R19 case (a duck classifier as
`outcome_learner` with a stochastic regime refuses) and a refute case. These are the nonzero
witnesses for those two edits.

### 10. nit: the Donsker docstring says "convex hull" for every meta-learner

`src/cleverly/_support.py:767-774`, `docs/technical-reference/nuisance-learners.md` (the new
table paragraph).

`nnls` weights are not constrained to sum to one. `nnloglik` combines on the logit scale. Each is
still Donsker by a Lipschitz-image argument, given bounded weights and clipped logits
(van der Vaart and Wellner 2.10.6), but it is not a convex hull. Also, the docs table says a
Super Learner or tuple whose members "all read `parametric` or `donsker`", while the code also
admits `known` members. Fix: cite the Lipschitz-preservation result with the clip condition, and
add `known` to the docs table.

### 11. nit: plan deviations the PR body should state

- Plan 1.1 says that study learner classes with no marker declare `donsker` or `known`, and that
  the body lists each class with its value. The PR marks no study class (only `CoxHazard` and
  `StratifiedNelsonAalen`). That is conservative, since nothing moves, but the body should say it
  was deferred and why.
- Plan 1.2 asks for a result-neutral declaration in `tests/canonical/provenance-revisions.md` for
  the C5a value rename. The body argues that none is needed because the Python hashes are not
  gated. That is consistent with CLAUDE.md, but the precedent at `provenance-revisions.md:328`
  declared the analogous `density_learner_signature` key change. Either add the row or state the
  deviation from the plan.
- The learned-density row's limits (`_support_rows.py:629-634`) cite the 3.91 without naming the
  shift (+1.0 uncapped) or that it is the untrimmed fit. Add both so that the number is
  reproducible from the log.

## Verdict

PR 1 meets the owner's rule in substance. The four-valued reader is theoretically sound for the
classes it lists, `_weakest` combines correctly, and the frozen and stacked-score sites cannot
widen. Known and learned densities stay on separate rows in and out of fold. C5a's values are
consistent across rows, study modules and tests. The removed certificates (G42, G56,
learned-density signature, survival defaults) are gone with no stale code references. Nothing is
blocking. Before merge, I would want three things:

- Finding 1: close the in-sample survival hole the defaults gate used to cover, or sequence PR 2
  before any release.
- Finding 2: correct the four docs pages that now state the removed pins as current behavior.
- Findings 3 to 6:
  - add the longitudinal double-robustness limit the plan requires;
  - make `screen_treatment` work with a duck-typed learner, so that rule 3 holds on the library's
    own wrapper;
  - fix the EP-sieve justification;
  - add the registry-wide stacked-score pin and the nested Super Learner, G40-landing and
    frozen-tier witnesses.

The nits can ride along or go to PR 3.
