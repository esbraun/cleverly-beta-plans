# X319 plan: price the leverage of a projection coefficient, and read a t sized by what decides it

Rev 8, 2026-12-24. Rev 8 follows the sizing pilot ([reading](sizing/reading.md)): the silent-cell rule at the end of section 2's share rule, the sizes, the dense widths and the cost.

Code is cited at cleverly-tmle `f82cf47f`, the head of X318's branches, on which this row builds. `I` is
`src/cleverly/inference/influence.py`, `C` is `src/cleverly/inference/cluster.py`, `M` is `src/cleverly/longitudinal/msm.py`, `B` is
`src/cleverly/longitudinal/blip.py`, `S` is `src/cleverly/longitudinal/structural.py`, `T` is `src/cleverly/estimators/tmle.py`, `H` is `src/cleverly/longitudinal/hazard.py`, `E` is
`src/cleverly/estimators/base.py`.
Evidence: [scope.md](scope.md) and [pilot/results.md](pilot/results.md).

## 0. Sources read

| source | what it gives |
| --- | --- |
| X318 (closed): cleverly-tmle `docs/technical-reference/structural-dynamic-effects.md`, "Clusters", and `C:1997` | the closed form of the design df from unit shares, and the rule that reads it |
| `docs/technical-reference/structural-dynamic-effects.md`, "The leverage correction" (X231), and `src/cleverly/longitudinal/_structural_leverage.py` | the corrected curve `(I - M_i)^(-1/2) IC_i`, its derivation, and where it is only approximate |
| `docs/technical-reference/inference.md`, "Arm leverage correction" (X151-F5) | the arm factor, the count floors 20, 24 and 160, and their selection |
| `861e276f:rows/X151/sources-1.md`, line 13 (Imbens and Kolesár 2012, NBER 18478, read first-hand 2026-12-07) | a Bell-McCaffrey df matches two moments of a bias-corrected clustered variance under a working covariance |
| [X313 plan](../X313/plan.md), sections 1 and 3 | its scope excludes projections and MSM coefficients. The files both rows edit |

Not read first-hand here: Bell and McCaffrey (2002), Pustejovsky and Tipton (2018). Section 2 derives everything it uses. The new
text names the method and cites neither for more than the name.

## 1. Scope

**Cause.** A coefficient of a projection rests on the rows where its feature varies. Two defects follow when they are few.

1. *The curve ignores leverage.* The fluctuation solves one score equation a term and the projection solves another, so each pulls the fit to the
   rows that decide it and shrinks their residuals. X151 corrects arm estimands and X231 corrects the SNMM. Projections get no correction: `_composition_labelled` (`T:5322`) says so.
2. *The reference counts the fit and not the coefficient.* A clustered fit of 40 or more clusters reads the normal. An unclustered binary fit reads the normal at any count. An
   unclustered continuous fit reads the moment df of its curve with a floor of 5, which is noisy on a few terms.

The scope asked for a second law and for the two estimators that were not probed. Both defects are confirmed on all of them (known randomization, five folds,
12 thin rows of 2,000, 3,000 to 4,000 fits a reading unless the table says otherwise):

| estimator, coefficient | units | today: coverage, SE over SD | this rule |
| --- | --- | --- | --- |
| difference projection, V | rows | 0.948, 0.952 | 0.953, 0.994 |
| the same, binary outcome | rows | 0.830, 0.984 | 0.948, 1.024 |
| the same | 200 clusters | 0.908, 0.948 | 0.949, 0.990 |
| the same, binary outcome | 200 clusters | 0.822, 0.958 | 0.942, 0.997 |
| second law: confounded, a wrong propensity, a second modifier | 200 clusters | 0.926, 1.026 | 0.962, 1.071 |
| lognormal weights, log SD 0.75 | 200 clusters | 0.860, 0.872 | 0.976, 0.991 |
| MSM, V and A V | rows | 0.920, 0.892 and 0.930, 0.870 | 0.941, 0.962 and 0.943, 0.953 |
| MSM in sample, V and A V | 200 clusters | 0.879, 0.900 and 0.875, 0.890 | 0.954, 0.990 and 0.954, 1.000 |
| `BlipProjection`, R | 200 clusters | 0.891, 0.888 | 0.940, 0.982 |
| `LTMLE(msm=)`, V and duration V | 200 clusters | 0.835, 0.838 and 0.804, 0.793 | 0.912, 0.956 and 0.919, 0.933 (limit 2) |
| difference projection, 40 thin rows in five clusters | 200 clusters | 0.849, 0.889 | 0.951, 0.992 |

Coverage is of the mean estimate, so bias does not enter it. A dense coefficient of the same fits moves by at most 0.1% in width.

**Ships.** For every coefficient of the estimators in the table below:

1. the corrected curve of section 2, exactly unbiased under its working law, with unequal weights and clusters included;
2. X318's design df, for clustered *and* unclustered fits, for the coefficient and for every linear combination of coefficients the library reports;
3. the status `few_deciding_units_plugin`, which withholds an estimate that fewer than three rows or clusters decide. It is X318's `few_deciding_clusters_plugin`, renamed, because a unit is now a row or a cluster;
4. the existing `sparse_arm_plugin` label, read on the coefficient's own row count as well as on the arm's;
5. the support kind `wald_t` for every projection estimate that reads this t, which one row gains and no other (section 5);
6. a registered study, `projection-thin-cells`, with today's interval as its failing control.

| estimator | where its curve is built | pieces corrected |
| --- | --- | --- |
| conditional-contrast projections, difference and log ratio, of `TMLE` and `DRTMLE` | `I:5785` | fluctuation residual, projection residual. The reduced corrections of a `DRTMLE` stay as they are |
| controlled direct effects, missing outcomes or treatments, strata, pooled or per-arm outcome models, weights | the same function | the same |
| marginal structural models over arms, all links | `I:5612` | both |
| marginal structural models over a continuous dose | `I:5612` with `initial=` | the projection residual only: the curve reads the *initial* residual, which the fluctuation does not shrink |
| `LTMLE(msm=)`, iterated mean | `M:1075` | one residual piece a node, and the projection residual |
| `LTMLE(msm=)`, hazard | `H:4864` | one residual piece for the whole walk over all nodes and causes, and one projection residual over all causes |
| `SDR(msm=)` and `IPSI(msm=)` | `M:1164` | one piece, the bracket without its tuner term: nothing is fluctuated |
| `BlipProjection` | `B:630` | one residual piece a later node, and the projection residual. After a pre-node stage see section 2 |
| the calibration coefficients of a score assessment | `src/cleverly/effect_curves.py:2139` and `:2165` | both, with the design of all the solved columns |

**Unchanged.** Point estimates, fluctuations, every arm, regime and policy estimate, the SNMM, all refusals, the few-cluster floors, the joint test of a replicate-weight fit, and jackknife, refit
bootstrap and replicate variances (they price leverage themselves, as X151 decided; the linearized replicate variance keeps the first-order curve).

**Out of scope.** The EP learner reports no interval (`src/cleverly/methods.py:2102`). A-TMLE's working model is selected from the data and its interval has its
own theory. The nuisance fits' own use of the thin rows is not priced (limit 1 below).

**Rejected.**

| alternative | reason |
| --- | --- |
| X231's root `(I - L)^(-1/2)` | equals this rule at equal weights and is short at unequal ones: SE over SD 0.969 against 1.007 on 12 thin rows with lognormal weights (log SD 0.75), and 0.955 against 0.991 clustered |
| a scalar factor a coefficient, as the arms have | each contrast, curve point and joint test would need its own, and the joint covariance would not match the reported variances. A corrected curve serves them all |
| the symmetric Bell-McCaffrey root, `V^(1/2) (V^(1/2) W V^(1/2))^(-1/2) V^(1/2)` | also exact, but it depends on how the modifiers are coded. A projection's fitted curve must not |
| the moment df of the curve, with or without its floor of 5 | X318's reason: it reads the fourth moment of a few terms. It stays as an upper bound where a fit reads it today |
| correct the df only | SE over SD stays 0.87 to 0.95, and coverage 0.92 to 0.94 |
| read a t at every count | removes every simultaneous band. X318 decided the switch at 40 |
| leave thin coefficients as they are and only label them | the label would then sit on intervals that cover 0.82. A label is for what is not validated and not for a known defect with a derived fix |

**Limits the docs state.**

