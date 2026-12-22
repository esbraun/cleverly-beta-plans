# X237 plan: read the width of an in-sample fit

Rev 6, 2026-12-22

Code is cited at cleverly-tmle main `4940e26b`. The finding is EFA-054 ([scope](scope.md)).

## 0. Sources and evidence read

| source | what it gives |
| --- | --- |
| Cattaneo, Jansson and Newey, *Inference in Linear Regression Models with Many Covariates and Heteroskedasticity*, arXiv 1507.02493v2 | Theorem 1: OLS stays normal when the covariate count `K` is a fraction of `n`. Theorem 2: the homoskedastic variance needs its degrees-of-freedom correction there. Theorem 3 and the text after it: the uncorrected Eicker-White variance is asymptotically downward biased unless `K/n → 0`. Table 1, heteroskedastic model: the uncorrected HC0 interval covers .945 at `K/n` = .001 and .885 at .101 |
| Cattaneo, Jansson and Ma, *Two-Step Estimation and Inference with Possibly Many Included Covariates*, arXiv 1807.10100 | Theorem 1: a two-step estimator with a `k`-covariate first step with `k = O(√n)` has a bias `B = O_P(k/n)`, first order once `k` is of order `√n` |
| EFA-054, its study report and its independent challenge (linked in [scope](scope.md)) | the four direct alarms, and the 25-covariate cell at 93.99% in 20,000 fresh draws |
| Pilots [1](pilot/pilot1.txt), [2](pilot/pilot2.txt), [3](pilot/pilot3.txt) and [4](pilot/pilot4.txt), 1,000 draws a cell on `4940e26b`, fresh seeds | the finding on main, and what governs it |
| [Pilot 5](pilot/pilot5.txt), 2,000 draws a cell | the rule of section 2 at its limit, on the routes review 1 broke |
| [Pilot 6](pilot/pilot6.txt), 1,500 draws a cell | the cluster gate of section 2, under whole, mixed, switched, site-varying and row-level assignment |
| [Pilot 7](pilot/pilot7.txt), 4,000 draws a cell | clustered fits that the gate leaves on rows, at one column per five clusters |
| [Plan review 1](plan-review.md) and [2](plan-review-2.md), with their [scripts](pilot/review1) and [scripts](pilot/review2) | cluster-randomized, rare-arm and learned-rule failures inside a single `d/n` limit, and one mixed cluster undoing an all-or-none rule |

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
| squares and products of the treatment and 9 covariates, 500 rows | 65 columns | .902 | .87 |
| weights with effective size about .53 n, 1,000 rows | 20, 50, 100 | .946, .932, .899 | .94, .89, .81 |
| 60% of outcomes observed, 1,000 rows | 20, 100 | .949, .888 | .99, .82 |
| 50 clusters of 20, treated by row, covariates by row | 25, 50 | .945, .941 | 1.01, .97 |
| 50 clusters of 20, treated by row, covariates by cluster | 2, 5, 10, 25 | .943 to .954 | .99 to 1.06 |
| 60 clusters of 20, **treated by cluster**, covariates by cluster, prior | 2, 5, 10 | .953, .941, **.896** | .99, .95, .82 |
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
| clusters, and treatment shares do not differ between them | the same row count, and at most .20 columns per cluster (Kish size) as well |
| clusters, and treatment shares differ between them | the Kish size of the cluster weights, and for a smallest arm that of its own cluster weights. 60 clusters and 11 columns give `1 - 11/60 = .82`, the SE/SD of the pilot with a constant mechanism. A fitted mechanism hides part of the loss (.95) |
| replicate weights | the two cluster lines above, on the sampling units of `data.replicates.groups` (`data/replicates.py:420`) |
| `outcome_by_arm=True`, or a basis with a product of the treatment and a covariate | also the smallest arm's `m`, against the columns that vary within an arm. A continuous dose has no arms, so its pooled count governs |

