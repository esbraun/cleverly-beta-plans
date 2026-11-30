# X129 plan: Path B with B2

Rev 9.1 adopts plan review 5 (`plan-review-5.md`). Rev 9 adds PR 4: validation verdicts stop pinning their studies' learners, and keep the in-sample Donsker gate (Eric, 2026-11-30). Rev 8 sets PR 3 against cleverly-tmle main `6fa71f100`, after PR 2 merged as #941: the guard lives in `fit_learner`, so every route that passes groups is covered (3.1), and the supported reason avoids the summary's internal terms and leaves a point-only estimate alone (3.2). Rev 7 adds Eric's 2026-11-30 decisions to PR 2: the few-cluster default-library exception goes (2.5), and the AdaptiveIPTW mechanism key reads known or estimated (2.6). PR 1 merged as cleverly-tmle #933 and its review follow-up as #938. Rev 6 applies Eric's rule on nuisance estimators (below). Rev 5 adopted plan review 1 (`plan-review.md`: 2 blockers, 5 majors, 2 minors) and plan
review 2 (`plan-review-2.md`: 1 blocker, 5 majors, 4 minors; verdict amend then implement) and plan review 3 (`plan-review-3.md`: 6 majors, 3
minors; verdict amend then implement), and plan review 4 (`plan-review-4.md`: 1 major, 4
minors; verdict amend then implement). Eric decided on
2026-11-29 (`guide/decisions.md`) that no support row or study certifies a nuisance learner. The
theory gates stay, and the Donsker gate covers every in-sample fit. The few-cluster regime gate
stays, and the library's own constructions stay validated. Assessment: `assessment.md` (rev 2).
The tools are row X130, outside this plan's scope. Everything here is checked against cleverly-tmle
main `69f2ff1e7`.

No study reruns. Each change re-keys rows or labels on evidence already committed. Three
cleverly-tmle PRs merge in order.

**Owner rule (Eric, 2026-11-30, card 2).** The library does not track nuisance estimators:
"only fundamental parts of estimators or estimators that dont accept arbitrary nuisances should be
tracked". So there is no measured-failures list and no gate on the library's default learner. The
two measured learner failures are stated as information. The first is a default-settings
`HistGradientBoostingClassifier` density, cross-fitted on 40 bins, whose SE was about 4 times the
empirical SD in the committed probe `reviews/notebook-review/probes/iv-n3/probe_ic.log`. It goes in
the learned-density row's `limits` and in `point-treatment-tmle.md`. The second is the SNMM
fixed-size booster from an earlier study draft. It goes in G42's `limits`. The default treatment
learner (`None`) reads `learned` like any other learned density.

## PR 1: one four-valued learner reading, no learner certificates

### 1.1 The reader

Add `nuisance_class(learner) -> "parametric" | "donsker" | "known" | "adaptive"` to
`_support.py`.

- `known`: the learner's class declares `cleverly_density = "known"` (the existing marker), or a
  new `cleverly_learner_family = "known"`. That means it returns the law's exact function.
- `parametric`: exactly today's `learner_family` set. That is the exact classes
  `LogisticRegression`, `LinearRegression` and `GLM`, plus the marker `"parametric"`. These are
  the fits with a regular M-estimator score that a stacked variance can use. `ParametricOutcome`
  and `ParametricMechanism` join only if the implementation confirms that their stacked score is
  the one `GLM`'s sites use. Otherwise they read `donsker`.
- `donsker`: a fit in a class that is Donsker but has no stacked score. It covers the
  scikit-learn `linear_model` estimators that select a penalty or fit penalized (`Ridge`,
  `RidgeCV`, `Lasso`, `LassoCV`, `ElasticNet`, `ElasticNetCV`, `LogisticRegressionCV`, `Huber`,
  `Poisson`, `Gamma`, `Tweedie`), the library's L1 path, and the marker `"donsker"` (HAL under a
  sectional-variation bound, a monotone fit). It also covers a `Pipeline` of fixed-basis transforms
  before a `parametric` or `donsker` step. `nuisance_class` has its own tuple of basis
  transforms, `_DONSKER_BASIS`: `_fixed_basis_transforms` plus `SplineTransformer`, whose knots
  are read from X only, so the class stays fixed-dimension. `_fixed_basis_transforms` is left
  unchanged, so the frozen `t`-tier reader does not move. A `SuperLearner` whose
  explicit library is all `parametric`, `donsker` or `known` reads `donsker`, with a fixed candidate count, recursing into
  nested learners rather than calling the reader once per candidate.
- `adaptive`: everything else, including the default library, forests, boosting, networks and any
  y-dependent transform (`SelectKBest`, a search wrapper).

The conditions go in the docstring. A linear or GLM-link class of fixed dimension p is
VC-subgraph. With bounded covariates and coefficients bounded with probability tending to 1, it
has a square-integrable envelope and is Donsker (van der Vaart and Wellner 1996, Sections 2.6 and
2.10). A finite convex hull of Donsker classes is Donsker. Penalty selection keeps the fit inside
the class but destroys the regular score, which is why selecting fits read `donsker`, not
`parametric`.

