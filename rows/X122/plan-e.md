# X122 part (e) plan: a tutorial on choosing learners

Rev 3, 2026-11-26 (revs 1 and 2 in git history). cleverly-tmle base `f1b5596c` (main). Finding
EC-13 (`reviews/ex-coverage.md`), with EC-22's `plotting.learners` figure for a Super Learner.

## Revisions

Rev 2 resolved `plan-e-review.md` (B1, B2, M1 to M4, m1 to m4, n1: all adopted; see git). Rev 3
resolves `plan-e-review-2.md` and rewrites the body so every section states the current design.

| finding | resolution |
| --- | --- |
| R1 (blocker) | The screening fits use the shallow booster for both models, so the unscreened offer model can use the curved confounders and the screen's drop is a real contrast. 20 noise columns (not 40) keep the cell at 14 s. The reading has two declared branches, chosen from the probe (section 5) |
| R2 | Body rewritten; "linear" added in section 2 |
| R3 | No timing claim from this container. The default fit's cost is read from the printed `planned_fits` counts and the user guide's "30 to 120 seconds per fit" (methods-learners, linked); At a glance and `interpret` promise no default TMLE estimate |
| R4 | The index row says the screen "can drop" confounders whose link is curved. The callback asserts the exact kept columns the reading names; the reading says which columns the lasso kept and which the floor added if any, that the fit screens each training set (sets can differ from the printed one), that the default floor keeps all 24, and the reference's validity conditions; `interpret` repeats the caveat |
| R5 | Measured fast-tier compute 39 s single process with the booster screening (setup 1.4, data 0.3, declared 7.1, weights 0.2, default ensembles 8.4, screening 14.0, discrete 7.9). No default-floor fit: `default_min_retain` equal to 24 replaces it |
| m1 | Whole-sample default ensembles: `SuperLearner(task=..., n_folds=5, clip=(0, 1)` for the outcome, `random_state=52)`, as `resolve_learner` builds them |
| m2 | The callback compares the notebook's learners with the probe's `CONFIG` through `get_params`; the probe records the paired screened-minus-unscreened difference and how often each program column is kept |
| n1 | The library test asserts the recorded `C` |

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| `src/cleverly/learners/library.py:32-99` | `default_library` | the three candidates and their fixed settings |
| `src/cleverly/learners/super_learner.py:181-300`, `resolve_learner` | `SuperLearner` | `library`, `meta_learner`, `n_folds` (10 unless set), `clip`, `random_state`; the empty slot builds `n_folds=learner_folds` (5) and `clip=(0, 1)` |
| `src/cleverly/learners/screeners.py:1-22, 409-` | `screen_by_outcome` | a linear lasso of the outcome residual on covariate residuals (and covariate-by-offer products) with the offer held fixed; `min_retain` default `min(ceil(n_eff/20), p)` |
| `src/cleverly/datasets/synthetic.py:696-733`, `nonlinear_dgp` | the law | `medication_burden` (W3) and `age` (W4) reach the score only through `tanh(W3 W4)` and `tanh(abs(W4))`, curved terms a straight line misses; both drive the offer |
| `docs/technical-reference/point-treatment-tmle.md#covariate-screening` | owner page | a dropped confounder leaves the estimate consistent only through the outcome model, and the interval then needs that model's error to shrink faster than $1/\sqrt{n}$ |
| `docs/technical-reference/nuisance-learners.md` | default learner, Super Learner, oracle result, default library | owner of every ensemble claim; linked, not copied |
| `docs/user-guide/methods-learners.md` | "Learner choices", "Count the model fits before a long run" | `planned_fits`; 30 to 120 seconds per default fit |
| `reviews/notebook-review/learner-experiment.md` | n = 3000 table | context for the shallow booster (an untuned booster overfits the offer probabilities on this law); not quoted |
| `docs/development/example-notebooks.md`, `writing-for-readers.md` | the page contract, reader review | |

## 1. Scope

One cleverly-tmle PR:

1. `docs/examples/learner-choice.ipynb` and `tests/unit/tutorial_semantics/learner_choice.py`.
2. The `default_library` warning fix and the `describe_mechanism` fix it needs (3.2), with tests.
   A code change in a docs PR is an exception to scope.md's routing (X124 is closed); the page needs
   it, or 36 warning lines print under its default-ensemble cell, and Eric (11-26) asked to combine
   natural groups. The PR body says so.
