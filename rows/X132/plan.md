# X132 plan, Part A: inverse-weight calibration and tested balance for `point` fits

Rev 2, 2026-12-03

Code anchors are at cleverly-tmle `475340fe` (main). Scope: `rows/X132/scope.md` (the authority for
what ships), split reviews `rows/X130/split-review.md` to `split-review-4.md`, survey
`rows/X130/survey.md` (tool T4, source L7, sec. 4.3). Part A covers the `point` family: the
treatment, missingness and intermediate mechanisms of `TMLE` (every configuration: cross-fitted, in
sample, repeated, CV-TMLE), `CTMLE` and `DRTMLE`. Parts B and C get later revisions of this file
(section "Later parts").

Plan-time prototypes (numpy and scikit-learn, not the engine) produced the numbers marked
"prototype" below. Pilot P0 (section 5) re-measures each of them through the engine before the
study is declared. The scripts are in `rows/X132/prototype/` (outputs not kept; P0 re-measures) (`sim_var.py`, `sim_cf.py`,
`law.py`, `proto.py`, `bal.py`, `bal2.py`, `passprob.py`); the implementer copies them into
P0's study module, and nothing in this plan depends on them surviving.

## 0. Sources read

| source | locator (published version) | what it gives this part |
| --- | --- | --- |
| van der Laan L., Lin, Carone and Luedtke, "Stabilized inverse probability weighting via isotonic calibration", *Proceedings of the 4th Conference on Causal Learning and Reasoning*, PMLR 275:1-35, 2025; read first-hand as arXiv 2411.06342v3, whose first page carries the PMLR header, so the numbering is the published one | sec. 2.2, first display and the sentence after it | definition: an inverse weight `1/pi_n(a0 \| ·)` is perfectly calibrated for covariate balance when `∫ (h ∘ pi_n)(a0 \| w) (pi_0(a0 \| w) / pi_n(a0 \| w) − 1) dP0(w) = 0` for every `h` in `L2(P0)`, which holds iff `pi_n(a0 \| W) = gamma_0(W, pi_n)` almost surely, with `gamma_0(w, pi) = E0[pi_0(a0 \| W) \| pi(a0 \| W) = pi(a0 \| w)]`. That is ordinary calibration of the score, so the null is not new |
| same | sec. 2.2, eq. (1) | `CAL(pi^{-1}) = ∫ (gamma_0(w, pi) / pi(a0 \| w) − 1)^2 dP0(w)`, the chi-square calibration error, printed here as a descriptive size (section 2.6) |
| same | sec. 2.2, eq. (2) and the paragraph after it | the `l2` calibration error `∫ (gamma_0 − pi)^2 dP0` of the propensity, and the remark that a propensity well calibrated under (2) may not give calibrated inverse weights because (2) is insensitive where overlap is limited. The remark is about (2), not about the package's logistic calibration slope (split review M3). This plan does not cite it for the slope; section 2.5 argues the slope's blind spot from the slope's own score equations |
| same | sec. 2.2 ("for each `a0`"), sec. 3.1 conditions C1-C4 and Theorem 1 | calibration is defined per treatment level and, under cross-fitting, per fold-specific estimator (`(1/J) Σ_j CAL(alpha*_{n,j})`). Theorem 1 is a rate for the IC-IPW estimator, which this part does not ship (it would replace the user's weights; survey sec. 4.3) |
| `rows/X131/plan.md` rev 8, sec. 2.2-2.3 (sibling, implemented) | the null of a calibration test on estimated nuisances; the null-centred Wald with merged low groups | the convention adopted here: the null is the fitted functions' calibration, an efficient correct parametric fit makes the test conservative, the study reads size on oracle nuisances too |
| this plan's own derivations | sections 2.2-2.8 | the per-arm binned moment, its null variance with clusters and weights, the merge rule, the cross-fitting argument, the noncentrality comparison with the slope and with an unweighted residual, the delta-method interval of the weighted SMD |

Not cited because not read: Hosmer-Lemeshow, Cochran's expected-count rule, Moore and Spruill on
random cells, Vovk and Wang on merging p-values. Where the plan needs what those papers say, it
argues it directly or measures it in P0.

## 1. Scope

### 1.1 What ships (one cleverly-tmle PR)

1. **Inverse-weight calibration**, a new module `src/cleverly/validation/_weight_calibration.py`.
   For each mechanism level the clever covariate divides by, the binned moments
   `M_g = Σ_i w_i (1{A_i = a}/s_i − 1) 1{s_i ∈ group g}` of the unclipped out-of-fold score
   `s_i = pi_hat(a | W_i)`, a null-centred Wald chi-square with the fit's clusters and weights, and
   the binned chi-square calibration error (eq. (1)) as a descriptive size. Members (section 2.1):
   - `propensity[<arm>]`: every arm of a binary or categorical treatment (two members for a binary
     treatment, `K` for `K` arms);
   - `missingness`: `P(Delta = 1 | A, W)` at each row's own arm, observed level only;
   - `treatment_observation`: `P(Delta_A = 1 | W)` on a fit with a declared missing treatment;
   - `intermediate[<z>]`: `P(Z = z | A, W)` at each row's own arm, for each targeted level `z`.
2. **One Bonferroni family** with X130 Part A's calibration slopes. Every tested inverse-weight
   member joins `NuisanceDiagnostics`' calibration family, so the slope's critical value
   (`nuisance.py:339`) now reads the total count. A binary fit with an outcome model goes from 2
   tested models (z = 2.2414) to 4 (z = 2.4977); with a missingness model, from 3 (2.3940) to 6
   (2.6383). The release notes say so (section 7).
3. **Surfaces.** `diagnostics.nuisance_models()` gains the reading (`NuisanceDiagnostics.weight_calibration`)
   and its findings; `diagnostics.learners()`' `calibration` check reads the joined family; a
   standalone `cleverly.validation.inverse_weight_calibration(result)` returns the same object and
   raises where the reading is refused.
4. **Tested balance.** `covariate_balance` on a point fit gains, for each row, a simultaneous
   interval for the weighted SMD (delta method, section 2.7), one Bonferroni family over the rows
   of the call, and declared balance functions `functions=` that add rows. The SMD table keeps its
   reach (`sensitivity/balance.py:438-755`); on a fit the intervals do not cover, the interval
   columns are empty and the table carries the reason as a note (section 1.2).
5. **Defect fixed along the way.** `_at_realised_treatment` (`nuisance.py:918-937`) reads arm 0's
   column for every row outside arms 0 and 1 of a `K`-armed fit (its own comment says so). The
   missingness and intermediate reports switch to the realised-arm accessor
   (`NuisanceEstimates.missingness_at_realised_arm`, `_nuisance.py:992-1019`, and its intermediate
   twin added here), and the new test reads the same accessor. The `not data.has_arms` branch of
   `_at_realised_treatment` stays: on a `policies=` fit column 0 is already the row's own dose
   (`nuisance.py:925-927`). Both accessors return NaN, not 0, at a row whose treatment matches no
   arm (an unrecorded treatment; `_nuisance.py:1014-1019` leaves 0 today), and every member that
   reads a realised arm applies the recorded-treatment mask, so no unrecorded row reaches the
   contradiction rule of 2.2. No registered study reads a
   `K`-armed missingness or intermediate slope (the implementer confirms with a grep of
   `tests/studies` before the PR and states the result in the PR body).
6. **Study regeneration in this row.** The calibration-slope-warning property study reads the
   slope findings, whose critical value now uses the joined family, and computes its `covered`
   column from `len(report._calibration_tested)` (`tests/studies/calibration_slope_warning.py:364`,
   `:381-383`). `read()` moves to `report._family_size` (section 3), and the `warning_rate` and
   `power` cells are regenerated in the X132 PR (section 5.4). The primary accuracy rows use
   1.959964 and do not move.

### 1.2 Refusals and omissions

A refusal raises from the standalone function; `nuisance_models()` and `covariate_balance` keep
running and carry the same record's text as an omission or note. The records live in
`src/cleverly/validation/_weight_refusals.py`, beside `_learner_refusals.py`, so a raise, a note and
the docs quote one text.

| fit | code | condition (exact text) | alternative |
| --- | --- | --- | --- |
| `AdaptiveIPTW` (point), `SequentialIPW` (longitudinal `ipw`), the SNMM (`structural`) | `API_REDIRECTION` | "{what} refuses a {method} fit: the inverse-weight calibration and the balance intervals cover TMLE estimators only, because they read the weights a targeted estimator's clever covariate divides by, and no new tool extends a non-TMLE estimator." | the X130 redirect for the method (`_learner_refusals.py:33-39`): "Fit the same estimand with TMLE.", "Fit the regimen with LTMLE, SDR or IPSI.", "Fit the static levels and contrasts with LTMLE or SDR." |
| sequential g-computation, parametric g-formula | `INVALID_DECLARATION` (kept: `_refuse_sequential`, `balance.py:757-773`, fires first) | "{what} reads a fit's treatment model; a g-computation or parametric g-formula fit estimates none." | none needed |
| `LTMLE`, `SurvivalCTMLE`, `SurvivalDRTMLE`, `SDR`, `IPSI` | `IMPLEMENTATION_GAP`, roadmap X132 | "{what} refuses a longitudinal fit: the per-node inverse weights and their cumulative product are Part B of X132." | "Read the per-node treatment and censoring models with diagnostics.nuisance_models(), and the untested balance with covariate_balance()." |
| `mediation`, `continuous_survival`, `continuous_longitudinal`, `augmented_trial`, `effect_modification` (EP and the projections), `blip`, `exposure_ranking` | `IMPLEMENTATION_GAP`, roadmap X132 | "{what} refuses a {family} fit: the inverse-weight calibration of this family is Part C of X132." | "Read the out-of-fold nuisance fits with diagnostics.nuisance_models()." |
| a point fit with a sampling design (two-phase, case-control) | `IMPLEMENTATION_GAP`, roadmap X132 | "{what} refuses a fit with a sampling design (two-phase or case-control): the test's null variance treats each row's treatment as a draw from its fitted score, which sampling on the outcome breaks, and no design-weighted form is built. Part C of X132 decides it." | "Read the out-of-fold nuisance fits with diagnostics.nuisance_models()." |
| a point fit with a replicate-weight design (X2) | `IMPLEMENTATION_GAP`, roadmap X132 | "{what} refuses a replicate-weight design: the design states its variance through replicate weights, and the replicate form of the test is not built. Part C of X132 decides it." | same as above |
| a point fit of a continuous treatment, alone or in a vector (shift, MTP, dose policy, classifier ratio) | `API_REDIRECTION` | "{what} reads the probability of a treatment arm, and a continuous treatment has none: its weight is a density ratio." | "Run diagnostics.learners(checks=(\"ratio_balance\",)) on a fit that declares a policy; it tests the ratio's balance identity." |
| `DoseResponseTMLE` (`dose_response`) | `INVALID_DECLARATION` | "{what} reads the probability of a treatment arm, and a dose-response fit has a continuous treatment." | none needed |
| a direct `riesz_tmle` fit (no treatment mechanism) | `API_REDIRECTION` | "{what} reads a fitted treatment mechanism, and a direct riesz_tmle fit learns its representer without one." | "Read the representer's held-out balance with diagnostics.nuisance_models().representer_frame()." |

`{what}` is `inverse_weight_calibration()` on a raise, "the inverse-weight calibration" in
`nuisance_models()`, and "the balance intervals" in `covariate_balance`.

Per-member omissions (a member is reported with its reason and is not in the family):

| state | reason constant and text |
| --- | --- |
| a fitted mechanism read in sample (`folds.is_single`) | `IW_IN_SAMPLE`: "the score was fitted on the rows it is read on, so its residuals are shrunk toward the labels" |
| a collaborative C-TMLE working mechanism (every strategy but `derivative`), and the per-arm outcome-adaptive design's missingness factor | `IW_SELECTED`: "the mechanism was selected on these rows, and no level guarantee covers a selected mechanism; its numbers are descriptive". The numbers are computed and printed; no finding, as the slope today (`nuisance.py:744-762`) |
| fewer than 40 clusters | `IW_FEW_CLUSTERS`: "fewer than 40 clusters: the within-cluster term of the variance is not estimated well enough for the chi-square reference" |
| no group reaches the expected-count floor | `IW_TOO_FEW`: "too few expected rows of the level, or of its complement, to form one group" |
| the null covariance is not positive semidefinite (clustered fits only) | `IW_NOT_PSD`: "the within-cluster covariance under the null is not positive semidefinite". Unlike the rows above, this state reads the labels, so the member stays counted in the family (2.8): it is reported as tested, with no finding and this reason |
| no treatment mechanism fitted (natural course) | the propensity members are absent with the existing `nuisance.fits_treatment` fact; missingness is still tested |

A declared mechanism (`treatment_probabilities=`, `KnownPropensity`, `_nuisance.py:328`) is tested
on every fit, cross-fitted or not, because nothing was fitted; its reading says it tests the
declaration against the observed treatment.

### 1.3 Out of scope

- Recalibration of the user's weights (IC-IPW, isotonic, Platt): an estimator change (survey sec.
  4.3, D1). Never.
