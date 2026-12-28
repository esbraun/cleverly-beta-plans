# X339: check of the independent plan challenge

Checked: plan rev 3 at `1a89e496` against the library at `45645f68`. The challenge is `independent-plan-review.md` at `e48b5a0c`. "Main" is the shipped library, and "prototype" is `evidence-review/X339-fix.patch`, which carries out section 3 of the plan with two repairs. It is **a prototype and not a reviewed change**. Scripts are in `evidence-review/`.

**Recommendation: go on after an amendment (rev 4). No split and no stop.** No finding is a blocker. Two majors need a change of the plan: M3, which is wider than the challenge says, and E1, which this check found. The rule itself works. In 88 coefficients of 26 fits it moved no number.

| finding | their rating | verdict | checked severity | new with the plan or older | must close before code |
| --- | --- | --- | --- | --- | --- |
| B1 a site direction survives the check | blocker | confirmed, only for nearly collinear terms | minor | older: the `LTMLE` check has it, and main has no check here | no, fix with the code |
| B2 a law above .75 covers under .46 | blocker | the numbers are right, not a defect of the rule | minor (wording) | older | no |
| B3 the equal-weight check meets the stop condition | blocker | confirmed as a contradiction in the text | minor (wording) | new | no |
| M1 D does not show variation within sites | major | confirmed, without harm to an interval | minor (wording) | new | no |
| M2 the admitted models are wider than the measured one | major | confirmed, and the plan already names most of it | minor | older | no |
| M3 the support test can pass before the change | major | confirmed, and the cause is general | **major** | new | **yes** |
| M4 routes and readers left out | major | partly confirmed: two omissions matter to the code | minor | new | no |
| M5 no recorded-before row | major | partly confirmed: a record is due, but not that one | minor | new | no |
| m1 tests that do not isolate their mutation | minor | confirmed | minor | new | no |
| m2 the share can exceed one, precedence | minor | confirmed | minor | new | no |
| **E1** the new status hides the few-rows warning | not in the report | found here | **major** | new here, older for the identity link | **yes** |

"No" means that the finding goes into the same amendment as a sentence, a test or a few lines.

## B1. A site direction survives the check

`findings.py` reproduces it. With terms (1, a, W, W + bS) and S a site sign, the check finds the site direction at b = .01 and misses it at .00003, and the fit accepts both. `checks.py` repeats this over 40 seeds:

| b | the fit accepts | the shipped check finds it | the prototype finds it |
| --- | --- | --- | --- |
| .01 | 1.00 | 1.00 | 1.00 |
| .001 | 1.00 | .93 | 1.00 |
| .0001 | 1.00 | .55 | 1.00 |
| .00003 | 1.00 | .00 | 1.00 |
| .00001 | .00 | .00 | 1.00 |

- **How natural it is.** The two terms must have a correlation of .9999995 or more. At b = .00003 the standard error of the coefficient is 2,967 on the logit scale. No analyst reads such a fit.
- **What it does to the interval.** Nothing. The coefficient is that of a site term divided by b. A balanced site term covers .951 to .968 on main (table under M1).
- **Main today** gives every such model the entry, whatever b is. The rule closes all but this window.

**Fix, tried in the prototype.** Read the directions from the singular vectors of the standardized terms and not from their Gram matrix, whose small roots lose half of the digits. It is about four lines. On 3,000 ordinary designs, with random scales and observation weights, it agrees with the shipped check every time, and the shares and the cells read are bit-identical. Section 3 item 1 says "unchanged in arithmetic", so it must name this change. It can move an `LTMLE` reading only for such collinear terms. Add b = .00003 to test 3.

## B2. A law just above .75 covers under .46

The share is .751976, as stated. The low coverage does not come from the share. `rare_site.py` runs the same law on real fits: 30 clusters of 400 rows, with rare sites of probability .02 and effect .45. Each cell has 1,000 draws, and the Monte Carlo standard error is in brackets.

| estimate on main | share | label on main | fixed event totals, as in the challenge | rows drawn on their own |
| --- | --- | --- | --- | --- |
| CATE slope, modifier 1 or .52 | .752 | experimental | .456 (.016) | .904 (.009) |
| CATE slope, modifier 1 everywhere | 1 | experimental | .456 (.016) | .899 (.010) |
| ordinary ATE, the same rare sites | none | **supported** | **.456 (.016)** | .911 (.009) |

- **It is the known absent-cluster problem.** No rare site is drawn in .54 of the samples. The ATE has it too, and every clustered summary prints a note about it.
- **It needs an outcome without row noise.** The value .456 rests on event totals that are fixed in every cell. With ordinary binary rows the same law covers .90 to .91.
- **More rare sites remove it.** With probability .1 and drawn rows the three cover .899, .914 and .924. With probability .5 and effect .3 they cover .943 to .949.

