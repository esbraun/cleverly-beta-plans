# X338: review of plan rev 6

**Verdict: amend then implement.** Blockers 0, major 1, minor 2, nits 0. Each amendment is one or two sentences. The rule and its formulas are right. No new plan review is needed after the amendments.

Read at plans commit `ccb06932`, against cleverly-tmle `36e56a91`. No library code of the plan exists. Runs used new seeds. My scripts lie outside the repository and are not kept.

## The six findings of review 5

| # | state | evidence |
| --- | --- | --- |
| 1, inner omitted curve | fixed; new findings 2 and 3 concern its edge case and its tests | derived again, see below |
| 2, share withheld in the pilot, red reading | fixed as asked, but the pilot rule opens a gap: **finding 1** | section 5 |
| 3, rows of C1 to C3 | fixed | 60 new draws at 16,000 rows: `always:S1` covers .917, unclipped .950, withheld 1.00, largest $R$ .912; `always:S0` has $R=1$ |
| 4, `floor_status` and the clustered replay | fixed | the `msm=` bound curve is refused on main at 20 and at 60 clusters with `longitudinal_replay_fitted_bound_mismatch`, and it runs without clusters. When the replay passes `design` and `family`, it runs at both. So the repair can be built in this row |
| 5, support record of a blip coefficient | fixed | `blip:1772-1773` builds one record. `restamp_cluster_reference` returns a withheld estimate as it was built, so it does not repair the record, and the control of test 13 can fail |
| 6, census list | fixed | both studies are named, and the search finds the longitudinal `msm=` studies |

## Check 1: the inner omitted curve

The visit's fit solves $P_n w^{obs}\kappa w\sum_c\varphi_c\{\hat Q_c-\varphi_c^\top\beta\}=0$. Its curve is $J^{-1}w^{obs}\kappa w\sum_c\varphi_c$ times the bracket (`msm._influence`). At the raw retention each row takes the factor $r$, each cell's residuals take the raw weight, and the matrix is $J_r$. This gives $J_r^{-1}J\,r(D^{in}+\sum_c\ell_cO_c)$, as in the plan.

I rebuilt it from `cell_terms` on one fit with observation weights, where the retention and the cells both clip:

| quantity | largest difference |
| --- | --- |
| $J$ of the plan against `projection.jacobian` | 2e-16 |
| shown curve against `influence_curves` | 2e-15 |
| the plan's $D^{in}+O^{in}$ against the curve rebuilt at the raw weights (scale 21) | 5e-15 |
| $\hat\beta+\bar O^{in}$ against the one-step estimate of the projection under the raw weight | 3e-15 |

`blipr.py` computes the same formula. It has no observation weights in the cells' part, and its laws have none.

| cell, term W | blip: coverage, unclipped, withheld | inner: median $R$, withheld, coverage of the blip's truth |
| --- | --- | --- |
| K, bound .45, 20 draws | .900, .950, 1.00 | .988, .05, .950 |
| C7, 12 draws | .917, 1.000, 1.00 | .880, 1.00, 1.000 |
| C8, 15 draws | .200, .933, 1.00 | .465, 1.00, .467 |

For the intercept on law K the blip covers .750 and is withheld in every draw. The inner coefficient covers .950, with a median $R$ of .991, and is never withheld. These agree with the plan.

## Findings

### 1. Major: the new pilot rule can move a cell until a wrong rule passes

The pilot rule says that a cell of C or I1 with a share withheld under .994 gets more rows or a larger bound. This is the quantity that the gate "rule withholds" tests. A larger bound lowers almost any ratio, a wrong one included. The red reading asks first whether the rule is wrong, but the pilot rule does not ask.

*Witness.* Take a wrong rule that drops $\bar O$. On law Q, for the intercept, 15 draws at each bound:

| bound | wrong rule: median ratio, withheld | the plan's rule, withheld |
| --- | --- | --- |
| .20 | .933, .667 | 1.00 |
| .30 | .862, 1.00 | 1.00 |

