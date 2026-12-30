# X359 plan review, rev 4

**Verdict: amend then implement.** The corrected form is right, and the code plan mostly holds. One major must be fixed first: the clamp does not stop extrapolation inside the index range.

Read: plan at plans commit `c3db62c95`, code at cleverly-tmle `3e2fe8ff7` (lean checkout). Scripts and outputs: [evidence-review/r4](evidence-review/r4/). The earlier reviews were opened after the theory and the code had been checked.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 1 |
| minor | 8 |

## Verified, no finding

| claim | how it was checked |
| --- | --- |
| The expansion of section 2 | Derived again. With `M = P_n φφᵀ` and (8) solved, `M(β̂ − β_0) = (P_n − P_0)(D*(Q̄¹, g_0; β_0) − C)` is exact, because `P_0 C = 0` and `P_0 D*(Q̄, g_0; β_0) = 0` for every `Q̄` |
| The curve at the corrected `β̂` | Its mean is zero up to the residual of (8). Own code: at most 7e-11 in every run. On an exact law it equals the numerical derivative of the estimator to 7e-8 ([mutate.py](evidence-review/r4/mutate.py)) |
| Weights | `E_w[1_a − g_0,a \| W] = 0` under the weighted law. `project` divides by the weight mass and `effect_modification_coefficients` multiplies each row by its weight, so the weighted mean is the right one |
| Clusters | `P_0 C = 0` holds row by row, so it holds for cluster sums |
| Outcome scale | The corrections are scaled residuals. The function unscales them before it uses them, and the plan subtracts on the outcome's scale |
| The clamp and the argument | A function read at a clipped index is still a function of `W`. Clipping between two constants keeps the class Donsker. The random range adds rows of order `1/n`. It breaks no asymptotic step; the harm is in finite samples (finding 1) |
| "With two arms `C` is the projection and can only narrow" | Derived: `(A − g)(Q_r,1/g + Q_r,0/(1 − g))` is the projection of `D*` on the scores `(A − g)h(g)`. It fails for a pair of more arms, as the plan says |
| One place makes the coefficients | The only call of `project` for the difference scale is `influence.py:7344`. The calls in `targeting.py:911`, `1050` and `1068` serve the log ratio only |
| Readers of `β` | `score_check`, `correction_check`, contrasts, repeats, summary, refutations, bootstrap, curves and `predict` read the reported estimate or refit. None projects the targeted contrast again. The omitted-variable bound reads the residual and the submodel, not `β`. The rows of X343 read the submodel and the outcomes, not `β` |
| Leverage | `C` enters as `fixed`. The projection piece reads the residual about the corrected `β̂`, a change of order `n^{-1/2}` |
| The ordinary branch with `nuisance.reduced` set | Nothing in that branch reads `reduced`. `needs_reduction` is the only switch |
| Slab steps under `stopping=`, `step_bound=`, `iterate="best"` | The walks return steps in the user's columns, also with `free_basis`, and the best iterate keeps its carried fits. The plumbing is finding 4 |
| The `guard=()` control | Its SE over the spread of the guarded points is 0.984 / 0.794 = 1.24. With `C` left out of both it is 0.98, which is red. A flipped sign in both widens the spread, which is also red |
| The size | `size4.py` gives 0.9867 at 5,600 and asks for 4,400. With the measured bias (0.10 SD) added, each arm still passes with probability above 0.998 |
| The few-cluster probe is allowed | Method benchmarking asks for a paired fit at base and head on the study's law, n and seeds, a few hundred draws and about 2 core hours. The plan has 200 to 400 draws and 1.6 hours. The X313 screen lists 14 cells at each of 20, 30 and 39 clusters, and 20 is the shipped entry |
| Recorded few-cluster numbers | 0.935 to 0.956 at 20 clusters, lowest lower limit 0.927, largest upper SE ratio 1.142: right |
| Numbers of 2a | The main table, the loss table, the trees, the five folds, the site trial, "6% at worst" and "up to 40%" agree with `results-rev4.txt` after rounding ([loss4.py](evidence-review/r4/loss4.py)). The numbers for the registered law and the 100 steps agree with the check's file |
| Old shift form | No sentence still states it as the plan. The rows of 2a.3 that used it say so |

Own runs, cubic regressions, cluster-robust SE where there are clusters ([own4.py](evidence-review/r4/own4.py), [results](evidence-review/r4/results-own4.txt)). Monte Carlo error 0.005 to 0.007.

