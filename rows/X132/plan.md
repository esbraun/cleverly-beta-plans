# X132 plan, Part A: inverse-weight calibration and tested balance for `point` fits

Rev 13.3, 2026-12-03 (5.3 sized by the family-wise pass probability averaged over the pilot's uncertainty: L0 oracle 16,000, LC oracle 40,000; M1 restated as a seam control; B1 accounts lost fits; C5 single-threaded; study review `rows/X132/study-review-declared.md`. Rev 13.2: 5.3's R first set from P0's point rates. Rev 13.1: 32(k) and C4 restated to match the implementation; implementation review 3)

Code anchors are at cleverly-tmle `475340fe` (main). Scope: `rows/X132/scope.md` (the authority for
what ships), split reviews `guide/learner-assessment/split-review.md` to `split-review-4.md`, survey
`guide/learner-assessment/survey.md` (tool T4, source L7, sec. 4.3). Part A covers the `point` family: the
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
   `s_i = pi_hat(a | W_i)`, a null-centred Wald statistic with the fit's clusters and weights, referred
   to its law under redraws of the level's indicator from the score (exact on a fixed score; the
   chi-square reference on clustered fits and on calls above the work cap, section 2.3), and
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
   standalone `cleverly.validation.inverse_weight_calibration(result)` returns the same object (on a
   seeded fit, or with the reading's recorded seed passed) and raises where the reading is refused.
4. **Tested balance.** `covariate_balance` on a point fit gains, for each row, a test of the
   weighted SMD against the null that the score is the propensity: a p-value from the SMD's law
   under Monte Carlo redraws of the treatment from the score, exact for a fixed (declared) score and
   measured on out-of-fold learned scores, where a correct parametric learner is conservative on the
   functions it fits as terms and near nominal on other functions (a normal reference with the null
   variance on clustered fits and on calls above the work cap), the null band that agrees with it, a
   recorded seed, one
   Bonferroni family over the rows of the call, and declared balance functions `functions=` that add
   rows (section 2.7). The SMD table keeps its reach (`sensitivity/balance.py:438-755`); on a fit the
   bands do not cover, the band columns are empty and the table carries the reason as a note
   (section 1.2).
5. **Defect fixed along the way.** `_at_realised_treatment` (`nuisance.py:918-937`) reads arm 0's
   column for every row outside arms 0 and 1 of a `K`-armed fit (its own comment says so). The
   missingness and intermediate reports switch to the realised-arm accessor
   (`NuisanceEstimates.missingness_at_realised_arm`, `_nuisance.py:992-1019`, and its intermediate
   twin added here), and the new test reads the same accessor. The `not data.has_arms` branch of
   `_at_realised_treatment` stays: on a `policies=` fit column 0 is already the row's own dose
   (`nuisance.py:925-927`). Both accessors return NaN, not 0, at a row whose treatment matches no
   arm (an unrecorded treatment; `_nuisance.py:1014-1019` leaves 0 today), and every member that
   reads a realised arm applies the recorded-treatment mask, so no unrecorded row reaches the
   contradiction rule of 2.2. Under today's compositions no tested member sees an unrecorded row: a
   missing-treatment fit refuses an intermediate (`estimators/composite.py:579-587`), cross-fitting
   (`:557-577`) and a declared mechanism (`:545-546`), so its members are in sample; the NaN and the
   mask guard later compositions. The accessor's other callers (`tmle.py:7230`,
   `iptw.py:1772-1777`, `sensitivity/positivity.py:1978`) read it on natural-course fits only, and
   `ey_obs` is unidentified under a missing treatment (`composite.py:439`), so no estimate changes;
   the PR body states this audit. No registered study reads a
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
| `AdaptiveIPTW` (point), `SequentialIPW` (longitudinal `ipw`), the SNMM (`structural`) | `API_REDIRECTION` | "{what} refuses a {method} fit: the inverse-weight calibration and the balance tests cover TMLE estimators only, because they read the weights a targeted estimator's clever covariate divides by, and no new tool extends a non-TMLE estimator." | the X130 redirect for the method (`_learner_refusals.py:33-39`): "Fit the same estimand with TMLE.", "Fit the regimen with LTMLE, SDR or IPSI.", "Fit the static levels and contrasts with LTMLE or SDR." |
| sequential g-computation, parametric g-formula | `INVALID_DECLARATION` (kept: `_refuse_sequential`, `balance.py:757-773`, fires first) | "{what} reads a fit's treatment model; a g-computation or parametric g-formula fit estimates none." | none needed |
| `LTMLE`, `SurvivalCTMLE`, `SurvivalDRTMLE`, `SDR`, `IPSI` | `IMPLEMENTATION_GAP`, roadmap X132 | "{what} refuses a longitudinal fit: the per-node inverse weights and their cumulative product are Part B of X132." | "Read the per-node treatment and censoring models with diagnostics.nuisance_models(), and the untested balance with covariate_balance()." |
| `mediation`, `continuous_survival`, `continuous_longitudinal`, `augmented_trial`, `effect_modification` (EP and the projections), `blip`, `exposure_ranking` | `IMPLEMENTATION_GAP`, roadmap X132 | "{what} refuses a {family} fit: the inverse-weight calibration of this family is Part C of X132." | "Read the out-of-fold nuisance fits with diagnostics.nuisance_models()." |
| a point fit with a sampling design (two-phase, case-control) | `IMPLEMENTATION_GAP`, roadmap X132 | "{what} refuses a fit with a sampling design (two-phase or case-control): the test's null variance treats each row's treatment as a draw from its fitted score, which sampling on the outcome breaks, and no design-weighted form is built. Part C of X132 decides it." | "Read the out-of-fold nuisance fits with diagnostics.nuisance_models()." |
| a point fit with a replicate-weight design (X2) | `IMPLEMENTATION_GAP`, roadmap X132 | "{what} refuses a replicate-weight design: the design states its variance through replicate weights, and the replicate form of the test is not built. Part C of X132 decides it." | same as above |
| a point fit of a continuous treatment, alone or in a vector (shift, MTP, dose policy, classifier ratio) | `API_REDIRECTION` | "{what} reads the probability of a treatment arm, and a continuous treatment has none: its weight is a density ratio." | "Run diagnostics.learners(checks=(\"ratio_balance\",)) on a fit that declares a policy; it tests the ratio's balance identity." |
| `DoseResponseTMLE` (`dose_response`) | `INVALID_DECLARATION` | "{what} reads the probability of a treatment arm, and a dose-response fit has a continuous treatment." | none needed |
| a direct `riesz_tmle` fit (no treatment mechanism) | `API_REDIRECTION` | "{what} reads a fitted treatment mechanism, and a direct riesz_tmle fit learns its representer without one." | "Read the representer's held-out balance with diagnostics.nuisance_models().representer_frame()." |

`{what}` is `inverse_weight_calibration()` on a raise, "the inverse-weight calibration" in
`nuisance_models()`, and "the balance tests" in `covariate_balance`.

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
- `balance_over_time` bands: Part B on longitudinal fits, Part C on continuous-time survival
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
  `f = 10`. P0 (rev 8) found that floors 5 and 10 form the same ten groups on L1 at `n = 2000`, and
  that the chi-square tail excess at the member level does not come from small groups (2.3,
  `rows/X132/p0-reading.md`). The floor now serves the chi-square references (clustered and
  large-call) and keeps every printed group's `z` readable. Prototype (equal-count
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
`r` degrees of freedom; the reading prints `W` and `df = r`. Below 40 clusters the member is omitted
(`IW_FEW_CLUSTERS`): 40 is the package's floor for an unmeasured few-cluster regime, and the
within-cluster term has at most `C − 1` effective degrees of freedom.

**The reference.** P0 (rev 8) stopped on the chi-square reference. On oracle scores at `n = 2000`,
10,000 draws, the member-level rejection at `0.0125` was 0.0143 (floor 5) and 0.0134 (floor 10) on
L0, and 0.0160 at both floors on L1. L1's 99% upper bound of 0.0192 is above the gate's 0.01875. At
0.05 the rates were 0.049 to 0.055. The excess sits in the Bonferroni tail of a sum of a few
heavy-tailed group moments, not in small groups: on L1 both floors formed the same ten groups. Two
remedies were measured on the same laws (`rows/X132/prototype/iwref.py`, 6,000 oracle draws per law;
300 learned fits per L1 cell; `rows/X132/p0-reading.md` has the tables).

- *Floor 20.* On L1 the member rate fell only to 0.0150, against 0.0162 at floor 10 (0.0127 against
  0.0125 on L0). At a true 0.015 the P0-d gate passes with probability 0.71 at 10,000 draws. It costs
  low-score resolution where `n` is small: at `n = 1000`, L1 interaction 0.8, main-terms logistic,
  arm 0's member rate at `0.0125` fell from 0.50 to 0.24 (7.1 groups against 9.0). At `n = 2000` the
  groups barely change (9.0 against 9.2 to 9.3), and detection was equal.
- *Redraws, adopted.* Under `H0` with a fixed score, each row's indicator is a Bernoulli draw from
  `s_i`, and the groups and `V` depend on scores and weights only. The statistic's law under `H0`
  is therefore the law of `W*` with `D*_i ~ Bernoulli(s_i)` drawn afresh and `M*` recomputed in the
  same groups. The reference is that law by Monte Carlo: `p = (1 + k)/(B + 1)` with `k` the draws
  whose `W*` is at least `W`. This is one-sided, because a larger `W` is more extreme. The p-value is
  valid at every `B` on a fixed score (a declared mechanism, or the oracle in the study), and its
  size is measured on out-of-fold learned scores, as for the balance bands (2.7). On oracle scores it
  rejected at 0.0110 on L0 and 0.0138 on L1 at the member level, consistent with 0.0125. On learned
  L1 fits it kept the chi-square's detection: arm 1 at `0.0125` was 0.367, 0.897 and 1.000 against
  0.373, 0.897 and 1.000 at interactions 0.4, 0.6 and 0.8, and arm 0 at `n = 1000` was 0.463 against
  0.497.

The redraw reference follows 2.7's mechanics, with its own cost model:
- **Finding.** A member is a finding when `20 m (1 + k) < B + 1`, the integer form of `p < 0.05/m`.
  `member` takes `draws: int | None`, which `members` sets once the family size `m` is fixed (2.8).
  `B = max(2000, 400 m)`, which leaves about 25 draws in the tail at the threshold when `m = 4`.
- **Kernel and cost.** Each draw costs `n` uniforms per member, and drawing them dominates the cost.
  The group sums use rows sorted once by group and `np.add.reduceat` on each batch of drawn
  indicators, not a dense one-hot product, whose cost is `G n`. Review 9 timed this on one thread
  (`rows/X132/review9/cost.py`, `B = 2000`, one member): 0.06 s at `n = 2000`, 1.1 s at `n = 10^5`,
  10.9 s at `n = 10^6`. That is about 5.5 ns per drawn indicator, against about 0.5 ns per
  multiply-add for balance. So the member does not share balance's `_WORK_CAP`.
- **Work count and cap.** The work count is drawn indicators, `B · n` summed over the members. The
  cap is its own module constant, `_IW_DRAW_CAP = 2 · 10^9`, about 11 s at the measured rate. Above
  the cap, `B` is reduced to the largest value within it, down to `200 m` (about ten draws in the
  tail at the threshold), and the resolution `1/(B + 1)` is printed. Below `200 m` the reading falls
  back to the chi-square reference (next bullet). For a binary fit with two members at `m = 4`, the
  reduction starts at `n = 5 · 10^5` and the fallback at `n = 1.25 · 10^6`.
