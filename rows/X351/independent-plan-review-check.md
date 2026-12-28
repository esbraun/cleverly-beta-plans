# X351: check of the independent plan challenge

Checked: plan rev 3 at `d877f3e7` and its prototype, against the library at `581e1a3a`. The challenge is [independent-plan-review.md](independent-plan-review.md) at `8d2209d7`.
"Main" is the shipped code, "plan" the plan's prototype, "fix" the prototype with the repairs of [fix.py](evidence-review/fix.py), which is a **prototype and not a reviewed change**.

**Recommendation: go on with amendments. No stop, no hold.** Every number of the challenge that was rerun came out the same, but none of its four blockers is one. Three findings are majors (B1, B2, M1) and
six are minors. The information walk itself held in every probe, and under default settings no fit moved with a coding that a user would choose.

| finding | their rating | verdict | checked severity | new with the plan or older | must close before code |
| --- | --- | --- | --- | --- | --- |
| B1 the default test reads the coding | blocker | confirmed, at a `tol` looser than the default | **major** | older, and much worse on main. New: the claim that it is gone | **yes** |
| B2 `target_weights=True` | blocker | confirmed | **major** | partly new: a one-column model is free of its units on main and not under the plan | **yes** |
| B3 the ridge of the hazard walk | blocker | confirmed, inputs contrived | minor | older | no |
| B4 Newton's inner tests | blocker | confirmed, inputs contrived | minor | older, the default solver included | no |
| M1 the hazard rule reads another curve | major | confirmed, and larger than reported | **major** | the curves are older, the claimed bound is new | **yes** |
| M2 the fold bound | major | confirmed: an approximation is used as a bound | minor | new | no |
| M3 rank and the inverse | major | partly confirmed: the library refuses the input, and the inverse is harmless | minor | new | no |
| M4 the prototype's covariance cut | major | confirmed; the planned cut gives the same evidence | minor | new | no |
| m1 weights in the comparison | minor | confirmed | minor | new | no |

"No" means that the finding goes into the same amendment as a sentence, a small code change or a test.

## Why none is a blocker

- B1 needs a `tol` that the user loosened. B2, B3 and M1 need a declared stopping rule. Neither is a default, and no label calls these fits `supported`.
- The differences in B2 to B4 are below the residual that `scaled_var` allows by design (0.14 to 0.18 standard errors at these sizes).
- On B1, B3 and B4 main does about the same or worse. The exception is the one-column model of B2, up to 0.08 standard errors.

What is wrong is the plan's claim. Its own end criterion (2a.4, 1e-6 of a standard error) is crossed on inputs that a user can bring, so rev 3 cannot be built as written.

## B1. The default test still reads the coding

Confirmed. The whitened norm is free of the coding, but the relative score of a raw column is not. In a column such as `V + 2` the intercept hides the score of a rare feature.
[codings.py](evidence-review/codings.py) `b1`: 300 rows, difference scale, in sample, 20 samples a cell, codings 0/1, 1/0 and 37.2/41.9. The spread is the largest difference between codings, in standard errors.

| share with the feature | `tol` | main: median, max | plan: median, max | plan: samples that move | fix: max |
| --- | --- | --- | --- | --- | --- |
| 2% | 0.005 | 0.43, 2.7 | 0.56, 2.1 | 13 | 1e-10 |
| 2% | 1e-3 | 0.80, 3.5 | 0.15, 0.96 | 12 | 1e-10 |
| 5% | 1e-3 | 1.8, 5.8 | 0.00, 0.68 | 9 | 1e-11 |
| 5% | 1e-6 | 1.9, 5.9 | 2e-4, 7e-4 | 11 | 1e-11 |
| 10% | 1e-3 | 2.3, 4.0 | 0.00, 0.32 | 2 | 1e-11 |
| 30%, or a normal modifier | 0.005 to 1e-6 | 1.6 to 6.4, 9.4 | 0.00, 0.00 | 0 | 1e-11 |

- **The input is natural.** A feature that 2% to 10% of the rows carry, coded 0/1 or 1/0, is enough. Only the `tol` is unusual. At the default 1e-10 the estimates agree.
- All these fits read `converged` under the plan. The iterative solver does not have the fault: Newton gave one number at `tol` 1e-10 and 0.005 ([unchanged.py](evidence-review/unchanged.py)).

**Plan change, tried.** Replace both parts of the default test for the one-step and the bounded walk of a projection by one test:

`L √(sᵀG⁺s) ≤ tol`, with `G = P_n w H Hᵀ` over the scored rows and `L² = max_i h_iᵀ G⁺ h_i` over the rows of positive weight.

