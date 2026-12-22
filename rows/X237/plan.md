# X237 plan: read the width of an in-sample fit

Rev 2, 2026-12-22

Code is cited at cleverly-tmle main `4940e26b`. The finding is EFA-054 ([scope](scope.md)).

## 0. Sources and evidence read

| source | what it gives |
| --- | --- |
| Cattaneo, Jansson and Newey, *Inference in Linear Regression Models with Many Covariates and Heteroskedasticity*, arXiv 1507.02493v2 | Theorem 1: OLS stays normal when the covariate count `K` is a fraction of `n`. Theorem 2: the homoskedastic variance needs its degrees-of-freedom correction there. Theorem 3 and the text after it: the uncorrected Eicker-White variance is asymptotically downward biased unless `K/n → 0`. Table 1, heteroskedastic model: the uncorrected HC0 interval covers .945 at `K/n` = .001 and .885 at .101 |
| Cattaneo, Jansson and Ma, *Two-Step Estimation and Inference with Possibly Many Included Covariates*, arXiv 1807.10100 | Theorem 1: a two-step estimator with a `k`-covariate first step with `k = O(√n)` has a bias `B = O_P(k/n)`, first order once `k` is of order `√n` |
| EFA-054, its study report and its independent challenge (linked in [scope](scope.md)) | the four direct alarms, and the 25-covariate cell at 93.99% in 20,000 fresh draws |
| Pilots [1](pilot/pilot1.txt), [2](pilot/pilot2.txt), [3](pilot/pilot3.txt) and [4](pilot/pilot4.txt), 1,000 draws a cell on `4940e26b`, fresh seeds | the finding on main, and what governs it |
| [Pilot 5](pilot/pilot5.txt), 2,000 draws a cell | the rule of section 2 at its limit, on the routes review 1 broke |
| [Plan review 1](plan-review.md) and its [scripts](pilot/review1) | cluster-randomized, rare-arm and learned-rule failures inside a single `d/n` limit |

Only the arXiv versions were read. The docs review checks the published locators, or cites arXiv.

**On current main.** The audited fit (unbounded continuous, 500 rows, 250 covariates) still covers
.750. It now reads experimental, because X185 made undeclared bounds a reason, but the reason does not
name the width. The defect is live on binary outcomes: 500 rows and 125 covariates cover .858 with
SE/SD .745, and all 1,000 intervals are supported.

`d` is the number of columns the learner fits besides the intercept, `m` the effective number of rows
it fits them to. "Prior" is the empirical arm share, "logit" a logistic regression on every covariate.

| pilot cell | columns / rows | coverage (MCSE about .007 to .015) | SE/SD |
| --- | --- | --- | --- |
| OLS, isotropic, prior, 500 rows | 5, 25, 125, 250 covariates | .963, .945, .848, .659 | 1.01, .98, .74, .49 |
| logistic, prior, 500 rows | 5, 25, 50, 125 | .940, .941, .925, .858 | .98, .98, .91, .75 |
| logistic, prior, ratio .025 | 1,000 and 4,000 rows | .949, .937 | .97, .96 |
| logistic, prior, ratio .05 | 1,000 and 4,000 rows | .940, .933 | .96, .91 |
| both logistic, confounded, ratio .025 | 1,000, 4,000, 8,000 rows | .950, .945, .943 | 1.00, 1.01, .97 |
| same, outcome model misspecified, ratio .02 | 2,000, 8,000 rows | .955, .951 | 1.01, .98 |
| outcome risk about 5%, prior, 2,000 rows | 10, 25, 50 | .958, .958, .952 | 1.02, 1.03, 1.00 |
| squares and products of 9 covariates, 500 rows | 54 columns | .902 | .87 |
| weights with effective size about .53 n, 1,000 rows | 20, 50, 100 | .946, .932, .899 | .94, .89, .81 |
| 60% of outcomes observed, 1,000 rows | 20, 100 | .949, .888 | .99, .82 |
| 50 clusters of 20, treated by row, covariates by row | 25, 50 | .945, .941 | 1.01, .97 |
| 50 clusters of 20, treated by row, covariates by cluster | 2, 5, 10, 25 | .943 to .954 | .99 to 1.06 |
| 60 clusters of 20, **treated by cluster**, covariates by cluster | 2, 5, 10 | .953, .941, **.896** | .99, .95, .82 |
| lasso, sparse signal, 500 rows | 250 | .952 | 1.00 |
| cross-fitted, 1,000 rows | 100, 250 | .952, .959 | .99, 1.00 |
| constant outcome model, logistic mechanism, 4,000 rows | 200 | .947 | .99 |