**Which site reads what.** Each site keeps today's behavior unless its theorem is Donsker.

| site | reads | change |
| --- | --- | --- |
| B2 (PR 2), in-sample learned rule C5a (`in_sample_learned_rule_learners`), in-sample density key | `donsker` or better | widens: `donsker` passes |
| G29 pins, cluster jackknife (`cluster_jackknife.py:323-331`), AdaptiveIPTW `mechanism_learner` and `reduced_learner` (`_support.py:939-944`), X2 replicate refit | `parametric` | none: `learner_family` keeps today's set and stays these sites' reader |
| `t` tier (`_adaptive_qualifiers`, `nuisance_family`) | today's `nuisance_family` | frozen: `nuisance_family` keeps its current rule, so X54 (l) builds on an unchanged reader |
| sequential baselines and SNMM `isinstance(GLM)` (`structural.py:1574`, `longitudinal/estimator.py:11438-11515`), OVB limits (`omitted_variable.py:53`), exposure ranking (`exposure_ranking.py:1321-1325`) | their own rules | none, stated in the PR |

`learner_family(x)` becomes `nuisance_class(x) == "parametric"` (mapped back to its two values),
so one set exists. `nuisance_family` keeps its current rule on top of it. The Donsker argument
needs a fixed number of candidates in a Super Learner. The influence-curve class needs g bounded
away from 0, which the fit's `g_bounds` give. Both go in the docstring.

**Study learner classes.** The studies fit their own classes: `QuasiBinomialGLM`, `CellMeans`,
`CellProbabilities`, `CellMeansBackoff`, `AdditiveLogistic`, `Logistic`, `InteractionLogistic`,
`HistoryLogistic`, `LastL`, `Oracle*`, `Known*`, `LawResponse`, `LawTreatment`, `SplineHazard`,
`SplinePseudo`, `FinalOutcome`, and Pipelines. A class with no marker today declares only `"donsker"` or
`"known"` (an oracle), never a new `"parametric"`. No frozen site reads those values, so the
`t`-tier qualifiers, the jackknife and AdaptiveIPTW do not move. C5a and the in-sample density
key do read `donsker`, so a study class newly marked `donsker` can move one of those fits onto a
row. The churn table (2.3) lists every such fit. A class that already declares `"parametric"` keeps it.
The PR body lists each class with its value. A class that is truly adaptive gets no marker.

### 1.2 Density route keys

- **In sample**, point (`_support.py:1346`) and longitudinal (`:1582`): `density_learner_family`
  reads `known` (the law's exact density), `donsker` (a learned density that is `parametric` or
  `donsker` by 1.1) or `adaptive`. The 17 `known` rows keep `known`, and the 4 `parametric` rows
  (G40, G61) declare `donsker`. Implementation finding: merging `known` into `donsker` makes
  `G10.continuous` and `G40.tau2` cover one key, and a fit cannot match two rows. Knowing the
  density and estimating it are different fits of the estimator, not a learner certificate, so
  the split stays. The theory claim is that a covered
  learned density is valid under the product-rate condition. Its SE is conservative only when it is
  a parametric MLE and Q is misspecified: then the influence function is D minus its projection on
  g's tangent space. A penalized or tuned density with a misspecified Q leaves
  P₀(Q − Q₀)(g − g₀)/g first order, so it rests on the rate condition like any other fit. The
  docstring states both. Witness: on the G40 law, `SplineHazard` and a `LogisticRegressionCV` hazard
  both land on G40, and a forest leaves it.
- **Out of fold** (`:1356`, `:1578`): remove `density_learner_signature`. `density_learner` reads
  `known` or `learned`. `density_bins` reads `rule` (`density_bins=None`) or the declared count.
  The seven cross-fitted `known` rows keep 320, the count their studies declared
  (`_support_rows.py:713-714, 4763-4765, 5241-5242, 5801-5803, 5864-5866`), so no row uses
  `rule` yet. The value exists so that a future default-rule study has a key. The learned-density row declares `learned` with 40
  bins, as its study declared. The default treatment learner (`None`) reads `learned`.

