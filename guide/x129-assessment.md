# X129 Nuisance-learner support policy: assessment

Eric (2026-11-29, 23:14Z to 23:18Z): stop running studies to certify nuisance learners and stop
deciding nuisance support. Users pick their nuisances, and the library gives them the tools to
judge validity on their own data, or on a synthetic or semi-synthetic copy of it. The library's
nuisance burden is limited to the nuisances its own studies need to validate the causal
estimators. This file states what the code does today, what the change would touch, its merits,
the tools it needs, and three paths. Checked against cleverly-tmle main `69f2ff1e7`. Rev 2 adopts
the Opus review (`review.md`: 1 blocker, 6 majors, 3 minors).

## 1. What the code does today

A fit is `supported` when a registered row covers its `SupportKey` (`_support.py`, module
docstring). The key holds the configuration, not the learner: "The learner classes are not part of
the key" (`SupportKey` docstring). Learners enter a label or an interval at these sites.

| where | what it reads | scope | kind (below) |
| --- | --- | --- | --- |
| `SupportRow.learners` | `GLM` on `G29.*` (parametric g-formula, 4 rows) | in sample | 1 |
| same | `GLM` on `G42.*` (SNMM, 7 rows, and `regression_learner` unset); `LinearRegression` on `G56.*` (ratio trim, 4 rows); `HistGradientBoostingClassifier` on `T-point-shift-learned-density` (1 row) | cross-fitted | 2 |
| `learner_family` / `nuisance_family` | `AdaptiveIPTW` (`mechanism_learner`, `reduced_learner`); the in-sample learned rule (Donsker condition C5a) | any cluster count | 1 |
| `adaptive_nuisance`, `adaptive_nuisance_measured` | clustered fits on the `t` tier (from each family's floor, 4 to 20, up to 39 clusters): in sample, an adaptive learner reads experimental; cross-fitted, it keeps the label only on `T11.stacked` and `G07`, with the default library, at 10 or 20 clusters or more (`ADAPTIVE_LEARNER_CELLS`, `adaptive_nuisance_shortfall`) | `t` tier | 4 |
| `density_learner_family` (`known` / `parametric` / `adaptive`) | in-sample density-route policy fits, point and over time (X121, X75 #914, #918) | 17 rows `known`, 4 `parametric` (G40, G61) | 1 in intent, 2 in form |
| `density_learner_signature`, `density_bins` | cross-fitted density-route fits: class and every setting but the seed, and the bin count | 7 rows `known`, 1 row of one booster on 40 bins | 2 |
| interval status `adaptive_baseline_plugin` | `SequentialGComputation`, `SequentialIPW`, `ParametricGFormula`, and SNMM at `n_folds=1`, with a learner other than `GLM` (`inference.md`) | in sample | 1 |
| cluster jackknife, OVB plug-in limits | parametric-only checks (`cluster_jackknife.py:323-331`; the admitted `LogisticRegression` set of the plug-in limits) | sensitivity and inference options | 1 |

Of the 416 registered rows, 16 name a learner class and 53 more key a learner family or signature
(29 of them a family other than `known`). The other 347 rows cover any learner. Checked on main: a
cross-fitted `RandomForest` fit and a cross-fitted `MLPRegressor` fit of the README's ATE read
`supported` (`T02.continuous`, with `q_bounds` declared), and so does an in-sample `RandomForest`
fit (`T01.continuous`). So "only measured learners read supported" is wrong for most fits. It holds
on the density-route rows, the pinned rows, the few-cluster tier and the parametric-gated
compositions.

Two consequences follow.

- The label already does not certify the user's learner. `nuisance-learners.md`, "What the checks
  do not establish", says so, and leaves the rate condition (product of $L_2$ errors
  $o_P(n^{-1/2})$) to the analyst.
- The rules are inconsistent. An in-sample random forest reads `supported` on a plain ATE, where no
  Donsker argument holds, but `experimental` on an in-sample learned rule or an `AdaptiveIPTW` fit,
  by the Donsker argument.

### Kinds of learner gate

1. **Theory gates.** The theorem behind the interval needs a property of the nuisance estimator:
   a Donsker class for an in-sample fit, or a parametric score that the variance stacks (`G29`,
   the sequential baselines' plug-in, OVB plug-in limits, X2's replicate refit of GLM nuisances).
   For an in-sample density-route fit with an adaptive density, what the influence curve misses is
   the empirical-process remainder, not the estimation of the density (the efficient influence
   curve already accounts for that). The X121 in-sample learned `+1.0` contrast covering 0.8967 is
   that failure. These are conditions of the estimator, not certificates of a learner.
2. **Learner certificates.** A row covers only the class or settings a study fitted: the pins on
   `G42`, `G56` and the learned-density row, `density_learner_signature`, the exact `known` versus
   `parametric` split of the in-sample density rows (a correctly specified parametric density is
   Donsker, yet the `known` rows refuse it), and X94's planned `excluded_learners` field and
   learner studies. These are what Eric's proposal removes.
3. **The library's own constructions.** The default library, the Super Learner, the binned density
   and its bin rule, the classifier density ratio, the covariate screen, the parametric learners,
   the default hyperparameters of every learner the library ships (torch MLP, `HazardNetwork`,
   `SplineHazard`), and estimator code shaped like a learner, such as X94 C's joint path (it fills
   `StitchedInitial`, builds regression targets from the network, overrides the fold constants and
   runs its own regimen pass). A fit that leaves a slot empty uses a choice the library made. These
   stay the library's burden under every path.
