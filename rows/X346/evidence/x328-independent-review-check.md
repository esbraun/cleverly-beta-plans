# X328: check of the independent review of the change

Reviewed change: cleverly-tmle `467d1647...8978dd6f`. Every finding is judged at `8978dd6f`. A session that did not write the change checked them.

**No blocker.** All eight findings point at something real. Six are overrated, and the input of finding 1 cannot be run as written.

**One major: finding 2.** The result keeps the caller's own learner and counts its columns again at every reading. If one pipeline is refitted at several degrees, every kept result is read at the last degree. The hole is older than this change, and so is the one in finding 1. The change withdraws licences, so no wrong licence is new.

**No number moves.** Estimates, standard errors, tilted intervals and limits are the same as at the base, bit for bit, in 14 fits.

| # | finding | verdict | reviewer | severity here | known before | when |
| --- | --- | --- | --- | --- | --- | --- |
| **2** | the licence follows the learner after the fit | **confirmed**, both directions, also after a reload | blocker | **major**, older than the change | no | before the merge, a few lines |
| 1 | a search can swap a forest for a wide linear model | partly confirmed: the review's input fails to fit. Three unusual routes do fit | blocker | minor, older than the change | no; X326 closed the same escape for other wrappers | with 2 |
| 5 | a treatment model with fewer covariates is counted with all | confirmed: 14 columns for 5 | major | minor, safe side | no | with 2 |
| 3 | the cap test fits the 4,000-row cell at 1,000 rows | confirmed; the caps are right | blocker | minor, a test | no | with 2 |
| 4 | the docs promise the bias of the cells | confirmed as a sentence | blocker | minor, text | yes: the plan holds the counterexample | before the merge |
| 6 | "more nuisance error makes a per-step reading reject less" | confirmed as a sentence; the exemption stands | major | minor, text | in part: the plan says "by analogy" | with 4 |
| 7 | the survival page states the old conditions | confirmed | minor | minor, text | no | with 4 |
| 8 | a comment says 33 columns for 23 | confirmed | minor | nit | no | with 2 |

---

Method: fits through the public API at the merge base, at `8978dd6f` and with the tried fix, on the same data. "The base" is `467d1647`. "Width" is the recorded column count d. The tilt cap on d^2/n is .025.

## 2. A learner changed after the fit

**Confirmed. Major.** Cross-fitted tilt, 5,000 rows, 2 covariates, gamma 1:

| fitted at | then | width read | d^2/n | licensed | with the fix |
| --- | --- | ---: | ---: | --- | --- |
| degree 4 | nothing | 23 | .1058 | no | no |
| degree 4 | pipeline set to degree 1 | **2** | .0008 | **yes** | 23, no |
| degree 4 | the same, saved and reloaded | **2** | .0008 | **yes** | 23, no |
| degree 4 | `estimator.outcome_learner` replaced by main terms | **2** | .0008 | **yes** | 23, no |
| degree 1 | pipeline set to degree 4 | **23** | .1058 | **no** | 2, yes |

- **A natural case.** `for d in (4, 2, 1): pipe.set_params(...)`, with each result kept, reads all three results at degree 1. In rising order the narrow fits lose their licence instead.
- **Against the base.** The base licensed the wide tilt in any case, so that wrong licence is only still open. The wrong withdrawal is new on these rows.
- **On the rows of X326** both directions exist at the base. A 65-column treatment model at 2,000 rows with 10 covariates reads 10 columns and is licensed after the change of degree. The check of X326 measured coverage of 0.77 to 0.89 for limits of fits with that many columns, at the stronger strength.

**Is this a contract the library has?** Only in part. The fit clones learners and never changes the caller's own. The support label and the configuration are stored at the fit. The learners are not: `result.estimator` is the caller's object.

**What else reads the live learner:**

- Whether an in-sample learner is adaptive. An in-sample forest becomes licensed after the learner is replaced, at the base too.
- The learner names in a configuration.
- Every refit through the result, such as a refutation. After the change, a refit gave .1685 where the fit gave .1661.

**Severity.** The licence is wrong for ordinary code, but only when a learner is changed after the fit. That is why it is not a blocker.

**Fix, tried.** The fit writes its column count into its configuration, and the reading takes that record. The other readers stay open and deserve a row: a copy of the learners in the result would also change what refits do.

**Test.** `test_a_learner_changed_after_the_fit_changes_no_reading`, both directions, with a reload. It fails on `8978dd6f`.

## 1. A search that swaps its model

**Partly confirmed. Minor.** The count does return "no columns" for the review's search. The fit itself fails:

> Pipeline.fit does not accept the sample_weight parameter.

`cleverly` always passes weights, and scikit-learn's search hands them to the pipeline. So at the default settings **no search around a pipeline can be fitted**, with any candidates.

| learner, 1,000 rows, degree 4 | fit | width | licensed | with the fix |
| --- | --- | ---: | --- | --- |
| the review's input | fails | | | fails |
| products, then a searched model, forest or logistic template | fails | | | fails |
| the review's input, metadata routing switched on | runs | **2** | **yes** | past the cap, no |
| products, then forest or logistic, routing on, forest template | runs | **2** | **yes** | past the cap, no |
| the same, logistic template | runs | past the cap | no | no |
| products, then a search over the first model of boosting | runs | **2** | **yes** | past the cap, no |
| a search over the library of a Super Learner | runs | **2** | **yes** | past the cap, no |
| products, then a search over a network's activation | runs | past the cap | no | no |
| a forest, searched over its own settings | runs | 2 | yes | 2, yes |

- **A list of estimators in a grid** is caught when the template is linear, and missed when the template is a forest.
- **On the rows of X326** the count behaves the same way. With routing on, a forest template with a logistic candidate behind 65 columns reads 10 and is licensed, at the base too.

**Severity.** Each open route needs a global scikit-learn switch or an unusual grid.

**Fix, tried.** Each value that a search tries is set on its template and counted. If any value leaves a linear model, or cannot be set, the fit is past the cap. A grid over a forest's own settings keeps its licence.

**Test.** Six forms of search in the count's own test. The three that swap a model fail on `8978dd6f`.

## 5. Fewer covariates for the treatment model

**Confirmed. Minor.** A recording learner counted the inputs. 5,000 rows, 4 covariates, treatment model of degree 2, main terms elsewhere:

| `treatment_covariates` | inputs received | built | width read | d^2/n | licensed | with the fix |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| none declared | 4 | 14 | 14 | .0392 | no | 14, no |
| two | 2 | 5 | **14** | .0392 | **no** | 5, yes |
| one | 1 | 2 | **14** | .0392 | **no** | 4, yes |
| an empty list | 1, all zeros | 0 | **14** | .0392 | **no** | 4, yes |

**Severity.** It only withholds a licence, and only when a restricted treatment model has products. It is new on these rows and older on those of X326.

**Fix, tried.** The treatment model counts the covariates declared for it. The other models keep the full set.

**Test.** `test_the_treatment_model_counts_the_covariates_declared_for_it`, with the response model as control.

## 3. The size behind the caps

**Confirmed. Minor, a test.** The committed tables give these sizes:

| study | rows of the cells | p | d | caps they give | caps in the registry |
| --- | --- | ---: | ---: | --- | --- |
| tilt, all primary scenarios but one | 1,000 | 2 | 5 | .004, .025 | .004, .025 |
| tilt, `in_sample_4k` | **4,000** | 2 | 5 | .001, .00625 | |
| in-sample bounds, every cell | 2,000 | 2 | 5, 9 | .002, .0125 and .0405 | the same |
| learned rules, every cell | 2,000 | 2, 3 | 5, 9 | .002, .0045, .0125 and .0405 | the same |

So every cap follows from the tables. The test fits `in_sample_4k` at 1,000 rows. When only the 4,000-row citations of a tilt row are kept, the reviewed test still passes.

**Fix, tried.** Each fit takes the size of its committed cell, and the smallest one must equal the row's floor. A control keeps the 4,000-row cells alone, and the caps no longer match.

## 4. What the docs promise

**Confirmed. Minor, text.** The learned-rule page says that the square root of n "holds the bias of a limit at the size it had in the cells". The plan's own fit contradicts this. At 3,000 rows with 2 covariates and weak overlap, with degree 2 in the treatment model alone, the ends are off by .15 standard errors (error .02), against .05 to .06 in the cell. That fit is inside both caps.

**Why minor.** The 95% limits still covered .946 to .967, so no licence is wrong. The caps bound a factor, not the bias.

| sentence | better |
| --- | --- |
| "which holds the bias of a limit at the size it had in the cells" | "so that the bias of a limit does not grow with n for a correct parametric model. Its size can still differ from that in the cells" |
| "The caps stop that growth" | "The caps hold that factor at the largest value of the cells", and then the weak-overlap fit with its numbers |
| "The two parts have opposite signs, so the drift is mild" | "The two parts have opposite signs and offset each other in part. The offset is small where one model holds most of the columns" |
| nothing on the regret's condition | "The regret is of order d/n when the difference between the arms' risks has a bounded density at zero, where the rule switches" |