For any combination `a`, `|aᵀs| ≤ √(aᵀGa) √(sᵀG⁺s)`, and `aᵀGa ≤ max_i |h_iᵀa| · P_n w|Ha| ≤ L √(aᵀGa) · P_n w|Ha|`. So `|aᵀs| / P_n w|Ha| ≤ L √(sᵀG⁺s)`: the test is free of the coding and implies the relative score of every column of every coding.
The score table therefore still agrees with `converged`, which was the reason to keep the raw part.

- *It can be reached.* With the fix the inputs of `hard.py` all converge at 1e-10, 480 of 480, in at most 348 steps, and all 54 settings of `after.py` converge ([again.py](evidence-review/again.py)).
  The bounded walk converges in 192 of 192 at 1e-10 and at 1e-3 ([bounded.py](evidence-review/bounded.py)). At 1e-3 the plan's test moved a prediction by up to 4e-3 there, the fix by at most 6e-15.
- *What it does not do.* A loose `tol` still leaves a residual, now the same at every coding: up to 1.6 standard errors at 0.005. The user chose that, and main does it too.
- *Test.* A feature carried by 2% to 5% of the rows at 0/1, 1/0 and `V + 2`, `tol` 1e-3 and 0.005, on both walks. Mutation: the raw part put back.

## B2. `target_weights=True`

Confirmed. `weighted_form` moves `|h|` into the weights and keeps the sign, so a column times `b` multiplies the information of the sign column by `b`, not by `b²`. The direction is still free of the units, and so is the `scaled_var` ratio. The length, the acceptance norm and the prototype's `G` for `sample_size` are not, so the walk stops at another point.

The challenge scales a cell indicator by ten, which nobody does. A natural case is a working model with one column, the dose in mg or in µg ([codings.py](evidence-review/codings.py) `one`, `scaled_var`, 300 rows, SE 0.14):

| | mg | µg |
| --- | --- | --- |
| main | 5.0372, 25 steps | 5.0372, 25 steps |
| plan | 5.0411, 13 steps | **5.0524**, 3 steps |
| fix | 5.0500, 9 steps | 5.0500, 9 steps |

So the plan brings a dependence of 0.08 standard errors into a fit that has none on main. Under the default test every version agrees to 2e-8 of a standard error.
Few models reach this: `target_weights=True` refuses a row that loads two columns, so a basis with an intercept and a modifier is out. That is why it is no blocker, and why a refusal is not needed.

**Plan change, tried.** For a free basis, divide each column by its weighted mean size on its own rows before `weighted_form` moves the magnitude, and take the scores of the walk, the norm and the rules in those columns. A recoding that keeps the columns disjoint can only
rescale or reorder them (or is refused), so this covers every case. On the challenge's four-cell model the fix gives 7.2352117 at multipliers 0.1, 1 and 10, where the plan gave 7.2279, 7.2194 and 7.2235. Report `epsilon` in the user's columns.
Section 2a.2 gets a line for this route. Test: one dose column at two units and the four-cell model, under both declared rules, with the scaling taken out as the mutation.

## B3. The ridge of the hazard walk

Confirmed, but the input must shrink the *whole* design, intercept included. Shrinking one column is what a user does, and the shipped rank check refuses it from 1e-5 on ([findings.py](evidence-review/findings.py) `b3`). At 1e-4, which it accepts, the planned rule moves the estimate by 7e-5 of a standard error
([hazard_rule.py](evidence-review/hazard_rule.py) `b3`). That is far below anything a reader sees, and above the criterion of 2a.4. Under the default test the largest move was 2e-6 of a standard error, at a whole design times 1e-6.

**Plan change, tried.** Under a declared rule only, take the floor and the ridge relative to each column's own SD: `D (R + 1e-12 I) D`, with `R` the correlation matrix. The estimate is then the same to 12 digits from 1e-6 to 1,000. The default route keeps its bits. Add 1e-4 to the hazard codings of section 4.

## B4. Newton's inner tests

Confirmed on main, under default settings too: the whole design times 1e-8 moves the slope by 0.001 standard errors. The default test then reads unconverged and warns, a declared rule does not. One modifier in small units cannot reach it: the rank check accepts the column at 1e-4, where nothing moves, and refuses it at 1e-6
([findings.py](evidence-review/findings.py) `b4`). A one-column model can, at 1e-9 of its unit, and it warns.

**Plan change.** Text only. State in 2 and 2a.4 the range that the claim covers: recodings that the shipped rank check accepts, with no whole design below 1e-6 of unit size. The plan keeps Newton bit for bit, and that is worth more than this case.

