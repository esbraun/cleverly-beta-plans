# X7 plan: two-phase and outcome-dependent sampling

Rev 2, 2026-11-29

Base: cleverly-tmle `main` @ 305c37c. Roadmap: `docs/roadmap.md:816` (X7). Code anchors are at
that commit. Plans branch `claude/project-thread-w0dhq8`; cleverly-tmle branch
`claude/project-thread-w0dhq8`.

## 0. Sources read

The published sources were read first-hand by the local research thread: `rows/X7/sources.md`
(plans #976). Hejazi et al. was read in the PMC author manuscript and its supplement, which carry
section and equation numbers but no printed pages; the others in the published PDF, cited at
printed pages. This thread also read the arXiv preprint of Hejazi et al. (v2), whose EIF is Eq.
(4); the published numbering below is the manuscript's.

| source | locator | what it gives |
| --- | --- | --- |
| Hejazi, van der Laan, Janes, Gilbert and Benkeser (2021), *Biometrics* 77(4), 1241-1253, doi 10.1111/biom.13375 | Section 2.1 | $V = (Y, W)$; $g_{0,C}(y, w) = P(C = 1 \mid Y, W)$; outcome-dependent sampling allowed; i.i.d. units (sampling without replacement is not handled) |
| same | Section 2.3, Eq. (3); supplement S4 | $D = \frac{C}{g_{0,C}} D^F - (\frac{C}{g_{0,C}} - 1) G_0$, $G_0 = E[D^F \mid C = 1, Y, W]$ |
| same | Section 3.1 | $g_C$ on the full sample; $\bar Q$, $q_A$ weighted by $C/g_{n,C}$; the $(A, W)$ law the stabilised weighted empirical law; $G_n$ an unweighted regression of $D^F_n$ (initial nuisances) on $(Y, W)$ among $C = 1$ |
| same | Section 3.2.2; supplement S2, Algorithm 1 | TMLE: fluctuate $g_C$ with covariate $G_n / g_{n,C}$, then $\bar Q$ with weights $C / g^*_C$; one step solves $\sum (G_n/g^*)(C - g^*) = 0$ only with a universal submodel, otherwise iterate locally least favorable steps; $G_n$ not refitted; without step 1 it is source 2's reweighted TMLE |
| same | Section 3.2.3, Theorem 1; supplement S4, C1-C6 | asymptotic linearity with the EIF; C3 asks $o_P(n^{-1/4})$ of $G_n$ and of $g_{n,C}$; C4 the full-data remainder $o_P(n^{-1/2})$; C6 Donsker or cross-fitting; remainder $R_2 = R_2^F + E_0[(g_{n,C} - g_{0,C})/g_{n,C}\,(G_n - G_0)]$ |
| same | Section 3.2.4, Lemma 1 | multiple robustness |
| same | Section 3.3 | Wald interval from the empirical variance of the estimated EIF; needs every nuisance consistent |
| same | Section 4 | the reweighted estimator over-covers under an estimated parametric $g_C$ and is not asymptotically linear under a highly adaptive lasso $g_C$ |
| Rose and van der Laan (2011), *Int J Biostat* 7(1), Art. 17, doi 10.2202/1557-4679.1217 | Section 3, p. 3 | general $V \subseteq X$, $\Pi_0(V) = P(\Delta = 1 \mid V)$, MAR; $\Pi_0$ known, modelled or nonparametric |
| same | Section 3.2, pp. 4-5 | IPCW-TMLE: observation weights $\Delta/\Pi_n(V)$ in every fit and fluctuation; curve $(\Delta/\Pi_0) D^F$ when $\Pi_0$ is known, minus its tangent-space projection when $\Pi_n$ is a maximum likelihood fit |
| same | Section 3.2.1, p. 6 | the efficient curve $(\Delta/\Pi_0) D^F - (\Delta/\Pi_0 - 1) E_0(D^F \mid \Delta = 1, V)$ for general $V$; the augmented update of $\Pi$ with covariate $E_n(D^F \mid \Delta = 1, V)/\Pi_n$ and offset $\operatorname{logit} \Pi_n$, iterated to convergence; the plain IPCW-TMLE is efficient with discrete $V$ and nonparametric $\Pi_n$ (p. 5) |
| van der Laan (2008), *Int J Biostat* 4(1), Art. 17, doi 10.2202/1557-4679.1114 | Section 1.1, pp. 1-5 | designs I (unmatched) and II (matched on $M$); sampling with replacement from a large population; $q_0$ must be known, and design II also needs $q_0(1 \mid m)$ for each $m$ |
| same | Definition 1, p. 10; Theorem 1, p. 10 | $D_{q_0} = q_0 D^*(\text{case}) + \bar q_0(M_1) \frac1J \sum_j D^*(\text{control}_j)$, $\bar q_0(M) = q_0\, q_0(0 \mid M)/q_0(1 \mid M)$, $\bar q_0 = 1 - q_0$ in design I; uncoupled independent samples: cases $q_0$, controls $(1 - q_0)/\bar J$; $P_0 D_{q_0} = P^*_0 D^*$ |
| same | Section 2.5, pp. 15-16; Theorems 5 and 6, pp. 26 and 29 | the case-control-weighted TMLE solves $P_n D_{q_0}(P^*_n) = 0$ and has curve $D_{q_0}$; $D_{q_0}$ is the canonical gradient in both designs |
| same | Appendix, pp. 39-40 | $q_0$ estimated in an independent sample with standard error $\sigma$: variance $\Sigma + \sigma^2 a_0 a_0^\top$, $a_0 = -[\partial_\psi P_0 D_{q_0}]^{-1} P_0(D_1 - D_0)$ |
| Rose and van der Laan (2008), *Int J Biostat* 4(1), Art. 19, doi 10.2202/1557-4679.1115 | Section 3.1, p. 6; Section 3.2.6, p. 9 | the weights in every fit, fluctuation and the average over $W$; the curve over case sets, $\hat\sigma^2 = n^{-1}\sum D_{q_0}^2$ |
| `txshift` source (github.com/nhejazi/txshift @ f8055a8, v0.4.0; the comparator pin is CRAN 0.3.8) | `R/eifs.R` `eif`, `ipcw_eif_update`; `R/tmle_txshift.R:93-151` | Hájek-normalised IPC weights; $G$ by HAL or GLM on $V$ among $C = 1$; the $g_C$ fluctuation `C ~ -1 + offset(logit g) + G/g`; the loop iterated until $|P_n D| < \hat\sigma/(\sqrt n \log n)$, at most 10 steps |

Hejazi et al. state the theory for $V = (Y, W)$ and a stochastic shift. The row applies it to a
general $V \subseteq X$ and to the point `TMLE`'s other estimands. That is the setting of Rose and
van der Laan (2011), Section 3.2.1, whose efficient curve and iterated augmented update are the
same construction, and the remainder of supplement S4 depends on $D^F$ only through $R_2^F$ and
through $G_0 = E[D^F \mid C = 1, V]$. Each step is standard (a full-data EIF mapped by the
coarsening-at-random augmentation, a parametric submodel for $\Pi$), so it is a natural extension
under `guide/science.md`.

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
Both designs of van der Laan (2008) ship: unmatched cases and controls (design I) and controls
matched to each case on a discrete $M$ (design II), with the weights of Definition 1 and the
case-control influence curve. The unmatched variance is the within-outcome-stratum variance; the
matched variance is the variance of the matched-set curve, the set being the independent unit. The point estimate equals what the
library already reports with the same weights as fixed probability weights; what changes is the
variance (the shipped i.i.d.-row variance treats the case count as random and is conservative) and
the declaration (the weights are built from $q_0$, the counts and, when matched, $q_0(1 \mid m)$, so a
user cannot get them wrong). A prevalence estimated in an independent sample, declared with its
standard error, adds the variance term of the Appendix (pp. 39-40).

**Refused, with text** (each raises `CapabilityError`; codes from `cleverly._refusal`):

| composition | code | text (summary) |
| --- | --- | --- |
| two-phase or case-control with `id=` | `implementation_gap`, X7 | "Two-phase sampling of rows inside clusters is a different design: the sampling unit would have to be the cluster, with C constant within it and V a cluster-level record. Fit without id=, or sample whole clusters and declare the cluster-level design when X7 adds it." |
| two-phase with `DRTMLE` (guard), `CTMLE`, `AdaptiveIPTW`, `EP`, `DoseResponseTMLE`, `LTMLE`, survival and continuous-time designs | `implementation_gap`, X7 | the augmentation needs the estimator's full-data influence curve as $w$ times the curve at the tilted law, and only the point `TMLE` has that identity tested under estimated sampling weights; each other estimator joins when its identity is tested and measured |
| case-control with a non-binary outcome, or a `prevalence` outside (0, 1) | `invalid_declaration` | case-control sampling is defined by a binary outcome; the prevalence must be a known probability |
| case-control with a prevalence estimated from the case-control rows themselves | `invalid_declaration` | "The case-control sample does not identify the prevalence (van der Laan 2008, pp. 4-5). Declare the known population prevalence, or one estimated in an independent sample with its standard error (prevalence_se=)." |
| matched case-control without $q_0(1 \mid m)$ for every observed $m$, or with a continuous $M$ | `invalid_declaration` | "A matched design needs P(Y = 1 \| M = m) for each matching level (van der Laan 2008, pp. 4-5, Definition 1)." |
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
(Hejazi et al., Section 2.3, Eq. (3); Rose and van der Laan 2011, Section 3.2.1, p. 6). It is nonzero on $C = 0$ rows,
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
   Iterating is required, not optional: one logistic step with $\pi_n$ in the covariate solves the
   score with $\pi_n$, not $\pi^*$, in the denominator (`sources.md` section 1, the reader's
   derivation; Rose and van der Laan 2011, p. 6, "iterate this updating process of the missingness
   mechanism until convergence"; supplement S2 allows the iterative locally least favorable form).
4. Pass 2: the point TMLE on the phase-2 rows with weights $1 / \pi^*$: estimate $\psi^*$ and
   curve $D^{F*}_n$. Every part of pass 2 uses $\pi^*$: the nuisance fits, the fluctuation and the
   plug-in average over $(A, W)$. Section 3.1 of Hejazi et al. defines the $(A, W)$ law with the
   initial $g_{n,C}$; with $\pi^*$ in the plug-in as well as the fluctuation, the two parts of
   condition C1 cancel exactly (`sources.md` section 1, second caution), which the initial weights
   do not ensure.
5. Reported curve on all $n$ rows: $\mathrm{IF}_i = \frac{C_i}{\pi^*_i} D^{F*}_{n,i} - (\frac{C_i}{\pi^*_i} - 1) G_n(V_i)$;
   variance $\operatorname{Var}_n(\mathrm{IF}) / n$ through `make_estimate`
   (`inference/influence.py:2752`). Then $P_n \mathrm{IF} = \frac{n_2}{n} P_{n_2} \mathrm{IC}^{(2)} - n^{-1}\sum (C/\pi^* - 1) G_n = 0$
   up to the targeting tolerances, because pass 2 solves its weighted equation and step 3 solves
   the second.

One pass of steps 2-4 suffices: both equations are solved at the end, and $G_n$ from pass 1 rather
than pass 2 changes the remainder only by a product of the $\pi$ error and the difference of two
consistent estimates of $D^F$ (below). `txshift` iterates the whole loop instead; the comparator
reads both.

Remainder. Supplement S4 gives $R_2 = R_2^F + E_0[(g_{n,C} - g_{0,C})/g_{n,C}\,(G_n - G_0)]$.
Writing $P^*$ for the pass-2 nuisances and $G^*_0 = E_0[D^F(P^*) \mid V]$,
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
$P^X(\cdot \mid Y = 0)$, with $n_1, n_0$ fixed, and $q_0 = P^X(Y = 1)$ known (van der Laan 2008, design I; sampling with
replacement from a large population, pp. 1-5). Then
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
Its expectation equals the variance of van der Laan's set curve
$D_{q_0} = q_0 D^F(\text{case}) + \frac{1-q_0}{J}\sum_j D^F(\text{control}_j)$ (Definition 1, p. 10;
Rose and van der Laan 2008, Section 3.2.6, p. 9, $\hat\sigma^2 = n^{-1}\sum D_{q_0}^2$ over sets)
over $n_1$ sets at $n_0 = J n_1$: with $q_0 m_1 + (1 - q_0) m_0 = 0$ the cross terms cancel to
$q_0^2 \operatorname{Var}(D^F \mid 1) + (1-q_0)^2 \operatorname{Var}(D^F \mid 0)/J$ per set. The
stratified form is used for design I because it does not depend on an arbitrary coupling of
controls to cases, and it also covers $n_0$ not a multiple of $n_1$ (the uncoupled form of
Definition 1, controls weighted $(1 - q_0)/\bar J$). Test T-B2 checks the identity.

Design II (matched on a discrete $M$, $J$ controls per case drawn given $M = M_1$, $Y = 0$):
controls are weighted $\bar q_0(M_1)/J$ with $\bar q_0(m) = q_0 q_0(0 \mid m)/q_0(1 \mid m)$,
cases $q_0$ (Definition 1). The matched sets are the i.i.d. units, so the variance is the empirical
variance of the set curve $D_{q_0}$ over sets divided by the number of sets: the library's cluster
variance with the matched set as the cluster (`inference/cluster.py:95, 161-165`). Theorems 5 and 6
(pp. 26, 29) make $D_{q_0}$ the canonical gradient in both designs.

Estimated prevalence (Appendix, pp. 39-40): with $\hat q$ from an independent sample and standard
error $\sigma$, the variance adds $\sigma^2 a_0^2$ for each scalar parameter (and
$\sigma^2 a_0 a_0^\top$ for the stacked covariance), with
$a_0 = -[\partial_\psi P_0 D_{q_0}]^{-1} P_0(D_1 - D_0)$, $D_1$ the case term and $D_0$ the mean
control term without the prevalence factors. For the point TMLE's mean-type parameters
$\partial_\psi P_0 D_{q_0} = -1$, so $a_0$ is estimated by the mean of $D^F$ over cases minus its
mean over controls (design II: per set). The plan checks that derivative per estimand in test T-B3
rather than assuming it.

Contrasts and ratios read the same covariance rule for the stacked curves. The remainder is the
full-data one; the weights are known constants, so there is no sampling term. Linear-remainder
check: not of that form.

## 3. Code

New module `src/cleverly/estimators/two_phase.py` (joins an area of `tests/docs_map.py`).

- **Declarations.** `PointTreatment` (`study.py:534`) gains `phase_two: str | None` (the 0/1
  indicator), `phase_one: Sequence[str] = ()` (the always-recorded columns $V$, which may name the
  outcome, the treatment and adjustment columns), `sampling_probability: str | None` (the column of
  the known $\pi$), and `case_control: CaseControl | None`. `CaseControl(prevalence: float, prevalence_se: float = 0.0,
  matched_set: str | None = None, matched_on: str | None = None, prevalence_given_match:
  Mapping[Any, float] | None = None)` is a frozen dataclass in `two_phase.py`, exported from
  `cleverly`; `matched_set` names the column identifying each case's set, `matched_on` the
  discrete $M$ column. `TMLE.fit` (`tmle.py:1956`) gains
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
  $q_0$, the counts and (design II) $\bar q_0(M)$, runs the weighted fit, then rebuilds each
  estimate with the stratified variance (design I) or the cluster variance over matched sets
  (design II, the set column passed as the cluster), plus the prevalence term when
  `prevalence_se > 0`. The stratified variance goes through a new `covariance_rule` value `"outcome_stratified"` in `make_estimate`, so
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
- **T-B3 prevalence term.** On an enumerable law, $\partial_\psi P_0 D_{q_0}$ by finite
  difference equals $-1$ for each shipped estimand; the reported variance with `prevalence_se`
  matches a delta-method Monte Carlo over $\hat q$ to tolerance. Mutation: dropping $a_0$ fails.
- **T-B4 matched weights.** On an enumerable law with discrete $M$, the design II weights reproduce
  the population mean of a bounded function; with $\bar q_0(M)$ replaced by $1 - q_0$ it fails.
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
case share is not $q_0$). A matched family (design II, $M$ = a three-level age band, controls
matched on it, $J = 2$) with the matched weights (primary) and the unmatched weights $1 - q_0$
(control: bias). Gating cells: $n_1 = 2{,}000$ at both $J$ unmatched and at $J = 2$ matched. Replications sized from a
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

1. Plan review (sources read: `rows/X7/sources.md`, plans #976).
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
- **Q4. Sampling without replacement.** HVTN 505 sampled non-cases without replacement within
  strata, and no read source adjusts for it. Recommend documenting that the i.i.d. variance treats
  the second phase as Bernoulli sampling and is conservative under a fixed-size stratified second
  phase (the finite-population factor it omits is below one), rather than adding a correction no
  source derives.
- **Q5. Default `phase_one_learner`.** $G$ is a regression of a curve, which is not bounded and can be
  heavy-tailed under small $\pi$. Recommend the library's default continuous regressor and a pilot
  check of $G_n$'s $R^2$; the declared-$\pi$ arms of S1 show whether a poor $G_n$ costs coverage
  (it should cost only efficiency).