*Which count governs.* Each ratio is compared with its own limit: .02 for rows, for clusters whose shares
differ, and for a smallest arm, and .20 for the cap. A studied pair first
removes the ratio it answers. The largest of the ratios that remain, relative to its limit, governs and is printed with that
limit. The fit is supported only when none of them is past its limit. When the gate is silent, a smallest arm takes both the row count
and the cap, the cap on that arm's cluster weights.

*Whether the shares differ* is read by the library's own gate, `_arms_vary_by_cluster`
(`inference/cluster.py:1130`), a chi-square test at .001 that already decides the few-cluster arm count. An
all-or-none reading would fail: with 99 of 100 clusters treated whole and one mixed, 20 columns cover
.907 among supported intervals (review 2). In pilot 6 the gate fires in every draw with one mixed cluster and with 5% or
20% of rows switched, in 98% or more with site-varying probabilities, and in .3% or fewer when rows are randomized
independently. A clustered dose has no shares to test and always reads clusters.

*The cap when the gate is silent.* The row count alone would allow 39 cluster-level covariates on 100
clusters of 20. Review 3 ran that limit: .934 and .946 with treatment by row, and .928 (.008) where sites'
treatment probabilities run from .38 to .62 and the gate stays silent in 77% of draws. No clear failure, and
no demonstrated calibration. At .20 columns per cluster, pilot 7 covers .946 to .949 with SE/SD 1.00 to 1.02
on 50 and 100 clusters, for both ways of treating and also among the draws the gate leaves on rows. Review 4 repeats
it with an effect that varies by cluster: .940 to .952 with SE/SD .98 to 1.03, and .953 to .961 at 20 and
30 clusters. The cap is a measured size, not a derived number. The study gates it at 100 clusters only, and the
rows' limits say so.

This is strict on a clustered observational fit: 200 clusters allow 4 columns even when site-varying
assignment shows little loss (.941 at 21 columns on 100 clusters). That follows the standing decision that
cluster support goes no further than what was measured. A later study can widen it.

At the limit counted this way, pilot 6 covers .943 to .955 with 4 columns on 200 clusters, and pilot 5 covers .947 (200 clusters treated whole, 4 columns), .952 and
.949 (products, 5% and 10% treated) and .947 (additive, 5% treated).

**The columns `d`.** Encoded covariates and treatment columns, after a fixed basis is expanded, less any
that repeat the intercept. The bases of one spline sum to one, so a `SplineTransformer` with its bias counts one fewer per
input: 7 cubic bases on 3 covariates give 18 columns, the rank beside the intercept, not 21. The
pilot with 9 covariates and 65 columns covers .902, so counting covariates would miss it.

**What a study already ran.** A row stays supported past .02 when the fit has no more columns and no
fewer units, of the same kind, than a licensing cell that passed. Both bounds are needed: a ratio
alone, taken from 3 columns on 40 clusters, would let 15 columns through on 200. Each pair comes from
one gated cell and names its unit (rows, clusters or arm rows).

- `T11.in_sample` and `T12` get 3 columns on 40 equal clusters, from cell 19 of the new study. The
  cluster-randomized draws of `clustered-in-sample-tmle` mostly read `T11.in_sample`, because the effective
  count decides the row. Fitted for the ATE alone, its 60- and
  100-cluster draws have Kish sizes above 40 and stay supported. Its 40-cluster draws (Kish size about 31)
  turn experimental. That cell passed its coverage floor and bias gates, but its calibration band was
  only reported. The study's own fit, with five estimands, mostly matches no row on main.
- `T11.in_sample` gets 3 columns on 10 clusters from its own gated cell. This pair answers the cap only. It has its own
  unit, "clusters with equal shares", and never answers the .02 limit or a fit whose gate fires. The row is
  licensed from 10 clusters, and review 4 reads .963 to .967 at 10 and 12.
- No other row gets a pair. The `T59` cells are past the limits (4 columns per arm on 50 units). Their fits
  already read experimental on main, for the sparse-arm floor and undeclared bounds, so no label moves. They
  gain the width reason.

