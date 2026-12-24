# X326: implementation review e, the fixes of the second-pass review

Code: cleverly-tmle `cc6681e8..e5096133`. Plan and `evidence/paired_read.py`: the uncommitted edits in this checkout.
The probe files in `/tmp/probe` were only read. No study and no fast suite was run.

**Verdict: accept after small edits.** No blocker and no major. The two code fixes are right. Finding 1 fails lint, and finding 2 is a wrong sentence on the public page. Findings 3 and 4 are gaps beside the fixes, and 5 is optional.

| # | severity | finding |
| --- | --- | --- |
| 1 | minor, fails CI | a docstring line of 149 characters |
| 2 | minor, text | `inference.md` puts the lengthening cut at the wrong end of rho for a lower bound |
| 3 | minor, evidence | the exact bound covers no change, but not 1 to 5 changes |
| 4 | nit | `std_error == 0` still drops the end's error, on several splits only |
| 5 | nit | no test needs the repair of the oracle |

## 1. The docstring line fails ruff

`src/cleverly/sensitivity/_limits.py:128` has 149 characters: `ruff check` gives E501. The formatter does not see it.
**Fix.** Wrap the paragraph. In the same edit, rewrap the short line in the Notes (`first-order one. In the other direction the end's error`).

## 2. "At -1" is wrong for the lower end on the page

`docs/technical-reference/inference.md` defines rho as the correlation of the two *estimates*, with a sign that differs by end. At the lower end the parts cancel when that rho is +1, not -1. So "At $-1$ that makes the limit longer" holds for the upper end only.
The plan defines rho in the direction of the limit, so its "cut at -1" is right. The docstring names no value and is right.
**Fix.** Say "Where the two parts offset each other, the cut makes the limit longer than the first-order one", or define rho on the page as the plan does. Rewrap the short line "combine each part by the median rule. Where the errors".

## 3. The reader treats few changes as better known than none

With 1,000 probe draws, `paired_read.py` gives these 99% reaches for the share of draws that change (the change's part alone):

| draws that change | reader: share plus half-width | exact upper bound |
| ---: | ---: | ---: |
| 0 | .0053 (the new exact bound) | .0053 |
| 1 | .0036 | .0074 |
| 2 | .0056 | .0092 |
| 5 | .0107 | .0141 |

Also, 2 gains and no loss give the *lower* side a reach of only .0036 - .002, although nothing was seen that rules out a loss share of .0053.
Of the 146 readings now in `/tmp/probe`, 87 have 1 to 5 changes and 42 have none, so this is the common case.
**No decision moves.** With exact 99% bounds on gains and on losses, each added end by end, every gated reading of study D and of the learned rule's primary phase still passes. The tightest is `S7_optimal_upper__measured` at .975 (2 gains): lower end .95501 against .955, where the reader prints .9607. With a stricter split of the error between gains and losses it reads .9543, so the margin there is nil. The learned rule's property phase had no reading yet.
**Fix.** Use the exact bounds on gains and on losses for every reading, and say so in plan section 5. If the normal interval stays, state that it is approximate where few draws change, and take more draws for the S7 cell. The code comment "floored at one draw so that no change does not read as certainty" now describes the branch below it; move it or drop it.

The statement on the covariance is right. With g and l the shares of gains and losses and c the old coverage, Cov = -[l(1 - c) + g c], which is never positive. The zero-change bound 1 - .005^(1/m) is right too.
The four stored `paired-*.csv` files predate the new columns and the present rule, so they need the new readings.

## 4. A zero error of the mean itself

`_limits.py` sets `carried` to 0 and `excess` to 1 when `std_error` is 0. With mean .5, bias .1:

| error of the mean, bias term, end | half-width |
| --- | ---: |
| 0, .01, .03 | .0179 |
| 1e-12, .01, .03 | .0536 |
| 0, 0, .03 | 0 |
| 1e-12, 0, .03 | .0493 |

This is the jump of finding 2 of the check, in the other part. It needs several splits, a majority of them with an exactly zero curve for the mean. A mean with a constant arm has its interval withheld and does not take this path, so I know of no fit that reaches it. On one split the end's error equals the bias term's, and the value is right (.0179 at both 0 and 1e-12).
**Fix.** Optional: at `std_error == 0`, use the limit value `z * end_std_error` for `carried`. Otherwise state the case in the comment.

## 5. The oracle's repair is not exercised

At both near-tie inputs, at each end, the old and the repaired oracle agree with the shipped value to 1e-14: the oracle searches over x and not over the angle, so its ties fall elsewhere. The new tests compare the package with itself and do not call the oracle. They are valid, because an order needs no oracle.
**Fix.** Optional: assert `shipped(...) == approx(by_hand(...), rel=1e-9)` at the near-tie inputs too.

## What was checked

- **The search.** Against a search of 20,001 angles with up to 12 maxima refined, on my own writing of the rule: the largest shortfall is 7e-14 on 16,000 random inputs and 3e-14 on 14,852 near ties (relative; before the carried floor). The old search loses up to 1.6e-4 at the same ties. At most 6 grid maxima were seen.
- **The periodic edge.** The grid holds both -pi and pi, so `np.roll` compares each with its own copy. Because the test is `>=`, a peak there is kept, and the refinement passes the edge on both sides. Smooth, cusped and flat-topped peaks moved across the edge in 303 steps: largest shortfall 6e-9, at the cusp, which is the last step's width. A plateau is kept at every one of its points, which costs time only.
- **Zero errors.** `bias_std_error = 0` now gives `max(own, carried)`: .04933 at an end error of .03, equal to the value at 1e-12, and the own distance where the end's error is no larger. On one split the two errors are the same number, so the result is unchanged to the bit. The caller (`omitted_variable.py`) passes a zero bias only with no confounding or a zero bias term.
- **The tests.** `test_moved_mean_limits.py`: 146 pass. With only the old search put back, the two near-tie tests fail. With the whole old function, those two and `test_no_error_of_the_bias_term_keeps_the_carried_distance` fail, and nothing else.
- **The oracle.** It maximizes over x with the largest y the ellipse allows, uses its own formulas and shares no code with the package. Taking the largest y is right because the bias part rises with y. It agrees with the dense search within 1e-8 at ties and 4.3e-7 at random inputs (a correlation of exactly -1, where the parts cancel).
- **The text.** The conditions of the first-order claim are right in the plan and the docstring. On the page, the condition on several splits comes only with the paragraph on repeated splits, which is enough once finding 2 is fixed. `|x| <= z` is right in both places: ellipses with |rho| < 1 satisfy it, and at |rho| = 1 it leaves the segment that the code searches.
- **Not reviewed, pending a run:** `@@SIM@@` in `inference.md`, and `test_x326_moved_mean_limits_reading.py` with its `reading.csv`.
