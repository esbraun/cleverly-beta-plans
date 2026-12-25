# X338: review of plan rev 7

**Verdict: amend then implement.** Blockers 0, major 0, minor 3, nits 1. Each amendment is one or two sentences in section 5 or test 13. No new plan review is needed after them.

Read at plans commit `756e94b5`, against cleverly-tmle `36e56a91`. Only the change from `ccb06932` was reviewed. No library code of the plan exists. My scripts lie outside the repository and are not kept.

## The three findings of review 6

| # | state | evidence |
| --- | --- | --- |
| 1, a cell moves until a wrong rule passes | closed for the share withheld. Findings 1 to 3 below concern what is left around it | section 5 |
| 2, $J_r$ can be singular | closed, and the text is right | see check 1 |
| 3, no test of the inner cells' part and weights | closed. Both controls change the curve, so an equality test catches them. Review 6 measured $R$ of 1.080 and .855 against .840. One word is now ambiguous: finding 4 | test 13 |

## Check 1: $J_r$ and the tests

- The retention has the upper bound 1 (`_prefix.py:235`), so $\pi^b\ge\pi$ and $r\ge1$ on every row with a positive raw retention. With $r=1$ on the raw-0 rows, $J_r-J=P_n\,w^{obs}(r-1)w\kappa\sum_c\varphi_c\varphi_c^\top$ is positive semidefinite. So $J_r$ is invertible whenever $J$ is.
- The value $r=1$ does not hide a raw 0. A coefficient that reads such a row takes $R=0$ in any case.
- The new control of test 8 must fail. With every followed row of a stratum left out, that stratum's block of $J_r$ is 0 and the solve stops.

## Check 2: can a right rule be stuck?

No finding. The pilot sends a cell to the check when its share withheld is under .994, which is at least 13 shown draws in 2,000. I ran the two cells with the widest spread of $R$ in the results, at the plan's 16,000 rows, with new seeds.

| cell | draws | median $R$ | largest $R$ | distance of the mean from .95 |
| --- | --- | --- | --- | --- |
| C2, five folds | 530 | .72 | .890 | 3.2 to 3.5 SD |
| C3, `SDR`, five folds | 200 | .709 | .880 | 3.1 SD |

No draw was shown. So the right rule is not expected to enter the check there. If it does, every branch names a next step: stop, a changed cell, or a reopened plan. Each branch can be decided, because the shown draws can be fitted again from their seeds and the reference fit is in the study.

## New findings

### 1. Minor: two sentences still move a cell without the check

The check says that only a thin cell gets more rows or a larger bound. Two other sentences do not agree.

- The pilot says that a control that covers above .88 gets a larger bound, and that a reference under .94 gets more rows. A cell can meet one of these and also have a share under .994. The plan does not say which rule wins. If the control rule wins, a cell whose check says "the plan reopens" gets a larger bound, and a wrong rule can pass after it. This is a real case: C4 and C5 covered .900 and .917 in 60 draws.
- "Sizing" still says of a share withheld under .99 that "only the rows or the bound move". That is the rule of rev 6.

**Fix.** Add to the pilot: "When a cell of C or I1 has a share withheld under .994, the shown-draw check comes before every other change of that cell or its law, and only a thin cell moves." In "Sizing", end the sentence with "so there only the rows or the bound can help, and only after the shown-draw check".

### 2. Minor: "thin" is read from a point estimate on as few as 13 draws

The check calls a cell thin when the unclipped fit covers under .90 on the shown draws. The count is reported, but it does not enter the decision. In the pilot the count can be 13 to 20.

| shown draws | true coverage .95, read as thin | true coverage .80, read as sound |
| --- | --- | --- |
| 13 | .135 | .234 |
| 19 | .245 | .083 |
| 40 | .048 | .076 |
| 60 | .030 | .031 |
| 100 | .011 | .006 |

So a rule that misses draws can be called thin with probability up to about .25, and the cell then gets the larger bound. The first step of the check still catches every defect of the code, so this concerns only a fault of the formula itself.

**Fix.** Call the cell thin only when the coverage is under .90 and its one-sided exact upper 95% limit is under .95. At 13 shown draws this needs 3 misses, and a sound fit reads thin with probability .025. When the coverage is under .90 but the limit is not under .95, add pilot draws of the same cell with new seeds, pool them, and read again. The cell itself does not change.

### 3. Minor: after a code defect, only the red cell runs again

The red reading says that a defect is fixed "and the cell runs again with new seeds". The status and `bound_ratio` of every cell come from the same code. After a fix, the green cells (S, N, E and the other cells of C) would be evidence for code that does not ship. The pilot also says only that "the change stops", and names no next step.

**Fix.** Say in both places: "A defect in the code is fixed, a test that fails on it is added, and every cell that reads the changed code runs again with new seeds." In the pilot, this means a new pilot of those cells.

### 4. Nit: "the second frame" in test 13 is now the third

The new first sentence adds a frame before the two old ones. The control "$J$ in place of $J_r$, which must fail on the second frame" means the frame with a constant retention. Counted now, the second frame is the one where only the retention clips. There the coefficient can stay withheld with $J$, so the control need not fail.

**Fix.** Write "which must fail on the constant-retention frame".

## Check 3: other sentences

No finding beyond the "Sizing" sentence of finding 1 and the frame of finding 4. Sections 2, 3, 7, 8 and 9 agree with the change.

## Remediation (plan rev 8)

All four are adopted: the order of the check and the sizing sentence, the limit for a thin cell, the rerun after a code defect (section 5), and the name of the frame (test 13).
