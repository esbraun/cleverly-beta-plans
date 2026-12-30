# X359 check of the second independent review

Plan rev 4, library at `3e2fe8ff7`. Every script of [evidence-review/repeat](evidence-review/repeat/) that backs a finding was run again, and each printed number that the findings quote came back. The checks marked *new* were written for this file.

**Result: 0 blockers, 2 majors (4 and 7), 7 minors, 1 nit.** All ten findings hold at least in part. The estimator and the theory do not change. All texts below can go in without a new measurement.

| finding | verdict | checked severity | one line |
| --- | --- | --- | --- |
| 1 | confirmed | minor | the precision claim needs independent rows of equal weight; the interval stays valid |
| 2 | partly | minor | a real finite-sample cost, which the ordinary projection and today's fit mostly share. Record and print the largest distance |
| 3 | partly | minor | the text is loose, but both library functions on that path already bound the divisor |
| 4 | confirmed | **major** | the screen never reads the bias gate below 8,000 draws, and this change moves every point |
| 5 | confirmed | minor | the condition lacks the shared fluctuation |
| 6 | partly | minor | most of the cost is stated; one note and one number are missing |
| 7 | confirmed | **major** | the plan's `3p` columns leave scores of the third arm unsolved, and the check reads them. Keep all `Kp` |
| 8 | confirmed | nit | a factor of at most `√m` is missing in the bound |
| 9 | confirmed | minor | the pilot would get 5,600 draws, not 10,000. The size of the run does not suffer |
| 10 | partly | minor | real wiring gaps, none of which changes a result. One proposed edit is not needed |
| "not closed" 12 | partly | minor | the construction is specified; the rest is findings 3, 7 and 10 |
| "not closed" 14 | confirmed | minor | only the helper of finding 9 is open |
| "not closed" 15 | confirmed | **major** | the same gap as finding 4 |
| rating of 8, first round | partly | cutoff: nit. Three arms: **major** | the first check said that the plan must name the arms it keeps. The plan then named the wrong set. That is finding 7 |

## 1. Precision with weights

`weight.py`: limit 1.0669, mean SE ratio 1.0645 in 500 draws. I derived the limit again. The residual means are 0.9 · 0.48 / 1.8 = 0.24 under the weights and 0.9 · 0.48 / 9 = 0.048 under their squares, so the variance ratio is `1 + (0.24² − 2 · 0.24 · 0.048)/0.25`. Clusters bring cross products in the same way. The interval is valid, so this is a claim about width only.

*Section 2, "What `C` buys".* Replace

> With two arms, if `Q_r` is consistent for `E[φ_j(Q̄_0 − Q̄) | g_0]`, `C` is the projection of `D*` on the scores of the mechanism along these columns, and subtracting it can only narrow the interval.

with

> With two arms and independent rows of equal weight, if `Q_r` is consistent for `E[φ_j(Q̄_0 − Q̄) | g_0]`, `C` is the projection of `D*` on the scores of the mechanism along these columns, and subtracting it can only narrow the interval. With unequal weights or clusters the interval is valid and can be wider even then (7% in a law built to show it).

## 2. The nearest index and a site without an arm

*Confirmed.* `fixedgap.py`: coverage 0.890 ordinary, 0.8375 nearest, 0.9215 read directly; 0.355, 0.240, 0.882 in the 262 draws where the site has no treated row. `trial.py`, with fitted main effects: 0.929, 0.958, 0.927, so there the nearest index is the best.

*What bounds the harm (new).*

- It fades with the sample. The same law, 700 to 1,500 draws a size:

  | rows | draws without a treated row at the site | ordinary, nearest, direct | error (RMSE) |
  | --- | --- | --- | --- |
  | 300 | 0.56 | 0.803, 0.762, 0.906 | 0.0199, 0.0137, 0.0099 |
  | 1,000 | 0.125 | 0.878, 0.843, 0.927 | 0.0113, 0.0064, 0.0049 |
  | 2,000 | 0.02 | 0.916, 0.904, 0.919 | 0.0081, 0.0036, 0.0032 |
  | 4,000 | 0 | 0.930, 0.937, 0.937 | 0.0055, 0.0022, 0.0022 |