So a larger bound turns the wrong rule from a failure to a pass. Tests 2 and 13 and the report of every pilot limit the risk, but the gate itself would be green.

The red reading alone is safe: its thin branch never ships the change, it only returns the cell to the design review. But it reads a point estimate on few draws. With 62 shown draws and a true coverage of .94, the unclipped fit reads under .90 with probability .08. It also does not name the unclipped fit for I1.

**Fix.** Before the pilot changes a cell for its share withheld, and before a red cell is called thin, do two things.

1. Compute $R$ of every shown draw outside the library with the formula of section 2, and compare it with `bound_ratio`. A difference above rounding is a code defect, and the change stops.
2. Read the unclipped fit on the shown draws. Only a coverage under .90 there allows the cell to change. Otherwise the plan reopens. Report the number of shown draws.

For I1, the unclipped fit is the same inner coefficient at $10^{-6}$, read against the blip's truth.

### 2. Minor: $J_r$ "built on the other rows" can be singular, and the fit then stops with an error

The row for `blip:1627` leaves the rows with a raw retention of 0 out of $J_r$. If they are all the followed rows of a feature's stratum, $J_r$ loses rank.

*Witness.* 600 rows, a rare binary feature, cell-mean learners, two folds, 40 draws. 37 fits run on main, and 26 of them have a raw 0 on a followed row. In 18 of the 26 the rank of $J_r$ is 2 of 4, and `np.linalg.solve` raises `LinAlgError`. So a diagnostic stops a fit that works today. The case needs a learner that predicts exactly 0 and a stratum with very few followed rows (1 to 4 here).

**Fix.** Keep those rows in $J_r$ with $r=1$, which is the excess of 0 that the blip already uses. $r\ge1$ on every row, so $J_r-J$ is positive semidefinite and $J_r$ is invertible whenever $J$ is. The rank was 4 of 4 in all 26 fits. The coefficients that read such a row still take $R=0$. Add to test 8 a frame where every followed row of one stratum has a raw retention of 0: the fit runs, the coefficients that read the stratum have $R=0$, and the others are finite. Control: the rows left out of $J_r$.

### 3. Minor: no test catches a wrong cells' part or wrong weights in the inner omitted curve

Test 13 rebuilds the curve by hand for the blip only. For the inner coefficients it checks a frame where only the retention clips and one with a constant retention. On both, $\sum_c\ell_cO_c$ can be near 0, and no observation weights are asked for.

*Witness.* The weighted fit of check 1, inner coefficient of W:

| formula | $R$ | status |
| --- | --- | --- |
| the plan's | .840 | withheld |
| the cells' part dropped | 1.080 | shown |
| $J_r$ without the observation weights | .855 | withheld, wrong value |

**Fix.** Add to test 13 that $D^{in}+O^{in}$ equals the inner curve rebuilt by hand at the raw weights, on the frame where both clip and with observation weights. Controls: the cells' part dropped; $J_r$ without $w^{obs}$.

## Checks with no finding

- **Check 2, agreement of the sections.** Sections 2, 3, 4, 5, 7, 8 and 9 and the results agree on the inner rule. No stale statement of rev 5 is left that changes a decision. Section 5 says that the probes of C2 and C3 are at 12,000 rows.
- **Check 4, the cited code.** `_fitted_replay_matches` compares `msm_fits` field by field. Both callers hold the fits before they store them, so they can store the returned ones. `_refit_template` is a shallow copy, so `_retention` survives on the kept estimator.
- **Check 5, the other new tests.** The clustered frames of test 10 fail on main, and a replay without `floor_status` differs from the fit. With $J$ in place of $J_r$ the constant-retention frame reads about .66, so that control fails as it must.

## Remediation (plan rev 7)

| # | answer | where |
| --- | --- | --- |
| 1 | adopted: no cell moves on its share withheld before the shown-draw check | section 5, "The shown-draw check", the pilot and the red reading |
| 2 | adopted: $r=1$ on rows with a raw retention of 0 | section 3, test 8 |
| 3 | adopted | test 13 |