- **Learned rule in sample (C5a).** `in_sample_learned_rule_learners` (`_support.py:975-988`)
  emits coarse values for `outcome_learner_family`, `treatment_learner_family` and
  `rule_learner_family`. A learner whose `nuisance_class` is `parametric`, `donsker` or `known`
  reads `donsker`. Anything else reads `adaptive`. The `known` treatment value (a declared
  mechanism) stays where a row declares it. C5a is a Donsker condition, so its rows
  (`_support_rows.py:1182`, `:1632`) declare `donsker`. The docstring's Returns
  (`_support.py:970-973`) changes, and so does T43's limits sentence "another parametric learner
  reads supported" (`_support_rows.py:1190-1192`). The committed study code and tests that hold
  the old value change with it:
  - `law.FAMILIES` in `tests/studies/_learned_rule_in_sample_law.py:225-235`;
  - `learned_rule_in_sample.py:132-135, 193` and `learned_rule_optimal_compositions.py:209`;
  - `test_learned_rule_in_sample_harness.py:99-119`, `test_learned_rule_in_sample_design.py:241-248`,
    `test_learned_rule_in_sample.py:616, 655, 664` and `test_learned_rule_ep.py:1038`.

  The fixed or scheduled EP sieve, which `_support.py:983-985` sets to `"parametric"` itself,
  reads `donsker`. A CV-chosen sieve reads `adaptive`. `test_learned_rule_ep.py:1038` takes the
  value as a parameter.

  The shared outcome learner `Pipeline(PolynomialFeatures(2, interaction_only),
  LogisticRegression)` (`tests/unit/_learned_rule_support.py:64-71`) is fixed-dimension, so it
  reads `donsker`, and T43 now covers it. Three negative witnesses rely on it reading adaptive:
  `test_learned_rule_ep.py:1041-1045`, `test_learned_rule_contrast.py:481` and
  `test_learned_rule_refusals.py:262-271`. They switch to a truly adaptive outcome learner, a
  `DecisionTreeClassifier`, so they keep their adaptive witness instead of flipping their
  assertions. One new case pins the polynomial pipeline reading `donsker` and matching T43. The
  docs that state the old value change too: `method-evidence/learned-rule-in-sample.md`,
  `point-treatment-tmle.md`, `tests/canonical/learned_rule_in_sample/README.md:28` and
  `tests/canonical/learned_rule_optimal_compositions/README.md:70`.

  The edit renames a label and changes no fit, so it is declared result-neutral in
  `tests/canonical/provenance-revisions.md`. The committed `manifest.json` stays as recorded. An EP sieve whose size is chosen by cross-validation grows with n, so
  it stays `adaptive`. The remedy text at `learned.py:2973-2978` names the Donsker classes.

### 1.3 Class pins

- Remove `SupportRow.learners` from `G42.*` (the `GLM` pins and the `regression: None` pin),
  `G56.*` and `T-point-shift-learned-density`. Each row's `limits` names the learner it measured
  and the condition the user must meet. For `G56`, every iterated outcome regression must be
  consistent, because the trim removes double robustness (1.90 SD and 2.43 SD bias otherwise).
  For `G42`, the linear SNMM with the declared blip features, and nuisance rates. For the
  learned-density row, one regularized booster on 40 bins.
- Keep the field on `G29.*` only, renamed `stacked_score_learners`. A pinned test asserts that no
  other row sets it.

### 1.4 Continuous-time survival and continuous-time longitudinal survival

- `survival/result.py:475-479` marks a fit experimental whenever it replaces a default library
  ("the registered study measures the defaults only"). That is a learner certificate, and it is
  removed. The `MEASURED_DEFAULTS` settings check (`:480-485`) reads estimator settings, so it
  stays. Removing the gate lets user libraries read `supported`, including the study's
  `treated_c1__both_wrong` control (`tests/studies/continuous_survival.py:205-212`), whose
  measured bias of 0.0158 to 0.0173 exceeds the 0.0040 margin
  (`method-evidence/continuous-time-survival.md:69`). That control is a deliberate double
  misspecification, so it gets no learner-specific label. Instead, `CONTINUOUS_LIMITS` gains the
  double-robustness condition and this measured bias. The point estimate is consistent when the
  event hazards are consistent, or when the treatment model and the censoring hazard together
  are; the interval needs the product rate (`method-evidence/continuous-time-survival.md:69-71`).
  Two controls that pass, `treated_c1__mechanism_correct` and `treated_c1__outcome_correct`, also
  move from experimental to supported, which is correct. The churn table lists all three.
- The hazard members are `CoxHazard` and `StratifiedNelsonAalen` (`cox.py:223, 522`). Neither is
  a scikit-learn estimator, and a library is a plain tuple (`engine.py:617-620`).
  `default_library()` is three unstratified Cox models (`survival/cox.py:796-804`). Cox with a
  Breslow baseline is Donsker under bounded β and a bounded cumulative hazard. A stratified
  Nelson–Aalen estimator is monotone in time within finitely many strata. Selection among a finite
  set keeps the class Donsker. Both classes therefore declare `cleverly_learner_family =
  "donsker"`, and `nuisance_class` reads a tuple library by its members: `donsker` when all of
  them are. The in-sample supported cell (`:497-505`) stays supported. Survival labels come from
  `survival/result.py`, not from `adaptive_nuisance_shortfall`, so B2's survival shortfall is
  written there. It reads the hazard and `censoring_library` members.
- `survival/longitudinal_result.py:100-103, 298-299` (`USER_LEARNER_REASON`) is the same
  defaults-only certificate on continuous-time longitudinal survival. It is removed for all fits.
  In sample, C13 (`longitudinal.py:129-132, 634-642`) already admits only the shipped classes, so
  keeping the reason there would only penalize a library of shipped classes that differs from the
  default. C13 stays as a theory gate. Removing the reason relabels the longitudinal study's
  `both_wrong` control (`continuous_time_longitudinal_law.py:976-997`), which is a deliberate
  misspecification. Its limits gain the same double-robustness condition
  and its measured bias, and `test_continuous_longitudinal.py:297, 372` changes with it.
