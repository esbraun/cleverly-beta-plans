# X319 plan: price the leverage of a projection coefficient, and read a t sized by what decides it

Rev 1, 2026-12-24

Code is cited at cleverly-tmle `f82cf47f`, the head of X318's branches, on which this row builds. `I` is
`src/cleverly/inference/influence.py`, `C` is `src/cleverly/inference/cluster.py`, `M` is `src/cleverly/longitudinal/msm.py`, `B` is
`src/cleverly/longitudinal/blip.py`, `S` is `src/cleverly/longitudinal/structural.py`, `T` is `src/cleverly/estimators/tmle.py`.
Evidence: [scope.md](scope.md) and [pilot/results.md](pilot/results.md).

## 0. Sources read

| source | what it gives |
| --- | --- |
| [X318 plan](../X318/plan.md), section 2, and `C:1997` | the closed form of the design df from unit shares, and the rule that reads it |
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
5. a registered study, `projection-thin-cells`, with today's interval as its failing control.

| estimator | where its curve is built | pieces corrected |
| --- | --- | --- |
| conditional-contrast projections, difference and log ratio, of `TMLE` and `DRTMLE` | `I:5785` | fluctuation residual, projection residual. The reduced corrections of a `DRTMLE` stay as they are |
| controlled direct effects, missing outcomes or treatments, strata, pooled or per-arm outcome models, weights | the same function | the same |
| marginal structural models over arms, all links | `I:5612` | both |
| marginal structural models over a continuous dose | `I:5612` with `initial=` | the projection residual only: the curve reads the *initial* residual, which the fluctuation does not shrink |
| `LTMLE(msm=)`, iterated mean and hazard | `M:1075`, `src/cleverly/longitudinal/hazard.py:4864` | one residual piece a node, and the projection residual |
| `SDR(msm=)` and `IPSI(msm=)` | `M:1164` | one piece, the whole bracket: nothing is fluctuated |
| `BlipProjection` | `B:630` | one residual piece a later node, and the projection residual. After a pre-node stage see section 2 |
| the calibration coefficients of a score assessment | `src/cleverly/effect_curves.py:2139` and `:2165` | both, with the design of all the solved columns |

**Unchanged.** Point estimates, fluctuations, every arm, regime and policy estimate, the SNMM, all refusals, the few-cluster floors, and jackknife, refit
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
   correction. That is why the in-sample label floor is 160. Out of fold with an estimated propensity, the thin rows' propensities are noisy and the interval is wide: SE over SD 1.31 at 12 rows and 1.12 at 24, where today reads 1.20 and 1.08.
2. *An arm or a regimen with 0 or 1 follower among the thin rows.* The fluctuation then extrapolates into that cell. On 12 thin rows and three regimens
   that is 44% of fits, and coverage there is 0.81 to 0.86, against 0.95 and above with two or more followers ([pilot/results.md](pilot/results.md)). Such fits have a row count near 6 and carry the label.
3. *Correlation within clusters* leaves the working law, as in X318.
4. *Log ratios run wide.* On few rows the interval of a log-ratio coefficient covers more than 0.95, today and after the correction: 0.978 and 0.992 at 32 scattered rows, 0.970 and 0.972 at 60.
5. *A rare interval narrows.* Unequal designs across pieces can make the corrected variance of one estimate smaller than the first-order one. In the pilot the standard error fell by more than 0.5% in 0.1% of `LTMLE(msm=)` fits, 0.05% of blip fits and no difference projection.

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
| node s of an `LTMLE(msm=)` | the cells live at s | `w h_c clever_cs phi_c` | `v phi_c` | `I` |
| node s of a `BlipProjection` | the levels | the same, on the stacked two-block design (`B:477`) | the same | the row that takes `phi (D^a - D^r)` out of the reference and level blocks |
| projection, difference scale | 1 | `w phi` | `phi` | `I` |
| projection, log ratio | 1 | `w phi` | `phi (Q_t + Q_r) e (1 - e)` | `-I`, as the shipped sign |
| projection of a working model | the arms or cells | `w h_c phi_c` | `phi_c dm/deta` | `I` |

`v` is the derivative of the fluctuated mean in its linear predictor, `Q*(1 - Q*)` for the logistic path and 1 for the linear one. Its scale cancels.

