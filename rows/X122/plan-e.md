# X122 part (e) plan: a tutorial on choosing learners

Rev 2, 2026-11-26 (rev 1 in git history). cleverly-tmle base `f1b5596c` (main). Finding EC-13 (`reviews/ex-coverage.md`),
with EC-22's `plotting.learners` figure for a Super Learner.

## Rev 2

Resolves `plan-e-review.md`. Every finding adopted; no rejection.

| finding | change | section |
| --- | --- | --- |
| B1 | The screen is a linear lasso (with offer interactions). In this law `medication_burden` and `age` reach the score only through `tanh(W3 W4)` and `tanh(|W4|)`, which a straight line misses, so the screen drops them. The screening lesson now teaches exactly that: what the screen keeps (printed from `screen_by_outcome` on all rows), that it dropped two real confounders and kept noise columns, and what validity then rests on. Callback witnesses: the printed kept set equals `screen_by_outcome` on the same arrays; it holds fewer than 44 columns (a no-op screen fails); it omits at least one of the four program columns (the lesson's claim); and the default-floor fit (`min_retain=None`) equals the unscreened fit to 1e-12 (the floor keeps all 44). No per-fold assertion. | 2, 3.1 |
| M2 | The screening lesson moves onto the main path as the page's failure mode, heading "When screening drops a confounder", after the default-ensemble section. The index row's "mistake it shows": a screen that picks the treatment model's columns by a straight-line fit to the score dropped two real confounders whose link to the score is curved. | 3.1, 7 |
| B2 | Keep the `default_library` fix in this PR (Eric 11-26: combine natural groups; the page needs it, or 36+ warning lines print under the default-ensemble cell). Add `np.ravel(final.C_)[0]` in `describe_mechanism` (`_mechanism_fit.py:189-193`) so both attribute layouts work, a unit test that fits `dict(default_library("classification"))["lasso"]` as a standalone cross-fitted TMLE treatment learner, and a test that `describe_mechanism` accepts a legacy-array and a scalar `C_`. The PR body states this code exception to scope.md's routing (X124 is closed). Module hashes in study manifests are recorded, not gated, so no provenance row; the equal-prediction test is the result-neutrality witness (n1). | 3.3 |
| M1 | Drop the slow-cell rule and every shared-test change of 3.2. "The default ensemble" fits `SuperLearner()` (the default library) once per model on the whole sample in the fast tier (about 8 s), printing each candidate's cross-validated risk and weight. The full default TMLE fit is not run on the page; its cost is shown by `planned_fits` and stated in words (about 40 s here on one core, measured, not printed). Section 3.2 is superseded. | 3.1, 3.2 |
| M3 | The probe runs the page's fast fits only: declared, discrete, unscreened 44-column, screened 44-column (and the default floor once per draw as a sanity row is not needed: the callback witness covers it). Per draw: psi, SE, CI, covers, the kept set from `screen_by_outcome`, the discrete pick per fold (from each fold's `SuperLearner.coef_` via the fitted nuisance reports where reachable, otherwise the fold-averaged weight), the top-weight candidate per model, the share of probabilities at the bounds. A `CONFIG` dict in `sweep.py` is mirrored by the callback, which asserts the page's settings equal it. 200 draws, seeds 9000..9199. About 30 s per draw, under 2 CPU-h. | 5 |
| M4 | `tests/docs_map.py`: add `EX + "learner-choice.ipynb"` to the "nuisance learners" area's `see`. Update the counts in `docs/examples/index.md:7-8` and `docs/README.md:18,38`, the methods table row, the find-your-problem row, the toctree. | 7 |
| m1 | `effect.planned_fits(method=default_method)`. | 3.1 |
| m2 | The discrete reading and assertion use per-fold picks: fold-averaged weights are 1 only when all folds agree; the reading says the table averages over the five folds. | 3.1, 4 |
| m3 | Budgets: fast tier about 33 s measured for the declared, weights, assessment, sensitivity, screening and discrete cells, plus about 8 s for the whole-sample default ensembles: about 41 s of 60. Slow tier: refutation only, about 15 refits of the declared fit, about 2 minutes of 5. | 3.1 |
| m4 | Go deeper order: refutation, method-evidence, then the discrete lesson. | 3.1 |

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| `src/cleverly/learners/library.py:32-99` | `default_library` | the three candidates and their fixed settings |
| `src/cleverly/learners/super_learner.py:181-300` | `SuperLearner` | `library`, `meta_learner`, `n_folds` (10 unless set), `clip`, `random_state` |
| `src/cleverly/learners/screeners.py:1-22` | module docstring | the outcome screen with the treatment held fixed; `min_retain` default `min(ceil(n_eff/20), p)` |
| `src/cleverly/methods.py:497-503` | `ModelSpec.screen_treatment`, `min_retain` | the user-facing switch |
| `src/cleverly/plotting/_diagnostics.py:783-863` | `plotting.learners` | draws risk and weight per candidate for a fitted result, one row per nuisance |
| `docs/technical-reference/nuisance-learners.md` | "The default learner", "Super Learner", "What the oracle result covers", "The default library", "What the checks do not establish" | the owning page for every claim about the ensemble; the page links it rather than copying |
| `docs/user-guide/methods-learners.md` | "Learner choices", "Count the model fits before a long run" | the user-guide text the tutorial complements (`planned_fits`) |
| `reviews/notebook-review/learner-experiment.md` | n = 3000 table | on this law, an untuned `HistGradientBoostingClassifier` treatment model gives SE/SD 1.7 and 99% coverage; regularized boosting and logits are near nominal. Context for the library choice, not quoted as a property of the method |
| `docs/development/example-notebooks.md` | outline, code-cell rules, refit cells, sensitivity table, "Which checks a page runs", method evidence | the page contract |

