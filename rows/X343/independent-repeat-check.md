# X343 independent repeat on the netting: check

Checked 2026-12-28. The [report](independent-repeat.md) read cleverly-tmle `6ad822cd` against `d2ae27d3`, the netting only. **After the check: 0 blockers, 1 major, 2 minors.** All three findings are factually right. One patch, [net_parts.patch](evidence-review/net_parts.patch), closes them. It applies to `6ad822cd` and changes the rule, its tests and `inference.md`.

| finding | reported | checked | new or on main | must close before | with the patch |
| --- | --- | --- | --- | --- | --- |
| M1, the residuals of a survival node mix horizons and use another average as their level | major | minor | new use at `6ad822cd` | the study, because it changes the rule | level corrected; the mix of horizons documented |
| M2, more noise in one other cell hides the silent cell | major | **major** | the interval is on main; the netting is new | the study | closed for the reported law; the limit that stays is documented |
| m1, the docs describe the remaining miss too narrowly | minor | minor | new | the merge | text added |

## The three questions

1. **Is `6ad822cd` better than `d2ae27d3` as a whole? Yes.** It takes the smaller of the old credit and a second one, so it shows no interval that `d2ae27d3` withholds. It closes B1 and moved 21 of 63,281 intervals in 33 study cells. Its cost on rare small payments is real and has to be in the docs (section 3).
2. **Is M2 a fault or a limit? Both, in separate parts.** The silent cell's own distance from the next cell was counted as noise. That is a fault, and a third reading removes it. When the other cells differ in level and also vary more, both readings of the outcomes and the residuals are large for true reasons. No netting of this kind sees through that, and dropping the netting loses 73% of the intervals of `loss_nodes`. That part is a limit, and the docs must state it.
3. **What must close before the study?** The rule change of the patch with its tests, and a new reading of the pilot counts of `loss_terms`, `loss_nodes` and `hazard_causes`. The texts must close before the merge.

## 1. M1

**Reproduced to every printed digit**: levels .12616, .13005 and .15845, and shares .1108, .1178 and .0985 for the first contrast.

*How often it matters.* Two-horizon survival fits of four laws, 60 samples each, with 8 coefficients and 40 random contrasts that read one horizon (`evidence-review/net_horizons.py`):

| | read | decisions that the patch moves | that the squares of the own horizon would move |
| --- | --- | --- | --- |
| coefficients | 1,920 | 0 | 0 |
| contrasts of one horizon | 9,600 | 3 | 11 |

The contrasts of the report were chosen near the cutoff. The largest move of a share is .068.

**Severity: minor.** No coefficient changes and about 1 contrast in 1,000 does, in either direction. The wrong level is a plain inconsistency, so the patch takes the mean of the row squares. Keeping the squares of each horizon would need a second record for each row, for that same 1 in 1,000. The docs now say that a row holds the mean over the cells that read it.

## 2. M2

**Reproduced.** Four equal cells, a cost of 150 times the usual one with probability 1/150 in one cell, and `wide` times the noise in the cell beside it. 600 samples of each law, no interval of a silent sample covers. The table counts silent samples whose interval is shown (`evidence-review/net_cost.py`, laws `wide_*`).

| law | silent samples | main and `d2ae27d3` | `6ad822cd` | patch | no netting |
| --- | --- | --- | --- | --- | --- |
| equal noise (B1) | 249 | 249 | 0 | 0 | 0 |
| twice the noise | 249 | 249 | 0 | 0 | 0 |
| 4 times | 249 | 249 | 249 | 0 | 0 |
| 6 times (the report) | 249 | 249 | 249 | 0 | 0 |
| 4 times, 60 rows a cell | 213 | 213 | 213 | 0 | 0 |
| 6 times, 24 rows a cell | 219 | 219 | 219 | 0 | 0 |
| 9 times | 249 | 249 | 249 | 249 | 249 |
| 6 times, and the other cells differ in level | 249 | 249 | 249 | 249 | 0 |

**Severity: major**, for the reason that B1 was: with the silent rows found and a large enough allowance, the rule cancels its own evidence. No interval is worse than on main.

**The fix.** The credit is the smallest of three readings: the two of `6ad822cd`, and the outcomes without the part of each loading along a silent direction. A row reads such a direction as a level and shows no variation in it. This is the ceiling that the report proposes.

**What stays.** In the last two rows the interval is shown and never covers. With 9 times the noise the allowance itself is too small (share .07 before the netting), and the netting then removes most of it, so 105 of 119 such samples in a run of 300 carry no label. With levels and noise together the share is .056, and the label is there. "Known misses" now has this case.

### What the patch costs

The same 63,281 intervals in 33 cells as in the [first check](independent-review-check.md):

- 66 more are withheld than at `6ad822cd`, and all 66 covered. No interval comes back.
- 65 are in `loss_terms`, of 11,553. Its first modifier goes from 51 to 59 of 946, which is 6.2% against a limit of 12%, and its worst modifier from 67 to 78 of 952. The regimen stays at 44 of 1,000.
- One is in `average`. The other 31 cells do not move, `rows_hazard`, `rows_competing` and `loss_nodes` included.

These counts come from the arithmetic applied to stored records. The patched library gave the same counts on 400 fits each of `loss_terms`, `average`, `loss_nodes`, `loss_confounded`, `survival_early`, `survival_late`, `ipsi_dose` and `rows_hazard`.

**Its tests hold it.** One new test fails without the third reading and another with the old level. The two rule modules (165 tests) and the design module (60) pass. The patch touches only the share that decides a label, and no estimate, standard error or limit.

## 3. m1 and the cost

**Confirmed.** The statement in the first check that the netting is not the cause holds for 51 of its 71 samples and not in general. With 24 rows and a covariate `6ad822cd` shows 56 silent samples, and the patch 39, as many as with no netting.

**Rare small payments.** A cell that pays .01 with probability .005, beside costs near .1:

| rows a cell | samples without a payment, of 600 | newly withheld | covered before |
| --- | --- | --- | --- |
| 150 | 299 | 299 | 298 |
| 60 | 439 | 439 | 439 |
| 24 | 519 | 519 | 519 |

The data are the same as with a rare large payment, so no rule can keep these and withhold the others. It is the trade that the plan makes for every silent group. The patch adds the first line to "What it costs".

The two texts and the cost line of the [first check](independent-review-check.md) are still open and are not in the patch.

## 4. Recommendation

1. Apply `net_parts.patch` to the row's branch, and add the texts of the first check.
2. Read the pilot counts of `loss_terms`, `loss_nodes` and `hazard_causes` again with the new rule before the declaration.
3. **No further repeat is due if the patch is taken unchanged.** The reviewer proposed the third reading and asked for the loss cells, which are measured here, and the row's own thread reads the patch before it takes it. A different change to the rule needs its own repeat.
4. The hold ends with the commit that holds the patch.

No decision for the owner of the project follows from this check.
