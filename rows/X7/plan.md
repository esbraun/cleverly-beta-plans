# X7 plan: two-phase and outcome-dependent sampling

Rev 6.3, 2026-11-29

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
| Hejazi, van der Laan, Janes, Gilbert and Benkeser (2021), *Biometrics* 77(4), 1241-1253, doi 10.1111/biom.13375 | Section 2.1 | $V = (Y, W)$; $g_{0,C}(y, w) = P(C = 1 \mid Y, W)$; outcome-dependent sampling allowed; all cases sampled in HVTN 505 ($g_{0,C}(1, w) = 1$); i.i.d. units (sampling without replacement is not handled) |
| same | Section 2.3, Eq. (3); supplement S4 | $D = \frac{C}{g_{0,C}} D^F - (\frac{C}{g_{0,C}} - 1) G_0$, $G_0 = E[D^F \mid C = 1, Y, W]$ |
| same | Section 3.1 | $g_C$ on the full sample; $\bar Q$, $q_A$ weighted by $C/g_{n,C}$; the $(A, W)$ law the stabilised weighted empirical law; $G_n$ an unweighted regression of $D^F_n$ (initial nuisances) on $(Y, W)$ among $C = 1$ |
| same | Section 3.2.2; supplement S2, Algorithm 1 | TMLE: fluctuate $g_C$ with covariate $G_n / g_{n,C}$, then $\bar Q$ with weights $C / g^*_C$; one step solves $\sum (G_n/g^*)(C - g^*) = 0$ only with a universal submodel, otherwise iterate locally least favorable steps; $G_n$ not refitted; without step 1 it is source 2's reweighted TMLE |
| same | Section 3.2.3, Theorem 1; supplement S4, C1-C6 | asymptotic linearity with the EIF; C3 asks $o_P(n^{-1/4})$ of $G_n$ and of $g_{n,C}$; C4 the full-data remainder $o_P(n^{-1/2})$; C6 Donsker or cross-fitting; remainder $R_2 = R_2^F + E_0[(g_{n,C} - g_{0,C})/g_{n,C}\,(G_n - G_0)]$ |
| same | Section 3.2.4, Lemma 1 | multiple robustness |
| same | Section 3.3 | Wald interval from the empirical variance of the estimated EIF; needs every nuisance consistent |
| same | Section 4 | the reweighted estimator over-covers under an estimated parametric $g_C$ and is not asymptotically linear under a highly adaptive lasso $g_C$ |
| Rose and van der Laan (2011), *Int J Biostat* 7(1), Art. 17, doi 10.2202/1557-4679.1217 | Section 3, p. 3 | general $V \subseteq X$, $\Pi_0(V) = P(\Delta = 1 \mid V)$, MAR; $\Pi_0$ known, modelled or nonparametric |
| same | Section 3.2, pp. 4-5 | IPCW-TMLE: observation weights $\Delta/\Pi_n(V)$ in every fit and fluctuation; curve $(\Delta/\Pi_0) D^F$ when $\Pi_0$ is known (a consistent variance), minus its tangent-space projection when $\Pi_n$ is a maximum likelihood fit |
| same | Section 3.2.1, p. 6 | the efficient curve $(\Delta/\Pi_0) D^F - (\Delta/\Pi_0 - 1) E_0(D^F \mid \Delta = 1, V)$ for general $V$; the augmented update of $\Pi$ with covariate $E_n(D^F \mid \Delta = 1, V)/\Pi_n$ and offset $\operatorname{logit} \Pi_n$, iterated to convergence; the plain IPCW-TMLE is efficient with discrete $V$ and nonparametric $\Pi_n$ (p. 5) |
| van der Laan (2008), *Int J Biostat* 4(1), Art. 17, doi 10.2202/1557-4679.1114 | Section 1.1, pp. 1-5 | designs I (unmatched) and II (matched on $M$); sampling with replacement from a large population; $q_0$ must be known, and design II also needs $q_0(1 \mid m)$ for each $m$ |
| same | Definition 1, p. 10; Theorem 1, p. 10 | $D_{q_0} = q_0 D^*(\text{case}) + \bar q_0(M_1) \frac1J \sum_j D^*(\text{control}_j)$, $\bar q_0(M) = q_0\, q_0(0 \mid M)/q_0(1 \mid M)$, $\bar q_0 = 1 - q_0$ in design I; uncoupled independent samples: cases $q_0$, controls $(1 - q_0)/\bar J$; $P_0 D_{q_0} = P^*_0 D^*$ |
| same | Section 2.5, pp. 15-16; Theorems 5 and 6, pp. 26 and 29 | the case-control-weighted TMLE solves $P_n D_{q_0}(P^*_n) = 0$ and has curve $D_{q_0}$; $D_{q_0}$ is the canonical gradient in both designs |
| same | Appendix, pp. 39-40 | $q_0$ estimated in an independent sample with standard error $\sigma$: variance $\Sigma + \sigma^2 a_0 a_0^\top$, $a_0 = -[\partial_\psi P_0 D_{q_0}]^{-1} P_0(D_1 - D_0)$ |
| Rose and van der Laan (2008), *Int J Biostat* 4(1), Art. 19, doi 10.2202/1557-4679.1115 | Section 3.1, p. 6; Section 3.2.6, p. 9 | the weights in every fit, fluctuation and the average over $W$; the curve over case sets, $\hat\sigma^2 = n^{-1}\sum D_{q_0}^2$ |
| `txshift` source (github.com/nhejazi/txshift @ f8055a8, v0.4.0; the comparator pin is CRAN 0.3.8) | `R/eifs.R` `eif`, `ipcw_eif_update` (lines 57, 205-240); `R/tmle_txshift.R:77, 93-151` | Hájek-normalised IPC weights; $G$ by HAL or GLM on $V$ among $C = 1$; the $g_C$ fluctuation `C ~ -1 + offset(logit g) + G/g` with `bound_precision` clipping; the loop runs while $|P_n D| > \hat\sigma/(\sqrt n \max(10, \log n))$ and `n_steps <= max_iter` (10) |

Hejazi et al. state the theory for $V = (Y, W)$ and a stochastic shift. The row applies it to a
general $V \subseteq X$ and to the admitted estimands of Section 1. That is the setting of Rose and
van der Laan (2011), Section 3.2.1, whose efficient curve and iterated augmented update are the same
construction, and the remainder of supplement S4 depends on $D^F$ only through $R_2^F$ and through
$G_0 = E[D^F \mid C = 1, V]$. Each step is standard (a full-data EIF mapped by the
coarsening-at-random augmentation, a parametric submodel for $\Pi$), so it is a natural extension
under `guide/science.md`. Sampling without replacement or other dependence among the phase-2
indicators is not covered by any read source; the variance models phase 2 as independent
(Bernoulli) sampling given $V$, and the docs say so.

## 1. Scope

Both designs are point-treatment designs read by the point `TMLE`.