*Nodes do not mix, to first order.* Node s regresses on the targeted value of node s + 1, which moves by `v phi_c' eps_(s+1)`. That lies in the span of node s's
own design where `v` is constant, so its fluctuation absorbs it, and the projection absorbs node 1's in the same way. A point fluctuation moves the contrast by `phi/(g_1 g_0)` times
`eps`, which the projection absorbs where the propensity depends on the modifiers alone. Elsewhere this is a second-order term, and is left out.

**The correction.** Let a unit g be a row or a cluster. Give the residual vectors of piece k one working covariance `Sigma_k`, independent over rows. Then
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
a unit and R = 1, `A` is the scalar `(1 - 2 d'u + d' C d)^(-1/2)` with `u = U_i`, `d = B^-1 D_i` and `C = sum U_j U_j'`. With q = 1 as well its square, averaged over the rows, is the unbiased level `1/(1 - 2A + B)` of the arm rule at `b = -1`.

[exact.py](pilot/exact.py) checks these with explicit residual-maker matrices on six designs, with weights, non-constant `v`, unequal rows, clusters and two arms: the expected corrected variance equals the truth to 2e-15
in relative terms, recoding moves nothing beyond 4e-13, and the X231 root agrees to 1e-13 on the two equal-weight designs and nowhere else. The uncorrected variance has 0.15 to 0.83 of its expectation there.

*How it is computed.* In the basis of the Cholesky factor of `B`, symmetrized, `A_g = Om^(1/2) (Om^(-1/2) V_g Om^(-1/2))^(1/2) Om^(-1/2)` with `Om = W_g`, by symmetric eigendecompositions of q x q matrices in blocks of units
(`_structural_leverage.BLOCK_BYTES`). One row with R = 1 takes the scalar form. Every row of a cluster takes its cluster's matrix, so the rows of a unit sum to `s*_g`.

*The working covariance.* `Sigma_k` is the weighted second moment of the fitted residuals over the rows where the piece's score is not zero, pairwise over R and projected on the
positive semidefinite cone. For R = 1 it cancels from `A`. No unit's own residual enters `A`. It sets the correction and the df only, and the variance stays the robust one.

*Pieces are corrected one by one.* The fluctuation residual has mean zero given treatment and history, so pieces are uncorrelated at the truth and their variances add.
The corrected curve is the sum, and it keeps the empirical cross products.

*Clusters.* The clustered variance divides cluster g by `1 - s_g`, one minus its centring share. The corrected curve already holds the cluster's whole leverage, so it takes X231's factor
`(1 - s_g) (J/(J - 1))^(1/2)` (`S:796`).

*Folds.* A fold-targeted or fold-evaluated fit solves its equations within folds, so `B`, `V` and the sums run within the unit's fold.

*Strata.* A stratified fit solves each stratum alone. Its pieces hold the stratum's rows, and the embedding (`src/cleverly/estimators/_strata.py:63`) scales the corrected curve as it scales the first-order one.

*The pre-node stage of a blip.* After censoring before node t the curve reads the stage's regression curves for `b` and `M` (`B:704-735`). The later-node pieces keep the form above with `kappa` in `U`. The pre-node
bracket is one piece with the projection's form, `U = w W kappa phi` and `D = phi` on the rows at risk at t. A row that left before t has `U = 0` and no pull, so its term stays as it is. This is an approximation, because the regressions
of the stage are fitted and not priced. The study gates it.

**A direction no unit can estimate.** `W_g` is singular where one unit alone sets a direction, such as a factor level with one row. The unit's fitted score is 0 there whatever the outcome, so its variance cannot be read. The same
holds where `B` itself loses rank, as when no thin row has the reference arm. Let `m_e` be the share of the working variance of estimate e that lies in such directions, with a relative eigenvalue tolerance of 1e-10.

- `m_e > 0.01`: withheld under `few_deciding_units_plugin`. The bound costs at most 0.5% of the standard error where the estimate is shown.
- Otherwise the direction is dropped and the estimate is shown. So one lone level does not withhold the coefficients that do not read it. X231 refuses the whole fit in this case. A projection keeps its fit, because
  a declared basis often holds a rare level and the other coefficients are sound.

**The df.** For estimate e with `a_e` its row of `J^-1` (or the gradient of a combination), the working variance of unit g is
`gamma_g = sum_k a_e' K_k V_kg K_k' a_e`. `d_e = deciding_clusters_df(gamma)` and `K_e = d_e + 1`, both from X318.

