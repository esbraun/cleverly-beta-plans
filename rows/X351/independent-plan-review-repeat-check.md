# X351 independent plan review, repeat: check

Checked 2026-12-28 against plan rev 4 (4ab941da) and cleverly-tmle 581e1a3a. The [report](independent-plan-review-repeat.md) read the four amendments of section 2. All three findings reproduce. **After the check: 0 blockers, 1 major, 2 minors, no hold.** Two changes close all three. Both were run here, so no further plan review is due if the plan takes them as written.

| # | finding | reported | checked | closed by |
| --- | --- | --- | --- | --- |
| 1 | the new default test can call a solved fit unsolved, by coding | blocker | minor | change 1 |
| 2 | the floor can call an unsolved score solved | major | minor | change 1 |
| 3 | the scaled ridge of the hazard walk still reads a mixed coding | major | major | change 2 |

B2 and M1 are closed. The report confirms both on its own runs.

## 1 and 2. The default test and its floor

**Reproduced** (`one_row.py`): one row of 500 has weight 1e-6 and carries a feature alone, and all other residuals cancel.

- With the score summed as the library sums it, the fit is solved in the coding V and unsolved in V + 1.2, with the floor and without it. In V + 1.3 it is unsolved without the floor only. Main calls each of them solved.
- With a residual of 2e-9 on that row, the floor calls the fit solved at step 0, at a relative score of 2e-9 against the requested 1e-10. Without the floor it is solved in two steps.

**Severity.** Both are minor. They need a row of weight 1e-6 of the mean that carries a direction alone. The first costs a false warning, and no estimate of any size moves (the row's residual is below 1e-8). The second is stated in the plan ("a column's relative score can stay above `tol`, at up to `1e-13 L`"), but the plan also says that `converged` agrees with the score table, and there it does not.

**One cause.** The probe whitens a raw score that is already summed. In a shifted coding the raw sum carries the rounding of the large column, and whitening then enlarges it. The floor covers for this. With the score summed in the whitened basis there is nothing to cover (`direct.py`, 20 fits a row, default coding and recoded):

| weight of the row | solved, rev 4 with its floor | solved, whitened sum without a floor | that row moves by |
| --- | --- | --- | --- |
| 1, 1e-3, 1e-6 | 20 and 20 | 20 and 20 | 1e-10 or less |
| 1e-9 | 20 and 13 | 1 and 0 | 1e-7 |
| 1e-12 | 20 and 1 | 0 and 0 | 1e-4 |

In `one_row.py` the whitened sum solves every coding tried, at step 0 for the cancelling residuals and in two steps for the 2e-9 one. At 1e-9 and less both forms can end unsolved. Without the floor nearly all of them say so, in either coding, where the floor lets the verdict depend on the coding. Predictions of the other rows agree to 1e-14.

**Change 1.** Section 2, "The default test": the score of a projection is summed in the whitened basis, `mean of w r (H T)`, for the acceptance of a step and for the stopping test alike, with `math.fsum` or an equal. Drop the floor: the test is `√(sᵀG⁺s) ≤ tol / L`. State the limit: "at weights of 1e-9 of the mean and less on a row that carries a direction alone, a fit can end unsolved, and warns". Code: the score of a user-coded projection may not come from `contribution.mean(axis=0)` of the raw columns. Tests: `one_row.py`'s two laws at V, V + 1.2 and V + 1.3, through the solver's own sum (mutation: whiten the raw sum).

## 3. The ridge of the hazard walk

**Reproduced and wider** (`ridge.py`; design `[k, kA, W + k, A(W + k)]`, `scaled_var`, 1,500 rows, the change of the interaction in its standard errors):

| ridge | seed | k = 1,000 | k = 10,000 |
| --- | --- | --- | --- |
| rev 4, scaled to each column | 0 | 8.9e-6 | 9.0e-4 |
| | 1 | 8.5e-6 | **1.4e-2** (917 steps in place of 916) |
| carried by a Gram matrix | 0 | 5.8e-9 | 8.8e-7 |
| | 1 | 7.0e-9 | 3.7e-7 |

**Severity.** Major. The numbers are small, but a shift by 1,000 SDs is accepted by the rank check and is a coding that a user can have, for example a calendar year whose SD is a year or two. It breaks the plan's claim, and section 2a (4) says that such a fit ends the row.

**Change 2.** Under a declared rule the metric is `C + 1e-12 t G`, with `G` the design's Gram matrix over the scored rows and `t = tr(G⁺C) / p`. Any recoding `B` carries both terms along, `BᵀCB + 1e-12 t BᵀGB`, and `t` does not move. The variance floor that the library applies to the SDs is dropped there, because `G` does its work. Tests: k = 0, 1,000 and 10,000 at 1e-6 of a standard error, and the whole design times 1e-4 (mutation: the ridge scaled to each column).

`ridge.py` uses a fixed matrix that a recoding carries along in place of the design's own Gram matrix. The algebra is the same for both. The first step of the code is to confirm the table with the real one.
