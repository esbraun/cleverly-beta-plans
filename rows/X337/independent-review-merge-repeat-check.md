# X337 check of the independent repeat review of the merge patch

| finding | reported | verdict | checked severity | origin | must close before |
| --- | --- | --- | --- | --- | --- |
| 1. The certificate accepts a separation of 1e-12 | blocker | true of the function, not reachable | not a defect | X337's root check | nothing |
| 2. The new guard rejects an equation with a solution | blocker | true of the function, practically right | not a defect | the merge patch makes it matter | nothing |
| 3. The reference level moves an interval | blocker | confirmed | major | X337's floor. The patch left it open past 20 cells and said so | the merge |
| 4. False warning of the ordinary one-step walk | major | confirmed | minor | X337, missed by the patch | the merge, because the fix is small |
| 5. The count of separated rows can be wrong | major | true of the function, not met in a fit | minor | X337 | nothing |
| 6. The reference level changes the floor under 20 cells | major | confirmed, moves no estimate | minor | X337's floor | the merge (text) |
| 7. The warning tests accept wrong text | minor | confirmed | minor | the merge patch | the merge, with 4 |

**Result: 0 blockers, 1 major, 4 minors.** [One patch](evidence-review/merge-repeat/fix.patch) closes 3, 4, 6 and 7. It applies to the
branch head `3fee0cb8`. **No declared study is affected, and no further repeat is needed** when the patch is taken unchanged.

The report read `a40e3fc1..e623d320`. Between `e623d320` and `3fee0cb8` the floor and the solvers did not change.

## Findings 1 and 2: the root check

**Finding 1 cannot occur in a fit of a working model.** The estimator refuses a design whose matrix has a reciprocal condition number under 1e-10. The reported
columns have 7e-17. With the odd entry 1e-3 away, the closest gap tried that the estimator accepts, the check finds the separation.

**Finding 2 needs a row whose weight is 1e-16 of the others.** With that weight the estimator refuses the design (8e-17). At equal weights it accepts the two rows that differ by
1e-8, and the check then withholds the interval. A finite solution exists there, but only with a coefficient of a million or more
and a fitted value of practically zero. An interval for it would mean nothing, so withholding is right. From a gap of 1e-5 on the check accepts the fit.

**Ordinary designs.** I drew 1,500 designs with 2 to 5 levels, four codings (indicators, a calendar year with its powers, shifted powers, random mixes),
binary and continuous outcomes, uneven weights and propensities down to .02. About half have a level without events, so the right answer is known.

| | designs |
| --- | --- |
| refused as collinear before any targeting | 689 |
| accepted, with a solution | 377, all answered right |
| accepted, without a solution | 434, all answered right, with the right count of separated rows |

Three more seeds of 700 designs each gave no wrong answer. `a40e3fc1` gives the same answers on the 1,500, so the patch did no harm here.

**Do not take the proposed null space by a direct decomposition with a machine-precision cutoff.** The cutoff of 1e-12 on the squared scale absorbs the rounding of a badly
scaled coding. A sharper one could miss a real separation, which is the worse error. I argue this from the arithmetic and did not test it.

## Finding 3: more than 20 cells

**Confirmed.** The reported fit gives .000489 and .000612 by the reference level, a move of 3.4 to 3.6 standard errors. The numbers at `a40e3fc1` are
the same, so **the patch does not cause this**. It repaired the fault for up to 20 cells and stated the rest as a limit. The text of that limit is
right about the size, but a factor with 21 levels is an ordinary modifier (a site, a state), and the interval is wrong without a sign.

**Main.** At a ratio of 20 main is sound. At 2,000 main reports 500 times the true mean at either reference level, and says that it did not converge.
So X337 improves the estimate and removes the warning.

**Size.** 4,200 rows, a correct outcome model, a constant (wrong) propensity, one level whose mean is lower by the ratio, every term crossed with the arm. The
target is the control mean of that level. 40 draws, so a coverage has a Monte Carlo error of up to .08.