| case | reference, with `D` what the estimate reads today |
| --- | --- |
| `K_e < 3` | withheld |
| `K_e` rounds below 40 | Student t at `min(D, d_e)`, on the scale the estimate reads today |
| otherwise | `D` |

- For an unclustered continuous outcome `D` is the moment df floored at 5 and the skew-widened scale stays. `d_e` can take the reference below 5: the floor guards a noisy moment, and `d_e` is not one.
- For an unclustered binary outcome `D` is the normal.
- `d_e` against the matrix value on the six designs of `exact.py`: 6.88 against 6.47, 1.37 against 1.32, 4.08 against 3.81, 3.67 against 3.48, 1.60 against 1.50, 1.21 against 1.20. The closed form is up to 7% high where several directions
  decide, which is 0.5% to 2% of width. The docs state it.

**The label.** The *row count* of an estimate is `K_e` read with rows as units, on clustered fits too. Below 24 (`ATT_ARM_FLOOR`) with cross-fitting and 160 (`ARM_SUPPORT_FLOOR_IN_SAMPLE`) in sample the estimate takes
`sparse_arm_plugin`: its corrected interval is shown and reads `experimental`. The floors are X151's and not new choices. The fluctuation is one contrast column a term, so its count pools the arms, as the ATT's does, and the ATT's floor is the match.
A saturated projection is a set of stratum contrasts, and `ate[S=s]` on the same rows already takes this label. The arm-total count of `_composition_labelled` stays beside it. The longitudinal fits take the same two floors for their projection coefficients only.

## 3. Code

| where | change |
| --- | --- |
| new `src/cleverly/inference/_projection_leverage.py` | `ScorePiece(score, pull, residual, map, rows=None, fold=None)`, holding designs as references where the fit already stores them. `correct(pieces, jacobian, cluster, centring)` returns the corrected curve and the unestimable directions. `DecidingDesign(pieces, jacobian, cluster, names)` has `deciding_df(coefficients)`, `row_count(coefficients)` and `unestimable_share(coefficients)`. Joins an area of `tests/docs_map.py` |
| `I:4751` `ArmMean`, `I:5612`, `I:5785` | the two coefficient functions keep the first-order curve and return their pieces beside it. `src/cleverly/targets/base.py:645` and `:657` apply `correct` with the context's cluster and centring, so refits, retargets and truncation sweeps take it. The mean the correction adds to a curve joins `score_offset`, so `score_check` still reads the solved equation |
| `M:1075` `_influence`, `M:1164`, `hazard.py:4864`, `B:630` `_read_node` | build the pieces from `SequentialStep`, the hazard clever weights and `_node_design`. `MSMRegimenFit` and `_NodePieces` carry a `DecidingDesign` |
| `src/cleverly/effect_curves.py:2048` | the same for the two calibration coefficients |
| `I:688` `ClusterReference` | already takes `deciding_df`. The call sites `T:9536`, `src/cleverly/longitudinal/estimator.py:5685`, `B:1602` and `effect_curves.py:2240` pass it for projection names |
| `I:1895` `ParameterEstimate` | new field `deciding_df: float or None`, set on an unclustered projection estimate when it rounds below 39. `effective_df` (`I:2300`) returns the smaller of its value today and this one, with no floor on it. `interval_scale` does not read it for a continuous outcome and gives the plain t for a binary one. `has_t_reference` (`I:1189`) counts it |
| `I:4536` `median_estimates` | the smallest `deciding_df` of the splits, as for `reference_df` |
| `src/cleverly/_inference_status.py` | rename the status, its constant and its record, with text for rows and clusters, for projections and the SNMM. The new condition of an unestimable direction is in its reason. `T_REFERENCE_NOTE`, `NO_T_REFERENCE_BANDS` and the glossary say "rows or clusters" |
| `T:5322` `_composition_labelled` | for projection names, the smaller of the arm count and the row count, each with its floor and its own reason text |
| `src/cleverly/longitudinal/estimator.py:6770`, `B:1570` | the label and the withheld status, before `restamp_cluster_reference` |
| `src/cleverly/estimators/base.py:1200`, `B:2384`, `src/cleverly/longitudinal/estimator.py:2782` | pass `reference_of`, X318's callback. Unclustered fits use it too, and set `deciding_df`. A contrast that mixes a projection coefficient with another estimate keeps the smallest df of its inputs. A repeated fit passes `indexed=` to `median_derived`, X318's keyword |
| `effect_curves.py:590` `std_error` and the pointwise interval | each grid point is a combination: its df is `deciding_df(phi(v))`, and it is withheld (`nan`, with the reason in the frame) below three |
| `effect_curves.py:166` the joint heterogeneity test | a Hotelling reference at the smaller of today's df and the smallest `d_e` of the tested terms, when that rounds below 39. The error for more terms than df says which coefficient sets it |
| bands (`T:5543`, `B:1609`, `src/cleverly/longitudinal/estimator.py:11367`, `effect_curves.py:614`) | the default skips the band when a member reads a deciding df, with `NO_T_REFERENCE_BANDS`, as on clustered fits. An unclustered `band_reference="t"` still gives each member its own t |
| `S:922` `_ReferenceDesign` | becomes a caller of `DecidingDesign`, so the library holds one sum of `H' Sigma H`. Every SNMM number stays the same to 1e-12 |
| `src/cleverly/estimators/_memory.py`, `_blip_memory.py`, `_memory_guard.py` | count the pieces kept (references where possible, else `n q` a piece) and the per-unit blocks |
| `src/cleverly/_support_rows.py` | no key is added. Section 5 says what the study changes |

