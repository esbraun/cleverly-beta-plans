# X2 sources: replicate-weight variance

Rev 1, 2026-11-29

Sources read first-hand in the cloud for X2 (replicate-weight designs). The sources the cloud
cannot reach (Rust and Rao 1996, Krewski and Rao 1981, Binder 1983, Judkins 1990, Shao 1996) were
sent to the local research thread on 2026-11-29; its findings land in `rows/X2/sources-local.md`.
Until then, nothing in the plan cites those papers except through the secondary statements below,
which are marked as such.

## 1. Kolenikov (2010)

Kolenikov, S. (2010). Resampling variance estimation for complex survey data. *The Stata Journal*
10(2): 165-199. doi:10.1177/1536867X1001000201. Read from the Stata Journal PDF (st0187).

- **Section 2, equations (1) to (4).** The with-replacement (S2SWR) stratified variance of a
  total, $v_{str} = \sum_h \frac{n_h}{n_h-1}\sum_i (t_{hi} - \bar t_h)^2$ over PSU totals, with no
  finite-population correction. The Hájek mean's linearization (2) uses the PSU totals of
  $w_{hij}(x_{hij} - \bar x_r)$. For an estimating-equation estimator, eq. (3)-(4), the
  linearization variance is the sandwich
  $[\nabla_\theta t(\psi)]^{-1} v\{t(\psi)\} [\nabla_\theta t(\psi)]^{-\top}$ (Binder 1983, cited);
  the inverse Hessian alone is not consistent under the design.
- **Section 2, last paragraph.** Linearization does not apply to non-smooth statistics (quantiles,
  extreme order statistics).
- **Section 3, equations (5) to (7).** The generic replication variance
  $v_m(\hat\theta) = \frac{A}{R}\sum_{r=1}^R (\hat\theta^{(r)}_m - \tilde\theta)^2$, with
  $\tilde\theta$ either the replicate mean (the "variance" version) or the full-sample estimate
  (the "MSE" version). "The parameter estimate of interest, $\hat\theta^{(r)}_m$, is computed using
  the same estimation procedure as that for the original data", in practice by re-running the
  command with each replicate weight column in place of the full-sample weight. "In most cases,
  $v_m/v_L \to 1$ in probability", so all replication estimators are close to one another and to
  linearization in large samples (citing Shao 1996).
- **Section 3.1, equations (8) and (9).** BRR for $n_h = 2$: replicate weight $2w$ for the retained
  PSU and 0 for the other, $v_{BRR} = \frac1R\sum_r(\hat\theta^{(r)} - \hat\theta)^2$ ($A = 1$).
  Hadamard balance: $L \le R \le L+3$, $R$ a multiple of 4. Fay's modification (Judkins 1990,
  cited): weights $(2-k)w$ and $kw$, $0 \le k < 1$, with $A = 1/(1-k)^2$; the data user must be
  told $k$. The complementary half-sample variants $v_{BRR-D}$ and $v_{BRR-S}$ are also given.
- **Section 3.2, equation (10).** Delete-one-PSU jackknife: weight 0 for the deleted PSU,
  $\frac{n_g}{n_g-1}w$ for the rest of its stratum, $w$ elsewhere. $v_{J1}$ centres on the stratum
  replicate means, $v_{J2}$ on the full-sample estimate, each with the within-stratum factor
  $(n_h-1)/n_h$. "Like linearization, the jackknife is inconsistent for nonsmooth statistics."
  Delete-a-group (random groups) has known inconsistency (Shao 1996, cited).
- **Section 3.3, equations (12) and (13).** The naive with-replacement bootstrap within strata is
  biased for small $n_h$ (variance factor $(n_h-1)/n_h$). The Rao-Wu rescaling bootstrap, with
  replicate weights (13), fixes it; Rao, Wu and Yue (1992, cited) extended it to estimating
  equations. $m_h = n_h - 1$ needs no internal rescaling and keeps weights non-negative. $R$ should
  be at least the design degrees of freedom $n - L$, which is the largest possible rank of the
  covariance estimate. The mean bootstrap averages $K$ replicates and needs $A = K$.
- **Section 3.4.** For linear statistics (totals) linearization, all jackknife and BRR versions
  and the rescaling bootstrap coincide. Krewski and Rao (1981, cited) proved consistency of BRR,
  jackknife and linearization for smooth functions of totals with a bounded number of PSUs per
  stratum and the number of strata $L \to \infty$, and found BRR best for two-sided coverage and
  linearization most stable. The jackknife sits closest to linearization (Rao and Wu 1985, cited).
- **Section 6.** Replicates can lose a domain or produce perfect prediction in a logistic fit, which
  makes that replicate's re-estimate invalid; methods with no zero weights (Fay, the mean
  bootstrap) avoid it. U.S. agencies favour BRR (NHANES, NELS publish BRR weights); Statistics
  Canada favours the Rao-Wu bootstrap with $m_h = n_h - 1$.

## 2. R `survey` 4.5 (`R/surveyrep.R`)