- A verdict of adequacy. `passed` is `False` or `None`, never `True` (decision 2026-12-02).
- Risk against baselines and the held-out Riesz loss (scope, "Not carried").
- C-TMLE0's partner mechanism `g+` (`treatment_partner`, `_nuisance.py:753-757`): it builds the
  derivative columns and is not an inverse weight of the clever covariate. The full-`W` response
  model `tilt_missingness` (`_nuisance.py:766-773`) is read by no targeting code. Neither is tested.
- `balance_over_time` intervals: Part B on longitudinal fits, Part C on continuous-time survival
  fits (`balance_over_time` serves both through `_over_time`, `balance.py:796-801`).

## 2. Theory

### 2.1 The tested moment and its null

Fix one mechanism level: arm `a` of the treatment (indicator `D_i = 1{A_i = a}`, score
`s_i = pi_hat(a | W_i)`), the observed level of a response mechanism (`D_i = Delta_i`,
`s_i = m_hat(A_i, W_i)` read at the row's own arm), or a targeted intermediate level
(`D_i = 1{Z_i = z}`, `s_i = P_hat(Z = z | A_i, W_i)`). For a group `g` of score values,

`m_g(s) = E[(D/s − 1) 1{s(W) ∈ g}] = E[(pi_0/s − 1) 1{s ∈ g}] = E[(gamma_0(W, s)/s − 1) 1{s ∈ g}]`

by iterated expectation, first over `D | W`, then over `W | s(W)`. Taking `h = 1{· ∈ g}` in the
sec. 2.2 definition, `m_g(s) = 0` for every group whenever `s` is calibrated, so the binned
moments test a necessary condition of the source's calibration, on groups. Two consequences the
docs state:

- The null is calibration, not correctness. A score that is a coarsening of the propensity
  (`s = E[pi_0 | partition]`) has every `m_g = 0`. Section 4 holds an exact-law witness of this.
- One member per level. Calibration is defined per level `a0` (sec. 2.2). For a binary treatment
  the two arms' members test the same null (`pi_hat(0) = 1 − pi_hat(1)`) with different weights
  inside each group: arm 1 weighs residuals by `1/s`, arm 0 by `1/(1 − s)`. They are not
  duplicates: on law L1 (section 5) the prototype rejected arm 1 in 93% of fits and arm 0 in 62%,
  because arm 1's weights are large in the low tail and arm 0's in the high tail. Both enter the
  family. Testing them stacked in one `2G`-vector was rejected: in narrow groups the two moments are
  nearly collinear (their within-group correlation tends to −1 as the score's spread in the group
  shrinks), so the joint covariance is near singular and the degrees of freedom would depend on a
  rank threshold.

Groups are pooled over folds: `M_g` sums the rows of every fold, each read at its own fold's
score. The per-fold nulls of sec. 3.1 imply the pooled one, and a misspecified learner is
miscalibrated the same way in every fold, which pooling accumulates and a fold-by-group split
(`V G` degrees of freedom) would dilute. The cost, that opposite miscalibrations in two folds can
cancel, is printed under "cannot show".

### 2.2 Groups

- **Start:** ten equal-count bins of the score over the rows read (`_CALIBRATION_BINS`,
  `nuisance.py:95`), edges at the score's empirical deciles, each bin right-closed. Ten is the
  resolution at which the lowest bin isolates the lowest-decile tail, where the inverse weights are
  largest, and is what the existing calibration table prints.
- **Ties never split:** a bin is a set of score values, so the moment is a function `h(s)` as the
  definition requires. Edges are taken on the distinct quantile values; duplicate edges collapse and
  empty bins drop. A constant score gives one group and one degree of freedom (calibration in the
  large).
- **Merge to an expected-count floor.** Walk the bins from the lowest score up, accumulating the
  effective expected counts of the level and of its complement,
  `E_g = (Σ_g w s)^2 / Σ_g w^2 s` and `Ē_g = (Σ_g w (1 − s))^2 / Σ_g w^2 (1 − s)` (with unit weights,
  `Σ s` and `Σ (1 − s)`); close a group when both reach the floor `f`; a final short group joins the
  group below it. The rule reads the scores and weights only, never the labels, so the groups are a
  function of the fitted score and the conditional argument of 2.4 holds with them. The floor is
  provisional `f = 10`; P0 chooses between 5 and 10 by the rule in section 5.2. Prototype (equal-count
  bins at `pi = 0.05`, ten bins, 20,000 draws, rejection at 0.05): with expected count 5 per bin the
  null-variance Wald read 0.055; with 10, 0.055; the empirical-variance form read 0.301 and 0.158
  (2.3).
- **Rows at a score of 0 or 1** are removed from the Wald and counted. Under the null a row at
  `s = 0` cannot have `D = 1`, and a row at `s = 1` cannot have `D = 0`; one such row falsifies the
  null with certainty, and the member reports a finding with `p = 0` and the row count
  ("the score is 0 at 3 rows that received arm 1"). The library clips predictions to `[0, 1]`
  (`_nuisance.py:2939-2957`), so a tree learner can produce exact 0 and 1.

### 2.3 The variance: null-centred, with clusters and weights

Conditional on the fitted score (2.4), under the null `D_i | s_i ~ Bernoulli(s_i)` for each row,
so `Var(D_i/s_i − 1 | s_i) = (1 − s_i)/s_i`, and

`V = Σ_i w_i^2 (1 − s_i)/s_i e_i e_iᵀ + Σ_c Σ_{i ≠ k ∈ c} w_i w_k x_i x_k e_i e_kᵀ`,

with `x_i = D_i/s_i − 1` and `e_i` the indicator vector of row `i`'s group. The first term is the
exact null variance of independent rows (diagonal, since groups are disjoint). The second is the
empirical within-cluster cross-product, unbiased for the within-cluster covariance under the null
because each `x_i` has mean zero there; it is absent without clusters. This is the cluster sandwich
of the moment with each row's own square replaced by its null expectation (the score form, as
X131's null-centred Wald).

Why not the empirical sandwich (`Σ_c (Σ_{i∈c} w_i x_i e_i)(·)ᵀ`, the form of X130 Part B's
`moment_means`, `_density_checks.py:655-687`): in a low-score group nearly every row has
`x_i = −1` and the variance is carried by the few rows with `D = 1`, so the empirical form estimates
it by their observed count, which is Neyman's chi-square against Pearson's. It over-rejects exactly
in the strata this test is for: 0.301, 0.158, 0.100 and 0.072 at expected counts 5, 10, 20 and 40
per bin, against 0.055, 0.055, 0.051 and 0.052 for the null form (prototype above).

Weights. The diagonal term is exact under the stronger null `s = pi_0` whatever the weights. Under
calibration alone with weights, its error is `E[w^2 (pi_0 − s) | s](1 − 2s)/s^2`, which vanishes when
`w` carries no information about `pi_0 − s` given `s`; the docs state the condition and cell S4
measures size on a weighted law.

Rank and degrees of freedom. Unclustered, `V` is diagonal and positive on every group with a score
below 1, so `r = G`. Clustered, `V` is symmetric; eigenvalues below `1e-10` times the largest are
dropped, and any eigenvalue below `−1e-10` times the largest gives `IW_NOT_PSD`. `W = Mᵀ V^+ M` on
`r` degrees of freedom; `p = P(chi2_r > W)`. Below 40 clusters the member is omitted
(`IW_FEW_CLUSTERS`): 40 is the package's floor for an unmeasured few-cluster regime, and the
within-cluster term has at most `C − 1` effective degrees of freedom.

### 2.4 Asymptotics under cross-fitting, and what the null is when the score is estimated

Write `T = n^{-1/2} M` and `pi_hat_k` for fold `k`'s score. Conditional on fold `k`'s training rows
`D_{-k}`, the rows of fold `k` are independent of `pi_hat_k`, so fold `k`'s contribution is a sum of
independent terms with mean `n_k m_g(pi_hat_k)` and variance `n_k E[(1 − s)/s 1_g]` under the null.
If each `pi_hat_k` converges in `L2` to a limit `pi_bar` bounded away from 0 and 1 on the rows read,
then `x(·; pi_hat_k) − x(·; pi_bar) → 0` in `L2` and the usual cross-fitting step (conditional
Chebyshev, no Donsker condition) gives `T − n^{1/2} m̄_n → N(0, Σ)` with
`m̄_n = Σ_k (n_k/n) m(pi_hat_k)` and `Σ` the null variance at `pi_bar`, which `V/n` estimates
consistently. The quantile edges converge to the deciles of `pi_bar`; the indicator of a fixed-score
interval class is VC, so random edges that converge change `T` by `o_p(1)` when `pi_bar` has no
atom at a limiting edge; with atoms the tie rule makes each group a union of atoms, a fixed set.
The merge rule reads expected counts, which converge, so the merged partition converges too.

So the test reads the calibration of the scores the fit used, which is what the clever covariate
divided by. One exception: `DRTMLE` with its default guard set (`drtmle.py:777`) includes `"Q"`,
which fluctuates `g` (equation (9), `drtmle.py:234-237`). There the stored `nuisance.propensity` is
the initial out-of-fold fit (identical to `TMLE`'s on the same folds and learner), and the member
and the balance table read that initial mechanism, the user's learner, which the guard then
fluctuates. That is the right object for a learner tool, and the docs say so. As X131 rev 8 sec. 2.2 found for curves, an estimated score is never exactly calibrated:
`m̄_n = O_p(n^{-1/2})` for a correctly specified root-`n` fit, so the false-alarm rate on a correct
learner is not the nominal level. Its direction is known for an efficient fit in a correctly
specified parametric model `{pi_theta}`: `E_theta[x(O; theta)] = 0` for every `theta`, so
`∇_theta E[x] = −E[x · score]` and, because the fold average of `theta_hat_k − theta_0` is the
full-sample mean of the influence function to first order, `M/n ≈ (P_n − P)(x − Π[x | score])`, whose
variance is at most the null variance the Wald uses. The test is then conservative. Prototype
(cross-fitted unpenalized logistic on the true covariates, ten bins, rejection at 0.05): 0.037 at
`n = 1000`, 0.024 at `n = 4000`.

Two learners move it the other way, and the docs quote both:

- A correct parametric learner with many covariates relative to `n`. Its out-of-fold predictions
  are noisier than the law, so the fitted weights really are miscalibrated (too extreme), and the
  test says so; the rate rises with `p/n`. This is a true statement about the fitted weights, the
  same effect the slope's docstring names (`nuisance.py:30-31`). On the declared law LH (`n = 2000`,
  ten folds, 2 informative and 16 null covariates) review 1 measured 0.053 for `propensity[1]` at
  0.05 and 0.030 for any member under the shipped rule (300 draws, `rows/X132/review1/lh.py`). P0
  and cell C3 measure LH's rate at the member level and under the shipped rule, and the docs quote
  the study's measurement.
- An adaptive learner slower than `n^{-1/2}`: `m̄_n` exceeds the noise at large `n`, and the finding is
  a true statement about the weights at that size.

Because a conservative learned fit can hide the test's own over-rejection, the study reads size on
oracle scores (cells S1-S4), where the null holds exactly and the only approximation is the
chi-square.

### 2.5 Power, and why the slope cannot replace it

**The slope is blind to a misspecified logistic learner at any n.** The calibration slope recalibrates
`D` on `(fold indicators, logit s)`. For a logistic maximum-likelihood limit `pi_bar = expit(beta_barᵀ W)`
with an intercept, the score equations give `E[(pi_0 − pi_bar) W] = 0`, so
`E[(pi_0 − pi_bar)(1, logit pi_bar)] = 0`: the recalibration's score vanishes at intercept 0 and slope
1, and the population slope is exactly 1 however wrong the model is (the slope's docstring says the
same, `nuisance.py:28-30`). Its power against such a learner tends to its level. The prototype on law
L1 (an omitted interaction, weak overlap) measured the population slope at 1.000 and the slope rule's
warning rate at 0 in 400 fits at `n = 1000` and 300 at `n = 2000`.

**The binned moment is not.** Its noncentrality is `λ = n Σ_g m_g^2 / v_g` with
`v_g = E[(1 − s)/s 1_g]`, positive whenever any group's `E[(pi_0/s − 1) 1_g] ≠ 0`. A logistic limit
is calibrated in the large but generally not on groups. On L1 the lowest decile carries
`m_g / sqrt(v_g) = 0.18` per `sqrt(n)` for arm 1, and `λ/n = 0.041` for arm 1 against 0.023 for
arm 0 (prototype, population fit on 400,000 rows).

**What the inverse scale adds over an unweighted residual on the same groups.** By Cauchy-Schwarz,
in each group

- the inverse-weight member's noncentrality `n (E[(pi_0 − s)/s 1_g])^2 / E[(1 − s)/s 1_g]` and
- an unweighted residual's `n (E[(pi_0 − s) 1_g])^2 / E[s(1 − s) 1_g]` (a Hosmer-Lemeshow-type form)

are both at most `n E[(pi_0 − s)^2 / (s(1 − s)) 1_g]`. The inverse-weight member reaches the bound
when `pi_0 − s` is proportional to `1 − s` in the group (a constant absolute error at small scores);
the unweighted residual reaches it when `pi_0 − s` is proportional to `s(1 − s)` (a constant error on
the logit scale). An omitted interaction puts a floor under the true propensity where the fitted
score goes to 0: the absolute error is roughly constant while the logit error grows, which is the
first case. Prototype on L1 at `n = 1000`, family level `0.05/4`: arm 1 rejected in 93% of fits, the
unweighted residual in 64%, the slope in 0%.

So the two readings answer different questions and both stay in the family: the slope detects
dispersion on the logit scale (its study's tempered learners), the inverse-weight member detects
miscalibration on groups, weighted where the clever covariate's weights are large.

### 2.6 The descriptive size, eq. (1)

`CAL_hat = Σ_g (n_g / n) r̄_g^2`, with `r̄_g` the weighted mean of `D/s − 1` in group `g`. Its
expectation is `Σ_g p_g (E[gamma_0/s − 1 | g])^2 + (1/n) Σ_g E[V_g]/n_g`: a coarsening of eq. (1),
which by Jensen is at most `CAL(s^{-1})`, plus noise. The member prints `CAL_hat` beside its null
expectation `CAL_null = (1/n) Σ_g V_g / n_g`, so a reader compares the two; neither is tested. With
clusters `V_g` is the diagonal of 2.3's `V`.

### 2.7 Tested balance: the interval of the weighted SMD

`covariate_balance` prints, for contrast `(G, R)` (group and rest indicators), covariate `X` and the
fit's weights `omega_i` (base weight over the probability of the row's own arm for the ATE; the
tilted weights for the ATT or ATC, `balance.py:670-707`), the Hajek means
`mu_G = Σ omega G X / Σ omega G`, `mu_R` likewise, and `SMD = (mu_G − mu_R)/s_X`, with `s_X` the
square root of the mean of the spread arms' base-weighted variances before weighting
(`balance.py:708-716`). The new interval is for this number. Its influence curve, by the delta
method on a fixed-dimension stack of means (a natural extension):

- `phi_G,i = n omega_i G_i (X_i − mu_G) / Σ omega G`, `phi_R` likewise;
- for each spread arm `b`, `psi_b,i = n w_i B_i ((X_i − m_b)^2 − v_b) / Σ w B`, and
  `IF_s = (1/(2 s_X)) (1/|S|) Σ_b psi_b`;
- `IF_SMD = (phi_G − phi_R)/s_X − SMD · IF_s / s_X`;
- `se = sqrt(influence_variance(IF_SMD, cluster))` with the fit's clusters
  (`inference/cluster.py:136-169`, which already returns the variance of the estimator: `var/n`
  unclustered, `C var(cluster sums)/n^2` clustered; no further division by `n`).

The identity behind it: `mu_G − X̄ = P_n[(G/s − 1)(X − X̄)] / P_n[G/s]` for the ATE, so each row is
a smooth function of the scope's moments `P_n[(1{A = a}/pi_hat − 1) h]` with `h` the centred
covariate and `h = 1`; the interval reads the number the table prints instead of a second number
beside it. The table builds its weights from the score clipped to the fit's bounds
(`propensity.truncate(limits)`, `balance.py:636-645`), so the interval is for the printed, clipped
SMD. Where no row is clipped, under the null `pi_hat = pi_0` both Hajek means converge to `E[X]` and
the SMD to 0, so an interval that excludes 0 is a finding against the null on that covariate. Where
the bound moves rows, the clipped SMD's target is not 0 even under a correct score (the identity of
2.10), and a finding may come from the bound rather than the learner. Review 1 measured the size of
that shift at the automatic bound (0.0147 at `n = 2000`): 0.23% of rows clipped and bias/SE 0.007 to
0.011 on L0, 1.11% and 0.10 to 0.13 on L1 (`rows/X132/review1/clip.py`); under a fixed user bound it
grows like `sqrt(n)`. So on a fit whose bound moves any row the balance note prints the clipped share
and the sentence "The weights are clipped to [l, u] for x% of rows; under a correct score the clipped
weights do not balance exactly, so a finding here can come from the bound." Computing the interval on
unclipped weights instead was rejected: it would put an interval on a number the table does not
print. That null is stronger than
calibration (2.1): a calibrated score need not balance a covariate it is not a function of, and a
correct score balances every covariate. The `IF_s` term vanishes at `SMD = 0`; section 4 holds a
nonzero witness for it.