`correct` runs only for an estimate whose status supplies inference. No learner is added, read or tracked, so the nuisance standard holds.

**X313.** It changes arm estimates only and names projections as unchanged. Both rows edit `I`, `C`, `median_derived` and `base.py:1200`. Whichever lands second merges main. Neither reads the other's fields: a projection estimate never holds a `LeverageCorrection`.

## 4. Tests

*Theory, no simulation.*

- `correct` against a dense residual maker (`exact.py` made a test): the expected outer product equals `sum V_g` to 1e-10 on rows, weights, non-constant `v`, clusters of unequal size, two folds and R = 2. Mutations that must fail: `A = I`;
  X231's root on a weighted design; `C` for `B` in the pull; `v` dropped; shares by row on a clustered design; the cluster factor `(1 - s_g)` dropped; folds pooled.
- Recoding the basis (a shift, a scale, another reference level) moves the coefficients, curves, df and every fitted value's interval by the same linear map, to 1e-10. The symmetric root must fail.
- Each family: `J^-1 sum_k K_k s_k` equals the shipped first-order curve to 1e-10, for both scales, three links, a continuous dose, missing outcomes, an intermediate, strata, weights, a hazard fit, an SDR fit, and blips with several levels, horizons and pre-node censoring. This is the witness for every sign, mask and map.
- Each family: a small change in each residual, put through the shipped fluctuation and projection, moves the fitted scores as `D B^-1` says, by finite differences on the shipped solver at a design with constant `v`. The mutation that drops a node's pull, or the `w` in the weighted fluctuation, must fail. A continuous dose shows no pull of the fluctuation, because its residual is the initial one.
- `deciding_df` equals an explicit row loop to 1e-10. Mutations: a piece dropped; `K` dropped on a blip; rows for clusters; weights dropped.
- The saturated projection on a binary modifier equals the two stratum contrasts in value. Its df and its label count are compared with those of `ate[S=1]` on the same rows, and the test records why they differ (one contrast column against two arm columns).

*Behaviour.*

- One thin and one dense coefficient in a fit: the dense width moves by less than 0.5% and the thin one by the exact factor.
- A level with one row: its own coefficient is withheld with a finite `psi`, the others keep their intervals. The thin rows all in one arm: the same. The share rule on both sides of 0.01.
- `K_e` just below and above 3 and 40. Labels just below and above 24 and 160, and the arm-total count binding alone.
- `contrast(c1 - c2)`, a curve point and a hand-built linear combination agree in SE, df and interval, on one split, 3 and 11, clustered and not. Using the smallest df of the inputs must fail.
- The joint test with a thin term reads the Hotelling reference. The dense test is unchanged.
- Bands are absent with their reason when a member is thin, present when all are dense, and `band_reference="t"` works unclustered.
- Zero-weight rows, a constant weight rescale, and a relabelling of clusters or a permutation of rows change nothing. One row in each cluster gives the unclustered curve times `((n - 1)/n)^(1/2) (n/(n - 1))^(1/2)`, that is, the same interval.
- Every arm, regime, policy and SNMM test passes untouched, apart from the renamed status. Jackknife, replicate and bootstrap variances of a projection are bit for bit today's.
- `save()` and `load()`, `summary()`, `to_frame()`, `assess()`, `score_check`, a truncation sweep and a refit on a mixed fit.