Review 1 adds two failures that a limit on `d` over all rows would call supported:

| cell | columns over all rows | coverage | cause |
| --- | --- | --- | --- |
| treatment-by-covariate products, 39 covariates, 4,000 rows, 5% treated | .0198 | .912, SE/SD .85 | the treated arm fits its own 40 columns to 200 rows |
| in-sample learned rule, 19 covariates, 2,000 rows (`T43`) | .0195 | **.589**, bias +1.85 SD | the rule is chosen and scored on the same rows |

## 1. Scope

**Ships (Part A, point treatments)**

1. A width condition on the in-sample outcome regression of every point fit. When it has more than .02
   columns per effective unit (section 2), the intervals read experimental and say why.
2. A stricter condition for in-sample learned rules (`T43`, `T57.in_sample`): supported only up to the
   size their own studies ran. Their label is wrong on main today, so it is fixed in this row.
3. The reasons in every place a support reason already goes: both summaries, exported rows, the
   assessment and the plots. The advice depends on the outcome scale, so an unbounded outcome is not
   sent to a cross-fit that cleverly refuses.
4. A registered study, `in-sample-design-width`, at the limit and well past it.
5. The docs, the quickstart's in-sample advice included.

**Part B, longitudinal in-sample fits.** They have the same problem: `LTMLE` with two nodes, 1,000
rows and 100 covariates covers .787 (SE/SD .67), and 25 covariates .933. The loss is larger than the
point formula gives, because the node regressions compound and few rows follow a regimen. Part B stays
in this row, with its own derivation, pilot and plan revision, after Part A. Part A does not wait.

**Does not change:** any estimate, standard error, interval, reference or status, cross-fitted fits,
and the point estimate's own support.

**Out of scope:** a corrected in-sample variance. HC3-type corrections are shown for linear
regression, not for a targeted estimator with a fitted mechanism. Cross-fitting is the established
remedy and works in the pilots.

## 2. Theory

**Why it fails.** The in-sample remainder vanishes for a Donsker class. `nuisance_class`
(`_support.py:1487`) reads a linear or GLM class as Donsker because its dimension is *fixed*
(docstring, `:1507`). That is a statement about `d` against the sample, and nothing checks it today.

**The size of the loss.** Take OLS of `Y` on `(A, W)` with an intercept, constant error variance, a
constant effect and `A` randomized with a constant fitted mechanism. The targeted ATE is the OLS
coefficient of `A`.

- Partialling `W` out of `A` leaves about `m - d` degrees of freedom, so the variance of the
  coefficient grows by about `1/(1 - d/m)`.
- The influence curve reads the training residuals, whose mean square shrinks by `1 - d/m`.
- So `SE/SD ≈ 1 - d/m`, and a nominal 95% interval covers `2Φ(1.96(1 - d/m)) - 1`.

| d/m | .01 | .02 | .025 | .05 | .10 | .25 | .50 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| coverage | .948 | .945 | .944 | .937 | .922 | .858 | .673 |

The formula has no fitted constant. It gives .858 and .673 where the OLS pilot reads .848 and .659 and
the logistic one .858, and .937 against the audit's .9399 at 25 covariates.

**What it assumes.** Constant error variance, additive terms, independent units, and a treatment
independent of the covariates. It is a guide to scale, not a bound: under heteroskedasticity the cited
Table 1 shows a larger loss (.885 at .101, against .922). At .02 the heteroskedastic pilots, where
the treatment probability also depends on the covariates, show none (.957 and .960). The study gates
that case.