The interval is the conditional one, given the fitted score; the cross-fitting argument of 2.4
applies with `phi` in place of `x`. Intervals appear on out-of-fold and declared mechanisms only.
In sample (`cross_fit=False` with a fitted mechanism) the columns are empty with
`IW_IN_SAMPLE`'s text; on a collaborative C-TMLE working mechanism with `IW_SELECTED`'s, adding that
the working mechanism is not meant to balance the covariates it left out; on a direct Riesz fit with
the redirect of 1.2.

Family: every row with a finite spread and standard error in the call, declared functions included;
the interval is `SMD ± z_{1 − 0.05/(2m)} se`, printed with its level (for example "99.2%" at `m = 6`).
This family is the call's own, separate from the calibration family of 2.8: a family has to be fixed
by one call's output, and a user who calls `covariate_balance` alone gets a complete one.

Power is low where the weights are extreme, which is where 2.5's test has it: on L1 the misspecified
logistic gives a weighted SMD of −0.38 on `W1`, with `sqrt(n) se = 11.8`, so `z = −1.4` at
`n = 2000` (prototype). The docs say so, and the balance-detection cell uses a law with moderate
overlap (L2).

**Default and declared functions.** The default rows are the table's own covariates
(`_covariate_columns`, `balance.py:284`: the adjustment set, one row per categorical level).
`functions=` takes a mapping of name to a callable of the covariate frame returning one finite value
per row; each becomes a row standardized by its own pooled spread, in every contrast. The callable
receives a dataframe of the adjustment columns under their declared names (`data.covariate_names`'
source columns, before one-hot encoding), over all rows; the recorded-treatment mask is applied after
the call. It must return one finite value per row, else `ValueError` naming the function. On a fit
over time `functions=` raises `ValueError`, as `estimand=` does (`balance.py:605-609`). On a fit
whose intervals are not covered (1.2, the notes above) the declared rows are added with their SMDs
and empty interval columns. No squares or interactions are added by default: the SMD table's rows
are the covariates, and the inverse-weight member already tests every function of the score.