**Mechanisms are not counted.** The argument is about outcome residuals. A 200-column mechanism with a
constant outcome model covers .947 (SE/SD .99), and review 1 reads .948 at 100 columns on 1,000 rows. A
wide mechanism spreads the weights, which the standard error and the sparse-arm floor already read. The
study gates a mechanism-only cell. The reduced regressions of `DRTMLE` and `AdaptiveIPTW` have one
column, and `AdaptiveIPTW` fits no outcome model on the covariates, so it takes no condition.

**Learned rules.** Choosing the rule and scoring it on the same rows biases the value upward, and the
formula says nothing about bias. No limit follows from theory here, so the .02 allowance does not
apply. The label holds only for fits with no more columns and no fewer rows than the licensing cells:
6 columns (every pairwise product of `A, W1, W2`) on 2,000 rows, for `T43` and for `T57.in_sample`,
whose study fits the same learner. That learner is a marked class with 3 inputs, so the study declares
its 6 columns (section 3). A marked class that declares nothing cannot meet this limit: on 5 covariates
the same class has 6 inputs and 21 columns, and covers .892 with bias +.65 SD.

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

The width is a record on the classification, recomputed by `classify`. It is not a `Refusal`, whose one
text cannot serve an influence-curve interval and a bootstrap interval of the same fit. `support_for`
writes the sentence for the kind it is given, as `adaptive_nuisance_shortfall` (`_support.py:3804`) does.

| file | change |
| --- | --- |
| `_support.py`, after `donsker` | `design_columns(learner, columns, treatment_columns)` returns the total width, the width that varies within an arm, and whether a treatment product exists. Within an arm it counts distinct columns: `A × W` repeats `W` there |
| `_support.py`, beside `point_truncation` (`:4246`) | `design_width(estimator, data, fits_outcome)` returns a frozen `DesignWidth`: the governing `d`, `m`, unit, ratio, limit or studied pair, and whether `d` is only a lower bound. It returns nothing when the engine, or a retarget, fits no outcome regression on the covariates. `Classification.design_width` holds it on an in-sample key. An outcome learner outside the Donsker classes is skipped: `IN_SAMPLE_ADAPTIVE_REASON` covers it |
| `inference/cluster.py:1130` | the gate gets a public name and a second caller. It reads the rows the outcome regression is fitted on (positive weight, outcome and treatment observed), with contiguous cluster codes. Its few-cluster use does not change |
| `_support.py:4970` | `classify` calls the reader, so a retarget, a saved result and a replay recompute it |
| `_support.py:3649` | `support_for` calls `design_width_reason(classification, kind)`, which picks the influence-curve, refit or learned-rule text. It returns nothing for `kind == "point"` on an ordinary fit: the width moves the interval, not the estimate. On a learned rule it applies to the point too, because the point is biased |
| `_support.py:5156` | `band_support` clears `design_width` where it clears `conditions`, because each estimate already carries the reason |
| `_support_rows.py`, beside `STUDIED_G_BOUNDS` (`:9283`) | `DESIGN_WIDTH_LIMIT = 0.02`, `CLUSTER_WIDTH_CAP = 0.20`, and `STUDIED_DESIGNS`, pairs of (most columns, fewest units, unit) per row. A test recomputes each pair from the study's cells |
| `_summary/vocabulary.py:657`, `estimators/_point_summary.py:808` | when the condition holds, a `wide_design` note replaces `in_sample_flexible`, so the summary gives one piece of advice |

**Counting each learner the Donsker gate accepts**

