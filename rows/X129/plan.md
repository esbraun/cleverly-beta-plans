# X129 plan: Path B with B2

Rev 2. It adopts plan review 1 (`plan-review.md`: 2 blockers, 5 majors, 2 minors). Eric decided on
2026-11-29 (`guide/decisions.md`) that no support row or study certifies a nuisance learner. The
theory gates stay, and the Donsker gate covers every in-sample fit. The few-cluster regime gate
stays, and the library's own constructions stay validated. Assessment: `assessment.md` (rev 2).
The tools are row X130, outside this plan's scope. Everything here is checked against cleverly-tmle
main `69f2ff1e7`.

No study reruns. Each change re-keys rows or labels on evidence already committed. Three
cleverly-tmle PRs merge in order.

**Open owner question (card posted 2026-11-29).** Two learner configurations have a measured
failure: a cross-fitted default-settings `HistGradientBoostingClassifier` density, whose SE was
about 4 times the empirical SD (`point-shift-learned-density.md`), and a fixed-size booster in the
SNMM, whose bias does not vanish at n = 512,000 (`_support_rows.py:6035-6037`). This plan follows
the recommended answer. A short `MEASURED_FAILURES` record holds each of them `experimental`, with
the measurement as the reason. The record holds only failures that a committed study measured. It
certifies nothing, and no study is run to grow it. If Eric chooses otherwise, section 1.3 drops the
record, and those fits read `supported` with the failure named in `limits`.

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
  before a `parametric` or `donsker` step. `SplineTransformer` joins `_fixed_basis_transforms`,
  and its knots, being read from X only, keep the class fixed-dimension. A `SuperLearner` whose
  explicit library is all `parametric`, `donsker` or `known` reads `donsker`, recursing into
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

**Study learner classes.** The studies fit their own classes: `QuasiBinomialGLM`, `CellMeans`,
`CellProbabilities`, `CellMeansBackoff`, `AdditiveLogistic`, `Logistic`, `InteractionLogistic`,
`HistoryLogistic`, `LastL`, `Oracle*`, `Known*`, `LawResponse`, `LawTreatment`, `SplineHazard`,
`SplinePseudo`, `FinalOutcome`, and Pipelines. Each declares its value: `"known"` for an oracle,
`"parametric"` for an unpenalized fixed-dimension MLE, and `"donsker"` otherwise where it holds.
The PR body lists each class with its value. A class that is truly adaptive gets no marker.

### 1.2 Density route keys

- **In sample**, point (`_support.py:1346`) and longitudinal (`:1582`): `density_learner_family`
  reads `donsker` (`known`, `parametric` or `donsker` by 1.1) or `adaptive`. The 17 `known` rows
  and the 4 `parametric` rows (G40, G61) declare `donsker`. The theory claim is that a covered
  learned density is valid under the product-rate condition. Its SE is conservative only when it is
  a parametric MLE and Q is misspecified: then the influence function is D minus its projection on
  g's tangent space. A penalized or tuned density with a misspecified Q leaves
  P₀(Q − Q₀)(g − g₀)/g first order, so it rests on the rate condition like any other fit. The
  docstring states both. Witness: on the G61 law, the exact density and `GaussianDoseHazard` land
  on the same row.
- **Out of fold** (`:1356`, `:1578`): remove `density_learner_signature`. `density_learner` reads
  `known` or `learned`. `density_bins` reads `rule` (`density_bins=None`) or the declared count.
  The seven cross-fitted `known` rows declare `rule`, after the implementation confirms that each
  of their studies left `density_bins` unset. The learned-density row declares `learned` with 40
  bins, as its study declared. The default treatment learner (`None`) and a default-settings
  `HistGradientBoostingClassifier` both match the measured failure in 1.3.

### 1.3 Class pins and the failure record

- Remove `SupportRow.learners` from `G42.*` (the `GLM` pins and the `regression: None` pin),
  `G56.*` and `T-point-shift-learned-density`. Each row's `limits` names the learner it measured
  and the condition the user must meet. For `G56`, every iterated outcome regression must be
  consistent, because the trim removes double robustness (1.90 SD and 2.43 SD bias otherwise).
  For `G42`, the linear SNMM with the declared blip features, and nuisance rates. For the
  learned-density row, one regularized booster on 40 bins.
- Keep the field on `G29.*` only, renamed `stacked_score_learners`. A pinned test asserts that no
  other row sets it.
