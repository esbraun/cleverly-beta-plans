# X341: check of the independent review

Checked at cleverly-tmle `deaf7055` against the merge base `45645f68`. The review read `3669e165`. The one later commit changes no library code.

| # | finding | their rating | verdict | severity here | known to the row | blocks the merge |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Isotonic calibration passes the column-count gate | blocker | confirmed | **major** | no | yes |
| 2 | An older saved fit regains a license | blocker | not a defect | none | the fallback is deliberate | no |
| 3 | The learned-rule displacement is on the wrong scale | major | confirmed | **major** | no | yes, for the published figures |
| 4 | The plain added bias mixes two standard errors | major | partly confirmed | minor | no | no |
| 5 | The regret statement needs a stronger condition | major | confirmed | minor | no | no |
| 6 | The tests do not hold the numbers and the evidence | major | partly confirmed | minor | partly: 11 fits were compared by hand | no |
| 7 | Conditional draw counts are not stated | minor | confirmed | minor | partly: the 874 of 1,160 is in the diagnostic's docstring | no |
| 8 | The polynomial test accepts a changed count | minor | confirmed | minor | no | no |

Totals: 0 blockers, 2 majors, 5 minors and 1 finding that is not a defect. The tried patch fixes 1, 3, 4, 5, 7 and 8, and the text part of 6. The decision to withdraw the label stands in every case.

All runs are seeded. "MC" is the Monte Carlo standard error. The scripts and the tried patch, against `deaf7055`, are in [evidence-review/](evidence-review/).

## 1. Isotonic calibration

**Confirmed. Major.** A logistic treatment model calibrated by isotonic regression is read as 10 columns on 10 covariates, with no uncounted model. The count is finite, neither infinite nor `None`. The limits read licensed at the merge base and at `deaf7055` alike, so the gap is older than this row. The row's own rule should have closed it, because the page says that a row covers a fit only when the named model has a count.

**What the earlier rows decided.** X326 made a calibrator around a pipeline infinite. It kept a calibrator of a bare scikit-learn linear model at that model's count, and its last implementation review called that reading right. Neither X326 nor X328 names the isotonic method. The code gives the reason "whose settings add no column", which is true of a sigmoid and false of a step function.

**Size.** Paired draws on law C5 at n = 2,000, cf_y 0.3 and cf_d 0.2, 95% one-sided limits, 3,000 draws. "Added" is the bias of the end beyond its estimate, in standard errors of the end with the true nuisance functions. Coverages have MC .003 to .006.

| treatment model | target | bound refused | licensed | added bias, lower and upper | coverage of the licensed limits | median width of the standard error |
| --- | --- | ---: | ---: | --- | --- | ---: |
| plain logistic | ATC | 0% | 100% | +0.10, -0.10 (MC .002) | .947, .942 | about 1 |
| sigmoid calibration | ATC | 0% | 100% | +0.07, -0.07 (MC .002) | .950, .946 | about 1 |
| isotonic calibration, default 5-fold ensemble | ATC | 12% | 75% | **+3.21, -3.21** | .976, .972 | 4.5 |
| the same | ATE | 20% | 51% | +2.35, -2.35 | .949, .938 | 1.9 |
| the same | ATT | 21% | 68% | +1.44, -1.44 | .935, .929 | 1.5 |

- On the binary law B5 (1,000 draws) the licensed limits cover .960 and .967 for the ATC, .938 and .921 (MC .012) for the ATE, and .928 and .907 (MC .011) for the ATT.
- At n = 8,000 on C5 (300 draws) every ATC bound is licensed. Its added bias is 2.4 standard errors, and it covers .950 and .917 (MC .016).
- The isotonic steps reach probabilities near 0 and 1. That drives nu^2 down and inflates the standard error, and the second effect hides most of the first in the coverage.
- The refused bounds have a negative nu^2.

**Severity.** This is a gate that passes for the wrong reason, which a strict reading of the definition calls a blocker. It is rated major because the license was there before this change, no number is wrong, and the measured coverage of the licensed limits is .91 to .98, close to the study's band of .92 to .98. The bias itself is five to eight times that of boosting, so it must be fixed before the merge.

**Other wrappers.** Every scikit-learn transformer that can be built without arguments was read in front of a logistic model, and every classifier and regressor alone. About 30 named compositions were read too. Isotonic calibration of a bare linear model is the only gap, alone, behind a product step, or as one candidate of a Super Learner.

| form | reading |
| --- | --- |
| sigmoid calibration of a linear model | the count of the model, which is right: it adds two coefficients |
| calibration of a GLM, a pipeline, a search or a frozen model | infinite, so refused |
| calibration of a forest | uncounted, so refused |
| stacking, voting, bagging, AdaBoost, one-vs-rest, `TransformedTargetRegressor` | infinite |
| kernel approximations, neighbour transforms, tree embeddings, binning, target encoding, feature unions | infinite |
| splines and products | their columns. Quantile knots move, but the number of columns is fixed |
| column scalers, the quantile transformer included | one column each. They do not read the treatment or the outcome |
| cleverly's own `calibrate_propensity` | it changes the variance and not the mechanism that the bound reads |