1. *Nuisances.* The correction holds the nuisance fits fixed. Fitted in sample, the outcome model also absorbs the thin rows: SE over SD 0.93 to 0.95 at 12 rows and 0.97 at 24, after the
   correction. That is why every in-sample estimate that reads a deciding t is labelled. Out of fold with an estimated propensity, the thin rows' propensities are noisy and the interval is wide: SE over SD 1.31 at 12 rows and 1.12 at 24, where today reads 1.20 and 1.08.
2. *An arm or a regimen with 0 or 1 follower among the thin rows.* The fluctuation then extrapolates into that cell. On 12 thin rows and three regimens
   that is 44% of fits, and coverage there is 0.81 to 0.86, against 0.95 and above with two or more followers ([pilot/results.md](pilot/results.md)). Such fits have a row count near 6 and carry the label.
3. *Correlation within clusters* leaves the working law, as in X318.
4. *Log ratios run wide.* On few rows the interval of a log-ratio coefficient covers more than 0.95, today and after the correction: 0.978 and 0.992 at 32 scattered rows, 0.970 and 0.972 at 60. The diagnosis: the standard error of a log ratio grows with
   its own error (their correlation is 0.60 at 32 rows and 0.45 at 60, against -0.31 on the difference scale), so an interval that is far off is also long. An interval of the oracle width covers 0.944 and 0.951, so the point estimate is sound. The t of this row adds to that excess. It is conservative, and a thin log ratio reads `experimental`.
5. *A rare interval narrows.* Unequal designs across pieces can make the corrected variance of one estimate smaller than the first-order one. In the pilot the standard error fell by more than 0.5% in 0.1% of `LTMLE(msm=)` fits, 0.05% of blip fits and no difference projection.
6. *A fluctuation moves the contrast.* Where the propensity depends on more than the modifiers, the projection residual moves with `eps` by a term of the order of the correction itself, one over the thin count. It widens the interval: at 12 thin rows the SE ratio is 1.000, 1.005 and
   1.123 for a propensity slope in W of 0.5, 1 and 1.5, and at 40 rows 1.000, 1.002 and 1.024 (`mix.py` in [plan-review-1.md](plan-review-1.md)).
7. *`DRTMLE` is corrected in part.* Its outcome correction is a multiple of the residual that the fluctuation solves (`I:5150-5170`), so its fluctuation holds more columns than `H` and its pieces are correlated. The correction prices the main fluctuation and the projection
   only. Of its rows only `T49.drtmle.known` shows an interval, and a thin estimate there reads `experimental`.

## 2. Theory

The estimand, identification, point estimate, influence curve and remainder do not change. No nuisance is fitted on an estimated
index, so this row adds no linear remainder. `DRTMLE` keeps its status and its limits. The first-order limit theory is untouched, because every share below is `O(1/n)` under
average positivity.

**Pieces.** With the nuisances held fixed, the curve of the coefficient vector is a sum over pieces k,

    IC_i = J^-1 sum_k K_k s_ki,      s_ki = U_ki' r_ki,

where `J` is the projection's Jacobian, `r_ki` is a vector of R residuals of row i, `U_ki` (R x q) is the score design with every weight inside, and
`K_k` (p x q) maps the q solved scores to the p coefficients. Each piece solves its own q equations, `sum_i s_ki = 0`, by moving the residual along a design `D_ki`:

    r^_ki = r_ki - D_ki B_k^-1 sum_j s_kj,      B_k = sum_i U_ki' D_ki.

| piece | R | `U` | `D` | `K` |
| --- | --- | --- | --- | --- |
| point fluctuation | 1 | `w H` | `v H`, or `v` times the weighted form's covariate | `I` |
| node s of an iterated-mean `LTMLE(msm=)` | the cells live at s | `w h_c clever_cs phi_c` | `v phi_c` | `I` |
| the walk of a hazard `LTMLE(msm=)` | nodes by causes at risk, q = causes by terms | `w X`, with `X` the covariate that multiplies each residual in the solved scores (`H:3910`) | `Cov(dN) X`, with the binomial or multinomial covariance of the event at each node | `I`, all causes together |
| node s of a `BlipProjection` | the levels | the same, on the stacked two-block design (`B:477`) | the same | the row that takes `phi (D^a - D^r)` out of the reference and level blocks |
| projection, difference scale | 1 | `w phi` | `phi` | `I` |
| projection, log ratio | 1 | `w phi` | `phi (Q_t + Q_r) e (1 - e)` | `-I`, as the shipped sign |
| projection of a working model | the arms or cells, by causes on a hazard fit | `w h_c phi_c` | `phi_c dm/deta` | `I` |

*The hazard walk.* `target_hazard_msm` solves one set of scores, summed over nodes, and its steps move the logits along the same covariate. The nodes do not solve theirs: on one draw the score of a node is up to 0.6 of its root sum of squares while the total is zero. One piece a node is
therefore wrong there. The prototype's one-piece form gives back the shipped curve on one and on two causes to rounding.

*A tuned cap.* The tuner term of a population-target cap (`tuner_terms`, `M:1075` and `M:1164`) solves no equation and has no pull. It enters the corrected curve as it stands, outside every piece and outside the bracket of an SDR fit, and its squared unit totals join `gamma_g`.

`v` is the derivative of the fluctuated mean in its linear predictor, `Q*(1 - Q*)` for the logistic path and 1 for the linear one. Its scale cancels.

*Nodes do not mix, to first order.* Node s regresses on the targeted value of node s + 1, which moves by `v phi_c' eps_(s+1)`. That lies in the span of node s's
own design where `v` is constant, so its fluctuation absorbs it, and the projection absorbs node 1's in the same way. A point fluctuation moves the contrast by `phi/(g_1 g_0)` times
`eps`, which the projection absorbs where the propensity depends on the modifiers alone. Elsewhere it is left out, and limit 6 states its size.