The plan does not claim that .75 ends the shortfall: section 2a says that D "narrows this shortfall and does not end it". The example below the bound is right too: 22 of 30 informative clusters give a share of .733 and exact coverage .9475. The plan already states this cost.

**Plan change.** One sentence: .75 is a design screen taken from `LTMLE`. It says nothing about effects that differ between clusters, and intervals above it can cover less than 95%.

## B3. The equal-weight check meets the plan's own stop condition

True as text. Section 2a question 4 ends the row when an unequal weight function gets through, and a tolerance of 1e-12 lets 1 + 5e-13 a through. Section 9 says that rounding error is allowed, so the plan contradicts itself. All printed digits of the fit equal those of equal weights.

The first proposed fix, an exact comparison, is worse. A user who writes `.1 + .2` for one arm and `.3` for the other has equal weights, and an exact comparison would take the model off its entry (`findings.py`).

**Plan change.** Question 4 says "unequal beyond a relative 1e-12". Test 2 takes a pair on each side of it.

## M1. The share does not show variation within sites

Confirmed. A balanced site sign with noise in one cluster only passes C and has shares of 1. Section 1 says that D takes a site covariate with 1% noise off its entry "on all but a few draws", and section 9 repeats it. That holds for a normal site covariate and not for a balanced binary one, such as rural against urban sites.

No interval suffers. `cells.py` gives the coverage of the null coefficients on main, 3,000 draws a cell (SE .004, and .011 to .013 for the log CRR, where about 250 draws read `influence_curve`):

| V | stacked logit, 15 clusters: `msm[V]`, `msm[aV]` | CATE slope, 30 | log CRR slope, 9 |
| --- | --- | --- | --- |
| site sign | .958, .953 | .951 | .968 |
| site sign, 1% of the rows differ | .961, .953 | .955 | .969 |
| site sign, 5% of the rows differ | .957, .953 | .955 | .965 |
| site sign, noise in one cluster | .958, .953 | .951 | .968 |
| normal by row, as in the study | .954, .954 | .946 | .956 |

So a further check of variation within clusters is not wanted. **Plan change.** Correct the two sentences: D removes a site term when few sites carry it, and a balanced one keeps its entry with coverage like the study's own covariate.

## M2. The admitted models are wider than the measured one

Confirmed, and section 7 already plans to say that the entry applies to any four-term model that meets the conditions. Other designs that a user would write are not worse on main (2,000 draws a cell, SE .004 to .006, `cells.py`):

| terms | stacked logit, 15 clusters | in-sample logit, 30 |
| --- | --- | --- |
| 1, a, W, W squared | .955, .955 | .955, .954 |
| 1, a, V, V2 | .960, .951 | .952, .953 |
| 1, a, U, aU with U = V + .1 a S, the report's case | .956, .951 | .950, .950 |
| the same with U = V + a S | .956, .955 | .950, .954 |

The cross-arm case needs a modifier that depends on the arm. **Plan change.** Name it in the sentence of section 7. No new check.

## M3. No support label changes, on any fit

The challenge saw "experimental" on its fits before the change. The reason is general. `rows.py` lists the 251 support rows of point estimates. None covers a clustered `msm=` model. One covers a clustered projection, `T49.clustered`, and it needs at least 800 clusters. Every coefficient that this rule can touch has fewer than 40. **So every one of them reads `experimental` on main today, the study's own model included** (`labels.py`).

This touches four statements of the plan:

- "The interval stays and its label is experimental" (section 1). It already is.
- "Intervals that carry no label today" (sections 1 and 2a, `results.md`) are intervals with status `influence_curve`. They do carry the label, with the general reason that no validation study covers this kind of fit.
- D's "price" in labels on good intervals is not a price in labels.
- Test 2 asserts `estimate.support` is experimental. That assert cannot fail.

What the rule does change is the status, the recorded floor and its reason, and the note that the summary prints. On main the record says that a floor of 30, 20, 15 or 9 clusters was measured for this model. That is untrue, and the row is right to correct it.

**Plan change.** State the gain as the floor record, status and note. Call the pilot's groups "status `influence_curve`". In test 2 assert the reason text of `estimate.support`, or drop that assert. The severity S3 in `scope.md` rests on a missing label, so it should be read again. S4 fits better.

## M4. Routes and readers left out

- **Matter to the code:** the call of the classifier on itself for a stratum name must pass `scope`, and so must the helper of the unit tests. The prototype needed both. Either omission raises at once in the existing tests.
- **No gap:** bootstrap refits go through the same call. The refusals in the marginal sensitivity analysis read arm means and contrasts, as the first review showed. The other readers take the status as they do for every other estimate.