3. The probe `reviews/notebook-review/probes/learner-choice/` (sweep, summary).
4. Index, contributor table, docs README counts, docs map (section 7).

No shared notebook-test infrastructure changes. No estimator, option or registered study.

## 2. Theory

The page estimates the ATE of `navigation_data` with cross-fitted TMLE, the estimand and method of
`point-treatment-tmle` and `cross-fitting`; only the learners change. Claims, each borrowed from its
owner and linked:

- The interval needs overlap and both models accurate enough (product rate); out-of-fold
  predictions remove the complexity condition (`cv-tmle.md#what-this-solves`).
- The Super Learner picks non-negative weights summing to one by cross-validated risk. For the
  outcome model (squared error) it does about as well in large samples as the best blend of its
  candidates (Polley 2010); the log-loss version for the offer model rests on a source the project
  has not read (`nuisance-learners.md#what-the-oracle-result-covers`). A blend is no better than
  its candidates allow.
- The covariate screen is a linear lasso of the score on the columns, with the offer held fixed.
  It keeps columns with a straight-line link to the score, so it can drop a confounder whose link
  is curved. A dropped confounder leaves the estimate consistent only through the outcome model,
  and the interval then needs that model's error to shrink faster than $1/\sqrt{n}$, which a
  flexible model need not give (`point-treatment-tmle.md#covariate-screening`). It cannot see an
  unrecorded confounder. No registered study covers its interval.

## 3. Code and page

### 3.1 The page (stem `learner-choice`)

Title "Choosing the prediction models: Super Learner ensembles in TMLE"; index section "One
treatment, other designs" after `cross-fitting`. Data `navigation_data(n=1_000, seed=52)`.

| landmark | cell ids | content |
| --- | --- | --- |
| At a glance | `title` | the question (which models go inside the fit), the declared ensembles' ATE, interval and truth, and the screening caveat |
| The question | `plan` | navigation ATE (link `point-treatment-tmle.ipynb`); TMLE's two models; which to use |
| The data | `setup`, `data` | 1,000 discharges, columns, truth |
| Why a simple comparison misleads | `association` | naive difference vs truth |
| Set up the analysis | `protocol`, `identify` | `navigation_protocol()` unchanged |
| Count the work before you fit | `plan-fits` | `default_library` names; `effect.planned_fits(method=default_method)`, 5 outer folds: 10 model fits, 180 candidate fits; the reading uses the user guide's 30 to 120 seconds |
| A smaller ensemble you choose | `declared-fit` | outcome: linear, additive splines with ridge, shallow booster; offer: logistic, splines with logistic, shallow booster; 3 inner folds; outcome clipped to 0 to 1; seeds; 5 outer folds. Estimate, interval, truth, candidate fits (120) |
| What the weights and risks say | `weights` | per model and candidate: cross-validated risk and weight, averaged over the 5 outer folds; `plotting.learners(declared)` |
| What the default ensemble does | `default-fit` | default ensembles fitted once on every row per model (as one outer fold of the default fit would); each candidate's risk and weight |
| When screening drops a confounder | `screening` | 20 seeded noise columns (truth unchanged); one shallow booster per model on all 24 columns, without and with `screen_treatment=True, min_retain=4`; `screen_by_outcome` on all rows prints the kept columns; `default_min_retain` shows the default floor keeps all 24. Reading branches from the probe: (a) if screening moves the estimate away from the truth on average, say so with the measured shift; (b) if the paired difference is centred near zero, say the drop did not bias these fits because the boosted outcome model follows the curved terms, so validity then rests on that model alone. Either way the conditions of section 2 |
| Check the fit | `assessment` | overlap, calibration, outcome R^2, nuisance and score-equation readings for the declared fit; overlap figure |
| What if a confounder is missing? | `sensitivity` | `robustness_value()`; benchmarks on `point-treatment-tmle.ipynb` |
| What we can and can't conclude | `interpret` | answer, the screening caveat, one simulated draw |
| Go deeper | `go-deeper` | |
| Try to break the result | `refutation` (refit cell) | placebo, random_common_cause, subset, 5 replicates; descriptive |
| How we know the method works | `method-evidence` | stacked point-treatment CV-TMLE (this law at 500 rows, overfit tree); few-cluster default library (default library on clustered laws); refuter-calibration-point. Gaps: the declared ensembles, the default library on unclustered data, the screen's interval. Probe sentence |
| One model instead of a blend | `discrete` | `meta_learner="discrete"`; estimate; fold-averaged weights read as the share of the 5 folds that picked each candidate |
| Where to go next | `where-next` | cross-fitting, collaborative-tmle, nuisance-learners, methods-learners |