4. **Regime gates without theory.** Below 40 clusters no rate theorem covers an adaptive learner,
   so the `t`-tier gate does not certify a learner: it marks a regime where the interval rests on
   measurement alone. Under CLAUDE.md, missing theory blocks the claim, so this gate stays.

## 2. What changes under Path B

### Code (cleverly-tmle)

- **Density route.** Replace the exact family split with a Donsker split. In sample, the key reads
  `donsker` (a known density, or a learner whose class declares a fixed-dimension or Donsker
  family) or `adaptive`; the `known` and `parametric` rows merge into one `donsker` family, so a
  correctly specified parametric density matches the exact-density rows' theory, and an adaptive
  density reads experimental with the Donsker reason. Out of fold, remove
  `density_learner_signature`: the key reads `known` or `learned`. Two caveats. The default
  treatment learner (`None`) stays out of `learned`, because the learned-density study measured
  the default booster's SE at about 4 times the empirical SD (`point-shift-learned-density.md`)
  until a default-library arm passes. And the key reads the bin rule (`oracle_bins(n)` or a
  declared count), not the value 40 or 320 that a study happened to fit.
- **Pinned classes.** Remove the class pins on `G42`, `G56` and the learned-density row. Their
  `limits` name the measured learner and the nuisance condition (for `G56`, that the trim removes
  double robustness, so the outcome regressions must be consistent). Keep `G29` and the
  sequential-baseline plug-in rule (kind 1).
- **Few clusters.** Keep the `t`-tier gate (kind 4). The one relaxation, offered as a deliberate
  choice, is to widen `adaptive_nuisance_measured` on `T11.stacked` and `G07` from the default
  library to any adaptive learner, with the limit stated. Recommended against: the study measured
  one library at 10 to 20 clusters, where finite-sample behavior dominates.
- **B2, the general Donsker gate (sub-decision).** Every in-sample fit whose nuisances are not
  Donsker reads `experimental` with the Donsker reason and the advice to cross-fit. The test is
  `nuisance_family` plus a declared Donsker marker, not exact class: `Ridge`,
  `LogisticRegressionCV`, fixed spline pipelines and HAL-type learners must be able to declare it,
  and the library's own such learners declare it. Cost: 217 of the 416 rows are in-sample, so the
  classic in-sample Super Learner workflow becomes experimental. A user with an unbounded
  continuous outcome is refused a cross-fitted fit without `q_bounds` (`tmle.py:4556`), so that
  user must declare outcome bounds to reach a supported adaptive fit. The plan must list the label
  churn before it ships.