**Plan change.** Add the two calls to section 3 and one bootstrap fit to test 9.

## M5. The record of the study

`package_kind` can change in a later run and is a published audit field, so section 5 should not say that no recorded number would move. But a recorded-before row is not the remedy. `few_cluster_point_estimands` is already in `reruns-pending.md`, and `test_a_study_is_never_both_dated_and_pending` refuses a study in both files. **Plan change.** Add one clause on `package_kind` to its pending entry. No rerun: the gated `kind` is the declared one.

## m1 and m2

Both hold. Test 11 cannot see a cutoff of zero, but test 4 can. Add shares just below, at and just above .75 to test 12. With eight unequal clusters the share exceeds one on 42% to 44% of draws, up to 1.48 (`checks.py`). The docstring should say so.

## E1. The new status hides the few-rows warning

Section 4 says that `sparse_arm_plugin` hides the floor status. It is the other way round: `unmeasured_estimand_plugin` stands before it in the order of the shown statuses. When both apply, the summary prints "No validation study sets the fewest clusters" in place of "Few rows decide this coefficient. cleverly widens its interval for the leverage of those rows".

That is the usual case where the rule acts. `lost_warning.py`, 400 draws a cell, `msm[V]` of a logit model:

| fit | status on main: few rows, `influence_curve` | summary names the few rows: main | the plan's rule | improved prototype |
| --- | --- | --- | --- | --- |
| in sample, 30 clusters, weights exp(W) | 381, 14 | .975 | **.000** | .975 |
| in sample, 30 clusters, lognormal V | 334, 65 | .883 | **.050** | .883 |
| stacked, 15 clusters, weights exp(W) | 348, 37 | .950 | **.000** | .953 |
| stacked, 15 clusters, lognormal V | 290, 79 | .868 | **.255** | .870 |
| in sample, 30 clusters, normal V by row | 0, 400 | 0 | 0 | 0 |

The user would lose the more useful warning on the very fits that cover too little. The numbers and `estimate.support.reason` keep it, and so does the label, so it is a major and not a blocker. A model with the identity link has lost the warning on main already, because its floor is 40.

**Fix, tried in the prototype.** `plain_status_reason` puts the few-rows sentence before the floor sentence when the support reason holds it. It is three lines, and it repairs the identity link too. Changing the order of the statuses would also work, but it would move the status of many other estimates. Add a weighted fit to the tests that fails without the lines, and correct the sentence in section 4. The section should also say that a coefficient below its entry moves from `few_cluster_estimand_plugin` to `unmeasured_estimand_plugin` for every link, not for the identity link alone.

## The prototype

`prototype.py` compares 26 fits (13 cases, in sample and stacked) with main. The estimate, standard error, interval, p-value and degrees of freedom of all 88 coefficients are bit-identical. The study's own kind of model keeps its entry in every fit. Site terms, unequal weights by row and by arm, and the B1 designs read 40 on every coefficient. An indicator held in 6 of 32 clusters reads 40 on its own two coefficients only. The existing tests of the floors, the floor snapshot, the summaries and the working models pass (4,264). Five tests of the study's design fail with and without the patch, because study data were not checked out.

## What the rule leaves better than main, and whether a simpler one would do

Better: the fit no longer says that a study measured its floor when the fit has another number of terms, a third arm, unequal weights, or a site term, none of which the study ran. With E1 repaired, no warning is lost and no number moves.

| option | what it does | judgement |
| --- | --- | --- |
| T, A, B and C only | leaves skewed covariates (.81 to .92 in the plan's pilots) with a floor called measured | saves little code, since D is already shared with `LTMLE` |
| **T, A, B, C and D, as planned** | also moves those | **recommended.** D costs no label and no number |
| every working-model coefficient reads 40 below 40 clusters | removes the entries of these kinds and all checks | least code, and no support label would change. It throws away what the registered study did measure |
| close the row | main keeps a false floor record under an experimental label | defensible at S4, but it does not meet the acceptance criteria |

## Is a repeat challenge due?

No. No blocker is left. The amendments change no theory, scope, study, estimate, interval or support label. M3 closes by corrected text, and E1 by a test that fails without its fix. The B1 repair can move the floor reading of a nearly collinear model, also for `LTMLE`, so the independent review of the finished change should read it.

## Not checked

DR-TMLE with a declared mechanism, three arms, a dose, strata, saved results and the jackknife were not run through the prototype. The `LTMLE` readings were compared on designs and by the existing tests, not in a simulation. The pilots of `results.md` were not repeated.
