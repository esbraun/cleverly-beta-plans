# X237 plan: read the width of an in-sample fit

Rev 1, 2026-12-22

Code is cited at cleverly-tmle main `4940e26b`. The finding is EFA-054 ([scope](scope.md)).

## 0. Sources and evidence read

| source | what it gives |
| --- | --- |
| Cattaneo, Jansson and Newey, *Inference in Linear Regression Models with Many Covariates and Heteroskedasticity*, arXiv 1507.02493v2 | Theorem 1: OLS stays normal when the covariate count `K` is a fraction of `n`. Theorem 2: the homoskedastic variance needs its degrees-of-freedom correction there. Theorem 3 and the text after it: the uncorrected Eicker-White variance is asymptotically downward biased unless `K/n → 0`. Its simulation tables show the loss |
| Cattaneo, Jansson and Ma, *Two-Step Estimation and Inference with Possibly Many Included Covariates*, arXiv 1807.10100 | Theorem 1: a two-step estimator with a `k`-covariate first step has a bias `B = O_P(k/n)`, first order once `k` is of order `√n` |
| EFA-054, its study report and its independent challenge (linked in [scope](scope.md)) | the four direct alarms, and the 25-covariate cell at 93.99% in 20,000 fresh draws |
| Pilots [1](pilot/pilot1.txt), [2](pilot/pilot2.txt), [3](pilot/pilot3.txt) and [4](pilot/pilot4.txt), 1,000 draws a cell on `4940e26b`, fresh seeds | the finding on main, and what governs it |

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
| 50 clusters of 20, covariates by row | 25, 50 | .945, .941 | 1.01, .97 |
| 50 clusters of 20, covariates by cluster | 2, 5, 10, 25 | .944 to .954 | .99 to 1.06 |
| lasso, sparse signal, 500 rows | 250 | .952 | 1.00 |
| cross-fitted, 1,000 rows | 100, 250 | .952, .959 | .99, 1.00 |

## 1. Scope

**Ships (Part A, point treatments)**

1. A width condition on every in-sample point fit. When the widest regression it fits has more than
   .02 columns per effective row, its intervals read experimental and say why.
2. The reason in every place a support reason already goes: both summaries, exported rows, the
   assessment and the plots. Its advice depends on the outcome scale, so an unbounded outcome is not
   sent to a cross-fit that cleverly refuses.
3. A registered study, `in-sample-design-width`, at the limit and well past it.
4. The docs, the quickstart's in-sample advice included.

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
(docstring, `:1507`). That is a statement about `d` against `n`, and nothing checks it today.

**The size of the loss.** Take OLS of `Y` on `(A, W)` with an intercept, constant error variance, a
constant effect and `A` randomized with a constant fitted mechanism. The targeted ATE is the OLS
coefficient of `A`.

- Partialling `W` out of `A` leaves about `m - d` degrees of freedom, so the variance of the
  coefficient is about `4σ²/(m - d)`: it grows by `1/(1 - d/m)`.
- The influence curve reads the training residuals, whose mean square is `σ²(1 - d/m)`: it shrinks by
  `1 - d/m`.
- So `SE/SD ≈ 1 - d/m`, and a nominal 95% interval covers `2Φ(1.96(1 - d/m)) - 1`.

| d/m | .01 | .02 | .025 | .05 | .10 | .25 | .50 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| coverage | .948 | .945 | .944 | .937 | .922 | .858 | .673 |

The formula has no fitted constant. It gives .858 and .673 where the OLS pilot reads .848 and .659 and
the logistic one .858, and .937 against the audit's .9399 at 25 covariates.

**When the loss is smaller.** A fitted mechanism raises the spread of the weights, so the standard
error grows with the width too and most of the loss cancels in the confounded pilots. A penalty lowers
the degrees of freedom used. The rule reads neither: the formula is the larger loss, and neither
offset is guaranteed.

**The limit, .02.** It is the largest two-decimal ratio at which the formula loses at most half a
percentage point of coverage (.0218 exactly). It comes from the tolerance and the formula, not from
where a pilot cell failed. A limit of .05 would keep the audit's 25-covariate cell supported, whose
shortfall was confirmed on 20,000 fresh draws.

**The bias term.** Cattaneo, Jansson and Ma's bias is of order `d/√n` on the scale of the standard
error, so at a fixed ratio it can grow with `n`. The pilots show none at 8,000 rows and ratio .02 to
.025 (at most .06 SD), with the outcome model right or wrong. The study repeats this at 1,000 and
8,000 rows, and the row's text claims nothing beyond the sizes it ran.