## 6. The per-step sentence

**Confirmed. Minor, text.** As it stands the sentence is false. The death clock's per-step reading rejects 43 of 3,000 correct fits (CF1) and 888 of 1,000 fits that leave out a covariate's effect (CF2). That is the test working, not a false alarm.

**The exemption stands.** For a correct model, estimation noise gives the held-out regression nothing to predict. The plan's probe of the censored local test, which works the same way, rejected .02 to .03 with 3 covariates and 0 with 45. The per-step rows assume the same.

**Better sentence:** "The per-step rows have no such cap. A per-step reading asks whether a regression predicts the residuals of held-out units, and the estimation noise of a correct model gives it nothing to predict. That is measured on the censored local test and assumed here. A model that leaves out an effect is rejected more often, as CF2 to CF4 show."

The reasons in the test's table now say "measured" and "assumed". A test cannot tell whether a reason is true.

## 7. The survival page

**Confirmed. Minor, text.** The main description omits the squared cap. At 20,000 rows it admits 30 covariates, and the registry admits 9. The limitations table on the same page is right.

**Fix, tried.** The sentence names the cap of 0.0045. A test holds the boundary at 9 and 10 covariates.

## 8. The comment on 33 columns

**Confirmed. Nit.** The recorded width is 23: 14 terms of the covariates and 9 products with the treatment. **Fix, tried.** The comment is corrected and the test asserts 23.

## My own look

**Eleven ordinary learners** as the outcome model, 4 covariates, 5,000 rows. Coefficients are those of the fitted model, with the treatment's own column and, for the `GLM` class, an intercept:

| learner | coefficients | width | why they differ |
| --- | ---: | ---: | --- |
| logistic; scaler and logistic; lasso; grid search over C | 5 | 4 | the treatment |
| `GLM(interactions=2)` | 16 | 14 | the intercept and the treatment |
| scaler, degree 2, logistic | 20 | 18 | the treatment and its square |
| min-max scaler, products, logistic | 15 | 14 | the treatment |
| cubic splines, logistic | 35 | 24 | each input's bases sum to one; the treatment |
| random forest; boosting | none | 4 | the main terms of the other models |
| Super Learner of a GLM, degree 2 and a forest | | 18 | its widest candidate |

Every width is right.

**Numbers.** Eleven tilts, two in-sample bounds and one learned-rule bound equal the base bit for bit, at `8978dd6f` for the tilts and with the fix for all.

**Reloaded results** give the same readings and limits, when the learner was not changed before the save.

## Recommendation

- **Before the merge:** 2 and 4. The patch holds all eight, and the rest are small.
- **Later:** a row for the other live readers of finding 2, the in-sample adaptive reading first.

**A repeat of the review is not needed after this fix.** No estimate, standard error, interval, p-value or refusal moves. Three kinds of licence move, and a test holds each: a changed learner no longer moves a licence, a search that swaps in a linear model loses it, and a restricted treatment model gets back the one it was wrongly refused.

## Tests on the scratch copy

- Six of the new tests fail on the reviewed source and pass with the fix. The others hold facts that were already true.
- These modules pass, 9,581 tests: the width count, the crowded fits, the registry rows of the tilt, the bounds and both calibration studies, the limit causes, the refutation gate, saved results, treatment covariates, multi-arm fits, C-TMLE, DR-TMLE, adaptive IPTW, links and prose.
- The vector and dose modules pass too. A first form of the fix broke fits with a vector treatment. The vector density module caught it, and the patch has the repair.
- One test of the plug-in bound study fails because its row file is not in the lean checkout.
- Format and lint pass on the changed files.

## What was not checked

- The type checker, which is not installed in the environment used, the full suite, the docs build and the documentation impact check.
- The registered studies. No coverage was simulated here: the coverages quoted come from the plan's evidence and the check of X326.
- Boosting packages outside scikit-learn, in finding 1.

The tried fix is `fix.patch`, against `8978dd6f`. The probe scripts are beside it.

The tried fix is [fix.patch](../../../archive/closed/2026-12-25-X328.md), against `8978dd6f`. At `39071355` only its hunk in `validation-methods.md` needs a hand edit. The probe scripts are beside it.

## Answer

The tried fix is adopted for all eight findings, in cleverly-tmle `4e8f3363`, after a read of each hunk. The docs hunk was written again by hand on the new text.
The other live readers of finding 2 are row [X346](../scope.md). The targeted modules pass (11,404 tests), and the type checker, the docs build and the impact check are clean.
