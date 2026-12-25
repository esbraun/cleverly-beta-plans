# X319: check of the second independent review

Reviewed change: the fixes in cleverly-tmle `f419db36...b5268477`. Review: [independent-review-2.md](independent-review-2.md). Two sessions that did not write the change checked its ten findings.

**No blocker. Three majors, 1, 2 and 7, to fix before the merge.** All three behave the same at `f419db36`, so none is a regression. **No fix changes a gated number or label of the study, and it does not need to run again.**

| # | finding | reviewer | severity here | when |
| --- | --- | --- | --- | --- |
| 1 | the 1% rule shows a coefficient that reads an empty cell, with a `supported` label | blocker | **major** | before the merge |
| 2 | the joint test rebuilds the missing direction | blocker | **major** | before the merge, same fix as 1 |
| 7 | the number of outcome values does not decide separation; real for bounded outcomes that touch an end of the link's range | major | **major**, low end | before the merge |
| 3 | two linear programs can miss a separable cell | blocker | minor | with 7 |
| 5 | the standalone bootstrap summary is not marked a diagnostic | blocker | minor, older | with 1 or later |
| 6 | the joint reference pools blocks that are solved apart | major | minor | a sentence in the docs |
| 9 | a repeated contrast loses the sparse-arm label | major | minor | with 1 or later |
| 8 | rank and solver tolerances | major | nit | one line with 7 |
| 10 | a dead coordinate refuses a valid test | minor | nit | optional |
| 4 | the identity link withholds sound estimates | blocker | **not a defect** | do not take the reviewer's fix |

The tried fixes are patches against `b5268477`: [1 and 2](evidence-review-2/fix-unread.patch), [3, 7, 8 and 10 with tests](evidence-review-2/fix-separation.patch), [5 and 9](evidence-review-2/fix-copies.patch). They still need the tests named below for 1, 2, 5 and 9, a test of 7 on a whole fit, and the changed docs sentences.

The fixes for 1, 2 and 7 change which estimates are withheld, so the repeat of the review reads those fixes only.

---

## Part 1. Findings 1, 2, 5, 6 and 9

Code: cleverly-tmle `b5268477`, compared with `f419db36` (before these fixes) and, for finding 5, with the merge base `ecf4ec94`. Method: small fits through the public API, and simulations of up to 400 fits a cell. The fixes were tried in a scratch copy. No registered study and no full suite was run. Findings 3, 4, 7, 8 and 10 are not judged here.

| # | finding | verdict | reviewer | severity here | known before |
| --- | --- | --- | --- | --- | --- |
| 1 | the 1% rule shows a coefficient that reads an empty cell | confirmed | blocker | **major**, fix before the merge | in part: the 1% rule was chosen for variance; no file says that it lets a bias through |
| 2 | the joint test rebuilds the missing direction | confirmed, and a natural basis does it | blocker | **major**, fix before the merge, same fix as 1 | no |
| 5 | the bootstrap summary of a withheld estimate is not marked a diagnostic | confirmed, older than this row | blocker | **minor** | no |
| 6 | the joint reference pools blocks that are solved apart | partly confirmed: true of the working law, not seen in real fits | major | **minor**, one sentence in the docs | no |
| 9 | a repeated contrast loses the sparse-arm label | confirmed, rare | major | **minor** | in part: review 3 (finding 4) fixed it for one split only |

**Must be fixed before the merge: 1 and 2.** One change of a few lines settles both. Findings 5 and 9 have small tried fixes that can go in the same commit or follow.

**The study does not need to run again** for any of these fixes. Reasons are under each finding.

### 1. A share of variance does not bound a bias

**Confirmed. Major.** `_projection_leverage.py:487` compares the squared loading on the empty cell with 1%. A cell with no row of an arm does not add variance that the curve leaves out. It adds an error of unknown size.

**Reproduced.** Binary outcome, n = 2,000, five folds, estimated propensity, basis `(1, V - mean)`, 9% of rows at `V = 1`, all treated:

| coefficient | estimate | standard error | status | label | p-value |
| --- | --- | --- | --- | --- | --- |
| intercept | 0.062 | 0.021 | `influence_curve` | `supported`, `T49.pooled` | 0.003 |
| slope | 0.052 | withheld | `few_deciding_units_plugin` | `supported`, `T49.pooled` | withheld |

With a declared propensity the intercept is `supported` under `T49.known`. With the uncentred `V` the intercept is the contrast at `V = 0` and is sound.

**Coverage of the intercept.** The outcome model is a logistic regression on main effects. The law has an interaction of A and V that the data cannot show. Every fit that shows an interval reads `supported`.

| share at `V = 1` | n | fits | interaction (logit) | bias / SE | coverage | worst possible bias / SE |
| --- | --- | --- | --- | --- | --- | --- |
| 9% | 500 | 200 | 2 | -0.53 | 0.905 | 2.2 |
| 9% | 2,000 | 200 | 2 | -1.25 | 0.715 | 4.4 |
| 9% | 8,000 | 80 | 2 | -3.11 | 0.138 | 8.7 |
| 9% | 2,000 | 200 | -2 | 1.72 | 0.610 | 4.4 |
| 9% | 2,000 | 200 | 0.8 | -0.47 | 0.890 | 4.3 |
| 5% | 2,000 | 200 | 2 | -0.38 | 0.905 | 2.4 |
| 2% | 2,000 | 200 | 2 | 0.06 | 0.965 | 0.9 |
| 12% | 2,000 | 40 | 2 | withheld in all | - | - |

- The share is `p² / ((1 - p)² + p²)`, so the 1% limit falls at a level that holds p = 9.1% of the rows. There the worst bias of a binary outcome is 0.091. The standard error is about `0.93 / sqrt(n)`, so the worst bias is about `0.1 sqrt(n)` standard errors: 2.2 at 500 rows, 4.4 at 2,000 and 8.7 at 8,000. It has no limit in n.
- With a continuous outcome (interaction 1, 9%, n = 2,000) coverage is 0.435. That fit reads `experimental` and has no label for the empty cell.

**What the plan justifies.** A variance share only: "The bound costs at most 0.5% of the standard error where the estimate is shown." The remediation of the first review then applied "the share rule of the other unread directions" to empty cells, without a reason for the bias.

**Why not a blocker.**

- The behaviour is not new. `f419db36` gives the same intercept, and it also showed the slope as `supported`. The fixes removed the worse half.
- With this coding the intercept is the average effect. `ATE()` on the same data has the same gap and also reads `supported` (`T02.binary`): it covers 0.755 at n = 2,000 and 0.188 at 8,000. That is the library's general reading of positivity and not a defect of this row.
- With an estimated propensity the summary warns that 9% of rows are outside the truncation bounds.

It is still major. Centring is common, the interval reads `supported`, and this row now promises that an estimate which reads an empty cell is withheld.

**Which rule.** Withhold on any loading above rounding error. I do not recommend a comparison of the worst bias with the standard error: it needs known outcome bounds, a continuous outcome often has none, and the verdict would change with n.

**Does zero tolerance withhold too much? No.**

- *Rounding.* On these fits the point at `V = 0` in the centred coding has a share of at most 2e-18. The largest rounding share in 60 fits with empty regimen cells was 5e-32. A limit of 1e-10 on the squared share leaves wide room.
- *What is lost.* In the centred coding, the intercept. The curve at `V = 0` keeps its interval, and so does the intercept of the uncentred coding.
- *Working models.* Their share is close to p and not p², so the centred intercept is already withheld at p = 2%. The new limit changes them only below about 1%.

**Smallest fix, tried.** In `DecidingDesign.unestimable_shares`, keep the 1% rule for `lost` (directions that one unit sets, a true variance share). For `unread`:

```python
# No outcome informs the direction, so its error has no bound and any loading counts.
out = np.where(read > UNREAD_LOADING * total, 1.0, out)  # UNREAD_LOADING = 1e-10
```