| law | rows, draws | TMLE projection | corrected form | spread over the TMLE's |
| --- | --- | --- | --- | --- |
| lognormal weights (sigma 1.2) | 1,000, 2,000 | 0.943, 0.910 | 0.936, 0.911 | 0.92, 0.93 |
| 100 clusters of 1 to 60 rows | about 1,500, 1,500 | 0.937, 0.922 | 0.938, 0.927 | 0.92, 0.94 |
| the same clusters with the weights | about 1,500, 1,500 | 0.922, 0.901 | 0.925, 0.909 | 0.91, 0.92 |
| constant index, two arms | 1,000, 1,000 | 0.948, 0.950 | 0.946, 0.950 | 1.00, 1.00 |
| constant index, pair of three arms | 1,000, 1,000 | 0.958, 0.935 | 0.958, 0.936 | 1.00, 1.00 |
| the plan's site trial | 1,000, 2,000 | 0.944, 0.943 | 0.943, 0.944 | 1.00, 1.01 |

The plan can now drop "Not simulated: weights, clusters, a pair of three arms" and cite these. The pair with a varying index is finding 2.

## Major

### 1. A small site inside the index range is still extrapolated

*Place.* Section 2, step 2 ("so it is never extrapolated"), section 3.2, the clamp test of section 4, 2a.3.

*Failing input.* A randomized trial with sites at 0.49, 0.50, 0.51 (30% of the rows each), 0.80 (9%) and 0.65 (1%). At 300 rows the last site has about 3 rows, and some site lacks an arm in 40% of the draws. The index 0.65 lies inside the arm's range, so the clamp does nothing. The cubic is held by three points close together and one far away, and between them it takes large values.

| rows | form | coverage | spread over the TMLE's | largest error, in TMLE SD |
| --- | --- | --- | --- | --- |
| 300, own code, 2,000 draws | TMLE projection | 0.945, 0.934 | 1 | 3.9, 3.4 |
| | clamped, as planned | **0.929, 0.911** | **1.35, 1.39** | **9.5, 10.0** |
| | nearest index (the fix) | 0.941, 0.927 | 1.02, 1.02 | 3.8, 3.6 |
| the same, only draws where a site lacks an arm | TMLE projection | 0.939, 0.929 | 1 | |
| | clamped | **0.902, 0.883** | **1.73, 1.80** | |
| | nearest index | 0.932, 0.924 | 1.02, 1.02 | |
| 300, the plan's `addform.py`, 1,500 draws | TMLE projection | 0.942, 0.945 | 1 | 3.5, 3.3 |
| | clamped | **0.922, 0.923** | **1.33, 1.31** | 7.8, 9.8 |
| | nearest index | 0.937, 0.939 | 1.02, 1.02 | 3.5, 3.5 |
| 300, the same with five folds, 1,200 draws | clamped | 0.947, 0.945 | **1.66, 1.58** | 8.4, 7.5 |
| | nearest index | 0.945, 0.948 | 1.02, 1.02 | 3.5, 3.5 |

*Today's `main`* does not have the fault: guard `("Q",)` covers 0.937, 0.937 there with spread 1.00, 1.01, and `("Q", "g")` 0.937, 0.933 with 1.01, 1.00 (300 draws, [inside_library.py](evidence-review/r4/inside_library.py)). So the plan would be a step back on this trial.

*How bad.* Smaller than the end-of-range fault that the clamp repairs. At 1,000 rows a site lacks an arm in 4% of the draws, and the loss over all draws is 0.004 with spread 1.03 (own4.py). With the site at 0.3% of 1,000 rows it is at most 0.004 with spread 1.04. At 300 rows the interval is shown but already reads `experimental`, through the sparse-arm rule ([shown.py](evidence-review/r4/shown.py)). It is a major because the plan states a guarantee that is false, the interval is shown, and the fix is one line.

*Smallest fix, tried.* Read `Q_r,j,a` at the **nearest index value among the positive-weight training rows of arm `a`**, not at the clipped index. The function is then never read where it was not fitted. At the ends of the range this is the clamp. On the plan's site trial and on the weighted, clustered and constant laws the two agree within 0.002 of coverage. It does not depend on the coding of the basis (largest move under recoding 7e-12 SE). It is still a function of `W` and of the training rows, so section 2 stands. Change section 2 step 2, "why the index is clamped" and 3.2. Give the test of section 4 a second trial, with the small site inside the range: the mutation "clip in place of nearest" must fail it. The runs of 2a have continuous indices or few values without a gap, so one check run is enough.

## Minor