**The limit, .02.** It is the largest two-decimal ratio at which the formula loses at most half a
percentage point of coverage (.0218 exactly). It is a tolerance, not a theorem, and the docs say so. It
comes from the formula, not from where a pilot cell failed. A limit of .05 would keep the audit's
25-covariate cell supported, whose shortfall was confirmed on 20,000 fresh draws.

**The effective units `m`.**

| fit | `m` |
| --- | --- |
| independent rows | the Kish size `(Σw)²/Σw²` of the rows the regression is fitted on: observed outcomes only |
| clusters, treatment varies within some cluster | the same row count. The pilots show no loss beyond it |
| clusters, treatment constant within every cluster | the Kish size of the cluster weights. 60 clusters and 11 columns give `1 - 11/60 = .82`, the pilot's SE/SD |
| `outcome_by_arm=True`, or a basis with a product of the treatment and a covariate | also the smallest arm's `m`, against the columns that vary within an arm. The larger of the two ratios counts |

At the limit counted this way, pilot 5 covers .947 (200 clusters treated whole, 4 columns), .952 and
.949 (products, 5% and 10% treated) and .947 (additive, 5% treated).

**The columns `d`.** Encoded covariates and treatment columns, after a fixed basis is expanded. The
pilot with 9 covariates and 54 columns covers .902, so counting covariates would miss it.

**What a study already ran.** A row stays supported past .02 when the fit has no more columns and no
fewer units, of the same kind, than a licensing cell that passed. Both bounds are needed: a ratio
alone, taken from 3 columns on 40 clusters, would let 15 columns through on 200. `T12` gets 3 columns
and the smallest Kish count its cluster-randomized cells drew.

**Mechanisms are not counted.** The argument is about outcome residuals. A 200-column mechanism with a
constant outcome model covers .947 (SE/SD .99), and review 1 reads .948 at 100 columns on 1,000 rows. A
wide mechanism spreads the weights, which the standard error and the sparse-arm floor already read. The
study gates a mechanism-only cell. The reduced regressions of `DRTMLE` and `AdaptiveIPTW` have one
column, and `AdaptiveIPTW` fits no outcome model on the covariates, so it takes no condition.

**Learned rules.** Choosing the rule and scoring it on the same rows biases the value upward, and the
formula says nothing about bias. No limit follows from theory here, so the .02 allowance does not
apply. The label holds only for fits with no more columns and no fewer rows than the licensing cells:
6 columns (every pairwise product of `A, W1, W2`) on 2,000 rows for `T43`. The same comparison is read
from its own study for `T57.in_sample`.

**The bias term at a fixed ratio.** Cattaneo, Jansson and Ma's theorem needs `k = O(√n)`, so it does
not cover `d = .02 m` as `n` grows. The claim there rests on the measured sizes. The pilots show at most
.06 SD at 8,000 rows and ratio .02 to .025, with the outcome model right or wrong. The study repeats
this at 1,000, 4,000 and 8,000 rows, and the row's limits name 8,000 as the largest size measured.

