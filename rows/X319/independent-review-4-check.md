# X319: check of the fourth independent review

Reviewed change: the fix in cleverly-tmle `a35d6dd1..91e82a0d`. Review: independent-review-4.md. A session that did not write the change checked its eight findings.

**One finding must be fixed before the merge: 1, a major.** A working model can still show an interval for a cell that has no row. It happens with ordinary modifiers when the rows of a cell are alike, and the interval then never covered. The reviewer's reason is right: the limit does not know how many rows were summed.

**A structural rule ends it.** The empty directions are read from the rows themselves and not from sums of their squares. The same patch closes 2 and the reviewer's case of 3.

**No number of the study changes, and it does not need to run again.**

| # | finding | verdict | reviewer | severity here | known before | when |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | an empty cell can still look supported | **confirmed with real fits** | blocker | **major** | the defect yes (finding 7 of the last check), that the fix leaves it no | before the merge |
| 2 | the allowance can excuse a real loading | confirmed; a regression for this contrast | blocker | minor | no | closed by the fix for 1 |
| 3 | a joint test can rebuild the empty cell | confirmed on the reviewer's basis | blocker | nit | the basis yes, but it was called closed | reviewer's case closed with 1; the rest is a limit in the docs |
| 4 | the snapshot test accepts an unexplained withholding | confirmed | blocker | minor, test only | no | with 1 |
| 5 | the finite-difference allowance is too small | confirmed; **a regression** | major | minor | no | limit in the docs |
| 6 | a derived bootstrap loses an independent reason | confirmed for made-up flags; no real fit found | major | nit | no | one line, with 1 |
| 7 | the evidence test no longer recomputes every gate | partly confirmed: the verdicts are recomputed weekly, the gate values are not | major | nit | in part: the budget is declared | can wait |
| 8 | the text on silent cells is too broad | confirmed | minor | nit, text | no | with 1 |

---

Code: `91e82a0d`, compared with `a35d6dd1`. Method: fits through the public API, and a search that calls the library functions and compares them with exact fractions. No registered study and no full suite was run. Every fit below reads `experimental`.

## 1. An empty cell can still look supported

**Confirmed. Major.** Model `MSM.linear(modifiers=("V",))`, the higher level all treated. The table counts the fits that show the mean without treatment at the higher level, where no untreated row exists.

| fits, levels 36.6/36.7, 7.40/7.41, 120/121, 19/24 and 2.019/2.024 | `a35d6dd1` | `91e82a0d` | tried fix |
| --- | ---: | ---: | ---: |
| adjusting for the modifier alone, 2,000 rows, equal weights | not split | 6 of 120 | 0 of 120 |
| the same, 20,000 rows, equal weights | not split | **41 of 120** | 0 of 120 |
| the same, both sizes, lognormal weights | not split | 0 of 240 | 0 of 240 |
| all 480 fits above | 198 | 47 | **0** |
| 200,000 rows, equal weights | not run | 10 of 30 | 0 of 30 |
| 200,000 rows, lognormal weights | not run | 0 of 6 | 0 of 6 |
| 20,000 rows, 2% at the higher level (the rank check refuses 48 more) | not run | 10 of 32 | 0 of 32 |
| clusters of 4, 2,000 and 20,000 rows, three pairs of levels | not run | 15 of 36 | 0 of 36 |
| three levels and a line, the two upper ones all treated | not run | 14 of 48 | 0 of 48 |
| adjusting for a continuous covariate too, 2,000 rows | not run | 0 of 576 | not run |
| the same, 20,000 rows | not run | 0 of 240 | not run |

No fit of any version withheld a cell that has rows. The raw years 2019 and 2024, and 98.6 with 98.7, are refused by the rank check.

- **What it needs.** Rows of a cell that are alike: equal weights, and nuisance models that give the cell one value. Adjusting for the modifier alone does that. Such rows repeat the same rounding error, and the sum grows with their number. With a continuous covariate or varying weights the errors average out.
- **Order.** Sorted rows are worse at 2,000 rows (3 of 40 for each sorted order, 0 of 40 unsorted) and at 20,000 (16, 16 and 9 of 40).
- **One split** shows it more often than cross-fitting: 31 and 16 of the 47.

**The interval.** The reviewer's own design, 120 and 121 with 15,400 rows, binary outcome, one split: 0.507 with a standard error of 9e-13, status `influence_curve`. In the same design at 36.6 and 36.7 the cell was withheld.

**Coverage.** Continuous outcome, cross-fitted, with an interaction that the data cannot show:

| rows | fits | effect shown | its coverage | median standard error of the empty mean, by design |
| ---: | ---: | ---: | ---: | ---: |
| 2,000 | 240 | 25 | **0** | 0.0015 to 0.0019 |
| 20,000 | 180 | 53 | **0** | 0.0001 to 0.0002 |