**Part A, two-phase sampling.** A cohort of $n$ units, phase-1 columns $V$ recorded on every unit,
and a phase-2 indicator $C$ with $P(C = 1 \mid X) = \pi(V)$ (sampling at random given $V$). $V$ may
contain the outcome, the treatment and any adjustment columns, so case-cohort and other
outcome-dependent second phases are covered. Phase-2-only columns (any of the treatment, the
adjustment columns, the outcome when it is not in $V$) may be missing where $C = 0$. The sampling
probability is declared (a column with the design's known $\pi$) or estimated by `sampling_learner`
on all $n$ rows. Units sampled with certainty are a declared certainty stratum (Section 2.1). The
estimator is the augmented two-phase TMLE (Hejazi et al., Section 3.2.2; Rose and van der Laan
2011, Section 3.2.1), with the interval from the two-phase EIF.

**Part B, case-control sampling.** Design I (unmatched cases and controls, counts fixed by
design, known population prevalence $q_0$) and design II (each case with $J$ controls matched on a
discrete $M$, known $q_0(1 \mid m)$ for every observed $m$), with the weights of van der Laan
(2008), Definition 1, and the case-control influence curve. Design I's variance is the
within-outcome-stratum variance; design II's is the variance over matched sets, the set being the
independent unit. In design I a prevalence estimated in an independent sample, declared with its
standard error, adds the Appendix term. The point estimate equals what the library reports today
with the same weights as fixed probability weights. What changes is the variance (the shipped
i.i.d.-row variance treats the case count as random and is conservative for the arm means) and the
declaration (the weights are built from the design, so a user cannot get them wrong).

**Admitted configurations (both parts).** The curve recovery $D^F = \mathrm{IC}/\tilde w$ and the
variance rule of Section 2 hold only where each reported curve is the globally normalised weight
times a mean-zero curve at the tilted law. Admitted:

- estimators: the point `TMLE`, in sample and cross-fitted (`cross_fit=True`), with
  `cv_evaluation=False`, `repeats=1`, `n_bootstrap=0`;
- a discrete treatment: the arm means `ey<a>` and the default contrasts built from them (`ate`,
  `rr`, `or`), `att` and `atc`;
- a continuous treatment: `policies=` of `ModifiedTreatmentPolicy` (additive and multiplicative
  shifts and the other shipped MTP forms) on each `ratio` route that passes T-A4;
- `simultaneous` bands, rebuilt from the reported curves (Section 3);
- declared `treatment_probabilities=` with `mechanism_law="target"` (randomized before sampling, as
  in a case-cohort subsample of a trial); experimental label;
- Part A only: user `weights=` beside the design (the chain-rule composition of Section 2.1);
  experimental label.

Each admitted family has a parametrised oracle identity test (T-A4). A family in the list that
fails it is moved to the refusals before the PR, not shipped.

**Refused, with text.** Every refusal raises `CapabilityError` before any learner runs; codes from
`cleverly._refusal`. An `implementation_gap` names X7, which stays on the roadmap with these as its
named remaining parts.

| composition | code | text (summary) |
| --- | --- | --- |
| two-phase with `policy_ratio="classifier"` on a discrete treatment (`_nuisance.py:2796-2804`), or the vector-treatment classifier route (`policy.py:4490, 4668`, `_nuisance.py:2628`) | `implementation_gap`, X7 | "This density-ratio route fits its classifier on every row and has no phase-2 restriction yet." (review 5, minor 4; the continuous-dose classifier route through `evaluate_by_classifier` is masked, Section 2.1) |
| either design with `id=` | `implementation_gap`, X7 | "Two-phase sampling of rows inside clusters is a different design: the sampling unit would be the cluster, with C constant within it and V a cluster-level record." |
| either design with `DRTMLE`, `CTMLE`, `AdaptiveIPTW`, `EP`, `DoseResponseTMLE`, `LTMLE`, survival or continuous-time designs | `implementation_gap`, X7 | "The two-phase correction needs the estimator's full-data influence curve as the weight times the curve at the tilted law, which is tested for the point TMLE only." |
| either design with `cv_evaluation=True`, `repeats` above 1, a learned rule, `msm=`, `incremental=`, effect modification or a `conditional_form`, `strata=`, `intermediate=` or a natural-course target | `implementation_gap`, X7 | "This option's curve is not the normalised weight times a curve at the tilted law (fold-normalised weights, a median or mean over splits, or a projection), so the two-phase augmentation cannot be read off it." |
| either design with `n_bootstrap` above 0 or the full-refit bootstrap | `implementation_gap`, X7 | "The shipped bootstrap resamples rows with fixed weights; a two-phase replicate must redraw cohort units and refit the sampling model and both passes, and a case-control replicate must resample within the outcome strata or the matched sets." |
| either design with `delta=` (missing outcome) or `treatment_delta=` | `invalid_declaration` | "The phase-2 indicator (or the case-control design) already declares what is unrecorded. A second coarsening is not covered by the two-phase influence curve." |
| either design with `treatment_probabilities=` and `mechanism_law="sample"` | `invalid_declaration` | "A two-phase or case-control fit estimates the population effect, where the declared chances hold only under mechanism_law='target'." |
| a learner without `sample_weight` support in any nuisance slot | `invalid_declaration` | "Rows outside phase 2 carry weight zero; a learner that ignores sample_weight would fit them." |
| a fitted sampling probability at its upper bound on a row the user has not declared certain | `invalid_declaration` | "The fitted sampling probability reached 1 on rows not declared certain. Declare the certainty stratum (certain=), or check the sampling model." |
| case-control with `weights=` | `invalid_declaration` | "A tilt of a case-control population needs the prevalence under the tilt, which the design does not give." |
| case-control with a non-binary outcome, or a `prevalence` outside (0, 1) | `invalid_declaration` | "Case-control sampling is defined by a binary outcome; the prevalence must be a known probability." |
| case-control with a prevalence estimated from the case-control rows themselves | `invalid_declaration` | "The case-control sample does not identify the prevalence (van der Laan 2008, pp. 4-5). Declare the known prevalence, or one estimated in an independent sample with its standard error (prevalence_se=)." |
| design II without $q_0(1 \mid m)$ for every observed $m$, or with a continuous $M$ | `invalid_declaration` | "A matched design needs P(Y = 1 \| M = m) for each matching level (van der Laan 2008, pp. 4-5, Definition 1)." |
| design II with `prevalence_se` above 0 | `invalid_declaration` | "In a matched design the weights depend on the prevalence only through a common factor that the normalisation removes, so its standard error has no first-order effect; the uncertainty that matters is in P(Y = 1 \| M = m), which no read source covers. Declare P(Y = 1 \| M = m) as known." |

**Out of scope.** Designs whose second phase depends on unrecorded variables (not identified),
multi-wave adaptive sampling, sampling without replacement (no read source), and survey designs
with strata and PSUs (X2 and the survey rows).

## 2. Theory

### 2.1 Part A

Full data $X = (W, A, Y)$ with law $P^X$ and a full-data parameter $\Psi^F$ with nonparametric EIF
$D^F$. Observed data $O = (V, C, C X)$ with $V \subseteq X$ always recorded and
$P(C = 1 \mid X) = \pi_0(V)$, with $\pi_0 \ge \pi_{\min} > 0$. Identification: on phase 2,
$dP^X \propto \frac{C}{\pi_0(V)} dP$, so $\Psi^F(P^X) = \Psi^F(P_{C/\pi_0})$, the tilted law the
library already estimates (`data/weighting.py`, "The estimand").

EIF (Hejazi et al., Section 2.3, Eq. (3); Rose and van der Laan 2011, Section 3.2.1, p. 6):
$$D(O) = \frac{C}{\pi_0(V)} D^F(X) - \Big(\frac{C}{\pi_0(V)} - 1\Big) G_0(V), \qquad G_0(V) = E[D^F(X) \mid V, C = 1].$$
It is the same whether $\pi_0$ is known or not, because it is orthogonal to the tangent space of
the coarsening mechanism. It is nonzero on $C = 0$ rows, where it equals $G_0(V)$.

**Certainty stratum.** Rows with $\pi_0(V) = 1$ by design (every case in a case-cohort study) are
declared with `certain=` (a 0/1 column, which must be a function of $V$: the fit refuses a
`certain` column that is not in `phase_one`, or the declared $\pi$ equal to 1). On them $C = 1$,
$C/\pi - 1 = 0$, they carry no $G$ term, they are left out of the sampling model's likelihood and
of `sampling_bounds`, and the fit refuses a declared-certain row with $C = 0$. The sampling model
is fitted on the other rows only, so a correct parametric model is
$\pi(V) = 1\{\text{certain}\} + 1\{\text{not certain}\}\operatorname{expit}(\alpha + \beta^\top V)$,
with columns of $V$ that are constant among those rows (in a case-cohort study, $Y$) dropped before
the fit. On the rows that are not certain, $\pi_n$ and every iterate $\pi^*$ are bounded to
$[\,$`sampling_bounds`$,\ 1 - 10^{-6}]$; a fitted value reaching the upper bound there is refused
(Section 1), and the lower bound's share is reported. The tilt's stopping rule is evaluated at the
bounded $\pi^*$; on a row clipped to the lower bound the logistic fit's value is not the $\pi^*$
used, so the constant-direction equation $\sum C/\pi^* = n$ holds exactly only when the bound share
is zero, and otherwise to the stopping tolerance (review 3, minor 5).

**User weights.** With user probability weights $w$ beside the design, the full-data target is
$\Psi^F(P^X_w)$ with full-data curve $(w/E w)\,D^F_w$, a chain-rule step (`data/weighting.py`, "The
influence curve"). The pass weights are $w/\pi$, the recovered curve is divided by the $\pi$ factor
of the normalisation only, and $G$ regresses $(w / \bar w_n) D^F_w$. Experimental label.

**Estimator.** One cohort `CausalData` of $n$ rows (Section 3, "Data"), with $\pi_n$ declared or
fitted and bounded below by `sampling_bounds` (default $5/(\sqrt n \log n)$ at the cohort $n$). One
fold partition over the $n$ rows, stratified by $C$ alone (the treatment on $C = 0$ rows is a fill
value; the shipped fits do not stratify by treatment, `tmle.py:7075`), is drawn once and passed as
frozen folds to every nuisance below when `cross_fit=True`.

**Learners see phase-2 rows only.** Every nuisance learner of both passes is fitted on the
positive-weight rows of its training fold and predicts on all rows. On two-phase fits only,
`fit_nuisances` passes its `fit_mask` (the current mask and weights above 0) to every cross-fit call
and to the density routes `fit_conditional_density` / `fit_mixed_density`
(`_nuisance.py:2665-2687`), which call `fit_learner` directly and take their bin edges from the rows
they are given, and to the classifier density-ratio route (`classifier_ratio`, reached from
`evaluate_by_classifier`, `interventions/policy.py:4428, 4574`, which today passes no mask); the
dose-atom preflights read the same restricted rows. Ordinary fits keep their
rows, since zero user weights are legal there and an unconditional filter would change them
(review 3, M1). Zero weights alone do not keep
a row out of a fit: `fit_learner` hands every row to the learner (`learners/_fitting.py:266-279`),
the default library scales before its penalised fits with no weights
(`learners/library.py:76-79, 104-105`), boosters bin on all rows, and `SuperLearner` stratifies its
inner folds on all rows (`super_learner.py:346-352`); filling the $C = 0$ rows two ways moved the
default-library ATE by $6.3 \times 10^{-4}$ (review 2, N1). The restriction is a two-phase path in
the nuisance fit, so ordinary weighted fits do not change. The
support checks and diagnostics count positive-weight rows on this path (`tmle.py:5345-5380`,
`_check_training_support`; `sensitivity/positivity.py:683-700`).

1. Pass 1: the point TMLE on the cohort data with weights $C/\pi_n$ (zero off phase 2). Its row
   curve is $\tilde w_i D^F_n(O_i)$ with mean-one weights $\tilde w$
   (`inference/influence.py:3395`), so $D^F_{n,i} = \mathrm{IC}_i / \tilde w_i$ on phase-2 rows.
2. Basis curves: a rank-revealing (column-pivoted QR, relative tolerance $10^{-10}$) selection of
   the reported pass-1 curves on phase-2 rows, together with the arm curves of every reported
   estimate that carries `components` (the arms of `ate`, `tmle.py:8538-8556`), so that each arm's
   augmented curve is the same linear map of the basis and the rebuilt difference still equals the
   difference of its rebuilt arms to the 1e-9 that `with_components` checks
   (`influence.py:2398-2404`; review 5, minor 1). Every reported curve is an exact linear combination
   of the basis, with coefficients $c_{kj}$ found by least squares on phase-2 rows and checked to
   residual below $10^{-10}$ relative (the fit refuses otherwise). On the default binary report the
   seven curves have rank 4 (review M3). $G_{n,j}$ regresses each basis curve on $V$ among
   phase-2 rows that are not certain, unweighted (`phase_one_learner`), and predicts on all rows;
   each reported $G_{n,k} = \sum_j c_{kj} G_{n,j}$. The map $c_{kj}$ used in the reported curve
   (step 5) is recomputed on the pass-2 curves, so that a ratio's augmentation uses $\psi^*$ and the
   reported `rr` equals `ratio("ey1", "ey0")` (review 2, minor 1); the span, and so the solved
   equations, do not change.
3. Sampling tilt on the rows not certain. The tilt columns are $(1, G_{n,1..J})/\pi_n$ evaluated
   on those rows, selected by pivoted QR at the same relative tolerance, since independent basis
   curves need not give independent $G$ functions of $V$ (a linear $G$ on $V = (W_1, Y)$ spans at
   most three directions; review 2, N4). The submodel is
   $\operatorname{logit} \pi_\epsilon = \operatorname{logit} \pi_n + \epsilon^\top x$ for the selected columns $x$,
   fitted by logistic MLE of $C$ and iterated (re-offset at the current $\pi$, covariate divided by
   the current $\pi$) until $\max_j |n^{-1}\sum_i (C_i - \pi^*_i)(1, G_{n,j,i})/\pi^*_i|$ is below
   $\hat\sigma_j / (\sqrt n \log n)$ ("solved"; $\hat\sigma$ is the std of $C/\pi_n$ for the
   constant direction and of the pass-1 basis curve for direction $j$), and the tilt keeps stepping
   until a step no longer moves the scores ("settled"), at most 25 steps; a fit not solved at the
   end refuses (implementation review 1, deviation 1). Iterating is
   required: one step with $\pi_n$ in the covariate solves the score with $\pi_n$, not $\pi^*$, in
   the denominator (`sources.md` section 1, the reader's derivation; Rose and van der Laan 2011, p.
   6, "iterate this updating process of the missingness mechanism until convergence"; supplement S2
   allows the iterative locally least favorable form). The constant direction makes
   $\sum_i C_i/\pi^*_i = n$, so the mean-one pass-2 weights are exactly $C/\pi^*$. Because the
   dropped columns and every reported $G_{n,k}$ are in the span of the selected columns, each
   reported parameter's equation
   $\sum_i (C_i/\pi^*_i - 1) G_{n,k,i} = 0$ holds once the basis equations do.
4. Pass 2: the point TMLE on the cohort data with weights $C/\pi^*$, refitting every nuisance,
   fluctuation and the plug-in average with $\pi^*$, on the same frozen folds. With $\pi^*$ in the
   plug-in as well as the fluctuation, the two parts of condition C1 cancel exactly (`sources.md`
   section 1, second caution).
5. Reported curve, for each reported parameter, on all $n$ rows:
   $\mathrm{IF}_{k,i} = \frac{C_i}{\pi^*_i} D^{F*}_{k,i} - (\frac{C_i}{\pi^*_i} - 1) G_{n,k}(V_i)$,
   where $\frac{C_i}{\pi^*_i} D^{F*}_{k,i}$ is pass 2's own curve. Then
   $P_n \mathrm{IF}_k = P_n \mathrm{IC}^{(2)}_k - n^{-1}\sum_i (C_i/\pi^*_i - 1) G_{n,k,i} = 0$ up to
   the targeting tolerances. The variance is $\operatorname{Var}_n(\mathrm{IF})/n$ through
   `make_estimate` (`inference/influence.py:2752`).

One pass of steps 2-4 suffices: both equations are solved at the end, and $G_n$ from pass 1 rather
than pass 2 changes the remainder only by a product of the sampling error and the difference of two
consistent estimates of $D^F$. `txshift` iterates the whole loop instead; the comparator states
which variant it compares.

Remainder. Supplement S4 gives $R_2 = R_2^F + E_0[(g_{n,C} - g_{0,C})/g_{n,C}\,(G_n - G_0)]$. Writing
$P^*$ for the pass-2 nuisances and $G^*_0 = E_0[D^F(P^*) \mid V]$,
$$\psi^* - \psi_0 = (P_n - P_0) D(P^*) + R_F(P^*, P^X_0) + E_0\Big[\frac{\pi_0 - \pi^*}{\pi^*} (G^*_0 - G_n)\Big],$$
a full-data second-order term and a product of the sampling error and the error of $G_n$ (which
splits into the regression error and $E[D^F(P^*) - D^F(P^{(1)}) \mid V]$). With $\pi$ declared,
$\pi^* - \pi_0 = O_P(n^{-1/2})$ from the tilt, still second order.

**Linear-remainder check.** No nuisance is a reduced regression on an estimated index. $G_n$
regresses an estimated pseudo-outcome on the observed $V$ and enters only through the product with
the sampling error; $\pi_n$ regresses $C$ on observed $V$. Not of the linear form; no withholding
status.

Labels. The support key gets `weighting="two_phase"` and records the `sampling_learner` and
`phase_one_learner` classes (as `_support.py:1340-1345` records the other learners). The rows the
studies register read supported; every other admitted configuration reads experimental.

### 2.2 Part B

Design I: $n_1$ cases i.i.d. from $P^X(\cdot \mid Y = 1)$ and $n_0$ controls i.i.d. from
$P^X(\cdot \mid Y = 0)$, $n_1, n_0$ fixed, $q_0 = P^X(Y = 1)$ known, sampling with replacement from
a large population (van der Laan 2008, pp. 1-5). The weights $q_0/n_1$ on cases and $(1 - q_0)/n_0$
on controls make the weighted empirical law estimate $P^X$ (Definition 1, uncoupled form); with
mean-one weights $\tilde w_i = n q_0 / n_1$ and $n (1 - q_0)/n_0$ the weighted TMLE estimates
$\Psi^F(P^X)$, with curve $\tilde w_i D^F_i$.

Variance. With fixed counts the two samples are independent, so
$\operatorname{Var}(\psi_n) \approx q_0^2 \operatorname{Var}(D^F \mid Y = 1)/n_1 + (1 - q_0)^2 \operatorname{Var}(D^F \mid Y = 0)/n_0$.
The shipped variance estimates $q_0^2 E[(D^F)^2 \mid 1]/n_1 + (1 - q_0)^2 E[(D^F)^2 \mid 0]/n_0$,
larger by $q_0^2 m_1^2/n_1 + (1-q_0)^2 m_0^2/n_0$ with $m_y = E[D^F \mid Y = y]$. The case-control
variance centres within each outcome stratum:
$$\hat V = n^{-2} \sum_{y \in \{0,1\}} \frac{n_y}{n_y - 1} \sum_{i : Y_i = y} (\mathrm{IC}_i - \overline{\mathrm{IC}}_y)^2 .$$
In expectation it equals the variance of the set curve $D_{q_0}$ (Definition 1, p. 10; Rose and van
der Laan 2008, Section 3.2.6, p. 9) over $n_1$ sets at $n_0 = J n_1$: with
$q_0 m_1 + (1 - q_0) m_0 = 0$ the cross terms cancel to
$q_0^2 \operatorname{Var}(D^F \mid 1) + (1-q_0)^2 \operatorname{Var}(D^F \mid 0)/J$ per set. The
stratified form is used because it does not depend on an arbitrary coupling of controls to cases
and covers $n_0$ not a multiple of $n_1$. It is an identity in expectation, not in sample; T-B2
tests it that way.

Design II (matched on a discrete $M$, $J$ controls per case drawn given $M = M_1$, $Y = 0$):
controls are weighted $\bar q_0(M_1)/J$ with $\bar q_0(m) = q_0 q_0(0 \mid m)/q_0(1 \mid m)$ and cases
$q_0$ (Definition 1), so that $P(m \mid 1)\bar q_0(m) = (1 - q_0) P(m \mid 0)$. The common factor
$q_0$ cancels under mean-one normalisation, so the estimate depends only on $\{q_0(1 \mid m)\}$;
`prevalence` is not required in design II. The matched sets are the i.i.d. units, so the variance is
the empirical variance of the set curve over sets divided by the number of sets: the library's
cluster variance with the set as the cluster (`inference/cluster.py:95, 161-165`). Theorems 5 and 6
(pp. 26, 29) make $D_{q_0}$ the canonical gradient in both designs.

Estimated prevalence, design I (Appendix, pp. 39-40): with $\hat q$ from an independent sample and
standard error $\sigma$, the variance adds $\sigma^2 a_0 a_0^\top$ with
$a_0 = -[\partial_\psi P_0 D_{q_0}]^{-1} P_0(D_1 - D_0)$, $D_1$ the case term and $D_0$ the mean
control term without the prevalence factors. For the admitted mean-type parameters (arm means and
their linear contrasts, `att`, `atc`, MTP means) $\partial_\psi P_0 D_{q_0} = -1$, so $a_0$ is the mean
of $D^F$ over cases minus its mean over controls; ratios take $a_0$ through the delta method of
their arm means. T-B3 checks the derivative per admitted family by finite difference.

Contrasts and ratios read the same covariance rule for the stacked curves. The remainder is the
full-data one; the weights are known constants, so there is no sampling term. Linear-remainder
check: not of that form. Label: `weighting="case_control"`.

## 3. Code

New module `src/cleverly/estimators/two_phase.py` (joins an area of `tests/docs_map.py`).

- **Declarations.** `PointTreatment` (`study.py:534`) gains `phase_two: str | None` (the 0/1
  indicator), `phase_one: Sequence[str] = ()` (the always-recorded columns $V$, which may name the
  outcome, the treatment and adjustment columns), `sampling_probability: str | None` (the column
  of the declared $\pi$), `certain: str | None` (the 0/1 certainty column) and
  `case_control: CaseControl | None`. `CaseControl(prevalence: float | None = None,
  prevalence_se: float = 0.0, matched_set: str | None = None, matched_on: str | None = None,
  prevalence_given_match: Mapping[Any, float] | None = None)` is a frozen dataclass in
  `two_phase.py`, exported from `cleverly`. `TMLE.fit` (`tmle.py:1956`) gains the same keywords for
  frames; `TMLE` gains `sampling_learner`, `phase_one_learner` and `sampling_bounds`.
  `__post_init__` and the fit entry check every Section 1 refusal before any learner.
- **Data: one cohort `CausalData` of $n$ rows.** Phase-2-only columns are NaN where $C = 0$, and
  `check_covariates` (`data/validate.py:616`) and `encode_treatment` (`validate.py:138`) refuse NaN.
  `PointTreatment.prepare` (`study.py:772`) therefore fills each phase-2-only column on $C = 0$
  rows with a fixed fill value (the column's phase-2 median for numeric columns, its first level for
  categorical ones) and attaches a `TwoPhaseRecord` (the $C$ vector, the $V$ matrix with its
  encoding, the declared $\pi$ and certainty column, the fill mask) as `CausalData.two_phase`,
  carried through `subset` (`causal_data.py:1608-1645`) and `to_frame` (`causal_data.py:2235`) as
  `source` is (`causal_data.py:432-436`). The record also stores the user `weights=`, so a refit
  from `result.data`, whose weights are the final $C/\pi^*$, rebuilds $w/\pi$. `CausalData.n` is the cohort $n$, so every reported curve
  has `data.n` rows, and `result.data` is this cohort data with the final weights $C/\pi^*$ (B2 of
  the review). Rows off phase 2 carry weight zero and count toward $n$ (`data/weighting.py`,
  "Normalisation"); the learners never see them (Section 2.1, "Learners see phase-2 rows only"). The new
  `CausalData.with_weights(weights, *, estimated: bool)` (internal; the record keeps
  `weights_estimated=False` for a declared $\pi$ and the support key's `two_phase` value, not
  `estimated`, for a fitted one) returns a copy with replaced weights.
- **Readers of the filled rows.** A reader that reduces a data column without the weights would see
  the fill values, and one that counts rows would count rows the fit gives weight zero. The
  implementation's first step greps every reader of `data.treatment`, `data.covariates`,
  `data.outcome`, `arm_fractions`, `treated_fraction` and `n` in `src/cleverly/` and lists them in
  the PR; each is weight-aware already, restricted to positive weights, or changed to be. Two tests
  guard it: T-A7 (fill invariance) catches readers of the values, and T-A7b (deletion equivalence)
  catches readers that count rows.
- **Refute adapters** in `two_phase.py`, each reached through the dispatch above:
  the placebo permutation (`_permuted_treatment`, `refute.py:888-905`, gains a two-phase branch that
  permutes among phase-2 rows when the treatment is not in $V$, and refuses when it is, and a
  case-control branch that permutes within each outcome stratum, or within sets in design II); the
  random common cause adds its column to the record's $V$ and to the adjustment set; the subset
  draw (`_subset_draw`, `refute.py:5322-5340`) draws cohort units for two-phase, and cases and
  controls at the same rate (whole sets in design II) for case-control.
- **Engine.** `fit_two_phase(estimator: TMLE, data: CausalData) -> TMLEResultSet` in `two_phase.py`.
  The fit dispatch sits in `TMLE._fit_single` and `_planned_fit_single`, the paths that `fit`,
  `refit` (`tmle.py:3066-3070`), `_planned_refit` (`tmle.py:3092-3095`) and every refuter reach
  (`validation/refute.py:3608, 5934, 6207-6227, 6420, 6466`), with an internal flag so that the two
  passes do not recurse. The planner dispatch sits in `_plan_single` (`tmle.py:2227, 2284`), which
  both previews reach, so the X7 refusals are raised in the preview too
  (`tests/unit/_declaration_support.py:77-93`) and `planned_fits` counts both passes,
  `sampling_learner` and `phase_one_learner`. The retarget dispatch sits inside `TMLE.retarget` /
  `_retarget_detailed` (`tmle.py:6520`), keyed on `data.two_phase` or `data.case_control`; it serves `truncation_curve`
  (`sensitivity/positivity.py:1474-1476, 1654`) and the `evalue` derived risk ratio
  (`sensitivity/_derived.py:50`). It retargets pass 2 at the new bound for the full basis set,
  whatever `estimands=` the caller asked for (the derived `rr` asks for `("rr",)`,
  `_derived.py:53`, and `_in_report_order` returns only the names requested, `tmle.py:8484-8505`),
  recomputes $c_{kj}$ from the retargeted basis curves, returns the requested names (review 5,
  minor 2), and re-augments with the held $G_{n,j}$ and $\pi^*$, which pass 2's
  `NuisanceEstimates` carry (one set per fit); the sampling equation does not read `g_bounds`, so
  both equations stay solved. On a case-control fit it retargets with the design weights and
  applies the same curve construction as the fit (stratum centring and the prevalence component,
  below) to the retargeted curves, so a retargeted interval keeps the case-control variance
  (review 4, M2).
  It draws the cohort fold partition once (`learners/crossfit.py:1211`, stratified by $C$ alone) and passes it as frozen folds (`_frozen_folds`, `tmle.py:1491, 2999-3091`) to pass 1,
  pass 2, `sampling_learner` and `phase_one_learner`. It runs steps 1-5 of Section 2.1; the sampling
  tilt is a small helper beside the logistic Newton loop of `fluctuation/iterative.py:660-720`,
  with a rank check on its covariate matrix. Each reported `ParameterEstimate` is rebuilt by
  `make_estimate(name, psi, curve, n=n, ...)` (`influence.py:2752`) carrying `covariance_rule`,
  `scale`, `log_psi`, `bounds` and `rule_widened` from pass 2, as `embedded` does
  (`tmle.py:8148-8165`), and re-stamped by `stamp_inference` (`influence.py:725`).
  `dataclasses.replace` is not used, because it leaves the variance stale. An estimate with
  `components` (the arms of a binary `ate`, read by the MOVER interval) gets its rebuilt arms
  re-attached with `with_components`, as `embedded` does (`tmle.py:8170-8178`), in both parts
  (review 4, minor 4). The `simultaneous`
  bands are rebuilt from the rebuilt curves by the same builder (`tmle.py:3903-3958`).
- **Case-control.** `fit_case_control` in `two_phase.py`, reached through the same dispatch:
  builds the mean-one weights from $q_0$,
  the counts and (design II) $\bar q_0(M)$, runs the weighted fit, then rebuilds each estimate with
  the stratified variance (design I) or the cluster variance over matched sets (design II, the set
  column passed as the cluster), plus the prevalence term when `prevalence_se > 0`. The stratified
  variance is obtained by centring each reported design I curve within its outcome stratum before
  the estimate is stamped and adding the overall mean back:
  $c_i = s_{y_i}(\mathrm{IC}_i - \overline{\mathrm{IC}}_{y_i}) + \overline{\mathrm{IC}}$ with
  $s_y = \sqrt{n_y/(n_y - 1)} \cdot \sqrt{(n-1)/n}$, so that the library's ddof-1 variance of $c$
  equals $\hat V$ of Section 2.2 and the curve's mean, which `score_check` and the
  `rule_widened` margin read (`validation/score.py:777-794`, `influence.py:1662-1678`), is kept
  (review 4, M1). The i.i.d. variance, the joint covariance
  (`influence_covariance`, `inference/cluster.py:360`), `contrast()` and `ratio()` through
  `smooth_contrast` / `ratio_contrast` (`inference/results.py:463, 534`), and the multiplier bands
  (`tmle.py:3933-3945`) all read the centred curves, so none needs a new argument (review 3,
  minor 4). The map is linear, so a contrast of mapped curves is the mapped contrast. The
  prevalence term $\sigma^2 a_0 a_0^\top$ enters the same curves as one shared component: the
  centred case indicator $u_i = 1\{Y_i = 1\} - n_1/n$, scaled so that its ddof-1 variance is 1,
  added to estimate $j$'s curve times $\sqrt{n}\,\sigma a_{0,j}$, where $a_{0,j}$ is read linearly
  off estimate $j$'s uncentred curve as its mean over cases minus its mean over controls (Section
  2.2), so the contrast, ratio and MOVER identities hold exactly (review 5, nit 2). It is the direction of an error
  in $\hat q$, has mean zero, is orthogonal to every stratum-centred curve by construction (also to
  curves built later, such as a contrast), and needs no seed (review 4, minor 1). Because $u$ is
  orthogonal to the curves, each variance gains
  exactly $\sigma^2 a_{0,j}^2$ and each covariance $\sigma^2 a_{0,j} a_{0,l}$, and contrasts, ratios
  (through `ratio_contrast`'s delta method) and the bands read the term with no new argument; T-B3
  checks it. The design record is `CausalData.case_control`, carried like `two_phase`.
- **Result.** `TMLEResult.extra["two_phase"]` records $n$, $n_2$, the certain count, the sampling
  route, the tilt's steps and final score, the $\pi^*$ range and bound share, the basis rank, the
  tilt rank and
  $G_n$'s $R^2$ per basis curve; `extra["case_control"]` records the design, $q_0$, $n_1$, $n_0$,
  the set count. The summary prints the design line (`_summary/_data.py:187` area); the support key
  reads `weighting="two_phase"` or `"case_control"` (`_support.py:568`, `_weighting`).
- **Refusals** at `fit_two_phase` / `fit_case_control` entry and in `PointTreatment.__post_init__`,
  with the texts of Section 1, each in `docs/technical-reference/scope-and-refusals.md`.

## 4. Tests

Unit tests in `tests/unit/test_two_phase.py` and `tests/unit/test_case_control.py`.

- **T-A1 exact-law EIF on the code path.** A discrete law with $V = (Y, W_1)$ and phase-2 $A$,
  $W_2$, small enough to enumerate. Run `fit_two_phase` with oracle $\bar Q$, $g$
  (`tests/conftest.py` oracles), an oracle sampling learner and an oracle `phase_one_learner`, and
  compare the reported curve row by row with the Gateaux derivative of the observed-data functional
  computed numerically. Nonzero $G_0$ on $C = 0$ rows is the witness. Mutation controls on the code
  path (monkeypatched sign of the augmentation, the augmentation dropped, the curve zeroed on
  $C = 0$ rows) each fail the comparison by more than a named floor.
- **T-A2 equations solved.** On a simulated fit, $|P_n \mathrm{IF}_k| \le$ tolerance for every
  reported $k$, $\sum C/\pi^* = n$ to $10^{-8}$ on a law with no row clipped by `sampling_bounds`, and each reported $\sum (C/\pi^* - 1) G_{n,k}$ below
  tolerance when only the selected tilt columns are tilted, including with a linear
  `phase_one_learner` on the case-cohort family (tilt rank below the basis rank); reported `rr`
  equals `ratio("ey1", "ey0")`. A mutation that skips the tilt, and one that takes a
  single tilt step, each leave the second sum above it.
- **T-A3 reductions.** With $\pi$ declared constant and $V$ empty, $G_n$ is a constant and the
  estimate and SE match the complete-case unweighted fit on the phase-2 rows up to the finite-$n$
  factor; with every row certain, the fit equals the ordinary TMLE.
- **T-A4 curve identity per admitted family.** A parametrised oracle-nuisance test of
  $\mathrm{IC}/\tilde w$ against the longhand tilted-law curve, for each admitted estimand family and
  MTP route, in sample and cross-fitted, on a law with outcome-dependent weights, modelled on
  `tests/unit/test_weighted_estimand.py` and the Gateaux files
  `test_influence_gateaux_shift.py`, `test_influence_gateaux_learned_rule_weighted.py`. It also
  covers user weights beside the design and `treatment_probabilities=` with
  `mechanism_law="target"`.
- **T-A5 refusals.** Each Section 1 refusal, with its code, raised before any learner.
- **T-A6 data.** Phase-2-only columns NaN off phase 2 fit; NaN in a phase-1 column, NaN on a
  phase-2 row, and a declared-certain row with $C = 0$ are refused.
- **T-A7 fill invariance.** Two fill values on $C = 0$ rows give identical estimates, curves,
  bands, plot data for every plot the matrix draws on the family, and the diagnostics
  `positivity_report`, `nuisance_models`, `score_equations`, the influence outliers, balance,
  calibration, the learner risks and the fit warnings. Run on the default library, on the S1
  booster and on GLM learners, on the S1 shift family's continuous-dose density route, and on the
  classifier density-ratio route.
- **T-A7b deletion equivalence.** Each pass's nuisance fits, fluctuation, plug-in, support checks
  and the diagnostics of T-A7 on the cohort data agree with the same computations on the phase-2
  rows alone, with the same weights and folds restricted, except the documented cohort-$n$ items
  (the curve length, `sampling_bounds`, the $G$ term).
- **T-A11 refits go through the design.** `result.estimator.refit(result.data, frozen_folds=<the
  fit's folds>)` reproduces the reported estimates and curves; each supported refute row's refit
  curve is nonzero on $C = 0$ rows; `truncation_curve` at the fit's own bound reproduces the fit,
  and at a second bound equals a refit whose pass 2 uses that bound with $G_n$ and $\pi^*$ held; the
  `evalue` derived risk ratio reads the augmented curves. A fixed-weight refit fails each.
- **T-A12 preview parity.** Every X7 refusal, including the placebo refusal when $A \in V$ and the
  classifier-route refusals, is raised by the planner preview as by the fit, and
  `planned_fits` counts both passes and the two design learners.
- **T-A13 arms and derived ratio.** A two-phase `ate` fit reports `interval_scale == "mover"` and
  its rebuilt arms difference to the rebuilt `ate` curve within 1e-9; `evalue`'s derived `rr`
  on a two-phase fit equals `ratio("ey1", "ey0")` of a full retarget at the same bound. Mutation:
  leaving the arm curves out of the basis fails the first (review 5, minors 1 and 2).
- **T-A8 certainty stratum.** A case-cohort law with $\pi = 1$ on cases: the tilt excludes them,
  the fitted model is the stated mixture, and the reported curve has no $G$ term on them.
- **T-A9 folds.** Every nuisance (both passes, $\pi_n$, $G_n$) assigns each row to the same fold.
- **T-A10 bands.** The two-phase result's simultaneous band reads the augmented covariance (a
  mutation that keeps pass 2's band fails).
- **T-B1 weights.** Design I weights reproduce the population mean of any bounded function on an
  enumerable law.
- **T-B2 stratified variance.** On an enumerable law, the expectation of the stratified variance
  equals the set-curve variance, and the i.i.d.-row variance exceeds it by
  $q_0^2 m_1^2/n_1 + (1-q_0)^2 m_0^2/n_0$. In sample, the decomposition
  $\sum (\mathrm{IC} - \overline{\mathrm{IC}})^2 = \sum_y SS_y + \sum_y n_y (\overline{\mathrm{IC}}_y - \overline{\mathrm{IC}})^2$
  holds with matching denominators. Exact in sample: the reported design I variance equals
  $\hat V$ of Section 2.2 computed directly from the stratum sums to $10^{-12}$, and the reported
  score equals the uncentred curve's mean (review 4, M1 and minor 3). Mutations: the i.i.d.-row rule
  fails the expectation identity; dropping $\sqrt{(n-1)/n}$ fails the in-sample identity.
- **T-B3 prevalence term.** On an enumerable law, $\partial_\psi P_0 D_{q_0}$ by finite difference
  equals $-1$ for each admitted mean-type family; the reported variance with `prevalence_se`
  matches a delta-method Monte Carlo over $\hat q$; in sample, the reported covariance matrix
  equals the stratified one plus $\sigma^2 a_0 a_0^\top$ to $10^{-12}$, also for a contrast. A
  case-control `truncation_curve` at the fit's own bound reproduces the fit's interval with the
  prevalence term. Mutations: dropping $a_0$ fails; a $u$ not orthogonal to the curves fails the
  in-sample identity; sending case-control through the shipped retarget fails the
  `truncation_curve` check (review 4, M2). Also: `truncation_curve` at a second bound equals a
  direct rebuild of the retargeted curves with the same map; the `evalue` derived `rr` reads the
  rebuilt curves and the prevalence term; on design I a binary `ate` reports
  `interval_scale == "mover"` (design II uses the set as the cluster, where MOVER is off,
  `influence.py:1418, 1439`). The score check of T-B2 is also run with `prevalence_se > 0`, with an
  uncentred-$u$ mutation that moves the score (review 5, minor 3 and nit 1).
- **T-B4 matched weights.** On an enumerable law with discrete $M$, the design II weights reproduce
  the population mean of a bounded function; replacing $\bar q_0(M)$ by $1 - q_0$ fails; the
  variance equals the cluster variance over sets.
- **Capability sweep and plot matrix.** `fit_tmle_two_phase` and `fit_tmle_case_control` in
  `tests/unit/_capability_sweep_support.py` with `KINDS` entries and the must-run rows of Section 6;
  families `point_tmle_two_phase` and `point_tmle_case_control` in
  `tests/unit/test_plotting_result_matrix.py` `FAMILIES` with full `EXPECTED` rows.

## 5. Studies

Two Python studies gate the merge; one R comparator phase follows. Each goes through the Opus
design review before any run. Replication counts are sized in each study's design test from a
pilot, by the rules of `guide/studies.md` ("Sizing"); each study record holds one $n$ (the gating
$n$), and the smaller $n$ is a separate reporting-only record.

### S1 `two-phase-tmle` (Python, gating)

Laws (two families, distinct seed streams; constants fixed in the design test before the
declaration so that the stated shares hold, computed by Monte Carlo at $10^6$):

- **Shift family:** Hejazi et al. Section 4.1's $W$, $A$ and $Y$: $W_1 \sim N(3, 1)$,
  $W_2 \sim \mathrm{Bern}(0.6)$, $W_3 \sim \mathrm{Bern}(0.3)$, $A \mid W \sim N(2(W_2 + W_3), 1)$,
  $Y \mid A, W \sim \mathrm{Bern}(\operatorname{expit}((W_1+W_2+W_3)/3 - A))$. Its sampling law gives a
  phase-2 share of 0.69 with $\pi \ge 0.19$ (review M5), too weak a two-phase effect to separate
  the controls, so the study uses
  $C \mid Y, W \sim \mathrm{Bern}(\operatorname{expit}(\alpha + (W_1+W_2+W_3)/3 + Y))$ ($\beta = -1$ in
  the form $-\beta Y$: cases oversampled, as in case-cohort practice), with $\alpha = -2.63$ set in the
  design test for a phase-2 share of 0.30; the Monte Carlo minimum of $\pi$ at $10^6$ draws is
  0.041 (review 2, minor 4). With $W_1$ Gaussian, $\inf \pi = 0$, so $\pi_0 \ge \pi_{\min}$ holds
  only in the Monte Carlo sense, but every moment of $1/\pi$ is finite, and `sampling_bounds` is
  reported per draw. $V = (W, Y)$, $A$
  phase-2. Target: the additive shift by $\delta = 0.5$. Truths and intercepts are exact quadrature
  (Gauss-Hermite), each checked in the design test against a Monte Carlo at $10^6$.
- **Case-cohort ATE family:** $W_1 \sim N(0,1)$ phase 1, $W_2 \sim \mathrm{Bern}(0.5)$ phase-2
  only, $A \mid W$ logistic in both, $Y \mid A, W$ logistic with prevalence 0.15; every case
  sampled (certain), controls sampled with $\operatorname{expit}(\alpha + \beta W_1)$ at an
  average of 0.25, so the phase-2 share is $0.15 + 0.85 \times 0.25 = 0.36$. $V = (W_1, Y)$. Target:
  ATE.

Sampling routes per family: declared (true $\pi$); fitted by the correct parametric model (the
mixture of Section 2.1 on the case-cohort family, a logistic on $(W, Y)$ on the shift family); and
fitted by a shallow regularized booster (`guide/studies.md` design rule on boosters), the flexible
route. Estimator arms, with the failure each control targets:

| arm | role | predicted reading |
| --- | --- | --- |
| augmented two-phase TMLE | primary, gated calibration (SE ratio band, coverage, bias/SE) in each route | calibrated |
| reweighted TMLE (pass 1 alone: weights $1/\pi_n$, no tilt, no augmentation; today's library) under declared $\pi$ | passing control, gated calibration; efficiency comparison | calibrated (Rose and van der Laan 2011, p. 5); MC SD above the primary's by the predicted efficiency ratio |
| reweighted TMLE under the parametric fit | control | SE ratio above 1 (conservative), predicted magnitude computed in the design test from the exact law (the omitted tangent-space projection); gated as a control only if the predicted ratio lies above the band's upper edge 1.07, otherwise reporting-only |
| reweighted TMLE under the booster | control | bias that does not shrink like $n^{-1/2}$ (Hejazi et al., Section 4); the $|\text{bias}|/\text{SE}$ is a pilot measurement, not an exact-law prediction, with the pilot's seeds outside the gated record's stream; the booster is fixed (max_depth 2, learning rate 0.05, 200 iterations, l2 1.0), the same one the augmented booster route uses, since tuning it on the pilot would move a gated cell (design review 1, decision 3); the control is gated only if the pilot gives $|b|/\mathrm{SD} \ge 0.5$ at $n = 4{,}000$ and power at least 0.90 at the declared R, else reporting-only |
| complete-case unweighted TMLE | control | bias from outcome-dependent sampling, predicted exactly from the law; power computed |

The "augmented, sampling tilt removed" mutation of rev 2 is dropped from the study: it is the
reweighted estimator's point estimate, and T-A2 already carries the mutation at the unit level.

Gating $n = 4{,}000$ (cohort); $n = 1{,}000$ reporting-only. Gating cells: the primary in three
routes times two families (6), plus the declared-$\pi$ reweighted control (2). Replications: a
400-draw pilot cannot size 8 cells by either predictive rule, so each arm is sized at target with
the family product of pass probabilities at least 0.95 ("Calibration budgets across arms"):
R = 3,600, ceiling 6,000. The pilot runs 2,000 draws unconditionally on its own stream (the X99
form), with no second extension; a departure is confirmed per cell with a Bonferroni bound over the
SE-ratio and coverage legs, and a primary bias leg above 0.128 is diagnosed only if the 2,000 draws
confirm it (design review 1, S-2). Support rows: one per family and sampling route (six), each
pinning the sampling learner class and the `Pipeline` phase-one class (decision 4). The harness
records the tilt's bound share, the sampled rows at the bound, its steps and its final score, and
the pilot counts fit failures per arm against the 1% bound (S-4). Budget about 46 CPU-h at
R = 3,600, dominated by the shift family's 320-bin known density. Placement by "Where a study runs" at brief time (cloud expected).

Declared red-cell reading: a primary cell outside the band is diagnosed for a code defect first
(T-A2 on the failing draws); no band, law or R changes.

### S2 `case-control-known-prevalence` (Python, gating)

Law: population $W_1 \sim N(0,1)$, $W_2 \sim \mathrm{Bern}(0.4)$, $M$ a three-level band of $W_1$,
$A \mid W$ logistic, $Y \mid A, W$ logistic with coefficients $(1.2, 1.2, 0.6)$ on $(A, W_1, W_2)$ and
intercept $\gamma = -3.7774692177$ for $q_0 = 0.10$ (strengthened at design review 1, decision 1,
because the design-II-with-design-I-weights bias is second order in the risk and was 0.2 to 0.5 SD
on a weaker law) and $q_0(1 \mid m)$ computed
exactly by quadrature. Samples by rejection from the population. Design I: $n_1 = 2{,}000$ cases
with $J \in \{1, 3\}$ controls per case. Design II: $J = 2$ controls matched on $M$. Targets: the arm
means (the witnesses of the variance control), the ATE and the risk ratio.

| arm | role | predicted reading |
| --- | --- | --- |
| case-control TMLE, stratified variance (I) or set variance (II) | primary, gated calibration on `ey1`, `ey0`, `ate`, `rr` | calibrated |
| same weights, i.i.d.-row variance, design I | control on `ey1` and `ey0` | SE ratio above the band by the predicted excess $q_0^2 m_1^2/n_1 + (1-q_0)^2 m_0^2/n_0$, computed by quadrature in the design test (1.56 to 1.73 for `ey1`, 1.14 for `ey0`); the ATE (1.06, at the band edge) and log RR (1.00) are reported, not used as witnesses |
| design II at its own weights, read as independent rows | reported only | exact ratios 1.126 (`ey1`), 1.060, 1.037, 1.005; `ey1` is not gated because its power at R = 3,600 has 0.002 of slack above 0.90 and falls to 0.74 if the primary sits at 0.99, while the gated design II positive already catches dropped within-set covariances (design review 2) |
| unweighted | control | bias, since the case share is not $q_0$; predicted exactly |
| design II with design I weights $1 - q_0$ | control, gated on all four targets | bias predicted exactly; 1.47 to 1.56 of the arm's SD on this law, and the pilot must measure at least 0.45 |

Gating cells: design I at both $J$ and design II, $n_1 = 2{,}000$; $n_1 = 500$ reporting-only.
Replications sized as in S1 (R = 3,600, ceiling 6,000, 2,000-draw pilot). Budget about 2 CPU-h (GLM
learners).

### S3 `txshift` comparator (R, local queue, non-blocking)

Its own pairing study (the `adaptive-iptw-pairing` precedent; design review 1, decision 5): `txshift`
0.3.8 (CRAN pin) on S1's shift family, 200 shared draws at $n = 1{,}000$, GLM nuisances on both
sides and its own cleverly fits (neither S1 record serves, since both use the known dose density).
The gated S1 record keeps `pending_reference="txshift"` with the declared placeholder Reference;
the $n = 1{,}000$ reporting record names no comparator. $g_C$ by GLM, `max_iter = 10`. It compares the package's one-pass estimator with
`txshift`'s iterated loop, so its per-draw tolerance is set from that second-order gap and
`txshift`'s stopping rule $\hat\sigma/(\sqrt n \max(10, \log n))$ (cleverly's own rule is "solved and
settled", Section 2.1 step 3), measured on 20 pilot draws.
Until it lands the docs say "Python property evidence, comparator runs pending".

## 6. Plots and assessment

Both designs return an ordinary `TMLEResult` whose `data` is the cohort (Part A) or case-control
(Part B) `CausalData` with the design weights, so curves and data share $n$. Each answer is tested
in the plot matrix (`tests/unit/test_plotting_result_matrix.py`, `PLOTS` at line 79) or the sweep
(`tests/unit/_capability_sweep_support.py`, rows at 3158-3175), and T-A7 checks that no plot reads
the fill values.

**Plots** (`PLOTS`):

| plot | two-phase | case-control |
| --- | --- | --- |
| forest | draws: reads estimates and intervals | draws |
| curve | draws: reads the reported curves | draws |
| influence | draws: the $n$-row augmented curve; $C = 0$ rows show their $G$ term | draws |
| overlap | draws on positive-weight rows (phase 2), weighted | draws, weighted |
| weights | refuses, as for every point fit: `weights()` is longitudinal-only (implementation review 1, nit 3) | refuses, same |
| balance | draws, weighted, on phase-2 rows | draws, weighted |
| learners | draws: pass 2's learners | draws |
| calibration | draws on phase-2 rows | draws |
| repeats | refuses: `repeats` above 1 is refused (Section 1), so no draws exist | refuses, same |
| bootstrap | refuses: `n_bootstrap` is refused (Section 1) | refuses, same |

**Sweep rows and operations:**

| row or operation | two-phase | case-control |
| --- | --- | --- |
| nuisance_models | supported: lists pass 2's nuisances plus the sampling model and $G_n$ | supported |
| score_equations | supported: pass 2's equations plus the sampling-tilt equations of step 3 | supported |
| support | supported: the `two_phase` key | supported: the `case_control` key |
| refute: placebo treatment | supported (adapter, Section 3) when $A \notin V$: permutes the treatment among phase-2 rows and reruns the whole two-phase fit. Refused, `implementation_gap` X7, when $A \in V$: the permuted treatment would no longer explain the sampling, so the declared or refitted $\pi$ would no longer match the sampling unless the original treatment were kept as a sampling variable, as for generated outcomes (T-A12 checks the refusal) | supported: permutes within each outcome stratum (or set) and reruns |
| refute: random common cause | supported: the added column is phase 1 (in $V$ and the adjustment set); whole fit rerun | supported |
| refute: subset | supported: drops cohort units at random (not only phase-2 rows, which would bias $\pi$); whole fit rerun | supported: drops cases and controls (design II: whole sets) at the same rate |
| refute: dummy_outcome, simulated_outcome, plasmode, negative_control_outcome | refused, `implementation_gap` X7: when $Y \in V$ a generated outcome must be drawn on all $n$ rows while the sampling still read the original $Y$, which needs the original $Y$ kept as a sampling variable; no adapter does that | refused, `implementation_gap` X7: a generated outcome changes the case and control strata the design fixed |
| refute: bootstrap_stability, bootstrap_measurement_error | refused, `implementation_gap` X7 (the bootstrap refusal) | refused, same |
| truncation_curve | supported: the two-phase `retarget` dispatch retargets pass 2 at each bound and re-augments with the held $G_n$ and $\pi^*$ (T-A11) | supported: the same dispatch retargets with the design weights and rebuilds the case-control curves, prevalence term included (T-B3) |
| evalue | supported: reads the estimate and interval | supported |
| contour, elements, omitted_confounding, robustness_value, benchmark | refused, `implementation_gap` X7: the omitted-variable bounds read nuisance $R^2$ and the i.i.d.-row variance of an ordinary fit, not the augmented curve | refused, `implementation_gap` X7, same reason |
| refute: future_treatment | unchanged: already refused for point fits (`refute.py:1375-1379`) | unchanged, same |
| missingness, tipping_gamma | unchanged: refused already, since both read `delta=`, which these designs refuse | unchanged, same |
| marginal_bounds | refused, `implementation_gap` X7: reads the ordinary curve | refused, same |
| `validate()` items that read the fit | supported (score check, positivity, influence outliers) | supported |
| `validate()` fold items | supported: rerun through the dispatch on the frozen cohort folds (T-A11) | supported |
| `assess()` | runs the supported items above and lists the refused ones | same |

Sweep kinds `tmle_two_phase` and `tmle_case_control` must-run the supported rows above. Result
classes: none new. Support-key values: `weighting="two_phase"` and `"case_control"`. Fitted method
names: `tmle` unchanged; `extra` keys `two_phase` and `case_control`.

## 7. Docs

- `src/cleverly/data/weighting.py`: "Estimated weights" states the two-phase EIF and points to the
  design; "Which weighting problem is which" updates case-control.
- `src/cleverly/data/known_mechanism.py:28, 266`: the case-cohort reading points to the two-phase
  design for a cohort with a measured subsample.
- `docs/user-guide/data-design.md`: "Two-phase and case-control samples", with one runnable example
  each.
- `docs/technical-reference/point-treatment-tmle.md`: "Weights, strata, and clusters" (line 512)
  gains the algorithm of Section 2 and the refusals; lines 1435-1468 (case-cohort reading) and
  1678-1683 ("that is two-phase estimation (X7)") point to it.
- `docs/technical-reference/scope-and-refusals.md`: the Section 1 rows.
- `docs/technical-reference/method-evidence/two-phase-tmle.md` and
  `case-control-known-prevalence.md`: the study pages; rows in
  `docs/technical-reference/method-evidence/validation-grid.md`,
  `docs/technical-reference/evidence.md` and `docs/technical-reference/index.md`.
- `docs/references.md`: Hejazi et al. and van der Laan (2008) are already there (lines 2875-2880);
  add the two Rose and van der Laan papers at their published locators.
- `docs/roadmap.md`: X7 (line 816) keeps only its named remaining parts (clusters, the other
  estimators, the bootstrap, the generated-outcome and omitted-variable operations); its status row
  (line 158) and the step list (line 76) update; line 1052 ("which X7 holds") points to the shipped
  design for selection weights.
- `docs/examples/sampling-weights.ipynb` keeps its fixed-weight story and gains a "Go deeper"
  pointer.
- Before the docs review, `python -m tests.docs_impact --worktree --body-file <draft>` on the
  branch.

## 8. Order of work

1. Implementation (review 5: implement after the minors).
2. PR code: Part A and Part B with unit tests, sweep and plot matrix; implementation review.
3. S1 and S2 declarations, design review, pilots, sizing, runs, registration on the same branch.
4. Docs review, PR, merge.
5. S3 on the local queue; a later PR registers it.

No dependency on other open rows. X2 (replicate weights) touches `data/weighting.py` docs; each row
edits its own section.

## 9. Open questions

- **Q1. One pass or the `txshift` loop?** One pass (Section 2.1); the reviewer agreed. S3 states the
  variant and sets its tolerance accordingly.
- **Q2. User `weights=` beside a two-phase design.** Supported, experimental, with the T-A4 witness;
  refused for case-control (Section 1).
- **Q3. Bootstrap.** Refused for both designs in this row, including `n_bootstrap`; it stays an X7
  remaining part, since no cell would measure a cohort-level, within-stratum or set bootstrap.
- **Q4. Sampling without replacement.** Documented as not covered by the read sources; the variance
  models phase 2 as independent sampling given $V$. No claim about its direction.
- **Q5. `phase_one_learner` default.** The library's default continuous regressor; $G_n$'s $R^2$ per
  basis curve is recorded in `extra["two_phase"]`.