`unread` also holds the silent cells of longitudinal models. There too the coefficient has no finite solution, so the same rule fits. The 193 tests of the four directly affected modules pass. The docs sentence "more than 1% of its variance" changes for these two cases.

**Test.** The empty-cell test with the modifier centred, at a share of 5%: the intercept is withheld and the curve at `V = 0` is shown. It fails today.

**Study.** No gated number changes. In 25 fresh fits of each cell (10 of each hazard cell, 60 of `regimen_gap`), only two fits, both of `regimen_gap`, had an unread direction, and no coefficient had a share between 1e-10 and 1%. On the survival design with a silent thin cell, the shares are 0.25 or more, or below 1e-30. The rule would therefore withhold the same estimates.

### 2. The joint test rebuilds the missing direction

**Confirmed. Major.** `heterogeneity_test` refuses only when a tested coefficient is withheld by its own share.

**Reproduced.** Three patterns, the third with treated rows only (150 of 1,500), continuous outcome, constant true effect:

| coding | shares of the two slopes | joint test, one outcome model | joint test, a model for each arm |
| --- | --- | --- | --- |
| the reviewer's | 0, 0.12% | p = 0.11 | T = 1,764, p < 0.0008 |
| levels 0, 1, 10 with D and D² | 0.005%, 0.55% | p = 0.11 | T = 14,243, p < 0.0008 |
| indicators | 0, 50% | refused | refused |

**How natural must the basis be?** The reviewer's basis is contrived. A quadratic in a skewed modifier with three values is not. With values 0, 1 and k, both slopes pass from k = 8 on (0.88%), and at k = 20 the share is 0.13%.

**Under the null.** The effect is constant, so 5% of the tests should reject:

| outcome and coding | fits | one outcome model | a model for each arm |
| --- | --- | --- | --- |
| continuous, either slope coding | 100 | 0.27 | 1.00 |
| binary, D and D², n = 2,000 | 200 | 0.505 | 0.94 |

In the binary fits every coefficient reads `supported` (`T49.pooled` or `T49`). In one such fit the two slopes have p-values 0.56 and 0.65, and the joint test gives T = 147 and p = 1e-32. The scalar intervals can fail too: in the continuous fit with a model for each arm, D² has p = 1e-15 when its true value is 0. That is finding 1 again.

**Before these fixes.** `f419db36` gives the same joint statistic, and it also ran the test in the indicator coding. So this is not a regression. It is not a blocker because it needs an empty arm and this kind of basis together. It is major because the p-value is wrong without limit and nothing on the test says so.

**Smallest fix, tried.** The fix of finding 1. If no tested coefficient loads on the empty cell, no combination of them does. With it, all three codings refuse in every fit (20 fits each). The generalized eigenvalue that the reviewer proposes is then not needed for empty cells. It would matter only for `lost` directions, and there the reference already sets the unit's total to 0 in its own draws.

**Test.** Both codings of three patterns with the third all treated: both must refuse. The D, D² coding fails today.

**Study.** No change. The joint tests of the study use a basis with the continuous X, which is not saturated, so no empty cell is looked for.

### 5. The bootstrap summary of a withheld estimate

**Confirmed. Minor, and older than this row.** `results.py:2628` sets `diagnostic` from the fit's own declaration and the boundary node, and not from the estimate's status.

**Reproduced.** The slope of finding 1 with the uncentred `V` and `n_bootstrap=60`: estimate 0.050, status `few_deciding_units_plugin`, p-value withheld.

- `estimate.bootstrap.diagnostic` is `False`. `estimate.bootstrap.summary()` prints "SD of replicates 0.11, percentile lower -0.21, percentile upper 0.22". The diagnostic form would say "percentile range lower (diagnostic)".
- Its notes say that the fitted result's summary decides whether the interval is a confidence interval, and that the interval is experimental.
- The result's summary does say so: "a diagnostic, not a confidence interval, as the fit withholds that interval". `to_dict()` uses `bootstrap_sd` and `bootstrap_range_lower`.
- A contrast that is withheld has the same gap.