- Removing `default_nuisances` from `survival/result.py` touches
  `test_continuous_survival_variance.py:407`, `test_continuous_survival_settings_table.py:81,
  150-158`, and the `default_nuisances=True` fixtures of the causes and functionals tests.

### 1.5 Tests

- `test_support_rows.py`: every case still lands on its row. The density swaps become Donsker
  swaps: an adaptive density leaves an in-sample row, and a parametric one stays. Out of fold, a
  swap from known to learned. A pin: no row except `G29` sets learners.
- `test_tuned_support_keys.py`: the new key values.
- New `tests/unit/test_learner_reading.py`, joining `tests/tiers.py` and a docs-map area:
  - One case for each allow-list class and each marker value.
  - Nonzero witnesses: `RandomForestRegressor`, `HistGradientBoostingClassifier` and
    `MLPRegressor` read `adaptive`. A `Pipeline(SplineTransformer, LinearRegression)` reads
    `donsker`. A `Pipeline(SelectKBest, LinearRegression)` reads `adaptive`. A `SuperLearner` of
    two `GLM`s reads `donsker`. Adding a forest makes it `adaptive`. A `SuperLearner` nested inside
    a `SuperLearner` reads correctly, which needs the recursion.
  - Site controls: `LassoCV` and a `"donsker"` marker read `parametric` at none of the stacked
    sites (with `learner_family` defined on `nuisance_class`, mapping `donsker` to `parametric`
    then fails them). Each case checks G29 matching, the jackknife, AdaptiveIPTW's `reduced_learner` and the
    `t`-tier qualifier.
  - Mutation controls: dropping the Pipeline rule fails the spline case. Mapping `donsker` to
    `parametric` fails the site controls.

## PR 2: B2, the Donsker gate on every in-sample fit

### 2.1 The rule

On every dependence tier, an in-sample fit reads `experimental` when a nuisance learner it uses
reads `adaptive` by 1.1. This extends `adaptive_nuisance_shortfall` (today `t` tier only) with the
same mechanism: the row matches, and its reason names the row, the Donsker argument and the
remedy (cross-fit, declaring `q_bounds` for a continuous outcome). The in-sample learned rule's
existing `in_sample_learner_condition` (`learned.py:2938-2981`) already gives that reason, so B2
does not add a second copy there. B2 reads its own list, `_in_sample_learners`, which includes
every fitted learner, DRTMLE's explicitly set reduced regressions (`_support.py:877-881`) among
them. `_point_nuisance_learners` is unchanged, so the `t`-tier `_adaptive_qualifiers`
(`_support.py:1395`) and X54 (l) do not move. B2 cites no study as evidence, unlike the `t`-tier shortfall, which
cites F28. On the `t` tier the frozen `ADAPTIVE_IN_SAMPLE_REASON` (`_support.py:713-721`) takes
precedence, wording unchanged, and B2 adds nothing there. A `t`-tier in-sample `LassoCV` fit
therefore keeps that reason. This is a known conservative inconsistency of the frozen reader,
named in the docs and left to X54. B2 has its own soft qualifier,
`in_sample_adaptive`, so `adaptive_nuisance` keeps its `t`-tier meaning and its reader.

Families:

| family | today's in-sample label path | B2 |
| --- | --- | --- |
| point `TMLE`, `DRTMLE` | key and row | the shortfall, with DRTMLE's reduced regressions read |
| C-TMLE | selector strategies supply no inference (`ctmle.py:83-86`); the OAT per-arm interval requires exact `ParametricOutcome` and `ParametricMechanism` (`ctmle.py:712-718`) | no change: neither path can show an adaptive in-sample interval |
| `LTMLE`, `SDR`, `IPSI` | key and row | the shortfall |
| continuous-time survival | `survival/result.py` (an in-sample user treatment learner is already refused, `engine.py:601-608`) | the shortfall on the hazard and `censoring_library` learners (1.4) |
| continuous-time longitudinal survival | `survival/longitudinal_result.py`; in-sample refused by C13 | no change in sample |
| dose response | never supported in sample (`dose_response.py:1103-1106`) | no change |
| sequential baselines, SNMM at `n_folds=1` | `adaptive_baseline_plugin` status (the interval is diagnostic) | no change |

The point estimate is never withheld. Only the label changes. B2 adds no refusal.

### 2.2 The q_bounds interaction

`TMLE` refuses a cross-fitted continuous outcome without `q_bounds` (`tmle.py:4518`). A user with
an unbounded outcome and an adaptive learner therefore gets an experimental in-sample fit, or must
declare bounds. The reason names the remedy, and the user guide says so in plain words. Lifting
the refusal is out of scope, because it guards a real leak.

### 2.3 Cases that copy their studies, and the churn table

The sweep cannot measure churn as it stands. 65 in-sample cases pass no learners (T01, T06 to
T31, C01 to C06, D06 to D10, and others), while their studies fit named learners. For example,
`support_cases.py:431-438` builds T01 with defaults, and `canonical_tmle.py:241-246` fits
`LogisticRegression` and `LinearRegression`. The first step is therefore to make every case carry
its study's learners: either copy them, or capture the study fit as the longitudinal cases
already do. A new test asserts that each case's learner readings equal its study runner's. Then
`test_support_rows.py` pins each case's label, not only its row, under PR 2.

