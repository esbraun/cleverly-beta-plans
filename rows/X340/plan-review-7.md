# X340 plan review 7

**Verdict: amend. No code change is needed, and no further review of the code.** The major finding of review 6 is closed: the rebuilt band is the committed one, bit for bit. What is left is the new stop rule in section 2a. As written it cannot be decided, and the plan does not read it on the one gated cell that sits at its line.

Plan read: rev 8 at plans commit `c30d080e1`, against rev 7 at `dcf996322`. Code: branch `x340-r0` at `67635c70`, against `163a4c32`. Date: 2026-12-25. Only the four questions of a short repeat review were asked.

**Counts: 0 blockers, 1 major, 2 minor, 3 nits.**

Compute: about 12 minutes, one single-threaded process at a time. Scripts were scratch under `/tmp/x340-review7`.

## Is review 6 closed?

| finding of review 6 | verdict |
| --- | --- |
| 1, major: the joint-band cell of `law_s` raises | **closed**, see the next section |
| 2, minor: stop rule and list of cells | **not closed.** The size and the list are there, but see findings 1 and 2 |
| 3, minor: the pages | closed in the plan, and the sentence of `eliminated-competing-events.md` is right now. The notes themselves are not written yet. They follow the list, so finding 2 touches them |
| 4, minor: the engines differ | closed. Both routes count a raw 0 by the weight and the numerator, whatever the residual. Both cases are tested |
| 5, minor: `NaN` and a numpy warning | closed. The infinite rows are set once, after the sum. The test makes `RuntimeWarning` an error and compares the exact set of infinite rows |
| 6, minor: the remedy in the message | closed in `plain_reason`, `alternative` and the user guide. The warning that a fit prints carries it |
| 7, minor: missing tests | closed. The tests that were added or taken out agree with section 4 |
| 8, nit: arms merged in the census table | closed by the sentence in the heading |
| 9, nit: logistic regression | closed |
| 10, nit: leftover in `fit_mechanism` | closed |

I ran the three test files of the change, the file of the model check and the new band test: 114 pass.

## The rebuilt band (question 1)

| check | result |
| --- | --- |
| Draw 2 of `band_s`, two estimates withheld | the fit's own band has 7 members and critical value 2.597. The rebuilt band row has statistic .97696 and critical value 2.66493, equal to the committed row in every bit |
| Draw 0 of `band_s`, nothing withheld | the band row equals the committed row in every bit |
| Draw 0 with the status put on two estimates by hand, in all three repeats | the rebuilt endpoints, scales and critical value equal the shipped ones exactly |
| The same check by hand on small two-visit fits | exact for `LTMLE` in sample and with folds, with repeats, clusters, clusters with repeats, weights, a t reference and other band options, and for `SDR` with and without repeats |
| No `random_state` | a one-split fit gets new multiplier draws, so the band differs (2.478 against 2.482). A study fit has a seed |
| Cluster jackknife | the rebuild raises. The fit ships no band there either, so nothing is hidden |
| Working-model fits | the status never reaches a coefficient, so the helper returns the result unchanged (code read, and the new test on coefficients) |
| Mappings and stubs | returned unchanged without the status, because it is read with `getattr` (code read; 15 of 16 selected tests of `test_band_scale.py` pass, and the other reads committed rows that a lean checkout does not hold) |
| Refused and skipped bands | the rebuild goes through the fit's own `_bands`, which returns no band in both cases, and the row code then reads the restored estimates (code read) |

The **control** row of draws 0 and 2 does not equal its committed row (1.4264 against 1.4766 on draw 0). Draw 0 withholds nothing, so the new helper is not the cause: it returns that result unchanged. The row reads the scale of the pointwise interval.

## Findings

### 1. Major. The new stop rule cannot be decided, and a gated cell sits at its line unread

Section 2a, question 4, ends the row at "a gated cell in which the ratio, without a raw 0, withholds more than 5% of draws that cover at the nominal level".

- **It names no sample.** The census has 3 to 20 draws in most cells, where one draw is 5% or more. The rule gives no number of draws and no limit, does not say what "cover at the nominal level" is measured on, and does not say whether draws that the 5% line or the second trigger already withheld count.
- **One gated cell is at the line.** C1 of `cumulative-bound-rate` (`c1_is`, 32,000 rows, the default bound) is gated on coverage, SE ratio and bias. Its learners are GLMs, so it holds no raw 0. I read the first 143 declared draws and refitted the `LTMLE` arm on the 58 that clip a row (the ratio is 1 on the others). The estimates equal the committed ones to 1e-8. For `never` at t=5 the ratio is under .95 in 15 draws. The library showed 8 of these before: **.056 of the draws (95% interval .024 to .107), and 7 of the 8 cover.** For the contrast it is 11 draws, 5 of them shown before (.035), and 3 of the 5 cover. Review 6 had already found 2 and 3 of 40 draws.
- **The plan does not say so.** Its table row for this study says "several" and points to section 5. Section 5 gives only the share at the bound .01, not at the default bound. Read by the point estimate, the rule ends the row today. Read by its interval, nobody can say.
- **Two sentences beside the rule are not true of this study.** "Nearly all is lost to raw zeros" does not hold here, nor for `parametric-gformula` and `survival-ctmle`, where the census finds none. And "every gate of these cells reads a number that the rule does not move" does not hold for the `trigger` and `floor` gates, as section 5 itself says.