**What the docs promise.** `inference.md` says that the field is `True` when the estimate supplies no inference. The docstring of the class says that only the collaborative fit sets it. The two disagree, and the code follows the docstring.

**Older.** The merge base gives the same output for a slope withheld as `constant_arm_cell_plugin`. The new status only adds cases.

**Why minor.** A user must open the attached record by itself. That record is already labelled experimental and points to the result.

**Smallest fix, tried.** Set `diagnostic` when `not estimate.supplies_inference`, in `attach_bootstrap` and in `derived_bootstrap`. Add a field `withheld`, for two reasons: the printed reason would otherwise name the collaborative fit, and a dense contrast of two withheld coefficients must not take over their flag. The tests of the bootstrap and projection modules that I ran pass (737). One more failed: it reads study data that a lean checkout lacks, and it fails without the fix too.

**Test.** A withheld slope with `n_bootstrap`: the field, the standalone summary and the result's summary agree, and a dense contrast of two withheld coefficients is not a diagnostic. **Study.** It has no bootstrap interval, so no change.

### 6. The joint reference pools blocks that are solved apart

**Partly confirmed. Minor.** The reviewer's working law is right. The record keeps one matrix a unit and not the block that solved it, so the reference removes one fitted total where the fit removed one a block.

**Working law.** Shipped corrected curves and shipped reference, normal errors, 10,000 samples (standard error 0.002), rejection at 5%:

| design | solved in blocks | solved together |
| --- | --- | --- |
| 5 levels, 4 blocks, 2 rows a level and block | 0.096 | 0.048 |
| 5 levels, 5 blocks, 2 rows, one dense level | 0.103 | 0.053 |
| 5 levels, 4 blocks, 3 rows | 0.061 | 0.049 |
| 5 levels, 4 blocks, 4 rows | 0.056 | 0.049 |
| 9 levels, 5 blocks, 4 rows, one dense level | 0.059 | 0.051 |
| 5 levels, 5 blocks, 8 rows, one dense level | 0.053 | 0.052 |

The chi-square rejects 0.18 to 0.19 on the first two designs. The error is large only at two rows a level and block, about 10 rows a level in all.

**Real fits.** Null true, n = 800, five levels, declared propensity, 400 fits a cell (standard error 0.011):

| rows a level | targeting | rejects at 5% | the same rows, one block |
| --- | --- | --- | --- |
| 8 | four strata | 0.043 | 0.083 |
| 12 | four strata | 0.018 | 0.030 |
| 16 | four strata | 0.040 | 0.058 |
| 24 | four strata | 0.037 | 0.050 |
| 40 | five folds | 0.030 | 0.045 |

No blocked fit rejects too often. Fold targeting at 12 to 24 rows a level gave no test at all: in the fit I opened, a coefficient was withheld. At 16 rows a level the thin coefficients carry the few-rows label.

**Fix.** One sentence in the limits of the joint test: with `strata=` or fold targeting the reference counts one fitted total, and with about two rows of a level in each block it can reject up to 10% at 5% under its working law. Drawing each block apart is the full fix. I did not try it, and the real fits do not call for it. If it is built, the test is the first row of the working-law table. **Study.** Its fits use neither strata nor fold targeting, so no change.

### 9. A repeated contrast loses the sparse-arm label

**Confirmed. Minor.** `as_reported` (`results.py:1372`) returns a draw unchanged when its visible status equals the report's. The arm label has reached only the report's `design_status`.

**Reproduced.** Continuous outcome, n = 1,000, 115 treated under strong confounding, coding `U = 1 - 2V` with `V = 1` on one row, contrast intercept + U:

| splits | estimate | standard error | status | label | p-value |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.518 | 0.121 | `sparse_arm_plugin` | `experimental` | 0.0011 |
| 3 | 0.523 | 0.118 | `influence_curve` | `experimental` | 0.0008 |