Timing measured on this container (4 vCPU, one thread per fit, `navigation_data`, seed 7 and 11):

| fit | seconds |
| --- | --- |
| default learners (no `ModelSpec`), n = 1000, `CrossFitting(n_folds=5)` | 40 |
| one default candidate fit at n = 800: boosting 0.11, forest 0.37, lasso 0.04 to 0.08 | the forest dominates |
| declared 3-candidate ensembles (below), n = 1000, 5 outer folds, 5 inner folds | 11.7 |

The default fit cannot run in the fast tier, whose non-refit cells must stay under 60 seconds
(`example-notebooks.md`, code-cell rules). That decides section 3.2.

## 1. Scope

Ships, in one cleverly-tmle PR:

1. `docs/examples/learner-choice.ipynb` (new tutorial) and its callback
   `tests/unit/tutorial_semantics/learner_choice.py`.
2. A declared slow-cell rule in the shared notebook test infrastructure, so a tutorial can show an
   expensive fit (the default library) in the slow tier only (section 3.2).
3. A warning fix in `default_library`: on scikit-learn 1.8+, the lasso candidate's
   `LogisticRegressionCV(penalty="l1")` emits three `FutureWarning`s per fit (`penalty` deprecated,
   `l1_ratios` default changing, legacy attributes), 90 lines on a 5-fold default fit. Replace with
   `l1_ratios=(1.0,)` and `use_legacy_attributes=False`, the form `tests/unit/test_ctmle_candidate_sequences.py:788-797`
   already uses under the same `scikit-learn>=1.8` floor. Same estimator, so result-neutral; a unit
   test pins equal predictions to the old form and no warning.
4. Index, contributor table and docs-map entries (section 7).

Refused or out of scope: no new estimator, option or study. No registered study (the page gets a
page probe, section 5). EC-22's C-TMLE selection figure belongs to the collaborative-tmle row.

## 2. Theory

The page estimates the ATE of `navigation_data` with cross-fitted TMLE, the estimand and method of
`point-treatment-tmle` and `cross-fitting`. What changes is only the nuisance learners. Claims the
page makes, each borrowed from its owner:

- The interval needs both models to be estimated well enough (the product-rate condition) and
  overlap; out-of-fold predictions remove the Donsker condition (`cv-tmle.md#what-this-solves`).
- The Super Learner picks simplex weights by cross-validated risk; the oracle result holds
  asymptotically for squared error (Polley 2010, Thm 1); the log-likelihood form is attributed but
  unread (`nuisance-learners.md#what-the-oracle-result-covers`). The page says "in large samples,
  about as well as the best blend of the candidates" for the outcome model, and links the page for
  the treatment model's caveat. No claim that the ensemble is consistent unless a candidate is.