- Add `MEASURED_FAILURES` to `_support_rows.py` (pending Eric's answer). Each entry holds a
  predicate on the key and the learners, the study and its measurement, and a reason. The entries
  are:
  - The density route out of fold with the default treatment learner, or with a
    `HistGradientBoostingClassifier` whose settings equal the default's except the seed: "measured
    SE about 4 times the empirical SD".
  - `snmm` with a boosting regression learner of fixed size, matching the study's measured class
    and settings: "bias does not vanish at n = 512,000".

  `support_for` appends the reason as a shortfall, so the row still matches. Every entry needs a
  committed artifact, and a test reads each entry's measurement from that artifact. Mutation
  control: emptying the record makes both fits read `supported`, and the test fails.

### 1.4 Continuous-time survival

`survival/result.py:475-479` makes a fit experimental whenever it replaces a default library:
"the registered study measures the defaults only". That is a learner certificate, so it is
removed, and the hazard library becomes the user's choice under the rate condition. The
`MEASURED_DEFAULTS` settings check (`:480-485`) reads estimator settings, not learners, and
stays. The in-sample supported cell (`:497-505`) then comes under B2, through the hazard
library's reading. The default hazard library holds Cox models (finite-dimensional) and
Nelson–Aalen estimators (monotone, so Donsker). The implementation classifies each member and
gives the library its marker. The result is written in the PR.

### 1.5 Tests

- `test_support_rows.py`: every case still lands on its row. The density swaps become Donsker
  swaps: an adaptive density leaves an in-sample row, and a parametric one stays. Out of fold, a
  swap from learned to the failure record. A pin: no row except `G29` sets learners.
- `test_tuned_support_keys.py`: the new key values.
- New `tests/unit/test_learner_reading.py`, joining `tests/tiers.py` and a docs-map area:
  - One case for each allow-list class and each marker value.
  - Nonzero witnesses: `RandomForestRegressor`, `HistGradientBoostingClassifier` and
    `MLPRegressor` read `adaptive`. A `Pipeline(SplineTransformer, LinearRegression)` reads
    `donsker`. A `Pipeline(SelectKBest, LinearRegression)` reads `adaptive`. A `SuperLearner` of
    two `GLM`s reads `donsker`. Adding a forest makes it `adaptive`. A `SuperLearner` nested inside
    a `SuperLearner` reads correctly, which needs the recursion.
  - Site controls: `LassoCV` and a `"donsker"` marker read `parametric` at none of the stacked
    sites. Each case checks G29 matching, the jackknife, AdaptiveIPTW's `reduced_learner` and the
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
does not add a second copy there. Each learner list must include every learner that is fitted.
That means fixing `_point_nuisance_learners` so that DRTMLE's explicitly set reduced regressions
(`_support.py:877-881`) are read.

Families:

| family | today's in-sample label path | B2 |
| --- | --- | --- |
| point `TMLE`, `DRTMLE` | key and row | the shortfall, with DRTMLE's reduced regressions read |
| C-TMLE | selector strategies supply no inference (`ctmle.py:83-86`); the OAT per-arm interval requires exact `ParametricOutcome` and `ParametricMechanism` (`ctmle.py:712-718`) | no change: neither path can show an adaptive in-sample interval |
| `LTMLE`, `SDR`, `IPSI` | key and row | the shortfall |
| continuous-time survival | `survival/result.py` | the shortfall on the hazard and treatment learners (1.4) |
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

- point `TMLE`, `DRTMLE` with an explicit reduced regression, `LTMLE`, `SDR` and continuous-time
  survival each read experimental in sample with a `RandomForest`;
- each reads supported in sample with `LogisticRegression` or a spline `Pipeline`;
- each keeps its row cross-fitted;
- the learned rule shows one Donsker reason, not two.

Mutation controls: restricting the shortfall to the `t` tier again fails the forest cases, and
dropping DRTMLE's reduced regressions from the learner list fails the DRTMLE case.

## PR 3: learner-contract guard, label text, docs

### 3.1 Guard

A fit that routes unit or cluster groups (stacked ratio rows, clustered fits) warns with
`UngroupedResamplingWarning` when a learner resamples internally but cannot receive `groups`. It
names the learner and the role. A learner resamples internally when, at any depth of
`get_params(deep=True)`, it has a `cv` parameter, a nested `SuperLearner`, or a
`GridSearchCV` or `RandomizedSearchCV` whose `fit` does not name `groups`. Early stopping on an
internal validation split also counts: `HistGradientBoosting*` with `early_stopping` on, and SGD
or MLP with `early_stopping=True`. The warning appears in `nuisance_models()`.

It warns rather than refuses. The outer folds stay grouped, so the interval's splitting holds.
What degrades is the learner's own selection: Fix-18 measured ratio MSE of 0.25 against 0.15. The
docs say that `RidgeCV` and `LassoCV` in a clustered fit will warn, and how to pass a grouped
`cv` instead. Tests: a wrapper whose `fit(X, y, **kw)` hides `groups` warns, and the same wrapper
naming `groups` does not. Mutation control: dropping the depth search fails the nested case.

PR 3 follows Fix-18's merge to `_fitting.py` and the ratio stack, so the two do not touch the same
lines in parallel.

### 3.2 Label text

The `supported` reason becomes: "Row {id} covers this configuration. The interval assumes nuisance
fits that meet the rate condition; check them with result.assess()." The rewrite in
`_summary/_estimates.py:131` and the qualifier wording in `_summary/vocabulary.py` change with it.
The vocabulary also gains `adaptive_nuisance` on fits off the `t` tier. Every test that reads the
sentence changes too.

### 3.3 Docs

- `technical-reference/nuisance-learners.md`: rewrite "What the checks do not establish" around
  the four readings and four kinds. Also the density keys, the pins and the failure record.
- `docs/architecture-invariants.md`: no support row certifies a nuisance learner class or its
  settings. A learner read is a theorem condition, a regime without theory, a library construction
  or default, or a recorded measured failure.
- `technical-reference/inference.md` ("Few clusters": reader frozen), `point-treatment-tmle.md`
  ("Modified treatment policies"), `longitudinal-tmle.md` ("The density route"), `cv-tmle.md`
  (the Donsker rule everywhere), `continuous-time-survival.md` (support), and the support-label
  section of `technical-reference/index.md`.
- User guide `methods-learners.md`: a "Choosing and checking learners" section. It explains why
  cross-fitting is the default, what `supported` means, what an in-sample adaptive fit reads,
  today's checks, and that X130 follows.
- `roadmap.md`: X94's open-limits entry.
- `python -m tests.docs_impact --worktree` decides the rest.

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

The study learner classes gain only a class attribute. That edit is result-neutral, and if a gated
hash moves, it is declared in `tests/canonical/provenance-revisions.md`.

## Risks

- B2's churn: the churn table comes before the PR opens, and every change must be explained by the
  Donsker rule.
- The allow-list: Donsker needs bounded covariates and bounded coefficients. A data-chosen basis
  reads `adaptive`.
- The failure record must stay a record of committed measurements. Its test ties each entry to an
  artifact, so it cannot grow into a certificate list.