In the repeated fit both coefficients have `design_status` `sparse_arm_plugin`, and all three draws have `influence_curve`.

**How often.** In 60 repeated fits built to reach it, 38 had the arm label on withheld coefficients. In 37 of those the contrast still took the label, from its own count of rows. One lost it.

**Why minor.** The interval is the same with and without the label. A custom contrast of projection coefficients read `experimental` in every fit I made, so no `supported` label comes of it. Only the status and the reason are wrong. At `f419db36` the single split lost the label too, so the fixes left a gap and did not open one.

**Smallest fix, tried.** In `as_reported`, when the report is withheld for few units, give the draw the precedent of its own `design_status` and the report's, also when the visible statuses match. The case above then reads `sparse_arm_plugin`. The projection tests pass, with the test on draws that disagree among them.

**Test.** A repeated version of `test_a_contrast_of_withheld_coefficients_reads_the_arm_label_of_the_fit`. **Study.** It uses one split and no such contrast, so no change.

### What was not checked

- The registered study, the full suite, lint, types and the docs build.
- Clustered fits for findings 1, 2 and 6, and the log-ratio scale.
- A full survival fit with a silent cell under the new limit: the shares were computed on the design alone.

---

## Part 2. Findings 3, 4, 7, 8 and 10

Code: cleverly-tmle `b5268477`, the fixes since `f419db36`. Method: the shipped functions, and small fits through `LTMLE`, `SDR`, `IPSI`, `BlipProjection` and `TMLE`. "Without the rule" means the same fit with the silent-cell scan (`constant_cells`) switched off, which is how these fits behaved at `f419db36`. The fixes were tried in a scratch copy. No registered study and no full suite was run. Findings 1, 2, 5, 6 and 9 are not judged here.

| # | finding | verdict | reviewer | severity here | known before |
| --- | --- | --- | --- | --- | --- |
| 3 | two linear programs miss a separable cell | confirmed, only at a scale ratio of about 1e-4 or smaller | blocker | **minor** | in part: review 6 found the two-group case and added the second program |
| 4 | the identity link withholds sound estimates | **not a defect**: the withheld intervals undercover | blocker | none; one sentence of the docs could say more | yes, a deliberate choice in the docs and in the plan |
| 7 | the number of outcome values does not decide separation | partly confirmed: the log link case is real, and also occurs with a logit link and proportions; the other two are not defects | major | **major**, at the low end | no |
| 8 | rank and solver tolerances | confirmed as arithmetic; the fit is numerically separated there, so withholding is right | major | **nit** | in part: the tests stop at a gap of 1e-6 |
| 10 | a dead coordinate refuses a valid test | confirmed in the function; no public call reaches it | minor | **nit** | no |

**Fix before the merge: 7.** The fix is short and also covers what the docs now say about two values. Finding 3 is a loop in place of an `if`, and fits the same commit. 8 needs one line at most. 10 may be left.

**No fix can change a gated number or label of the study, and none needs it to run again.** I fitted 358 samples from the study's laws, up to 12 in each of 30 cells, with the shipped code and with all the fixes together. Every estimate, standard error, status, degrees of freedom and joint p-value was identical. The reasons are given under each finding.

---

### 3. Two linear programs do not find every separable cell

**Confirmed. Minor.** `_projection_leverage.py`, `_inside`.

**Reproduced.** On the reviewer's eight rows the shipped scan finds 6 separated cells. One program for each cell finds all 8. Through `constant_cells`, with the intercept and a varying cell at the origin, the share of `z` reads 0 where it should be 0.98. So a miss **shows** a coefficient that should be withheld.

**How extreme it must be.** The last entry of the reviewer's design is 1e-5 of the other entries. At 1e-4 and above the shipped scan finds all 8. Against one program for each cell:

| designs | tried | with a separated set | shipped misses | misses with the fix |
| --- | ---: | ---: | ---: | ---: |
| small whole numbers, 4 terms | 1,500 | 993 | 0 | 0 |
| intercept, dose, 3 normal covariates | 800 | 231 | 0 | 0 |
| the same, lognormal covariates (log SD 2) | 800 | 197 | 0 | 0 |
| cubic in an unscaled age, with a product | 800 | 308 | 0 | 0 |
| 3 to 5 groups that compete for one direction, ratio 1 to 10^-3.5 | 1,500 | 1,500 | 0 | 0 |
| the same, ratio 1e-4 | 300 | 300 | 129 | 0 |
| the same, ratio 10^-4.5 to 1e-6 | 900 | 900 | 900 | 0 |

One cubic design had one cell more than the reference, with the shipped code and with the fix alike. That is the tolerance of the reference.

**Why not a blocker.** A user needs three or more groups of silent cells that all depend on one direction, and a term whose value in the linking cell is 1e-4 of its size elsewhere. Ordinary designs, skewed ones included, gave no miss. At `f419db36` nothing was withheld, so a miss is the old behaviour. I made no real fit of this design, since I rate it below major.

**Smallest fix, tried.** Repeat the second program on the cells still behind until none moves. **Test:** the reviewer's rows at 1e-3, 1e-5 and 1e-6.

**Study.** No change. The scan reaches the program only in the survival cells, and every sampled call there used one program. On 2,500 random patterns of values over the survival cells, and 2,500 over a dose-by-V design, the shipped scan, the fix and the reference agree everywhere.

### 4. The identity link

**Not a defect.** The least-squares solution is finite, as the reviewer says. But the withheld interval is wrong.

**Why the docs' reason holds.** `LTMLE` and `BlipProjection` fit a binary outcome with a *logistic* fluctuation, whatever the link of the working model. The link enters only in the projection afterwards. In a separated set the targeted means run to 0, 0, 1, 1, and the outcome residuals vanish. The reviewer's residuals 0.1, -0.3, 0.3, -0.1 are the lack of fit of the line. They are not outcome noise, and in the fit below they add nothing to the standard error.

**Reproduced.** The reviewer's exact design is refused before the scan: "every follower of regimen(s) ['d0', 'd1', 'd2', 'd3'] holds one outcome value, 0 or 1". So I put the four doses in 60 rows with `V = 1`, beside 800 rows with `V = 0` and varying outcomes. Identity link, terms `1, dose, v, v:dose`:

| estimate | `LTMLE` | standard error | with the rule | without it |
| --- | ---: | ---: | --- | --- |
| intercept | 0.2808 | 0.02820 | `influence_curve` | `influence_curve` |
| dose | 0.1065 | 0.01489 | `influence_curve` | `influence_curve` |
| `v` | -0.3802 | 0.02820 | withheld, `few_deciding_units_plugin` | `influence_curve` |
| `v:dose` | 0.2931 | 0.01489 | withheld, `few_deciding_units_plugin` | `influence_curve` |

The standard error of `v` equals that of the intercept to every digit shown. The 60 rows add no variance at all.

**Is the withheld interval a good one? No.** Coverage without the rule, given the pattern 0, 0, 1, 1. The true cell means are set so that the pattern has probability 1/4.

| fit | rows a cell | fits | coverage of the main term | of the slope | status without the rule |
| --- | ---: | ---: | ---: | ---: | --- |
| `LTMLE`, identity | 5 | 200 | 0.16 | 0.04 | `influence_curve` |
| `LTMLE`, identity | 15 | 200 | 0.84 | 0.77 | `influence_curve` |
| `SDR`, identity | 5 | 200 | 0.94 | 0.28 | `sparse_arm_plugin` |
| `SDR`, identity | 15 | 200 | 0.93 | 0.82 | `influence_curve` |
| `BlipProjection` | 8 | 100 | 0.36 | 0.14 | `influence_curve` |

The blip fits have a mean slope of 0.400 with standard error 0.011, against a truth of 0.366. The rule withholds both terms in all 100.

`SDR` has no fluctuation, so its residuals are small and not 0. The interval is still too narrow.