The churn table lists every case whose label changes.

- (a) Expected: in-sample cases whose studies fit an adaptive learner. Each row's in-sample label
  becomes experimental for its own study fit. Each entry names the study and its learner.
- (b) None: changes from a missing marker. These are PR 1 bugs, fixed there.
- (c) User-facing paths, each listed: tutorials and docstring examples that fit in sample with an
  adaptive learner.

Notebooks whose printed label changes are re-executed, then
`pytest -q tests/unit/test_documentation_runtime.py -k <stem> -m slow` runs for each one.

### 2.4 Tests

One pinned case per family that B2 changes:

- point `TMLE`, `DRTMLE` with an explicit reduced regression, `LTMLE`, `SDR` and `IPSI` each read
  experimental in sample with a `RandomForest`. Continuous-time survival reads experimental in
  sample with an unmarked hazard class (a test subclass of the hazard protocol without the
  marker), and stays supported with the default Cox library;
- each reads supported in sample with `LogisticRegression` or a spline `Pipeline`;
- each keeps its row cross-fitted;
- the learned rule shows one Donsker reason, not two.

Mutation controls: restricting the shortfall to the `t` tier again fails the forest cases, and
dropping DRTMLE's reduced regressions from the learner list fails the DRTMLE case.

### 2.5 Few clusters: no default-library exception

Eric answered the few-cluster card "Apply to both" (2026-11-30). The `t`-tier reader keeps its
regime gate: below 40 positive-mass clusters, a fit whose `nuisance_family` reads `adaptive` is
experimental. PR 2 removes the exception that kept `T11.stacked` and `G07` supported for the
default library inside the measured ground. `ADAPTIVE_MEASURED`, `ADAPTIVE_LEARNER_CELLS` and the
default-library branch of `_adaptive_qualifiers` go, and `SOFT_QUALIFIERS` loses
`adaptive_nuisance_measured`. The study `few-cluster-adaptive-learners` stops licensing a row and
joins `EXEMPT_STUDIES` with its reason. Its measured numbers go into the limits of `T11.stacked`
and `G07` as information: stacked `TMLE` with the default library at 10 to 40 clusters covered
0.927 to 0.961, cross-fitted `LTMLE` at 20 clusters 0.931 to 0.950, and the in-sample cells fell
below nominal. The cross-fitted reason (`ADAPTIVE_UNMEASURED_REASON`) is rewritten to say that
below 40 clusters the label does not cover an adaptive learner, and to state those numbers.
`default_library_learner` stays: the memory guard reads it, not the label.
`inference.md` ("Few clusters") and `nuisance-learners.md` change with it. The docs thread's
commit `874efc82d` (X54 (h) in the roadmap, the study page) is cherry-picked if it still applies.
Tests: the default library at 20 clusters now reads experimental on `T11.stacked` and `G07`, and
a GLM fit keeps its label.

### 2.6 AdaptiveIPTW: the mechanism key reads known or estimated