## 5. Study `projection-thin-cells` (registered)

**Laws.** New, and not those of the pilot. n = 2,000. `W ~ N(0, 1)`, `X ~ U(-1, 1)`. Treatment is randomized with probability 0.4 and the fits declare that mechanism, so a cell reads the estimator and not a propensity fitted
to a few rows. The thin feature `V` is set at random, never from the noise, so truths are exact. Outcome learners are `GLM`s that hold the truth. Five folds, one split.

- *Point*: `E[Y | A, W, V] = 0.5 W + A (0.8 + 0.6 V) + 0.5 V`, plus N(0, 1) and a cluster effect of SD 0.5. The binary law puts `0.4 W + A (0.3 + 0.3 V) - 0.2` on the logit scale, and its truths integrate over W by quadrature.
- *Longitudinal*: two nodes, `L2 = 0.5 W + 0.4 A1 + N(0, 1)`, `Y = 0.5 W + 0.5 L2 + A1 (0.7 + 0.5 V) + A2 (0.6 + 0.5 R) + N(0, 1)`. `V` is baseline and `R` is measured before `A2`. The MSM is on duration, V and their product over the regimens 00, 10 and 11.

| cell | estimator | units | thin rows | gated thin coefficients | kept fits |
| --- | --- | --- | --- | --- | --- |
| `rows_binary` | difference projection, binary | rows | 40 | V | 60,000 |
| `rows_weighted` | difference, lognormal weights with log SD 0.35 | rows | 60 | V | 60,000 |
| `packed` | difference | 200 clusters of 10 | 44, in five clusters (10, 10, 9, 8, 7) | V | 60,000 |
| `packed_ratio` | log-ratio projection, binary | the same | 60, in six whole clusters | V | 60,000 |
| `packed_msm` | MSM on A, V and A V | the same | 44 as above | V, A V | 60,000 |
| `packed_ltmle` | `LTMLE(msm=)` | the same | 80, in eight whole clusters | V, duration V | 60,000 |
| `packed_blip` | `BlipProjection` at node 2, feature R | the same | 44 as above | R | 60,000 |
| `blip_censored` | the same with 15% informative censoring at node 1, a fitted retention `GLM` | rows | 48 | R | 60,000 |
| `dense_*` | the point, MSM, LTMLE and blip fits | 50 clusters of 24 and 100 of 8 | V is Bernoulli(0.5) | coverage of all | 20,000 each |
| `rows_ratio` | log-ratio projection, binary | rows | 32, 60 | reported | 10,000 each |
| `labelled` | difference, continuous | rows, and 200 clusters | 12 | reported | 10,000 |
| `in_sample` | difference and MSM | 200 clusters | 24, 80, 200 | reported | 10,000 each |
| `estimated_g` | difference, a `GLM` propensity with V | rows | 24, 48 | reported | 10,000 each |
| `regimen_gap` | `LTMLE(msm=)` | rows | 12, split by the fewest followers of a regimen | reported | 10,000 |

**Gates.**

| gate | rule |
| --- | --- |
| thin coverage | the exact 99% interval lies in [0.94, 0.97], and in [0.94, 0.98] for `packed_ratio` |
| dense coverage | the same in [0.935, 0.965] |
| SE ratio, every gated coefficient | the 99% bootstrap interval of root-mean-square SE over SD lies in [0.93, 1.07] |
| control | on the same fits today's interval fails the thin coverage gate, with its interval wholly below 0.95: every `packed*` cell and `rows_binary` |
| dense width | the mean width of each dense coefficient, and of the intercept of each thin cell, is less than 0.5% above today's |
| kept | at most 1% of attempts are withheld or refused for an unnamed reason |

*Pilot readings.* Prototype code on the pilot's laws, or on the study's own binary law where marked (3,000 to 10,000 fits). They inform the design and license nothing.