- **Large-call fallback.** It records `reference = "chi_square_large"` and prints the note "this
  reading is above the work cap for redraws, so the p-values use the chi-square reference, whose
  member-level rate on a heavy-tailed law at n = 10^5 was x (S1N); pass draws= to
  inverse_weight_calibration to force redraws (about T s)". `inverse_weight_calibration(result,
  random_state=None, draws=None)` takes `draws=`, which overrides the default, the cap and the
  large-call fallback. Clustered members keep `chi_square_clustered` whatever `draws=` is, and
  `draws > 0` on a clustered fit raises `ValueError`, because independent redraws would ignore the
  within-cluster dependence. The standalone call makes one reading: it calls
  `nuisance_diagnostics(result, _weight_seed=random_state, _weight_draws=draws)`, private
  keyword-only arguments that reach `members(result, *, treatment_role, slopes, floor=IW_FLOOR, seed=None, draws=None, statistics=True) -> InverseWeightCalibration` (the one signature; `m` is `slopes` plus the tested members, fixed inside before any draw), and returns that
  reading's `weight_calibration`. `draws=0` gives the statistics with no p-value (on a clustered fit too), and any other value below `20 m` raises
  `ValueError`. Cell S1N gates this path at the member level on L1, the heavy-tailed law. P0-d first measures the fallback's member-level rate over 10,000 L1
  draws at `n = 10^5`. If that rate's 99% upper bound is at most 0.01875, S1N is gated at
  R = 40,000 outright (0.9 CPU-hours). Sizing R at a rate that the admission selected would bias
  the pass probability low. At 40,000 the cell passes with probability 0.97 at 0.016 and 0.991 at
  the admission edge (review 11). Otherwise the path ships descriptive before the
  declaration: no finding above the cap, the statistic and its chi-square p-value printed with the
  measured member rate. S1N's descriptive form then depends on P0-d's 99% upper bound:
  - at most 0.04: the member rate is recorded and gated at a 99% upper bound of at most 0.05,
    R = 10,000 (largest passing count 449). The gate passes with probability at least 0.99 at any
    true rate up to 0.04 (0.9935 at 0.04, 1.000 at 0.0354, the largest rate this branch admits).
  - above 0.04: no gate can pass reliably, because the 0.05 ceiling sits within the rate's own
    noise and a larger R only fails a true rate above 0.05 more surely. S1N records the rate with
    no gate. Above the cap the reading ships the statistic with no p-value (`p_value` NaN, as with
    `draws=0`), and the note prints the measured member rate and the `draws=` hint. The docs say
    that the large-call fallback does not hold even 0.05 at the member level on the heavy-tailed
    law, quote the measured rate, and point to `draws=` for a tested reading.
  - A red descriptive gate (the measured upper bound above 0.05) ships the same no-p-value form
    and the same docs sentence, with the rate from S1N's run. No other output changes, and the
    grid gets no S1N row. A red gated S1N ships the descriptive form.
- **Battery cost, accepted.** `diagnostics.nuisance_models()` is cached per result
  (`assessment.py:4202`). `validate_result` and `run_all` go through the facade, and the
  `learners()` `calibration` check reads the facade too (`result.diagnostics.nuisance_models()`,
  in place of the direct `nuisance_diagnostics(result)` at `_learner_assessment.py:676`). So the
  three share one computation and print the same p-values, on unseeded fits too. `_overfit_gap_check`
  (`:767`, its call at `:879`) reads only slopes and risks. It calls `nuisance_diagnostics(..., _weight_reading=False)`
  for both the fit and its refit; that form builds the members' label-free eligibility, so
  `_family_size` stays right, and it runs no statistic or draw. On a binary fit it adds about 0.1 s at `n = 2000`, about 2.2 s at `n = 10^5`, and
  about 11 s at `n = 10^6`, where `B` is reduced to 1,000. That is the cost of an exact test where
  the chi-square is not good enough at the member level. The docs state it.
- **Clustered members** keep the chi-square reference, with the null diagonal plus within-cluster
  cross-products, and record `reference = "chi_square_clustered"`. Independent redraws would ignore
  the dependence that the cross-products estimate, and the null does not specify that dependence.
  Their member-level size is disclosed, not gated. P0's LC rungs gave 0.0090 at `σ_b = 2`
  (upper bound 0.0152), 0.0140 at 2.5 (0.0214) and 0.0125 at 3 (0.0196). On an L1-type clustered
  law, review 9 measured 0.0130 over 20,000 draws, with 0.16% of members `IW_NOT_PSD`. At S3's
  R = 3,200, a member-level gate would pass with probability only 0.66 even at an exact 0.0125. S3
  gates size at 0.05, C4 records the member-level rate on LC, and the docs and the clustered note
  quote it.
- **Seeds.** `inverse_weight_calibration(result, random_state=None)` resolves its seed with
  `resolve_assessment_seed`: the explicit seed, then the fit's seed, then fresh entropy, which it
  notes and records. `diagnostics.nuisance_models()` stays argument-free, as the validation battery
  requires (`assessment.py:160-170`, `:6271-6290`). It resolves the fit's seed, or fresh entropy,
  through the same function and records it on the reading, so its cache key `()` stays correct.
  Passing the recorded seed to `inverse_weight_calibration(result, random_state=seed)` reproduces
  the same p-values; on a seeded fit the default call does. On an unseeded fit, `validate_result`
  now notes fresh entropy inside `recording_marks()`. The reading cached on the result keeps its
  seed, so a saved and reloaded result shows the same p-values.
- **Streams.** Each member's stream is keyed by its identity, not its position:
  `SeedSequence([seed, IW_TAG, member_code])`, with `member_code` a fixed integer per mechanism and
  level (the CRC-32 of the member's name, `zlib.crc32`). A member's p-value then depends neither on
  the member order nor on other members' `B`. `IW_TAG = 0x49575431` ("IWT1") is distinct from
  `BALANCE_TAG` and every tag named in 2.7. The `SeedSequence(` line and the `default_rng(` line
  are two seeding sites, so both join the allowlist `_SAFE` in
  `tests/unit/test_assessment_cache_budget.py` (`:836`).
- **Recorded fields.** The reading records `reference`, `draws`, `resolution` and `seed`. These are
  None under both chi-square references, which resolve no seed and note no entropy, as balance's
  `normal_large` does. The forced-draws hint is printed without a seed.
- **Capability row.** The point `nuisance_models` row (`assessment.py:556`) keeps
  `deterministic_from_saved=True` and `cost="cheap"`. The reading is determined by the saved
  artifacts and the fit's seed, so on a seeded fit an evicted answer is recomputed bit for bit. On
  an unseeded fit the drawn seed is recorded on the reading, and `_classify` refuses eviction once
  `recording_marks()` has seen fresh entropy (`_assessment_cache.py:147-160`, `:184-187`). The
  answer is then pinned and never evicted. `False` would be wrong. It would also make the answer
  never evictable on every point fit, seeded or not: `_cache_eviction_rule` (`assessment.py:8083`)
  admits only `summarize`/`retarget` rows with the flag set. That would break
  `test_assessment_cache_budget.py`'s `ROW_SCALING` witness (`:75-79`, `:177-178`) on all five point
  kinds of `SUBSET`. Every `deterministic=False` row in `assessment.py` is a `refit` row. The four
  consumers of these fields, and the outcome for each:
  - the eviction rule: unchanged;
  - `ROW_SCALING`: unchanged;
  - the exposure-ranking fold (`_exposure_ranking_assessment.py:93`): unchanged;
  - the `cost` readers (`_assessment_summary.py:544`, `assessment.py:3855`): unchanged, because the
    cost stays `"cheap"`.
- **The skip form.** `nuisance_diagnostics(result, *, _weight_reading=True, _weight_seed=None,
  _weight_draws=None)`. With `_weight_reading=False` it calls `members(..., statistics=False)`.
  That returns an `InverseWeightCalibration` whose tests carry `tested` and their groups, with NaN
  statistics and p-values and `reference=None`, and it runs no draw. `_family_size` reads
  `len(weight_calibration.tested)` (`nuisance.py:858`) and therefore equals the full reading's.
  The `_weight_reading` branch comes before seed resolution: the skip form calls no
  `resolve_assessment_seed`, notes no fresh entropy and records `seed=None`, as the chi-square
  references do, so `_overfit_gap_check`'s two skip-form calls leave no entropy mark.
- **The M1 seam.** The observed statistic's moment is computed by a private `_observed_moment`,
  which is called only for the observed `W`. The draws use their own vectorized routine, so a
  mutation of `_observed_moment` changes the statistic and not its reference (M1, test 32(g)).
- A contradiction row still gives `p = 0` (2.2).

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
oracle scores (cells S1-S4), where the null holds exactly and the redraw reference is exact (the
clustered cell S3 keeps the chi-square approximation).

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

### 2.7 Tested balance: the null band of the weighted SMD

**The number.** `covariate_balance` prints, for contrast `(G, R)` (group and rest indicators),
covariate `X` and the fit's weights `omega_i` (base weight over the probability of the row's own arm
for the ATE; the tilted weights for the ATT or ATC, `balance.py:670-707`), the Hajek means
`mu_G = Σ omega G X / Σ omega G`, `mu_R` likewise, and `SMD = (mu_G − mu_R)/s_X`, with `s_X` the
square root of the mean of the spread arms' base-weighted variances before weighting
(`balance.py:708-716`). The table builds its weights from the score clipped to the fit's bounds
(`propensity.truncate(limits)`, `balance.py:636-645`). The test is for this printed, clipped number;
it never reports a second number beside it.

**The null.** `H0`: the scored treatment law is the treatment's law given the covariates, so each
row's treatment is an independent draw from the score `s(W)` (its arm column for `K` arms). Where
the bound binds on no set of positive probability, under `H0` both Hajek means converge to `E[X]`
and the SMD to 0. That null is stronger than calibration (2.1): a calibrated score need not balance
a covariate it is not a function of, and a correct score balances every covariate.

`H0` is a statement about a fixed score. It is exact for a declared mechanism (and for the oracle in
the study), whose score does not depend on the treatments. An out-of-fold learned score is not
fixed in that sense: under ten-fold cross-fitting every row's treatment trains the scores of the
other nine folds, so no conditioning makes all `n` treatments independent draws from scores held
fixed, and the observed treatments are not exchangeable with redraws. On a learned score the
reference below is the redraw law with the fitted scores taken as fixed. Its size there is not
guaranteed; it is what B2L, C3b and C5 measure. The docs and the docstring carry this distinction.

**The clip.** Where the bound binds on a set of positive probability, the clipped SMD's target is
not 0 even under a correct score (the identity of 2.10). Review 1 measured the shift at the automatic
bound (0.0147 at `n = 2000`): 0.23% of rows clipped and bias/SE 0.007 to 0.011 on L0, 1.11% and 0.10
to 0.13 on L1 (`rows/X132/review1/clip.py`); under a fixed user bound it grows like `sqrt(n)`. The
redraw reference draws from the unclipped score and recomputes the clipped weights in every draw,
so its law contains that shift and, under `H0`, a finding cannot come from the bound. Both normal
references (clustered and large-call) are centred at the plug-in null mean defined below, which
carries the shift to first order. Without a clip that centre is exactly 0, because replacing each
indicator by its score cancels the inverse weights. So one sentence serves every reference.
Whenever the bound moves a row, the note prints the measured clipped share and says "The weights are
clipped to [l, u] for x% of rows; the band is for the clipped SMD and already accounts for the clip."
A declared mechanism never clips: a declared fit refuses any `g_bounds` that would move a declared value (`moved_known_values_refusal`, `data/known_mechanism.py:603-628`), and its table records a clip share of 0. No threshold is applied: the printed share shows how
large the clip is. Testing unclipped weights was rejected because it would test a number the table
does not print.

**The reference.** Under `H0` the law of the treatment given the covariates is fixed by the score.
The SMD is a function of the treatments and of the fixed covariates, scores and base weights. The
reference is its law under `H0`, computed by Monte Carlo: `B` draws `A*` of every row's treatment
from `s(W)`, each with the SMD recomputed in full (clipped weights, tilted weights for the ATT or ATC,
Hajek means and spread). For `K` arms the draw is categorical over the score's row, so the drawn
score must be on the simplex. `Propensity` checks row sums only at two arms
(`estimators/_nuisance.py:213-226`), and armwise tilted state carries `simplex=False`
(`targeting.py:2874`). Where the score's `simplex` flag is false or a row's sum differs from 1 by
more than `1e-8`, the band columns are empty with the reason "the treatment mechanism's rows do not
sum to one, so treatments cannot be drawn from it". The score is not renormalized, because a
renormalized score is a different score.

For each row of the table, with `k_hi` and `k_lo` the draws at or above and at or below the observed
SMD,

`p = min(1, 2 min((1 + k_hi)/(B + 1), (1 + k_lo)/(B + 1)))`.

A draw that leaves an arm empty (its SMD is not finite) counts in both `k_hi` and `k_lo`, which is
conservative. On a fixed score this is a valid p-value at every `B`, because the observed treatments
are exchangeable with the draws. The row is a finding when `p < 0.05/m`. Because `0.05 = 1/20`, the
code evaluates this in integers, as `40 m (1 + k) < B + 1` for the smaller tail count `k`, so the
finding and the band below use one predicate and no floating-point comparison. A row whose observed SMD is
not finite is left out of the family, with a note.

**The band**, defined to agree with the finding. Let `k_max = ceil((B + 1)/(40 m)) − 2`, in integer
arithmetic, the largest tail count that still satisfies `40 m (1 + k) < B + 1`. `smd_null_high` is the `(k_max + 1)`-th largest draw and
`smd_null_low` the `(k_max + 1)`-th smallest, with empty-arm draws ranked as extreme in both
directions. Ties count in `k`, so a row is a finding exactly when its SMD lies strictly outside
`[smd_null_low, smd_null_high]`. The band is the range a correct score produces at the family level.
It is not centred on 0, because the clip and the Hajek ratio shift it, and it is a null band, not a
confidence interval for the SMD under an alternative.

**Draws, cost and memory.** Each draw costs about `6 n m` multiply-adds (six weighted sums per row),
with `m` the rows of the call. A `BalanceRow` is one covariate in one contrast (`balance.py:43`),
so `m` already counts the contrasts: one for a two-arm ATE, `K` for a `K`-arm ATE, `K − 1` for the
ATT or ATC (`balance.py:671-707`). A call costs `6 · B · n · m`. Review 3 timed the draw loop alone (`rows/X132/review3/cost.py`, one thread): 0.09 s
at `n = 2000`, `m = 4`; 0.47 s at `m = 20`; 8.7 s at `n = 20,000`, `m = 20`; 23 s at `n = 10^5`,
`m = 10`. The default is `B = 800 m` (at least 2,000), which leaves about 20 draws in each tail at
the threshold. The cap is a deterministic work count, a module constant `_WORK_CAP = 6 · 10^10`
(about 30 s), not a time budget, so a recorded seed replays the same table on any machine. A call
whose default work `6 · B · n · m` exceeds it uses the largest `B` within it, provided `B ≥ 200 m`,
which keeps about five draws in each tail at the threshold. The p-value is valid at any `B`; its
resolution, `1/(B + 1)`, is printed on the summary's reference line with the seed. Under `normal_clustered` or `normal_large` the line names the reference and its plug-in centre and prints no resolution or seed. If the cap would leave
`B < 200 m`, that is `n · m^2 > 5 · 10^7` (for example `n = 10^5` with 23 or more rows, or `n = 10^6`
with 8), the call falls back to the null-form normal reference, centred at the first-order `H0`
mean of the clipped SMD (the plug-in centre). For each Hajek mean, the numerator and denominator are
replaced by their expectations over the arms under `H0`:
`Σ_i Σ_a s_a(W_i) ω_i(a) G_i(a) X_i / Σ_i Σ_a s_a(W_i) ω_i(a) G_i(a)`. Here `s_a` is the unclipped score, the one the redraws draw from. If it were clipped too, the two-arm centre would be exactly 0. `ω_i(a)` is the clipped
weight row `i` would have at arm `a`, including its base weight and, for the ATT or ATC, the tilted
weight's clipped target-arm score, which stays as it is. `G_i(a)` is the contrast's group or rest
indicator at arm `a`. For `K` arms each indicator `1{A_i = a}` becomes `s_a(W_i)`. `s_X` is held at
its observed value, which is correct to first order. For a two-arm ATE this is the plug-in with each
`A_i` replaced by `s_i`. The band is that centre `± z_{1 − 0.05/(2m)} se`. The p-value is
`p = 2 Φ(−|SMD − centre|/se)`, and a row is a finding when `|SMD − centre| > z_{1 − 0.05/(2m)} se`,
so the finding agrees with the band. The clustered reference uses the same centre, the same p and
the same rule. `reference = "normal_large"` is recorded and printed with the note "this call is above the work cap for redraws, so the band uses the normal reference; pass
draws= to force redraws (about T s)". The fallback costs `O(n m)`. Its tail error is a skewness term
of order `n^{-1/2}` on a fixed score, and above the cap `n` is at least `5 · 10^7 / m^2` (125,000 at
`m = 20`, three million at `m = 4`). On L0 oracle scores at `n = 10^5` it found 0.054 at `m = 4`
(1,000 data sets) and 0.057 at `m = 20` (600), and 0.052 at `n = 2000`, `m = 4` (4,000;
`rows/X132/prototype/bignormal.py`). `n = 10^5` at `m = 4` lies far below the regime where the fallback runs
(`n ≥ 3.1 · 10^6`), so it is a conservative test point. At the automatic bound no row is clipped at
`n = 10^5`, so the centre is about 0 there (largest `|centre|/se` 0.006 over 300 data sets, review 5's
`clipnormal.py`) and those cells cannot see it. With a fixed bound of 0.05 (4.3% of rows clipped),
centring at the plug-in gave 0.040 and centring at 0 gave 0.990. The declared cell B2N gates both
bounds, with the centred-at-0 mutation as its control. The fallback runs no draws, so `draws`,
`resolution` and `seed` are None and no seed is resolved: `resolve_assessment_seed` is not called,
and `note_fresh_entropy()` does not fire. This also matches the clustered path, which ships the
normal reference at every `n`. `draws=` overrides the default, the cap and the
fallback. `draws=0` gives the SMDs with no band, and
any other value below `40 m` cannot reach a finding and raises `ValueError`. Draws run in batches
sized by a memory budget of 256 MB: `batch = max(1, floor(2^28 / (8 · 4 · n)))` draws, for the four
`batch × n` arrays alive at once (drawn treatments, weights and two products). That is 8 draws per
batch at `n = 10^6`, against the fixed 500 draws of rev 3, which would need about 2 GB at
`n = 10^5`.

**Seed.** `covariate_balance(..., random_state=None)` resolves its seed with
`resolve_assessment_seed` (`utils/random.py:71-83`), as other post-fit Monte Carlo assessments do
(`simulated_confounding.py:291`, `omitted_variable.py:4520`). An explicit seed wins, then the fit's
seed. An unseeded fit draws fresh entropy, calls `note_fresh_entropy()`, and the table records the
seed it used. The draw stream is `np.random.default_rng(SeedSequence([seed, BALANCE_TAG]))`, with
`BALANCE_TAG = 0x42414C31` ("BAL1"), a nonzero four-byte mnemonic in the convention of
`COUPLING_SEED_TAG`. A zero tag would alias `default_rng(seed)`, because `SeedSequence` pads with
zeros, and so would reuse the stream from which a study draws its data
(`tests/studies/calibration_slope_warning.py:210`). Tags 1 to 5 are taken by refute's child streams
and the latent stream (`refute.py:878-884`, `simulated_confounding.py:1030`). The tag `0x5EED` is taken
(`longitudinal/structural.py:879`). The four-byte tags
`COUPLING_SEED_TAG`, `_COLLISION_TAG = 0x434F5645` (`validation/_seeds.py:11`) and
`_SIMULATION_SEED_TAG = 0x47464D31` (`longitudinal/estimator.py:958`) differ from it. The constant
carries a comment in the style of `_simulated_confounding_survival.py:36-38` naming these tags. `CovariateBalance.seed` records the seed and the summary's
reference line prints it, so passing it back as `random_state=` replays the same bands.
`plotting.balance` already accepts a `CovariateBalance` (`plotting/_weights.py:613`). Passed one, it
draws that table's bands and does not recompute them. The docs show that form, so that a plot
matches the printed table.

Why not a normal reference. The delta-method standard error of rev 2 (empirical `var(IF_SMD)/n`)
under-covers where the weights are heavy, because the variance estimate is small exactly when few
heavy-weight rows land in a group. On L0 oracle scores at `n = 2000`, Bonferroni over `W1, W2`, the
empirical form found 0.0696 (10,000 draws; review 2 measured 0.0674) and a leverage correction
`IF_i/(1 − h_i)` 0.0677 (`rows/X132/prototype/bvar.py`). The null-form variance (the conditional
variance of the IF given `W` under `H0`, enumerated over the arms, as 2.3 does for the group
moments) removes that bias: 0.0532, with `W1` at 0.05 rejecting at 0.0487 and an SE ratio of 1.007.
But the statistic stays skewed (skewness of `SMD/se` −0.45 to −0.50 on `W1, W2` and +0.60 to +0.72 on
`W1*W2` and `W1^2`), so at the Bonferroni tail `0.0125` the per-row rates were 0.014 to 0.019 and the
family over the four rows rejected at 0.054 to 0.061 (`rows.py`, two seeds of 6,000 draws). A
one-term Cornish-Fisher correction made it worse (0.059 to 0.068, `rows_cf.py`), because the tails
are not those of a one-term expansion. On a fixed score the redraw reference is exact for any function and any `n`: on the same law it found 0.045 (1,500 draws) over the four rows and 0.052 (1,500 draws) over `W1, W2` (`rand.py`).
A larger declared `n` would hide the error rather than remove it (review 2: 0.055 at `n = 8000`),
and users run the size they have.

**Clusters.** With `cluster=` the null does not say how treatments depend within a cluster given
`W`, so independent draws would understate the variance. There the reference is normal with the
null-form variance plus the empirical within-cluster cross-products, exactly 2.3's structure:
`se^2 = (Σ_i Σ_a s_a (IF_i(a) − c_i)^2 + Σ_c Σ_{i ≠ j ∈ c} (IF_i − c_i)(IF_j − c_j)) / n^2`, with
`IF_i(a)` the influence value row `i` would have at arm `a` and `c_i = Σ_a s_a IF_i(a)`. Its band is
the plug-in centre (defined under "Draws, cost and memory") `± z_{1 − 0.05/(2m)} se`, its p-value is
`2 Φ(−|SMD − centre|/se)`, and it records `reference = "normal_clustered"`. Its draws, resolution
and seed are None, and it resolves no seed. Centring at the plug-in instead of 0 costs nothing, and
under a binding bound it keeps the clip shift from counting as a finding. Below 40 clusters the band columns are empty with `IW_FEW_CLUSTERS`'s text,
and a non-PSD cross-product gives `IW_NOT_PSD`'s. The clustered reference also serves a declared
mechanism with clusters. P0-h measures its size on LC, and the declared cell B2C reads it. Review 3's
prototype of this formula on LC at `σ_b = 2` found 0.0487 at `m = 2` and 0.0467 at `m = 4`
(`rows/X132/review3/lcbal.py`, 3,000 draws).

**The influence curve** (used by the null-form scale and the clustered reference), by the delta
method on a fixed-dimension stack of means:

- `phi_G,i = n omega_i G_i (X_i − mu_G) / Σ omega G`, `phi_R` likewise;
- for each spread arm `b`, `psi_b,i = n w_i B_i ((X_i − m_b)^2 − v_b) / Σ w B`, and
  `IF_s = (1/(2 s_X)) (1/|S|) Σ_b psi_b`;
- `IF_SMD = (phi_G − phi_R)/s_X − SMD · IF_s / s_X`.

The identity behind it: `mu_G − X̄ = P_n[(G/s − 1)(X − X̄)] / P_n[G/s]` for the ATE, so each row is a
smooth function of the scope's moments `P_n[(1{A = a}/pi_hat − 1) h]` with `h` the centred covariate
and `h = 1`. Every row also prints `smd_weighted_se`, the null-form standard error
`sqrt(Σ_i Σ_a s_a (IF_i(a) − c_i)^2) / n`, as the scale of the band (on clustered fits, the clustered
`se` above). The `IF_s` term vanishes at `SMD = 0`; section 4 holds a nonzero witness for it.

The test is conditional on the fitted score; the cross-fitting argument of 2.4 applies. Bands appear
on out-of-fold and declared mechanisms only. In sample (`cross_fit=False` with a fitted mechanism)
the columns are empty with `IW_IN_SAMPLE`'s text; on a collaborative C-TMLE working mechanism with
`IW_SELECTED`'s, adding that the working mechanism is not meant to balance the covariates it left
out; on a direct Riesz fit with the redirect of 1.2.

**On learned scores: conservative on the learner's own terms, near nominal elsewhere.** An
unpenalized out-of-fold logistic nearly solves the balance equations of its own terms, so on those
rows the observed SMD sits near the centre of the redraw law. Holding the fitted score fixed
overstates the variance only in the directions of the learner's tangent space. Review 4 reran
`rows/X132/prototype/learned_ref.py` on fresh seeds, pooled over 1,700 L0 main-terms logistic fits.
The per-row rates were 0.000 on `W1` and 0.0012 on `W2`, and 0.0129 on `W1*W2` and 0.0176 on
`W1^2`, which the learner does not fit as terms, against a nominal 0.0125. The family over the four
rows rejected at 0.029 (standard error 0.004). Earlier, smaller runs gave 0.0175 and 0.021. The docs
quote the family and per-row rates that P0-h and B2L measure.

The question is whether the conservatism on own terms costs the detection the test exists for. On
the same fits, the null-form normal reference (2.7's scale with a normal tail) rejected at about
0.045 over the four rows. On L2 (`logit pi_0 = 0.3 W1 + 0.3 W2 + c W1 W2`, main-terms logistic,
`m = 3`) the `W1*W2` row was a finding in 0.953 of 300 fits under the redraw reference and in 0.960
under the normal one at `c = 0.2` (review 4: 0.964 and 0.965 over 750), and in 1.000 under both at
`c = 0.3`. Both rates are 0 on `W1`
and `W2`. Detection is therefore the same within Monte Carlo error. The normal reference's higher
size on learned scores does not buy power, and on fixed scores it over-rejects at the Bonferroni
tail (0.054 to 0.061 at `m = 4`, above), where the redraw reference is exact. The redraw reference
stays.

The conservatism on a learner's own terms comes from the score, not from the reference. Any reference
that holds the fitted score fixed sees an SMD near zero there. A reference that accounts for the
score's estimation would need the learner's tangent space. That exists for a parametric model, as
the residual of `h` on the model terms, but not for a general learner, so it is not built. The docs
say plainly that on learned scores the test is conservative on the functions the learner fits as
terms and near nominal on other functions, and they quote B2L's measured rate. For the same reason the study declares `functions={"W1*W2": ...,
"W1^2": ...}` for its learned readings (B2L, C3b).

A flexible learner's out-of-fold weights can fail balance on most fits of a law it could represent.
Under scikit-learn's default gradient boosting on L0, the rev 2 interval excluded 0 on 99% of fits
(review 2, `b2l_fn.py`, 150 fits). That is a true statement about those fitted weights, in the sense
of 2.4, and the docs and `IW_CANNOT_SHOW` say so. Cell C5 measures it for the package's default
library as information only, never as a verdict on the learner.

**Family**: every row of the call with a finite SMD, a finite spread and a finite null scale, declared functions
included; a row is a finding when `p < 0.05/m`, and the band's level is printed (for example
"99.2%" at `m = 6`). This family is the call's own, separate from the calibration family of 2.8: a
family has to be fixed by one call's output, and a user who calls `covariate_balance` alone gets a
complete one.

Power is low where the weights are extreme, which is where 2.5's test has it: on L1 the misspecified
logistic gives a weighted SMD of −0.38 on `W1` against an empirical `sqrt(n) se` of 11.8, so
`z = −1.4` at `n = 2000` (prototype). The docs say so, and the balance-detection cell uses a law with
moderate overlap (L2).

**Default and declared functions.** The default rows are the table's own covariates
(`_covariate_columns`, `balance.py:284`: the adjustment set, one row per categorical level).
`functions=` takes a mapping of name to a callable of the covariate frame returning one finite value
per row; each becomes a row standardized by its own pooled spread, in every contrast. `CausalData`
keeps the encoded matrix, its names and `encodings`, not the source frame (`data/causal_data.py:234-244`,
`:674`, `:1034-1036`), so the frame is rebuilt: numeric columns under their retained names, and each
categorical from its `CategoricalEncoding` (indicators plus the dropped level) as one column of
level labels; a fit built with `from_arrays` (`encodings=()`, `:832`) gives the retained columns
under their names. The frame covers all rows; the recorded-treatment mask is applied after the call.
`check_covariates` drops constant and duplicated columns (`data/validate.py:633-638`), so a
categorical that lost an indicator cannot be rebuilt (its rows would read as the dropped level), and
the rebuild refuses it with `ValueError` naming the column; a declared function that reads a dropped
column fails with `ValueError` naming that column. The callable must return one finite value per
row, else `ValueError` naming the function. On a fit over time `functions=` raises `ValueError`, as
`estimand=` does (`balance.py:605-609`). On a fit whose bands are not covered (1.2, the notes above)
the declared rows are added with their SMDs and empty band columns. No squares or interactions are
added by default: the SMD table's rows are the covariates, and the inverse-weight member already
tests every function of the score.

### 2.8 The family

`CALIBRATION_FAMILY_ALPHA = 0.05` (`nuisance.py:165`) is split over `m = m_slope + m_IW`, where
`m_slope = len(_calibration_tested)` (`nuisance.py:764-786`, unchanged) and `m_IW` counts the members
in 1.1 item 1 whose label-free eligibility holds: out of fold or declared, not a collaborative
working mechanism, at least 40 clusters when clustered, and at least one group formed. The count
never reads the labels, so no member's critical value depends on another member's data; a member
that turns out `IW_NOT_PSD` stays counted, with no finding. A slope finding uses `z_{1−α/(2m)}`; an
inverse-weight finding needs `p < α/m`. The family mixes a normal interval with Monte Carlo and chi-square p-values;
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

Neither new test has the linear-remainder form. That form arises when an estimator targets a
population functional, fits a reduced regression on an estimated index, and treats conditioning on
`(index_n, index_0)` as harmless. Here the target is defined on the fitted score itself: the group
moments are `m_g(pi_hat)` and the SMD is the weighted SMD under the fitted weights, both conditional
on the training folds, so no swap from `pi_hat` to `pi_0` is made and no other nuisance enters. The
only estimated inputs besides the score are the group edges (2.4) and the means and spreads of 2.7,
handled by the delta method or, for the band, drawn afresh in every Monte Carlo draw. Verdict: no linear-remainder term, so no non-H1 cell is required. The
shipped `DRTMLE` interval keeps its own known exposure (`guide/linear-remainder-audit.md`); this part
does not change it.

### 2.12 What every reading prints that it cannot show

Printed with each inverse-weight reading and each balance table with bands (one constant,
`IW_CANNOT_SHOW`):

- "Balance on finitely many functions is a necessary condition only, and a calibrated weight can
  still be the wrong function of W."
- "The test reads the calibration of the fitted score within groups of that score, pooled over
  folds; opposite miscalibrations in two folds can cancel, and a coarsened score that is calibrated
  passes."
- "A correct learner with many covariates relative to the sample size can fail it, because its
  out-of-fold predictions are noisier than the law (the measured rate is in the docs); an efficient
  correctly specified parametric learner is conservative. A flexible learner's out-of-fold weights
  can fail the test and the balance bands on most fits of a law it could represent (the measured
  rate is in the docs); that describes those weights, not the law or the learner's quality."
- "A learned score nearly balances the functions it fits as terms, so on learned scores the test is
  conservative there and informative mainly on other functions; declare them with functions=."
- `IW_CANNOT_SHOW` becomes a function of the reading's references. A balance table prints 2.7's
  reference sentence and none of the inverse-weight reference sentences below.
- Under `reference = "redraw"` only: "The p-values redraw each indicator from the score, which is
  exact for a declared mechanism; on an out-of-fold learned score the redraw holds the score fixed,
  and its size is the measured one in the docs." Under `chi_square_clustered`: "The p-values use the
  chi-square reference with the within-cluster term; its measured member-level rate is in the docs."
  Under `chi_square_large`, the note of 2.3.
- "On DRTMLE the reading is of the initial out-of-fold mechanism, which the Q guard fluctuates."
  (DRTMLE fits only.)
- On a clipped fit, the clip sentence of 2.10 for the inverse-weight reading and 2.7's sentence for
  the balance bands under their reference. With weights, "the null variance is exact when the
  score is the propensity, and approximate when the weights carry information about its error."

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/validation/_weight_calibration.py` (new) | `WeightGroup`, `InverseWeightTest`, `InverseWeightCalibration` (section 6 fields); `groups(score, weights, floor)` (2.2); `member(name, indicator, score, weights, cluster, ...)` (2.2-2.3, 2.6); `members(result, *, treatment_role, slopes, floor=IW_FLOOR, seed=None, draws=None, statistics=True) -> InverseWeightCalibration` reading the first draw: propensity arms (`nuisance.propensity.arm(a)`, `_nuisance.py:265`; `simplex` and roles as in `nuisance.py:1096-1134`), `missingness_at_realised_arm` on recorded rows, `treatment_observation`, intermediate levels through `intermediate_density`'s `z`/`1 − z` convention (`_nuisance.py:1055-1068`) read at the realised arm; the redraw reference of 2.3 in a private `_member_draws` (rows sorted by group, `np.add.reduceat` per batch, batched by the 256 MB budget, the integer finding predicate, the chi-square fallbacks with `reference` in {`redraw`, `chi_square_clustered`, `chi_square_large`}, or None in the skip form, its own `_IW_DRAW_CAP = 2 · 10^9` drawn indicators with the `B` reduction to `200 m`) and the seam `_observed_moment` used only for the observed statistic; `member(..., draws=None)`, set by `members` once `m` is fixed; one stream per member keyed by its identity, `SeedSequence([seed, IW_TAG, zlib.crc32(name)])`; `statistics=False` builds eligibility and groups only, with `reference=None`; `inverse_weight_calibration(result, random_state=None, draws=None)` calling `nuisance_diagnostics(result, _weight_seed=random_state, _weight_draws=draws)` (one reading), whose seed `resolve_assessment_seed` resolves; constants `IW_FLOOR = 10`, `IW_TAG = 0x49575431`, `IW_MIN_CLUSTERS = 40`, the function `iw_cannot_show(references)` in place of a constant `IW_CANNOT_SHOW`, the omission constants of 1.2 |
| `src/cleverly/validation/_weight_refusals.py` (new) | `weight_tools_refusal(result, what) -> Refusal | None`, the table of 1.2, reusing `NON_TMLE_CONDITION`'s structure and `_REDIRECTS` from `_learner_refusals.py:27-39` |
| `src/cleverly/validation/__init__.py` | export `inverse_weight_calibration`, `InverseWeightCalibration`, `InverseWeightTest`, `WeightGroup` |
| `src/cleverly/validation/nuisance.py` | `NuisanceDiagnostics` (`:529`) gains `weight_calibration: InverseWeightCalibration | None = field(default=None, compare=False)` and `weight_calibration_omission: str | None`; a property `_family_size` = slopes plus tested members; `_findings` (`:800`) passes `_family_size` to `_calibration_parts` and `_calibration_finding` (`:349-406`) and appends one `ModelFinding("inverse_weight_finding", ...)` per member with `p < α/m` (the dataclass's `model` field takes the member through a small protocol, or `ModelFinding` gains `member: InverseWeightTest | None`); new `weight_calibration_frame()` and `weight_groups_frame(name)`; `nuisance_diagnostics(result, *, _weight_reading=True, _weight_seed=None, _weight_draws=None)` (`:1024`, 2.3) builds the reading after the reports (no cost on fits it refuses); `_weight_reading=False` calls `members(..., statistics=False)` before any seed is resolved; `_at_realised_treatment` (`:918`) routes to the realised-arm accessors (1.1 item 5), keeping its `not data.has_arms` branch; the intermediate report (`:1155-1166`) passes the recorded-treatment mask, as the missingness report does |
| `src/cleverly/estimators/_nuisance.py` | `NuisanceEstimates.intermediate_at_realised_arm(treatment, level)` beside `missingness_at_realised_arm` (`:992`); both return NaN, not 0, at a row whose treatment matches no arm (`:1014-1019` fills 0 today) |
| `src/cleverly/validation/_nuisance_summary.py` | the inverse-weight table (member, Wald, df, p, reference, family level, `CAL_hat`, `CAL_null`, the group of largest `|z|`, clip share), the finding note (`_finding_note`, `:137`), the omission and cannot-show notes (`_notes`, `:243`); `nuisance_repr` (`:368`) counts members; `:197` reads `check._family_size`, so `CALIBRATION_RULE` prints the joined level and model count |
| `src/cleverly/_summary/vocabulary.py` | texts `inverse_weight_finding` (warning) and `inverse_weight_cannot_show`, beside `calibration_finding` (`:1577`, `:1606`). The finding text never contains "calibration slope" (the slope study filters on it, `calibration_slope_warning.py:365`) |
| `src/cleverly/validation/_learner_assessment.py` | `_calibration_check` (`:673-730`) reads `result.diagnostics.nuisance_models()` (cached) in place of `nuisance_diagnostics(result)` at `:676`, and `_overfit_gap_check` (`:767`, call at `:879`) passes `_weight_reading=False` for both fits; `_calibration_check` reads `report._family_size`, adds one line per member ("propensity[1] inverse weights: Wald 31.2 on 9 groups, p 3e-4 by 2,000 redraws - a finding") and the values `<name>_iw_wald`, `_iw_df`, `_iw_p`, `_iw_reference`; `measured` and `would_show` name both tests; `flagged` unchanged in meaning (True when a finding fires, None when nothing is tested) |
| `src/cleverly/sensitivity/balance.py` | `covariate_balance(..., functions=None, draws=None, random_state=None)`; `BalanceRow` (`:42`) gains `smd_weighted_se`, `smd_null_low`, `smd_null_high`, `smd_weighted_p` (NaN when not covered); `CovariateBalance` (`:82`) gains `band_level: float | None`, `family_size: int`, `band_note: str | None`, `functions: tuple[str, ...]`, `draws: int | None`, `resolution: float | None`, `seed: int | None`, `reference` in {`randomization`, `normal_clustered`, `normal_large`, None}, properties `findings` (rows with `p < 0.05/m`) and `passed` (False or None); `to_frame` adds the four columns; the Monte Carlo reference of 2.7 in a private `_smd_null_draws`: matrix products over the drawn treatments in batches sized by the 256 MB budget, the default `B = max(2000, 800 m)` reduced under the `_WORK_CAP = 6 · 10^10` work count to no less than `200 m`, and above that the null-form normal fallback with `reference = "normal_large"`; both normal references share a private `_plug_in_centre` (2.7's arm-expectation form), `p = 2 Φ(−|SMD − centre|/se)`, and `draws`, `resolution` and `seed` set to None with no seed resolved, `draws=0` for SMDs only, the seed from `resolve_assessment_seed` (`utils/random.py:71-83`) spawned with `SeedSequence([seed, BALANCE_TAG])` with `BALANCE_TAG = 0x42414C31` and its comment naming the other tags, the simplex check, the band as the order statistics of 2.7, and rows with a non-finite SMD left out of the family with a note; the four `BalanceRow` fields default to NaN, so both construction sites (`:729` and `_representer_balance`, `:371`) stay valid and the covered one sets them; the IF and the null-form scale of 2.7 in a private `_smd_influence`; the `functions=` frame rebuilt from the retained columns and `encodings`, the mask and the `ValueError`s of 2.7; the clip share and the reference's sentence of 2.7 in `band_note` when the bound moves rows; `_representer_balance` (`:310`) sets the redirect note; the docstring's "no interval or test" (`:494-496`) is rewritten |
| `src/cleverly/_summary/_balance.py` | the band and p columns, the family line and the reference line (redraws: draw count, resolution and seed; `normal_clustered` or `normal_large`: the reference and its centre, no resolution or seed), the note and `IW_CANNOT_SHOW` (`balance_summary`, `:150`); `descriptive_text` (`:55`) no longer says "no interval" on covered fits; the band is labelled a null band, never an interval for the SMD |
| `src/cleverly/plotting/_weights.py` | `balance` (`:686`) draws each row's null band as a whisker from `smd_null_low` to `smd_null_high` beside the weighted marker where present (a marker strictly outside its band is a finding, by the definition of 2.7), and a footnote with the family level and the reference line of `_balance.py` (resolution and seed under redraws only); passed a `CovariateBalance` (`:613`) it draws that table and computes nothing; nothing on a fit without bands |
| `src/cleverly/assessment.py` | no new operation and no new capability row. `nuisance_models` (`:4161`) stays argument-free, and the comment at `:160-169` and its capability rows are unchanged (`accepts_random_state` stays false); `nuisance_diagnostics(result)` resolves the fit's seed (or fresh entropy) and records it on the reading, so the cache key `()` stays correct; `run_all` passes no seed; `_nuisance_item` (`:5206`) reads `findings`, so `run_all` counts the new findings with no edit; its docstring names the new reading |
| `tests/studies/calibration_slope_warning.py` | `read` (`:364`) records `report._family_size` and `rule_covers` (`:381-383`) uses it, so `covered` and `rejected` share one critical value (5.4) |
| `tests/unit/test_post_fit_assessment_battery.py` | `:1717` passes `nuisance._family_size` to `_critical_value` |
| `tests/unit/tutorial_semantics/interventions.py`, `point_treatment_tmle.py`, `cross_fitting.py` | `:288`, `:445`, `:210` recompute the printed slope interval from `_family_size` |
| `tests/unit/test_calibration_slope_rule.py` | `test_w9` (`:643-668`) is redesigned around the new critical values (a slope between 2.394 at `m = 3` and 2.4977 at `m = 4`, so one family size gives a note and the other none); `test_w13` (`:874`) is repinned at "98.8%" |
| `tests/unit/summary_fixtures/balance.py`, `tests/unit/tutorial_semantics/collaborative_tmle.py` | pinned balance text updated for the band columns and notes |
| `tests/docs_map.py` | `_weight_calibration.py` and `_weight_refusals.py` join "post-fit assessment" (`:623-639`) |
| `docs/roadmap.md` | section 7 text |

No new estimator, engine, target, estimand, option, fitted method, support key or result family.

## 4. Tests

Fast unit tests in `tests/unit/test_weight_calibration.py` (library tier, every interpreter) and
additions to `tests/unit/test_calibration_slope_rule.py`, `tests/unit/test_learner_assessment.py`
(`:472` covers the family's widening) and a new `tests/unit/test_covariate_balance_bands.py`.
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
   them changes `M`. On an in-sample missing-treatment fit with a missingness model (the only
   composition that has one; it is in sample by `composite.py:557-577`), the missingness member's
   descriptive moments and contradiction count exclude the unrecorded rows; mutation filling 0 there
   changes both. The intermediate accessor's NaN is tested directly on a `NuisanceEstimates` with an
   unmatched treatment code (a missing-treatment fit refuses an intermediate, `:579-587`).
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
    "2 models", and the test fails. A clustered member forced to `IW_NOT_PSD` stays counted. The
    three tutorial-semantics readers and `test_w9`/`test_w13` of section 3 pass at the new count.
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
21. Printing: `IW_CANNOT_SHOW` appears in every reading and every balance table with bands;
    `repr`s.

**Balance bands**

22. `IF_SMD` equals the numerical derivative of the SMD with respect to row-weight perturbation
    (`n · d SMD / d ε_i` by central differences) on a law with a nonzero SMD, for ATE, ATT and ATC
    weights, 2 and 3 arms.
23. Spread term (vanishes at `SMD = 0`): on a law with `SMD ≠ 0`, mutation dropping `IF_s` changes
    the null-form `se` by more than a named floor, and the Monte Carlo draws recompute the spread
    (mutation fixing `s_X` at its observed value changes the band).
24. Clustered reference: `se^2` equals the hand computation of 2.7 (enumerated diagonal plus the
    within-cluster cross-products of `IF_i − c_i`); mutation dropping the cross-products changes it on
    a clustered law with within-cluster correlation; below 40 clusters the columns are empty with
    `IW_FEW_CLUSTERS`'s text; the band is `± z se` around 0.
25. Family and level: the level string, `m` counting declared functions, rows with no spread
    excluded, a finding exactly when `p < 0.05/m`; `draws` other than 0 below `40 m` raises `ValueError`; `functions=` rejects a wrong length or a non-finite value with `ValueError`.
26. Notes: AdaptiveIPTW prints SMDs with empty band columns and the `API_REDIRECTION` text; the
    same for in sample, a collaborative mechanism and a direct Riesz fit; `to_frame` keeps NaN. A fit
    whose bound moves rows carries the clip share and the sentence "already accounts for the clip",
    under the redraw and the clustered references alike; a fit whose bound moves none carries neither. A
    `K = 3` fit whose drawn score is off the simplex (`simplex=False`, or a row sum off 1 by more
    than `1e-8`) has empty band columns with 2.7's reason.
27. Plot: `plotting.balance` draws band whiskers from `smd_null_low` to `smd_null_high` when bands
    exist (artists counted, ends read) and none otherwise; the honesty check reads that no whisker is
    drawn for a NaN band; passed a `CovariateBalance` it draws that table without calling
    `covariate_balance` (a spy counts zero calls).
28. Null-form scale: on a fixed array, the unclustered `smd_weighted_se` equals
    `sqrt(Σ_i Σ_a s_a (IF_i(a) − c_i)^2)/n` by hand, with `IF_i(a)` pinned to test 22's
    numerical-derivative IF; mutation using the empirical `std(IF_SMD, ddof=1)/sqrt(n)` differs, and
    mutation dividing by `sqrt(n)` again fails by a factor `sqrt(n)`.
29. Clip (nonzero witness): on an exact law with the true score and a bound that binds on a set of
    positive mass where the covariate differs, the population clipped SMD equals its closed form and
    is nonzero; mutation dropping the clip gives 0 and fails.
30. `functions=`: the callable receives the rebuilt frame (numeric columns by retained name, each
    categorical as one column of level labels rebuilt from `encodings`) over all rows of a
    missing-treatment fit (it records the frame it got), and the mask is applied after the call; a
    `from_arrays` fit gives the retained columns; a declared function reading a column dropped at
    construction raises `ValueError` naming it; a categorical whose indicator was dropped is refused
    with `ValueError`; a fit over time raises `ValueError`; on an AdaptiveIPTW fit the declared rows
    appear with SMDs and empty band columns.
31. Randomization reference: (a) exactness: on a six-row law, enumerating all 64 treatment vectors
    gives the exact conditional null law, and the Monte Carlo `p` at `B = 200,000` lies within four
    binomial standard errors of the enumerated `p`; (b) `p = min(1, 2 min((1 + k_hi)/(B + 1),
    (1 + k_lo)/(B + 1)))` on a fixed set of draws, with an empty-arm draw counted in both tails;
    (c) seeds: an explicit `random_state` wins, then the fit's seed, and an unseeded fit records a
    seed (and notes fresh entropy, observed inside `recording_marks()`) that, passed back, replays the same band and `p`; (d) the draws come from the unclipped score and the weights from the clipped one:
    on a law where the bound binds, mutation drawing from the clipped score changes the band; (e) a
    `K = 3` ATT fit draws from the arms' simplex and recomputes the tilted weights per draw; mutation
    holding the weights at the observed arms changes the band; (f) agreement: over many fixed draw
    sets, including ties and empty-arm draws, a row is a finding exactly when its SMD lies strictly
    outside `[smd_null_low, smd_null_high]`, with both evaluated by the integer predicate
    `40 m (1 + k) < B + 1`, including the case `m = 11`, `B = 3079`, where a floating-point rule
    disagrees; (g) a row whose observed SMD is not finite is left out of
    the family with its note, and `m` drops by one; (h) memory: `_smd_null_draws` called on arrays (no fit) at
    `n = 200,000` with `draws = 40 m` keeps its peak traced allocation (`tracemalloc`) under the 256 MB budget plus a
    named margin; (i) cost: with `_WORK_CAP` monkeypatched to a small value on a small fit, a call whose
    default work exceeds it runs with the reduced `B` that the formula gives and prints its resolution;
    one that would need `B < 200 m` uses the normal fallback (`reference = "normal_large"`, the
    note, `draws`, `resolution` and `seed` None, no seed resolved, `note_fresh_entropy()` not fired,
    `p = 2 Φ(−|SMD − centre|/se)`, a finding exactly when the SMD lies outside the band). The centre
    witness runs on a fit whose bound binds, where the hand plug-in centre is at least `0.5 se` from
    0. It covers a two-arm ATE, a `K = 3` ATT and a base-weighted fit, and the centre equals the hand
    arm-expectation form of 2.7. On each of these fits, redraws are also forced (`draws = 4000` at small `n`), and the mean of the drawn SMDs equals the plug-in centre within four Monte Carlo SEs plus an `O(1/n)` allowance of `5/n`. This checks the spec against the `H0` law, not only the code against a hand copy. Mutation centring at 0 changes the band and fails, and the same
    witness runs on a clustered fit; `draws=` forces redraws past the cap; `draws=0`
    gives SMDs only; (j) streams: for several roots the balance stream differs from
    `default_rng(root)`, from refute's `_generated_child_seeds` for every tag, and from the latent,
    coupling, `_COLLISION_TAG` and `_SIMULATION_SEED_TAG` seeds, and `BALANCE_TAG` differs from every
    named tag, in the style of `test_simulated_confounding_survival.py:850-859`.

32. Inverse-weight reference:
    - (a) exactness: on a six-row law, enumerating all 64 indicator vectors gives the exact null law
      of `W`, and the Monte Carlo `p` at `B = 200,000` lies within four binomial SEs of the
      enumerated `p`;
    - (b) `p = (1 + k)/(B + 1)` with ties counted, and a finding exactly when `20 m (1 + k) < B + 1`,
      including a `B` where `(B + 1)/(20 m)` is an integer;
    - (c) seeds: explicit, then the fit's, and an unseeded fit records a seed (fresh entropy noted
      inside `recording_marks()`) that replays the same `p`. `nuisance_models()` is argument-free,
      and on a seeded fit its p-values equal `inverse_weight_calibration(result)`'s. On an unseeded
      fit, passing the recorded seed reproduces them. A second `nuisance_models()` call returns the
      cached reading. `validate_result` on an unseeded fit notes fresh entropy inside
      `recording_marks()`. Swapping the member order leaves each member's `p` unchanged, and
      changing one member's `B` by `draws=` leaves the others' unchanged (identity-keyed streams).
      On an unseeded fit, the `learners()` `calibration` values (`_iw_p`) equal
      `nuisance_models().weight_calibration`'s. `learners()` makes exactly one reading (a counter on
      `_member_draws`), and the standalone call makes one. On a seeded point fit an evicted
      `nuisance_models` answer is recomputed bit for bit (the existing W1 witness,
      `test_assessment_cache_budget.py:177`, with the reading in its sweep). The test asserts that
      the sweep includes a kind whose tested members draw (`known_score` or `drtmle`), so a SUBSET
      change that drops both fails; the in-sample and selected kinds have only omissions. On an
      unseeded fit the entry is not evictable;
    - (d) a clustered member uses the chi-square reference with `reference = "chi_square_clustered"`
      and `draws`, `resolution` and `seed` None; `draws > 0` on a clustered fit raises `ValueError`;
      `draws=0` on a clustered fit gives the statistics with no p-value; `chi_square_large` also
      resolves no seed;
    - (k) skip form (restated at implementation, impl-notes-rev13 item 1): on a real binary fit
      (2 tested members) and a real 3-arm fit with missingness (4 tested members),
      `_weight_reading=False` gives the same number of tested members and the same `_family_size`
      as the full reading, and the `_member_draws` counter stays at zero (the full reading draws).
      Mutation controls act on the code paths, not on values built in the test: the design test
      runs the slope study's `read` on a study fit and asserts no draws, 4 tested and z = 2.4977;
      with the reading dropped, tested falls to 2 and z to 2.2414 and the test fails. The
      learner-assessment test counts `_member_draws` during the overfit-gap check, and fails if
      either `_overfit_gap_check` call takes the full reading. On an unseeded fit,
      `_weight_reading=False` notes no fresh entropy inside `recording_marks()` and records
      `seed=None`;
    - (e) with `_IW_DRAW_CAP` monkeypatched small: the reduced `B` equals the formula's value and
      its resolution is printed; below `200 m` the reading falls back to `chi_square_large` with its
      note; `draws=` forces redraws past the cap; `draws=0` gives no p-value; `draws` below `20 m`
      raises `ValueError`;
    - (f) a contradiction row gives `p = 0` under every reference;
    - (g) mismatch witness: mutation of `_observed_moment`'s arm-1 denominator to `1/(1 − s)`,
      with the draws unchanged, gives a finding on a correct exact law. Mutation applied to both
      the statistic and its draws does not, because that is still a valid test, so M1 reads the
      mismatch form;
    - (h) `IW_TAG` joins 31(j)'s aliasing test, distinct from `BALANCE_TAG`, `0x5EED` and every
      named tag; both new seeding sites are in `_SAFE` (`test_assessment_cache_budget.py:836`), and
      that test passes;
    - (i) the redraw sentence appears only under `reference = "redraw"`, and the clustered and
      large-call texts only under their references. A balance summary carries 2.7's reference
      sentence and none of the inverse-weight ones;
    - (j) agreement: on a fixture with weights, unequal groups and a clipped row, the draw routine
      applied to the observed indicator vector reproduces `_observed_moment`'s moment and `W` to
      `atol = 1e-12`.

Run before handoff: `pytest -q -n auto --dist loadgroup`, `nox -s docs`, ruff over the tree, mypy,
and the slow cells (`pytest -q tests/unit/test_documentation_runtime.py -k <stem> -m slow`) of the
notebooks whose printed text changes: `collaborative-tmle`, `plots`, `twins-causal-inference` and
`randomized-pilot` (balance tables gain band columns), `cross-fitting`, `point-treatment-tmle`,
`interventions` and `learner-choice` (the slope level and model count move with the family).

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
| L0 | `logit pi_0 = −1 + 0.8 W1 + 0.8 W2` | oracle (returns `pi_0`), an unpenalized main-terms logistic (correct), and the package default library (`default_library`, `learners/library.py:44`: gradient boosting, random forest and lasso; information only) | size, false alarm, and the flexible-learner reading |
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
| P0-c detection on L1 (rerun at rung 0.8 with the redraw reference) | the 500 fits | `propensity[1]` rejects at `0.05/4` in at least 90% (prototype at `n = 2000`: 100% for arm 1, 97% for arm 0; at `n = 1000`: 93% and 62%). If not, raise the interaction coefficient in steps of 0.2 and repeat P0-a to P0-c |
| P0-d reference size (rerun) | 10,000 oracle draws each of L0 and of L1 at floor 10, statistic alone through the shipped `member` with the redraw reference at its default `B` (`m = 4`); 10,000 L1 oracle draws at `n = 10^5`, with `_IW_DRAW_CAP` patched so the member falls back to `chi_square_large` | the member-level rejection at `0.0125` has a 99% upper bound at most 0.01875 on both laws (pass probability 0.997 at an exact 0.0125). The reference is exact on oracle scores, so a failure is a code defect, fixed before the declaration. The fallback's member-level rate decides whether S1N is gated, and if so sizes its R (2.3; review 9's prototype: 0.0140 over 3,000 draws). Rev 8's run (chi-square reference: L0 0.0143 at floor 5 and 0.0134 at floor 10, L1 0.0160 at both) stopped P0 and led to the redraw reference (2.3) |
| P0-e cluster control | 2,000 LC draws, oracle | the member with the cross term dropped rejects at 0.05 in at least 15%; if not, raise `σ_b` by 0.5 and repeat |
| P0-f balance law | population fit on 10^6 rows of L2 | choose `c` so that the computed power of the `W1*W2` row (Bonferroni over 3 rows, two-sided, normal approximation with the null-form variance) is in [0.88, 0.95] at `n = 2000` (prototype: `c = 0.6` gives `z = 10.7`, so `c` near 0.2); then confirm it by measuring the redraw reference's power on 300 L2 logistic fits at that `c`, and give the design test that measured power for B3 (prototype at `c = 0.2`: 0.953 of 300, `learned_ref.py`) |
| P0-g SMD SE ratio | 1,000 L0 oracle fits | the ratio of the mean null-form `se` of `W1` to the SD of its SMD between 0.90 and 1.10; outside, diagnose before declaring. The measured ratio and its bootstrap dispersion are recorded; the design test computes B1's pass probability at that ratio, not at 1 (prototype: 1.007, `bvar.py`) |
| P0-h balance size | 2,000 L0 oracle draws of the statistic alone (no TMLE fit) with the randomization reference, rows `W1, W2` (`m = 2`) and `W1, W2, W1*W2, W1^2` (`m = 4`); 2,000 LC draws with the clustered normal reference (`m = 2` and `m = 4` with the two functions); 500 L0 main-terms logistic fits with the two functions declared (`m = 4`); 2,000 L0 data sets at `n = 10^5` under the large-call normal fallback, at `m = 4` and at `m = 20` (16 null covariates added), and at `m = 4` with a fixed bound of 0.05. All run on B2N's cross-fitted oracle-learner fit (a declared fit refuses the fixed bound) through the shipped path with `_WORK_CAP` patched | L0: each rate's 99% upper bound at most 0.075 (pass probability 0.9877 for an exact test at 0.05). The reference is exact on oracle scores, so a failure is a code defect, fixed before the declaration. LC: the 99% upper bound at most 0.075, else the clustered band ships descriptive and the docs quote the rate. The logistic family rate and per-row rates are recorded for the docs, and the design test computes B2L's pass probability at the family rate. The fallback rates are recorded, and the design test computes B2N's pass probabilities at them. The null-form normal family rate on the 500 logistic fits is recorded for the docs, as the learned-score rate that applies above the cap. The empirical-variance and null-form normal rates are recorded for the docs (prototype: 0.052 (1,500 draws) at `m = 2` and 0.045 (1,500 draws) at `m = 4` by randomization; at `m = 2`, 0.0696 empirical and 0.0532 null-form normal; the main-terms logistic at `m = 4`, 0.029 over 1,700 fits, review 4) |

Rev 8's P0 already ran P0-a, P0-b and P0-e. Recomputed from `p0/p0-records.parquet` at floor 10:
- P0-a passes at rung 0.8: mean slope 0.997, slope-rule rate 0.
- P0-b passes: population gap 1.57 against at least 0.25, and the lowest group has the largest
  `|z|` in 0.998 of fits.
- P0-c passed under the chi-square reference: `propensity[1]` 0.996 at `0.0125`, arm 0 0.964.
- P0-e passes at `σ_b = 2`: the dropped-cross-term rejection was 0.203, lower bound 0.183.

The reference change affects only the unclustered members' p-values. Only P0-d and P0-c rerun, on
the same seeds; P0-a, P0-b, P0-e and P0-f to P0-h stand. The rung, `σ_b = 2` and `c = 0.18` are
fixed.

P0 also records, for the docs and not as gates: the empirical-variance alternative's size on L0 and
L1 oracle (expected over-rejection), the unweighted-residual comparator on L1, the weighted and
clustered sizes, LH's inverse-weight rate at the member level (`propensity[1]` at 0.05) and under the
shipped rule on 300 fits, and one CTMLE and one DRTMLE fit's reading.

P0-f computes power with the null-form normal approximation, which the randomization reference
matches to first order.

### 5.3 The declared study

| cell | law, learner | quantity | rule (one-sided 99% Clopper-Pearson bounds) | R | pass probability |
| --- | --- | --- | --- | --- | --- |
| S1 `size_oracle` | L0 oracle | `propensity[1]` rejects at 0.05 (redraw reference, exact on the oracle) | upper bound ≤ 0.075 | 16,000 (plan 3,200; raised at the declaration) | 0.9998 at a true rate 0.05; 0.9875 at 0.055 |
| S2 `rule_oracle` | S1's fits | any inverse-weight finding under the shipped rule (`m = 4`) | upper bound ≤ 0.05 | 16,000 (plan 3,200; raised at the declaration) | 1.000 at 0.025 (the Bonferroni share); 0.9998 at 0.03 |
| S3 `size_cluster` | LC oracle | `propensity[1]` rejects at 0.05 (clustered chi-square reference) | upper bound ≤ 0.075 | 40,000 (plan 3,200; raised at the declaration) | as S1; 1.000 at P0-e's 0.0545 |
| S3c `cluster_term` (control) | S3's fits, cross term dropped | rejects at 0.05 | lower bound above 0.075 | 40,000 | ≈1 at the P0-e floor 0.15 (lower bound about 0.134) |
| S4 `size_weighted` | LW oracle | `propensity[1]` rejects at 0.05; on oracle scores the diagonal term `w^2(1 − s)/s` is exact under any weights, so S4 checks the weighted arithmetic, not the calibration-only approximation of 2.3 | upper bound ≤ 0.075 | 3,200 | as S1 |
| F1 `false_alarm_learned` | L0 logistic | any inverse-weight finding (`m = 4`) | upper bound ≤ 0.05 | 2,000 | 1.000 at 0.01; 0.987 at 0.03 |
| M1 `arm_mutation` (control) | F1's fits, arm-1 weight `1/(1 − s)` in `_observed_moment` (the observed statistic only), the shipped redraw reference unchanged (a mismatch between statistic and reference; the same mutation in both is still a valid test, test 32(g)) | any inverse-weight finding of the mutated statistic. A seam control: it shows the observed statistic goes through `_observed_moment` and the redraw reference is live and detects a mismatch; a consistent arm-weight error in both is invisible to every cell, and the arm weight is witnessed by the unit tests `test_the_arm_one_denominator_is_its_own_score`, `test_only_the_miscalibrated_arm_column_moves`, `test_reading_the_arm_column_off_by_one_fails_the_arm_witness` and `test_the_report_reads_every_arms_own_column` (`tests/unit/test_weight_calibration.py`) | lower bound ≥ 0.80 | 2,000 | 1.000 (prototype rate 1.0) |
| D1 `detection` | L1 logistic | any inverse-weight finding (`m = 4`) | lower bound ≥ 0.80 | 1,000 | 1.000 at 0.88 or more; 0.964 at 0.85 |
| B1 `balance_se` | S1's fits | ratio of the mean null-form `se` of `W1` to the SD of its SMD: the printed scale and the diagonal of the clustered reference (the redraw bands do not use it) | 99% bootstrap interval in [0.93, 1.07] | 16,000 (plan 3,200; raised at the declaration) | computed by the design test at P0-g's measured ratio and dispersion; R is raised, or the scale diagnosed, before the declaration if it falls below 0.90 |
| B2 `balance_size` | S1's fits | any balance finding on `W1`, `W2` (randomization reference, `m = 2`; exact under the oracle) | upper bound ≤ 0.075 | 16,000 (plan 3,200; raised at the declaration) | 0.9998 at 0.05; recomputed at P0-h's rate |
| B2C `balance_size_cluster` | S3's fits (LC oracle, no new fits) | any balance finding under the clustered normal reference, at `m = 2` (`W1`, `W2`) and at `m = 4` (with the two functions declared), each gated | upper bound ≤ 0.075, each | 40,000 | 0.9998 each at 0.05; recomputed at P0-h's LC rates (review 3 prototype: 0.0487 and 0.0467, `lcbal.py`) |
| B2N `balance_size_large` | L0 at `n = 10^5`, cross-fitted `TMLE` whose treatment learner is the oracle (it ignores its training rows and returns `pi_0(W)`, so the score is fixed and does not depend on the treatments), with a cheap main-terms outcome learner. A declared-mechanism fit cannot carry the fixed-bound cell, because it refuses a bound that moves a declared value (2.7), so all three cells use this fit, for one path. The fallback is reached through the shipped path: `covariate_balance` on that fit with `_WORK_CAP` patched so the call falls back, and the cell reads the returned `CovariateBalance` and asserts `reference == "normal_large"` (the cells sit below the threshold: `n m^2` is `1.6 · 10^6` and `4 · 10^7`) | any balance finding at `m = 4` (automatic bound), at `m = 20` (16 null covariates added), and at `m = 4` with a fixed bound of 0.05 (4.3% clipped), each gated; control: the bound-0.05 statistic centred at 0 | upper bound ≤ 0.075, each; control lower bound ≥ 0.50 | 5,000 each | 0.9999 at 0.054, 0.997 at 0.057, 1.000 at 0.040 (review 5's `pp5.py`); control 1.000 at 0.99; recomputed at P0-h's rates |
| B2L `balance_size_learned` | F1's fits (L0 logistic) with `functions={"W1*W2", "W1^2"}` declared, functions the main-terms logistic does not fit as terms | any balance finding (`m = 4`: `W1`, `W2` and the two functions) | upper bound ≤ 0.075 | 2,000 | 0.9877 at 0.05; recomputed at P0-h's logistic rate (prototype, randomization reference: 0.029 over 1,700 fits, review 4, `learned_ref.py`) |
| B3 `balance_detection` | L2 logistic | the `W1*W2` row is a finding (`m = 3`: `W1`, `W2`, `W1*W2`) | lower bound ≥ 0.80 | 1,000 | 1.000 at the P0-f target 0.88 or more; recomputed at P0-f's measured redraw power |
| C1 `slope_comparison` | D1's fits | the slope rule's warning rate | descriptive (expected near 0) | - | - |
| C2 `unweighted_comparison` | D1's fits | the unweighted residual on the same groups at `0.05/4` | descriptive | - | - |
| C3 `many_covariates` | LH logistic | `propensity[1]` rejection at 0.05, any inverse-weight finding under the shipped rule, and the slope finding rate | descriptive; the docs quote it | 1,000 | - |
| C3b `balance_many_covariates` | C3's fits with the same two functions declared | any balance finding (`m = 20`: the 18 covariates and the two functions) | descriptive; the docs quote it | - | - |
| C5 `flexible_learner` | L0 with the package default library | any inverse-weight finding (`m = 4`), any balance finding on `W1`, `W2` (`m = 2`) and with the two functions (`m = 4`) | descriptive, information only (no learner is certified or failed); the docs and `IW_CANNOT_SHOW` quote it | 300 | - |
| C4 `member_level` (three declared cells at implementation: `C4` oracle redraw, `C4__cluster` clustered chi-square, `C4__learned` learned redraw) | S1's, S3's and F1's fits | `propensity[1]` rejection at `0.05/4` on each: oracle redraw, clustered chi-square (quoted in the clustered note and the docs), learned redraw (quoted as the learned-score size; review 9: 0.002 at `n = 2000`, 0.006 at `n = 500`) | descriptive | - | - |
| S1N `size_large` | L1 oracle (the heavy-tailed law) at `n = 10^5`, statistic alone through the shipped `member` with `_IW_DRAW_CAP` patched so it falls back (`reference == "chi_square_large"` asserted) | `propensity[1]` rejects at the member level `0.0125` | upper bound ≤ 0.01875, gated only if P0-d's 10,000-draw upper bound is at most 0.01875 (else the descriptive form, 2.3) | 40,000 when gated | 1.000 at 0.014, 0.97 at 0.016, 0.991 at the admission edge (review 11); descriptive form (2.3): if P0-d's upper bound is at most 0.04, member rate recorded with a 99% upper bound ≤ 0.05 at R = 10,000, at least 0.99 at any rate up to 0.04; above 0.04, rate recorded with no gate |

Pass probabilities are exact binomial computations against one-sided 99% Clopper-Pearson bounds
(`beta.ppf(0.99, k + 1, R − k)` for a ceiling, `beta.ppf(0.01, k, R − k + 1)` for a floor), and the
design test uses the same convention. The values in the
table are at the reference rates; the design test recomputes every gated cell's probability at P0's
measured rate (S1, S3 and S4 at P0-d's member rate, S1N at P0-d's fallback rate, B1 at P0-g's ratio, B2, B2C, B2N (its three size cells and the control's floor) and B2L at P0-h's
rates, D1 at P0-c's, B3 at P0-f's measured redraw power), and their product, from the declared R, ceilings and floors. Any
cell below 0.90 has its R raised, or its design diagnosed, before the declaration. The verdict cells register validation-grid rows
for `point` inverse-weight calibration (S1-S4, S1N, F1, D1, M1, S3c) and for point balance bands
(B1, B2, B2C, B2N, B2L, B3). Each calibration or size cell passes with probability at least 0.90 at its reference rate.
At the reference rates the product over the gated cells is about 0.94 (B2L at 0.9877, B1 taken at
0.95 until P0-g), and about 0.90 with S1, S3 and S4 at 0.055. When gated at R = 40,000, S1N enters the product at 0.97 or more at a true rate up to 0.016,
which gives a floor of about 0.94 · 0.97 ≈ 0.91. Even at 0.90 the floor is about 0.85. The
descriptive form's size gate enters at 0.99 or more (1.000 at any rate its branch admits). The design test's
product at the measured rates governs.

**Declared allocation (rev 13.3, P0 rerun at `a391964d`, `rows/X132/p0-reading-2.md`, study
review `rows/X132/study-review-declared.md` finding 1).** The sizing rule is family-wise and
averages over the pilot's uncertainty: each gated rate cell's pass probability is the beta-binomial
mass of its passing counts under the Jeffreys posterior `Beta(k + 1/2, n - k + 1/2)` of its P0
count; B1's is averaged over `N(0.9947, 0.0223^2)`, P0-g's ratio and bootstrap SD; a cell exact
on the oracle score is read at `min(P0 rate, limit)`, with the limits `EXACT_LIMITS` (S1 and S4
100/2001, S2 50/2001, B2 0.05). The product over every gated cell must be at least 0.95, counts in
multiples of 400 and none below this table's. At rev 13.2's counts (L0 3,200, LC 5,600, sized at
P0's point rates) it is 0.68. Declared: L0 oracle 16,000 and LC oracle 40,000, product 0.952
(B1 0.982, B2C `m = 4` 0.980, B2C `m = 2` 0.997, S3 0.999, B3 0.995). The allocations with the
fewest keys that meet 0.95 (for example 18,800 and 31,600, or 16,000 and 36,000) sit at
0.9500-0.9504; 16,000 and 40,000 keeps a margin of 0.002 against the rule's own approximations
(the Jeffreys prior, a normal on B1's ratio, cells taken as independent). Declared fits: 64,200 at
`n = 2000` besides C5. C5 fits single-threaded (`threadpool_limits(1)`; the declared run holds every
thread variable at 1) and measures 39 s a key. CPU estimate: about 9.0 CPU-hours (L0 oracle 1.2,
LC 0.63 at 0.057 s a key, C5 3.25, B2N 2.37, the rest 1.5), within the 12 CPU-hour budget.

**Red-cell reading** (`guide/studies.md`, "Red cells"; floors never move to pass a draw):

- S1, S2 or S4 red: a code defect, because the redraw reference is exact on oracle scores; it is
  fixed and only the affected cell reruns.
- S3 red: the clustered chi-square reference does not hold size at 0.05. Clustered members print
  the statistic as descriptive, with no finding and with the measured rate, until a fix and a fresh
  declaration.
- S1N red: the large-call fallback does not hold the member level. Calls above the cap print the
  statistic as descriptive, with no finding and with the measured rate.
  `inverse_weight_calibration(result, draws=...)` still forces redraws.
- S1N's descriptive gate red (the measured member rate's upper bound above 0.05): calls above the
  cap print the statistic with no p-value and the measured rate, the docs say that the fallback
  does not hold 0.05 at the member level and point to `draws=` (2.3), and the grid gets no S1N row.
- S3c red (the control does not fail): the cluster law is too weak to witness the term; that is a
  design defect, fixed by a stronger `σ_b` under a fresh declaration.
- M1 red (the mutated statistic is not detected): the observed statistic no longer goes through
  `_observed_moment`, or the redraw reference is dead. A code defect, fixed before any fresh
  declaration. M1 says nothing about the arm weight, which the unit witnesses cover.
- B1 with lost fits: the accounting fills them with the shared SE-ratio candidate set (SEs at the
  survivor extremes, SMDs at their mean or vertex splits) and B1 passes only if every fill passes.
- F1 red: the false-alarm claim on learned correct fits is not licensed; the finding still ships
  (it is a true statement about the fitted scores), the docs quote the measured rate.
- D1 or B3 red: the detection rate is reported as measured; the readings stay findings-or-nothing
  and the docs quote the rate.
- B2 red: a code defect, because the randomization reference is exact on oracle scores; fixed,
  and only B2 reruns.
- B1 red: the printed `smd_weighted_se` column and the clustered band ship descriptive until a fix
  and a fresh declaration; the redraw bands do not use that scale and stay.
- B2C red: the clustered band ships descriptive (no grid row for clustered fits), and the docs
  quote the rate.
- B2N red at the automatic bound (`m = 4` or `m = 20`): the fallback is withdrawn, calls above the cap get empty band columns with
  the cost note, and the docs quote the measured rate and the threshold `n · m^2 > 5 · 10^7`, with
  the time a forced `draws=` takes there. B2N's control red (centring at 0 does not fail): the
  witness law does not see the centre, which is a design defect, fixed under a fresh declaration.
- B2N's fixed-bound cell red: the plug-in centre is not shown to carry the clip shift. The fallback
  is withdrawn as above. On clustered fits the clip note reverts to "under a correct score the
  clipped weights do not balance exactly, so a finding here can come from the bound." Both stay so
  until a fix and a fresh declaration.
- B2L red: the balance bands ship descriptive (no grid row) until a fix and a fresh declaration.

**CPU budget.** Measured at `475340fe` on this machine: a binary-outcome point `TMLE` with logistic
learners and ten folds takes 0.07 to 0.11 s at `n = 1000` to 4000, and `nuisance_models()` 0.01 s.
With data generation and the new reading, about 0.15 s per replicate; the randomization reference
adds about 0.3 s per `covariate_balance` call at `m = 4` (measured). Declared study: 3,200 fits each
of L0 oracle, LC and LW (their controls reread the same fits), 2,000 of L0 learned, 1,000 each of L1,
L2 and LH: 14,600 fits, about 0.6 CPU-hours, plus 8,200 balance calls (S1, F1, L2, LH) at about
0.7 CPU-hours, plus C5's 300 default-library fits at an estimated 30 s each, 2.5 CPU-hours, plus B2N's 15,000
cross-fitted oracle-learner fits at `n = 10^5` (the oracle learner costs nothing; ten main-terms
outcome fits and the `O(n m)` fallback, an estimated 1 s each), about 4 CPU-hours. The redraws add about 0.1 to 0.15 s to each of the 14,600 fits at `n = 2000` that compute the nuisance reading, about 0.6 CPU-hours, and S1N's 40,000 statistic-only draws at `n = 10^5` when gated (chi-square, about 0.08 s each) add 0.9 CPU-hours (the descriptive form's 10,000 add 0.22). The declared total is about 9.3 CPU-hours. B2N's `n = 10^5` fits call `covariate_balance` only and never compute the nuisance reading. Budget 12 CPU-hours. P0: 500 + 2,000 + 1,500 fits, 20,000 redraw statistic-only draws for P0-d's rerun (two members, about 0.06 s each, 0.7 CPU-hours) plus 10,000 at `n = 10^5` (about 0.22 CPU-hours), 500 L1 refits for P0-c's rerun, the original 40,000 draws for the floor and 10,000 for
P0-h (its LC draws use the cheap normal reference), 300 L2 fits with redraws for P0-f, and 6,000 oracle-learner fits at `n = 10^5` for the
fallback (about 1 s each), about 3.9 CPU-hours; budget 5. Section 5.4: 4 CPU-hours. Total budget 21 CPU-hours, about 5.5 hours
on 4 vCPU; it runs where `guide/studies.md` ("Where a study
runs") puts it.

### 5.4 Regenerating the calibration-slope-warning property cells

The rule's family on those fits grows from 2 to 4 (their known or logistic propensity is out of
fold, so both arms' members are tested), so the slope's critical value moves from 2.2414 to 2.4977.
The property study (`tests/studies/calibration_slope_warning_properties.py`, 10,000 replicates per
cell, `:44`; 5 `warning_rate` laws and 2 `power` laws, `calibration_slope_warning.py:119-126`) is
regenerated in the X132 PR. Before the run, `read` (`:360`, its
`nuisance_diagnostics` call at `:362`) was changed to record `report._family_size`, and
`rule_covers` (`:381-383`) to use it. The study has run: `f903dcba` at `12405ff5`, and all 11 cells
pass. Its cells read only the family size, whose inverse-weight count is label-free eligibility
(2.8). The rev 9 change of reference leaves that count, and so every cell, unchanged, so no rerun
is needed. Because `read` records the family size and `rule_covers` uses it, the `covered` column and the finding share one critical value.
Expected: `warning_rate` cells lower (more conservative) and still pass,
`fixed_band` controls unchanged (they read pooled slopes), `power` cells near 1. Cost: 70,000
three-fold fits at `n = 2000`, about 0.5 CPU-hours at a measured 0.025 s per fit plus read (study review, N2); budget 4. With the redraws, `read` (`:362`) calling the full reading would add about 0.1 s per fit (about 2.3 CPU-hours in all). It passes `_weight_reading=False`, which keeps `_family_size` exact, so a future rerun costs what the first one did. The primaries (`replicates.parquet`)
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
| `cleverly.sensitivity.covariate_balance` (point) | supported: band and p columns, family, `functions=`, `draws=`, `random_state=` with a recorded seed; on non-TMLE, in-sample, collaborative and direct-Riesz fits the columns are empty with the note; on a fit whose bound moves rows the note prints the clip share and the reference's sentence (tests 22-31) |
| `covariate_balance` (fits over time) | unchanged: `balance_over_time` bands are Part B on longitudinal fits and Part C on continuous-time survival fits; `functions=` raises `ValueError` there (test 30) |
| `cleverly.validation.inverse_weight_calibration` | new; refusals as 1.2 (test 19) |
| `plotting.balance` | supported: band whiskers from `smd_null_low` to `smd_null_high` where bands exist; passed a `CovariateBalance` it reuses it (test 27); the plot result matrix (`tests/unit/test_plotting_result_matrix.py`) keeps every `balance` cell as it is (`draws`, or the continuous-treatment `DataError`, or `R2`), so no matrix entry changes |
| `plotting.calibration`, `forest`, `curve`, `influence`, `overlap`, `weights`, `learners`, `repeats`, `bootstrap`, `sensitivity`, `confounding`, `targeting`, `zipper`, `notes` | unchanged: none reads the new fields |

`KINDS` (`tests/unit/_capability_sweep_support.py:3739`): no kind added. The sweep checks capability
rows against calls; no row changes and no fit kind is new. The reading's reach over fit kinds is
pinned by tests 16-19 instead.

New public names: `cleverly.validation.inverse_weight_calibration`, `InverseWeightCalibration`
(fields `tests`, `omissions`, `n_repeats`, `reported_repeat`, `evaluation`, `floor`, `reference` in {`redraw`, `chi_square_clustered`, `chi_square_large`, None (the skip form)}, `draws`, `resolution`, `seed`, `cannot_show`;
methods `to_frame`, `groups_frame`, `summary`, `passed` property), `InverseWeightTest` (fields `name`,
`mechanism` in {`propensity`, `missingness`, `treatment_observation`, `intermediate`}, `level`,
`role` in {`estimated`, `declared`, `collaborative_working_model`}, `statistic`, `df`, `p_value`,
`tested`, `finding`, `chi_square_error`, `chi_square_error_null`, `groups`, `contradictions`,
`bound`, `clipped_share`, `omission`), `WeightGroup` (`lower`, `upper`, `n`, `expected`, `observed`,
`moment`, `z`, `clipped_share`); `NuisanceDiagnostics.weight_calibration`,
`.weight_calibration_omission`, `.weight_calibration_frame()`, `.weight_groups_frame()`;
`BalanceRow.smd_weighted_se`, `.smd_null_low`, `.smd_null_high`, `.smd_weighted_p`;
`CovariateBalance.band_level`, `.family_size`, `.band_note`, `.functions`, `.draws`, `.resolution`,
`.seed`, `.reference`, `.findings`, `.passed`; `covariate_balance(functions=, draws=, random_state=)`; `inverse_weight_calibration(result, random_state=, draws=)` (`diagnostics.nuisance_models()` stays argument-free); `InverseWeightTest.reference`. No support-key value.

## 7. Docs

Pages that change (then `python -m tests.docs_impact --worktree --body-file <draft>` decides the
rest):

- `docs/roadmap.md`: the table line and the section below.
- `docs/technical-reference/validation-methods.md`: "Nuisance model quality" (`:428`) and
  "Calibration-slope rule" (`:593`): the family now counts the inverse-weight members; a new
  subsection "Inverse-weight calibration" after it (moment, groups and floor, null variance, the
  redraw reference and why it replaced the chi-square one, its fallbacks and seed, the
  cross-fitting null, the slope's blind spot, the clip rule, the first-draw rule, the refusals, what
  it cannot show, the measured rates); "Positivity and overlap" (`:25`) and the table at `:772`: the
  balance bands (the null, which is exact for a declared mechanism and measured on learned scores,
  where the test is conservative on the functions the learner fits as terms and near nominal on
  other functions, with B2L's measured rates quoted for calls that run redraws, and P0-h's
  null-form normal family rate quoted, with one sentence saying so, for learned-score calls above the
  cap, which use the normal reference; the
  randomization reference and why it replaced a normal one; the clustered form; the cost formula
  `6 · B · n · m`, the work cap, the large-call normal fallback and its threshold
  `n · m^2 > 5 · 10^7` with B2N's measured rates, and `draws=`; the seed rule; passing the table to `plotting.balance` so the plot matches
  it).
- `docs/technical-reference/nuisance-learners.md`, "Checks of one fit's learners" (`:343`) and "What
  the checks do not establish" (`:406`): the new test, led by the user-picks-and-validates principle;
  no wording that a learner passed.
- `docs/user-guide/assessment.md` (`:265-290`): the balance band and the inverse-weight reading;
  `:322`, whose example slope finding prints "97.5% interval" and becomes 98.8% at `m = 4`;
  `docs/user-guide/plots.md` (`:26`) and `docs/api/plotting.md` (`:165`): whiskers;
  `docs/api/sensitivity-validation.md` (`:38`): the new function.
- `docs/technical-reference/method-evidence/inverse-weight-calibration.md` (new),
  `method-evidence/calibration-slope-warning.md` (regenerated numbers; a sentence that the family
  counts the inverse-weight members), `method-evidence/validation-grid.md`,
  `docs/technical-reference/evidence.md` and `docs/technical-reference/index.md` grid rows, at
  registration.
- `docs/technical-reference/scope-and-refusals.md`: the refusal records of
  `inverse_weight_calibration` and the balance-band notes.
- `docs/technical-reference/riesz-tmle.md` (`:233`): direct Riesz balance carries the redirect note;
  `adaptive-iptw.md`: the capability table's new omission and note; `dr-tmle/diagnostics.md`: the
  reading is of the initial out-of-fold mechanism, which the `"Q"` guard fluctuates;
  `method-evidence/index.md`: the new study.
- The measured rates the docs quote: F1, C3 (member level and shipped rule), B2L and C3b on the
  declared functions, and C5's flexible-learner rates as information, with the sentence that a
  flexible learner's out-of-fold weights can fail balance on most fits of a law it could represent.
- `covariate_balance`'s docstring (`balance.py:494-496`): no longer "descriptive: no interval or test"; it describes the null band and the test, says the p-value is exact for a declared mechanism and conservative on a learned score's own terms, and gives the cost formula, the normal fallback above the work cap, `draws=` and `random_state=`.
- `docs/references.md`: van der Laan, Lin, Carone and Luedtke (2025), PMLR 275, with the arXiv id.
- Notebooks, with their slow cells (section 4): `docs/examples/collaborative-tmle.ipynb`
  (`covariate_balance` on a CTMLE fit: its text must not imply the empty band columns are a
  pass), `plots.ipynb`, `twins-causal-inference.ipynb` and `randomized-pilot.ipynb` (band
  columns), `cross-fitting.ipynb`, `point-treatment-tmle.ipynb` and `interventions.ipynb` ("97.5%
  interval" becomes 98.8%), `learner-choice.ipynb` ("calibration: 2 tested model(s)" becomes 4).

**Release-note line** (for the next release's "Upgrade notes"; the PR body carries it):

> The calibration findings of `diagnostics.nuisance_models()` and of the `calibration` check of
> `diagnostics.learners()` now share one Bonferroni family with the new inverse-weight calibration
> tests, so every calibration-slope interval is wider than before: on a binary-treatment fit with an
> outcome model the family grows from 2 to 4 tested models and the critical value from 2.24 to 2.50;
> with a missingness model, from 3 to 6 and from 2.39 to 2.64. A slope that was a finding can stop
> being one.

**Roadmap: the table line** (in "Nuisance learners", after X130):

```markdown
| [X132](#x132-inverse-weight-calibration-and-tested-balance) Inverse-weight calibration and tested balance | 5 | natural extension: a binned moment test of each fitted score's calibration on the inverse-weight scale (van der Laan, Lin, Carone and Luedtke 2025, sec. 2.2) and a test of the weighted SMDs against the null that the fitted score is the propensity. Part A plans the point family; Parts B and C the longitudinal and remaining families | the shipped `nuisance_diagnostics` calibration family and `covariate_balance` |
```

**Roadmap: the section** (after "### X130. Learner-assessment tools"):

```markdown
### X132. Inverse-weight calibration and tested balance

The clever covariate divides by the inverse weight, not by the propensity. This item tests whether
the weights a TMLE fit used are calibrated within strata of the fitted score, the definition of
inverse-weight calibration in van der Laan, Lin, Carone and Luedtke (2025, sec. 2.2), and gives the
weighted standardized mean differences of `covariate_balance` a test and a null band. It never recalibrates the
weights and never reports that a learner is adequate: a reading is a finding or nothing. It covers
TMLE estimators only; a non-TMLE fit is redirected to its TMLE counterpart.

| part | request | the evidence that accepts it |
| --- | --- | --- |
| (A) | on point fits of `TMLE` (cross-fitted, in sample, repeated, CV-TMLE), `CTMLE` and `DRTMLE` with a binary or categorical treatment: the inverse-weight calibration of each arm of the treatment mechanism and of the missingness and intermediate mechanisms, in one Bonferroni family with the calibration slopes; a test and null band for each weighted SMD of `covariate_balance`, with declared balance functions | unit witnesses with a mutation control for each arm, denominator, realised-arm read, cluster term and spread term, and a registered study of size on oracle scores, false alarm on a correct learner, detection on a misspecified learner whose calibration slope is 1, and the balance tests' size on oracle scores and on functions a learned score does not fit as terms, their scale and their detection, with a flexible learner's rates as information |
| (B) | the longitudinal families (`LTMLE`, `SurvivalCTMLE`, `SurvivalDRTMLE`, `SDR`, `IPSI`): each node's treatment, censoring and competing mechanisms and the cumulative product, and bands for `balance_over_time` on those fits | a derivation of the cumulative-product identity, then the same kind of evidence on a longitudinal law |
| (C) | the mediation, continuous-time, augmented-trial and effect-modification families, bands for `balance_over_time` on continuous-time survival fits, sampling and replicate-weight designs, and the placement of the EP learner | the same kind of evidence, family by family, or a refusal with its reason |

**Eligibility.** Natural extension. The tested moment is the source's definition with the indicator
of a finite partition of the score as the test function; the statistic is a Wald statistic with
the null variance of independent Bernoulli rows plus the empirical within-cluster term, referred to
its law under redraws of the indicator from the score (a chi-square reference on clustered fits and
above the work cap); the balance
test's reference is the SMD's law under Monte Carlo redraws of the treatment from the score,
exact for a declared mechanism and measured on out-of-fold learned scores (a normal reference with
the null variance on clustered fits and on calls above the work cap). No
step needs a new limit theorem. A collaborative C-TMLE mechanism, selected on the rows it is read on, gets descriptive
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
   `learners()` check, `covariate_balance` bands and summary, plot whiskers, tests 1-32, roadmap
   section. Implementation review and remediation.
3. P0 pilot (5.2) through the engine, the declaration and design test, study design review, runner
   brief; declared run; the calibration-slope-warning property regeneration (5.4) after every change
   that could move it has landed.
4. Registration, docs review, PR, merge. Then Part B's plan revision.

Dependencies. X130 Part A (shipped) owns the family this part joins and the `learners()` check it
edits. X130 Part C's shared null (`guide/learner-assessment/plan-C.md` rev C2, sec. 2.4) concerns Part B only: Part
B reuses Part C's history basis and family and states that one Bonferroni budget spans a sandwich
reference and a redraw reference. X131 is independent (it touches `continuous_survival`). X5 PR 2
merged at `475340fe`, so Part C can plan mediation.

## Later parts

**Part B (`longitudinal`)** must decide: the cumulative-product identity (it is not the single-score
binned identity of sec. 2.2, split review m2) and its derivation; per-node members for treatment,
censoring and competing mechanisms, with grouping on the node score within the at-risk rows; the
reuse of X130 Part C's history basis and family (one multiplicity budget per node, two reference
types, the family size counted over both); the `balance_over_time` bands on longitudinal fits
and their family; the
refusals of `SequentialIPW` (API redirection) and g-computation (kept invalid declaration); how
`SurvivalCTMLE`'s selected mechanisms are read (descriptive, as here, or not); the blip projection's
placement.

**Part C (the rest)** must decide: `MediationTMLE`'s treatment mechanism `g`, its mediator and
intermediate mechanisms and the IPSI `g_delta`; `continuous_survival` treatment and censoring
survival curves, and the `balance_over_time` bands on its fits (`_over_time`, `balance.py:796-801`); `continuous_longitudinal`, whose record keeps no per-row probability or weight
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
   balance band columns empty there, because the selection read every row's treatment and outcome
   and no level guarantee covers a selected mechanism (`ctmle.py:2877-2903`: the path is chosen by
   cross-validated risk on all rows, then its out-of-fold predictions replace the propensity). This
   matches the slope today. Decided by Eric 2026-12-03 (numbers only, no
   finding; `guide/decisions.md`).
2. **Two families or one.** The calibration family (slopes plus inverse-weight members) lives in
   `nuisance_models()`; the balance bands keep their own family per `covariate_balance` call.
   Recommendation: two, because a family must be fixed by one call's output.
3. **Weighted data.** The null variance with `w^2` is exact when the score is the propensity and
   approximate under calibration alone; the empirical sandwich is consistent but over-rejects in
   low-count groups (2.3). Recommendation: the null form, with the condition printed. Cell S4 checks the weighted
   arithmetic only: on oracle scores the diagonal term is exact under any weights, so no cell
   measures the approximation.
4. **The floor and the reference.** P0 stopped on the chi-square reference at floor 10. Floor 20
   was measured and rejected: it left L1's excess at 0.0150 and halved arm 0's detection at
   `n = 1000`. The redraw reference was adopted, with the floor fixed at 10 (2.3,
   `rows/X132/p0-reading.md`). Decided by the row thread on statistical merits (exact on fixed scores, conservative on learned ones, same reference Eric chose for the balance rows on 2026-12-03); Eric is told.
5. **Few clusters.** Members are omitted below 40 clusters. Recommendation: keep; a later row may
   measure a lower floor if users need one.
6. **Sampling and replicate designs** are refused in Part A and handed to Part C. Recommendation:
   keep; both need a different variance, and the refusal says so.
7. **EP placement** stays with Part C, as the scope says; Part A refuses an EP fit with
   `IMPLEMENTATION_GAP` naming X132. Recommendation: keep.
8. **The balance reference.** The scope asked for an interval; 2.7 gives a null band and p-value
   from redraws of the treatment from the score (exact for a declared mechanism; measured on a correct
   learned score: conservative on its own terms, near nominal elsewhere), because the delta-method interval over-rejects at heavy weights
   and a normal null-form band stays skewed at the Bonferroni tail. A confidence interval for the
   SMD under an alternative is not given. Decided by Eric 2026-12-03 (null band and p-value;
   `guide/decisions.md`).