### 2.8 The family

`CALIBRATION_FAMILY_ALPHA = 0.05` (`nuisance.py:165`) is split over `m = m_slope + m_IW`, where
`m_slope = len(_calibration_tested)` (`nuisance.py:764-786`, unchanged) and `m_IW` counts the members
in 1.1 item 1 whose label-free eligibility holds: out of fold or declared, not a collaborative
working mechanism, at least 40 clusters when clustered, and at least one group formed. The count
never reads the labels, so no member's critical value depends on another member's data; a member
that turns out `IW_NOT_PSD` stays counted, with no finding. A slope finding uses `z_{1−α/(2m)}`; an
inverse-weight finding needs `p < α/m`. The family mixes a normal interval and a chi-square p-value;
Bonferroni needs only each member's own validity, so that is valid. On an in-sample fit
`m_slope = 0` and only declared mechanisms are tested.

### 2.9 Repeated cross-fitting

The reading uses the first draw (`result.nuisance`, `estimators/base.py:645-653`), as
`NuisanceDiagnostics` and `covariate_balance` do (`balance.py:636`), and prints `n_repeats`. The
alternatives were rejected on merit. Pooling the draws averages moments whose rows share one label
under different scores; the per-draw nulls do not fix `E[D | s_1, ..., s_R]`, so the null variance
of 2.3 is lost and only the empirical form, with the small-count failure of 2.3, remains. One member
per draw multiplies the family by `R` for draws that share their data. A choice among draws by their
statistics would be data-adaptive. The first draw is fixed before the data are seen and is a valid
test of the scores that draw's estimate used.

### 2.10 Clipped fits

The stored mechanisms are untruncated (`_nuisance.py:179-186`, `:717-735`), and the test reads them.
A bound moves the identity: a row with `s < l` divides by `l`, and under calibration of `s`,
`E[D/l − 1 | s] = s/l − 1 ≠ 0`, so testing the clipped weight would flag the clip, not the learner.
Each member prints the bound the estimator applied (`config.g_bounds` for the propensity,
`config.missingness_bound` for the response and intermediate mechanisms, `estimators/base.py:156-158`),
the share of rows it moved (`Propensity.truncate(bounds).fraction`, `_nuisance.py:162-176`, or the
share below the response bound), and per group the share moved, with the sentence "The estimator
divided by the score clipped to [l, u]; this test reads the unclipped score, so in the groups the
bound moves, the weights the estimator used are not the ones tested."

### 2.11 The linear-remainder check

Neither new interval has the linear-remainder form. That form arises when an estimator targets a
population functional, fits a reduced regression on an estimated index, and treats conditioning on
`(index_n, index_0)` as harmless. Here the target is defined on the fitted score itself: the group
moments are `m_g(pi_hat)` and the SMD is the weighted SMD under the fitted weights, both conditional
on the training folds, so no swap from `pi_hat` to `pi_0` is made and no other nuisance enters. The
only estimated inputs besides the score are the group edges (2.4) and the means and spreads of 2.7,
handled by the delta method. Verdict: no linear-remainder term, so no non-H1 cell is required. The
shipped `DRTMLE` interval keeps its own known exposure (`guide/linear-remainder-audit.md`); this part
does not change it.

### 2.12 What every reading prints that it cannot show

Printed with each inverse-weight reading and each balance table with intervals (one constant,
`IW_CANNOT_SHOW`):

- "Balance on finitely many functions is a necessary condition only, and a calibrated weight can
  still be the wrong function of W."
- "The test reads the calibration of the fitted score within groups of that score, pooled over
  folds; opposite miscalibrations in two folds can cancel, and a coarsened score that is calibrated
  passes."
- "A correct learner with many covariates relative to the sample size can fail it, because its
  out-of-fold predictions are noisier than the law (the measured rate is in the docs); an efficient
  correctly specified parametric learner is conservative."
- "On DRTMLE the reading is of the initial out-of-fold mechanism, which the Q guard fluctuates."
  (DRTMLE fits only.)