| model | ratio | tree | low level left out: bias, coverage | another left out: bias, coverage | median move |
| --- | --- | --- | --- | --- | --- |
| 21 levels | 20 | before | -.01 SD, .90 | -.01 SD, .90 | 0 |
| 21 levels | 200 | before | .00 SD, .97 | +.07 SD, .97 | .06 SE |
| 21 levels | 2,000 | before | -2.67 SD, .28 | -.14 SD, .93 | 2.7 SE |
| 21 levels | 2,000 | patch | -.14 SD, .93 | -.14 SD, .93 | 0 |
| 5 by 5 levels, every product | 2,000 | before | -2.51 SD, .30 | -.15 SD, .82 | 2.5 SE |
| 5 by 5 levels, every product | 2,000 | patch | -.15 SD, .82 | -.15 SD, .82 | 0 |
| 21 levels and a yes/no modifier, no product | 2,000 | before | +.02 SD, .93 | +.03 SD, .90 | .006 SE |
| 5 by 5 levels, no product | 2,000 | before | -.17 SD, .93 | -.16 SD, .93 | .003 SE |

The .82 is the same at both reference levels, with about 170 rows in the cell and half of them controls. It is a small-sample matter and not the floor.

**Severity.** Major, as for finding 1 of the [merge check](independent-review-merge-check.md): it is the same fault with the same conditions, a wrong propensity and a mean
hundreds of times or more below the others. It does nothing at a ratio of 20.

**Fix.** Past 20 cells the cells are groups when the columns fit each cell its own mean: one factor, or factors with every product. Only then does the model
report a cell's mean. An additive model past 20 cells keeps its groups, because its low mean borrows from the other levels and its standard error is far larger than the
floor's effect (the last two rows).

- **The few-events label** now follows such cells too. A level with few events in a 21-level factor reads the label at every reference level.
- **The missing joint cell of a 5 by 5 crossing** closes with it.
- **Rows with zero weight** can still add cells. In a model with one factor or every product that no longer matters. In an additive one the last two rows bound the effect.

## Finding 4: the warning of the ordinary one-step walk

Confirmed. The merge patch gave three of the four branches of finding 3 of the merge check a true sentence, and the plain one-step walk was a fifth place. Main cannot reach it, because its floor
clips every step. Any `one_step` fit of an arm without events can. Minor: the status, the separated rows and the withheld interval are right, and only the text is wrong.

## Finding 5: the count of separated rows

The reported design has a feature of 1e-8 in one row and 1 in another. At 1e-6 and above the count is right, and it was right in all 434 separated designs above. A search that fails marks every
boundary row on purpose, so that no interval rests on it. No change.

## Finding 6: complements of indicators

Confirmed: the floors are 1.33e-6 and 2.17e-6. An indicator's zero rows pool the other levels, and two low levels pooled have a smaller rate than each alone. Both floors lie under what
the rule allows for each level. With two low levels of three, 60 draws each at 400 rows (ratio 200) and 2,000 rows (200 and 2,000) moved the mean by less than 1e-9 SE.
The patch states it in the table of coding limits.

## The patch

| part taken out | tests that fail |
| --- | --- |
| the cells of a model that fits each | 5: four designs, and the fit with 21 levels at two reference levels |
| the warning of the plain one-step walk | 1 of 1 |

The warning test now asserts the whole sentence and the count in it, on six solver settings in place of four.

- **What cannot move.** Groups change only for a model with more than 20 cells that fits each of them. On 3,000 random designs without products the groups are identical.
- **Tests.** The 9 test files on the floor, the coding, the step bound and the stopping rules pass (441 tests). `ruff` and `mypy` pass.
- **The `static` tier** ran on a first version of the patch, in a checkout without any study file: 7,702 tests pass. 36 fail, and the same 36 fail without the patch. Ten collection errors come from
  the missing study files. The documentation tests were run again on the final version, with no new failure. So the row runs the tier on its own checkout before it pushes.

**Declared studies.** I read the working model of every study module that builds one. Most use constants or one modifier. The most cells belong to the six-term family of
`projection-thin-cells`, at most 16. None passes 20 cells, so the patch changes no fit of any study. No rerun, and no **Recorded before** row.

## Is another repeat needed

No. [Early challenge](../../guide/early-challenge.md) asks for none when a small patch is taken unchanged from the reviewing session that wrote and tested it. This one changes one condition, one warning, two
passages of text and their tests. If the row edits the condition, a repeat of that edit is due.

**Recommendation.** Take the patch unchanged, then the docs review, full CI and the merge. No blocker is left, so this check removes the hold.

Scripts: [many_cells.py](evidence-review/merge-repeat/many_cells.py) (3 and 6), [root_check.py](evidence-review/merge-repeat/root_check.py) (1, 2, 5),
[report_cases.py](evidence-review/merge-repeat/report_cases.py) and [report_case_3.py](evidence-review/merge-repeat/report_case_3.py) (the report's own inputs).