| cell | pilot design | today: coverage, SE over SD | this rule |
| --- | --- | --- | --- |
| `rows_binary` | 40 rows, the study's law | 0.936, 0.987 | 0.947, 1.001 |
| `packed_ratio` | six whole clusters, the study's law | 0.892, 0.940 | 0.967, 1.025 |
| `rows_weighted` | 30 rows, log SD 0.5 | 0.949, 0.968 | 0.960, 1.000 |
| `packed` | five clusters (10, 8, 8, 8, 6) | 0.849, 0.889 | 0.951, 0.992 |
| `packed_msm` | the same, V and A V | 0.832, 0.874 and 0.842, 0.872 | 0.943, 0.993 and 0.953, 1.008 |
| `packed_ltmle` | eight whole clusters, V and duration V | 0.892, 0.945 and 0.897, 0.948 | 0.952, 1.022 and 0.955, 1.039 |
| `packed_blip` | five clusters | 0.852, 0.890 | 0.966, 1.034 |
| `blip_censored` | not piloted: the prototype holds no pre-node stage | - | - |

*Why `packed_ratio` has a wider upper bound.* The Wald interval of a log-ratio coefficient on few rows runs wide before any correction: today's reads 0.970 on 60 scattered rows and 0.978 on 32, with SE over SD at 1.01 in both. This row does not
cause that and cannot remove it, so the cell may read up to 0.98. `rows_ratio` reports the scattered readings (0.972 and 0.992 with this rule). Limit 4 states them.

**Size.** Pass probability of one gate, from the binomial ([passp.py](pilot/passp.py)):

| true coverage | 0.943 | 0.944 | 0.945 | 0.947 | 0.950 to 0.960 | 0.965 |
| --- | --- | --- | --- | --- | --- | --- |
| thin, 60,000 fits | 0.705 | 0.946 | 0.996 | above 0.9999 | above 0.9999 | 0.9999 |
| dense, 20,000 fits | 0.984 | 0.997 | 0.9996 | above 0.9999 | above 0.9999 to 0.955, 0.873 at 0.960 | - |

The ten thin gates miss with a sum of 0.04 if every true coverage is 0.945. With its bound of 0.98, `packed_ratio` passes with probability 0.99 or more for true coverages from 0.945 to 0.977. A control with true coverage 0.94 fails wholly below 0.95 with probability above 0.9999. A pilot reading of 3,000 fits has a standard error of 0.004, so it cannot size a gate near 0.945. So
before the declaration a sizing pilot on the implemented code runs 10,000 kept fits a gated cell on its own seed. The predictive misses of all gates, with the pilot's own error in them, must sum to at most 0.10. If not, a size grows to at most 200,000. A size may change, never a law, a gate or
the rule. A cell whose reading itself fails its gate stops the row for a diagnosis. The design test recomputes every figure, the SE-ratio gates included.

**Comparator.** None. No package known here gives a leverage-corrected curve for a targeted projection. The dense residual maker of section 4 is the independent check.

**Red reading, declared before the run.**

| red gate | reading |
| --- | --- |
| SE ratio low in one family only | that family's pull or map |
| SE ratio low in every packed cell | correlation within clusters |
| coverage low, SE ratio green | the df: several directions, or the skew of a binary outcome in `rows_binary` and `packed_ratio` |
| `blip_censored` only | the pre-node approximation of section 2. Those coefficients then take the label at every count below 40, and the docs say so |
| `packed_ltmle` only | empty regimen cells. Read `regimen_gap` |
| a dense width | the correction reaches coefficients that do not rest on the thin rows |
| a control passes | the study cannot see the defect, and the row stops |

**Cost.** 480,000 thin, 80,000 dense and about 130,000 reported fits. A point fit takes 0.03 CPU-seconds and a longitudinal one 0.1 to 0.13, so about 14 CPU-hours: four hours on one 4-core cloud runner. Results go to cleverly-tmle
`claude/x319-projection-thin`, checkpoints to plans `claude/x319-projection-thin-ckpt`.

**What it licenses.** Every supported projection row is unclustered: `T49`, `T50`, the MSM rows `G19`, `G20`, `G24.msm`, `G34.msm`, `G44.law_m`, `G46.tmle.binary_k5_msm`, `G60`, `G62.msm`, and the blip rows `G66`. They keep their `wald` kind, and an estimate they cover that
is at or above the label floor reads `supported`, as today. Their limits gain the study's thin readings where a cell matches the key. Clustered projections match no row and stay `experimental`, thin or not. The study's packed cells cover five, six or eight deciding clusters
of 200 equal ones and no other clustered design, so they add no row.