| learner | width |
| --- | --- |
| linear, penalized and GLM classes | the input columns |
| `GLM(interactions=k)`, `ParametricOutcome(features=...)` | their own design, products included |
| `Pipeline` of `_donsker_basis()` transforms | `PolynomialFeatures` reads `n_output_features_`, less its bias column, after `fit` on a small synthetic matrix, never a transform. A spline counts its bases per column, less one when it includes the bias. A scaler keeps the width. `degree >= 2` over a treatment column is a treatment product |
| `SuperLearner` with a library | its widest candidate, because the fit is a convex combination of them. A plain tuple does not occur on a point outcome model |
| `DummyClassifier`, `DummyRegressor`, a `"known"` marker | 0 |
| a class with the Donsker or parametric marker | what its optional `cleverly_design_columns`, a function of the input count, declares. Without it the input columns, as a lower bound: the .02 limit applies to that bound and the row's limits say that an undeclared basis is not seen. A lower bound never meets a studied pair or a learned-rule limit. The study classes that need it declare it |

A count that raises keeps the row and records an unread width, which reads experimental and says so. It never
turns the label into `UNCLASSIFIED`.

**Kinds and variance routes.** The direction "too narrow" is stated only where the interval reads the
influence curve. A bootstrap interval, or a replicate variance that refits the learners, does not read
training residuals, and review 1's raw-OLS bootstrap was too wide. No study measured those routes at
this width, so they read experimental past the limit with a neutral text.

A fit with no matched row carries it too, because the width is still a reason the interval
may be wrong. `Classification.label` (`:3433`) and the recorded label read experimental whenever the
width is past its limit, as for a condition, while an ordinary point estimate keeps its support. A
test pins both.

**Reason texts**

> The outcome model fits 126 columns to 500 effective rows (0.252 per row) and is evaluated on the same
> rows. Above 0.02 the residuals the interval reads can be too small, and the interval too narrow. The
> count is of columns offered to the learner, not of those a penalty keeps.

"clusters", or "effective rows in the smallest treatment group", replaces "effective rows" when they
govern. "Clusters in the smallest treatment group" is the fourth unit. When the cap governs, nothing shows a narrow
interval, so the text is as follows, with "or to 3 columns on 10 clusters" added on a row with that pair:

> The outcome model fits 25 columns to 100 clusters (0.250 per cluster). This label extends to 0.20
> per cluster.

For a refit route past the .02 limit the second sentence is: "This row's study ran at most {d} columns on {m} {units}.", from
the pair, or "This label extends to 0.02 for this kind of interval." when the row has none. The texts state how far the label
extends, not what studies ran: the `T59` refit cells ran past .02. Past the cap it keeps the cap's text.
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
  `(1 - d/m)²` within a stated tolerance at a narrow and a wide design, equal weights. With unequal
  weights it matches near the limit (10 columns), and at the wide design the test uses the exact weighted form, which
  the short formula does not reach (.442 against .374 at 125 columns). The
  reported standard error of a `TMLE` fit equals the hat-matrix form on one draw. The control replaces
  training residuals by true errors, and the match must fail at the wide design.
- **The count.** Each learner of the table against the column count of its fitted model, treatment
  products included. A degree-2 basis on 250 columns is counted without being built. On continuous covariates a spline's count is
  the rank of its design beside the intercept.
- **The units.** Missing outcomes, zero and unequal weights, `outcome_by_arm`, a rare arm with and
  without products, a dose, replicate multipliers, and clusters treated whole, by row, with one mixed cluster and
  with 5% of rows switched. The last two read clusters. Also the smallest arm on clusters treated whole, a
  replicate file with weights rounded to two decimals, and zero-weight rows that alone would make the
  gate fire.
- **The cluster cap.** With treatment by row, 20 columns on 100 clusters are supported and 21 are not, with the
  cap's own text. 3 columns on 10 clusters of 40 are supported, and 4 are not, nor are 3 on 10 clusters treated whole.
  A fit past both limits prints the one that governs. A `T11.in_sample` fit past the cap and a `T59` refit
  fit pin their texts.
- **The edge.** Exactly .02 is supported and one more column is not.
- **Studied pairs.** 3 columns on 40 equal whole-treated clusters are supported. One more column, or one
  cluster fewer, is not, and 15 columns on 200 are not. The 100-cluster draws of
  `clustered-in-sample-tmle` stay supported, whichever row they read. A row pair never answers for clusters. Products of the
  treatment and one covariate on 40 whole-treated clusters are experimental: the pair answers 3/40, but the smallest arm
  is at 1/20.