- The point is better than that of the ordinary projection at every size. Coverage is lower because the interval is narrower around the same missing information.
- With a binary outcome, 150 draws in which the site has no treated row: 0.867 for `guard=()`, 0.887 for today's fit, 0.887 for the nearest index, 0.893 read directly (Monte Carlo error 0.026). No loss is visible there.

*Validity.* The asymptotic argument stands. What suffers is the rate at which a sparse site fills.

*The label: the sparse-arm rule does **not** catch it.* That rule counts the rows that are present. In a site with no treated row nothing is counted. In those 150 binary draws today's fit reads `supported` with an interval in 115. The continuous example reads `experimental` partly because no row covers a continuous outcome, and section 6 plans such a row. So the limits text must say it. No label rule is proposed.

*Which measure (new).* One number per arm: the largest distance between a row's own index and the index it was read at. The share of replaced rows is useless, because with a continuous index half of the rows or more are always replaced.

| law, 1,000 rows | largest distance, median | share of rows replaced |
| --- | --- | --- |
| the gap law, site without the arm | 0.401 | 0.60 |
| the gap law, site with the arm | 0.003 | 0.60 |
| `score`, `two` | 0.070, 0.067 (95%: 0.104, 0.109) | 0.51 |
| `trial`, `strata` | 0 | 0 |

It needs no cutoff, no refit and no change of label.

*Severity.* Minor: finite sample, no wrong theory, a point better than the ordinary one, and a cost that is mostly not new. The disclosure is required, since the plan gives a worst loss of 0.012 at 1,000 rows.

*Section 2, after "That is the fault of X356, and this row must not add to it."* Add

> *What it costs.* Where a small site lacks an arm and the outcome fit is weak, a linear regression read directly can do better. With 4% of 1,000 rows at 0.05, the rest between 0.45 and 0.80, a constant outcome fit and a continuous outcome, the first coefficient covers 0.890 for the TMLE projection, 0.838 for the nearest index and 0.922 read directly. With fitted main effects the order is 0.929, 0.958, 0.927. The loss is gone at 4,000 rows, where the site always has the arm. The sparse-arm rule does not see such a site, since it counts the rows that are present. So the record keeps, for each arm, the largest distance between a row's index and the index it was read at, and `correction_check` prints it. It changes no label.

*Section 3.6, table.* Add the row

> | new `ReductionFluctuation.nearest_distance` | one number per arm, over the rows of positive weight | `None` |

*Section 3.9, end.* Add

> It also prints `nearest_distance` as `diagnostic`.

*Section 4, "Nearest index".* Add

> In the first two trials `nearest_distance` equals the gap computed by hand.

*Section 6, after "and the text names low-degree polynomials of the index."* Add

> It also says that the study has no site or group of rows that lacks an arm, where the interval can cover too little; the new row says the same.

## 3. The three arrays for ĝ

*Confirmed numerically.* `index.py`: with a raw divisor 13 of 100 draws at logit SD 1 miss 1e-8, with the bounded one none.

*Partly, because the library does it right.* `reduced_mechanism_covariate` bounds the mechanism before it divides, and takes the lower arm as one minus the bounded upper arm. `reduced_correction_parts` does the same with any array it is given (`influence.py:6444`). A build that passes the raw `ĝ` through both gets the bounded divisor. The reference of 2a.4 already solves the bounded score and stops a build that does not. The interval is withheld. Minor; the text should still name the arrays.

*Section 3.4.* Replace

> (8), `Q_r` at `ĝ`, `solve_bounded_mechanism` once on the reduced columns,

with

> (8), `Q_r` trained and read at the raw `ĝ`, `solve_bounded_mechanism` once, started at the raw `ĝ`, on the reduced columns of `Q_r/ḡ`, where `ḡ` is the initial `ĝ` at its bounds and, with two arms, the lower arm is one minus the bounded upper arm,

*Section 3.6, row `mechanism_index`.* Replace

> `ĝ`, for the denominator of `D_A`

with

> `ḡ`, the array that divided the columns of (9), for the denominator of `D_A`. The residual reads the returned, bounded `g*`

*Section 2a.4.* Replace

> One draw has an active bound after the tilt and one has not.

with

> One draw has an active bound after the tilt, one has not, and one has a raw `ĝ` outside the bounds before it.

