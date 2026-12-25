# X326, Part B: check of the independent review

Reviewed change: cleverly-tmle `9d282be4..21e357e4`. The review has two passes: seven findings on `9abbff7f` (F1 to F7) and six on the newest commit (S1 to S6). Every finding is judged at `21e357e4`. A session that did not write the change checked them.

**One finding is a real blocker: S1.** A linear or logistic model behind a step that the package cannot count, such as a `ColumnTransformer`, passes the new cap on columns. It gets a licensed limit that covers 0.77 to 0.89 where 0.95 is stated. S2 and S3 have the same root and the same repair.

**F1 (also S6) must be answered in words before the merge.** The limits at a benchmarked strength cover the bound at the numbers used. They cover the bound "as strong as W1" only 0.75 to 0.86 of the time, and the user guide reads them that way.

**No committed result is in doubt, and no study needs to run again.** The committed tables pass both stronger gates that the review asks for.

| # | finding | verdict | reviewer | severity here | known before | when |
| --- | --- | --- | --- | --- | --- | --- |
| **S1** | an unread pipeline hides a wide regression | **confirmed**: licensed, coverage 0.77 to 0.89 | blocker | **blocker** | no | before the merge |
| S2 | an undeclared width counts as exact | confirmed | blocker | minor, same repair | no | with S1 |
| S3 | the count is one too low when the treatment has no column of its own | confirmed: 14 for 15 | blocker | nit, same repair | no | with S1 |
| **F1**, S6 | a benchmarked strength inherits the fixed-strength license | **partly confirmed**: valid at the numbers used, 0.75 to 0.86 for the population strength | blocker, then major | **major**, text | in part: the rows say "at every fixed strength" | before the merge |
| F2 | the 97.5% gate accepts limits that are too wide | confirmed; committed results pass a ceiling | blocker | minor, a test | no | with S1 |
| F3 | draws outside the row can rescue those inside it | confirmed; committed results pass the stronger check | blocker | minor, a test | no | with S1 |
| F4 | the plug-in row licenses another interval rule than the one measured | confirmed; the reported limit is always wider, by about 4% | major | minor, a sentence and a test | in part: the sentence names 1.96 standard errors | with S1 |
| F5 | `ey[1]` misses the row that `ey1` reads | confirmed | major | minor | no | with S1 |
| F6 | the E-value text equates two coverages | confirmed; one docstring | minor | nit, text | no | with S1 |
| F7 | the page promises details that it omits | confirmed at `9abbff7f`, mostly closed since | minor | nit, text | yes, closed in part by the newest commit | with S1 |
| S4 | 40 adaptive cells pass a gate on a row that cannot hold them | confirmed as a fact; they license nothing | blocker | minor, a sentence and a test | in part: the page says that these fits read descriptive | with S1 |
| S5 | an equivalent main-terms model can lose its reading | confirmed: 21 columns for 10 | major | nit | no | can wait |

**What `21e357e4` already closes:** in F7, the table of short ends and the class of the study in the index. Nothing in F1 to F6.

---

Method: fits through the public API on the study's laws and learners, and the gates run on changed copies of the committed draws. Simulated coverages have a standard error of about 0.006 (1,500 draws) to 0.02 (400 draws). At the merge base a plain limit had no reading at all. So every wrong label here is new, and no number is.

## S1. A model behind a step that is not counted

**Confirmed. Blocker.** With 10 covariates, a treatment model with all products has 65 columns. The cap allows 10 at n = 2,000. The count by the form of the model:

| treatment model | columns read | after the tried fix |
| --- | ---: | ---: |
| products, then logistic | 65 | 65 |
| `StandardScaler`, products, logistic | 65 | 65 |
| `MinMaxScaler` or `RobustScaler`, products, logistic | **none** | 65 |
| `ColumnTransformer` with products or splines, logistic | **none** | past the cap |
| feature union, `FunctionTransformer`, `KBinsDiscretizer`, `Nystroem` | **none** | past the cap |
| grid search or calibration around a pipeline with products | **none** | past the cap |
| products, then `SGDClassifier` or a subclass of `LogisticRegression` | **none** | past the cap |
| a super learner with one such candidate | **that candidate is skipped** | past the cap |
| `MinMaxScaler` and main terms | none | 10 |
| tree, forest, network, the default library | none | none |

**The limits do under-cover there.** Law of the study, n = 2,000, strength cf_y 0.3 and cf_d 0.2, products behind a `ColumnTransformer`. Coverage of the 95% limits, lowest and highest of the two ends:

| products in | outcome | fits | ATE | ATC | arm-1 mean | licensed |
| --- | --- | ---: | --- | --- | --- | ---: |
| both models | continuous | 400 | 0.85 to 0.87 | 0.82 to 0.84 | 0.87 | 98% to 100% |
| the treatment model | continuous | 600 | **0.80 to 0.83** | **0.77 to 0.79** | 0.81 to 0.82 | 99% to 100% |
| the same, ridge penalty C = 1 | continuous | 600 | 0.80 to 0.83 | 0.77 to 0.79 | 0.81 to 0.82 | 99% to 100% |
| both models | binary | 400 | 0.84 to 0.86 | 0.79 to 0.81 | 0.86 to 0.89 | 98% to 100% |