`mechanism_learner` "parametric" was a learner certificate. The key now reads `known` (every
key's whole mechanism declared) or `estimated`, in both splittings. An estimated mechanism
licenses the point only, as before, and every `AI.*` estimated row declares `estimated`. B2
gives an in-sample fit with an adaptive mechanism learner its reason through the shared
qualifier, so no second Donsker value is keyed. `reduced_learner` keeps `fixed_basis` or
`selecting`: the reduced regression's score is stacked, a fundamental part of the estimator.
The row limits name the learner each cell fitted and the rate condition. The X81 thread is
told, because its repeats rows use the same key.

## PR 3: learner-contract guard, label text, docs

### 3.1 Guard

`fit_learner` is the one place every route passes `groups` (the clustered fits, the stacked ratio
route, the EP and rule learners), so the guard lives there. With `groups`, before the fit, it walks
the learner (`ungrouped_resamplers` in `learners/_fitting.py`) and warns with
`UngroupedResamplingWarning` when a part of it resamples internally and the groups do not reach
it. The warning names the learner and the path to it ("LassoCV (candidate 'lasso' of a Super
Learner)"). `fit_learner` does not know the role, so the role is not named. The warning is a
recorded fit warning, so the summary prints it as a note. `nuisance_models()` has no warnings
field, and adding one is not needed.

A part resamples internally when it has a `cv` parameter, is a `GridSearchCV` or
`RandomizedSearchCV` (their `fit` never names `groups` in scikit-learn 1.9), or holds out an
early-stopping split (`early_stopping=True`; a `HistGradientBoosting*` with `"auto"` above 10,000
rows; a `GradientBoosting*` with `n_iter_no_change`). A Super Learner resamples too.

The walk enters a pipeline's steps (only the final step receives the groups), a `ScreenedLearner`,
a `SuperLearner`'s `library` and `meta_learner` (which its `get_params(deep=True)` does not list),
and the learner-valued parameters of any other wrapper. A wrapper whose `fit` names `groups` is
trusted, and what it holds is not read. A Super Learner is the exception, because its fit is
known: it withholds the groups from a candidate whose `fit` does not name them, so a `LassoCV`
candidate warns. The Super Learner then fits its candidates with `check_groups=False`, so the
walk runs once per outer fit. A nested Super Learner warns only when a wrapper between it and the
fit drops `groups`. An object with no `get_params` whose `fit` does not name `groups` warns as
opaque. The package default library (`library=None`) is not read.

After the fit, when the walk found nothing, a fitted Super Learner inside the model with
`grouped_` false warns too: a `*args, **kwargs` wrapper can hold one the walk cannot see. That is
the Fix-18 shape. Fix-18's ratio-only `_warn_ungrouped_cv` and `_warn_ungrouped_ensemble` are
removed, because the guard covers both on every route.

It warns rather than refuses. The outer folds stay grouped, so the interval's splitting holds.
What degrades is the learner's own selection: Fix-18 measured ratio MSE of 0.25 against 0.15. The
docs say that `RidgeCV` and `LassoCV` in a clustered fit will warn. A grouped `cv` cannot help,
because their `fit` cannot receive the groups, so the docs recommend a fixed penalty or the
library's `SuperLearner`.

Tests (`tests/unit/test_ungrouped_resampling.py`): each resampling kind warns, a fixed-form learner
is silent, and nothing is read without groups. A wrapper whose `fit(X, y, **kw)` hides `groups`
warns, and the same wrapper naming `groups` does not. A `LassoCV` candidate warns, and the default
library is not read. The hidden fitted ensemble warns after the fit. Mutation control: dropping
the walk into learner-valued parameters fails the nested case.

### 3.2 Label text

The `supported` reason of an interval kind becomes "Row {id} covers this configuration. The
interval assumes learner fits that converge fast enough (the rate condition); check them with
result.assess()." (`RATE_CONDITION_SENTENCE`). The plan's earlier wording said "nuisance fits",
but `nuisance` is one of the summary's internal terms, so the sentence says "learner fits". A
supported point-only estimate has no interval and keeps the row sentence alone. The summary's
rewrite in `_summary/_estimates.py` needs no change, because it reads "covers this configuration",
which stays. The summary vocabulary gains `in_sample_adaptive` and `adaptive_nuisance`. Tests
that read the sentence change too. `ADAPTIVE_IN_SAMPLE_REASON` drops its sentence about the
few-cluster study's default-library in-sample cells: the library tracks no learner, and the
cross-fitted readings stay in the limits as information.

### 3.3 Docs

- `technical-reference/nuisance-learners.md`: rewrite "What the checks do not establish" around
  the four readings and four kinds. Also the density keys and the pins.
- `docs/architecture-invariants.md`: no support row certifies a nuisance learner class or its
  settings. A learner read is a theorem condition, a regime without theory, a library construction
  or default.
- `technical-reference/inference.md` ("Few clusters": reader frozen), `point-treatment-tmle.md`
  ("Modified treatment policies"), `longitudinal-tmle.md` ("The density route"), `cv-tmle.md`
  (the Donsker rule everywhere), `continuous-time-survival.md` (support), and the support-label
  section of `technical-reference/index.md`.
- User guide `methods-learners.md`: a "Choosing and checking learners" section. It explains why
  cross-fitting is the default, what `supported` means, what an in-sample adaptive fit reads,
  today's checks, and that X130 follows.
- `roadmap.md`: X94's open-limits entry.
- `python -m tests.docs_impact --worktree` decides the rest.

## PR 4: validation verdicts stop pinning their studies' learners

Eric chose this on 2026-11-30 ("Yes, as X129 PR 4", decision card). Checked against cleverly-tmle
main `4c88b248f`.

### 4.1 What pins learners today

`VERDICT_EVIDENCE` (`src/cleverly/validation/_interpretation.py`) has 76 rows. The 6 exact
`generated_outcome` and `plasmode` rows pin nothing. The other 70 restrict
`CalibrationScope.learners` to the fingerprints of their study's learners:

| rows | instrument | learners pinned |
| --- | --- | --- |
| `_point_rows` (12) | placebo, subset, negative-control outcome | `LinearRegression()`, `LogisticRegression(C=inf)`; the T3 placebo row pins a `HistGradientBoostingClassifier`, the one measured adaptive-learner cell (placebo only) |
| `_longitudinal_rows` (20) | placebo, subset, negative-control outcome | `GLM()`, `GLM(family='gaussian')` |
| `_band_rows` (2) | placebo | `LinearRegression()`, `QuadraticLogistic()`, `GLM()` |
| `_continuous_survival_rows` (2) | placebo, subset | the Cox hazard libraries and `treatment=default` |
| `_sg_rows` (7) | `evalue_limit`, `ovb_limit` | parametric logistic fits |
| `_lr_rows` (8) | learned-rule `ovb_limit` | parametric logistic fits, plus `rule_learners` and `intermediate_learners` |
| `_sh_rows` (2) | `msm_bound_limit` | `LinearRegression()`, `LogisticRegression(C=1e6)` |
| `_tilt_rows` (17) | `missingness_tilt_interval` | parametric logistic fits |

The axis is read in `CalibrationScope.mismatches` ("a learner outside those studied"),
`CalibrationScope.describe`, `plain_scope` ("the learners studied") and `plain_mismatches`. The
coverage audit counts "axis learners is unrestricted" as a problem and puts
`configuration.learners` in the combinations each row must cover. `marginal_sensitivity_bounds`
adds a `custom_learners` feature (`sensitivity/marginal.py:1367`) for a caller's quantile or tail
learner, which no row covers. `omitted_variable.py:1247` and `_structural_refute.py:260` only record
fingerprints.

### 4.2 The change

- **Bug first.** `_point_nuisance_learners` appends the raw `intermediate_learner`
  (`_support.py:1097`), so an unset one reads as the default library and therefore adaptive, while
  the fit falls back to the treatment learner (`tmle.py:2442-2446`). Resolve the fallback as the fit
  does, with a nonzero witness: an unset intermediate beside a parametric treatment learner reads
  parametric.
- Remove the `learners` axis from `CalibrationScope` and its four readers, and its term in the
  coverage audit. Remove `intermediate_learners`: its `{None}` pin is redundant, because an
  intermediate is a feature and already sits in the rule name (`omitted_variable.py:1685,1727`).
- **Rule learners.** Keep `rule_learners` for a rule learner other than `plug_in`: such a learner
  picks the rule whose value is the estimand. The `plug_in` rule is the argmax of the fit's own
  outcome regression (`interventions/learned.py:382,999-1006`), so with the outcome pin gone it is
  unpinned. That is right for the fold-evaluated value targets, which are data-adaptive. For
  `learned_rule+optimal_rule`, coverage also needs the rule to converge and a margin condition. The
  row's sentence states both as the analyst's conditions, as the support labels state the rate
  condition. No learner is pinned.
- Remove the `custom_learners` feature from `marginal.py`, so the SH rows cover any quantile and
  tail learner.
- Keep `FitConfiguration.learners` and `learner_fingerprint` as a record. Study artifacts store it,
  and `omitted_variable.py` uses the fingerprint as provenance. A record is not a gate.
- **The theory gate stays, as in B2.** Add `FitConfiguration.in_sample_adaptive`, read from what
  the fit's own label reads, so the verdict and the label share one source. Each family adapter
  supplies it:
  - point and mediation fits: `IN_SAMPLE_ADAPTIVE` in the qualifiers of the recorded support key;
  - longitudinal fits: the same qualifier, which the longitudinal key reads through
    `_longitudinal_nuisance_learners(..., known_factors)`;
  - continuous-time survival fits: `donsker()` over the hazard and censoring libraries, as the
    engine reads it (`survival/engine.py:1785`);
  - structural fits: no flag; their in-sample guard is the `adaptive_baseline_plugin` inference
    status (`longitudinal/structural.py:2205-2210`), which the rows' inference axis already reads.

  A row whose cells ran in sample gains the mismatch "an in-sample fit with a learner outside the
  Donsker classes". A cross-fitted fit reads a row's verdict with any learner.
- **Plug-in baselines.** On the 9 in-sample longitudinal rows of SequentialGComputation,
  SequentialIPW and ParametricGFormula, a Donsker but misspecified learner (`LassoCV`) passes the
  new gate. These estimators need a correct specification, and the inference axis catches it:
  `adaptive_baseline_plugin` (`longitudinal/estimator.py:4938`) is outside every row. A test pins
  this backstop.
- **Row sentences.** 34 row sentences say "Another law or learner is not covered" or the like
  (`ovb_limit` 13, `evalue_limit` 2, `msm_bound_limit` 2, `missingness_tilt_interval` 17). Each
  becomes "Measured with parametric nuisance fits. Another learner is covered under the rate
  condition, which no cell measured." Subset and negative-control-outcome rows say the same: their
  size can move with the second-order remainder, and no adaptive-learner cell measured it. The
  placebo rows need no such sentence, because the placebo null uses the empirical marginal
  (`refute.py:5767`).
- **Overlapping point rows.** Without learners, the T2 and T3 placebo rows overlap: T3 differs
  only by `min_event_count_min` (51 against 54), and `resolve` takes the first covering row. Fold
  T3 into T2 as a second piece of evidence, the booster cell, and keep T2's bound of 54.

### 4.3 What moves

No study reruns, and no threshold changes. The study CSVs keep their `learners` column. A
cross-fitted fit with a learner outside a row's study, or an in-sample fit with Donsker learners,
gains the row's verdict where it read descriptive before. Point rows pin 5 folds, so an in-sample
point fit still mismatches on cross-fitting. The tutorial asserts at `collaborative_tmle.py:317` and
`survey_nonresponse.py:404` lose the learner phrase and keep "no out-of-fold predictions". No
notebook quotes the learner phrases. The churn is counted before the PR opens.

### 4.4 Tests

- A cross-fitted fit with a random forest reads a row's verdict.
- An in-sample fit with a forest gets the Donsker mismatch, and the same fit with `LassoCV` does
  not. The mutation control patches `donsker`.
- An in-sample `SequentialGComputation` fit with `LassoCV` stays descriptive through the inference
  axis.
- The intermediate fallback witness from 4.2.
- A cross-fitted fit with a learner that has no `get_params` reads the verdict.
- The coverage audit passes with no learners axis, and the T2 row covers a fit at 54 events.
- `marginal_sensitivity_bounds` with a caller quantile learner matches its row.
- Rewrite the tests that read the axis: `test_refutation_gate.py`,
  `test_marginal_bound_limit_registry.py:141`, `test_sensitivity_limit_coverage_registry.py:175`,
  `test_learned_rule_ovb_limits_registry.py:225,253,296`,
  `test_refuter_calibration_continuous_survival_registry.py:109,216`,
  `test_refuter_calibration_longitudinal_registry.py:135`,
  `test_longitudinal_fit_configuration.py:123`, `test_continuous_survival_refute.py:602`,
  `test_check_summaries.py:251`, the refuter and mediation design tests, and the two tutorial
  asserts. A new test module joins `tests/tiers.py`.

### 4.5 Docs

`validation-methods.md` (the axis list near line 4232, and "the learners studied"),
`method-evidence/marginal-bound-limit-coverage.md` (the `custom_learners` limit), the method-evidence
pages whose limits name a pinned learner set as a coverage condition, `scope-and-refusals.md`, and
`longitudinal-tmle.md`. Let `python -m tests.docs_impact` decide the rest, and run `nox -s docs`.
Tell the X134 docs thread when the PR merges.

Two edits the X134 docs thread handed over (cleverly-tmle #956 merged): delete the "open
exception" sentence under "Support labels do not track nuisance learners" in
`docs/architecture-invariants.md`, which points at `validation-methods.md#refutation-operations`. In
`docs/user-guide/learned-rules.md`, write the OVB limits condition without naming the study's
logistic models.

Plan review 5 (`plan-review-5.md`, Opus, on the first draft of this section): amend, then
implement. Its 6 majors and 10 minors are folded in above.

## Plans-side changes

- `guide/studies.md`: an estimator study fits a correctly specified arm and, where its claim
  covers adaptive fits, a default-library arm. No study certifies a learner class.
- Close X129 when PR 3 merges.

## Order, coordination and checks

1. PR 1 first. It freezes the `t`-tier reader, so X54 (l) is unaffected. Any new X75 or X121
   density row uses the new key values. A row branched earlier rebases on PR 1.
2. PR 2 builds on PR 1's branch.
3. PR 3 follows Fix-18's merge.

X94 drops its planned in-sample network qualifier and `excluded_learners`. Its learners carry no
marker, so they read `adaptive`, which is correct. X94 C keeps its `joint_learner` key option.

Each PR runs only what it changes:

- `test_support_rows.py`, `test_tuned_support_keys.py`, `test_learner_reading.py`, and the
  shortfall, guard, summary and documentation tests;
- `ruff` over the tree, `mypy`, and `nox -s docs`;
- CI runs the fast suite.

The study learner classes gain only a class attribute, and the C5a values are renamed (1.2). Both
edits are result-neutral, and if a gated
hash moves, it is declared in `tests/canonical/provenance-revisions.md`.

## Risks

- B2's churn: the churn table comes before the PR opens, and every change must be explained by the
  Donsker rule.
- The allow-list: Donsker needs bounded covariates and bounded coefficients. A data-chosen basis
  reads `adaptive`.

## Status and handoff

As of 2026-11-30 (evening UTC):

- PR 1 merged as cleverly-tmle #933 and #938. PR 2 merged as #941. PR 3 merged as #954 (merge
  commit `4c88b248f`).
- PR 4 is implemented on cleverly-tmle branch `claude/project-thread-fkq1le` (pushed, main merged
  in). It does section 4.2 and adds one change the plan did not foresee: a `coarsened` flag on
  `FitConfiguration` and `CalibrationScope` (missing outcome on a point fit, censoring on a
  longitudinal or structural fit). The learner fingerprints were the only thing that kept a
  missing-outcome fit off rows whose cells recorded every outcome. An all-logistic
  missing-outcome fit was already covered on main, and the survey-nonresponse tutorial exposed
  it. Rows set `coarsened=False` except the tilt rows, the SG `O1` response row and the
  longitudinal `L1` survival rows. The audit checks it like `in_sample_adaptive`.
- The T3 placebo row folds into T2 (point registry: 8 rows after main withdrew the point subset
  rows). The section 4.4 tests are in `tests/unit/test_in_sample_donsker_gate.py`. A learner with
  no `get_params` is refused at fit by the PR 3 guard, so a spline pipeline stands in for it.
  The section 4.5 docs and the two X134 edits are done. Checks passed: ruff, mypy, prose,
  `docs_impact`, the slow refits of three tutorials.
- Next: the fast suite and `nox -s docs`, the Opus code review, the PR (body draft in the PR),
  merge on green as a merge commit, and a message to the X134 docs thread. Then close X129.
- Follow-up outside X129: the point and band refuter rows leave `weighted` unrestricted. That was
  true on main too, so whether weighted fits belong in those rows is a separate scope question.