2. **A pair of three arms with a varying index loses more coverage than the text suggests.** Section 2, 2a.3. Multinomial assignment, continuous outcome, wrong regression: 0.913, 0.846 (TMLE) against 0.899, 0.828 at 1,000 rows, and 0.923, 0.871 against 0.912, 0.843 at 4,000 rows (own4.py, law `pair`, 2,000 and 1,500 draws). The spread is 0.75 and 0.82 of the TMLE's. The argument holds, but the SE lags more. The TMLE projection also covers too little there, and a pair already reads `experimental`. *Fix:* give these numbers in 2a.3 and keep the pair `experimental` in the limits text.

3. **The clamp adds bias, and the plan does not say so.** Law `score`, continuous, 1,000 rows: -0.179, 0.183 SD with the clamp, -0.072, 0.073 without it, -0.062, 0.061 for the TMLE projection. Law `two`, 4,000 rows, 10,000 draws: -0.101, 0.090 against -0.057, 0.040. It falls with n and coverage does not suffer. The nearest index has the same bias. *Fix:* one sentence with these numbers in 2a.1.

4. **The ordinary branch cannot move the slabs.** Section 3.1 sends the fit through the ordinary branch and moves "each slab by the same step as today". `_solve` and `_solve_rows` (`tmle.py:11031`, `11349`) take no `carry` and pass none. A rebuild from `epsilon` is not exact, because the solve clips after each Newton step (`targeting.py`, the comment above `slabs_of`). *Fix:* name the edit: both methods gain `carry=()`, filled by `_Companion.slabs_of(...).outcome_carry(...)` and read back from `Fluctuation.carried`. The hand-written foldwise test needs one draw where a prediction touches the outcome floor.

5. **Three listed mutations do not fail the test they are listed under.** Section 4, "`P_0 C = 0` for a wrong `Q_r`". Every `Q_r` gives a valid estimator, so a change of the one array that the point and the curve share is invisible to "the point is the truth and the curve is the derivative". On an exact law ([mutate.py](evidence-review/r4/mutate.py)): `C` left out of both, one arm's sign flipped, and `C` times three all give a gap below 1e-7, like the right build. Only a one-sided mutation shows (gap 4 and more). The reference test does catch the shared ones. *Fix:* put these three under the reference test, or compare the curve on the exact law with its closed form.

6. **The stability claim fails with a constant index.** Section 4 asks that a change of 1e-12 in the declared logit moves the estimate by less than 1e-8 SE. With probability 1/2 in every row the move is up to 0.1 SE, median 0.02, for linear and cubic regressions, because the regression then fits the rounding noise ([stab.py](evidence-review/r4/stab.py), 40 draws). The other four laws tried move by at most 5e-12. Both answers are valid, so this is a wrong claim and a test that fails on law `trial`, not a wrong interval. *Fix:* either treat an index whose range in the arm is below 1e-9 as constant, or exempt the constant index in the test and the text.

7. **Readers of "a reduction record exists" are missing from section 3.** `inference/replicate.py:560` skips the check of the curve's mean for every fit with a record, and `validation/score.py:1126` returns no bound on the remaining score under a declared stopping rule. The reason given there, that the curve carries terms the outcome columns do not, is false for the declared form: only (8) is left in its mean. So a replicate fit loses a warning that `guard=()` gives. *Fix:* both ask whether `point_correction` is set, as `group_clipping` will.

8. **Section 5 and 2a.3 disagree about the few-cluster probe, and its base is out of date.** 2a.3 says that the study runs this estimator at 8 clusters "so section 5 probes it", but section 5 probes 20, 30 and 39 only. That is right, since 20 is the shipped entry; the sentence is not. The recorded numbers predate X313: in its `reading.csv` the scaled upper SE ratio of these cells reaches 1.171, against the bar of 1.20, not 1.142. *Fix:* correct the sentence, and add the paired change to X313's reading, not to the first record.

9. **Names and counts.**
   - Section 3.3: `effect_modification_means` does not exist. The function is `effect_modification_coefficients` (`influence.py:7253`).
   - Section 6: the third limits text in `_projection.py` ("another guard" reads experimental) is shared with `T49.drtmle` and becomes false for `("Q",)` with declared probabilities.
   - 2a.1: laws `two` and `strong` are the same law with a continuous outcome (`measure.py`, `draw`), with the same draws. So there are 27 different coefficients and not 30, 12 and not 15 for the trees, and two laws and not three with five folds. The mean losses become 0.014, 0.004, 0.002 and 0.001 for the cubic. No reading changes.

## Remediation

All nine findings are taken in [plan.md](plan.md), still rev 4: 1 and 3 in section 2, 2a.1, 3.2 and the test of section 4, with every number of 2a run again under the nearest index; 2 in 2a.3; 4 in 3.1; 5 and 6 in section 4; 7 in 3.10; 8 in section 5; 9 in 3.3, section 6 and 2a.1.