**Why major and not a blocker.** The interval is wrong without limit, and the design is ordinary. But every one reads `experimental`, and the older code shows it about four times as often. It is the same defect that the last check rated major, and it is a condition of the merge all the same.

**Fix, tried.** See "The design" below. **Tests.** 15,400 rows for four pairs of levels, with one split and cross-fitted, and again with 40 untreated rows in the cell. Six of the eight cases fail on `91e82a0d`. A second test gives the sums a fixed error, so it does not depend on the machine.

## 2. The allowance can excuse a real loading

**Confirmed. Minor.** Levels 1 and 1 + 1/8192, binary outcome, cross-fitted. The table shows the mean without treatment part of the way to the empty cell; the mean at the level with data is 0.30.

| rows | way to the empty cell | estimate | `a35d6dd1` | `91e82a0d` | tried fix |
| ---: | ---: | ---: | --- | --- | --- |
| 2,000 | 0.2 | 0.448 | withheld | **shown, 0.016** | withheld |
| 200,000 | 0.2 | 0.438 | withheld | **shown, 0.0016** | withheld |
| 200,000 | 0.01 | 0.305 | shown | shown | withheld |

**Why minor.** It needs levels that differ by 1e-4 of their size and a question between them. For ordinary levels the largest part that passed was 0.001 (2.019 and 2.020), 1e-4 (pH) and 1e-5 (temperature). With the tried fix it is at most 1e-5.

**Fix.** The loading is now read without a solve, so a working model at one time point needs no allowance beyond 1e-8. **Test.** The case above; it fails on `91e82a0d`.

## 3. A joint test can rebuild the empty cell

**Confirmed. Nit.** The reviewer's basis with weights of 2^-24 runs: the three coefficients are shown and the joint test gives p = 8e-05. `a35d6dd1` gives the same.

- With the tried fix both slopes and the test are withheld. With both arms in the cell the test still gives p = 0.59.
- With the terms larger again (2^27 to 2^29) the joint test refuses, because the working variance is singular. A narrow window between the two checks remains in theory.
- In 1,843 random bases of ordinary kinds, no set of slopes passed one by one while a cell was empty.

**Why nit.** Two columns of 7e7 with opposite signs, and a weight of 6e-8. **No check of the tested subspace is needed.** The docs state the limit.

## 4. The snapshot test

**Confirmed. Minor, tests only.** The condition `clusters <= 40` holds for every count that the test uses. I withheld every projected coefficient: the test still passed. With the tried fix the same change fails four configurations.

What the test still establishes: no arm mean and no measured contrast moves, and other estimates move only to a stricter label that their own count explains.

Only three coefficients use the exception, with 2.71, 2.79 and 2.79 deciding clusters, and none has an empty or silent cell. So the author's explanation is true, and the test did not check it.

**Fix, tried.** The test reads the count from the working variance and requires less than 3. A second test checks that a count of 6 is not excused.

## 5. The finite differences

**Confirmed. Minor.** A projection, the higher level all treated, 2,000 rows. The table counts the contrasts at the lower level, which both arms hold, that are withheld. `a35d6dd1` withholds none.

| modifier | coefficients | numeric slopes | `gradient=` given | curve |
| --- | --- | ---: | ---: | ---: |
| 0.001 and 0.002 | 1000, -0.3 | 6 of 6 | 0 | 0 |
| 0.1 and 0.2 | 1000, -0.1 | 6 of 6 | 0 | 0 |
| 0.001 and 0.002 | 100, -26 | 4 of 6 | 0 | 0 |
| 0.001 and 0.002 | 1057, -782 | 2 of 6 | 0 | 0 |
| 0.01 and 0.02 | 1012, -80 | 0 of 6 | 0 | 0 |
| 0.065 and 0.070, pH, temperature, pressure, years in thousands, 0 and 1 | 0.1 to 18,000 | 0 of 42 | 0 | 0 |

Divided by 1,000, the contrast at 0.01 and 0.02 is withheld in 3 of 6 fits.

**Why minor.** It withholds and shows no wrong number, it needs an empty cell and very unequal coefficients, and two exact routes exist: `gradient=` and `effect_curve()`.

**No code change.** An error estimate would have to pass through every contrast, and a larger step would call the user's function further from the estimate. The docs name the case and both exact routes.

## 6. The derived bootstrap

**Confirmed for flags set by hand. Nit.** With a boundary node on a withheld input, the derived summary has `boundary_node=True` and `diagnostic=False`. I found no fit that does this. The boundary node belongs to other estimates than projected coefficients. A collaborative fit marks every bootstrap as a diagnostic, but it refuses a working model.