## 4. The few-cluster probe does not read the bias gate

*Confirmed.* `x313_later_code/run.py` reads bias only through the study's own summary, at 8,000 draws. A positive cell passes on coverage **and** `bias_equivalent` (`property_verdicts.py:2747`). `bias.py`: a shift of 0.25 SD moves the end of the bias interval from 0.050 to 0.300 against 0.25, and the screen still passes 100% of 1,000 resamples. X313 could leave the bias out, because its changes barely move most points. This one moves every point.

*Partly on the spread.* The reading of the SE ratio already divides by the paired ratio of the spreads (`moved_spread`), but without its error. The bias gate, which is also in units of the spread, does not read it.

*What to add (new).* Three things, all in the units of the study's gates:

1. The recorded bias plus the mean paired change, over the ratio of the spreads, plus the half-width at the study's 8,000 draws.
2. The same spread ratio, with its error, in both readings.
3. More draws where the 99% end of a reading crosses its bar.

I tried this reading at 20 clusters with a prototype of the corrected form inside the library (cross-fitted, linear regressions, out of fold), on the study's own draws, against today's fit: 100 draws a law, 295 for `equal10_arms`, 14 cells.

| reading | over the 14 cells | bar |
| --- | --- | --- |
| end of the bias interval | 0.03 to 0.12 | 0.25 |
| its 99% bootstrap end | 0.05 to 0.24 | 0.25 |
| the end of the interval, no bootstrap, after a planted shift of 0.25 SD away from zero | 0.26 to 0.38: every cell fails | 0.25 |
| X313's upper SE ratio, with the change added | 0.95 to 1.07 | 1.20 |

So the reading separates, and the real change should pass with 400 draws. The prototype is not the final code, so the probe is still needed. The coverage reading stays X313's: the review lists its low power under "no finding", and a 99% end there would cross the bar in most cells at 400 draws and cost about 12 CPU hours.

*Cost.* None at the start. An extension to 2,000 draws costs about 0.55 CPU hours for one law and count, both sides.

*Severity.* Major. The probe is the only evidence for keeping the study's verdict, and a failed gate can pass it.

*Section 5, "The few-cluster study".* Replace

> It adds the paired change to X313's reading of coverage and SE ratio, not to the first record, and reads the study's own bars.

with

> It adds the paired change to X313's reading of coverage and SE ratio, not to the first record, and reads the study's own bars. X313 reads the bias only at 8,000 draws. This change moves every point, so the probe reads the study's bias gate at every size: `|b + m|/q + 2.576/√8,000` must be below 0.25, where `b` is the recorded standardized bias, `m` the mean paired change of the estimate in standard deviations of the base, and `q` the spread of the estimates of the head over that of the base. The SE ratio is divided by the same `q`. A cell whose 99% bootstrap end of either reading crosses its bar is refitted with more draws before it is read. The base fits of the same draws stand in for the 100 audit draws. A test moves every head estimate of a cell by 0.25 standard deviations, away from zero on the side of `b`, and the cell must fail.

## 5. The shared fluctuation

*Confirmed.* `edges.py`: `E[P_n C]` is −0.0452 before the targeting and −0.0238 after it, for seven rows and a linear regression; a changed held-out outcome moves its own fold's `C` by up to 0.0040, and by 0 when only training rows target. All folds share the coefficients of (8). For regressions that are linear in their targets the dependence goes through `p` numbers that converge, so it vanishes to first order. For a tree a split can jump, so the split alone proves nothing. No failure was shown: the plan's five-fold runs with trees lose at most 0.006, and cross-fitted fits read `experimental`. Minor.

*Section 2.* Replace

> Suppose that `Q̄¹` and `Q_r` converge in `L_2` to some limits, right or wrong, and are cross-fitted or in a Donsker class.

with

> Suppose that `Q̄¹` and `Q_r` converge in `L_2` to some limits, right or wrong, so that the weighted scores, summed in clusters, converge too, and that they are cross-fitted or in a Donsker class. With folds, the one coefficient vector of (8) still reads every row, so a cross-fitted `Q_r` must also be stable: a vanishing change of that vector may move it only by a vanishing amount in `L_2`. Regressions that are linear in their targets are stable. For trees it is an assumption, which no split and no declared class shows.