**The nuisance standard.** The rule is a condition of the estimator's theorem, which
[the standard](../../guide/science.md#the-nuisance-standard) allows: the dimension of the class. It
reads the class, its fixed basis and a declared width, and no penalty, coefficient or performance. A
lasso with 250 columns reads experimental even though the sparse pilot covers .952, and the reason says that the count is of columns offered, not selected.

**Linear-remainder check.** Not applicable: no estimator or interval changes.

## 3. Code

The pattern is the truncation condition (X182-F5): a `Refusal` on the classification, recomputed by
`classify`, with an opening text that identifies it.

| file | change |
| --- | --- |
| `_support.py`, after `donsker` | `design_columns(learner, columns, treatment_columns)` returns the total width, the width that varies within an arm, and whether a treatment product exists |
| `_support.py`, beside `point_truncation` (`:4246`) | `design_width(estimator, data)` returns the governing `d`, `m`, unit (rows, clusters or arm rows) and ratio of the outcome regression, or nothing when the engine fits none on the covariates. `point_design_width(...)` adds or replaces the condition on an in-sample key. An outcome learner outside the Donsker classes is skipped: `IN_SAMPLE_ADAPTIVE_REASON` covers it |
| `_support.py:4970` | `classify` calls it, so a retarget, a saved result and a replay recompute it |
| `_support.py:3649` | `support_for` skips it for `kind == "point"` on an ordinary fit: the width moves the interval, not the estimate. On a learned rule it applies to the point too, because the point is biased |
| `_support_rows.py`, beside `STUDIED_G_BOUNDS` (`:9283`) | `DESIGN_WIDTH_LIMIT = 0.02`, and `STUDIED_DESIGNS`, pairs of (most columns, fewest units, unit) per row. A test recomputes each pair from the study's cells |
| `_summary/vocabulary.py:657`, `estimators/_point_summary.py:808` | when the condition holds, a `wide_design` note replaces `in_sample_flexible`, so the summary gives one piece of advice |

**Counting each learner the Donsker gate accepts**

| learner | width |
| --- | --- |
| linear, penalized and GLM classes | the input columns |
| `GLM(interactions=k)`, `ParametricOutcome(features=...)` | their own design, products included |
| `Pipeline` of `_donsker_basis()` transforms | `PolynomialFeatures` reads `n_output_features_` after `fit` on a small synthetic matrix, never a transform. A spline counts its bases per column. A scaler keeps the width. `degree >= 2` over a treatment column is a treatment product |
| `SuperLearner` with a library | its widest candidate, because the fit is a convex combination of them. A plain tuple does not occur on a point outcome model |
| `DummyClassifier`, `DummyRegressor`, a `"known"` marker | 0 |
| a user class with the Donsker marker | the input columns, and the reason says that only those were counted. An optional class attribute `cleverly_design_columns`, a function of the input count, declares a wider basis |

A count that raises keeps the row and adds a condition that says the width could not be read. It never
turns the label into `UNCLASSIFIED`.

**Kinds and variance routes.** The direction "too narrow" is stated only where the interval reads the
influence curve. A bootstrap interval, or a replicate variance that refits the learners, does not read
training residuals, and review 1's raw-OLS bootstrap was too wide. No study measured those routes at
this width, so they read experimental past the limit with a neutral text.

A fit with no matched row carries the condition too, because the width is still a reason the interval
may be wrong. `Classification.label` (`:3433`) and the recorded label read experimental whenever a
condition holds, as for every other condition, while an ordinary point estimate keeps its support. A
test pins both.

**Reason texts**

> The outcome model fits 126 columns to 500 effective rows (0.252 per row) and is evaluated on the same
> rows. Above 0.02 the residuals the interval reads can be too small, and the interval too narrow. The
> count is of columns offered to the learner, not of those a penalty keeps.

"clusters", or "effective rows in the smallest treatment group", replaces "effective rows" when they
govern. For a refit route the second sentence is: "No study measured this kind of interval above 0.02."
For a learned rule:

> The rule was learned and evaluated on the same rows with 39 columns. Its study ran at most 6 columns on
> at least 2,000 rows. With more columns or fewer rows the estimated value can be too high and its
> interval can miss.

**Advice**, by outcome scale:

- binary or bounded: "Cross-fit (cross_fit=True), or adjust for fewer covariates chosen before looking
  at the outcomes."
- unbounded: "Adjust for fewer covariates chosen before looking at the outcomes. Cross-fitting also
  removes the problem, but needs the outcome's true bounds declared as q_bounds."

## 4. Tests

New `tests/unit/test_design_width.py`:

- **The loss, exactly.** On a fixed design with known `σ²`, compute from the hat matrix the expected
  squared influence-curve standard error and the variance of the coefficient of `A`. Their ratio matches
  `(1 - d/m)²` within a stated tolerance at a narrow and a wide design, equal and unequal weights. The
  reported standard error of a `TMLE` fit equals the hat-matrix form on one draw. The control replaces
  training residuals by true errors, and the match must fail at the wide design.
- **The count.** Each learner of the table against the column count of its fitted model, treatment
  products included. A degree-2 basis on 250 columns is counted without being built.
- **The units.** Missing outcomes, zero and unequal weights, `outcome_by_arm`, a rare arm with and
  without products, clusters treated whole, clusters treated by row, and one mixed cluster.
- **The edge.** Exactly .02 is supported and one more column is not.
- **Studied pairs.** `T12` at 3 columns and its fewest clusters is supported, with one more column or
  one cluster fewer it is not, and 15 columns on 200 whole-treated clusters are not.
- **Learned rules.** The licensing design is supported; 19 covariates on 2,000 rows are not, for the
  interval and the point.
- **Not counted:** mechanisms, reduced regressions, `AdaptiveIPTW`, cross-fitted, stacked and
  fold-evaluated fits, and the ordinary point kind.
- **Routes.** Bootstrap, BCa and refit-replicate intervals carry the neutral text and never say
  "narrow".
- **Failures.** A transform that rejects the synthetic matrix keeps the row and adds its condition.
- **Rows keep their evidence.** Every in-sample point row's licensing cells stay supported.
- **Surfaces.** The reason appears once in both summaries, exported rows, the assessment, the interval
  plot, a derived contrast, a band's members, a save and load, and a retarget. The advice matches the
  scale.
- **The audited draws.** Stage 1, indices 0 to 19, of `w250`, `w125`, `strong` and `larger` name the
  width. This is regression evidence, separate from the study.
- **Mutations**, each of which must fail a test: covariates for columns, `n` for the Kish size, rows for
  whole-treated clusters, all rows for the smallest arm, no treatment columns, missing outcomes counted,
  a studied ratio for a studied pair, the .02 allowance on a learned rule, and no condition at all.

Before the review the implementer lists every existing test, notebook and doc example whose label moves,
with its `d/m`. None is kept supported by raising the limit.

## 5. Study: `in-sample-design-width`

Python only, no comparator: no implementation claims this label.

**Gated cells, at the limit.** Each must be calibrated under the registered rule: the 99% interval of
SE/SD inside .93 to 1.07, the exact 99% coverage interval inside .92 to .98, and bias inside .25 SD.
"Limit" is the most columns the rule allows for that cell's units.

| cells | design | units | columns | mechanism |
| --- | --- | --- | --- | --- |
| 1, 2 | OLS, isotropic, unbounded | 1,000 and 4,000 | 20 and 80 | prior |
| 3 | ridge, the audit's declining spectrum | 1,000 | 20 | prior |
| 4 to 6 | logistic, randomized | 1,000, 4,000 and 8,000 | 20, 80 and 160 | prior |
| 7, 8 | logistic, confounded | 4,000 and 8,000 | 80 and 160 | logit |
| 9 | OLS, error variance and treatment probability depend on the covariates | 4,000 | 80 | logit |
| 10 | logistic, squares and products of 7 covariates | 2,000 | 36 | prior |
| 11 | logistic, weights with Kish size about .8 n | 2,000 rows | limit | prior |
| 12 | logistic, 60% of outcomes observed | 2,000 rows | limit | prior |
| 13 | `outcome_by_arm=True`, logistic | 2,000 rows | limit for the smaller arm | prior |
| 14 | treatment products, 10% treated | 4,000 rows | limit for the smaller arm | prior |
| 15 | logistic, clusters of 20 treated whole, covariates by cluster | 200 clusters | 4 | logit |
| 16 | constant outcome model, wide mechanism | 4,000 rows | 200 in the mechanism | logit |
| 17, 18 | low-dimensional control, OLS and logistic | 1,000 | 3 | prior |

**Controls, past the limit.** Every draw of every control must carry the width condition by its text, not
only an experimental label, because unbounded fits are experimental for another reason.

| control | must show |
| --- | --- |
| OLS and logistic, 1,000 rows, ratio .10 | upper end of the SE/SD interval below .95 |
| OLS and logistic, 1,000 rows, ratio .25 | the same, below .93 |
| treatment products, 39 covariates, 4,000 rows, 5% treated | the same, below .93 |
| 60 clusters treated whole, 10 cluster-level covariates | the same, below .95. If its larger pilot in the design test gives less than .99 power, the number of covariates is raised before the declaration |
| learned rule, 19 covariates, 2,000 rows | lower end of the 99% interval of bias/SD above .25 |

The ridge pair at ratio .25, with the penalty at 1 and 50 times the audit's, is reported and not gated. It
shows the penalty contrast.

**Eligibility.** Per cell: attempts, failures, issued and supported intervals and warnings. In cells 4 to
8 and 10 to 15 at least 99% of the intervals must be supported. The unbounded cells are experimental for
their undeclared bounds and must not carry the width condition. Cell 16 reports its supported share.

**Pass probability.** At the formula's SE/SD of .98 and 8,000 replications a cell passes calibration with
probability .99995, and at .97 with .996. The design test computes the whole study's probability from the
pilots, the eligibility gate and the controls included, and it must reach .90. The confounded pilot at 4,000 rows
and 100 covariates read 995 of 1,000 supported, close to the 99% gate, so cell 7 gets a pilot of its
exact design first. If a cell cannot meet the eligibility gate because of the sparse-arm floor, its law
is made less confounded before the declaration, never after a run.

**Replications: 8,000 a cell.** **Budget.** About 200,000 fits. Most take under 15 ms, and the widest
about .2 to .35 s. One to two hours on one 4-core cloud session.

**Red reading.** None is predicted. A red cell at the limit means that the limit or the formula is
wrong for that design. It is diagnosed before anything is registered, and the limit is not moved to
pass it without a plan revision and review.

**Existing studies** all stand: no estimate or interval changes.

## 6. Plots and assessment

No result class, method, engine, target, estimand or support-key value is added, and no sweep kind.
Every plot and operation keeps its answer. Those that print a support reason print this one, tested in
section 4.

## 7. Docs

- `docs/getting-started/quickstart.md` ("On your own data"): the in-sample route for an outcome with no
  known bounds says how many columns it allows.
- `docs/technical-reference/inference.md`: the derivation, the table, the limit and its reason.
- `docs/user-guide/reading-output.md` (`:167` calls simple in-sample models sound) and
  `methods-learners.md`: the reason, and what to do. `README.md:126` says the same and changes too.
- `docs/technical-reference/nuisance-learners.md:634`, which says the package reads one property of a
  learner. `point-treatment-tmle.md:145`, `replicate-weights.md:67` and
  `docs/user-guide/learned-rules.md`.
- `docs/technical-reference/scope-and-refusals.md`, `docs/references.md` (the two papers).
- `docs/architecture-invariants.md:53`: the Donsker condition includes the dimension, read from the
  class, its fixed basis and a declared width. It lands with the code.
- The study's evidence page, the evidence, index and validation-grid pages.
- Then `python -m tests.docs_impact`.

## 8. Order of work

1. Width reader, condition, texts and tests. 2. The list of moved labels. 3. Implementation review.
4. Study declaration, design review, run, read. 5. Docs and docs review. 6. PR, after the 0.2.12 release
PR is in. 7. Part B: pilot, plan revision, and the same steps.

X238 (EFA-055) also edits `support_for` and the reason texts. Whichever lands second merges main.

## 9. Open questions

1. *Is .02 the right tolerance?* Recommended: yes, for outcome regressions counted as in section 2. It moves in-sample fits with, for example, more than
   10 columns at 500 rows to experimental. This is a visible change for users with small samples, so it
   goes to Eric on a card. The work goes on with .02 meanwhile, and the library PR waits for the answer.
2. *Should a penalty lower the count?* No. The degrees of freedom a penalty uses depend on the data and
   on the learner, and reading them would track the learner.
3. *Should the interval be withheld at a very large ratio?* No. The experimental label with a reason
   that names the direction of the error is the library's rule for a shown interval.