**Fix, tried.** A boundary node keeps the flag. **Test.** Beside the present bootstrap test; it fails on `91e82a0d`.

## 7. The evidence test

**Partly confirmed. Nit.**

| what | fast tests | weekly run, and pull requests that change the study |
| --- | --- | --- |
| gate values, one pair of readings in four | recomputed from the rows | not run |
| gate values of the other pairs | not recomputed | **not recomputed** |
| the verdict of every cell | one pair in four | recomputed from the rows of every cell |
| `gates.csv` agrees with the published verdict | every cell | not run |

A wrong decision in `gates.csv` is therefore caught: the weekly run recomputes the verdict from the same gates, and the fast test ties the file to it. A wrong value or limit that leaves the decision alone is not caught outside the subset. This comes from reading the tests and the workflow, not from a run.

**Fix, later.** Move the comparison of `gates.csv` into a test of its own with the `verification` mark. It must then accept that no subset is declared, because the present line `assert cells is not None` fails in the weekly mode.

## 8. The text on silent cells

**Confirmed. Nit.** With three levels, a line and a silent middle cell at 1, the scan withholds nothing, as it should. The text now says that the silent cells must be separated or alone in some direction.

## The design

**Would counting rows per cell and arm end it?** Only for a model with one term for each cell. A line over three levels can also have a direction without a row, and there no count of cells names it. The rule must read directions.

**What was wrong is where they are read from.** The library sums the squares of the rows. For a temperature the smallest real direction and the rounding error of that sum are close together, and the error grows with the number of rows. Read from the rows themselves, by a triangular factorization, the two are far apart:

| relative size, 7,374 designs of 2,000 and 20,000 rows | |
| --- | ---: |
| largest value of a direction without a row | 2e-14 |
| **limit** | **1e-11** |
| smallest value of a direction with a row, down to one row | 1e-7 |

**The rule, as tried:**

1. When a direction looks weak in the sums, it is read again from the rows. A design without a weak direction does not take this path, so its numbers stay the same to the last digit.
2. In a point working model the direction itself is the loading. No solve and no allowance for its error is needed.
3. The projections keep their count of rows per cell and arm. Their allowance for the solve goes too.
4. The longitudinal models use rule 1 and keep their allowance, with its cap. Their own scan of the cells already reads the designs.

**Comparison:**

| | `91e82a0d` | tried fix |
| --- | ---: | ---: |
| point working models, cells without data shown | 22 of 684 | **0 of 684** |
| the same, cells with data withheld | 415 | 409 |
| projections, empty cell shown, 1,843 designs | 0 | 0 |
| projections, level with data withheld | 0 | 0 |
| regimen models, empty or silent cell shown, 140 fits | 0 | 0 |
| regimen models, cell with data withheld, 210 fits | 0 | 0 |

The 409 are cells that one or very few rows inform, which the older rule on single units withholds on purpose. All of them are in designs with one untreated row in the last level.

**Is the present rule plus a small addition as good?** A factor for the number of rows would hide the empty cells, but it would also excuse larger real loadings and could withhold a rare cell. The structural rule is about 50 lines and needs one fixed limit. I prefer it.

**Cost.** None that I could measure at 200,000 rows: 1.4 seconds for the correction before and after.

## Recommendation

- **Must be in the merge:** the fix for 1, with its tests. The same patch holds 2, the reviewer's case of 3, 4, 6 and 8, all small.
- **Goes to the limits in the docs, in the same patch:** the numeric slopes (5), and a joint test at the edge of the rank check (3).
- **Can wait:** a full recomputation of the gate values (7).
- **Then stop.** The gap between the two sides of the new limit is seven orders of magnitude, and its size does not grow with the rows in any design I tried. I see no need for another outside repeat. Further designs at the edge of the rank check belong to the documented limit.

## Tests

505 tests in eleven modules on projections, working models, blips, hazards and the snapshot pass with the code and tests of the patch. One sentence in the docs was reworded after that run. Lint and format pass. The type check gives 13 errors before and after, none in the changed files.

## Does the study need to run again?

**No.** I fitted 30 fresh samples in each of the 42 cells, 1,260 in all, with `91e82a0d` and with the tried fix. All 163,500 recorded values are identical.

## What was not checked

- The registered study, the full suite, the docs build and the weekly run.
- Finding 1 at 200,000 rows with a continuous covariate: that run did not finish.
- The new limit in fits with more than 200,000 rows.
- Whether published studies of other rows hold a working model with such an empty cell.

The tried fix is [fix-structural.patch](evidence-review-4/fix-structural.patch), against `91e82a0d`.