## 6. What users lose

*Confirmed:* `compare.py`, a five-knot spline reduction reads `supported` today and will read `experimental` with its interval kept. `width.py`: of three fits with intervals throughout, one slope widens by 7.7%. `loss.py`: 0.098 of bias under a false declaration, against 0.0007 today. `_guard_note` returns the "ordinary TMLE" note when the guard is empty.

*Not confirmed:* that the plan hides the cost. 2a.1 gives the spread at 4,000 rows (0.67 to 0.71 against 0.81 to 0.89), which is more than 7.7%. Section 1 promises the caveat in the guard note, the guide and the PR body, and section 7 repeats it for the guide. A warning at fit time is a new rule and is not needed. Minor.

*Section 1, "The guard in force".* Replace

> This must not be silent.

with

> This must not be silent. The guard note goes by the declared guard, so `("g",)`, whose guard in force is empty, prints the same caveat and not only the note of an ordinary TMLE.

*Section 2a.1, "What it costs".* Add at the end

> So some intervals get wider: at 1,000 rows, in three binary fits that read `supported`, by up to 7.7%. A spline reduction loses the `supported` label and keeps its interval (section 3.10).

## 7. All arms in equation (10)

*Confirmed.* `pair.py`: six columns leave 0.058 and 0.067 on the third arm, eight leave less than 5e-17, and the coefficients of (8) are the same. `reduced_outcome_submodel` builds every arm, `_term_rows` reads every arm, and section 3.5 of the plan speaks of `pK` columns. So the plan contradicts itself.

*Which way.* **Keep all `Kp` columns, as today.** This is the simplest and the safest: no reader, record or test needs a case for a skipped arm. The columns of an arm outside the pair are zero outside that arm's rows and predictions, and those of (8) and of the pair are zero there, so the fit splits and the pair cannot move.

*Severity.* Major: the plan orders a build whose own check reports unsolved equations for every such fit. No interval is shown and no point is wrong.

*Section 2, the one-pass form.* Replace

> Equations (8) and (10) are one concave fit on `3p` columns, `p` for (8) and `p` for each arm of the contrast for (10). An arm outside the pair touches neither.

with

> Equations (8) and (10) are one concave fit on `p + Kp` columns for `K` arms, `p` for (8) and `p` for each arm for (10), as the code builds them today. The columns of an arm outside the pair are zero in the rows of the pair, and those of the pair are zero in its rows. So they solve the scores that the record and `correction_check` hold for that arm, and do not move the pair.

*Section 4, the row "the six-score test with three arms" of the second table.* Replace "keeps its purpose, with an estimated mechanism" with

> keeps its purpose, with an estimated mechanism, and also asserts that the six scores of (10) are solved

## 8. The cutoff

*Confirmed.* The largest singular value of `m` columns at unit root mean square is at most `√(nm)`. So a dropped direction leaves a mean score of at most `1e-9 √m` times the root mean square of the residual. For eight columns that is 2.8e-9, and `pair.py` gives 1.75e-9. Nit: the scores are recomputed in the original columns anyway.

*Section 2, "The span of the columns".* Replace

> A dropped direction leaves a score of at most 1e-9 times the residual norm, which is all that the expansion reads.

with

> For `m` columns a dropped direction leaves a score, in the scaled columns, of at most `1e-9 √m` times the root mean square of the residual (both weighted), which is all that the expansion reads.

## 9. The pilot helper

*Confirmed.* `pilot.py`: 10,000 requested, 5,600 drawn, because `payloads` takes the smaller of the request and the group's run size.

*Effect.* Small. The rule then asks for 5,200 instead of 4,400, and the floor is 5,600 either way. The pass probability at 5,600 is 0.971 instead of 0.987. The pilot's summary shows the count. Minor, but the plan's "10,000 draws" would be false.

*Which edit (new).* In `projection_methods_properties.payloads`, let the request set the count when the stream starts with `pilot`, and keep the smaller of the two on every other stream. `requested_replicates` takes the same number.

*Registered groups.* None changes. The only pilot group is `dr_known_4k`: 3,200 draws requested, run size 5,600. I compared the keys before and after the edit for the full run, the smoke at 1 and 20, the tests' budget of 2, and both pilot streams: the same for every group that runs. The new group then gets 10,000 distinct keys.