- The covariate screen keeps the treatment-model covariates that predict the outcome with the
  treatment held fixed; it drops covariates that predict only treatment or nothing. It is a
  selection step inside each training set; no registered study covers its interval (state as a
  gap).
- No linear-remainder question: no new estimator.

## 3. Code and page

### 3.1 The page outline (stem `learner-choice`)

Title: "Choosing the prediction models: Super Learner ensembles in TMLE". Section of the index:
"One treatment, other designs", after `cross-fitting`. Data: `navigation_data(n=1_000, seed=S)` (S
chosen once at execution; 1,000 rows keeps the slow default fit near 40 s).

| landmark | cell ids | content |
| --- | --- | --- |
| At a glance | `title` | question (which models to put inside the fit), answer: the declared ensemble's ATE and interval beside the default's, the truth; the one caveat: no learner choice fixes confounding, and the interval needs both models accurate enough |
| The question | `plan` | the navigation ATE in two sentences (link `point-treatment-tmle.ipynb`); TMLE fits two prediction models; the page asks which to use |
| The data | `setup`, `data` | imports, version; 1,000 discharges, columns, truth |
| Why a simple comparison misleads | `association` | naive difference vs truth, short |
| Set up the analysis | `protocol`, `identify` | `navigation_protocol()` unchanged, `PointTreatment`, `ATE(reference=0)`; short readings linking the point-treatment page for the conditions |
| Count the work before you fit | `plan-fits` | `default_library("classification")` names; `effect.planned_fits(cross_fitting=CrossFitting(n_folds=5), random_state=S)`: total fits and candidate fits, by candidate |
| The default ensemble | `default-fit` (declared slow) | `effect.estimate(method=TMLEMethod(cross_fitting=CrossFitting(n_folds=5), targeting=Targeting(q_bounds=(0, 1)), runtime=Runtime(random_state=S, n_jobs=1)))` with no `ModelSpec`; prints the estimate row and the ensemble weights per model (from `diagnostics.nuisance_models()`) |
| A smaller ensemble you choose | `declared-fit` | two `SuperLearner`s of three candidates each, each with a reason: outcome = main-terms linear, additive splines with ridge, shallow regularized boosting (`max_depth=2`, `learning_rate=0.05`, `l2_regularization=1.0`); treatment = main-terms logistic, splines with logistic, the same shallow booster (classifier). `n_folds=3` inner, `clip=(0, 1)` on the outcome, seeds set. Prints estimate, SE, interval, truth |
| What the weights and risks say | `weights` | per model and candidate: cross-validated risk and weight (`learner_risks`, `learner_weights` of each `NuisanceModelReport`), printed, and `plotting.learners(declared)` beside it; the same table for the default fit stays in the slow cell. Reading: which candidate carries each model, that a zero weight is not "useless", and that risks compare candidates on one model only |
| Check the fit | `assessment` | overlap and calibration of the declared fit's treatment model, outcome R^2, the nuisance and score-equation readings, as `cross-fitting` prints them |
| What if a confounder is missing? | `sensitivity` | `robustness_value()` on the declared fit; link `point-treatment-tmle.ipynb` for benchmarks (the sensitivity-table rule for a page that refits another page's law, estimand and method) |
| What we can and can't conclude | `interpret` | answer; the default vs declared comparison read through the probe (section 5); one simulated draw |
| Go deeper | `go-deeper` | |
| Many recorded characteristics | `screening` | 40 added columns of pure noise (`numpy` normal draws, seeded; the truth is unchanged because they enter neither equation). Cheap learners here, because the declared ensembles on 44 columns took 62 s (splines on 44 columns): outcome = the shallow booster, treatment = main-terms logistic. Fits on all 44 without and with `ModelSpec(screen_treatment=True, min_retain=4)`, plus `screen_by_outcome` on all rows to print the columns a screen keeps (the result records no per-fold kept set). Prints the kept columns, the two estimates and SEs. Reading: the default floor `min(ceil(n_eff/20), p)` = 44 here keeps every column (measured: identical estimate), so the page sets `min_retain`; the screen keeps what predicts the outcome with the offer held fixed; a confounder it drops leaves the estimate consistent only through the outcome model, and the interval then needs that model's error to shrink faster than $1/\sqrt{n}$ (`point-treatment-tmle.md#covariate-screening`, linked); it cannot see an unrecorded confounder |
| One model instead of a blend | `discrete` | `meta_learner="discrete"` on both ensembles: which candidate it picks and the estimate. Reading: the discrete choice is the candidate with the smallest cross-validated risk |
| Try to break the result | `refutation` (refit cell) | `refute(declared, tests=("placebo", "random_common_cause", "subset"), n_replicates=5)`, as `cross-fitting` does; descriptive verdicts |
| How we know the method works | `method-evidence` | table (below); gap sentences; probe sentence |
| Where to go next | `where-next` | `cross-fitting.ipynb`, `collaborative-tmle.ipynb`, nuisance-learners reference, methods-learners guide |

Method-evidence table: estimate rows link
[stacked point-treatment CV-TMLE](method-evidence/stacked-point-treatment-cv-tmle.md) (this law at
500 rows, overfit tree) and the [few-cluster default library](method-evidence/few-cluster-adaptive-learners.md)
study (the default library, but on clustered laws); refutation links refuter-calibration-point.
Gap: no registered study covers the declared ensembles, the default library on unclustered data, or
the screen's interval. The probe of section 5 checks the page's readings only.

Word budget: 2,000 on the main path; screening, discrete and refutation sit under Go deeper. The
default-fit reading carries the timing lesson in words; no cell prints wall-clock time (it would
fail the output comparison).

### 3.2 Declared slow cells (shared infrastructure)

`tests/unit/tutorial_semantics/__init__.py:_classify` (line 440) derives refit cells from
`REFIT_CALLS` only. Add one rule: a callback module may define `SLOW_CELLS`, a mapping from a code
cell id to the reason (the measured cost). `_classify` treats each named cell as a refit cell with
reason `declared slow: <reason>`, so the fast gate compiles and skips it, the slow gate runs it, and
names it binds propagate exactly as for a refutation cell. `REFIT_CELLS` must list it (the existing
pin test then covers it).

Tests in `tests/unit/test_documentation_runtime.py`:

- every `SLOW_CELLS` key is a code cell of its notebook;
- no key is already a refit cell by `REFIT_CALLS` (the declaration would be dead);
- a mutation control: a synthetic notebook with one declared cell, where `refit_cells` returns it
  and a later reader of its name, and returns neither without the declaration.

Doc: `docs/development/example-notebooks.md`, "Refit cells and the slow tier": one paragraph for
`SLOW_CELLS`, limited to a fit whose cost the page is about (the default learner library), with the
5-minute slow-tier budget unchanged. The tutorial_semantics package docstring gets the same rule.

Why not lower the cost instead: the forest candidate dominates (0.37 s of 0.5 s per fit), and the
lesson is the default library as shipped. Fewer outer folds (5) is the only concession, stated in
the reading, and the declared ensemble uses the same folds so the two compare like with like.

### 3.3 `default_library` warning fix

`src/cleverly/learners/library.py:66-79`: `LogisticRegressionCV(Cs=..., cv=5, l1_ratios=(1.0,),
solver="saga", scoring="neg_log_loss", max_iter=2000, use_legacy_attributes=False,
random_state=random_state)`. Nothing in `src/` reads the lasso's fitted `C_` or `penalty` through
the library (the `_mechanism_fit` record sees the `SuperLearner`, kind "other"). Test in
`tests/unit/test_learners.py::TestLibrary`: with warnings as errors, the classification library's
lasso fits without a `FutureWarning`, and its predicted probabilities equal those of the old
`penalty="l1"` form to `rtol=1e-10` on a small seeded draw (the old form under
`pytest.warns(FutureWarning)` so the test survives sklearn 1.10 by skipping the old form when it
raises `TypeError`). `nuisance-learners.md` "The default library" row text says "an L1 penalty":
unchanged.

## 4. Tests

The callback (`learner_choice.py`) asserts, in `check`:

- protocol recorded (`assert_protocol_recorded`), unchanged fields;
- the planned-fit counts printed equal `effect.planned_fits(...)` and the arithmetic in the reading
  (2 models x 5 folds = 10 fits; 3 candidates x (3 + 1) or x (5 + 1) candidate fits per model);
- the declared fit's interval covers the truth if the reading says so; weights sum to one per model;
  the candidate the reading names as carrying each model has the largest weight;
- the screening fit kept the four program columns in every fold and the counts the reading quotes
  (nonzero witness: the screened run keeps strictly fewer than 44 columns, so a no-op screen fails);
- the discrete fit puts weight 1 on the lowest-risk candidate of each model;
- probe numbers in `UNPRINTED_DECIMALS` asserted against the committed probe summary.

`check_refits`: the default fit's weights sum to one per model, the refutation rows exist with
`descriptive` verdicts, and any relation the default-fit reading states.

Infrastructure tests: section 3.2. Library test: section 3.3.

## 5. The page probe (not a registered study)

`reviews/notebook-review/probes/learner-choice/sweep.py`: 200 draws of `navigation_data(n=1000)`,
seeds 9000..9199. Per draw: the default fit and the declared fit exactly as the page configures
them (5 outer folds), recording psi, SE, interval, covers, each model's weights, the smallest
fitted probability. `summarize.py` writes `summary.log`: bias (MC SE), SE/SD, coverage (MC SE) per
fit, the share of draws where the default fit's interval is wider, the mean weights. Cost: about
45 s per draw on one core, 2.5 CPU-h; run on 3 processes in the background (about 1 h).

Pass probability is not a gate: the probe checks readings. A reading may say "in 200 draws the
default fit's interval covered X%" only from `summary.log`. If either fit's coverage MC interval
excludes 0.95, the reading names the measured under- or over-coverage rather than calling a miss
sampling noise (code-cell rule on intervals that miss).

## 6. Plots and assessment

No new estimator, engine, target or option. Plots drawn: `plotting.learners` on the declared fit
(EC-13/EC-22 for the Super Learner), `plotting.overlap` in "Check the fit". Every figure pairs with
printed values. Refutation and sensitivity as section 3.1; the sensitivity choice follows the
table row for a point-treatment TMLE page that refits another page's law, estimand and method. No
sweep kind or plot-matrix entry changes.

## 7. Docs

- `docs/examples/index.md`: a row in "Find the example for your problem" (choosing the prediction
  models), a row in "The methods behind each example" (nuisance learners reference), and the
  toctree "One treatment, other designs".
- `docs/development/example-notebooks.md`: the "Nuisance learners" row of "Worked examples by
  method family" gains `learner-choice`; the slow-cell paragraph (3.2).
- `docs/user-guide/methods-learners.md` "Learner choices": one link to the tutorial.
- `docs/technical-reference/nuisance-learners.md`: no claim changes; link from "What the checks do
  not establish" is optional, skip unless docs-impact lists it.
- `tests/docs_map.py`: the new notebook falls under the existing `docs/examples/` area; check.
- Roadmap: X122 is a docs-tier row in `docs/roadmap.md`; part (e) does not deliver the row, so the
  roadmap entry stays; edit only if it lists parts.
- `python -m tests.prose` on the new notebook and touched pages, ledger update.

## 8. Order of work

1. Library warning fix and its test. 2. Slow-cell rule and its tests. 3. Probe script, start it in
the background. 4. Notebook and callback, execute. 5. Readings from stored outputs and the probe.
6. Reader review, prose, docs, docs-impact. 7. Implementation review. 8. PR when CI has a slot.

No dependency on other rows. X121 owns `conditional-effects`, X118-X120 the other notebooks; this
page touches no other notebook.

## 9. Open questions

1. Slow-cell rule vs stored output only. Recommend the rule: a static-only page (TWINS) checks only
   stored outputs, which would leave the declared fit and screening unexecuted in CI.
2. n = 1,000 rather than the program's usual 3,000. Recommend 1,000: at 3,000 the default fit
   costs about 2.5 minutes alone, over half the slow-tier budget.
3. Five outer folds for the default fit rather than ten. Recommend five, stated in the reading and
   shared with the declared fit; the fold count is a separate setting from the learners.