The gates of C1 on coverage, SE ratio and bias read the plug-in numbers of all draws, so its committed verdicts stand. The fault is in the rule that is meant to stop the row.

**Remediation.** Write the rule so that a reader can apply it: which draws count (newly withheld, no raw 0), at least how many draws, and a test, for example "the lower 95% limit of the share is over .05, and the withheld draws cover at least .925". Then read it on C1 with enough draws to decide, and state the share for the default bound in section 5a as for `law_s`. If the cost at C1 is acceptable, accept it by name with the reason. Correct the two sentences.

### 2. Minor. "All registered cells" leaves out two studies that the census holds

I compared the table of section 5a with the census files.

- **`survival-ctmle`.** `results.md`, in the same commit, lists 13 rows in five gated scenarios where the 5% line withholds nothing and the ratio withholds .12 to .38 of 8 draws, without a raw 0. The fits are the hazard `LTMLE` arms beside the subject. The gates read the bias of `SurvivalCTMLE` and one RMSE ratio against an `LTMLE` arm, so no gate moves. But the study is not in the table.
- **`long-horizon-ltmle`.** The first pass of the census (`/tmp/census/a`) has `support_loss:static__k5__n4000` with .0075 of a row set clipped, a ratio of .926 and an interval that the 5% line showed. The next cell, `policy__k5__n4000`, clips .136. The cells are reported and not gated. `results.md` lists this study under "No scored row clipped", because the later passes stopped on time before these cells.

Section 5 gives the **Recorded before** note to "the studies of the list in section 5a", so both pages would miss it.

**Remediation.** Add both rows with what their gates read. Let `results.md` say "none in the cells that ran" for a study that its time limit stopped, and fill the missing cells from the first pass. The second pass of the census still runs, so say that the table is final only when it ends.

### 3. Minor. Not every joint band goes through the helper

Section 5 and the answer to finding 1 of review 6 say that all studies with a joint band go through this helper. Two row builders of the same module do not call `plugin_family`: `scale_coverage_rows`, which `longitudinal-sdr` uses for its gated band `six_regimens`, and `t_band_rows`, which the two `band-t-reference` studies use. Both would raise on a withheld estimate. The census finds no clipped row in their band cells, so nothing breaks today (code read, census files read).

**Remediation.** Say which builders are covered and that the census finds no clipping in the others, or call the helper in all three.

### 4. Nit. The test of the rebuilt band does not check that it is the shipped one

The new test asserts the 9 names, a larger critical value and two rows. A rebuild with another seed or other band options could pass. The claim "bit for bit" is true, but only this review ran it. Put the status on two estimates of a fit that withholds nothing, rebuild, and compare the bands for equality.

### 5. Nit. A rebuilt band leaves no trace

Review 6 asked for a count of the draws whose band is rebuilt. The helper is silent, and it also applies when the second trigger gave the status, or when the fit asked for no band, where the row code used to raise. Add a field to the record of `BAND_OBSERVER`, or state in the docstring that these cases are included.

### 6. Nit. The cost of the study was not updated

The K cells went from 6,000 to 9,000 draws each, and section 5 still says that the declared run takes "about 27" CPU-hours.

## Checks with no finding

- **The joint pass probability.** I recomputed it from the test's own functions: .9655 with 9,000 draws in the K cells, .884 with 6,000. E1 is the weakest cell, at .981. The cells of the module agree with section 5.
- **What the other gates read.** `point-treatment-survival-crossfit` has a joint band too, but on `survival_t5`, where the census finds no clipping. The `three_arm_t3` calibration is on a single contrast.
- **C2 and C4 of `cumulative-bound-rate`.** The ratio newly withholds none of 60 and none of 70 draws. At C4 the older rules already withhold every draw with a ratio under .95.
- **The witness of the raw 0.** The changed mutants act on `omitted_curve` and `filed_omitted` and still make their tests fail.

Not checked: a rebuilt band on an isotonic fit, which the library builds at the unprojected levels and the helper would not (no census cell needs it); the commit behind the changed control row; the coverage of the draws that `survival-ctmle` loses; the gates of `parametric-gformula` and of the full-refit bootstrap study, which review 6 or the plan states; the census cells that have not run.