Budgets: fast tier 39 s measured (limit 60). Slow tier: refutation only, about 15 refits of a 7 s
fit, under 2 minutes (limit 5). No cell prints wall-clock time.

### 3.2 Library fix

`library.py`: the lasso's `LogisticRegressionCV` uses `l1_ratios=(1.0,)` and
`use_legacy_attributes=False` in place of `penalty="l1"` (both exist at the `scikit-learn>=1.8`
floor). `_mechanism_fit.py:189-193`: read `np.ravel(C_)[0]`, which accepts the legacy array and the
new scalar. Tests in `tests/unit/test_learners.py::TestLibrary`: no `FutureWarning`; equal
predictions to the old form (`rtol=1e-10`); the default lasso as a standalone cross-fitted
treatment learner fits; `describe_mechanism` records `C` under both layouts. Mutation control: with
the old indexing the standalone and scalar-layout tests fail (checked). Study manifests record
Python module hashes without gating them, so no provenance row; the equal-prediction test is the
neutrality witness.

## 4. Callback (`learner_choice.py`)

`check`:
- protocol recorded and unchanged;
- printed planned counts equal `planned_fits` and the reading's arithmetic;
- declared interval relation to the truth as narrated; weights sum to one per model; the candidate
  the reading names carries the largest weight;
- default ensembles: weights sum to one; the named carriers;
- screening: the printed kept set equals `screen_by_outcome` on the same arrays and the set the
  reading names; fewer than 24 columns; `default_min_retain(...) == 24`;
- discrete: each fold-averaged weight is a multiple of 1/5;
- the notebook's learners' `get_params` equal the probe `CONFIG`;
- probe numbers in `UNPRINTED_DECIMALS`, asserted against `summary.log`.

`check_refits`: refutation rows present, verdicts `descriptive`.

## 5. Probe (not a registered study)

`sweep.py 9000 200 3`: per draw the declared, discrete, unscreened and screened fits as the page
configures them; psi, SE, covers, share at the cap, smallest probability; fold-averaged weights and
the top candidate; the kept set and whether each program column is kept; the paired
screened-minus-unscreened difference. About 31 s per draw. `summarize.py` writes `summary.log`:
per fit bias (MC SE), SE/SD, coverage (MC SE); keep rates per program column; mean and spread of
the paired difference; how often each candidate is the top one. A reading quotes repeated-draw
numbers only from `summary.log`; a coverage interval that excludes 0.95 is named as measured
under- or over-coverage.

## 6. Plots and assessment

No new estimator or option. `plotting.learners` (declared fit) and `plotting.overlap`, each with
printed values. Refutation and sensitivity as 3.1, per the sensitivity table row for a page that
refits another page's law, estimand and method.

## 7. Docs

- `docs/examples/index.md`: counts at lines 7-8; find-your-problem row (mistake: a screen that
  picks the offer model's columns by a straight-line fit to the score can drop real confounders
  whose link to the score is curved); methods row (nuisance learners reference); toctree.
- `docs/README.md:18,38` counts.
- `docs/development/example-notebooks.md`: "Nuisance learners" row gains `learner-choice`.
- `docs/user-guide/methods-learners.md` "Learner choices": a link to the tutorial.
- `tests/docs_map.py`: `EX + "learner-choice.ipynb"` in the "nuisance learners" area's `see`.
- Prose report and ledger; `nox -s docs`; docs-impact.

## 8. Order of work

1. Library fix and tests (done on the branch). 2. Probe running. 3. Notebook and callback, execute.
4. Readings from stored outputs and `summary.log`. 5. Reader review, prose, docs, docs-impact.
6. Implementation review. 7. PR when CI has a slot.

## 9. Open questions

1. n = 1,000: kept (review agreed). 2. Five outer folds: kept, stated in the reading. 3. The
   slow-cell rule: dropped (rev 2).
