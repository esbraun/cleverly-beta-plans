# X319: check of the third independent review

Reviewed change: the fix in cleverly-tmle `1652ab22`. Review: independent-review-3.md. A session that did not write the change checked its six findings.

**No blocker. None of the six is a major.** Finding 2 is a regression of the fix, so it goes in before the merge, with 1. While checking them I found a gap that the review does not name (7 below), and it is **a major**: a working model over a modifier far from 0, such as a temperature, can show an interval for a group in which one arm has no row. It is older than this fix. One rule solves 1, 2 and 7.

**No number of the study changes, and it does not need to run again.**

| # | finding | verdict | reviewer | severity here | known before | when |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | a real loading can still pass, also in a joint test | confirmed; the joint test needs a contrived basis | blocker | minor | in part: the limit of 1e-10 was chosen as "wide room" for rounding | before the merge, same fix as 2 |
| 2 | cancellation withholds a level that both arms inform | confirmed; **a regression** | blocker | minor | no | before the merge |
| 3 | cell extremes can hide a third outcome value | confirmed; it errs on the safe side, and the proposed fix would open a hole | major | nit, one sentence in the docs | no | text, with 1 and 2; do not take the reviewer's fix |
| 4 | a registered link misses the check of the range's ends | confirmed | major | minor | no | one line, with 1 and 2 |
| 5 | two bootstrap routes leave the flags unset | confirmed | major | nit | in part: the first fix covered the fit's own route | with 1 and 2, or later |
| 6 | the docs promise more than the check does | confirmed | minor | minor, text | the limit is deliberate, the promise is new | text, with 1 and 2 |
| 7 | **new:** a working model misses an empty cell when the modifier is far from 0 | reproduced here | not in the review | **major** | no | before the merge, same fix as 1 |

**Must be fixed before the merge: 7, and 2 with 1.** The rest is a few lines and fits the same commit.

The tried fix is one patch against `1652ab22`, with tests and docs. The directly affected tests pass on it.

---

Code: `1652ab22`, compared with its parent `a35d6dd1`. Method: fits through the public API, and a search over designs that calls the shipped functions and compares them with exact fractions. No registered study and no full suite was run. Every fit below reads `experimental`.

## 1. A real loading can still pass

**Confirmed. Minor.**

**The scalar interval: real, and harmless.** The limit is 1e-10 on the squared loading, so a loading of up to 1e-5 passes. With levels 0 and 1, the second all treated, binary outcome:

| n | combination | estimate | standard error | shipped | worst possible bias / SE |
| ---: | --- | ---: | ---: | --- | ---: |
| 2,000 | intercept + 9e-6 slope | 0.1041 | 0.0306 | shown, `influence_curve`, p = 0.0007 | 0.0003 |
| 200,000 | the same | 0.0920 | 0.0031 | shown, `influence_curve`, p = 5e-200 | 0.003 |
| 200,000 | intercept + 0.09 slope | 0.0996 | 0.0028 | withheld; **shown by the parent** | 30 |

The worst bias is about `7e-6 sqrt(n)` standard errors here. It reaches a tenth of a standard error at about 200 million rows.

**The joint test: wrong without limit, on this basis.** The reviewer's design, n = 1,000, continuous outcome, constant true effect. No rank or conditioning check stops it.

| estimate | value | standard error | status | p-value |
| --- | ---: | ---: | --- | ---: |
| intercept | 0.595 | 0.067 | `influence_curve` | 1e-15 |
| slope 1 | -3,254 | 1,869 | `influence_curve` | 0.082 |
| slope 2 | -3,254 | 1,869 | `influence_curve` | 0.082 |
| joint test | T = 4.7 | | simulated covariance | 0.098 |
| 3 (slope 1 - slope 2) | -0.191 | withheld | `few_deciding_units_plugin` | withheld |

Size under the null, 60 fits a cell, nominal 5%:

| n | one outcome model | a model for each arm |
| ---: | ---: | ---: |
| 1,000 | 0.77 | 0.82 |
| 4,000 | 0.97 | 0.95 |

The parent gives the same results.

**How natural is the basis? Not at all.** With 5% of the rows at the third level, the first two levels must differ by 5e-6 to 1.4e-5 times the third. Below that the rank check refuses the fit, and above it the shipped limit withholds. With equal groups nothing passes both. The two columns must also be near copies with opposite signs at the third level. I drew 3,000 bases from each of seven families and tested those with three distinct levels and no very rare group:

| three levels, one empty on an arm | tested | rank refuses | joint test runs, parent | joint test runs, shipped |
| --- | ---: | ---: | ---: | ---: |
| D and D², levels 0, 1, k up to 1,000 | 2,972 | 707 | 547 | 0 |
| D and log D, D from 1 to 1e6 | 2,952 | 1,778 | 42 | 0 |
| two modifiers on scales from 1e-6 to 1e6 | 2,962 | 1,716 | 4 | 0 |
| income in millions and its square | 2,964 | 144 | 523 | 0 |
| two lognormal modifiers, log SD 3 | 2,967 | 27 | 112 | 0 |
| two lognormal modifiers, log SD 5 | 2,963 | 375 | 129 | 0 |
| the same, centred | 2,963 | 283 | 121 | 0 |

So the fix did its work, and what is left is a corner. Dollars, dates and millions do not reach it.

**Fix.** The rule under 7. **Test.** The reviewer's joint basis: refused with the empty arm, a p-value without it.

## 2. A level that both arms hold is withheld

**Confirmed. Minor, but a loss that this fix causes.** The terms of the squared loading cancel, and their rounding error passes 1e-10.

**Reproduced.** Levels 1.1 and 1.1001, 500 rows each, the second all treated, continuous outcome:

| estimate | parent | shipped | with the tried fix |
| --- | --- | --- | --- |
| curve at 1.1 | shown | **withheld** | shown |
| curve at 1.1001 | withheld | withheld | withheld |
| contrast intercept + 1.1 slope | shown | **withheld** | 0.443 (0.148), p = 0.003 |
| the same contrast, levels 1.1 and 1.101 | shown | **withheld** | 0.609 (0.143), p = 4e-05 |

The contrast is lost sooner than the curve, because its gradient comes from finite differences.

**How often.** Two saturated levels, one empty on an arm. The table counts the estimates that both arms inform and that are withheld. The parent withholds none of them.

| modifier | designs | refused by the rank check | projection: curve | projection: contrast | regimen model, silent cell: mean of a cell with data |
| --- | ---: | ---: | ---: | ---: | ---: |
| year, 2019 to 2024 | 30 | **30** | - | - | not run |
| year less 2000, two or three levels | 90 | 54 | 0 of 42 | 0 of 42 | 0 of 180 |
| year in thousands (2.019) | 30 | 0 | 3 of 30 | 9 of 30 | 25 of 180 |
| blood pressure | 96 | 0 | 0 of 96 | 0 of 96 | 0 of 276 |
| income in dollars | 32 | 28 | 0 of 4 | 0 of 4 | not run |
| temperature | 72 | 0 | 0 of 72 | 0 of 72 | 3 of 432 |
| pH | 64 | 0 | 2 of 64 | 2 of 64 | 17 of 384 |
| specific gravity | 40 | 0 | 1 of 40 | 3 of 40 | 14 of 240 |
| centred, two or three levels | 168 | 0 | 0 of 216 | 0 of 216 | 0 of 840 |
| values near 1, gap 1e-4 to 1e-2 | 300 | 6 | 57 of 294 | 58 of 294 | 39 of 420 |

- The rank check refuses a raw year and most raw incomes, before and after the fix. So the badly scaled bases that one thinks of first never arrive here.
- The loss needs a value near 1 to 10 and a gap below about 1% of it. pH 7.40 and 7.41 is such a case.
- The last column has one cell silent out of four, so each design is tried four times.

**Why minor.** It also needs an empty or silent cell, and it withholds and shows no wrong number. It still belongs before the merge, because both arms inform the estimate and the parent showed it.

**Fix.** The rule under 7. **Test.** The curve and the contrast at the dense level for 1.1 and 1.1001, pH 7.40 and 7.41, and 2.019 and 2.020.

## 3. A third outcome value between the extremes

**Confirmed as read. Nit.** The scan looks only at the lowest and highest outcome of each cell. When all cells share them, an outcome with more values counts as one with two.

**Reproduced.** `LTMLE`, scores 1 to 5, identity link. Dose 0 varies at `V = 1`, and doses 1 to 3 hold only 1. The slope `v:dose` is withheld. If one other row holds a value outside the range, the slope is shown, 0.2/0.5/0.8 to 0.85 for example: -0.080 with standard error 0.020. The parent does the same.

**Is withholding right there? Both answers occur.** Coverage with the rule switched off, given the silent cells (100 or 120 fits a cell):