- **Learned rules.** The licensing design is supported as the study's class and as the equal `Pipeline`.
  19 covariates on 2,000 rows are not, nor is the same class without its declaration, nor 5 covariates
  with it, for the interval and the point.
- **Not counted:** mechanisms, reduced regressions, `AdaptiveIPTW`, cross-fitted, stacked and
  fold-evaluated fits, and the ordinary point kind.
- **Routes.** From one fit, the influence-curve interval says "narrow" and the bootstrap interval does
  not. BCa and refit-replicate intervals carry the neutral text. A
  multiplier band and a bootstrap band state the width once.
- **Failures.** A transform that rejects the synthetic matrix keeps the row and adds its condition.
- **Rows keep their evidence.** Every gated cell of an in-sample point row whose fits are supported on
  `4940e26b`, with the study's own fit, stays supported: at least 99.5% of its registered draws are inside the
  limit, the rule of section 5 for random units (`mtreat_both_4k` has 9 of 20,400 outside). By name it includes `insample_2k` (`T49`), `insample_crr_2k` (`T50`) and
  `mtreat_both_4k` (`T49.in_sample.missing_both`), their bootstrap intervals, the `T33` vector rows and
  the full-refit bootstrap study, whose learners build their own columns. Already experimental on main, for other
  reasons: `T59`, and `T11.in_sample` at 10 clusters and in the unequal 20-cluster draws past the cap. The one
  registered cell whose label moves is the 40-cluster `unequal_crt`, fitted for the ATE alone. If another moves, the
  implementer stops and revises this plan.
- **Surfaces.** The reason appears once in both summaries, exported rows, the assessment, the interval
  plot, a derived contrast, a band's members, a save and load, and a retarget. The advice matches the
  scale.
- **The audited draws.** Stage 1, indices 0 to 19, of `w250`, `w125`, `strong` and `larger` name the
  width. This is regression evidence, separate from the study.
- **Mutations**, each of which must fail a test: covariates for columns, `n` for the Kish size, rows for
  clusters, "constant within every cluster" for the gate, no cluster cap, the cap read against .02, all of a spline's bases, inputs for declared columns, all rows for the smallest arm, no treatment columns, missing outcomes counted,
  a studied ratio for a studied pair, the .02 allowance on a learned rule, and no condition at all.

Before the review the implementer lists every existing test, notebook and doc example whose label moves,
with its `d/m`. None is kept supported by raising the limit.

## 5. Study: `in-sample-design-width`

Python only, no comparator: no implementation claims this label.

**Gated cells, at the limit.** Each must be calibrated under the registered rule: the 99% interval of
SE/SD inside .93 to 1.07, the exact 99% coverage interval inside .92 to .98, and bias inside .25 SD.
Where the units are random, the columns are the most for which at least 99.5% of draws stay inside .02.
The design test recomputes them, with lognormal weights for cell 11.