**The correction.** Let a unit g be a row or a cluster. Give the residual vectors of piece k the working covariance `Sigma_ki`, independent over rows. Then
`V_g = sum_(i in g) U_i' Sigma U_i` is the variance of the unit's true score, `V = sum V_g`, `L_g = (sum_(i in g) U_i' D_i) B^-1` is its pull, and the
fitted unit score `s^_g = s_g - L_g sum_h s_h` has the variance

    W_g = V_g - L_g V_g - V_g L_g' + L_g V L_g'.

The corrected score is

    s*_g = A_g s^_g,      A_g = (V_g W_g^-1)^(1/2),   the principal root.

*Exact.* Put `R = V_g W_g^-1`. `R W_g = V_g` is symmetric, so `f(R) W_g = W_g f(R)'` for any root `f`, and `A W A' = R^(1/2) R^(1/2) W = V_g`. So
`E[s*_g s*_g'] = V_g` for every unit, and the sum of squares is unbiased for the variance of every linear combination at once.

*Free of coding.* Under `phi -> P phi`, `V_g` and `W_g` go to `P . P'` and `R` to `P R P^-1`, so `A` goes to `P A P^-1` and the corrected curve moves with the coefficients. Centring a modifier or changing the reference
level of a factor changes no interval of any fitted value.

*The older rules are cases.* Where `V_g = L_g V` (equal weights, constant `v`, one variance), `W_g = (I - L_g) V_g` and `A_g = (I - L_g)^(-1/2)`, X231's rule. With one row
a unit and R = 1, `A` is the scalar `(1 - 2 d'u + d' C d)^(-1/2)` with `u = U_i`, `d = B^-1 D_i` and `C = sum U_j U_j'`, for one residual variance. With q = 1 as well, the reciprocal of its square, averaged over the rows by their variance shares, is `1 - 2A + B`, whose reciprocal is the unbiased level of the arm rule at `b = -1`.

[exact.py](pilot/exact.py) checks these with explicit residual-maker matrices on six designs, with weights, non-constant `v`, unequal rows, clusters and two arms: the expected corrected variance equals the truth to 2e-15
in relative terms, recoding moves nothing beyond 4e-13, and the X231 root agrees to 1e-13 on the two equal-weight designs and nowhere else. The uncorrected variance has 0.15 to 0.83 of its expectation there.

*How it is computed.* In the basis of the Cholesky factor of `B`, symmetrized, `A_g = Om^(1/2) (Om^(-1/2) V_g Om^(-1/2))^(1/2) Om^(-1/2)` with `Om = W_g`, by symmetric eigendecompositions of q x q matrices in blocks of units
(`_structural_leverage.BLOCK_BYTES`). One row with R = 1 takes the scalar form. Every row of a cluster takes its cluster's matrix, so the rows of a unit sum to `s*_g`.

*The working covariance.* `Sigma_ki = diag(c_i) S_k diag(c_i)`. `c_i` is the model standard deviation `(m_i (1 - m_i))^(1/2)` for the residual of a binary outcome (a point fluctuation, the last node) and 1 for every other residual. `S_k` is the weighted second moment of the fitted residuals over `c_i`, over the rows
where the piece's score is not zero, pairwise over R and projected on the positive semidefinite cone. For a binary outcome it is scaled to a unit diagonal, so it is 1 at R = 1: the model variance needs no scale, and one event at a fitted value near 0 would otherwise raise it for every row. A hazard walk takes the binomial or multinomial covariance itself, so `D = Sigma X`, `V_g = L_g V` without weights, and the root is `(I - L_g)^(-1/2)`. The same holds for an unweighted binary point fluctuation. No unit's own residual enters `A`.
`Sigma` sets the correction and the df only, and the variance stays the robust one.

*Pieces are corrected one by one.* The fluctuation residual has mean zero given treatment and history, so the pieces of one coefficient vector are uncorrelated at the truth and their variances add.
The projection residuals of two causes are both functions of the covariates and do correlate (-0.70 on one draw), so a hazard fit has one projection piece for all causes, with R = causes by cells. The blips of two nodes share the outcome residual of the later node: a contrast across nodes takes the smallest `d_e` of its inputs, and the docs say so.
The corrected curve is the sum, and it keeps the empirical cross products.

*Clusters.* The clustered variance divides cluster g by `1 - s_g`, one minus its centring share. The corrected curve already holds the cluster's whole leverage, so it takes X231's factor
`(1 - s_g) (J/(J - 1))^(1/2)` (`S:796`).

*Folds.* A fold-targeted or fold-evaluated fit solves its equations within folds, so `B`, `V` and the sums run within the unit's fold.

*Strata.* A stratified fit solves each stratum alone. Its pieces hold the stratum's rows, and the embedding (`src/cleverly/estimators/_strata.py:63`) scales the corrected curve as it scales the first-order one.

*The pre-node stage of a blip.* After censoring before node t the curve reads the stage's regression curves for `b` and `M` (`B:704-735`). The later-node pieces keep the form above with `kappa` in `U`. The pre-node
bracket is one piece with the projection's form, `U = w W kappa phi` and `D = phi` on the rows at risk at t. A row that left before t has `U = 0` and no pull, so its term stays as it is. This is an approximation, because the regressions
of the stage are fitted and not priced. The study gates it.

**A direction no unit can estimate.** `W_g` is singular where one unit alone sets a direction, such as a factor level with one row. The unit's fitted score is 0 there whatever the outcome, so its variance cannot be read. The same
holds where `B` itself loses rank, as when no thin row has the reference arm. Let `m_e` be the share of the working variance of estimate e that lies in such directions, read in the whitened basis
above: an eigenvalue of `W_g` counts as zero below 1e-10 of the largest eigenvalue of the unit's own `V_g`, and for the scalar row form `1 - 2d'u + d'Cd` below 1e-10. Measured against `W_g` itself the rounding error of a lone level passes: it kept the direction in 71 of 200 designs, and in none against `V_g`.

- `m_e > 0.01`: withheld under `few_deciding_units_plugin`. The bound costs at most 0.5% of the standard error where the estimate is shown.
- Otherwise the direction is dropped and the estimate is shown. So one lone level does not withhold the coefficients that do not read it. X231 refuses the whole fit in this case. A projection keeps its fit, because
  a declared basis often holds a rare level and the other coefficients are sound.

*Silent cells (rev 8).* A cell of a longitudinal working model, one regimen and horizon at one modifier pattern, is silent when every outcome observed in it is equal, such as a cell with no event of the cause. Where the model can follow it freely, its fitted mean runs to that value and its residuals to 0, so the curve holds no variance of it. That is so in two cases: no other cell reads some direction that the cell reads (its leverage among the cells is 1), or the outcome has two values and the cell belongs to a separated set (Albert and Anderson 1984): some `d` has `s_c Phi_c d >= 0` on the silent cells, with `s_c` the side of the value, `Phi_c d = 0` on the others, and is not 0 on the cell. Then the coefficients have no finite solution under a logit link. A linear program finds the largest such set. Silent cells that no direction separates pull against each other and count as any other cell ([review 5](impl-review-5.md), M1). With `Phi` the designs of all cells and `N` a basis of what the cells outside the set do not read, the share of `a (Phi'Phi)^-1 a'` in those directions is `a N (N' Phi'Phi N)^-1 N' a'`. It enters `m_e` as one more entry, so the 1% rule withholds the coefficients and contrasts that read it. On a saturated model this is the share of the silent cells in `Phi^-1`, the rule by which the point fits withhold `constant_arm_cell_plugin`. There is no limit on the number of patterns. It covers `LTMLE(msm=)`, `SDR(msm=)`, `IPSI(msm=)`, the hazard walk (each cause on its own) and `BlipProjection`.

**The df.** For estimate e with `a_e` its row of `J^-1` (or the gradient of a combination), the working variance of unit g is
`gamma_g = sum_k a_e' K_k V_kg K_k' a_e`. `d_e = deciding_clusters_df(gamma)` and `K_e = d_e + 1`, both from X318.

| case | reference, with `D` what the estimate reads today |
| --- | --- |
| `K_e < 3` | withheld |
| `K_e` rounds below 40 | Student t at `min(D, d_e)`, on the scale the estimate reads today. Support kind `wald_t` |
| otherwise | `D` |

- For an unclustered continuous outcome `D` is the moment df floored at 5 and the skew-widened scale stays. `d_e` can take the reference below 5: the floor guards a noisy moment, and `d_e` is not one.
- For an unclustered binary outcome `D` is the normal.
- `d_e` against the matrix value on the six designs of `exact.py`: 6.88 against 6.47, 1.37 against 1.32, 4.08 against 3.81, 3.67 against 3.48, 1.60 against 1.50, 1.21 against 1.20. The closed form is up to 7% high where several directions
  decide, which is 0.5% to 2% of width. The docs state it.

**The joint test.** Every joint test of q of 2 or more projection coefficients, dense or thin, reads the statistic `T^2 = b' S^-1 b` against its own law under the working model. The switch at 40 is a rule for one coefficient and does not carry over: the chi-square errs by more as q grows, because the smallest directions of the estimated
matrix are the ones that inflate `T^2`. On ordinary fits of 60 clusters of 20 it rejects a true null in 8.4% of fits at 5 terms and 12.3% at 8 (review 3), and the reference below in 5.3% and 6.0%.

Let `Gamma_g` be the q x q block of the working variance of unit g and `G_g = Gamma^(-1/2) Gamma_g Gamma^(-1/2)`, so `sum G_g = I`. Draw unit totals `u_g ~ N(0, G_g)`, put `t = sum u_g`,
form the fitted and corrected totals `(I - G_g)^(-1/2) (u_g - G_g t)` and `S`, the sum of their squares. In that law `S` does not depend on `t`, so with `w` uniform on the unit sphere the p-value is

    P = E[ P(chi2_q > T^2 / (w' S^-1 w)) ],

the mean of a chi-square tail over the draws of `S` and `w`. Under a declared stopping rule the reference reads `max(0, T - m)^2` in place of `T^2`, with the shipped `residual_margin` m. At q = 1 the test returns the coefficient's own p-value.

- *Small units.* Units with `tr(G_g)` below 0.004 enter `S` by their expectation, which leaves at most 250 q units to draw. Where no unit is above the bound, `S` is `I` and the reference *is* the chi-square, with no draw. So on large dense fits on rows the p-value is `chi2.sf` of the statistic, and only the corrected covariance moves it.
- *Draws.* A fixed internal seed, so a result repeats to the bit: 20,000 matrices when at most 250 units are drawn and 5,000 otherwise, with eight directions `w` for each. The draws run in blocks sized by bytes, which `_memory.py` counts (draws by units by terms).
  A test takes 0.1 to 1.8 CPU-seconds at up to 8 terms, and 9 to 17 at 15 to 20 terms on 2,000 to 5,000 rows. A repeated fit multiplies that by its splits, and the extra draws of the next rule by up to 16, about 4.5 minutes at 20 terms on 5,000 rows. The docs state all three.
- *Resolution.* The blocks also give the standard error of the p-value: 0.4% to 4% of it near 0.05, but 11% to 17% at 0.001 and about 100% at 0.00001 where one term rests on four rows. The p-value is *resolved* when that error is at most 20% of it. That check alone reads the averages divided by their largest, `r = p_m / max(p_m)`, since the squares of tiny tails underflow to a false zero error, and a largest average of zero is unresolved.
  Otherwise the test reports an upper bound that holds at any law with probability at least 0.99 over the draws, the empirical Bernstein bound at delta = 0.01/5, because the rule takes up to five looks:

      p + sqrt(2 v log(2/delta) / N) + 7 log(2/delta) / (3 (N - 1)),

  with N the matrices drawn and v the sample variance of their averages over the eight directions, each in [0, 1]. The draws double, at most four times, until the p-value is resolved or this bound is below 0.001. An unresolved value prints "p <" and sets `p_value_is_bound`. So any test that draws units, thin or on dense clusters, reads a very small p-value as about "p < 0.0008" and not its size. Only a fit with no unit above the 0.004 bound prints it in full. The docs say so.
  Under 40 effective clusters the reported value is the larger of the Hotelling p-value and the bound, and `p_value_is_bound` is set only when the bound is the larger.
  Two standard errors above the mean is no bound: the mean rests on rare draws, and a run that misses them has a small error too (review 5).
- The square root of the small units' sum is semidefinite, since every tested term may be thin.
- *Under 40 effective clusters.* Today's rules for the fit stay: the refusal for more terms than df, and the Hotelling p-value, of which the reported p-value is at least the value. Both read the *design* df: today's `reference_df`, set by the counts of the fit and before any `d_e` (the smallest over the tested coefficients and the splits). No `d_e` enters a joint test. The thin units act through `Gamma_g`, and a tested coefficient with `K_e` below 3 refuses it.
  Read at the stamped `d_e` instead, the test would reject 0% to 1.7% on 24 to 30 clusters with one thin term, and refuse six terms at 38 clusters.
- *At 40 or more* there is no such refusal: 200 clusters, six terms and one `d_e` of 4 give a p-value. The p-value is never below the chi-square's for the same statistic. A replicate-weight fit keeps its own reference.
- *Repeats.* The statistic reads the median coefficients and the matrix-rule covariance as today, and the largest of the p-values over the draws' `G`.
- *Weights.* `(I - G_g)^(-1/2)` is the equal-weight form of the correction. With unequal weights the reference is not the exact law, and it is conservative: at 0.05 it rejects 3.8% with lognormal row weights of log SD 0.5 and 1.5% at log SD 1 with thin terms, and 4.1% and 2.2% with cluster-level weights of the same spreads on dense designs of 60 clusters, where the chi-square rejects 19% and 21%. The docs state both.
- *Checked* on exact finite designs with the exact corrected curve ([joint.py](pilot/joint.py), 10,000 to 20,000 samples each): with one to four thin terms among 2 to 8, on 4, 5 or 9 units, it rejects 4.7% to 5.3% at 0.05 and 0.9% to 1.1% at 0.01, where the chi-square rejects 8.1% to 27.3%. With 60 and 100 clusters and 3, 5 or 8 dense terms it rejects 4.8% to 5.1%, and the chi-square 6.5% to 14.8%. With 24, 30 and 38 clusters and 2 to 6 terms, dense or with one term on five clusters, it rejects 4.9% to 5.4% with the Hotelling bound in force.
- *Rejected.* One Hotelling reference at a matched Wishart df averages one thin term away beside many dense ones: 0.064 at five terms and up to 0.10 with several thin ones (review 2). One at the smallest `d_e` rejects 0.8% in the pilot.

**The label.** The *row count* of an estimate is `K_e` read with rows as units, on clustered fits too. The estimate takes `sparse_arm_plugin` when its row count is below 24 (`ATT_ARM_FLOOR`) with cross-fitting, or rounds below 40 in sample. Its corrected interval is shown and reads `experimental`.

- *Cross-fitted, 24.* The fluctuation is one contrast column a term, so its count pools the arms, as the ATT's does, and the ATT's floor is the match. A saturated projection is a set of stratum contrasts, and `ate[S=s]` on the same rows already takes this label.
- *In sample, 40.* This is the switch at which the estimate stops reading a deciding t, so in sample every coefficient that few rows decide is labelled. X151's in-sample floor of 160 is an arm total and does not carry over: the count here is a Kish count of the working variance, and at 160 it would take the label to dense coefficients of the
  registered in-sample studies (47 of 60 in the point MSM study and all 40 of `G19`, at n = 1,000 over 20 draws). At 40 it reaches none of them, and 1 of 40 of `G19` at n = 500. The `in_sample` cells read the counts between 24 and 200.
- The arm-total counts of `_composition_labelled` and of the longitudinal fits stay as they are beside it, with their own floors.

## 3. Code

| where | change |
| --- | --- |
| new `src/cleverly/inference/_projection_leverage.py` | `ScorePiece(score, pull, residual, covariance, map, rows=None, fold=None)`, holding designs as references where the fit already stores them. `correct(pieces, jacobian, cluster, centring, fixed=None)` returns the corrected curve and the unestimable directions. `DecidingDesign(pieces, jacobian, cluster, names)` has `deciding_df(coefficients)`, `row_count(coefficients)` and `unestimable_share(coefficients)`. Joins an area of `tests/docs_map.py` |
| `I:4751` `ArmMean`, `I:5612`, `I:5785` | the two coefficient functions keep the first-order curve and return their pieces beside it. `src/cleverly/targets/base.py:645` and `:657` apply `correct` with the context's cluster and centring, so refits, retargets and truncation sweeps take it. The mean the correction adds to a curve joins `score_offset`, so `score_check` still reads the solved equation |
| `M:1075` `_influence`, `M:1164`, `H:4864`, `B:630` `_read_node` | build the pieces from `SequentialStep`, the walk's final state and inputs (`X` is `MSMTargets.combine` of the score terms of a unit residual at each node and cause, in closed form from `_score_block` and `_path_score_block`) and `_node_design`. The tuner term is passed as an uncorrected curve. `MSMRegimenFit` and `_NodePieces` carry a `DecidingDesign`. The joint piece of the causes is shared by their fits |
| `src/cleverly/effect_curves.py:2048`, `:2202`, `:2237`, the score assessment | the same pieces for the two calibration coefficients. A new code in `SCORE_REASONS`, "a deciding t", is set for each coefficient whose `K_e` rounds below 40: `score_assessment_support` returns `experimental` for it, and `ScoreAssessment.status` follows. The row-count label and the withholding below three apply, unclustered fits included |
| `src/cleverly/msm.py:2522` `working_model_means`, and `_repeated_working_model_means` | each level's `phi(a)' beta` is a combination: its own df, withholding and label at that level, on one split as on several. `WorkingModelMeans` holds a df and a status for each level in place of the smallest df and the first coefficient's status. One withheld level leaves the others their intervals |
| `I:688` `ClusterReference` | already takes `deciding_df`. The call sites `T:9536`, `src/cleverly/longitudinal/estimator.py:5685`, `B:1602` and `effect_curves.py:2240` pass it for projection names |
| `I:1895` `ParameterEstimate` | new field `design_df` (the joint test's row below), and new field `deciding_df: float or None`, set on an unclustered projection estimate when it rounds below 39. `effective_df` (`I:2300`) returns the smaller of its value today and this one, with no floor on it. `interval_scale` does not read it for a continuous outcome and gives the plain t for a binary one. `has_t_reference` (`I:1189`) counts it |
| `I:4536` `median_estimates` | the smallest `deciding_df` and the smallest `design_df` of the splits, as for `reference_df`. The function lists its fields, so one left out is lost |
| `src/cleverly/_inference_status.py` | rename the status, its constant and its record, with text for rows and clusters, for projections and the SNMM. The new condition of an unestimable direction is in its reason. `T_REFERENCE_NOTE`, `NO_T_REFERENCE_BANDS` and the glossary say "rows or clusters" |
| `T:5322` `_composition_labelled` | for projection names, the smaller of the arm count and the row count, each with its floor and its own reason text |
| `src/cleverly/longitudinal/estimator.py:6770`, `B:1570` | the label and the withheld status, before `restamp_cluster_reference` |
| `src/cleverly/estimators/base.py:1200`, `B:2384`, `src/cleverly/longitudinal/estimator.py:2782` | pass `reference_of`, X318's callback. Unclustered fits use it too, and set `deciding_df`. A contrast that mixes a projection coefficient with another estimate keeps the smallest df of its inputs. A repeated fit passes `indexed=` to `median_derived`, X318's keyword |
| `E:1060` `_withheld_projection_status` | a status of `few_deciding_units_plugin` no longer withholds the matrix, the curve or the test for every other coefficient. All other withheld statuses do, as today |
| `E:2177` `ProjectionDraw`, `E:2189` `ProjectionCurve` | both carry the `DecidingDesign` of their fit. `E:2206` keeps `minimum_reference_df` for the reference of the whole fit only, so a dense point never reads a thin coefficient's t |
| `effect_curves.py:452` `interval`, `:440` `skew_widened`, `:590` `std_error` | each grid point is a combination: its df is `deciding_df(phi(v))`, and it is withheld (`nan`, with the reason in the frame) below three or above the unestimable share. A point whose `K_e` rounds below 40 reads the t at `min(max(satterthwaite_df, 5), d_e)`, on the skew-widened scale where the curve has it. A repeated fit takes the smallest `d` of the draws at each point. A point carries its own support label beside its interval, from its own kind and row count. The curve's one support is combined from its coefficients and its reported points, so a thin point under dense coefficients makes it `experimental`, and a dense point keeps its own label beside a thin coefficient |
| `E:2103` and `effect_curves.py:166`, the joint heterogeneity test | refused when a *tested* coefficient is withheld, and otherwise the reference of section 2 at every q of 2 or more. The refusal and the Hotelling bound read `ParameterEstimate.design_df` and never `reference_df`, except on a replicate-weight fit. `design_df` is what `ClusterReference` computes before `deciding_df`, and `None` at 40 or more effective clusters. A method of `ClusterReference` returns it, and `stamp_inference` and `restamp_cluster_reference` both set it on *every* clustered projection coefficient, lowered or not. So `None` means that no few-cluster rule applies, and the value is per stratum. `HeterogeneityTest.reference_df` holds that df or `None`. It gains `reference`, the name of the law it read, `deciding_units`, the least `K_e` of its terms, and `p_value_is_bound`. `__str__` prints them in place of "chi-square" or "Hotelling". |
| bands (`T:5543`, `B:1609`, `src/cleverly/longitudinal/estimator.py:11367`, `effect_curves.py:614`) | the default skips the band when a member reads a deciding df, with `NO_T_REFERENCE_BANDS`, as on clustered fits. An unclustered `band_reference="t"` still gives each member its own t |
| `S:922` `_ReferenceDesign` | becomes a caller of `DecidingDesign`, so the library holds one sum of `H' Sigma H`. Every SNMM number stays the same to 1e-12 |
| `src/cleverly/estimators/_memory.py`, `_blip_memory.py`, `_memory_guard.py` | count the pieces kept (references where possible, else `n q` a piece) and the per-unit blocks. A continuous dose reads its node predictions in tiles (`I:5737`) and holds no `(n, R, q)` array: `correct` streams that family over the tiles, and the estimate counts its `R x R` covariance |
| `src/cleverly/_support.py:4224` | the kind is `wald_t` when the estimate reads a `reference_df` or a `deciding_df` |
| `src/cleverly/_support_rows.py` | no key is added. `T49.known` gains the kind `wald_t` (section 5) |
| `tests/studies/evidence/support_dispositions.py:1646`, `tests/studies/support_cases.py:3351` | the cell `rows_binary` joins `T_REFERENCE_CELLS`, so a red cell demotes `wald_t` and not `wald`. The two guard tests of `test_support_dispositions.py` also read rows that hold both kinds. `T49.known` gains a thin case |

`correct` runs only for an estimate whose status supplies inference. No learner is added, read or tracked, so the nuisance standard holds.

**X313.** It changes arm estimates only and names projections as unchanged. Both rows edit `I`, `C`, `median_derived` and `base.py:1200`. Whichever lands second merges main. Neither reads the other's fields: a projection estimate never holds a `LeverageCorrection`.

## 4. Tests

*Theory, no simulation.*

- `correct` against a dense residual maker (`exact.py` made a test): the expected outer product equals `sum V_g` to 1e-10 on rows, weights, non-constant `v`, clusters of unequal size, two folds and R = 2. Mutations that must fail: `A = I`;
  X231's root on a weighted design; `C` for `B` in the pull; `v` dropped; shares by row on a clustered design; the cluster factor `(1 - s_g)` dropped; folds pooled.
- Recoding the basis (a shift, a scale, another reference level) moves the coefficients, curves, df and every fitted value's interval by the same linear map, to 1e-10. The symmetric root must fail.
- Each family: `J^-1 sum_k K_k s_k` equals the shipped first-order curve to 1e-10, for both scales, three links, a continuous dose, missing outcomes, an intermediate, strata, weights, a hazard fit with one and with two causes, a hazard fit with several treatment nodes, an SDR fit, a population-target tuned cap on `LTMLE` and on `SDR`, and blips with several levels, horizons and pre-node censoring. This is the witness for every sign, mask and map.
- Each family: a small change in each residual, put through the shipped fluctuation and projection, moves the fitted scores as `D B^-1` says, by finite differences on the shipped solver at a design with constant `v`. The mutation that drops a node's pull, or the `w` in the weighted fluctuation, must fail. On `target_hazard_msm` one piece a node must fail, and so must one piece a cause. A continuous dose shows no pull of the fluctuation, because its residual is the initial one.
- `deciding_df` equals an explicit row loop to 1e-10. Mutations: a piece dropped; `K` dropped on a blip; rows for clusters; weights dropped.
- The saturated projection on a binary modifier equals the two stratum contrasts in value. Its df and its label count are compared with those of `ate[S=1]` on the same rows, and the test records why they differ (one contrast column against two arm columns).

*Behaviour.*

- One thin and one dense coefficient in a fit: the dense width moves by less than 0.5% and the thin one by the exact factor.
- A level with one row, under three codings and with rows and clusters as units: its own coefficient is withheld with a finite `psi`, the others keep their intervals. A tolerance relative to `W_g` must fail.
- The same fit's effect curve: a dense point keeps its interval and its reference beside a withheld and beside a thin coefficient, on one split and on three, clustered and not. The joint test refuses only when it tests the withheld term.
- The thin rows all in one arm: the coefficients that read the empty cell are withheld and the others are not. The share rule on both sides of 0.01.
- `K_e` just below and above 3 and 40. Labels just below and above 24 cross-fitted and 40 in sample, and the arm-total count binding alone. The support kind on both sides of 40: supported on `T49.known` below it, `experimental` on `T49`, `T49.clustered`, `T50` and an MSM row.
- The size of the `DRTMLE` corrections `d_q` and `d_g` against the two priced pieces on `T49.drtmle.known`, recorded in the test.
- `contrast(c1 - c2)`, a curve point and a hand-built linear combination agree in SE, df and interval, on one split, 3 and 11, clustered and not. Using the smallest df of the inputs must fail, apart from a contrast across blip nodes.
- The joint test, on exact finite designs with normal errors: size at 0.05 and 0.01 with 2, 5 and 8 terms, one, several and all thin, at 4, 5 and 9 deciding units, and with 3, 5 and 8 dense terms on 60 and 100 clusters. The chi-square must fail at every design with 60 clusters or a thin term, and the matched Hotelling df with several thin terms. A thin design with row weights and a dense one with cluster-level weights are at most the level plus the tolerance. The tolerance is three standard errors, which join that of the samples (0.0015 at 20,000) and that of the reference's own critical value (up to 4% of the p-value): 0.0575 at 0.05.
- The same with 24 and 38 clusters and 4 to 6 terms, dense and with one term on five clusters: size at most the level plus the tolerance and not below 0.03. The mutation that reads the stamped `d_e` as the design df must fail on the designs with one term on five clusters (dense terms do not show it). A fit of 200 clusters with six terms and one `d_e` of 4 gives a p-value and no refusal.
- At q = 1 the joint test equals the coefficient's own. It equals `chi2.sf` of the same statistic to the bit where no unit is above the bound. With a stopping rule it reads the margin (`test_rule_widened_interval.py`). With one term on four or five rows and `T^2` of 3,000, 10,000, 100,000 and 1,000,000, the reported p-value, flagged as a bound or not, is at least that term's own `t(K - 1)` p-value on 20 seeds. Two mutations must fail: the mean plus two standard errors as the bound, and the relative error taken on the unscaled averages. The bound's formula is checked on a fixed vector of averages against a hand-computed number, which sees its variance term.
- `design_df` equals the df read from the counts, and the test's refusal and bound follow it: 24 clusters with a thin term on one split and on three, 24 clusters with no lowered coefficient, 40 or more unequally weighted clusters with fewer than 40 effective, a stratified fit, and `None` on 200 clusters with a thin term.
- `test_a_many_cluster_heterogeneity_test_keeps_the_chi_square` (`tests/unit/test_conditional_contrast.py:564`) asserts the rule this row removes, and changes to the new one. So do `test_a_few_cluster_heterogeneity_test_reads_the_hotelling_reference` (`:545`), whose p-value becomes the larger of the two, and `test_a_basis_with_more_terms_than_the_reference_df_is_refused` (`:572`), which must set `design_df`. `test_the_hotelling_reference_at_one_term_is_the_squared_t` (`:594`) and `test_the_few_cluster_test_holds_its_size_at_five_clusters_and_three_terms` (`:601`) build estimates by hand through `_null_cluster_test` (`:1201`), which must set `design_df` and a `DecidingDesign`. The second calls the test 4,000 times, so it reads p from one cached table over `T^2`. `test_rule_widened_interval.py:1017` keeps its chi-square only if that fit has no unit above the bound: check it.
- Two calls agree to the bit.
- A score that is nonzero on 12 rows in a supported configuration, clustered and not: `experimental`, labelled, and withheld below three deciding units.
- `working_model_means` with a thin arm: its level agrees with `contrast()` and with a hand-built combination on one split and on three, the dense levels keep their reference, and one withheld level leaves the rest.
- A thin curve point whose coefficients are all dense, and a dense point beside a thin coefficient: the labels of section 3.
- One event at a fitted value of 0.0001 moves no other coefficient's `d_e` by more than 1%. A contrast across causes reads the joint projection piece: two separate pieces must fail against the dense residual maker.
- Bands are absent with their reason when a member is thin, present when all are dense, and `band_reference="t"` works unclustered.
- Zero-weight rows, a constant weight rescale, and a relabelling of clusters or a permutation of rows change nothing. One row in each cluster gives the unclustered curve times `((n - 1)/n)^(1/2) (n/(n - 1))^(1/2)`, that is, the same interval.
- Every arm, regime, policy and SNMM test passes untouched, apart from the renamed status. Jackknife, replicate and bootstrap variances of a projection are bit for bit today's.
- `save()` and `load()`, `summary()`, `to_frame()`, `assess()`, `score_check`, a truncation sweep and a refit on a mixed fit.

## 5. Study `projection-thin-cells` (registered)

**Laws.** n = 2,000. `W ~ N(0, 1)`, `X ~ U(-1, 1)`. Treatment is randomized with probability 0.4 and the fits declare that mechanism, so a cell reads the estimator and not a propensity fitted to a few rows. The thin features `V` and `R` are set at random, never from the noise.
Every contrast also varies with a covariate that is *not* a feature of the projection, so the projection residual is not zero at the truth and its piece can fail a gate. Truths are exact, because `W`, `L2` and the thin features are independent; the binary, hazard and log-ratio truths integrate over `W` by quadrature.
Outcome learners are unpenalized regressions on exactly the terms of the law, a study class beside those of `hazard_msm_law.py`. Five folds and one split; the hazard cells fit in sample, as the supported rows `G60` do.

- *Point*: `Y = 0.5 W + A (0.8 + 0.6 V + 1.2 W + 0.3 X) + 0.5 V + N(0, 1)`, plus a cluster effect of SD 0.5 in the clustered cells. The difference projection has the features V and X. In `packed_joint` it also has a second thin feature with the coefficient 0.6 and three indicators of a balanced factor with no effect. The binary law is `0.4 W + A (0.3 + 0.3 V + 0.6 W) - 0.2` on the logit scale, with no cluster effect, and its projections have the feature V.
- *Longitudinal*: two nodes, `L2 = 0.5 W + 0.4 A1 + N(0, 1)`, `Y = 0.5 W + 0.5 L2 + A1 (0.7 + 0.5 V + 0.8 W) + A2 (0.6 + 0.5 R + 0.8 L2) + N(0, 1)`, plus a cluster effect of SD 0.5 in the clustered cells. `V` is baseline and `R` is measured before `A2`. The MSM is on duration, V and their product over the regimens 00, 10 and 11. The blips have the feature V at node 1
  and R at node 2, so the node-1 blip exercises a later node's piece and its map.
- *Survival*: a held treatment, four visits, logit hazard `-1.6 + 0.1 t + 0.5 W - 0.4 A + 0.5 A W`, and the same for each of two causes. The working model is logit in 1, a, t, V and a V over arms and visits.

| cell | estimator | units | thin rows | gated thin results | kept fits |
| --- | --- | --- | --- | --- | --- |
| `rows_binary` | difference projection, binary, `treatment_probabilities=` and `outcome_by_arm=True` | rows | 30 | V | 60,000 |
| `rows_difference` | difference projection | rows | 30 | V, the curve at V = 1 and X = 0.3, the joint test of V and X | 60,000 |
| `rows_msm` | MSM on A, V and A V | rows | 40 | V, A V | 60,000 |
| `rows_ltmle` | `LTMLE(msm=)` | rows | 60 | V, duration V | 60,000 |
| `rows_hazard` | hazard `LTMLE(msm=)`, in sample | rows | 60 | V, a V | 160,000 |
| `rows_competing` | the same with two causes | rows | 60 | V and a V of each cause | 60,000 |
| `rows_blip` | `BlipProjection` | rows | 40 a feature | V at node 1, R at node 2 | 60,000 |
| `blip_censored` | the same with 15% informative censoring at node 1, a fitted retention `GLM` | rows | 48 a feature | V, R | 60,000 |
| `packed` | difference | 200 clusters of 10 | 44, in five clusters (10, 10, 9, 8, 7) | V, the curve at V = 1 and X = 0.3, the joint test | 60,000 |
| `packed_joint` | difference, with a second thin feature and a four-level factor as further features | the same | 44 as above, a thin feature | the joint test of the six terms | 60,000 |
| `packed_weighted` | difference, lognormal weights with log SD 0.5 | the same | 80, in eight whole clusters | V | 60,000 |
| `packed_ratio` | log-ratio projection, binary | the same | 60, in six whole clusters | V | 60,000 |
| `packed_msm` | MSM on A, V and A V | the same | 44 as above | V, A V | 60,000 |
| `packed_ltmle` | `LTMLE(msm=)` | the same | 80, in eight whole clusters | V, duration V | 200,000 |
| `packed_blip` | `BlipProjection` | the same | 44 as above, a feature | V at node 1, R at node 2 | 60,000 |
| `dense_joint` | difference, clustered law, six dense features: two Bernoulli(0.5), X and the factor | 60 clusters of 20, n = 1,200 | none | the joint test of the six terms | 60,000 |
| `dense_*` | the point, MSM, LTMLE, hazard and blip fits | 50 clusters of 24 and 100 of 8. The hazard fit: rows | V is Bernoulli(0.5) | coverage of all | 20,000. `dense50_ltmle` 160,000, the other `dense50_*` and `dense100_blip` 60,000, `dense100_msm` and `dense100_ltmle` 40,000 |
| `labelled` | difference, continuous | rows, and 200 clusters | 12 | reported | 10,000 |
| `in_sample` | difference and MSM | 200 clusters | 24, 40, 80, 200 | reported | 10,000 each |
| `estimated_g` | difference, a `GLM` propensity with V | rows | 24, 48 | reported | 10,000 each |
| `rows_ratio` | log-ratio projection, binary | rows | 32, 60 | reported | 10,000 each |
| `rows_sdr`, `rows_logit` | `SDR(msm=)`; the MSM with a logit link on the binary law | rows | 40 | reported | 10,000 each |
| `regimen_gap` | `LTMLE(msm=)` | rows | 12, split by the fewest followers of a regimen | reported | 10,000 |

The projection piece holds this share of the working variance of the thin coefficients (median of six fits a cell): 0.26 in `rows_difference`, 0.21 in `packed` and `packed_weighted`, 0.14 and 0.27 for V and A V in `rows_msm`, 0.11 and 0.22 in `packed_msm`, 0.18 and 0.10 for V and duration V in `rows_ltmle`, 0.18 and 0.07 in `packed_ltmle`, 0.17 and 0.14 for R in the two blip cells and 0.08 and 0.05 for V there. On the binary, log-ratio and hazard laws it is 0.01 to 0.06, because the variance of a contrast of probabilities is bounded: the piece is small there whatever the law, and the exact and pull tests carry it. The design test computes the shares and holds the largest of each difference, MSM, LTMLE and blip cell at or above 0.10, so that no cell can go back to a law that hides the piece.

**Gates.**

| gate | rule |
| --- | --- |
| thin coverage | the exact 99% interval lies in [0.94, 0.97]. `packed_ratio`: its lower end is at or above 0.94, and its upper end is reported |
| joint test | the exact 99% interval of the rejection rate of the true coefficients at 0.05 lies in [0.03, 0.06], the mirror of the thin coverage gate. The rate at 0.01 is reported |
| dense coverage | the exact 99% interval lies in [0.935, 0.965] |
| SE ratio, every gated coefficient and curve point | the 99% bootstrap interval of root-mean-square SE over SD lies in [0.93, 1.07] |
| control | on the same fits today's interval fails the thin coverage gate, with its interval wholly below 0.95: every `packed*` cell with a gated coefficient |
| joint control | on the same fits today's p-value fails the joint gate, with the interval of its rejection rate wholly above 0.05: `packed`, `packed_joint` and `dense_joint` |
| dense width | the mean width of each dense coefficient, and of the intercept of each thin cell, is less than 0.5% above today's |
| kept | at most 1% of attempts are withheld or refused for an unnamed reason |

*`packed_ratio`.* The interval of a thin log ratio is conservative for the reason limit 4 gives, a diagnosis made before this declaration, and over-coverage alone is no defect (guide, "Red cells"). So the cell gates the SE ratio in full and coverage from below. It publishes as "covers at least 0.94, and runs wide", never as calibrated, and licenses nothing.

*Which cells tell this rule from others.* The packed cells fail today's interval. The `rows_*` cells need not: at 30 to 60 scattered rows today's interval covers 0.932 to 0.956, and they show that the rule does no harm there and that every family's pieces are right in size. X231's root differs from this rule by under 1% of an SE at the study's
designs, which no coverage gate can see. The exact test of section 4 separates them, on weighted designs where the root is wrong and this rule is not.

*Pilot readings.* The prototype on these laws, on its own seeds ([results](pilot/results.md), "Study laws"). They inform the design and license nothing.

| cell | result | fits | today: coverage, SE over SD | this rule | median `d` |
| --- | --- | --- | --- | --- | --- |
| `rows_binary` | V | 10000 | 0.932, 0.993 | 0.950, 1.012 | 25.6 |
| `rows_difference` | V | 7500 | 0.951, 0.968 | 0.950, 0.987 | 27.4 |
| `rows_difference` | curve point | 7500 | 0.932, 0.967 | 0.946, 0.986 | 26.8 |
| `rows_msm` | V | 3000 | 0.956, 0.981 | 0.958, 1.000 | 26.7 |
| `rows_msm` | A V | 3000 | 0.948, 0.982 | 0.948, 1.005 | 37.2 |
| `rows_ltmle` | V | 3000 | 0.955, 0.997 | 0.957, 1.013 | 44.1 |
| `rows_ltmle` | duration V | 3000 | 0.945, 0.986 | 0.947, 1.017 | 29.2 |
| `rows_hazard` | V | 3000 | 0.946, 0.984 | 0.958, 0.996 | 36.2 |
| `rows_hazard` | A V | 3000 | 0.942, 0.965 | 0.948, 0.981 | 48.4 |
| `rows_competing` | V, cause 1 | 1500 | 0.941, 0.965 | 0.951, 0.977 | 35.1 |
| `rows_competing` | a V, cause 1 | 1500 | 0.949, 0.974 | 0.957, 0.991 | 46.4 |
| `rows_blip` | V, node 1 | 3000 | 0.941, 0.972 | 0.947, 1.016 | 24.4 |
| `rows_blip` | R, node 2 | 3000 | 0.948, 0.973 | 0.950, 0.998 | 36.4 |
| `packed` | V | 7500 | 0.854, 0.908 | 0.955, 1.015 | 4.1 |
| `packed` | curve point | 7500 | 0.849, 0.904 | 0.956, 1.016 | 3.9 |
| `packed_weighted` | V | 7000 | 0.896, 0.938 | 0.952, 1.005 | 6.8 |
| `packed_ratio` | V | 3000 | 0.897, 0.941 | 0.965, 1.026 | 5.4 |
| `packed_msm` | V | 3000 | 0.835, 0.889 | 0.946, 1.006 | 4.0 |
| `packed_msm` | A V | 3000 | 0.852, 0.899 | 0.961, 1.035 | 4.1 |
| `packed_ltmle` | V | 3000 | 0.895, 0.950 | 0.952, 1.020 | 7.4 |
| `packed_ltmle` | duration V | 3000 | 0.883, 0.919 | 0.948, 1.008 | 6.9 |
| `packed_blip` | V, node 1 | 3000 | 0.840, 0.874 | 0.954, 1.032 | 3.9 |
| `packed_blip` | R, node 2 | 3000 | 0.843, 0.894 | 0.950, 1.033 | 4.1 |

The joint test rejects in 4.7% of 3,000 fits of `packed` (two terms), 4.8% of 3,800 of `packed_joint` (six) and 5.1% of 3,000 of `rows_difference`, where today's chi-square rejects 10.3%, 13.5% and 5.7%. At 0.01 it rejects 1.2%, 1.1% and 0.8%. On 4,000 fits of `dense_joint` it rejects 5.1% at 0.05 and 1.1% at 0.01, where the chi-square rejects 9.7%. `blip_censored` was not piloted, because the prototype holds no pre-node stage. The dense coefficients move by at most 0.46% in width in the sizing pilot, against the gate of 0.5%. The pilot's second cause was rarer than the study's: 11 of its 1,510 fits had a near-separated a V, which put its SE ratio at 0.835, so the study gives both causes the same rate.

**Size.** Pass probability of one gate, from the binomial ([passp.py](pilot/passp.py)):

| true coverage | 0.943 | 0.944 | 0.945 | 0.947 | 0.950 to 0.960 | 0.965 |
| --- | --- | --- | --- | --- | --- | --- |
| thin, 60,000 fits | 0.705 | 0.946 | 0.996 | above 0.9999 | above 0.9999 | 0.9999 |
| dense, 20,000 fits | 0.984 | 0.997 | 0.9996 | above 0.9999 | above 0.9999 to 0.955, 0.873 at 0.960 | - |

The 27 coverage gates miss with a sum of 0.10 if every true coverage is 0.945. The joint gate accepts readings from 0.0318 to 0.0575. It passes above 0.99 for true rates from 0.034 to 0.055, and with probability below 0.0001 at the 0.064 that a matched Hotelling df gives at five terms. A control needs a failed gate and an interval wholly below 0.95: 0.995 at a true coverage of 0.94, 0.70 at 0.942 and 0.30 at 0.943. Every control reads 0.835 to 0.897 in the pilot, where both hold with probability above 0.9999. A pilot reading of 3,000 fits has a standard error of 0.004, so it cannot size a gate near 0.945: with that error in them the misses predicted from the pilot sum to 1.4 at 60,000 fits, the worst being `packed_msm` V (0.79 to pass), `rows_blip` V (0.84) and `rows_ltmle` duration V (0.87). So
before the declaration a sizing pilot on the implemented code runs 20,000 kept fits a gated cell on its own seed. The predictive misses of all gates, with the pilot's own error in them, must sum to at most 0.10. If not, a size grows to at most 200,000. A size may change, never a law, a gate or
the rule. A cell whose reading itself fails its gate stops the row for a diagnosis. The design test recomputes every figure.

The pilot ran and was read ([reading](sizing/reading.md)). `rows_competing` failed its SE ratio, for the silent cells of section 2. With them withheld, the misses of all gates sum to 0.076 at the sizes above, and to 0.90 at 60,000 and 20,000.

**Comparator.** None. No package known here gives a leverage-corrected curve for a targeted projection. The dense residual maker of section 4 is the independent check.

**Red reading, declared before the run.**

| red gate | reading |
| --- | --- |
| SE ratio low in one family only | that family's pull or map |
| SE ratio low in every packed cell | correlation within clusters |
| coverage low, SE ratio green | the df: several directions, or the skew of a binary outcome in `rows_binary` and `packed_ratio` |
| `blip_censored` only | the pre-node approximation of section 2. Those coefficients then take the label at every count below 40, and the docs say so |
| `rows_hazard` or `rows_competing` only | the walk's piece: its covariate, or the covariance of the causes |
| a joint test only | the reference of section 2: `Gamma_g`, or skew that the normal draws do not hold |
| `packed_ltmle` only | empty regimen cells. Read `regimen_gap` |
| a dense width | the correction reaches coefficients that do not rest on the thin rows |
| a control passes | the study cannot see the defect, and the row stops |

**Cost.** 1,200,000 thin and joint fits, 520,000 dense and 170,000 reported. In CPU-seconds a point fit takes 0.05, an iterated-mean or blip fit 0.07 to 0.09, a hazard fit 0.44 and one with two causes 0.78. The joint reference adds 0.1 to 1.4 in the four cells that read it. That is about 115 CPU-hours, of which the two hazard cells take 33 and the joint reference 44: 30 hours on one 4-core cloud runner, so the run is split with `--shard i/k` (every replicate `r` with `r % k = i - 1`) and merged with `--merge`. Results go to cleverly-tmle
`claude/x319-projection-thin`, checkpoints to plans `claude/x319-projection-thin-ckpt`.

**What it licenses.** An estimate that reads a deciding t now has the kind `wald_t` (section 3). No projection, MSM or blip row holds that kind today, so without a new license every estimate with `K_e` below 40 reads `experimental`, on every row: `T49`, `T50` and their suffixed rows, `T49.clustered` and `G34.clustered` among them,
the point MSM rows `T16.logit_binary`, `T16.dose_logit`, `T16.dose_identity`, `T17` and `T18`, `G19`, `G20`, `G24.msm`, `G34.msm`, `G44.law_m`, `G46.tmle.binary_k5_msm`, `G60.survival`, `G60.competing`, `G62.msm` and `G66.*`. The design test generates the list from the registry by family. Many read `supported` today, on intervals that no study measured at such counts. That is a loss of a label and not of an interval, and the docs state it.

- `T49.known` gains `wald_t`, from `rows_binary`: the same key (a declared mechanism, cross-fitted, a binary outcome, rows). Its limits state 30 thin rows of 2,000 and that the license rests on row counts of 24 to 28. In a check of 1,400 fits 4.4% had a count under 24 and read `experimental`: they cover 0.754, the others 0.949. The gate reads all fits, and the page reports both groups.
- No other row gains it. The other cells differ from the supported keys in outcome, mechanism or splitting, or are clustered on one design. They are the evidence for the rule and the docs' text, and the row's report lists which key each would need.
- Estimates at `K_e` of 40 or more keep `wald` and their label.

**Other studies.** `conditional-projection`, `projection-evidence`, `projection-compositions`, `projection-methods`, `blip-projection`, its ladder, the canonical point, stratified, longitudinal, cross-fitted and hazard MSM studies, the MSM kinds of `few-cluster-*`, and any more that a search for
`msm=`, `effect_modification=`, `ConditionalContrast` and `BlipProjection` in `tests/studies` adds. Their gated coefficients are dense, and their joint tests (`type_i_error/heterogeneity__*`, `power/heterogeneity__*`) take the new reference, which the probe reads too. For the coefficients, the correction is `1 + O(p/n)` in variance: with p up to 8 and n of 2,000 or more, under 0.5% of an SE.
The implementation refits the first 200 replicates of each gated cell at the base and at the head and publishes the paired shift, in SE and in status. A cell whose status or label would change, or whose projected verdict fails, is classified for a rerun. The
others stand, with a row in `recorded-before.md`. The few-cluster cells (8 to 39 clusters) move most, because `d` can fall below `J - 2`, so their probe reads coverage too. They set `POINT_ESTIMAND_FLOORS`, which do not move in this row unless a probe projects a failed verdict.

## 6. Plots and assessment

No estimator, engine, target, option, estimand, support-key value or `KINDS` entry is added. One status is renamed, one row gains a kind, and `SCORE_REASONS` gains a code. New private classes: `ScorePiece`, `DecidingDesign`. New fields: `ParameterEstimate.deciding_df` and `.design_df`, and `HeterogeneityTest.reference`, `.deciding_units` and `.p_value_is_bound`.

| operation | answer |
| --- | --- |
| estimate and coefficient plots | unchanged code: they draw `ci`. A withheld coefficient draws as a point, as `test_plotting_result_matrix.py` holds for other withheld statuses, with a thin projection fit added |
| effect-curve plot, pointwise and band | supported: the pointwise interval takes each point's df, and the band is left out with its reason when a grid point is thin. New tests |
| working-model curve plot (`plotting/_curves.py:1921`) | supported: it draws `working_model_means`, so each level has its own df, and a withheld level draws as a point. New test |
| influence-curve diagnostic plot | supported: it draws the corrected curve, as for the SNMM |
| joint heterogeneity test, score assessment, sieve and out-of-fold curve checks | the first two change as section 3 says. The curve checks read the point estimate and are unchanged |
| score check, truncation sweep, `diagnostics()` | supported: the offset keeps the solved equation, and a sweep recomputes the pieces. Tests in section 4 |
| omitted-variable bounds, marginal and missingness sensitivity | supported where they are today: each reads the reported curve and `effective_df`, so a zero-strength limit is the reported interval. A thin witness each |
| simulated confounding, refutation tests, negative controls | unchanged: they refit through the same path |
| refit and influence-curve bootstrap | the refit is unchanged. The multiplier draws read the corrected curve |
| cluster jackknife, replicate weights | unchanged, by the rule of section 1 |

## 7. Docs

- `docs/technical-reference/inference.md`: a new section "Leverage of a projection coefficient" with the pieces, the correction, its exactness, the df, the withholding and the seven limits. "Clusters" and "Arm leverage correction" point to it.
- `conditional-effects.md`, `msm-projections.md`, `blip-projections.md`, `longitudinal-tmle.md`: a short "Thin features" paragraph each, and what to do: merge levels, drop the feature, or cross-fit. `structural-dynamic-effects.md`: the renamed status, and that its correction is the equal-weight case.
- `scope-and-refusals.md`, the status table, the glossary, and docstrings of `EffectModification`, `MSM`, `BlipProjection`, `ConditionalEffectCurve` and `ParameterEstimate`.
- `docs/architecture-invariants.md` (the median and band rules), `docs/user-guide/` (`conditional-effects.md`, `results-assessment.md`, `run-time-and-memory.md`, `longitudinal-plans.md`), `dr-tmle/supported-estimands.md`, `dose-response.md`, `method-evidence/hazard-msm.md`, `method-evidence/score-assessment.md`, and `docs/technical-reference/evidence.md` for the kind `wald_t`, and the page (`docs/api/estimands.md`) and docstring of `working_model_means`.
- The joint test's reference: `conditional-effects.md` (lines 15, 217, 221, 650 and 919), `docs/user-guide/conditional-effects.md`, `docs/api/results-assessment.md`, the docstrings of `HeterogeneityTest` and `TMLEResult.heterogeneity_test` (`E:2068`), and the notebooks `conditional-effects.ipynb` and `subgroup-effects.ipynb`.
- The renamed status in `tests/unit/test_inference_status_registry.py` and `test_structural_deciding_clusters.py`. No committed artifact holds the old name.
- `docs/roadmap.md`: F28 (estimates that fewer than three rows or clusters decide) and F44 (the floors now also read projection coefficients).
- A method-evidence page for the study, the validation grid, the evidence index, `recorded-before.md` and release notes.
- The page of any tutorial whose projection interval moves by more than its printed digits.

## 8. Order of work

1. X318 in main, or its branch `claude/project-thread-hp3eyb` as the base. Its study passed all 74 gates at `f82cf47f`. X313 is not a dependency.
2. The module with its exact tests. Then the point families, the longitudinal ones and the blips, each with its curve and pull witnesses. Then df, statuses and labels, then contrasts, curves, tests and bands.
3. The base-against-head probes of the other studies. Implementation review.
4. Sizing pilot, declaration, design review, run, registration. Docs review and PR.

## 9. Open questions

1. *Should a clustered projection with a passing packed cell gain a support row, or `T49.clustered` the kind `wald_t`?* Recommended: no. One cluster design does not license a key that says nothing of how many clusters decide. The review agrees that no row is added.
2. *Should the unclustered SNMM read the design df and this correction too?* It is the same defect class: its docs give 0.93 for a binary outcome near the floor, and its correction is partial with unequal weights. Recommended: yes, as its own row, [X327](../X327/scope.md), opened with this plan's handoff and
   worked after this one, because it uses the shared module and `snmm-near-floor` gates today's rule and would need a rerun. That row should also look at the chi-square model check of the SNMM (`S:1618`), which has the same defect class as the joint test.