**Deliberate.** The docs say that the rule does not depend on the link, and plan section 2 (rev 8) applies it to `BlipProjection`. Silent cells that no direction separates (0, 1, 0, 1) keep their interval, as review 5 asked, and did so here.

**The reviewer's fix would bring the bad intervals back.** Do not take it. In the docs, one clause would help: the fluctuation is logistic under every link, and an `SDR` fit shows too little variance rather than none.

**Study.** No change. Its identity-link outcomes are continuous.

### 7. The number of outcome values

**Partly confirmed. Major, at the low end.** The three cases differ.

**Two values inside the range (0.2 and 0.8): not a defect.** The fitted logits are finite, as the reviewer says. Yet a cell with one value still hides its variance. On the thin design of finding 4, given the separated pattern and with an identity link, coverage without the rule is 0.87 and 0.78 for `LTMLE`, and 0.84 and 0.78 for `SDR` (200 fits each). With all rows in such cells and a logit link, the fit without the rule reports a slope of 1.1701 with standard error 0.00000 and status `influence_curve`. Withholding is right.

**More than two values, with cells at the end of the link's range: a real gap.** The scan stops when it sees a third value. Four doses with `V = 1`: varying positive outcomes at dose 0, and only zeros at doses 1, 2 and 3. Slope of `v:dose`, 60 rows a dose, a single draw:

| outcome, link, bounds | folds | estimate | standard error | shipped label | with the fix |
| --- | ---: | ---: | ---: | --- | --- |
| count, log, `q_bounds=(0, 12)` | 1 | -4.054 | 0.110 | `influence_curve`, shown | withheld |
| the same | 5 | -4.061 | 0.112 | `influence_curve`, shown | withheld |
| proportion, logit, `q_bounds=(0, 1)` | 1 | -5.835 | 0.170 | `influence_curve`, shown | withheld |
| the same | 5 | -5.849 | 0.171 | `influence_curve`, shown | withheld |

Coverage of that slope, in 80 fits each, given the zero cells:

| case | 15 rows a dose | 60 rows a dose |
| --- | --- | --- |
| count, log link | 0.00, `sparse_arm_plugin` | 0.39, `influence_curve` |
| proportion, logit link | 0.00, `sparse_arm_plugin` | 0.00, `influence_curve` |
| count, identity link | 0.95 | 0.99 |

The last row is why the identity link should stay out of the extension.

**What stops it first.**

- The support reads `experimental`, never `supported`.
- The fit warns "epsilon ran away, the signature of separation", but still prints the interval.
- With automatic bounds the log and logit fits stop with a bare `LinAlgError: Singular matrix`. No number comes out, but the message is poor. It also occurs without the rule.
- `SDR` with a log link refuses, because its projection does not converge.
- A regimen that holds only zeros under bounds that start at 0 is refused. So the zeros must lie in a subgroup.
- A saturated model is caught already, by the leverage part of the rule.

**Why major and not a blocker.** This is the failure that the silent-cell rule was written to stop, with a plain label and coverage near 0. It needs a count or a proportion, a log or logit link, declared bounds that touch 0 or 1, at least two empty cells in one subgroup, and an unsaturated model. A cross-fitted continuous outcome asks for bounds, so the bounds are natural. It is **not a regression**: the same fits gave the same intervals at `f419db36`.

**`SDR` and `IPSI` read follower outcomes, not the transforms: not a defect in the fits I made.** The scan errs only towards withholding when followers are silent, and the `SDR` rows under finding 4 show that this is right. `IPSI` with 60 rows of `V = 1` and no event: withheld with the identity link, refused with the logit link. If the transforms themselves have no finite projection, the fit refuses ("did not converge").

**Smallest fix, tried.** Pass the ends of the link's range to the scan: 0 for a log link, 0 and 1 for a logit link, none for the identity link. With more than two values, the silent cells at an end form the candidates, and every other cell counts as varying. The two-value rule stays as it is. The docs sentence "Or the outcome has two values" needs the new case.