| cells | design | units | columns | mechanism |
| --- | --- | --- | --- | --- |
| 1, 2 | OLS, isotropic, unbounded | 1,000 and 4,000 | 20 and 80 | prior |
| 3 | ridge, the audit's declining spectrum | 1,000 | 20 | prior |
| 4 to 6 | logistic, randomized | 1,000, 4,000 and 8,000 | 20, 80 and 160 | prior |
| 7, 8 | logistic, confounded | 4,000 and 8,000 | 80 and 160 | logit |
| 9 | OLS, error variance and treatment probability depend on the covariates | 4,000 | 80 | logit |
| 10 | logistic, a `PolynomialFeatures(2)` pipeline on the treatment and 7 covariates | 4,000 | 44, and 35 within an arm | prior |
| 11 | logistic, weights with Kish size about .8 n | 2,000 rows | 30 | prior |
| 12 | logistic, 60% of outcomes observed | 2,000 rows | 22 | prior |
| 13 | `outcome_by_arm=True`, logistic | 2,000 rows | 18 within an arm | prior |
| 14 | treatment products, 10% treated | 4,000 rows | 7 within an arm | prior |
| 15 | logistic, clusters of 20 treated whole, covariates by cluster | 200 clusters | 4 | logit |
| 16 | constant outcome model, wide mechanism | 4,000 rows | 200 in the mechanism | logit |
| 17, 18 | low-dimensional control, OLS and logistic | 1,000 | 3 | prior |
| 19 | logistic, equal clusters of 20 treated whole, covariates by cluster | 40 clusters | 3 | logit |
| 20 | logistic, clusters of 20, treated by row, covariates by cluster | 100 clusters | 20 | logit |
| 21, 10,400 draws | the same, with site treatment probabilities from .38 to .62 | 100 clusters | 20 | logit |

**Controls, past the limit.** Every draw of every control must carry the width condition by its text, not
only an experimental label, because unbounded fits are experimental for another reason.

| control | must show |
| --- | --- |
| OLS and logistic, 1,000 rows, ratio .10 | upper end of the SE/SD interval below .95 |
| OLS and logistic, 1,000 rows, ratio .25 | the same, below .93 |
| treatment products, 39 covariates, 4,000 rows, 5% treated | the same, below .93 |
| 60 clusters treated whole, 10 cluster-level covariates, **prior** mechanism | the same, below .95. The pilot reads .82, where the power is above .9999. With a fitted mechanism it reads .95 and the control could not fail |
| learned rule, 19 covariates, 2,000 rows | lower end of the 99% interval of bias/SD above .25 |

The ridge pair at ratio .25, with the penalty at 1 and 50 times the audit's, is reported and not gated. It
shows the penalty contrast.

**Eligibility.** Per cell: attempts, failures, issued and supported intervals and warnings. In cells 4 to
8, 10 to 15 at least 99% of the intervals must be supported. The unbounded cells are experimental for
their undeclared bounds and must not carry the width condition. Cell 16 reports its supported share and must not carry the width condition. Cell 19 reports its share, because the
sparse-arm floor holds back about 7% of its draws, and must not carry it either. Cell 20 must be supported in at least 99% of draws. In cells 20 and 21 the effect
varies by cluster, as in the registered clustered studies. In cell 21 the gate fires in about 23% of draws, which then
read experimental for the width. Its calibration gate reads the other draws, about 8,000 of 10,400. At least 99% of
those must be supported, and the share on each side is reported.

**Pass probability.** At the formula's SE/SD of .98 and 8,000 replications a cell passes calibration with
probability .99995, and at .97 with .996. The design test computes the whole study's probability from the
pilots, the eligibility gate and the controls included, and it must reach .90. The confounded pilot at 4,000 rows
and 100 covariates read 995 of 1,000 supported, close to the 99% gate, so cell 7 gets a pilot of its
exact design first. If a cell cannot meet the eligibility gate because of the sparse-arm floor, its law
is made less confounded before the declaration, never after a run.

**Replications: 8,000 a cell, 10,400 in cell 21.** **Budget.** About 242,000 fits. Most take under 15 ms, and the widest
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
- The limits of `T11.in_sample` and `T12`: what a clustered fit with varying treatment shares may hold.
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
   10 columns at 500 rows to experimental. A trial treated by cluster needs 200 clusters for 4 columns, and a clustered
   fit treated by row needs 5 clusters a column, however many rows it has. This is a visible change for users with small samples, so it
   goes to Eric on a card. The work goes on with .02 meanwhile, and the library PR waits for the answer.
2. *Should a penalty lower the count?* No. The degrees of freedom a penalty uses depend on the data and
   on the learner, and reading them would track the learner.
3. *Should the interval be withheld at a very large ratio?* No. The experimental label with a reason
   that names the direction of the error is the library's rule for a shown interval.