**Which rows.** `m` is the Kish size `(Σw)²/Σw²` of the rows the regression is fitted on: observed
outcomes only for the outcome model, and the smallest arm under `outcome_by_arm=True`. With weights the
formula at the Kish size gives .905 and .81 for SE/SD at 50 and 100 covariates, and the pilot reads
.889 and .805. Clusters do not enter: the clustered pilots show no loss beyond the row ratio.

**Which columns.** Encoded covariates, plus the treatment columns in a pooled outcome model, after a
fixed basis is expanded. The pilot with 9 covariates and 54 columns covers .902, so counting covariates
would miss it.

**The nuisance standard.** The rule is a condition of the estimator's theorem, which
[the standard](../../guide/science.md#the-nuisance-standard) allows: the dimension of the class. It
reads no penalty and prefers no learner. A lasso with 250 columns reads experimental even though the
sparse pilot covers .952, and the reason says that the count is of columns offered, not selected.

**Linear-remainder check.** Not applicable: no estimator or interval changes.

## 3. Code

The pattern is the truncation condition (X182-F5): a `Refusal` on the classification, recomputed by
`classify`, with an opening text that identifies it.

| file | change |
| --- | --- |
| `_support.py:1822`, `:1851` | `_point_nuisance_learners` and `_in_sample_learners` build on one helper that yields `(role, learner)`, so the width reader and the Donsker gate cannot disagree about which learners a fit uses |
| `_support.py`, after `donsker` | `design_columns(learner, columns)`: the width after a fixed basis. A `Pipeline` of `_donsker_basis()` transforms is walked by fitting clones of the transforms on a small synthetic matrix of that width and reading their output count. `GLM(interactions=k)` counts its products. A `SuperLearner` takes its widest candidate, because its fit is a convex combination of them. Dummy estimators and `"known"` learners read 0. The parametric learners report their own basis |
| `_support.py`, beside `point_truncation` (`:4246`) | `design_width(estimator, data)` returns the largest `d/m` with its role, `d` and `m`. `point_design_width(classification, estimator, data)` adds or replaces the condition, on an in-sample key only. Learners outside the Donsker classes are skipped, since `IN_SAMPLE_ADAPTIVE_REASON` already covers them |
| `_support.py:4970` | `classify` calls it, so a retarget, a saved result and a replay all recompute it |
| `_support.py:3649` | `support_for` skips this condition for `kind == "point"`: the width moves the interval, not the estimate. The `UNDECLARED_BOUNDS` branch does the same |
| `_support_rows.py`, beside `STUDIED_G_BOUNDS` (`:9283`) | `DESIGN_WIDTH_LIMIT = 0.02`, and `STUDIED_DESIGN_WIDTH`, a larger ratio for a row whose own licensing cells ran and passed one. The few-cluster rows need it: ten small clusters hold about 100 rows. A test recomputes each entry from the study's cells |
| `_summary/vocabulary.py:657`, `estimators/_point_summary.py:808` | when the condition holds, the note `in_sample_flexible` gives way to a `wide_design` note, so the summary does not give two pieces of advice |

A fit with no matched row carries the condition too. It is experimental already, and the width is still
a reason the interval may be wrong.

**Reason text** (binary outcome, 500 rows, 125 covariates):

> The outcome model fits 126 columns to 500 effective rows (0.252 columns per row) and is evaluated on
> the same rows. Above 0.02, the residuals the interval reads are too small and the interval is too
> narrow. The count is of columns offered to the learner, not of those a penalty keeps.

**Advice**, by outcome scale:

- binary or bounded: "Cross-fit (cross_fit=True), or adjust for fewer covariates chosen before looking
  at the outcomes."
- unbounded: "Adjust for fewer covariates chosen before looking at the outcomes. Cross-fitting also
  removes the problem, but needs the outcome's true bounds declared as q_bounds."

## 4. Tests

New `tests/unit/test_design_width.py`:

- **The formula.** On one OLS draw with a constant mechanism, the ATE equals the coefficient of `A`, and
  the mean squared training residual equals `σ̂²(m - d - 1)/m` exactly.
- **The count.** Each basis against the fitted learner's own column count: polynomial, interaction,
  spline, scaler, a chain of two, `GLM(interactions=2)`, a Super Learner, dummy, known.
- **The rows.** Missing outcomes, zero and unequal weights, `outcome_by_arm`, a rare arm, a declared
  mechanism, and a missingness model, each with the role that should win.
- **The edge.** Exactly .02 is supported and one more column is not.
- **Not read:** cross-fitted, stacked and fold-evaluated fits, the point kind, and adaptive learners.
- **Rows keep their evidence.** Every in-sample point row's licensing cells stay inside the limit or
  their `STUDIED_DESIGN_WIDTH` entry.
- **Surfaces.** The reason appears once in both summaries, exported rows, the assessment, the interval
  plot, a derived contrast, a band, a save and load, and a retarget. The advice matches the scale.
- **The audited draws.** Stage 1, indices 0 to 19, of `w250`, `w125`, `strong` and `larger` read
  experimental and name the width. This is regression evidence, separate from the study.
- **Mutations**, each of which must fail a test: count covariates rather than columns, use `n` rather
  than the Kish size, drop the treatment columns, ignore missing outcomes, apply the condition to the
  point kind, and return no condition.

Before the review the implementer lists every existing test, notebook and doc example whose label moves,
with its `d/m`. None is kept supported by raising the limit.

## 5. Study: `in-sample-design-width`

Python only, no comparator: no implementation claims this label.

**Gated cells, at the limit.** Each must be calibrated under the registered rule: the 99% interval of
SE/SD inside .93 to 1.07, the exact 99% coverage interval inside .92 to .98, and bias inside .25 SD.
`d` counts the treatment column in the outcome model.

| cell | rows | outcome columns | mechanism |
| --- | --- | --- | --- |
| OLS, isotropic, unbounded | 1,000 and 4,000 | 20 and 80 | prior |
| ridge, the audit's declining spectrum | 1,000 | 20 | prior |
| logistic, randomized | 1,000, 4,000 and 8,000 | 20, 80 and 160 | prior |
| logistic, confounded | 4,000 and 8,000 | 80 and 160 | logit |
| logistic, squares and products | 2,000 | 36 of 7 covariates | prior |
| logistic, weights with Kish size about .8 n | 2,000 | the most the limit allows | prior |
| logistic, 60% of outcomes observed | 2,000 | the most the limit allows | prior |
| `outcome_by_arm=True`, logistic | 2,000 | the most the limit allows | prior |
| low-dimensional control, OLS and logistic | 1,000 | 3 | prior |

**Controls, past the limit.** OLS and logistic at 1,000 rows with ratio .10 and .25, and ridge at .25
with the penalty at 1 and 50 times the audit's. The two logistic and two OLS controls must fail
calibration (upper end of the SE/SD interval below .95 at .10, below .93 at .25), and every one of their
intervals must read experimental. The ridge pair is reported, not gated: it shows the penalty contrast.

**Eligibility.** Per cell: attempts, failures, issued and supported intervals and warnings. At least 99%
of the gated cells' intervals must be supported, except the unbounded ones, which must be experimental
for the undeclared bounds and not for the width.

**Replications: 8,000 a cell.** At the formula's SE/SD of .98 the standard deviation of the ratio is
about .008, so the band's lower end sits 3.7 standard deviations beyond the 99% half-width. The misses
over all 14 gated cells sum to under .01. The design test computes this from the pilots, with the .10
controls, whose expected ratio is .90.

**Budget.** About 160,000 fits, most under 10 ms. The largest, 8,000 rows by 160 columns, took about
.2 s. Under one hour on one 4-core cloud session.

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
- `docs/user-guide/reading-output.md` and `methods-learners.md`: the reason, and what to do.
- `docs/technical-reference/scope-and-refusals.md`, `docs/references.md` (the two papers).
- `docs/architecture-invariants.md:53`: the Donsker condition includes the dimension.
- The study's evidence page, the evidence, index and validation-grid pages.
- Then `python -m tests.docs_impact`.

## 8. Order of work

1. Width reader, condition, texts and tests. 2. The list of moved labels. 3. Implementation review.
4. Study declaration, design review, run, read. 5. Docs and docs review. 6. PR, after the 0.2.12 release
PR is in. 7. Part B: pilot, plan revision, and the same steps.

X238 (EFA-055) also edits `support_for` and the reason texts. Whichever lands second merges main.

## 9. Open questions

1. *Is .02 the right tolerance?* Recommended: yes. It moves in-sample fits with, for example, more than
   10 columns at 500 rows to experimental. This is a visible change for users with small samples, so it
   goes to Eric on a card after the first review.
2. *Should a penalty lower the count?* No. The degrees of freedom a penalty uses depend on the data and
   on the learner, and reading them would track the learner.
3. *Should the interval be withheld at a very large ratio?* No. The experimental label with a reason
   that names the direction of the error is the library's rule for a shown interval.