## M1. The hazard rule reads another curve than the reported one

Confirmed, and the challenge's example (0.985 against 1.022) understates it. The rule centres each cell's curve at the marginal level. The reported curve centres it at the fitted working model. The first has the larger variance when the risk varies with the modifier, so the rule passes too early.
[hazard_rule.py](evidence-review/hazard_rule.py) `m1`, 1,500 rows, 4 samples a law, joint ratio at the end of the planned rule:

| effect of the modifier on the logit, per SD (untreated, treated) | ratio in the plan's covariance | ratio in the covariance of the reported curves |
| --- | --- | --- |
| 0.3, 0.9 (the plan's law) | 0.87 to 0.90 | 0.91 to 0.98 |
| 0.75, 2.25 | 0.96 to 0.99 | **1.36 to 1.49** |
| 1.5, 4.5 | 0.97 to 0.99 | **1.85 to 2.60** |

So "the bound is then against the standard error of the whole curve" is false by up to a factor of 2.6. In the last row one slope is 3.448 where the right covariance gives 3.521, 0.2 standard errors apart. The interval still adds the residual, so this is no blocker. The shipped rule reads the same cell curves.

**Plan change, tried.** Under unit weights build `C`, and the per-column thresholds, from the contributions of the reported coefficient before the inverse Jacobian: `w φ (residual + plug − m(β))`, summed over the cells, stacked over the causes (`hazard.py:5254`). They are linear in the design, so the rule stays free of the coding:
the same estimate to 12 digits at a modifier times 1e-4, 10 and 1,000. The cost was 0 to 30 more steps in about 2,000. Weighted fits keep the score parts. Test: the ratio against the covariance of the reported influence curves on a law with a strong modifier. Mutation: the cell-centred curves.

## M2. The fold bound

Confirmed. `√K / min(log(n/K), 10)` is close for equal folds and too small otherwise. The two-fold example with 2 units is extreme: folds of whole clusters are split with a stratified group splitter, so unequal counts are ordinary, 2 of 100 is not. With `n_k` units in fold `k` and `b_k = min(log n_k, 10)`, Cauchy-Schwarz gives the exact bound

`√( (n−1)/n · Σ_k n_k / ((n_k − 1) b_k²) )`.

[arithmetic.py](evidence-review/arithmetic.py): folds of 20 and 280 units reach 0.384, where the plan's value is 0.282 and this one 0.385. Five folds of 60 reach 0.547 against 0.550.
**Plan change.** Use this bound in section 2 and in the test, with one unequal cluster split. No solver code changes.

## M3. Rank and the inverse

- *Two ranks for one design.* True of the example, but its Gram matrix has a reciprocal condition number of 2.5e-23, and the library refuses below 1e-10 before any fit. A fold passes X333's R2 or is refused.
- *The inverse.* `TTᵀ` is a generalised inverse and not the Moore-Penrose one. For a score in the range the fitted change and `sᵀA⁺s` agree to 1e-17.

**Plan change.** Say "a generalised inverse on the kept span", and limit the claim to designs that pass the shipped check and R2. The shared rank helper of section 3.2 already ties the two rows.

## M4. The prototype's covariance cut

Confirmed: the prototype cuts singular values at 1e-10, the plan eigenvalues, and the prototype's test outside the span is absolute. With the planned cut and an explicit residual, the 54 settings of `after.py` give the plan's estimates and all converge ([again.py](evidence-review/again.py)). So the evidence stands.
**Plan change.** Tests of the rule with fewer units than columns, a covariance with eigenvalue ratio 1e-14, and a small score. Section 4 has the first already.

## m1

Correct. Write "for unit weights" after "they agree in expectation".

## What the challenge missed

- The one-column model of B2, which is free of its units on main.
- The size of M1 under a strong modifier.

## What does not move

[unchanged.py](evidence-review/unchanged.py): with the fix, a default pooled projection and one-step arm means are equal byte for byte to the shipped fits. The other fits of section 1 were not replayed here. That stays a test of the implementation.

## Order for the implementation

The challenge is right that the cheap tests come first: a rare feature at a loose `tol`, one dose column in two units with `target_weights=True`, and the hazard rule against the reported curves.
Section 5 stands: no new study. The changed fits are not in a registered study, and the fixes do not alter that. The replay with the counter confirms it.

## Repeat challenge

**A repeat is due** under [early-challenge.md](../../guide/early-challenge.md): the repairs of B1, B2 and M1 change the stopping rule, and with it estimates. It reads only those three amendments and the ridge of B3. The other findings close with text and tests.
No hold is set, because no blocker is confirmed. No library code starts before the repeat is checked.