*A second trap.* `main()` of the pilot pools every `pilot*-rows.parquet` of its folder, sizes all calibration arms together and writes over the first pilot's CSV. "Sized alone" needs its own folder and file.

*Section 5, the table "The study's own checks change first".* Add the row

> | `projection_methods_properties.payloads`, `projection_methods_pilot.py` | on a `pilot` stream the request sets the number of draws; today it is cut to the group's run size, so 10,000 would give 5,600. `requested_replicates` follows. Every other stream keeps the cut, and the keys of the registered groups do not change. The new group's pilot has its own raw folder and summary file, and its size is read from its three arms alone. A design test counts 10,000 distinct seeds |

## 10. Wiring

| point | verdict | text |
| --- | --- | --- |
| bound check also for `("g",)` | right: with no reduction the fit skips the declared form. `bounds.py`: a direct `retarget` answers with 223 rows cut | 3.1: replace "The bound check of section 2 stands at its top." with "The bound check of section 2 stands before the dispatcher, where the bounds of the group are resolved (`tmle.py:10062`), for every projection with declared probabilities and a nonempty declared guard, so `("g",)` gets it too." |
| source of `corrects_point` | right: the estimated form has corrections too, so their presence cannot decide | 3.3: after "gains `corrects_point: bool`." add "It is true when the draw's record has a `point_correction`, and `TargetContext` carries it from `tmle.py:11781` to `targets/base.py:665`." |
| units of `point_correction` | right: `_term_rows` multiplies stored scores by the range | 3.6, table: replace "`P_n C`, `p` numbers" with "`P_n w C`, `p` numbers, treated minus reference, in outcome units, before `M⁻¹`. The identity row does not scale it again" |
| absent scores and trace | right, small | 3.6, below the table: "With declared probabilities the stored score of (10) is an empty array, and the entries of (9) and (10) in the one trace row are missing (`nan`), not zero." |
| training rows under folds | right: the reading needs the rows of the fold's own fit, in both constructions | 3.2: replace "among the positive-weight training rows of arm `a`, for the rows and for each slab" with "among the positive-weight rows of arm `a` that trained the fit that predicts, which is the fold's own fit under `"pooled"` and `"foldwise"` alike, for the rows and for each slab" |
| default guard in `_build.py:75` | partly: it must not change at all. It serves the arm-mean rows, and section 6 already gives both declared rows `guard=("Q",)` | 3.10, second table: replace "the key in `_support.py`, with `reduced_crossfit`; the default guard in `_support_families/_build.py:75`" with "the key in `_support.py`, with `reduced_crossfit`; the default guard in `_support_families/_build.py:75` stays, since the arm-mean rows read it" |
| last step of a pipeline | right: a tree after `PolynomialFeatures` must not pass | 3.10, "The label": replace "or a pipeline of `_fixed_basis_transforms()`, which has no splines" with "or a pipeline of `_fixed_basis_transforms()`, which has no splines, that ends in one of these two" |

Minor. The tests of section 4 on routes, checks and labels would show most of these to the builder.

## The first-round findings called "not closed"

- **12.** `Q_r` alone as a full construction, the signed identity and the readers are specified. What was open is closed by the texts of 3 (index), 7 (scores of all arms) and 10 (flag, units, folds). Minor beyond those.
- **14.** The arithmetic was checked again (`gates.py`: 0.9867 at 5,600). Only the helper of finding 9 was open.
- **15.** The history and the rerun policy are right. The probe needs the text of finding 4.
- **8.** The cutoff is a nit. The part on three arms is finding 7, and is major because the plan's answer named the wrong set.

## Limits

No suite and no registered study ran. The corrected form here is a prototype: its `Q_r` is out of fold with pooled targets, not the leave-two-out slabs. The few-cluster numbers are for 20 clusters only.

## Remediation in rev 5

Each text above went into [plan.md](plan.md) as written, in the place it names. Three uses of `ĝ` in the estimated form of section 2 now read `ḡ`, as finding 3 asks, and the budget names the extension of the probe. Nothing else changed. The new scripts of this check are in [evidence-check/repeat](evidence-check/repeat/).