**Other studies.** `conditional-projection`, `projection-evidence`, `projection-compositions`, `projection-methods`, `blip-projection`, its ladder, the canonical point, stratified, longitudinal, cross-fitted and hazard MSM studies, the MSM kinds of `few-cluster-*`, and any more that a search for
`msm=`, `effect_modification=`, `ConditionalContrast` and `BlipProjection` in `tests/studies` adds. Their gated coefficients are dense, so the correction is `1 + O(p/n)` in variance: with p up to 8 and n of 2,000 or more, under 0.5% of an SE.
The implementation refits the first 200 replicates of each gated cell at the base and at the head and publishes the paired shift, in SE and in status. A cell whose status or label would change, or whose projected verdict fails, is classified for a rerun. The
others stand, with a row in `recorded-before.md`. The few-cluster cells (8 to 39 clusters) move most, because `d` can fall below `J - 2`, so their probe reads coverage too. They set `POINT_ESTIMAND_FLOORS`, which do not move in this row unless a probe projects a failed verdict.

## 6. Plots and assessment

No estimator, engine, target, option, estimand, support-key value or `KINDS` entry is added. One status is renamed. New private classes: `ScorePiece`, `DecidingDesign`. New field: `ParameterEstimate.deciding_df`.

| operation | answer |
| --- | --- |
| estimate and coefficient plots | unchanged code: they draw `ci`. A withheld coefficient draws as a point, as `test_plotting_result_matrix.py` holds for other withheld statuses, with a thin projection fit added |
| effect-curve plot, pointwise and band | supported: the pointwise interval takes each point's df, and the band is left out with its reason when a grid point is thin. New tests |
| influence-curve diagnostic plot | supported: it draws the corrected curve, as for the SNMM |
| joint heterogeneity test, score assessment, sieve and out-of-fold curve checks | the first two change as section 3 says. The curve checks read the point estimate and are unchanged |
| score check, truncation sweep, `diagnostics()` | supported: the offset keeps the solved equation, and a sweep recomputes the pieces. Tests in section 4 |
| omitted-variable bounds, marginal and missingness sensitivity | supported where they are today: each reads the reported curve and `effective_df`, so a zero-strength limit is the reported interval. A thin witness each |
| simulated confounding, refutation tests, negative controls | unchanged: they refit through the same path |
| refit and influence-curve bootstrap | the refit is unchanged. The multiplier draws read the corrected curve |
| cluster jackknife, replicate weights | unchanged, by the rule of section 1 |

## 7. Docs

- `docs/technical-reference/inference.md`: a new section "Leverage of a projection coefficient" with the pieces, the correction, its exactness, the df, the withholding and the five limits. "Clusters" and "Arm leverage correction" point to it.
- `conditional-effects.md`, `msm-projections.md`, `blip-projections.md`, `longitudinal-tmle.md`: a short "Thin features" paragraph each, and what to do: merge levels, drop the feature, or cross-fit. `structural-dynamic-effects.md`: the renamed status, and that its correction is the equal-weight case.
- `scope-and-refusals.md`, the status table, the glossary, and docstrings of `EffectModification`, `MSM`, `BlipProjection`, `ConditionalEffectCurve` and `ParameterEstimate`.
- `docs/roadmap.md`: F28 (estimates that fewer than three rows or clusters decide) and F44 (the floors now also read projection coefficients).
- A method-evidence page for the study, the validation grid, the evidence index, `recorded-before.md` and release notes.
- The page of any tutorial whose projection interval moves by more than its printed digits.

## 8. Order of work

1. X318 in main, or its branch `claude/project-thread-hp3eyb` as the base. Its study passed all 74 gates at `f82cf47f`. X313 is not a dependency.
2. The module with its exact tests. Then the point families, the longitudinal ones and the blips, each with its curve and pull witnesses. Then df, statuses and labels, then contrasts, curves, tests and bands.
3. The base-against-head probes of the other studies. Implementation review.
4. Sizing pilot, declaration, design review, run, registration. Docs review and PR.

## 9. Open questions

1. *Should a clustered projection with a passing packed cell gain a support row?* Recommended: no. One cluster design does not license a key that says nothing of cluster counts.
2. *Should the unclustered SNMM read the design df and this correction too?* It is the same defect class: its docs give 0.93 for a binary outcome near the floor, and its correction is partial with unequal weights. Recommended: yes, as its own row opened when this one lands,
   because `snmm-near-floor` gates today's rule and would need a rerun.
