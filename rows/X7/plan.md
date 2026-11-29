# X7 plan: two-phase and outcome-dependent sampling

Rev 1, 2026-11-29

Base: cleverly-tmle `main` @ 305c37c. Roadmap: `docs/roadmap.md:816` (X7). Code anchors are at
that commit. Plans branch `claude/project-thread-w0dhq8`; cleverly-tmle branch
`claude/project-thread-w0dhq8`.

## 0. Sources read

The published versions are blocked in the cloud (Wiley and OUP 403, PMC captcha, Europe PMC and De
Gruyter refuse). The local research thread reads them first-hand into `rows/X7/sources.md`
(request: `/mnt/project-files/x7/source-request.md`). Until that file lands, the locators below
are those of the preprint this thread read, and the plan review waits for `sources.md` so that
every published locator is checked against it. A theory statement here that `sources.md` does
not confirm is reopened, not kept.

| source | read | locator (preprint) | what it gives |
| --- | --- | --- | --- |
| Hejazi, van der Laan, Janes, Gilbert and Benkeser (2021), *Biometrics* 77(4), 1241-1253, doi 10.1111/biom.13375 | arXiv:2003.13771v2 in full by this thread; published version pending `sources.md` | Section 2.3, Eq. (4) | the two-phase EIF $D = \frac{C}{g_C} D^F - (\frac{C}{g_C} - 1) G$, with $G(y, w) = E[D^F \mid C = 1, Y = y, W = w]$; sampling may read the outcome |
| same | same | Section 3.1, Eq. (5) | nuisance order: $g_C$ on all rows; $\bar Q$, $g_A$, $Q_{AW}$ on phase-2 rows with weights $C / g_{n,C}$; $G_n$ an unweighted regression of $D^F_n$ on $V$ among $C = 1$ |
| same | same | Section 3.2.2, steps 1-2 | the TMLE: tilt $g_C$ by logistic submodel with covariate $G_n / g_{n,C}$ (solves $\sum G_n (C - g^*_C)/g^*_C = 0$ by the universal submodel or by iteration), then the weighted fluctuation of $\bar Q$ with weights $C / g^*_C$; without step 1 it is the reweighted estimator of Rose and van der Laan (2011), which needs $g_C$ known or estimated at a parametric rate |
| same | same | Theorem 1, Lemma 1, Section 3.3 | asymptotic linearity with the EIF under C1-C6 (rates, Donsker or cross-fitting); multiple robustness: consistent if ($G$ or $g_C$) and ($\bar Q$ or $g_A$) are; the Wald interval needs every nuisance consistent |
| same | same | Section 4.1, Figure 1 | the reweighted estimator's interval is conservative under a correct parametric $g_C$ and loses asymptotic linearity under a flexible $g_C$; the augmented TMLE is nominal in both |
| `txshift` source (github.com/nhejazi/txshift @ f8055a8, v0.4.0; the roadmap's 0.3.8 is the comparator pin) | read by this thread | `R/eifs.R` `eif`, `ipcw_eif_update`; `R/tmle_txshift.R:93-151` | the implementation: Hájek-normalised IPC weights, $G$ by HAL or GLM on $V$ among $C = 1$, the $g_C$ fluctuation `C ~ -1 + offset(logit g) + G/g`, iterated until $|P_n D| < \hat\sigma / (\sqrt n \log n)$, at most 10 steps |
| Rose and van der Laan (2011), *Int J Biostat* 7(1), Art. 17, doi 10.2202/1557-4679.1217 | pending `sources.md` | | the IPCW-TMLE for two-stage designs and its influence curve |
| van der Laan (2008), *Int J Biostat* 4(1), Art. 17, doi 10.2202/1557-4679.1114 | pending `sources.md` | | case-control weighting under a known prevalence $q_0$: cases weighted $q_0$, controls $(1 - q_0)/J$, and the map from a cohort influence curve to the case-control curve |
| Rose and van der Laan (2008), *Int J Biostat* 4(1), Art. 19, doi 10.2202/1557-4679.1115 | pending `sources.md` | | the case-control-weighted TMLE, its curve, $J$ controls per case |

## 1. Scope

The row ships two designs. Both are point-treatment designs read by the point `TMLE`.

**Part A, two-phase sampling.** A cohort of $n$ units, phase-1 columns $V$ recorded on every
unit, and a phase-2 indicator $C$ with $P(C = 1 \mid X) = \pi(V)$ (sampling on recorded columns).
$V$ may contain the outcome, the treatment and any adjustment columns, so case-cohort and other
outcome-dependent second phases are covered. The phase-2-only columns (any of the treatment, the
adjustment columns, the outcome when it is not in $V$) may be missing where $C = 0$. The
sampling probability is either declared (a column holding the design's known $\pi$) or estimated
by `sampling_learner` on all $n$ rows. The estimator is the augmented two-phase TMLE of Hejazi et
al. (2021), Section 3.2.2, with the interval from the two-phase EIF. It ships for every estimand the
weighted point `TMLE` reports, in sample and cross-fitted. The labels follow the studies (Section
5): the measured cells read supported, the rest experimental.

**Part B, case-control sampling with a known prevalence.** Cases and controls are sampled
separately, with counts fixed by design, from a population whose outcome prevalence $q_0$ is known.
Unmatched designs ship: the weights of van der Laan (2008) and the case-control influence curve,
whose variance is the within-outcome-stratum variance. The point estimate equals what the
library already reports with the same weights as fixed probability weights; what changes is the
variance (the shipped i.i.d.-row variance treats the case count as random and is conservative) and
the declaration (the weights are built from $q_0$ and the counts, so a user cannot get them
wrong). Matched designs are open question Q4 until `sources.md` reports what van der Laan (2008)
and Rose and van der Laan (2008) derive for them.

**Refused, with text** (each raises `CapabilityError`; codes from `cleverly._refusal`):

| composition | code | text (summary) |
| --- | --- | --- |
| two-phase or case-control with `id=` | `implementation_gap`, X7 | "Two-phase sampling of rows inside clusters is a different design: the sampling unit would have to be the cluster, with C constant within it and V a cluster-level record. Fit without id=, or sample whole clusters and declare the cluster-level design when X7 adds it." |
| two-phase with `DRTMLE` (guard), `CTMLE`, `AdaptiveIPTW`, `EP`, `DoseResponseTMLE`, `LTMLE`, survival and continuous-time designs | `implementation_gap`, X7 | the augmentation needs the estimator's full-data influence curve as $w$ times the curve at the tilted law, and only the point `TMLE` has that identity tested under estimated sampling weights; each other estimator joins when its identity is tested and measured |
| case-control with a non-binary outcome, or a `prevalence` outside (0, 1) | `invalid_declaration` | case-control sampling is defined by a binary outcome; the prevalence must be a known probability |
| case-control with an estimated or sample-derived prevalence | `invalid_declaration` | "van der Laan (2008) needs the population prevalence known; the case-control sample cannot estimate it. A prevalence estimated from another sample needs its own variance term, which no read source derives." |
| two-phase with `delta=` (missing outcome) | `invalid_declaration` | the phase-2 indicator already declares what is unrecorded; an outcome missing outside the design is a second coarsening the two-phase EIF does not cover. Put the outcome's recording in the phase-2 indicator only if it follows the same sampling law |
| full-refit bootstrap on either design | `implementation_gap`, X7 | the shipped bootstrap resamples rows with their weights and never refits $\pi$ (`inference/bootstrap.py:30-37`); a two-phase replicate must redraw units and refit $\pi$, $G$ and both passes |
| user `weights=` beside either design | see Q2 | |

**Out of scope.** Designs whose second phase depends on unrecorded variables (not identified
without further assumptions), multi-wave adaptive sampling, and survey designs with strata and
PSUs (X2 and the survey rows).

## 2. Theory

### 2.1 Part A

Full data $X = (W, A, Y)$ with law $P^X$ and a full-data parameter $\Psi^F$ whose nonparametric EIF
is $D^F$. Observed data $O = (V, C, C X)$ with $V \subseteq X$ always recorded and
$P(C = 1 \mid X) = \pi_0(V) \ge \pi_{\min} > 0$ (sampling at random given $V$). Identification:
$P^X$ is identified from $P$ because $dP^X = \frac{C}{\pi_0(V)} dP$ restricted to phase 2, so
$\Psi^F(P^X) = \Psi^F(P_{C/\pi_0})$, the tilted law the library already estimates
(`data/weighting.py`, "The estimand"). The causal reading needs the usual assumptions on $P^X$.

EIF. With a nonparametric full-data model the observed-data model is locally saturated, so the EIF
is unique and the same whether $\pi_0$ is known or not:
$$D(O) = \frac{C}{\pi_0(V)} D^F(X) - \Big(\frac{C}{\pi_0(V)} - 1\Big) G_0(V), \qquad G_0(V) = E[D^F(X) \mid V, C = 1]$$
(Hejazi et al., Eq. (4); the published locator from `sources.md`). It is nonzero on $C = 0$ rows,
where it equals $G_0(V)$.

Estimator, as implemented (Section 3 gives the code). Let $\pi_n$ be the declared or fitted
sampling probability, bounded below by `sampling_bounds` (default $5/(\sqrt n \log n)$ as for $g$,
at the full $n$).

1. Pass 1: the point TMLE on the phase-2 rows with probability weights $1 / \pi_n$. Its row curve
   is $\tilde w_i D^F_n(O_i)$ with mean-one weights $\tilde w$ (`inference/influence.py:3348-3406`),
   so $D^F_{n,i} = \mathrm{IC}_i / \tilde w_i$ on each phase-2 row, for each reported parameter.
2. $G_n$: regress each column of $D^F_n$ on $V$ among phase-2 rows, unweighted (`phase_one_learner`),
   and predict on all $n$ rows.
3. Sampling tilt: $\operatorname{logit} \pi_\epsilon = \operatorname{logit} \pi_n + \epsilon^\top (1, G_n)/\pi_n$,
   fitted by logistic MLE of $C$ on all rows and iterated (re-offset at the current $\pi$, covariate
   divided by the current $\pi$) until $\max_k |n^{-1}\sum_i (C_i - \pi^*_i)(1, G_{n,k,i})/\pi^*_i|$
   is below $\hat\sigma_k / (\sqrt n \log n)$, at most 25 steps; failing that, the fit refuses
   (no silent result). The constant direction makes $\sum_i C_i / \pi^*_i = n$, so the Hájek
   normalisation of pass 2 is exactly $C/\pi^*$ times $n_2/n$; the $G$ direction is Hejazi's step 1.
4. Pass 2: the point TMLE on the phase-2 rows with weights $1 / \pi^*$: estimate $\psi^*$ and
   curve $D^{F*}_n$.
5. Reported curve on all $n$ rows: $\mathrm{IF}_i = \frac{C_i}{\pi^*_i} D^{F*}_{n,i} - (\frac{C_i}{\pi^*_i} - 1) G_n(V_i)$;
   variance $\operatorname{Var}_n(\mathrm{IF}) / n$ through `make_estimate`
   (`inference/influence.py:2752`). Then $P_n \mathrm{IF} = \frac{n_2}{n} P_{n_2} \mathrm{IC}^{(2)} - n^{-1}\sum (C/\pi^* - 1) G_n = 0$
   up to the targeting tolerances, because pass 2 solves its weighted equation and step 3 solves
   the second.

One pass of steps 2-4 suffices: both equations are solved at the end, and $G_n$ from pass 1 rather
than pass 2 changes the remainder only by a product of the $\pi$ error and the difference of two
consistent estimates of $D^F$ (below). `txshift` iterates the whole loop instead; the comparator
reads both.

Remainder. Writing $P^*$ for the pass-2 nuisances and $G^*_0 = E_0[D^F(P^*) \mid V]$,
$$\psi^* - \psi_0 = (P_n - P_0) D(P^*) + R_F(P^*, P^X_0)\,\text{(weighted)} + E_0\Big[\frac{\pi_0 - \pi^*}{\pi^*} (G^*_0 - G_n)\Big],$$
where $R_F$ is the full-data second-order remainder of the point TMLE (products of $g$ and
$\bar Q$ errors) and the last term is a product of the sampling error and the error of $G_n$ as an
estimate of $G^*_0$, which itself splits into the regression error and $E[D^F(P^*) - D^F(P^{(1)}) \mid V]$.
With $\pi$ known, the last term is $E_0[\frac{\pi_0 - \pi^*}{\pi^*}(\cdot)]$ with $\pi^* - \pi_0 = O_P(n^{-1/2})$
from the tilt, still second order.

**Linear-remainder check.** No nuisance is a reduced regression on an estimated index. $G_n$ is a
regression of an estimated pseudo-outcome on the observed $V$, and its error enters only through
the product with the sampling error. $\pi_n$ regresses $C$ on observed $V$. The remainder is not
linear in one nuisance's error, so no withholding status is needed.

Labels. A fit whose $\pi$ is declared, or fitted by a learner, reads the support rows that the
studies register; the weighted-fit cells keep their own rows. The key gets a new `weighting` value,
`two_phase` (Section 3).

### 2.2 Part B

Case-control: $n_1$ cases i.i.d. from $P^X(\cdot \mid Y = 1)$ and $n_0$ controls i.i.d. from
$P^X(\cdot \mid Y = 0)$, with $n_1, n_0$ fixed, and $q_0 = P^X(Y = 1)$ known. Then
$P^X = q_0 P^X(\cdot \mid Y = 1) + (1 - q_0) P^X(\cdot \mid Y = 0)$ is identified, and the
weighted empirical law with weights $q_0 / n_1$ on cases and $(1 - q_0)/n_0$ on controls estimates
it. With mean-one weights $\tilde w_i = n q_0 / n_1$ (cases) and $n (1 - q_0) / n_0$ (controls),
the weighted TMLE estimates $\Psi^F(P^X)$; its curve $\tilde w_i D^F_i$ is the library's.

Variance. With fixed counts the two samples are independent, so
$\operatorname{Var}(\psi_n) \approx q_0^2 \operatorname{Var}(D^F \mid Y = 1)/n_1 + (1 - q_0)^2 \operatorname{Var}(D^F \mid Y = 0)/n_0$.
The shipped variance $\operatorname{Var}_n(\tilde w D^F)/n$ estimates
$q_0^2 E[(D^F)^2 \mid Y = 1]/n_1 + (1 - q_0)^2 E[(D^F)^2 \mid Y = 0]/n_0$, larger by
$q_0^2 m_1^2/n_1 + (1-q_0)^2 m_0^2/n_0$ with $m_y = E[D^F \mid Y = y]$, which is not zero for an
effect whose curve carries $Y - \bar Q$. The case-control variance centres the curve within each
outcome stratum:
$$\hat V = n^{-2} \sum_{y \in \{0,1\}} \frac{n_y}{n_y - 1} \sum_{i : Y_i = y} (\mathrm{IC}_i - \overline{\mathrm{IC}}_y)^2 .$$
This equals the variance of van der Laan's unit curve $q_0 D^F(\text{case}) + \frac{1-q_0}{J}\sum_j D^F(\text{control}_j)$
over $n_1$ units at $n_0 = J n_1$ (derivation in Section 4, test T-B2); the published form is checked
against `sources.md`. Contrasts and ratios read the same stratified covariance of the stacked
curves. The remainder is the full-data one; the weights are known constants, so there is no
sampling term. Linear-remainder check: not of that form.

## 3. Code

New module `src/cleverly/estimators/two_phase.py` (joins an area of `tests/docs_map.py`).

- **Declarations.** `PointTreatment` (`study.py:534`) gains `phase_two: str | None` (the 0/1
  indicator), `phase_one: Sequence[str] = ()` (the always-recorded columns $V$, which may name the
  outcome, the treatment and adjustment columns), `sampling_probability: str | None` (the column of
  the known $\pi$), and `case_control: CaseControl | None`. `CaseControl(prevalence: float)` is a
  frozen dataclass in `two_phase.py`, exported from `cleverly`. `TMLE.fit` (`tmle.py:1956`) gains
  the same keywords for frames. `__post_init__` checks the combinations (Section 1 refusals) before
  any learner.
- **Data.** Phase-2-only columns are NaN where $C = 0$, and `check_covariates`
  (`data/validate.py:616`) and `encode_treatment` (`validate.py:138`) refuse NaN. So
  `PointTreatment.prepare` (`study.py:772`) builds a `TwoPhaseFrame` record (all $n$ rows: $C$, the
  $V$ matrix with its encoding, the declared $\pi$ if any, the row index of phase 2) and a
  `CausalData` of the phase-2 rows only, with the record attached as `CausalData.two_phase`
  (carried through `subset`, `causal_data.py:1608-1645`, and `to_frame`, `causal_data.py:2259`, as
  `source` is at `causal_data.py:432-436`). The phase-2 `CausalData` is complete, so every
  existing validation runs unchanged. `CausalData.n` stays the phase-2 count; the result reports
  the cohort $n$ through the two-phase record.
- **Engine.** `fit_two_phase(estimator: TMLE, data: CausalData) -> TMLEResultSet` in
  `two_phase.py`, called from `TMLE.fit` when `data.two_phase` is set, and from `_point_engine`
  (`study.py:7914`). It runs steps 1-5 of Section 2.1: `sampling_learner` (a classifier; default
  the logistic default of `treatment_learner`), cross-fitted on folds over all $n$ rows stratified
  by $C$ when `cross_fit=True`; pass 1 and pass 2 call the estimator's own fit on
  `data.with_weights(1 / pi)` with the same `random_state`, so both draw the same folds;
  `phase_one_learner` (a regressor; default the library's default outcome regressor), one fit per
  reported parameter, cross-fitted the same way; the sampling tilt in a small helper beside the
  logistic Newton loop of `fluctuation/iterative.py:660-720`. Each reported `ParameterEstimate` is
  rebuilt by `make_estimate(name, psi, curve, n=n, ...)` (`influence.py:2752`) and re-stamped by
  `stamp_inference` (`influence.py:725`), as `embedded` does at `tmle.py:8148-8165`.
  `dataclasses.replace` is not used, because it leaves the variance stale.
- **Case-control.** `fit_case_control` in `two_phase.py`: builds the mean-one weights from
  $q_0$ and the counts, runs the weighted fit, then rebuilds each estimate with the stratified
  variance through a new `covariance_rule` value `"outcome_stratified"` in `make_estimate`, so
  `covariance()`, `contrast()` and `ratio()` (`estimators/base.py:853, 961, 1049`) read the same
  rule. `influence_variance` (`inference/cluster.py:135-165`) gains the stratified branch.
- **Result.** `TMLEResult.extra["two_phase"]` records $n$, $n_2$, the sampling route
  (declared or learner), the tilt's steps and final score, the $\pi^*$ range and the bound share;
  `extra["case_control"]` records $q_0$, $n_1$, $n_0$. The summary prints the design line
  (`_summary/_data.py:187` area) and the support key reads `weighting="two_phase"` or
  `"case_control"` (`_support.py:568`, `_weighting`).
- **Refusals** at `fit_two_phase` entry and in `PointTreatment.__post_init__`, with the texts of
  Section 1, each in `docs/technical-reference/scope-and-refusals.md`.
- **Fold-evaluated validation.** `_validation_weights` (`tmle.py:7316`) renormalises weights per
  fold; a two-phase fit's `validate()` items that refit on folds run pass 2 only, with $\pi^*$
  held, and say so.

## 4. Tests

Unit tests in `tests/unit/test_two_phase.py` and `tests/unit/test_case_control.py`.

- **T-A1 exact-law EIF witness (augmentation sign and mask).** A discrete law with $V = (Y, W_1)$
  and phase-2 $A$, $W_2$, small enough to enumerate. Compute $\Psi^F$ and $D$ by Gateaux derivative
  of the observed-data functional numerically and compare with the reported curve formula at the
  true nuisances; nonzero $G_0$ on $C = 0$ rows is the witness. Mutation controls: flipping the sign
  of the augmentation, dropping it, or zeroing the curve on $C = 0$ rows each fails the comparison
  by more than a named floor.
- **T-A2 equations solved.** On a simulated fit, $|P_n \mathrm{IF}| \le$ the declared tolerance,
  $\sum C/\pi^* = n$ to 1e-8, and $\sum (C/\pi^* - 1) G_n$ below tolerance; a mutation that skips
  the sampling tilt leaves the second sum above it.
- **T-A3 known-$\pi$ reduction.** With $\pi$ declared constant ($C$ independent of $X$), $G_n$
  regresses a mean-zero curve and the estimate and SE match the complete-case unweighted fit on the
  phase-2 rows to Monte Carlo tolerance; with $V$ empty, $G_n$ is a constant, a direct check of
  the constant direction.
- **T-A4 D^F recovery.** $\mathrm{IC}_i / \tilde w_i$ equals the unweighted curve at the tilted law
  on a law with outcome-dependent $\pi$ (extends `tests/unit/test_weighted_estimand.py`).
- **T-A5 refusals.** Each Section 1 refusal, with its code.
- **T-A6 NaN handling.** Phase-2-only columns NaN off phase 2 fit; NaN in a phase-1 column, or a
  phase-2 row with a NaN, is refused.
- **T-B1 weights.** The case-control weights reproduce the population mean of any bounded function
  on an enumerable law.
- **T-B2 stratified variance.** Exact identity: the stratified variance equals the variance of van
  der Laan's unit curve at $n_0 = J n_1$ on a constructed sample; and it is below the i.i.d.-row
  variance by $q_0^2 \bar m_1^2/n_1 + (1-q_0)^2 \bar m_0^2/n_0$ to 1e-12. Mutation: the i.i.d.-row
  variance fails the identity.
- **Capability sweep and plot matrix.** `fit_tmle_two_phase` and `fit_tmle_case_control` in
  `tests/unit/_capability_sweep_support.py` with `KINDS` entries; families
  `point_tmle_two_phase` and `point_tmle_case_control` in `tests/unit/test_plotting_result_matrix.py`
  `FAMILIES` with full `EXPECTED` rows (Section 6).

## 5. Studies

Two Python studies gate the merge; one R comparator phase follows. Each goes through the Opus
design review before any run. R values below are provisional: they are sized by the rule of
`guide/studies.md` ("Sizing") from a pilot, in the design test.

### S1 `two-phase-tmle` (Python, gating)

Laws (two families, distinct seed streams):

- **Shift family:** Hejazi et al. Section 4.1's law: $W_1 \sim N(3, 1)$, $W_2 \sim \mathrm{Bern}(0.6)$,
  $W_3 \sim \mathrm{Bern}(0.3)$, $A \mid W \sim N(2(W_2 + W_3), 1)$,
  $Y \mid A, W \sim \mathrm{Bern}(\operatorname{expit}((W_1+W_2+W_3)/3 - A))$,
  $C \mid Y, W \sim \mathrm{Bern}(\operatorname{expit}((W_1+W_2+W_3)/3 - Y))$; $V = (W, Y)$, $A$
  phase-2. Target: the additive shift by $\delta = 0.5$ (a `ModifiedTreatmentPolicy`), truth by
  Monte Carlo at $10^7$. Kept because it is the comparator's law.
- **ATE family (case-cohort):** $W_1 \sim N(0,1)$, $W_2 \sim \mathrm{Bern}(0.5)$ phase-2 only,
  $A \mid W$ logistic in both, $Y \mid A, W$ logistic with prevalence about 0.15; $C = 1$ for
  every case and $\mathrm{Bern}(\operatorname{expit}(\alpha + \beta W_1))$ for controls, with about
  25% of controls sampled; $V = (W_1, Y)$. Target: ATE.

Arms per family: sampling probability declared (true $\pi$), fitted by a correct logistic, fitted
by a shallow regularized booster (the flexible route; `guide/studies.md` design rule on boosters).
Estimator arms:

| arm | role | target failure it can show |
| --- | --- | --- |
| augmented two-phase TMLE | primary, calibration (SE ratio, coverage, bias/SE) | |
| reweighted TMLE (weights $1/\pi_n$ fixed, no tilt, no augmentation: today's library) | control | conservative interval under declared and logistic $\pi$ (SE ratio above 1); under the booster, $\sqrt n$-bias that does not shrink (Hejazi Figure 1) |
| complete-case unweighted TMLE | control | bias from ignoring outcome-dependent sampling |
| augmented, sampling tilt removed | mutation control | the second equation unsolved: bias of order the booster's error at $n = 4{,}000$ |

Ladder $n \in \{1{,}000, 4{,}000\}$ (cohort size; phase-2 counts about 45% and 40%).
Calibration cells at the larger $n$ gate; the smaller $n$ is reported. Efficiency: the ratio of the
primary's Monte Carlo SD to the reweighted arm's under the declared $\pi$ is reported with its
interval (Hejazi's efficiency claim), not gated.

Replications: sized from a 400-draw pilot per cell by the arm-pooled rule; the plan expects about
R = 2,400 to 3,200 per gating cell (6 gating cells). Budget: unknown until the pilot's per-fit
time; at an expected 1.5 s per two-pass fit with a booster on 4 cores, about 6 cells x 3,200 x 2
families-share x 1.5 s plus controls, roughly 40 to 60 CPU-h. Placement by "Where a study runs" at
brief time (cloud expected).

Declared red-cell reading: a primary cell outside the band is diagnosed for a code defect first
(T-A2 on the failing draws); no band, law or R changes.

### S2 `case-control-known-prevalence` (Python, gating)

Law: population $W_1 \sim N(0,1)$, $W_2 \sim \mathrm{Bern}(0.4)$, $A \mid W$ logistic,
$Y \mid A, W$ logistic with $q_0 \approx 0.08$, computed exactly by quadrature. Case-control
samples by rejection from the population: $n_1 \in \{500, 2{,}000\}$ cases with $J \in \{1, 3\}$
controls per case (unmatched). Targets: ATE and the causal risk ratio (by `ratio()`).
Arms: case-control TMLE with the stratified variance (primary); the same weights with the
i.i.d.-row variance (control: SE ratio above 1, overcoverage); unweighted (control: bias, since the
case share is not $q_0$). Gating cells: $n_1 = 2{,}000$ at both $J$. Replications sized from a
pilot as in S1, expected R = 2,400. Budget about 5 CPU-h (glm learners).

### S3 `txshift` comparator (R, local queue, non-blocking)

`txshift` 0.3.8 (CRAN pin) on S1's shift family, 200 shared draws at $n = 1{,}000$, GLM nuisances
both sides, $g_C$ by GLM; reads the per-draw estimate and SE agreement to a declared tolerance.
Until it lands the docs say "Python property evidence, comparator runs pending".

## 6. Plots and assessment

Both designs return an ordinary `TMLEResult`, so every plot and operation that reads one runs on
the reported estimates. The marks below are per design; "refits" means the operation refits the
estimator on modified data.

| operation | two-phase | case-control |
| --- | --- | --- |
| every `cleverly.plotting` plot that reads estimates, intervals or the curve (forest, effect, influence, weights, support) | supported; drawn in the plot matrix family | supported; same |
| plots that read nuisance predictions on all rows (propensity overlap, residuals) | supported on phase-2 rows; the figure says "phase-2 rows" | supported |
| `validate()` items that read the fit only (score check, positivity, influence outliers) | supported | supported |
| `validate()` items that refit on folds or replicates (fold stability, bootstrap) | fold items run pass 2 with $\pi^*$ held; the full-refit bootstrap is refused (Section 1) | fold items supported; bootstrap refused, `implementation_gap` X7 (a replicate must resample within the outcome strata) |
| refutations that refit (placebo treatment, random common cause, subset, dummy outcome) | supported when the refit reruns the whole two-phase fit on the modified phase-2 data with the record attached; each in the sweep | supported, rerun with the same $q_0$ |
| sensitivity (E-value, marginal bounds, simulated confounding, missingness tilt) | E-value supported (reads the estimate); the others refuse with `implementation_gap` X7 until each reads the augmented curve | E-value supported; the others as for two-phase |
| `assess()` | runs the supported items above and lists the refused ones | same |

The sweep kinds `tmle_two_phase` and `tmle_case_control` must-run the rows above that read
supported. Result classes: none new. Support-key values: `weighting="two_phase"` and
`"case_control"`. Fitted method names: `tmle` unchanged; `extra` keys `two_phase` and
`case_control`.

## 7. Docs

- `src/cleverly/data/weighting.py`: the "Estimated weights" section states the two-phase EIF and
  now points to the design instead of calling it unshipped; the "Which weighting problem is which"
  list updates case-control.
- `docs/user-guide/data-design.md`: a section "Two-phase and case-control samples" with the
  declarations and one runnable example each.
- `docs/technical-reference/point-treatment-tmle.md`, "Weights, strata, and clusters": the
  algorithm of Section 2.1, the variance of Section 2.2, and the refusals.
- `docs/technical-reference/scope-and-refusals.md`: the Section 1 rows.
- `docs/technical-reference/method-evidence/two-phase-tmle.md` and
  `case-control-known-prevalence.md`: the study pages.
- `docs/references.md`: the four sources at their published locators.
- `docs/roadmap.md`: X7 leaves the roadmap for `roadmap-delivered.md` if Section 1's refusals that
  name X7 are resolved inside the row; otherwise X7 stays with only the named remaining parts.
  Open question Q3.
- `docs/examples/sampling-weights.ipynb` keeps its fixed-weight story and gains a short "Go deeper"
  pointer; no new notebook in this row.

## 8. Order of work

1. `sources.md` lands (local research thread); the plan is checked against it; plan review.
2. PR 1 code: Part A and Part B with unit tests, sweep and plot matrix; implementation review.
3. S1 and S2 declarations, design review, pilots, sizing, runs, registration on the same branch.
4. Docs review, PR, merge.
5. S3 on the local queue; a later PR registers it.

No dependency on other open rows. Fix-7 is unrelated. X2 (replicate weights) touches
`data/weighting.py` docs; each row edits its own section.

## 9. Open questions

- **Q1. One pass or the `txshift` loop?** Recommend one pass (Section 2.1): both equations are
  solved at the end and the difference is second order; the comparator measures agreement.
- **Q2. User `weights=` beside a two-phase design.** The composition is a chain-rule step: the
  full-data curve becomes $(w / E w) D^F$ and the base weights $w / \pi$. Recommend supporting it
  in this row with a T-A4-style witness for a non-constant $w$, rather than refusing; refuse it for
  case-control (a tilt of a case-control population needs $q_0$ under the tilt).
- **Q3. Which of the X7 refusals to lift inside the row.** Recommend lifting the bootstrap refusal
  for both designs (a resampling of cohort units for two-phase and a within-stratum resampling for
  case-control is a standard step) and keeping the cluster and other-estimator refusals as X7
  remaining parts, so X7 stays on the roadmap with those parts only. LTMLE would be the next
  estimator to join.
- **Q4. Matched case-control.** Decide after `sources.md`: ship if van der Laan (2008) or Rose and
  van der Laan (2008) derive the matched curve with the known-prevalence weights; otherwise refuse
  with the reason they give.
- **Q5. Default `phase_one_learner`.** $G$ is a regression of a curve, which is not bounded and can be
  heavy-tailed under small $\pi$. Recommend the library's default continuous regressor and a pilot
  check of $G_n$'s $R^2$; the declared-$\pi$ arms of S1 show whether a poor $G_n$ costs coverage
  (it should cost only efficiency).