**Smallest fix, tried.** `_reading` marks a calibrator with `method="isotonic"` as a part with no count, and keeps the count of the model inside. The printed clause, the row sentences, two docs sections and the user guide name isotonic calibration. Tests cover isotonic and sigmoid calibration through the public API and in the learner walk. Taking the new line out makes 5 tests fail.

## 2. An older saved fit

**Not a defect.** The project keeps no backward compatibility for saved results, and an artifact from before the change is the only input that shows this. A fix would be the migration code that the project's rules forbid.

Every same-version route was tried with a forest in the fit and the learner then replaced by a logistic model: the live result, pickling, `dumps` and `loads`, a shallow and a deep copy, each with 1 and with 3 repeated splits. All 10 keep `{"treatment"}` and stay unlicensed. `TMLEConfig.uncounted_models` is set in the one place that builds a point result, and the other place that replaces its config keeps the field. The fallback to the live estimator runs only for a result with no record. The control in the test documents that and needs no change.

## 3. The learned-rule displacement

**Confirmed. Major.** The limits of a cross-fitted learned rule start from the estimate plus or minus s times sigma times the mean of the fold norms (`_limit_scale`, `_clamped_limit`). The printed end uses the norm of the combined rule, which is never larger in the population. Both probes subtract the target of the limit from the printed end. The derivative in `rule_probe.py` also uses one aggregate norm where each row needs the norm of its own fold.

Both probes were rerun in full on the committed draws. The coverages, the draw counts and the refusals come out exactly as committed. At cf_y 0.3 and cf_d 0.2, in standard errors:

| law | end | published shift | shift of the start of the limit | beyond the estimate |
| --- | --- | ---: | ---: | ---: |
| the study's law S1, boosting less the study's learners, 1,499 draws | lower | +0.257 | +0.046 (MC .015) | **+0.020 (MC .003)** |
| | upper | -0.151 | +0.008 (MC .015) | **-0.021 (MC .003)** |
| second law, against the exact curve, 874 draws | lower | +0.221 | +0.199 (MC .011) | +0.198 (MC .009) |
| | upper | -0.229 | -0.206 (MC .012) | -0.208 (MC .009) |

On S1 the published shift was almost all the gap between the two norms. In 700 of these draws that gap was 0.42 to 0.44 standard errors with boosting and 0.16 with the study's learners.

**What changes in the text.** "Boosting moved the ends in by 0.15 to 0.26 standard errors" is wrong for S1, where the bound adds 0.02. It becomes 0.20 to 0.21 on the second law alone. Finding 5 of the plan, "the learned-rule rows show the bias", holds on one law and not on both.

**What stands.** The coverages (.945 on S1, .923 and .930 on the second law) compare the reported limit with the right target and do not move. The decision to withdraw the label stands too. It rests on the missing count and the theory, and the second law still shows an inward bias and coverage about 2 to 3 MC errors below .95.

**Smallest fix, tried.** Both probes read the start of the limit with its own standard error, and the second one uses the norm of each fold. `summary.csv` gets the new shift and a `beyond` for its 8 learned-rule rows. The other columns stay. The page and its reading test follow. The old file makes the new test fail.

## 4. The plain added bias

**Partly confirmed. Minor.** The algebra is right. The difference between the two definitions is the shift of the estimate times (1 less the ratio of the two standard errors). That ratio is .950 for the ATC and .966 for the ATE on C5, so only lines whose estimate moves are touched.

| line of the table | ATC lower, published | ATC lower, one scale |
| --- | ---: | ---: |
| forest for both models, n = 2,000 | -0.09 | -0.07 |
| boosting, n = 8,000 | +0.08 | +0.09 |
| forest, n = 8,000 | +0.02 | +0.04 |
| boosting, n = 32,000 | -0.04 | -0.01 |

- These four values are the committed ones moved by the formula. A rerun of 250 draws with forests for both models gives -0.102 and -0.080 (MC .012).
- For boosting of both models at n = 2,000 the rerun gives +0.386 and +0.385. For the treatment model alone it gives +0.629 and +0.627.
- No entry moves by more than 0.03, and no sentence of the page changes its meaning. "The bound adds nothing, or pushes the ends out" for the forest and for boosting at 32,000 rows still holds.
- For a binary outcome the distance from the end to the limit is not symmetric. The ratio is .94 at the lower ATC end and 1.00 at the upper one, so the divisor is off by a few percent. This is also too small to matter.

The coverages and the decision do not depend on this quantity.

**Smallest fix, tried.** The page and the docstrings say what is divided by what, and that one scale moves no entry by more than 0.03. The raw draws are not kept, so recomputing the column would need every plain probe again. That is not worth its cost.

## 5. The regret of the learned rule