- **Label text.** `supported` means the estimator and configuration passed a registered study and
  that the interval assumes nuisance fits that meet the rate condition, which the user checks with
  the tools of section 4. The support record points to them.
- **A learner-contract guard.** Refuse, or warn on, a grouped or stacked fit whose learner cannot
  receive `groups` (`accepts_groups` false, for example inside a user wrapper). Fix-18's law H
  pilot was voided by exactly that: a harness wrapper hid the unit groups from the Super Learner,
  so inner folds split a unit's stacked copies. Users will write such wrappers.
- **Tests.** `test_support_rows.py` (density swaps, pinned classes), `test_tuned_support_keys.py`,
  the sweep in `support_cases.py`, and the X54 qualifier tests change with the keys.

### Support rows

No study result changes and no study reruns. The in-sample density rows re-key to `donsker`, the
cross-fitted density rows to `known` or `learned` with the bin rule, and `G42`, `G56` lose their
class pins. Limits carry what the studies measured: S-b's pilot arm-1 bias (0.09 to 0.17 SD) and
the conservative MLP SE reading go into those learners' documented limits if their studies stop.

### Docs

- `technical-reference/nuisance-learners.md`: rewrite "What the checks do not establish" and the
  density paragraphs around the four kinds; add the policy to `docs/architecture-invariants.md`
  (no row certifies a nuisance learner class; library constructions and defaults are validated).
- `technical-reference/inference.md` (few clusters), `point-treatment-tmle.md` (modified treatment
  policies), `longitudinal-tmle.md` (the density route) and the support-label page.
- User guide `methods-learners.md`: a "Choosing and checking learners" section that leads with the
  checks of section 4.
- `roadmap.md`: X94's open-limits entry and the new tool row.

### In-flight rows