| cells of `V = 1` | rows a dose | coverage, `LTMLE` | `SDR` |
| --- | ---: | ---: | ---: |
| dose 0 varies, the others hold only 1 | 8 | 0.95 | 0.93 |
| | 15 | 0.92 | 0.90 |
| | 60 | 0.98 | 0.98 |
| the outcomes 0.2/0.5/0.8, logit link | 8, 15, 60 | 0.93, 0.89, 0.97 | - |
| all four silent, at 1, 1, 5, 5 | 8 | **0.16** | - |
| | 15 | **0.52** | - |
| | 60 | 0.95 | - |

In the last pattern the 32 to 240 rows of the group add nothing to the standard error: `v:dose` has 0.0501, and so has `dose`. The branch for two values withholds it today. With the reviewer's fix the outcome would count as one with several values, and that interval would come back.

**So do not take the reviewer's fix.** The cost of the present rule is a fair interval withheld in a rare case. One sentence in the docs says when an outcome counts as one with two values.

**A limit that stays.** The same pattern at 1, 1, 5, 5 is shown already when another cell holds a 6. The earlier check left the identity link out of the rule for several values on purpose, from cells of zeros beside a cell that varies. A group whose cells are all silent is a different case. It needs four constant cells at two values in one small group. I rate it minor, older, and for later.

## 4. A registered link

**Confirmed. Minor.** A link with the log's functions under another name:

| link | slope `v:dose` | standard error | status |
| --- | ---: | ---: | --- |
| `log` | -4.651 | withheld | `few_deciding_units_plugin` |
| the same, registered | -4.651 | 0.116 | `influence_curve` |
| `logit` | -5.012 | withheld | `few_deciding_units_plugin` |
| the same, registered | -5.012 | 0.135 | `influence_curve` |

**Can a user do it?** Yes. `cleverly.msm.register_link` is exported, and the error for an unknown link names it. But the API pages and the guides do not describe it, the type of `link` lists only the three built-in names, and the only mention in the docs is a release note. The error text also says that a new link needs a test before it can be trusted.

**Why minor.** The parent showed the interval for the built-in links too, so this is what is left of an older gap, on a route that few will take.

**Fix, tried.** Read the ends from the link's declared `support`: 0 for `"nonnegative"`, 0 and 1 for `"unit"`. One line, and no new field is needed. **Test.** The whole-fit test of the zero cells, with both links registered again under other names. It fails today.

## 5. Two bootstrap routes

**Confirmed. Nit.**

- **`with_bootstrap()`** is on the API page of `ParameterEstimate`. A withheld slope whose summary is attached by hand has `diagnostic=False` and `withheld=False`, and the summary alone prints "percentile lower -0.66, percentile upper 0.66". The estimate itself still reads the interval as a diagnostic, and `to_dict()` uses `bootstrap_range_lower`.
- **`derived_bootstrap()`** without `derived` also returns `False` for both. The page on inference names it as a helper. Every call inside the library passes `derived`.

A user must take the draws, build the summary and attach it by hand. The fit already attaches one with the right flags. The hand-made summary is `experimental` as well.

**Fix, tried.** `with_bootstrap()` sets both flags when the estimate supplies no inference. Without `derived`, a withheld input marks the summary. I would not require `derived`, as the reviewer proposes: it breaks valid calls. **Test.** Both routes, beside the present bootstrap test. It fails today.

## 6. The docs

**Confirmed. Minor, text.** Three levels, a line, the third level all treated, a true effect of 0.5, 0.5 and 1.5: every fit shows the slope and every point of the curve. The slope covers its true value of 0.5 in 50% of 40 fits at n = 1,000 and in 30% at n = 4,000. The guide says that such estimates "have no interval".

The check skips a basis with fewer terms than groups on purpose, and `ATE()` has the same gap. So the sentence is wrong and not the code. It is new in this fix. The sentence about the centred intercept needs "two levels, centred at the mean".

**Fix, tried.** Three sentences in `inference.md` and two in `conditional-effects.md`. The new text also states the numerical limit.

## 7. New: a working model misses an empty cell

**Major. Not in the review, and older than this fix.** `_projection_leverage.py`, `_solve`. A working model finds an empty cell as a direction in which the score equations have no strength. The limit is 1e-10 of the strongest direction. With a modifier far from 0 the terms are nearly collinear, the rounding error of the strength is about 1e-9, and the empty direction counts as informed.

**Reproduced.** `MSM.linear(modifiers=("V",))`, 600 rows; the higher level is all treated, continuous outcome:

| levels | mean without treatment at the higher level | effect there | all four coefficients |
| --- | --- | --- | --- |
| 0 and 1 | withheld | withheld | the two that read the cell are withheld |
| 36.6 and 37.6 | withheld | withheld | withheld |
| **36.6 and 36.7** | 0.359 (**0.029**) | 0.450 (0.074) | shown |
| **7.40 and 7.41** | 0.356 (**0.029**) | 0.453 (0.076) | shown |
| **120 and 121** | 0.121 (**0.029**) | 0.686 (0.060) | shown |

No untreated row exists at the higher level. All of these read `influence_curve`.

**Coverage.** Binary outcome, five folds, half of the rows at the higher level, an interaction that the data cannot show, 60 fits a cell. In the coding 0 and 1 no fit shows the effect.

| levels | n | effect shown in | its coverage | mean bias / SE |
| --- | ---: | ---: | ---: | ---: |
| 36.6 and 36.7 | 500 | 33% | 0.20 | -4 |
| | 2,000 | 48% | **0.03** | -16 |
| 7.40 and 7.41 | 500 | 38% | 0.57 | -1.6 |
| | 2,000 | 45% | 0.15 | -3.5 |
| 120 and 121 | 2,000 | 18% | **0** | -34 |

The mean of the empty arm has a standard error of 0.003 and never covers at n = 2,000.

**In the search** the empty cell itself is shown in 15 of 144 designs with a temperature, 32 of 128 with pH, 19 of 80 with specific gravity and 24 of 60 with a year in thousands. A regimen model with a silent cell shows it in 2 of 60 designs with a year in thousands. The parent gives the same counts.

**Why major and not a blocker.** The modifiers are ordinary, whether the interval shows depends on rounding, and this row promises that an empty cell of a working model is withheld. But it is not a regression, every such fit I made reads `experimental`, and it needs a group without one arm.

## The rule that solves 1, 2 and 7

Keep the loadings on the cells without data, and not their squares. Withhold when a loading is larger than its own rounding error:

- 1e-8 of the terms that make it up, `|a| |R|`, which covers the finite differences of a contrast;
- plus the error of the solve, `2 p eps` times the condition number of the design with unit columns.

The limit for a direction without strength in `_solve` takes the same condition number, and the silent-cell scan reads its designs and not their squares.

**No separate check of the tested subspace is needed.** A tested slope now passes only with a loading at the level of rounding. Then no combination of the slopes loads on the cell. The reviewer's basis is refused this way.

**On all designs of the search:**

| | parent | shipped | tried fix |
| --- | ---: | ---: | ---: |
| estimates with data that are withheld, projections | 0 | 135 | **0** |
| the reviewer's joint design | runs | runs | refused |
| natural three-level bases, joint test runs | 1,478 | 0 | 0 |
| empty cell shown, working models, the families of finding 7 | 90 of 412 | 90 of 412 | **0 of 412** |
| silent cell shown, the same families | 2 of 412 | 2 of 412 | **0 of 412** |

With unequal groups, uneven weights and 20,000 rows a design, the tried rule withheld nothing that had data. One extreme design still showed its empty cell: the reviewer's basis at the edge of the rank check, in a working model.

**Tests.** The tests of the five projection modules pass, and about 650 more in the working-model, blip, hazard, bootstrap and serialization modules. One bootstrap test could not be judged, because it reads study data that a lean checkout lacks. Eight of the new cases fail on `1652ab22`. Tests that read the two quadratic forms now read their factors. Lint, format and types pass on the changed files.

## Does the study need to run again?

**No.** I fitted 40 fresh samples in each of the 42 cells of the study, 1,680 in all, with `1652ab22` and with the tried fix. Every estimate, standard error, interval, p-value, degrees of freedom, joint result and count of lost attempts is identical.

## Is another outside repeat needed?

**A short one, on this patch only.** It sets a new limit for withholding in the function that every projection and working model reads, and the last two limits there each needed a correction. The session that wrote the patch also ran the search, so a second reader should look at the limit in `_solve`, the rule in `Unread.loads` and the search itself. Findings 3 to 6 need no repeat.

## What was not checked

- The registered study, the full suite and the docs build.
- Finding 7 on clustered fits, survival working models and repeated splits. The function is the same.
- Whether some working-model fit with an empty cell can read `supported`. None here did.
- Published studies of other rows that use a working model: whether one holds a modifier far from 0 and an empty cell. Their pilot scan for silent cells found none.

The tried fix is [fix-loadings.patch](evidence-review-2/fix-loadings.patch), against `1652ab22`.