**Test.** Positive varying outcomes at dose 0 and zeros at doses 1 and 2: the slope is withheld with the log link's end and kept without it. A whole fit of the count case above should go beside it. I ran that fit as a probe, not as a test.

**Study.** No change. Its logit working models over regimens have binary events, and its other longitudinal outcomes are continuous with an identity link. The point fits do not use this scan.

### 8. Rank and solver tolerances

**Confirmed as arithmetic. Nit.** The error goes towards withholding, and there it is the better answer.

**Reproduced.** Both outcomes at `x = 0` and at `x = gap`, only successes at `x = 1`. The scan returns nothing down to a gap of 2e-6, and withholds the slope from 1e-6. In a real logit fit (900 rows, two regimens, the pattern in the treated regimen):

| gap | estimate `ax` | standard error | shipped label |
| --- | ---: | ---: | --- |
| 0.5 | 2.995 | 0.325 | `influence_curve` |
| 0.01 | 8.208 | 0.786 | `influence_curve` |
| 1e-4 | 7.765 | 0.238 | `influence_curve` |
| 1e-5 | 7.764 | 0.238 | `influence_curve` |
| 1e-6 | 7.764 | 0.238 | withheld |
| 1e-7 | 7.764 | 0.238 | withheld |

From 1e-4 down the number does not change. The fluctuation has run to its bound, and the fit warns "epsilon ran away". A finite solution exists on paper, but the fit does not reach it. The withheld number is not a good one.

**The reviewer's fix would make this worse.** An exact rank of the design would show the last two rows again. If anything, the scan withholds too late, at gaps from about 1e-5 to 1e-4. That needs two columns of values almost equal next to the rest, and the warning fires.

**Scale.** A shift alone, such as a covariate near 1e6 with steps of 1, would also trip the scan. The rank check of the working model refuses such a fit first, already at a shift of 1e4: "collinear across the regimens".

**The other direction.** Two separated groups are found whole down to a gap of 1e-7. At 5e-8 one border cell is missed, and at 1e-8 both. The coefficient could then be shown. No real design needs that.

**Solver.** `_farthest` does not read the solver's status. I saw no failed program with a vector, and none of these programs has an iteration limit. **Smallest fix, tried:** return no answer unless `solved.status == 0`. The caller then withholds. **Test:** a stubbed solver with status 4 gives no answer.

**Study.** No change. Its features are 0 or 1, or small whole numbers, apart from the continuous modifier of the point fits, which do not use this scan.

### 10. A dead coordinate in the whitening

**Confirmed in the function. Nit.** `_joint_reference.py`, `_whitened`. With working variances 1, 1, 0 and the row `(1, 0, f)`, the function accepts `f` up to 9e5 and refuses 1.1e6.

**No public call reaches it.** `joint_p_value` has one caller, `heterogeneity_test`. It passes the reported coefficients of the projection, so each row is a unit vector: 1 on its own coefficient and 0 elsewhere. A real fit with `V` and `X` passed `(0, 1, 0)` and `(0, 0, 1)`. The loading on another, dead coefficient is always 0. A dead coefficient that is itself tested must be refused, and is.

The scale of a covariate does not reach it either. With `X` in units of 1e-8 the rank check refuses the fit.

**The reviewer's fix is incomplete.** Using the actual spreads alone lets a dead tested coefficient through. It broke 8 of the 10 cases of `test_a_tested_term_without_variance_is_refused`, because rounding error is above a threshold of 0. The version I tried also requires a positive spread, and passes all of them. **Test:** the row above gives the p-value of the same row without the dead loading.

**Study.** No change. The joint cells were identical in the paired fits.

### Tests run on the scratch copy

All four fixes together, with new cases for each: `test_working_model_constant_cells.py`, `test_joint_reference.py`, `test_projection_wald.py` and `test_longitudinal_projection_pieces.py` pass (112 and 23). The new cases fail on the reviewed code, apart from the control at a ratio of 1e-3. The zero-cell cases fail there because the scan has no such argument yet. The rest of the suite was not run, and the docs were not changed.