- On a clipped fit, the clip sentence of 2.10 for the inverse-weight reading and 2.7's sentence for
  the balance intervals. With weights, "the null variance is exact when the
  score is the propensity, and approximate when the weights carry information about its error."

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/validation/_weight_calibration.py` (new) | `WeightGroup`, `InverseWeightTest`, `InverseWeightCalibration` (section 6 fields); `groups(score, weights, floor)` (2.2); `member(name, indicator, score, weights, cluster, ...)` (2.2-2.3, 2.6); `members(result) -> InverseWeightCalibration` reading the first draw: propensity arms (`nuisance.propensity.arm(a)`, `_nuisance.py:265`; `simplex` and roles as in `nuisance.py:1096-1134`), `missingness_at_realised_arm` on recorded rows, `treatment_observation`, intermediate levels through `intermediate_density`'s `z`/`1 − z` convention (`_nuisance.py:1055-1068`) read at the realised arm; constants `IW_FLOOR = 10`, `IW_MIN_CLUSTERS = 40`, `IW_CANNOT_SHOW`, the omission constants of 1.2 |
| `src/cleverly/validation/_weight_refusals.py` (new) | `weight_tools_refusal(result, what) -> Refusal | None`, the table of 1.2, reusing `NON_TMLE_CONDITION`'s structure and `_REDIRECTS` from `_learner_refusals.py:27-39` |
| `src/cleverly/validation/__init__.py` | export `inverse_weight_calibration`, `InverseWeightCalibration`, `InverseWeightTest`, `WeightGroup` |
| `src/cleverly/validation/nuisance.py` | `NuisanceDiagnostics` (`:529`) gains `weight_calibration: InverseWeightCalibration | None = field(default=None, compare=False)` and `weight_calibration_omission: str | None`; a property `_family_size` = slopes plus tested members; `_findings` (`:800`) passes `_family_size` to `_calibration_parts` and `_calibration_finding` (`:349-406`) and appends one `ModelFinding("inverse_weight_finding", ...)` per member with `p < α/m` (the dataclass's `model` field takes the member through a small protocol, or `ModelFinding` gains `member: InverseWeightTest | None`); new `weight_calibration_frame()` and `weight_groups_frame(name)`; `nuisance_diagnostics` (`:1024`) builds the reading after the reports (no cost on fits it refuses); `_at_realised_treatment` (`:918`) routes to the realised-arm accessors (1.1 item 5), keeping its `not data.has_arms` branch; the intermediate report (`:1155-1166`) passes the recorded-treatment mask, as the missingness report does |
| `src/cleverly/estimators/_nuisance.py` | `NuisanceEstimates.intermediate_at_realised_arm(treatment, level)` beside `missingness_at_realised_arm` (`:992`); both return NaN, not 0, at a row whose treatment matches no arm (`:1014-1019` fills 0 today) |
| `src/cleverly/validation/_nuisance_summary.py` | the inverse-weight table (member, chi-square, df, p, family level, `CAL_hat`, `CAL_null`, the group of largest `|z|`, clip share), the finding note (`_finding_note`, `:137`), the omission and cannot-show notes (`_notes`, `:243`); `nuisance_repr` (`:368`) counts members; `:197` reads `check._family_size`, so `CALIBRATION_RULE` prints the joined level and model count |
| `src/cleverly/_summary/vocabulary.py` | texts `inverse_weight_finding` (warning) and `inverse_weight_cannot_show`, beside `calibration_finding` (`:1577`, `:1606`). The finding text never contains "calibration slope" (the slope study filters on it, `calibration_slope_warning.py:365`) |
| `src/cleverly/validation/_learner_assessment.py` | `_calibration_check` (`:673-730`) reads `report._family_size`, adds one line per member ("propensity[1] inverse weights: chi-square 31.2 on 9 df, p 3e-4 - a finding") and the values `<name>_iw_chi2`, `_iw_df`, `_iw_p`; `measured` and `would_show` name both tests; `flagged` unchanged in meaning (True when a finding fires, None when nothing is tested) |
| `src/cleverly/sensitivity/balance.py` | `covariate_balance(..., functions=None)`; `BalanceRow` (`:42`) gains `smd_weighted_se`, `smd_weighted_low`, `smd_weighted_high` (NaN when not covered); `CovariateBalance` (`:82`) gains `interval_level: float | None`, `family_size: int`, `interval_note: str | None`, `functions: tuple[str, ...]`, properties `findings` (rows whose interval excludes 0) and `passed` (False or None); `to_frame` adds the three columns; the three `BalanceRow` fields default to NaN, so both construction sites (`:729` and `_representer_balance`, `:371`) stay valid and the covered one sets them; the IF of 2.7 in a private `_smd_influence`; the `functions=` frame, mask and `ValueError`s of 2.7; the clip share and 2.7's sentence in `interval_note` when the bound moves rows; `_representer_balance` (`:310`) sets the redirect note; the docstring's "no interval or test" (`:494-496`) is rewritten |
| `src/cleverly/_summary/_balance.py` | the interval column, the family line, the note and `IW_CANNOT_SHOW` (`balance_summary`, `:150`); `descriptive_text` (`:55`) no longer says "no interval" on covered fits |
| `src/cleverly/plotting/_weights.py` | `balance` (`:686`) draws the simultaneous interval as a whisker on the weighted marker where present, and a footnote with the family level; nothing on a fit without intervals |
| `src/cleverly/assessment.py` | no new operation and no new capability row. `nuisance_models` (`:4161`) is unchanged in shape; `_nuisance_item` (`:5206`) reads `findings`, so `run_all` counts the new findings with no edit; its docstring names the new reading |
| `tests/studies/calibration_slope_warning.py` | `read` (`:364`) records `report._family_size` and `rule_covers` (`:381-383`) uses it, so `covered` and `rejected` share one critical value (5.4) |
| `tests/unit/test_post_fit_assessment_battery.py` | `:1717` passes `nuisance._family_size` to `_critical_value` |
| `tests/unit/summary_fixtures/balance.py`, `tests/unit/tutorial_semantics/collaborative_tmle.py` | pinned balance text updated for the interval columns and notes |
| `tests/docs_map.py` | `_weight_calibration.py` and `_weight_refusals.py` join "post-fit assessment" (`:623-639`) |
| `docs/roadmap.md` | section 7 text |

No new estimator, engine, target, estimand, option, fitted method, support key or result family.

## 4. Tests

Fast unit tests in `tests/unit/test_weight_calibration.py` (library tier, every interpreter) and
additions to `tests/unit/test_calibration_slope_rule.py`, `tests/unit/test_learner_assessment.py`
(`:472` covers the family's widening) and a new `tests/unit/test_covariate_balance_intervals.py`.
Exact laws are discrete `W` with frequency-weighted rows that reproduce the law exactly, so population
moments are computed in closed form and compared with `atol` at a named floor (`1e-12`), never `0`.

**Exact-law identities**

1. Group moment and variance: on a fixed array, `M_g`, `V_g`, `W`, `r` and `p` equal a hand
   computation (unclustered, clustered, weighted).
2. Calibrated but wrong score: `s = E[pi_0 | partition]` on a law where `pi_0` varies within the
   partition. Every population `m_g = 0` and `CAL = 0` (null is calibration), while the balance SMD of
   a covariate that varies within the partition is nonzero (tested balance tests a stronger null).
3. The inverse scale is load-bearing (nonzero witness): a law where, inside one group, `pi_0 − s` is
   `+δ` at the smaller scores and `−δ` at the larger, with equal mass, so the unweighted residual's
   group moment is exactly 0 and the inverse-weight moment is not. Mutation: replace `1/s` by 1, and
   the test reads 0.
4. eq. (1): on a miscalibrated exact law, `CAL_hat` minus `CAL_null` converges to the coarsened
   `Σ p_g (E[gamma_0/s − 1 | g])^2`, and on a law with one score value per group equals eq. (1).

**Signs, masks, guards and counterfactual blocks that can vanish at the truth**

5. Arm column: a 3-arm law where only arm 2's column is miscalibrated: only `propensity[2]` moves.
   Mutation: read `column_for(arm)` off by one, and the arm-2 witness fails.
6. Arm-1 denominator: mutation `1/s → 1/(1 − s)` in arm 1 rejects on a correct exact law (this is also
   study cell M1).
7. Realised arm for missingness and intermediate: a law where `m_hat(1, W)` is miscalibrated and
   `m_hat(0, W)` is not; the member reads the realised column. Mutation: read column 0 for every row
   (the defect of 1.1 item 5), and the witness fails. Same for a `K = 3` fit.
8. Intermediate level: level `z = 0` reads `1 − P(Z = 1 | A, W)`; mutation reading `P(Z = 1)` fails.
9. Mask of recorded treatment: on a missing-treatment fit, rows with an unrecorded treatment are
   excluded from the propensity members and included in `treatment_observation`; mutation including
   them changes `M`. On the same fit with a missingness and an intermediate model, the realised-arm
   accessors return NaN at the unrecorded rows and no such row reaches the contradiction count of
   2.2; mutation returning 0 there gives a `p = 0` finding and fails.
10. Cluster cross term: rows duplicated in pairs within clusters give `V = V_diag + cross` exactly;
    mutation dropping the cross term changes `W` (also study control S3c).
11. Weights: with integer weights, the weighted member equals the unweighted member on the expanded
    rows (diagonal term `w^2` and Kish floor checked against the expansion where they must differ:
    the expansion has more rows, so the test pins the weighted form, not equality of `p`).
12. Merge rule: scores with expected counts below the floor in the lowest deciles merge as stated;
    many tied scores never split; a final short group joins below; the rule reads no label
    (permuting `D` leaves the groups unchanged).
13. Exact contradictions: a row at `s = 0` with `D = 1` gives a finding with `p = 0`, counted, and is
    excluded from `W`; same at `s = 1` with `D = 0`.
14. Clip: on a fit with a binding `g_bounds`, the member reads the unclipped score (equals the
    computation on `propensity.values`, differs from the one on `propensity.bounded(...)`), and the
    printed share equals `Truncation.fraction`.
15. First draw: on `repeats=2`, the reading equals the one built from `result.repeats[0]`; mutation
    reading draw 1 differs.
16. Family: a binary cross-fitted fit with an outcome model has `m = 4` and a slope half-width of
    `2.4977 se`; with missingness `m = 6`; both read `_family_size`. Mutation using
    `len(_calibration_tested)` alone fails. In sample, `m` counts declared members only. On the same
    fit the summary's printed level and model count (`CALIBRATION_RULE`, `_nuisance_summary.py:197`)
    equal `_level_label(_family_size)` and `_family_size`; with the old count it prints "97.5%" and
    "2 models", and the test fails. A clustered member forced to `IW_NOT_PSD` stays counted.
17. Roles: a declared mechanism is tested on an in-sample fit; a collaborative C-TMLE mechanism is
    computed, printed, and not in the family; C-TMLE0's mechanism is in the family. `DRTMLE`,
    CV-TMLE (`cv_evaluation=True`) and `TMLE` with the same folds, seed and treatment learner give
    the identical member (one code path).
18. Omissions: fewer than 40 clusters, a non-PSD clustered covariance, too few expected rows, in
    sample; each with its constant.
19. Refusals: one pre-fit-style test per row of 1.2 asserting code, text and roadmap through the
    standalone raise, and that `nuisance_models()` and `covariate_balance` on the same fit carry
    the text as an omission or note (AdaptiveIPTW, SequentialIPW, SNMM, g-computation, LTMLE, SDR,
    IPSI, mediation, continuous survival, augmented trial, EP, two-phase, case-control, replicate
    design, continuous treatment, dose-response, direct Riesz).
20. `passed` is never `True`: property test over every kind the unit tests build.
21. Printing: `IW_CANNOT_SHOW` appears in every reading and every balance table with intervals;
    `repr`s.

**Balance intervals**

22. `IF_SMD` equals the numerical derivative of the SMD with respect to row-weight perturbation
    (`n · d SMD / d ε_i` by central differences) on a law with a nonzero SMD, for ATE, ATT and ATC
    weights, 2 and 3 arms.
23. Spread term (vanishes at `SMD = 0`): on a law with `SMD ≠ 0`, mutation dropping `IF_s` changes
    `se` by more than a named floor.
24. Cluster sums: `se` reads `influence_variance` with the fit's clusters; mutation passing `None`
    changes it on a clustered law with within-cluster correlation.
25. Family and level: the level string, `m` counting declared functions, rows with no spread
    excluded; `functions=` rejects a wrong length or a non-finite value with `ValueError`.
26. Notes: AdaptiveIPTW prints SMDs with empty interval columns and the `API_REDIRECTION` text; the
    same for in sample, a collaborative mechanism and a direct Riesz fit; `to_frame` keeps NaN. A fit
    whose bound moves rows carries the clip share and 2.7's sentence in the note; a fit whose bound
    moves none carries neither.
27. Plot: `plotting.balance` draws whiskers when intervals exist (artists counted) and none
    otherwise; the honesty check reads that no whisker is drawn for a NaN interval.
28. Standard-error scale: on a fixed array, the unclustered `se` equals `std(IF_SMD, ddof=1)/sqrt(n)`,
    with `IF_SMD` pinned to test 22's numerical-derivative IF; mutation dividing by `sqrt(n)` again
    fails by a factor `sqrt(n)`.
29. Clip (nonzero witness): on an exact law with the true score and a bound that binds on a set of
    positive mass where the covariate differs, the population clipped SMD equals its closed form and
    is nonzero; mutation dropping the clip gives 0 and fails.
30. `functions=`: the callable receives the adjustment columns under their declared names, before
    encoding, over all rows of a missing-treatment fit (it records the frame it got), and the mask
    is applied after the call; a fit over time raises `ValueError`; on an AdaptiveIPTW fit the
    declared rows appear with SMDs and empty interval columns.

Run before handoff: `pytest -q -n auto --dist loadgroup`, `nox -s docs`, ruff over the tree, mypy,
and the slow cells (`pytest -q tests/unit/test_documentation_runtime.py -k <stem> -m slow`) of the
notebooks whose printed text changes: `collaborative-tmle`, `plots`, `twins-causal-inference` and
`randomized-pilot` (balance tables gain interval columns), `cross-fitting`,
`point-treatment-tmle` and `learner-choice` (the slope level and model count move with the family).

## 5. Studies

One study, `inverse-weight-calibration`, registered under
`docs/technical-reference/method-evidence/inverse-weight-calibration.md`, plus the regeneration of
the calibration-slope-warning property cells (5.4). Python only; no maintained implementation
computes this test, so the equivalence artifact records zero comparator rows. Modules:
`tests/studies/_inverse_weight_laws.py`, `tests/studies/inverse_weight_calibration.py`,
`tests/studies/inverse_weight_calibration_properties.py`, the pilot module
`tests/studies/inverse_weight_calibration_pilot.py`, the design test
`tests/unit/test_inverse_weight_calibration_design.py` and the registry test
`tests/unit/test_inverse_weight_calibration_registry.py`, both in the `ONCE` tier of
`tests/tiers.py`, within `tests/ci-budget.json`.

### 5.1 Laws (fixed before P0; P0 may tune only the constants named as P0's)

All at `n = 2000`, ten-fold cross-fitting (the default), one draw, `W1, W2` iid `N(0, 1)`,
`Y ~ Bernoulli(expit(0.5 A + 0.5 W1 − 0.25))`, the outcome learner returning that known regression
(as the calibration-slope study does), so the outcome report is calibrated and each binary fit tests
`m = 4` members (outcome slope, propensity slope, `propensity[1]`, `propensity[0]`).

| law | treatment law | treatment learner | role |
| --- | --- | --- | --- |
| L0 | `logit pi_0 = −1 + 0.8 W1 + 0.8 W2` | oracle (returns `pi_0`), and an unpenalized main-terms logistic (correct) | size and false alarm |
| LC | L0's linear predictor plus a cluster intercept `b_c ~ N(0, σ_b^2)`, 200 clusters of 10, `σ_b` from P0 (start 2: review 1 measured the dropped-cross-term rejection at 0.05 as 0.097 at `σ_b = 1` and 0.183 at 2, 1,000 draws each, `rows/X132/review1/lc.py`) | oracle `pi_0(W) = ∫ expit(lp + σ_b z) φ(z) dz` (40-node Gauss-Hermite), fitted with `cluster=` | size with within-cluster dependence given `W` |
| LW | L0 with observation weights `w = 1 + 1{W1 > 0}` | oracle | size of the weighted form |
| L1 | `logit pi_0 = −1 + 0.8 W1 + 0.8 W2 + 0.8 W1 W2` (omitted interaction, weak overlap: fitted scores down to about 0.002) | main-terms logistic | the second law: slope near 1, inverse weights miscalibrated in the low-score groups |
| L2 | `logit pi_0 = 0.3 W1 + 0.3 W2 + c W1 W2` (moderate overlap), `c` from P0 (start 0.2) | main-terms logistic; `covariate_balance(functions={"W1*W2": ...})` | balance detection |
| LH | L0 plus 16 independent `N(0, 1)` null covariates | main-terms logistic on all 18 | descriptive: a correct learner with many covariates |

These are estimator-validation arms in the sense of `guide/studies.md` ("Nuisances in estimator
studies"): the tool is validated on a law where a learner is known to fail (L1, L2), with a mutation
control, and on correct and oracle arms. No learner reaches a gate as a certified learner; LH is
information for the docs.

### 5.2 Pilot P0 (before the declaration, its own seed stream)

P0 checks that the second law does what it is built to do (split review 2, m5) and fixes the
provisional constants. Gates, read by code:

| gate | what | rule |
| --- | --- | --- |
| P0-a slope near 1 on L1 | 500 fits | mean out-of-fold calibration slope in [0.95, 1.05] and the slope rule's warning rate at `m = 4` at most 0.10 (prototype: population slope 1.000, rule rate 0) |
| P0-b low-score miscalibration on L1 | a population fit on 10^6 rows, plus the 500 fits | the lowest merged group of `propensity[1]` has `E[pi_0/pi_bar − 1 | group] ≥ 0.25`, and it is the group of largest `|z|` in at least 80% of fits |
| P0-c detection on L1 | the 500 fits | `propensity[1]` rejects at `0.05/4` in at least 90% (prototype at `n = 2000`: 100% for arm 1, 97% for arm 0; at `n = 1000`: 93% and 62%). If not, raise the interaction coefficient in steps of 0.2 and repeat P0-a to P0-c |
| P0-d floor | 10,000 oracle draws each of L0 and of L1 with the oracle score, at floors 5 and 10, on the statistic alone (no TMLE fit) | choose 5 if its rejection at the member level `0.05/4` has a 99% upper bound at most 0.01875 on both laws; else 10; if 10 fails, P0 stops and a floor of 20 needs a plan revision (Q4). Prototype oracle rate at `0.0125`, pooled over 3,000 draws at `n` = 500 to 2000 and floors 5 and 10: 0.0147 |
| P0-e cluster control | 2,000 LC draws, oracle | the member with the cross term dropped rejects at 0.05 in at least 15%; if not, raise `σ_b` by 0.5 and repeat |
| P0-f balance law | population fit on 10^6 rows of L2 | choose `c` so that the computed power of the `W1*W2` row (Bonferroni over 3 rows, two-sided, normal approximation with the IF variance) is in [0.88, 0.95] at `n = 2000` (prototype: `c = 0.6` gives `z = 10.7`, so `c` near 0.2) |
| P0-g SMD SE ratio | 1,000 L0 oracle fits | the `W1` SE ratio between 0.90 and 1.10; outside, diagnose before declaring. The bootstrap dispersion of the ratio over these fits is recorded; the design test computes B1's pass probability from it |

P0 also records, for the docs and not as gates: the empirical-variance alternative's size on L0 and
L1 oracle (expected over-rejection), the unweighted-residual comparator on L1, the weighted and
clustered sizes, LH's inverse-weight rate at the member level (`propensity[1]` at 0.05) and under the
shipped rule on 300 fits, and one CTMLE and one DRTMLE fit's reading.

### 5.3 The declared study

| cell | law, learner | quantity | rule (99% exact intervals) | R | pass probability |
| --- | --- | --- | --- | --- | --- |
| S1 `size_oracle` | L0 oracle | `propensity[1]` rejects at 0.05 | upper bound ≤ 0.075 | 3,200 | 0.9998 at a true rate 0.05; 0.9875 at 0.055 |
| S2 `rule_oracle` | S1's fits | any inverse-weight finding under the shipped rule (`m = 4`) | upper bound ≤ 0.05 | 3,200 | 1.000 at 0.025 (the Bonferroni share); 0.9998 at 0.03 |
| S3 `size_cluster` | LC oracle | `propensity[1]` rejects at 0.05 | upper bound ≤ 0.075 | 3,200 | as S1 |
| S3c `cluster_term` (control) | S3's fits, cross term dropped | rejects at 0.05 | lower bound above 0.075 | 3,200 | ≈1 at the P0-e floor 0.15 (lower bound about 0.134) |
| S4 `size_weighted` | LW oracle | `propensity[1]` rejects at 0.05; on oracle scores the diagonal term `w^2(1 − s)/s` is exact under any weights, so S4 checks the weighted arithmetic, not the calibration-only approximation of 2.3 | upper bound ≤ 0.075 | 3,200 | as S1 |
| F1 `false_alarm_learned` | L0 logistic | any inverse-weight finding (`m = 4`) | upper bound ≤ 0.05 | 2,000 | 1.000 at 0.01; 0.987 at 0.03 |
| M1 `arm_mutation` (control) | F1's fits, arm-1 weight `1/(1 − s)` | any inverse-weight finding of the mutated statistic | lower bound ≥ 0.80 | 2,000 | 1.000 (prototype rate 1.0) |
| D1 `detection` | L1 logistic | any inverse-weight finding (`m = 4`) | lower bound ≥ 0.80 | 1,000 | 1.000 at 0.88 or more; 0.964 at 0.85 |
| B1 `balance_se` | S1's fits | SE ratio of the weighted SMD of `W1` | 99% bootstrap interval in [0.93, 1.07] | 3,200 | computed by the design test from P0-g's dispersion of the `W1` SE ratio at R = 3,200; R is raised before the declaration if it falls below 0.90 |
| B2 `balance_size` | S1's fits | any of the `W1`, `W2` simultaneous intervals excludes 0 (truth 0 under the oracle) | upper bound ≤ 0.075 | 3,200 | 0.9998 at 0.05 |
| B2L `balance_size_learned` | F1's fits (L0 logistic) | any of the `W1`, `W2` simultaneous intervals excludes 0 | upper bound ≤ 0.075 | 2,000 | 1.000 at 0.05 |
| B3 `balance_detection` | L2 logistic | the `W1*W2` interval excludes 0 | lower bound ≥ 0.80 | 1,000 | 1.000 at the P0-f target 0.88 or more |
| C1 `slope_comparison` | D1's fits | the slope rule's warning rate | descriptive (expected near 0) | - | - |
| C2 `unweighted_comparison` | D1's fits | the unweighted residual on the same groups at `0.05/4` | descriptive | - | - |
| C3 `many_covariates` | LH logistic | `propensity[1]` rejection at 0.05, any inverse-weight finding under the shipped rule, and the slope finding rate | descriptive; the docs quote it | 1,000 | - |
| C3b `balance_many_covariates` | C3's fits | any of the `W1`, `W2` simultaneous intervals excludes 0 | descriptive; the docs quote it | - | - |
| C4 `member_level` | S1's fits | `propensity[1]` rejection at `0.05/4` | descriptive | - | - |

Pass probabilities are exact binomial computations against Clopper-Pearson bounds, recomputed in the
design test from the declared R, ceilings and floors. The verdict cells register validation-grid rows
for `point` inverse-weight calibration (S1-S4, F1, D1, M1, S3c) and for point balance intervals
(B1, B2, B2L, B3). Each calibration or size cell passes with probability at least 0.90 at its reference rate.
The product over the gated cells is about 0.95 at nominal rates and about 0.90 with S1, S3 and S4 at
a true rate of 0.055 (R = 3,200 was chosen for that; at 2,400 the product would be 0.80).

**Red-cell reading** (`guide/studies.md`, "Red cells"; floors never move to pass a draw):

- S1, S2, S3 or S4 red: read C4 and the group counts; a chi-square tail problem at small groups is a
  design defect of the floor, which a review must find wrong on its own terms before a fresh
  declaration raises it; a code defect is fixed and only the affected cell reruns.
- S3c red (the control does not fail): the cluster law is too weak to witness the term; that is a
  design defect, fixed by a stronger `σ_b` under a fresh declaration.
- M1 red (the mutation does not fail): a code or design defect, since the arm-1 mutation must show;
  it is fixed before any fresh declaration.
- F1 red: the false-alarm claim on learned correct fits is not licensed; the finding still ships
  (it is a true statement about the fitted scores), the docs quote the measured rate.
- D1 or B3 red: the detection rate is reported as measured; the readings stay findings-or-nothing
  and the docs quote the rate.
- B1, B2 or B2L red: the balance intervals ship descriptive (no grid row) until a fix and a fresh
  declaration.

**CPU budget.** Measured at `475340fe` on this machine: a binary-outcome point `TMLE` with logistic
learners and ten folds takes 0.07 to 0.11 s at `n = 1000` to 4000, and `nuisance_models()` 0.01 s.
With data generation, the new reading and `covariate_balance`, about 0.15 s per replicate. Declared
study: 3,200 fits each of L0 oracle, LC and LW (their controls reread the same fits), 2,000 of L0
learned, 1,000 each of L1, L2 and LH: 14,600 fits, about 0.6 CPU-hours; budget 2 CPU-hours. P0: 500 + 2,000 + 1,000
fits and 40,000 statistic-only draws, about 0.4 CPU-hours; budget 1 CPU-hour. Section 5.4: 4 CPU-hours.
Total budget 7 CPU-hours, about 2 hours on 4 vCPU; it runs where `guide/studies.md` ("Where a study
runs") puts it.

### 5.4 Regenerating the calibration-slope-warning property cells

The rule's family on those fits grows from 2 to 4 (their known or logistic propensity is out of
fold, so both arms' members are tested), so the slope's critical value moves from 2.2414 to 2.4977.
The property study (`tests/studies/calibration_slope_warning_properties.py`, 10,000 replicates per
cell, `:44`; 5 `warning_rate` laws and 2 `power` laws, `calibration_slope_warning.py:119-126`) is
regenerated in the X132 PR. Before the run, `read` (`:364`) records `report._family_size` and
`rule_covers` (`:381-383`) uses it, so the `covered` column and the finding share one critical value.
Expected: `warning_rate` cells lower (more conservative) and still pass,
`fixed_band` controls unchanged (they read pooled slopes), `power` cells near 1. Cost: 70,000
three-fold fits at `n = 2000`, about 1.6 CPU-hours at 0.08 s; budget 4. The primaries (`replicates.parquet`)
use 1.959964 and are not rerun. If a cell turns red, the red-cell rule applies and the plan's family
decision (2.8) is not revisited to pass it.

## 6. Plots and assessment

Part A adds no estimator, engine, target, estimand, option or fitted method. It adds a reading to an
existing operation, a standalone function, and columns to an existing table.

| surface | answer |
| --- | --- |
| `diagnostics.nuisance_models()` (point) | supported: gains `weight_calibration` and its findings on `TMLE`, CV-TMLE, `CTMLE` (descriptive for a collaborative mechanism) and `DRTMLE`; on `AdaptiveIPTW` and `riesz_tmle` direct fits, the reading is absent with the 1.2 text in `weight_calibration_omission` (tests 17-19) |
| `diagnostics.nuisance_models()` (other families) | unchanged: no reading; the families are Parts B and C |
| `diagnostics.learners()` | supported: the `calibration` check reads the joined family (test 16 and `test_learner_assessment.py:472`); its refusals unchanged (`_learner_refusals.py`) |
| `diagnostics.run_all()` and the assessment battery | unchanged in code; the nuisance item reads `findings` (`assessment.py:5206`), so it counts inverse-weight findings |
| `diagnostics.support()`, `score_equations()`, `influence()`, `corrections()`, `truncation_curve()`, `refute()`, `planned_refits()` | unchanged: none reads the new fields |
| sensitivity operations (`omitted_variable`, `contour`, `evalue`, `missingness`, `tipping_gamma`, `simulated_confounding`, `marginal_bounds`) | unchanged: none reads them |
| `cleverly.sensitivity.covariate_balance` (point) | supported: interval columns, family, `functions=`; on non-TMLE, in-sample, collaborative and direct-Riesz fits the columns are empty with the note; on a fit whose bound moves rows the note prints the clip share and 2.7's sentence (tests 22-30) |
| `covariate_balance` (fits over time) | unchanged: `balance_over_time` intervals are Part B on longitudinal fits and Part C on continuous-time survival fits; `functions=` raises `ValueError` there (test 30) |
| `cleverly.validation.inverse_weight_calibration` | new; refusals as 1.2 (test 19) |
| `plotting.balance` | supported: whiskers where intervals exist (test 27); the plot result matrix (`tests/unit/test_plotting_result_matrix.py`) keeps every `balance` cell as it is (`draws`, or the continuous-treatment `DataError`, or `R2`), so no matrix entry changes |
| `plotting.calibration`, `forest`, `curve`, `influence`, `overlap`, `weights`, `learners`, `repeats`, `bootstrap`, `sensitivity`, `confounding`, `targeting`, `zipper`, `notes` | unchanged: none reads the new fields |

`KINDS` (`tests/unit/_capability_sweep_support.py:3739`): no kind added. The sweep checks capability
rows against calls; no row changes and no fit kind is new. The reading's reach over fit kinds is
pinned by tests 16-19 instead.

New public names: `cleverly.validation.inverse_weight_calibration`, `InverseWeightCalibration`
(fields `tests`, `omissions`, `n_repeats`, `reported_repeat`, `evaluation`, `floor`, `cannot_show`;
methods `to_frame`, `groups_frame`, `summary`, `passed` property), `InverseWeightTest` (fields `name`,
`mechanism` in {`propensity`, `missingness`, `treatment_observation`, `intermediate`}, `level`,
`role` in {`estimated`, `declared`, `collaborative_working_model`}, `statistic`, `df`, `p_value`,
`tested`, `finding`, `chi_square_error`, `chi_square_error_null`, `groups`, `contradictions`,
`bound`, `clipped_share`, `omission`), `WeightGroup` (`lower`, `upper`, `n`, `expected`, `observed`,
`moment`, `z`, `clipped_share`); `NuisanceDiagnostics.weight_calibration`,
`.weight_calibration_omission`, `.weight_calibration_frame()`, `.weight_groups_frame()`;
`BalanceRow.smd_weighted_se`, `.smd_weighted_low`, `.smd_weighted_high`;
`CovariateBalance.interval_level`, `.family_size`, `.interval_note`, `.functions`, `.findings`,
`.passed`; `covariate_balance(functions=)`. No support-key value.

## 7. Docs

Pages that change (then `python -m tests.docs_impact --worktree --body-file <draft>` decides the
rest):

- `docs/roadmap.md`: the table line and the section below.
- `docs/technical-reference/validation-methods.md`: "Nuisance model quality" (`:428`) and
  "Calibration-slope rule" (`:593`): the family now counts the inverse-weight members; a new
  subsection "Inverse-weight calibration" after it (moment, groups and floor, null variance, the
  cross-fitting null, the slope's blind spot, the clip rule, the first-draw rule, the refusals, what
  it cannot show, the measured rates); "Positivity and overlap" (`:25`) and the table at `:772`: the
  balance intervals.
- `docs/technical-reference/nuisance-learners.md`, "Checks of one fit's learners" (`:343`) and "What
  the checks do not establish" (`:406`): the new test, led by the user-picks-and-validates principle;
  no wording that a learner passed.
- `docs/user-guide/assessment.md` (`:265-290`): the balance interval and the inverse-weight reading;
  `:322`, whose example slope finding prints "97.5% interval" and becomes 98.8% at `m = 4`;
  `docs/user-guide/plots.md` (`:26`) and `docs/api/plotting.md` (`:165`): whiskers;
  `docs/api/sensitivity-validation.md` (`:38`): the new function.
- `docs/technical-reference/method-evidence/inverse-weight-calibration.md` (new),
  `method-evidence/calibration-slope-warning.md` (regenerated numbers; a sentence that the family
  counts the inverse-weight members), `method-evidence/validation-grid.md`,
  `docs/technical-reference/evidence.md` and `docs/technical-reference/index.md` grid rows, at
  registration.
- `docs/technical-reference/scope-and-refusals.md`: the refusal records of
  `inverse_weight_calibration` and the balance-interval notes.
- `docs/technical-reference/riesz-tmle.md` (`:233`): direct Riesz balance carries the redirect note;
  `adaptive-iptw.md`: the capability table's new omission and note; `dr-tmle/diagnostics.md`: the
  reading is of the initial out-of-fold mechanism, which the `"Q"` guard fluctuates;
  `method-evidence/index.md`: the new study.
- The measured rates the docs quote: F1, C3 (member level and shipped rule), B2L and C3b.
- `covariate_balance`'s docstring (`balance.py:494-496`): no longer "descriptive: no interval or test".
- `docs/references.md`: van der Laan, Lin, Carone and Luedtke (2025), PMLR 275, with the arXiv id.
- Notebooks, with their slow cells (section 4): `docs/examples/collaborative-tmle.ipynb`
  (`covariate_balance` on a CTMLE fit: its text must not imply the empty interval columns are a
  pass), `plots.ipynb`, `twins-causal-inference.ipynb` and `randomized-pilot.ipynb` (interval
  columns), `cross-fitting.ipynb` and `point-treatment-tmle.ipynb` ("97.5% interval" becomes
  98.8%), `learner-choice.ipynb` ("calibration: 2 tested model(s)" becomes 4).

**Release-note line** (for the next release's "Upgrade notes"; the PR body carries it):

> The calibration findings of `diagnostics.nuisance_models()` and of the `calibration` check of
> `diagnostics.learners()` now share one Bonferroni family with the new inverse-weight calibration
> tests, so every calibration-slope interval is wider than before: on a binary-treatment fit with an
> outcome model the family grows from 2 to 4 tested models and the critical value from 2.24 to 2.50;
> with a missingness model, from 3 to 6 and from 2.39 to 2.64. A slope that was a finding can stop
> being one.

**Roadmap: the table line** (in "Nuisance learners", after X130):

```markdown
| [X132](#x132-inverse-weight-calibration-and-tested-balance) Inverse-weight calibration and tested balance | 5 | natural extension: a binned moment test of each fitted score's calibration on the inverse-weight scale (van der Laan, Lin, Carone and Luedtke 2025, sec. 2.2) and delta-method intervals for the weighted SMDs. Part A plans the point family; Parts B and C the longitudinal and remaining families | the shipped `nuisance_diagnostics` calibration family and `covariate_balance` |
```

**Roadmap: the section** (after "### X130. Learner-assessment tools"):

```markdown
### X132. Inverse-weight calibration and tested balance

The clever covariate divides by the inverse weight, not by the propensity. This item tests whether
the weights a TMLE fit used are calibrated within strata of the fitted score, the definition of
inverse-weight calibration in van der Laan, Lin, Carone and Luedtke (2025, sec. 2.2), and gives the
weighted standardized mean differences of `covariate_balance` an interval. It never recalibrates the
weights and never reports that a learner is adequate: a reading is a finding or nothing. It covers
TMLE estimators only; a non-TMLE fit is redirected to its TMLE counterpart.

| part | request | the evidence that accepts it |
| --- | --- | --- |
| (A) | on point fits of `TMLE` (cross-fitted, in sample, repeated, CV-TMLE), `CTMLE` and `DRTMLE` with a binary or categorical treatment: the inverse-weight calibration of each arm of the treatment mechanism and of the missingness and intermediate mechanisms, in one Bonferroni family with the calibration slopes; simultaneous intervals for the weighted SMDs of `covariate_balance`, with declared balance functions | unit witnesses with a mutation control for each arm, denominator, realised-arm read, cluster term and spread term, and a registered study of size on oracle scores, false alarm on a correct learner, detection on a misspecified learner whose calibration slope is 1, and the balance intervals' calibration on oracle and learned scores and their detection |
| (B) | the longitudinal families (`LTMLE`, `SurvivalCTMLE`, `SurvivalDRTMLE`, `SDR`, `IPSI`): each node's treatment, censoring and competing mechanisms and the cumulative product, and intervals for `balance_over_time` on those fits | a derivation of the cumulative-product identity, then the same kind of evidence on a longitudinal law |
| (C) | the mediation, continuous-time, augmented-trial and effect-modification families, intervals for `balance_over_time` on continuous-time survival fits, sampling and replicate-weight designs, and the placement of the EP learner | the same kind of evidence, family by family, or a refusal with its reason |

**Eligibility.** Natural extension. The tested moment is the source's definition with the indicator
of a finite partition of the score as the test function; the statistic is a Wald chi-square with
the null variance of independent Bernoulli rows plus the empirical within-cluster term; the balance
interval is the delta method on a fixed-dimension stack of weighted means. No step needs a new limit
theorem. A collaborative C-TMLE mechanism, selected on the rows it is read on, gets descriptive
numbers only, because no level guarantee covers a selected mechanism.

**Definition of done.** For each part: every refused composition has a test of its refusal and
text; every arm, denominator, mask and cluster term has a nonzero witness or a mutation control; the
registered study passes its gated cells under a declaration fixed after its pilot; the release notes
state any change to existing critical values; and the docs quote the measured false-alarm and
detection rates, say what a reading cannot show, and lead with the user's ownership of the learners.

Part A is planned. The calibration-slope rule's family grows with it, so the calibration-slope
study's property cells are regenerated in the same change.
```

## 8. Order of work and dependencies

1. Plan review and remediation until clean.
2. Implementation on the row's branch: `_weight_refusals.py`, `_weight_calibration.py`, the
   realised-arm accessors and the `_at_realised_treatment` fix, `NuisanceDiagnostics` and summary,
   `learners()` check, `covariate_balance` intervals and summary, plot whiskers, tests 1-30, roadmap
   section. Implementation review and remediation.
3. P0 pilot (5.2) through the engine, the declaration and design test, study design review, runner
   brief; declared run; the calibration-slope-warning property regeneration (5.4) after every change
   that could move it has landed.
4. Registration, docs review, PR, merge. Then Part B's plan revision.

Dependencies. X130 Part A (shipped) owns the family this part joins and the `learners()` check it
edits. X130 Part C's shared null (`rows/X130/plan-C.md` rev C2, sec. 2.4) concerns Part B only: Part
B reuses Part C's history basis and family and states that one Bonferroni budget spans a sandwich
reference and a redraw reference. X131 is independent (it touches `continuous_survival`). X5 PR 2
merged at `475340fe`, so Part C can plan mediation.

## Later parts

**Part B (`longitudinal`)** must decide: the cumulative-product identity (it is not the single-score
binned identity of sec. 2.2, split review m2) and its derivation; per-node members for treatment,
censoring and competing mechanisms, with grouping on the node score within the at-risk rows; the
reuse of X130 Part C's history basis and family (one multiplicity budget per node, two reference
types, the family size counted over both); the `balance_over_time` intervals on longitudinal fits
and their family; the
refusals of `SequentialIPW` (API redirection) and g-computation (kept invalid declaration); how
`SurvivalCTMLE`'s selected mechanisms are read (descriptive, as here, or not); the blip projection's
placement.

**Part C (the rest)** must decide: `MediationTMLE`'s treatment mechanism `g`, its mediator and
intermediate mechanisms and the IPSI `g_delta`; `continuous_survival` treatment and censoring
survival curves, and the `balance_over_time` intervals on its fits (`_over_time`, `balance.py:796-801`); `continuous_longitudinal`, whose record keeps no per-row probability or weight
(`continuous-time-longitudinal.md` refusal table), so storage first or a refusal; `augmented_trial`
participation and arm mechanisms and what a refit-free check reads given `adaptive-tmle.md:433`;
`EPMethod` (`methods.py:1924`, a `TMLEMethod` subclass with an out-of-fold treatment model) and the
effect-modification projections, covered or refused with the reason, relayed to Eric if not
clear-cut; the sampling designs (a design-weighted variance) and replicate-weight designs (a
replicate variance of the group moments); the exposure-ranking family.

## 9. Open questions

1. **CTMLE's collaborative mechanism.** The scope lists CTMLE among Part A's estimators. This plan
   tests its missingness and intermediate models and C-TMLE0's mechanism in the family, but reports
   the collaborative strategies' selected mechanism with numbers only, no finding, and leaves the
   balance interval columns empty there, because the selection read every row's treatment and outcome
   and no level guarantee covers a selected mechanism (`ctmle.py:2877-2903`: the path is chosen by
   cross-validated risk on all rows, then its out-of-fold predictions replace the propensity). This
   matches the slope today. Recommendation: keep it, and relay it to Eric as the reading of "covers
   CTMLE".
2. **Two families or one.** The calibration family (slopes plus inverse-weight members) lives in
   `nuisance_models()`; the balance intervals keep their own family per `covariate_balance` call.
   Recommendation: two, because a family must be fixed by one call's output.
3. **Weighted data.** The null variance with `w^2` is exact when the score is the propensity and
   approximate under calibration alone; the empirical sandwich is consistent but over-rejects in
   low-count groups (2.3). Recommendation: the null form, with the condition printed. Cell S4 checks the weighted
   arithmetic only: on oracle scores the diagonal term is exact under any weights, so no cell
   measures the approximation.
4. **The floor.** Provisional 10, chosen in P0 between 5 and 10 by the stated rule. Recommendation:
   accept P0's choice without a plan revision; if 10 fails, P0 stops (P0-d) and a floor of 20 needs one.
5. **Few clusters.** Members are omitted below 40 clusters. Recommendation: keep; a later row may
   measure a lower floor if users need one.
6. **Sampling and replicate designs** are refused in Part A and handed to Part C. Recommendation:
   keep; both need a different variance, and the refusal says so.
7. **EP placement** stays with Part C, as the scope says; Part A refuses an EP fit with
   `IMPLEMENTATION_GAP` naming X132. Recommendation: keep.