Lumley, T. `survey`, version 4.5, read from the CRAN mirror `github.com/cran/survey`, file
`R/surveyrep.R`, on 2026-11-29. The comparator pins the CRAN version and the mirror commit at its
first run.

- `svrepdesign.default` (l. 437-600): `type` is one of BRR, Fay, JK1, JKn, bootstrap, ACS,
  successive-difference, JK2, other. Scales: BRR `1/R`; Fay `1/(R(1-rho)^2)` (rho required);
  bootstrap `bootstrap.average/(R-1)` (default average 1); JK1 `(R-1)/R` unless given (it guesses
  from the weights and warns); JKn per-replicate `rscales` `(n_h-1)/n_h` (guessed as
  `1/max(weight ratio)` only for non-combined weights, else required); ACS and successive-difference
  `4/R`; JK2 `1`; other: user `scale` and `rscales`, default 1 with a warning. `fpc` multiplies
  `rscales` and is refused for BRR, Fay, JK2, ACS and SDR. `combined.weights=TRUE` (the default)
  means the replicate columns already include the sampling weight; otherwise they are multipliers
  of it (`weights.svyrep.design`, l. 720-726).
- `svrVar` (l. 733-763): $v = \text{scale}\sum_r \text{rscale}_r(\theta_r - \bar\theta)(\theta_r -
  \bar\theta)^\top$, with $\bar\theta$ the full-sample estimate under `mse=TRUE` and the mean of the
  replicates with positive `rscale` otherwise. The default `mse` is the option
  `survey.replicates.mse`, `FALSE` unless set. Replicates that return `NA` are dropped with a
  warning, together with their `rscales`.
- `svymean.svyrep.design` (l. 854-) computes each replicate's Hájek mean with that replicate's
  analysis weights and passes the replicate means to `svrVar`; `withReplicates` (l. 1616-) does
  the same for an arbitrary statistic, which is the full re-estimation route.
- `degf.svyrep.design` (l. 2049-2056): the design degrees of freedom are the rank of the matrix
  of analysis replicate weights minus one, unless the user set `degf`.

## 3. Karim (2026)

Karim, M. E. (2026). Cross-fitted survey-weighted TMLE with design-based variance for causal
machine learning. arXiv:2606.30918v2 (4 July 2026), read from the arXiv PDF. The web appendices
(A to G, Tables S1 to S39) are not in the PDF and were not read.

- **Section 2.** Estimand: the super-population ATE under the combined model-design framework of
  Rubin-Bleuer and Schiopu Kratina (2005); the PSU is the independent replication unit; the
  finite-population ATE is a secondary target with the same leading variance.
- **Section 3.1, eq. (1)-(2).** Survey-weighted TMLE: weighted nuisance fits, a weighted arm-wise
  logistic fluctuation, the Hájek contrast of targeted predictions, and the unweighted per-unit
  influence function $D_i$.
- **Section 3.2, eq. (3).** Variance by Taylor linearization of the survey-weighted mean of the
  $D_i$, the ultimate-cluster formula over PSU totals of $w_i(D_i - \bar D)$ within strata
  (Woodruff 1971, Fuller 1975, Binder 1983, cited).
- **Section 4.** Decomposition $\hat\psi_w - \Psi = (P_n^w - P_0)D(\cdot;\eta_0,\Psi) + T_1 + T_2$:
  a survey-weighted mean of the fixed true-nuisance influence function plus an empirical-process
  term and a second-order remainder. Conditions (C1) product rate, (C2) PSU-level cross-fitting,
  (C3) design non-degeneracy, (C4) finite-population no-memorization. Theorem 1: asymptotic
  normality with the eq. (3) standard error for the super-population ATE. Theorem 2: eq. (3) on the
  cross-fitted influence function is consistent for the design variance of the leading term.
  Asymptotics are in the number of PSUs. The single fit is covered only for fixed-dimensional
  parametric nuisances. The theorems assume known inverse-probability weights under a
  with-replacement first stage; calibrated weights are treated as inverse-probability weights
  (Section 4, last paragraph), and the variance does not credit calibration.
- **Table in Section 7 (supplement pointer).** On NHANES data the linearization, jackknife, BRR and
  Fay variances agree with a 500-replicate survey bootstrap (Web Tables S38-S39, not read).

## 4. What the cloud reading settles, and what waits for the local reading

Settled: the replicate variance formula and the per-method constants as `survey` and Stata
implement them; that full re-estimation per replicate is the standard procedure; that all
replication and linearization variances agree to first order for smooth statistics; and that
a design-consistent linearization variance for a survey-weighted TMLE is the variance of the
survey-weighted mean of its influence function (Karim, Section 4).

Waiting: the conditions of consistency stated first-hand (Krewski and Rao 1981; Shao 1996; Rust
and Rao 1996), whether replicating the linearized statistic is consistent wherever full
re-estimation is, the degrees-of-freedom convention, Fay's construction (Judkins 1990), and the
estimating-equation result (Binder 1983).