| row | today | under Path B |
| --- | --- | --- |
| X94 A (MLP learners) | code reviewed; S-a `torch-mlp-learners` (about 21 CPU-h) about to run as learner evidence, with no support row | ship the extra, learners, CI job and unit tests. S-a stops. Its defaults are kind 3, so one short default-hyperparameter check (a smoke of the existing pilot, already done) is the record; no gate |
| X94 B (`HazardNetwork`) | S-b `torch-hazard-network` (about 30 CPU-h) re-piloting | ship with unit and integration tests; S-b stops; the pilot bias goes into the limits |
| X94 C (`joint_learner=TDTransformer()`) | S-c `deep-ltmle-crossfit` (about 200 to 230 CPU-h) registers `joint_learner` rows | the joint path is estimator code (kind 3), so it keeps its key option and needs validation. A reduced S-c (T = 5, with a mutation control on the seam) replaces the full one |
| X75 guards (#914, #918, #920, merged) | in-sample longitudinal density rows key the family; G40, G61 `parametric` | re-keyed to the Donsker split; G40, G61 join `donsker` |
| X121 learned density (shipped) | one cross-fitted booster on 40 bins is supported; the in-sample learned contrast reads `X121-learned-density-finite-sample` | the cross-fitted row covers any learned density except the default, under the bin rule; the in-sample owner stays |
| Fix-18 (classifier ratio, scale SE about 0.80 of the EIF variance) | default ratio stack under repair | unchanged: the default ratio learner is kind 3. Its harness lesson becomes the learner-contract guard above |
| X54 (h) shipped, X54 (l) planning (row 109) | default-library-only cross-fitted cells | gate kept; (l) proceeds as planned |
| X81 `AdaptiveIPTW` | parametric mechanism keys | unchanged (kind 1) |
| X11, X2, P1, OVB plug-in limits, sequential baselines | in-sample or parametric gates | unchanged (kind 1) |
| R1 (FLEX and rate-check arms) | flexible arms in a validation study | check against the study rule below: a flexible arm shows the estimator in the rate regime and certifies no learner |
| X5 (spline h/r arm a reading) | a study nuisance | unchanged |

A standing study rule goes into plans `guide/studies.md`: an estimator study fits a correctly
specified arm, which isolates the estimator, and where the claim covers adaptive fits, one
flexible arm with the default library, which shows the estimator in the rate regime. No study
certifies a learner class.

## 3. Merits

**For.**

- Honesty. A row measured with one learner on one law says nothing about that learner on the
  user's law. The rate condition depends on the law's smoothness, the sample size and the learner
  together. A label keyed to a class implies a guarantee the study cannot give, and a label that
  refuses an unmeasured class implies a defect nobody measured. The theory's own statement is
  cleaner: the estimator is valid when the nuisances meet stated conditions.
- Consistency. Every learner read left in the code follows a theorem condition, a library choice
  or a regime without theory, and B2 makes the Donsker gate mean the same thing everywhere.
- Compute. S-a, S-b and most of S-c stop (about 150 to 200 CPU-h of X94's about 270), and future
  learners (HAL, GAMs, other networks) ship without a learner study. The study grid stops growing
  with learner settings.
- User freedom. Users pick learners for their domain, which is the workflow the TMLE literature
  recommends.

**Against.**

- The label promises less. `supported` would mean "this estimator works when the nuisances do",
  not "this fit is fine". Its text must say so.
- Single-sample checks are weak. Interval calibration is a repeated-sampling property. On one data
  set, risk and calibration diagnostics cannot verify the rate condition, and no single-data-set
  check detects a remainder bias (the `adaptive-iptw-flexible-learner` cells are an example). Only
  a simulation from a law like the user's data measures coverage, at the cost of R refits, and it
  is optimistic when the synthetic law is smoother than the real one.
- Some failure modes are structural and invisible to a user: the default ratio stack's shrinkage
  near the scale cap (Fix-18), inner folds that split a unit's stacked copies, in-sample
  memorization. Path B keeps the first as the library's burden, guards the second, and B2 gates the
  third.
- B2 churns labels. About half the rows are in-sample, and the common in-sample Super Learner fit
  moves to experimental. That is the honest reading of the theory, but it is a visible change, and
  users with unbounded outcomes must declare bounds to cross-fit.
- User burden rises. The tools must be one call, with a plain-language reading.

## 4. Tools to assess a chosen learner

### What exists

| tool | what it reads | limit |
| --- | --- | --- |
| `result.diagnostics.nuisance_models()` | out-of-fold loss, propensity AUC, calibration slope with a Bonferroni rule, Super Learner weights and risks; per node over time | one fit; no outcome calibration for continuous outcomes; no density or ratio check |
| positivity and overlap reports, truncation curve | weights, clipping, intervention load | design checks, not learner checks |
| score equations, DR-TMLE corrections | that the targeting solved its equations | blind to nuisance error |
| `refute`: `subset`, `bootstrap_stability`, `random_common_cause` | SE size by subsampling; estimate spread; movement with a noise column | the subset check is the one direct test of the SE on real data, at 20 refits and low power |
| `refute`: `simulated_outcome`, `plasmode` (point and longitudinal) | bias, SE ratio and coverage against the law's truth (exact for the point plasmode; Monte Carlo past `MAX_BRANCHES` over time) | the generated law is easy: `m(a, W)` is a declared function of a standardized covariate sum, and the treatment model is an unpenalized main-terms logistic regression (`PlasmodeLaw`). A learner that fails on the real surface can pass here |
| `CoverageStudy` | the same readings on a user-written generator | the user writes the law |
| repeated cross-fitting | movement across fold draws | stability only |

### What to add

Each runs on the user's data or a semi-synthetic copy, and each states what it cannot show.

1. **A faithful plasmode.** The frozen law is learned from the data by a flexible generator the
   user chooses, separate from the analysis learners: an outcome surface `m(a, W)` from a
   cross-fitted fit or a user callable, noise resampled locally from out-of-fold residuals (so
   heteroscedasticity survives), a flexible treatment model with the fit's clip, and an optional
   injected effect or heterogeneity. Covariates are drawn from a smoothed or jittered empirical law,
   because plain resampling puts duplicate points across folds and flatters memorizing learners
   (forests, nearest neighbours). The truth is the g-formula of the frozen law. The user's pipeline
   runs R times and reports bias, SE ratio and coverage with Monte Carlo intervals. Two generators,
   one smooth and one rough, show whether the reading depends on the generator. Over time, the
   longitudinal plasmode gains the same flexible node models. Prior art to read first-hand before
   planning (cloud-blocked sources go to the local reading thread): Schuler et al.
   (synth-validation), Athey, Imbens, Metzger and Munro (Wasserstein GAN designs), Neal, Huang and
   Raghupathi (RealCause), Parikh et al. (Credence).
2. **Full-refit bootstrap SE against the influence-curve SE.** Refit the whole pipeline on
   bootstrap draws and compare the spread with the reported SE. It is the single-data-set check
   that would have seen Fix-18's curve at 0.80 of the variance. `bootstrap_stability` already
   refits; it needs the SE comparison and a reading.
3. **Learning curves.** For each nuisance, the change in out-of-fold predictions between subsample
   sizes n/16 to n, with a fitted exponent. Raw risk flattens at the unknown Bayes risk, so its
   slope does not estimate the $L_2$ rate. The condition is on the product, so the reading flags
   when the two exponents sum to less than about 1/2, not when each is below 1/4. A heuristic,
   stated as one.
4. **Overfit gap.** In-sample against out-of-fold risk for each nuisance, and the in-sample against
   cross-fitted estimate. A large gap points to the Donsker failure B2 gates.
5. **Outcome, density and ratio calibration.** A calibration slope and binned calibration for
   continuous and bounded outcome regressions. For a continuous treatment, the probability integral
   transform of the fitted density (a uniformity test). For a density ratio, the balance check
   $E_n[\hat r(A, W) f(A, W)]$ against $E_n[f(d(A, W), W)]$ for a declared set of $f$ (a function of
   $W$ alone checks nothing beyond the mean). Fix-18 located its shortfall in this ratio term.
6. **Learner sensitivity.** Refit with a list of alternative learners or libraries and report the
   movement of the estimate and SE in units of the SE, across fold draws.
7. **One summary.** `result.assess().learners()` gathers 3 to 6 (cheap) and offers 1 and 2
   (costly, with `planned_fits` showing the cost first), with a plain-language reading for the
   data-scientist pages.

These form one new roadmap row (code and statistical), planned and reviewed as usual. Tools 1, 2
and 5 need validation studies of their own: on a law where a learner is known to fail, the tool
must flag it, with a mutation control, as CLAUDE.md asks of exact-law checks.

## 5. Paths

**Path A. Keep certification, add tools.** Keep every gate, run X94's studies, add the tools.
Labels stay narrow where they are narrow, the inconsistency of section 1 stays, and every new
learner costs a study. About 270 CPU-h now.

**Path B. Certify estimators and the library's own constructions only (recommended).** Section 2:
remove the learner certificates, keep the theory gates, the few-cluster regime gate and the
library's own constructions (the default learner stays out of `learned`), stop S-a and S-b, reduce
S-c, add the learner-contract guard, and open the tool row. Sub-decision B2: apply the Donsker gate,
on a declared marker, to every in-sample fit. Recommended with B2, because the label then means the
same thing everywhere and cross-fitting is already the default; its label churn is listed first.

**Path C. Drop every learner read.** Also remove the theory and regime gates. Simplest code, but
labels would claim intervals whose stated conditions are known to fail (in-sample adaptive fits,
few-cluster adaptive fits), against CLAUDE.md's rule that missing theory blocks the claim. Not
recommended.

Recommendation: Path B with B2, the tool row opened at once and ranked ahead of new learner work.
Once Eric decides, the coordinator stops X94's S-a runner and S-b re-pilot so no compute goes to
evidence the policy retires. X94's code PRs, Fix-18, X75, X121 and X54 (l) continue under the
re-keying above. This assessment pauses nothing.