**Confirmed. Minor.** The counterexample is right. The mean squared error is 4e^3/3 and the regret e^2/2, a ratio of 3/(8e), or 37.5 at e = 0.01. It attains the known general rate: with a bounded density at zero the regret is of order (mean squared error)^(2/3), or of the largest squared error. The order d/n needs an error that is also small near the switch, as for a correct model with d columns.

The error is in the reason and not in the rule. The outcome model is still the one to name, and an arbitrary learner is a stronger case for a count, not a weaker one. The regret lowers the estimate, so it is the upper limit that can cover too little.

**Corrected sentences.**

- "For a correct linear or logistic outcome model with d columns the regret is of order d/n when the difference between the arms' risks has a bounded density at zero, where the rule switches. For another model that density is not enough, because an error that sits near the switch can give a regret much larger than the mean squared error."
- In the table: "the regret of the learned rule lowers the estimate, so the upper limit can cover too little. The regret comes from the error of the outcome model where the rule switches, and it can be larger than the mean squared error."

## 6. The tests

**Partly confirmed. Minor.**

- **The numbers do not move.** 15 varied fits were run on both revisions: linear, boosted, forest, isotonic, ensemble, identity step, binary, in sample, repeated splits, a learned rule, and missing outcomes with their tilts. All 1,355 recorded lines are identical, with floats compared as exact hexadecimal. They hold estimates, standard errors, intervals, bounds, limits at two levels and two strengths, robustness values and tilted intervals. The patched tree gives the same lines.
- **The repository does hold these numbers.** A mutation that widens every standard error of a limit by 1% passes the row's two new modules (61 tests), as the review says. It fails 34 tests of the four modules that own the limits. A second set of fixed witnesses is not needed for a change of labels.
- **The default-strength figure is not held.** Changing "0.925 or more" to "0.950 or more" on the page passes. The patch reads the figure from the page, and the same mutation now fails.
- **The reading tests cannot see a wrong definition in a probe.** That is true of every such test. The patch corrects the definitions instead.

## 7. The counts

**Confirmed. Minor.** Against `summary.csv`: 3,998 of 4,000 and 599 of 600 for the ATC with boosting, 1,499 paired draws on S1 (of 1,500), and 874 of 1,160 on the second law. The default booster got no bound of the ATE, ATT, ATC and `ey1` in 150 fits, and 63 of 150 were refused for `ey0`.

The reason for the refusals is right. In 30 new fits with the default booster, 89 of 90 bounds of the ATE, ATC and ATT were refused, all for a negative nu^2. The test infers this from absent rows, as the review says.

**Smallest fix, tried.** The page states these counts, two tests hold them, and the docstring says that a target with no bound has no row for its ends. Keeping the refusal text in the summary would need the raw files and is not worth a rerun.

## 8. The polynomial test

**Confirmed. Minor.** Dropping the condition on `include_bias` changes the count of a bias step before a two-knot spline from 20 to 10, and all 280 tests of the module pass. No label could go wrong: 10 is the true rank, so the changed count would still be right. The patch pins the count of every excluded form, `(0, 1)` included. The same mutation now fails 6 tests.

## Extra findings

1. **No other licensed route was found.** With a boosted response model, a fit with missing outcomes is unlicensed cross-fitted and in sample. A missing treatment is refused cross-fitted and is unlicensed in sample.
2. **No counted fit was found that loses its label.** Plain and sigmoid-calibrated logistic models stay licensed, and so does a fit with boosting for the outcome alone.
3. **Naming the response model for O1 is correct.** The representer divides by the product of the treatment and response mechanisms, so the squared error of either pulls the ends in. The row is in sample, and the Donsker condition already refuses an adaptive response model, so no label moves. The `flexible_response` kind prevents a `KeyError` in the cause.
4. **Nit.** `tilt_probe.py` builds a polynomial or function transformer and drops it. It has no effect. The patch leaves it.

## What the patch was tested with

The patch applies to a clean `deaf7055`. The design-width, crowding, uncounted-learner and reading modules pass, and so do the prose tests. The bound, tilt, summary, cause, tier and link modules fail in 97 cases with and without the patch in a tree without the study data, and the lists of failures are the same. Formatting, lint and the type check of the two library files pass. The docs build, the docs impact run and the full suite were not run.

## Is a repeat review due?

**Yes, a narrow one.** The rule asks for a repeat when a fix changes any label. The fix of finding 1 withdraws a license from isotonic-calibrated models. The repeat reads that fix only: the calibrator branch of `_reading`, the clause and its tests. Finding 3 changes no estimate, limit, label or study, so the corrected text and its test close it. The minors need no repeat. No finding is a confirmed blocker. The hold stays for the repeat, because the fix changes a label.

## Answers of the row

The tried patch was read and taken at cleverly-tmle `c176e42c14bb`, with one bullet of the page reworded.

- 1, 3, 4, 5, 7 and 8: fixed as proposed. Finding 5 of the plan is corrected. The files in the plan's `evidence/` stay as they ran; the corrected probes and summary are in `tests/diagnostics/x341_uncounted_learners/`.
- 2: no change, for the reason given.
- 6: the default-strength figure is now held. No second set of fixed witnesses.