The estimate's own two-sided interval covers 0.93 to 0.95 in the same fits. The ends are biased toward the estimate by 0.3 to 1.0 standard errors. At the default strength most ends cover 0.90 to 0.96.

**Why a blocker.** Such a pipeline is ordinary code. The row says that a linear or logistic model with more columns than its rows allow is not covered, and then licenses one.

**Fix, tried.**

- A step that rescales its columns one by one does not stop the count.
- Any other unread step in front of a linear or GLM model puts the fit past the cap. So does a search or a calibrator around a pipeline.
- A bare scikit-learn linear class, alone or in a search, keeps the covariate cap.

**Cost.** A few narrow models, such as five principal components, become descriptive.

**What it does not close.** A learner with no columns still reads the row at 10 covariates. At cf_y 0.3 and cf_d 0.2:

| learner | fits | ATE | ATC |
| --- | ---: | --- | --- |
| boosting for both models | 400 | 0.94 | 0.89 |
| a forest for the treatment | 261 | 0.92 to 0.95 | 0.89 to 0.90 |

The row's sentence says that no cell measured this. I did not run the default library.

**Test.** One fit through the public API, and ten forms of the model in the count's own test. They fail on `21e357e4`.

## S2 and S3. Two smaller faults of the count

**S2 confirmed. Minor.** A class that declares `cleverly_learner_family` and no width gets its input columns as the count. The count is marked as a lower bound, and the mark is dropped. Only a class of the user's own reaches this, and the user guide already asks for the width. Fix: a lower bound is past the cap.

**S3 confirmed. Nit.** Products only, without main terms: 5 covariates give 15 columns and the count says 14. The fault changes a reading at the edge of the cap only. Fix: never count fewer columns than vary inside one treatment group.

## F1 and S6. Strengths from `benchmark()`

**Partly confirmed. Major, text.** The benchmarked bound reads the licensed row, with the same sentence as the same two numbers passed by hand.

Lower and upper 95% limits for the benchmark of W1, 5 folds, 10 covariates. The population strength comes from a fit with 1.5 million rows:

| law, n | fits | estimand | limit at the benchmarked strength | limit at the population strength, fixed |
| --- | ---: | --- | --- | --- |
| continuous, 2,000 | 1,500 | ATE | **0.84, 0.86** | 0.95, 0.94 |
| | | ATC | **0.75, 0.76** | 0.95, 0.94 |
| | | arm-1 mean | **0.82, 0.82** | 0.94, 0.96 |
| binary, 2,000 | 1,463 | ATE | 0.90, 0.92 | 0.95, 0.95 |
| | | ATC | 0.85, 0.87 | 0.95, 0.94 |
| | | arm-1 mean | 0.87, 0.91 | 0.94, 0.96 |
| continuous, 8,000 | 700 | ATE | 0.86, 0.89 | 0.94, 0.96 |
| | | ATC | 0.78, 0.81 | 0.95, 0.96 |

- Between 99% and 100% of these limits are licensed. A larger sample does not help much, because the strength's error is of the same order as the estimate's.
- **For the bound at the strength that was used, the lower limit covers 0.941 to 0.949.** So the row is true of the two numbers that the summary prints.

**What the docs say.** The theory line of each row says "at every fixed strength", and the reference calls the gains proxies. No page says that the limits leave out the benchmark's error. The user guide's example reads the limit as one for a factor like W1.

**Why major and not a blocker.** The printed claim is about printed numbers, and it holds. The natural reading does not hold, and by a lot.

**Fix, tried.** A sentence in every row of a plain or plug-in bound, in the docstring of `benchmark=`, in the reference and beside the user guide's example. Marking such limits descriptive would deny a claim that holds. A variance that includes the benchmark is a separate method.

**Test.** A record and its two numbers give the same limits and reading, and each sentence names the condition.

## F2. The 97.5% gate has no upper edge

**Confirmed. Minor.** With the 97.5% limits of two B5 cells replaced by limits that always cover, both gated families still pass.

**The committed results pass a ceiling.** The highest upper end of the 210 cells is 0.9869. The mirror of the 0.955 floor is 0.995. The 88 cells of the default-level study, which shares the gate, reach 0.9910 among draws inside the row.

**Fix, tried.** A test on the committed table, with the wide limits as its control, and a sentence on the page.

## F3. Coverage outside the row

**Confirmed. Minor.** The review's mixture passes: 0.925 over all draws, 0.918 inside the row.

**The committed results pass the stronger check.** From the committed draws, among those inside the row by label and events:

| | 95% limit | 97.5% limit |
| --- | --- | --- |
| lowest coverage | 0.9392 | 0.9690 |
| lowest lower end | 0.9351 (gate 0.92) | 0.9660 (gate 0.955) |

At most 1.2% of the draws of any cell lie outside the row, so they cannot move a coverage far. The default-level study passes too (0.9285 and 0.9594).

**Fix, tried.** The same test as F2, with the mixture as a second control.

## F4. The plug-in limits

**Confirmed. Minor.** The study read each end plus and minus 1.96 unscaled standard errors. The package reports the interval rule of the estimate. On 1,300 samples of each of the two cited designs, 15,600 ends:

| | study's rule | reported limit |
| --- | --- | --- |
| width | 1 | 1.008 to 1.53, median 1.039 |
| ends where the reported limit is narrower | | 0 |
| one-sided coverage, lowest to highest cell | 0.974 to 0.982 | 0.978 to 0.987 |

So the license is on the safe side and the limits are not far too wide.

**Fix, tried.** The sentence of the row says that the reported limit is no narrower and was not measured. A test compares the two at the study's cells.

## F5. Names of an arm mean

**Confirmed. Minor.** On one two-arm fit `ey[1]` and `ey1` give the same estimate, limits and robustness value. Only `ey1` reads the row.

| name | row |
| --- | --- |
| `ate`, `att`, `atc`, `ey1`, `ey0`, with any treatment labels or reference | read |
| `ey[0]`, `ey[1]`, `ey[drug]` and the like | missed |
| `rr`, `or` | no bound of this kind |

**Why minor.** It errs on the safe side.

**Fix, tried.** On two arms a plain bound of `ey[...]` is looked up as `ey1` or `ey0`, by arm code. The test uses labels whose order swaps the arms. The three-arm control of the row stays.

## F6. The E-value

**Confirmed. Nit.** The claim stands in one docstring only. The decision to give no row is right. Fix: the docstring now says that the value has no coverage claim of its own, and why.

## F7. What the page promises

**Mostly closed.** The page now lists every end that falls short, 30 at 95% and 23 at 97.5%. I count the same. The index is corrected.

**Left.** The nuisance errors are in `properties.csv` and not on the page. Fix: the page links the file.

## S4. The adaptive cells and the row

**Confirmed as a fact. Minor.** The spline models build 18 columns, so no adaptive draw can read a row since the newest commit. The published share of draws inside the row, 99.8% and more, counts the label and the event floor only.

**Why minor.** The adaptive cells were declared to license nothing, and the page already says that such fits read descriptive. Every licensing cell is inside its row, and a test holds that.

**Fix, tried.** Two sentences on the page, and a test that these fits are outside every row. The committed tables stay.

## S5. An identity step before a two-knot spline

**Confirmed. Nit.** The count is 21 for a model that spans 10. No user is likely to write this. It errs on the safe side.

## My own look

- **Strength 0** on either side gives the estimate's own interval, in three designs and five estimands, to 1e-9.
- **Robustness values.** The limit at the value is 0 to 1e-12, and the value reads the row at its own strength.
- **Saved results** return the same limits and reading.
- **Repeated fits** (`repeats=3`) read their own rule and stay descriptive.
- **The robustness value is not touched by F1**, because it reads no benchmark.

## Recommendation

- **Before the merge:** S1 with S2 and S3, and the words of F1. F2 to F7 and S4 are small tests and text in the same patch.
- **Later:** S5, and a cell for a tree-based fit.

**No repeat of the review is needed after this fix.** No estimate, standard error or limit moves. Two kinds of label move. Hidden wide models go from licensed to descriptive, the strict direction. `ey[...]` becomes licensed, and the test holds it equal to `ey1` in limits, robustness value and sentence. A repeat is due if the row instead changes the variance of a benchmarked limit, or counts the columns of an unread step instead of refusing them.

## Tests on the scratch copy

- Eleven of the new tests fail on the reviewed source and pass with the fix. The test of the two stronger checks and the test of the adaptive cells pass on both, because they hold committed facts.
- The modules on the registry rows, the design of the study, the width count, the omitted-variable bound, the E-value, the limit causes, the refutation gate, links and prose pass.
- The evidence-page tests of this study pass with its two row files restored. The count of limitations in the validation grid goes from ten to eleven.
- One test of the default-level study, and the evidence-page tests of other studies, fail because their row files are not in the lean checkout.
- Lint and format pass on the changed files.

## What was not checked

- The registered study, the full suite, the type check, the docs build, the notebooks and the documentation impact check.
- The default library, and tree learners beyond about 400 fits.
- Benchmarks of several covariates at once, or in sample.

The tried fix is `fix.patch`, against `21e357e4`. The probes are beside it.

The tried fix is `fix.patch`, against `21e357e4`. The probe scripts are in the archived row, and `nc_coverage.py` is beside this file; those that write a table need a folder `data`.
