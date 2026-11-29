# X2 plan: replicate-weight designs

Rev 1, 2026-11-29

Code read at cleverly-tmle `main` = `305c37ce3` (branch `claude/project-thread-xe2yph`). Every
`file:line` below is at that commit. Sources: `rows/X2/sources.md` (cloud reading: Kolenikov 2010,
R `survey` 4.5, Karim 2026) and `rows/X2/sources-local.md` (local reading, plans commit
`1805e361`: Krewski and Rao 1981, Judkins 1990, Fay 1989, Rao 1994, Ash 2014). Rust and Rao 1996,
Binder 1983 and Shao 1996 were **not** read (closed), and Rao, Wu and Yue 1992 was refused. This
plan cites none of them first-hand, and no claim below rests on them.

## Summary

The row ships one replicate-weight variance, the **linearized replicate variance**: every
estimate's influence curve is replicated under each replicate weight column and the replicate
deviations go through the declared design's constants, as R `survey`'s `svrVar` does
(`surveyrep.R` l. 733-763). It is computed from the curves the estimators already build, so it
reaches every target, contrast, covariance, band and sensitivity limit through one operator, with
no refit. For BRR, Fay, JK1 and JKn on uncalibrated weights it is algebraically the stratified
with-replacement linearization variance of the influence curve, which is Karim's eq. (3), so
Karim's Theorems 1 and 2 cover it for the cross-fitted and parametric point TMLE of the ATE. Full
re-estimation per replicate (`survey::withReplicates`) is **refused**. No source read gives its
consistency for an estimator that is not a smooth function of totals: Krewski and Rao cover only
smooth functions of totals, and the estimating-equation results (Binder; Rao, Wu and Yue) were
not read.

Two cleverly-tmle PRs, each gated by its own Python study: PR 1 covers the data layer, the
operator, the point engines and study S1 (`replicate-weight-tmle`); PR 2 covers the longitudinal,
survival and continuous engines and study S2 (`replicate-weight-ltmle`), and removes X2 from the
roadmap. An R `survey` comparator of the variance arithmetic follows in a later, non-blocking PR.

## Decisions not reopened

TMLE estimators first, and non-TMLE estimators only as auxiliaries. No backward compatibility.
Every estimate carries a support label (`src/cleverly/_support_rows.py`). Unsupported but
well-posed compositions are refused explicitly. Python studies gate the merge, and R comparator
runs follow and never block. The best option on merits is chosen, never a cheaper or weaker one.
Issues are fixed in this row, not deferred to new roadmap items.

## 0. Sources read

| source | locator | what it gives this plan |
| --- | --- | --- |
| Kolenikov (2010), *Stata J.* 10(2):165-199, doi:10.1177/1536867X1001000201 | Sec. 2, eqs. (1)-(2) (`kol.txt` l. 273-410) | the with-replacement stratified variance of a total over PSU totals, with no FPC; the Hájek mean's linearization by PSU totals of $w(x-\bar x)$ |
| same | Sec. 3, eqs. (5)-(7) (l. 412-450) | $v_m = \frac{A}{R}\sum_r(\hat\theta^{(r)}-\tilde\theta)^2$, with $\tilde\theta$ the replicate mean or the full-sample estimate; "In most cases, $v_m/v_L\to1$" |
| same | Sec. 3.1, eqs. (8)-(9) | BRR ($A=1$, weights $2w$ and 0); Fay ($A=1/(1-k)^2$) |
| same | Sec. 3.2, eq. (10) | delete-one-PSU jackknife, $v_{J1}$ and $v_{J2}$, factor $(n_h-1)/n_h$ |
| same | Sec. 3.3, eqs. (12)-(13) (l. 693-874) | Rao-Wu rescaling bootstrap weights; $m_h=n_h-1$ needs no rescaling; $R\ge n-L$ for full rank (l. 847); the mean bootstrap needs $A=K$ |
| same | Sec. 3.4 (l. 875-900) | "In the special case of linear statistics … the variance estimators coincide: $v_L=v_J=v_{BRR}=v_{BOOT}$" (all jackknife and BRR versions, and the rescaling bootstrap) |
| same | Sec. 5.1 (l. 1326-1330) | post-stratification re-run inside each replicate |
| same | Sec. 6 | replicates can lose a domain or separate a logistic fit; Fay and the mean bootstrap avoid zero weights |
| R `survey` 4.5, `R/surveyrep.R` (CRAN mirror) | `svrepdesign.default` l. 437-600 | types, `scale` and `rscales` per type, `combined.weights`, `mse`, `fpc` |
| same | `svrVar` l. 733-763 | $v=\text{scale}\sum_r\text{rscale}_r(\theta_r-c)(\theta_r-c)^\top$; non-MSE $c$ is the mean of the replicates with positive rscale |
| same | `degf.svyrep.design` l. 2049-2056 | the design df is the rank of the analysis replicate-weight matrix minus 1 (QR, `tol=1e-5`) |
| Karim (2026), arXiv:2606.30918v2 | Sec. 3.1, eqs. (1)-(2) | survey-weighted TMLE: weighted fits, Hájek contrast, per-unit influence function $D_i$ |
| same | Sec. 3.2, eq. (3) (`karim.txt` l. 205-225) | variance = the ultimate-cluster formula on PSU totals $\hat u_{hj}=\sum w_i(D_i-\bar D)$, factor $m_h/(m_h-1)$, divided by $\hat N^2$ |
| same | Sec. 3.3 | cross-fitting by whole PSUs, balanced within strata; one pooled weighted fluctuation |
| same | Sec. 4, (C1)-(C4), Theorems 1-2 (l. 255-350) | $\hat\psi_w-\Psi=(P^w_n-P_0)D(\cdot;\eta_0)+T_1+T_2$; asymptotics in the number of PSUs; eq. (3) on the cross-fitted curve is design-consistent; the single fit is covered only for fixed-dimensional parametric nuisances; "In finite samples we refer the Wald statistic to a t distribution with the survey degrees of freedom (the number of PSUs minus the number of strata)" |
| Krewski and Rao (1981), *Ann. Stat.* 9(5):1010-1019 | (2.2)-(2.4), (2.12)-(2.14), p. 1013, Theorems 3.3-3.5, conditions C1-C6 (`sources-local.md` (a), (b)) | jackknife and BRR forms; in the linear case they reduce to the usual estimator (p. 1013); consistency of linearization, all six jackknife and the three BRR variances, with the t statistic asymptotically N(0, 1), for a smooth $g(\bar Y)$, $L\to\infty$ strata, with-replacement PSUs and bounded $n_h$; each replicate fully recomputes $g$ |
| Judkins (1990), *J. Off. Stat.* 6(3):223-239 | p. 225; Sec. 2; pp. 224, 226, 229-230, 236 | Fay factors $1\pm d_{th}(1-k)$, so $2-k$ and $k$, and variance $\frac{1}{(1-k)^2}\frac1T\sum(\hat\theta_t-\hat\theta)^2$; the linear case equals the usual estimator; all weighting stages should be redone in each replicate (p. 224); BRR can fail on noisy denominators |
| Fay (1989), ASA Proc. SRM 212-217 | (3.1); p. 214 | the Fay form; the "algebraic degrees of freedom" of a variance estimator is the number of non-zero eigenvalues of its quadratic form |
| Rao (1994), ASA Proc. | Results 1-2; Sec. 3, (3.2)-(3.4); p. 36 | Fay equals the usual estimator in the linear case for every $\varepsilon$, and tends to linearization as $\varepsilon\to0$; recompute calibration and post-stratification in every replicate; treating a without-replacement first stage as with-replacement over-estimates the variance |
| Ash (2014), *Survey Methodology* 40(1) | Sec. 2.1, Theorem 1 | successive-difference factors and the $(1-f)\frac4k\sum(\hat Y_r-\hat Y)^2$ form for systematic samples; no consistency result |
| package | `src/cleverly/data/weighting.py:1-277` (module docstring) | the estimand $\Psi(P_w)$, the curve $\tilde w_iD^*_i$, Hájek normalization, and today's refusal of replicate weights (l. 202-203, 251-252, 265-267) |
| package | `src/cleverly/inference/cluster_jackknife.py:1-43` | the X54 (c) precedent: a variance computed after the fit, stamped onto estimates, and carried to derived estimates |

Not read, and not cited: Rust and Rao (1996), Binder (1983), Shao (1996), Rao, Wu and Yue
(1992), and Karim's web appendices A-G. Sections 2.2, 2.3 and 9 say which claims would need them.

## 1. Scope

### 1.1 What ships

**A declaration.** `cleverly.ReplicateDesign` (new, `src/cleverly/data/replicates.py`), passed
as `replicates=` on `PointTreatment`, `LongitudinalTreatment`, `TimeToEvent`, `LongPanel` and
`TrialWithExternalData`, and on `CausalData.from_frame` / `from_arrays` and the longitudinal
containers. Fields:

| field | meaning | rule |
| --- | --- | --- |
| `columns` | the replicate weight columns, in order | at least 2; finite and non-negative; no column all zero |
| `type` | `"BRR"`, `"Fay"`, `"JK1"`, `"JKn"`, `"bootstrap"`, `"other"` | `"successive-difference"`, `"ACS"`, `"JK2"` and an `fpc` are refused (1.2) |
| `rho` | Fay's $k$ | required for `"Fay"`, $0\le\rho<1$; refused for every other type |
| `rscales` | per-replicate factors | `"JKn"`: given, or derived from `strata=` as $(n_h-1)/n_h$ for the stratum of the PSU group the replicate deletes; never guessed. `"other"`: given. Refused for BRR, Fay, JK1 and bootstrap |
| `scale` | the overall factor | `"other"` only, and required there |
| `combined` | `True` (default): the columns are analysis weights; `False`: they are multipliers of `weights=` | as `combined.weights` in `survey` |
| `mse` | `True` (default): centre at the full-sample value; `False`: at the mean of the replicates with positive rscale | 3.3 gives the reason for the default |
| `bootstrap_average` | $K$ of the mean bootstrap | bootstrap only, default 1 |
| `degf` | a declared design df | overrides the computed df (3.3) |
| `strata` | the design-strata column | optional; balances the cross-fitting folds within strata (2.4) and derives the JKn rscales |

The constants follow `svrepdesign.default` (l. 437-600):

| type | scale | rscales | source of the constant |
| --- | --- | --- | --- |
| BRR | $1/R$ | 1 | Krewski-Rao (2.12); Kolenikov (9) |
| Fay | $1/(R(1-\rho)^2)$ | 1 | Judkins p. 225; Fay (3.1); Kolenikov 3.1 |
| JK1 | $(R-1)/R$ | 1 | Krewski-Rao (2.2) |
| JKn | 1 | $(n_h-1)/n_h$ per replicate | Krewski-Rao (2.3)-(2.4) |
| bootstrap (Rao-Wu, $m_h=n_h-1$) | $K/(R-1)$ | 1 | Kolenikov (13) and Sec. 3.3; `survey` l. 437-600 |
| other | declared | declared | the user's design |

`weights=` is required when `combined=True`, because the multiplier is $m_{ri}=w_{ri}/w_i$.

**A variance.** The **linearized replicate variance** (route L) replaces the influence-curve
variance of every estimate that a fit on such data reports (2.3). The interval keeps its point
estimate, takes the identity (or log, or transform) scale, and uses a Student t reference with
the design's degrees of freedom at every df (3.3). The default `Inference` and engine settings
need no change: the declaration is a property of the data.

**Fold units.** Cross-fitting uses the PSU groups: `id=` when declared; otherwise the groups of
rows that share a zero pattern across the replicate columns, for types whose replicates delete
whole PSUs (BRR, JK1, JKn, bootstrap, and `"other"` with zeros). When `strata=` is declared,
folds are balanced within design strata by cyclic allocation (Karim (C2)). These groups become
`CausalData.cluster`, so every clustered refusal and fold rule of the package applies unchanged
(3.2).

**Where it reaches.** Every TMLE-family estimate built under the `"centered"` covariance rule, on
every engine the row wires (table 1.3): estimates, `contrast()`, the ratio and transform routes,
`covariance()`, simultaneous bands, repeated splits (the median rule reads each split's replicate
variance), baseline strata (domain estimates), missing outcomes and treatments, the composite
indicator, regimes, policies, shifts, MSMs, the incremental intervention, the controlled direct
effect, learned rules where clustered fits admit them, and the sensitivity and assessment
operations of section 6.

### 1.2 Refused, with text

Every refusal is a `Refusal` (`src/cleverly/_refusal.py:62-118`) raised as `CapabilityError`
before any learner runs, unless the table says otherwise. An `inference_gap` refusal names an
alternative and, where no roadmap item owns the gap, no roadmap id (as the omitted-variable
refusals do, `docs/technical-reference/scope-and-refusals.md:178-181`).

| request | code | text (condition, then alternative) |
| --- | --- | --- |
| `Inference(replicate_variance="refit")` and the engine keyword of the same name | `inference_gap` | "replicate_variance='refit' would refit every nuisance and redo the targeting under each replicate weight column, as Kolenikov (2010, Section 3) and survey::withReplicates do. Krewski and Rao (1981, Theorems 3.4 and 3.5) prove the jackknife and BRR variances of a fully recomputed estimate consistent for a smooth function of estimated totals. A TMLE with fitted nuisances is not one, and this package has read no result that extends theirs to estimating equations or to data-adaptive learners." Alternative: "Use the default replicate_variance='linearized', which replicates each estimate's influence curve under every replicate weight column." |
| `type="successive-difference"` or `"ACS"` | `inference_gap` | "Successive-difference replication is built for systematic samples. Ash (2014, Theorem 1) gives the form of its variance and no consistency result, and this package has read none for a smooth function of totals, so no interval is claimed for it." Alternative: "If the agency publishes the constants of a design that one of BRR, Fay, JK1, JKn or bootstrap covers, declare that type, or declare type='other' with scale= and rscales= and read the experimental label." |
| `type="JK2"` | `invalid_declaration` | "type='JK2' is the paired-PSU jackknife of some agency files, and its constants differ by agency. Declare type='JKn' with rscales= from the agency's documentation, or type='other' with scale= and rscales=." |
| `fpc=` (any value) | `different_estimand` | "A finite-population correction targets the finite-population parameter. This package estimates the super-population parameter Psi(P_w) of the tilted law (cleverly.data.weighting), whose with-replacement variance carries no correction (Krewski and Rao 1981 assume with-replacement PSUs; Rao 1994 p. 36 notes that the uncorrected form over-estimates the finite-population variance)." Alternative: "Drop fpc=." |
| `combined=True` without `weights=` | `invalid_declaration` | "replicates= with combined=True reads each replicate column as analysis weights, and the multiplier of row i is w_ri / w_i, so the full-sample weights= column is needed." |
| a replicate weight that is positive where the full-sample weight is zero | `invalid_declaration` | "Replicate column {col} gives weight {value} to {count} rows whose full-sample weight is zero. Those rows carry no mass in the estimate, and their influence-curve value is not defined, so the replicate would estimate the tilt of a different population." |
| `type="Fay"` with no row of `id=` (Fay, and `"other"` without zeros, delete no PSU) and a cross-fitted fit | `invalid_declaration` | "These replicates delete no PSU, so the package cannot recover the units they were built on, and cross-fitting must keep each PSU in one fold (Karim 2026, condition C2). Pass id= with the unit the replicate weights were assigned to: the PSU, the variance pseudo-PSU, or the household of a person-level file." In-sample fits need no fold unit and run |
| `id=` that splits a unit the replicates delete together | `invalid_declaration` | "id= puts rows that the replicate weights set to zero in exactly the same replicates into {k} different groups (for example {a} and {b}), so a fold could split the unit the replicates were built on. Pass the PSU or a coarser unit as id=." |
| `n_bootstrap>0` beside `replicates=` | `invalid_declaration` | "n_bootstrap resamples rows or clusters independently, which ignores the strata the replicate weights encode, and the fit would report two variances for one interval." Alternative: "Use the replicate variance alone (n_bootstrap=0)." |
| `cluster_variance="jackknife"` beside `replicates=` | `invalid_declaration` | "cluster_variance='jackknife' and replicates= both replace the influence-curve variance, so the fit would report two variances for one interval. A JK1 or JKn replicate design already gives the delete-one-PSU jackknife of the linearized estimate." |
| `variance="policy_weighted"` (LTMLE, SDR) | `inference_gap` | "variance='policy_weighted' raises the curve variance to a policy-weighted second moment that is not a total of the curve, and no replicate form of it is derived here." Alternative: "Use variance='influence_curve'." |
| `ContinuousSurvivalTMLE` / continuous-time longitudinal under `variance="switched"` (their default) | `inference_gap` | "variance='switched' raises the curve variance to the predictable variation of a counting process over independent rows, which has no replicate form." Alternative: "Pass variance='influence_curve'." |
| the stacked cross-fitted natural-course mean (`covariance_rule="second_moment"`) | `inference_gap` | "This estimate reports the uncentred second moment of its curve, which has no replicate form here." Alternative: "Fit it in sample (cross_fit=False)." |
| non-TMLE engines: `GComputationMethod`, `IPWMethod`, `ParametricGFormulaMethod`, `AdaptiveIPTWMethod`, the structural nested mean model | `api_redirection` | "replicates= is read by the TMLE estimators. {engine} is a baseline or an auxiliary of them, and no new work extends it (decision 2026-11-14)." Alternative: "Fit TMLE, LTMLE, SDR or IPSI with the same design." |
| the `bootstrap_stability` and `bootstrap_measurement_error` refutations | `invalid_declaration` | "This refutation refits on rows drawn with replacement, which duplicates rows of a replicate design: a duplicated row carries its replicate weights twice, and the columns stop describing the design." Alternative: none needed for this code |
| `CausalData.subset` with repeated indices | `invalid_declaration` (a `DataError`) | the same sentence, raised by the data layer |

Refusals that **follow from the PSU groups becoming `data.cluster`** (3.2), with no new text: C-TMLE
on every strategy except `"derivative"` (`src/cleverly/estimators/ctmle.py:4238-4260`, F22);
fold-evaluated fits whose PSU masses differ (`scope-and-refusals.md:165`, `api_redirection`);
the learned-rule cluster compositions (`src/cleverly/interventions/learned.py:2935-` table rows 7
and 8); and every other refusal that reads `data.cluster is not None` (71 sites; 3.2 lists the audit).

**Withheld rather than refused (the linear-remainder rule, 2.5).** A guarded `DRTMLE` fit with an
estimated treatment mechanism and `replicates=` takes `"reduced_regression_plugin"`. Its point
estimate stands, and no interval is shown. With a declared mechanism (H2) it keeps its interval.

### 1.3 Engines, by PR

| engine / result | PR | outcome |
| --- | --- | --- |
| `TMLE` / `TMLEMethod` (`TMLEResult`, `TMLEResultSet`), every point target | 1 | ships |
| `EPMethod` | 1 | ships |
| `CollaborativeTMLEMethod(strategy="derivative")` | 1 | ships (takes the TMLE clustered result, `ctmle.py:4238`); other strategies refused (F22) |
| `DRTMLEMethod` | 1 | ships with a declared mechanism; `"reduced_regression_plugin"` with an estimated mechanism and a guard; `guard=()` is the ordinary TMLE and ships |
| `AdaptiveTMLEMethod` (`AdaptiveTMLEResult`) | 1 | ships where its clustered fit ships, else inherits its clustered refusal |
| `DoseResponseResult`, `EffectCurveResult` | 1 | ships where the estimate is `"centered"`; the `low_dose_support_plugin` status stays |
| `LTMLE`, `SDR`, `IPSI` (`LongitudinalResult`), binned `TimeToEvent` including `SurvivalCTMLE` / `SurvivalDRTMLE` | 2 | ships under `variance="influence_curve"`; the boundary-node supplement is added to the replicate variance (as `with_jackknife` does, `cluster_jackknife.py:686-693`) |
| `ContinuousSurvivalTMLE` (`ContinuousSurvivalResult`), continuous-time longitudinal (`ContinuousLongitudinalResult`) | 2 | ships under `variance="influence_curve"`; `"switched"` refused |
| baselines and the structural nested mean model | 1 (point), 2 (longitudinal) | refused, `api_redirection` |

Between PR 1 and PR 2, a longitudinal or continuous engine given `replicates=` raises
`implementation_gap` with roadmap `X2`, so no fit silently reports the cluster variance. PR 2
removes that refusal together with the roadmap row.

### 1.4 Out of scope

- Building replicate weights. The package reads agency or user columns and constructs none. The
  studies build theirs in test code.
- A design-based (Horvitz-Thompson or finite-population) estimand. The target stays
  $\Psi(P_w)$ (2.1).
- Domain estimation beyond what `strata=` and `subset()` already define.
- Variance for frequency weights, which stay refused (`weighting.py:269-278`).

## 2. Theory

### 2.1 Estimand and identification

Unchanged: $\Psi_w(P)=\Psi(P_w)$ with $dP_w=w\,dP/E_P[w]$ (`weighting.py:10-37`). For a
design with known inclusion probabilities $\pi$ and $w=1/\pi$, $P_w$ is the population law, and
$\Psi(P_w)$ is the super-population parameter of Karim's combined model-design framework (Sec. 2).
Identification is the package's, under $P_w$ (`weighting.py:30-37`). Replicate weights add no
identification. They change only what the interval's variance is a variance of.

The **reported interval is for the super-population parameter $\Psi(P_w)$**, with the PSU as
the independent unit and a with-replacement first stage. This is Krewski and Rao's sampling model
(with-replacement PSUs, $L\to\infty$, bounded $n_h$) and Karim's (asymptotics in the number of
PSUs, vanishing first-stage fraction). For a without-replacement first stage with a
non-negligible fraction, the interval is conservative for the finite-population parameter
(Rao 1994, p. 36). Karim (Sec. 2) states the same leading variance for the finite-population ATE
under a vanishing fraction. No FPC is applied, and `fpc=` is refused (1.2).

### 2.2 The influence curve and the linearized replicate

Every reported estimate already stores $\mathrm{IC}_i=\tilde w_iD_i$ with
$\tilde w_i=nw_i/\sum_jw_j$. Here $D_i$ is the influence function of $\Psi$ at the tilted law,
built from the fitted nuisances, so the estimator is TMLE run on $P_{n,w}$ (`weighting.py:39-79`).
Derived estimates (contrasts, ratios on the log scale, transforms, strata, fold rescaling) store
curves that are linear in these. Let $m_{ri}=w_{ri}/w_i$ be the multiplier of row $i$ in
replicate $r$ (0 where $w_i=0$, which 1.2 forces). The **linearized replicate statistic** of an
estimate with curve $\mathrm{IC}$ is

$$t_r=\frac1n\sum_i m_{ri}\,\mathrm{IC}_i,\qquad t_0=\frac1n\sum_i\mathrm{IC}_i ,$$

and its variance is

$$\hat v_{\text{rep}}=\text{scale}\sum_r\text{rscale}_r\,(t_r-c)^2,\qquad c=t_0\ (\texttt{mse=True}),\ \ c=\overline{t_r}\ (\texttt{mse=False}),$$

or, for $k$ estimates, $\hat\Sigma_{\text{rep}}=\text{scale}\sum_r\text{rscale}_r(t_r-c)(t_r-c)^\top$.

Why this is the replicate of the estimator's leading term: $t_r-t_0=\sum_i(w_{ri}-w_i)D_i/\sum_jw_j$
is the change in the weighted total of the **fixed** values $D_i$ when the full-sample weights are
replaced by replicate $r$'s, scaled by the fixed full-sample mass. That is the replicate of the
linearized statistic in Kolenikov's eq. (2) form, PSU totals of $w(D-\bar D)$. It uses no
denominator of its own, so one formula serves the marginal mean, a domain (stratum) mean, the
ATT and a fold-rescaled curve alike, because each curve already carries its own Hájek centring
and normalization (`weighting.py:155-166`; `tmle.py:8876-8906`). It is linear in the curve, so
$\lambda^\top\hat\Sigma_{\text{rep}}\lambda$ equals $\hat v_{\text{rep}}$ of the curve
$\lambda^\top\mathrm{IC}$ exactly. The delta method therefore needs no extra machinery.

**The linear identity [derivation, from first-hand statements].** For BRR with full orthogonal
balance, Fay at any $\rho$, JK1 and JKn (with `mse=True`, and also `mse=False` because the
replicate deviations of a linear statistic sum to zero within each stratum), $\hat v_{\text{rep}}$
equals exactly the with-replacement stratified variance of the total $\frac1n\sum\mathrm{IC}_i$
over PSU totals (Krewski-Rao p. 1013; Kolenikov 3.4; Judkins Sec. 2 and Rao 1994 Result 1 for
Fay). With $\mathrm{IC}$ the cross-fitted curve, that is Karim's eq. (3). For the Rao-Wu bootstrap
with $m_h=n_h-1$, its expectation over the bootstrap draws equals it, scaled by $R/(R-1)$ when the
draws are enumerated (Kolenikov 3.4, eq. 13). Section 4 tests each identity on a nonzero curve.

### 2.3 What the interval rests on, claim by claim

| claim | basis | kind |
| --- | --- | --- |
| point TMLE of the ATE, cross-fitted by whole PSUs balanced within strata, uncalibrated BRR, Fay, JK1 or JKn weights: $\hat v_{\text{rep}}$ is design-consistent and the Wald statistic is asymptotically N(0, 1) | the linear identity (2.2) makes $\hat v_{\text{rep}}$ equal Karim's eq. (3); Karim Theorems 1-2 under (C1)-(C4) | **first-hand theorem**, plus an exact algebraic identity |
| the same with in-sample fixed-dimensional parametric nuisances | Karim Sec. 4, "Scope" (the single fit is covered in the parametric case) | first-hand |
| the same for every other TMLE-family target, engine and contrast whose estimator is asymptotically linear with this curve under the package's own interval conditions | the linear identity applied to that estimator's curve, plus the package's asymptotic linearity (the conditions its i.i.d. and clustered intervals already state), and Karim's design-consistency argument for eq. (3), which uses only that the leading term is a weighted total of a fixed function | **natural extension** (linearity; the delta method; a cluster as the unit; a fixed-dimension stack) |
| the Rao-Wu bootstrap ($m_h=n_h-1$) | the expectation identity of 2.2 (Kolenikov 3.3-3.4). The variance adds a mean-zero Monte Carlo term that shrinks with $R$ | natural extension (linearity). Its own consistency theory (Rao, Wu and Yue 1992) was refused, so the claim is the identity in expectation plus the study |
| replicates that redo calibration or post-stratification in each replicate (`weights_estimated=True`) | Rao (1994) Sec. 3 and Judkins p. 224: recompute the calibration in every replicate and apply the usual formula. Applied to the fixed total of 2.2, that gives the variance of the calibrated total of $D$, the estimator's leading term under calibrated weights | **natural extension** (linearity applied to Rao's result). S1 cell P measures it |
| type `"other"` | the user's construction | no claim beyond the user's: always the experimental label |
| the t reference at the design df | Karim Sec. 4 (t on PSUs minus strata in finite samples, the "standard small-sample calibration"); Fay (1989, p. 214), algebraic df as the rank of the quadratic form; `survey` `degf` (rank minus 1). Krewski and Rao give the normal limit, which t shares | **convention**, with no theorem. The PSUs-minus-strata rule appears only in Karim's convention statement, and Rust and Rao (1996), its usual citation, was not read. S1 measures coverage at df 15 |
| full re-estimation per replicate (route R) | Krewski-Rao cover only smooth $g(\bar Y)$. Binder (1983) and Rao, Wu and Yue (1992) were not read. Rao (1994, Sec. 1) only says resampling "handles" linear and logistic regression. Nothing read covers data-adaptive learners | **no first-hand source**: refused (1.2) |
| replicating a linearized curve for a **data-adaptive** fit | `sources-local.md` (b): nothing read treats it. Karim Theorem 2 covers eq. (3) on the cross-fitted curve, and the linear identity transfers that to BRR, Fay, JK1 and JKn exactly, but **only for the ATE of Karim's estimator**, and only under (C1)-(C4) | first-hand for that case; for other targets, the natural extension in row 3, which rests on the package's stated conditions, not on a new limit theorem |

**(L) versus (R), on merits.** Route R would capture the nuisance-estimation term of a
misspecified parametric fit, and in principle the per-replicate weighting adjustments inside the
nuisance fits too. Both effects are second order when the nuisances are consistent, which is the
condition every package interval already states. For one class of fits, R's gain is real:
parametric fits with one nuisance misspecified, where the efficient-curve variance is
conservative (`weighting.py:218-225` states the classical direction for weights). But R's
validity for an M-estimator rests on sources this package has not read, and it has none at all
for the data-adaptive learners that are the package's default. Each replicate of R also refits on
half the PSUs (BRR) and can separate a logistic fit (Kolenikov Sec. 6). Route L carries a
first-hand theorem for the leading case, is exact algebra elsewhere, never fails a replicate, and
covers every target through one operator. L is chosen on these grounds, not on cost. R stays
refused until a first-hand reading of Binder (1983) or Rao, Wu and Yue (1992) supplies its
theory (9, Q4).

**Assumption (C2): folds.** Karim's (C2) forms folds of whole PSUs, assigned by a data-independent
rule and balanced within strata. The package draws folds over `data.cluster`, the PSU groups of
1.1. The groups are read off the design (the replicate zero patterns or `id=`) and never off the
outcomes, so the rule is data-independent. Balance within strata needs `strata=`. Without it the
folds are whole-PSU but unbalanced, Karim's (C2) is not met as stated, and the fit's support key
adds the qualifier `unbalanced_psu_folds`, so no registered row covers it (experimental). S1 cell
R0 measures this case as a reporting cell. **Assumption (C4)**, no memorization of the finite
population, is a learner assumption the package cannot check. It is stated on the method page.

### 2.4 Remainder

The replicate variance changes no estimator, no fluctuation and no remainder. Each estimator keeps
its own second-order remainder: the product remainder for TMLE, LTMLE, SDR and IPSI, and Karim's
$T_2$ for the point ATE. The only new term is the variance's Monte Carlo and design-df noise.

### 2.5 The linear-remainder check (guide/science.md)

**Verdict: the replicate variance adds no reduced regression on an estimated index, so it creates
no linear remainder.** Each path's exposure is inherited:

| path | exposure | status under `replicates=` |
| --- | --- | --- |
| TMLE, EP, CTMLE `"derivative"`, LTMLE, SDR, IPSI, survival TMLE, continuous-time TMLE | product remainder (audit, `guide/linear-remainder-audit.md` sec. 1) | interval ships |
| DR-TMLE, guard non-empty, estimated mechanism | **linear** ($R_3$, $\tilde R_5$) | `"reduced_regression_plugin"` (withheld). The trigger at `src/cleverly/estimators/drtmle.py:836-849` extends to `data.replicates is not None`, and its plain reason (`_inference_status.py:647-653`) gains a sentence for replicate fits |
| DR-TMLE, declared mechanism (H2) | vanishes | interval ships |
| C-TMLE `"oat"` and selector strategies | linear / unclear | refused (F22), as for `id=` |
| AdaptiveIPTW | linear without H2 | refused (non-TMLE, `api_redirection`) |

No registered cell is needed for the DR-TMLE branch, because no replicate interval ships on it.
The derived PSU groups and the fold rule read only the design, so they add no index either.

## 3. Code

### 3.1 New modules

- `src/cleverly/data/replicates.py`: `ReplicateDesign` (frozen dataclass, the declaration of 1.1,
  with its validation and refusal constants); `ReplicateWeights` (frozen, resolved). It holds the
  `(n, R)` float64 multiplier matrix $m$, `scale`, `rscales (R,)`, `mse`, `type`, `rho`,
  `columns`, `degf`, the derived `groups (n,) int64` and `strata (n,) int64 | None`, and has
  `subset(idx)`, which refuses repeated indices. `resolve_replicates(frame_columns, weights,
  design) -> ReplicateWeights`; `psu_groups(m) -> IntArray`, rows sharing the zero pattern
  `m == 0` across replicates; `check_groups(cluster, m)`, the `id=` splitting check of 1.2;
  `jkn_rscales(m, groups, strata)`.
- `src/cleverly/inference/replicate.py`: `replicate_statistics(ic, rw) -> (R,) or (R, k)` (the
  $t_r$ of 2.2, as `m.T @ ic / n`); `replicate_variance(ic, rw) -> float`;
  `replicate_covariance(ics, rw) -> (k, k)`; `replicate_df(rw, rows=None) -> int` (3.3);
  `ReplicateVariance` (frozen record on an estimate: `design: ReplicateWeights`, shared, not
  copied; `influence_variance: float`, the cluster-IC variance kept as a diagnostic; `df: int`);
  `replicate_estimates(estimates, rw, *, support_of) -> dict`, the stamping (3.4);
  `replicate_summary_line(estimates) -> str | None`; `replicate_band_units(ics, rw)`, the
  $(R, k)$ matrix $B_r=\sqrt{\text{scale}\cdot\text{rscale}_r}\,(t_r-c)$ with
  $B^\top B=\hat\Sigma_{\text{rep}}$, which the band reads (3.5); the refusal constants of 1.2.
- Both modules join an area of `tests/docs_map.py`: `data/replicates.py` the data area,
  `inference/replicate.py` the inference area.

### 3.2 The data layer

- `CausalData` (`src/cleverly/data/causal_data.py:328-431`): add the field `replicates:
  ReplicateWeights | None = None`. `from_frame` (`:442-713`) and `from_arrays` (`:715-803`) take
  `replicates: ReplicateDesign | None`. `_build` (`:805-1000`) resolves it after
  `_prepare_weights` (`:909-915`). It sets `cluster` to `encode_clusters(id)` when `id=` is given
  (`:916`), runs `check_groups`, and otherwise sets `cluster` to `psu_groups(m)` for a type with
  zeros. A Fay or zero-free `"other"` design without `id=` keeps `cluster=None` and marks
  `replicates.fold_unit_known=False`; the cross-fitting refusal of 1.2 reads that flag at the
  preflight. `subset` (`:1610-1654`) carries `replicates.subset(idx)` and refuses repeated indices
  when `replicates` is set. The bootstrap path already refuses (1.2). The module docstring
  (`:18-35`) changes as section 7 says.
- `n_clusters` (`:1070-1074`) is unchanged. With replicates it counts PSU groups.
- The longitudinal containers: `src/cleverly/longitudinal/data.py` and `panel.py` get the same
  field, the same resolution and the same `subset` rule (PR 1 adds the field and PR 2 wires it,
  so the declaration is uniform from PR 1 and the engine refusal of 1.3 bites in between).
- Designs (`src/cleverly/study.py`): add `replicates: ReplicateDesign | None = None` to
  `PointTreatment` (`:534-700`, fields at `:675-693`, passed at `:806-809`, checked against
  supplied data at `:871`), `LongitudinalTreatment` (`:1376`, `:1477`, `:1565`), `TimeToEvent`
  (`:1695`, `:1802`, `:1945`; `grid="continuous"` passes it to the continuous container in PR 2),
  `LongPanel` (`:2014`, `:2116`, `:2190`) and `TrialWithExternalData` (`:1040`, `:1120`).
- Fold drawing: when `data.replicates is not None` and `replicates.strata is not None`, folds are
  assigned to PSU groups by cyclic allocation within design strata in the order of a seeded
  permutation, a new `psu_balanced_folds(groups, strata, n_folds, seed)` beside the cluster fold
  draw in `src/cleverly/learners/crossfit.py`. Otherwise the existing cluster fold draw runs on
  the groups.
- **The `data.cluster` audit.** 71 sites read `data.cluster is not None` or `is None`. Every
  refusal among them now sees PSU groups and fires as for `id=`. The implementer lists each site in
  the PR body with one of: *refusal, inherits*; *fold draw, reads groups*; *variance, replaced by
  stamping (3.4)*; or *diagnostic, cluster-robust on PSU groups, conservative (ignores strata)*.
  The capability sweep kinds of 6.2 cover the rows that matter. A Fay design without `id=`
  fitted in sample has `cluster=None`. Its fit runs the i.i.d. preflight and is then stamped,
  which is right in sample: no fold rule reads groups, and the variance comes from the replicates.

### 3.3 The variance, its centre and its reference

- `mse=True` is the default. Krewski-Rao (2.12) BRR, Judkins p. 225, Fay (3.1), Rao (1994) (3.2)
  and (4.1) and Ash all centre at the full sample. Under route L the full-sample value $t_0$ is
  the centre of the linearized statistic, and $v_{\text{mse}}\ge v_{\text{mean}}$ always. `survey`
  defaults to `FALSE`. Both are consistent (Krewski-Rao Theorem 3.4), and the declaration keeps
  either available.
- **df.** `replicate_df(rw, rows)`: aggregate the analysis replicate weights $w_{ri}$ (the
  multiplier times the supplied weight) to the PSU groups holding `rows` (all rows, or the rows
  where the estimate's curve is non-zero), take the numerical rank with `survey`'s rule
  (QR, `tol=1e-5`, `degf.svyrep.design` l. 2049-2056), and subtract 1. This is Fay's algebraic df
  (p. 214) for the standard designs. Section 4 shows it equals $L$ for BRR, Fay, JKn and the
  $m_h=1$ bootstrap with $R\ge L$, and $J-1$ for JK1, which are Karim's PSUs minus strata. A
  declared `degf` caps it. On a domain the rank is taken over the domain's PSU groups, as
  `cluster_reference_df` restricts to `rows` (`src/cleverly/inference/cluster.py:809-864`).
  Calibrated replicates can raise the rank above the design df (recalibration perturbs the group
  totals). The method page tells users of agency files to declare `degf=` from the agency's
  documentation (9, Q2).
- **Reference.** `reference_df = df` at **every** df. This departs from the cluster rule (normal
  from 40, `_inference_status.py:96-108`), on Karim's stated finite-sample practice. The normal
  limit is the same (Krewski-Rao Theorem 3.3), and at df 40 the t quantile is 3% wider. Setting
  `reference_df` routes the interval to the identity (or log, or transform) scale with that df:
  `_range_scale`, `_mover_arms` and `_skew_reference` all return `None` when `reference_df` is set
  (`src/cleverly/inference/influence.py:1401-1480`), and `_carrying_curve` returns `None` because
  `n_clusters < n` (`:1333-1343`). A df below 1 (one PSU group) gives `"no_cluster_variance_plugin"`.

### 3.4 Stamping estimates

- `ParameterEstimate` (`src/cleverly/inference/influence.py:1073-1310`): add `replicate:
  ReplicateVariance | None = None`. `variance_source` (`:1310-1326`) returns `"replicate"` first
  when it is set, and the `VarianceSource` literal gains `"replicate"`. `to_frame` or the report
  dictionary (`:2093-2130`) adds `variance_source` and `replicate_df`, as the jackknife adds its
  own.
- `make_estimate` (`:2880-2990`): a new keyword `replicates: ReplicateWeights | None`. When it is
  set, the `"centered"` branch (`:2946`) computes `replicate_variance(ic, replicates)` in place of
  `influence_variance(ic, cluster)`, plus `node.node_variance` when a node supplement is present.
  It builds the record and sets `reference_df` to `replicate_df` over the curve's non-zero rows.
  Any other covariance rule, `policy`, `switched` or `jackknife` beside `replicates` raises the
  1.2 refusal for that rule.
- `replicate_estimates(estimates, rw, *, support_of)`: for each estimate that supplies inference,
  it rebuilds through `make_estimate(..., replicates=rw)`. It maps the cluster-count statuses
  (`"few_cluster_plugin"`, `"few_cluster_estimand_plugin"`, `"no_cluster_variance_plugin"`,
  `_inference_status.py:89-91`) back to `"influence_curve"` before the df rule. Those statuses
  speak of the cluster variance, which is no longer reported. Every parameter status
  (constant arm cell, out of range, stack failure, constant node, low dose support, estimated
  weight, reduced regression) is kept. Estimates that supply no inference are unchanged.
- Point wiring: `TMLE._fit_single` (`src/cleverly/estimators/tmle.py`) calls it where the
  jackknife is called (`:4059`), once per split before `_combine_repeats` (`:4214-4243`), so the
  median rule reads each split's replicate variance through `median_estimates` (`influence.py`,
  the function at `:3133-`). The EP, CTMLE, DRTMLE and adaptive-TMLE builders, the dose-response
  builder (`src/cleverly/estimators/dose_response.py`) and `effect_curves.py` (`:2002`) get the same
  call where they finish their estimates.
- Derived estimates: add `shared_replicates(estimates, names)` in
  `src/cleverly/inference/results.py`, beside `shared_jackknife` (`:301-343`). It returns the one
  `ReplicateWeights` the inputs share (identity comparison), raises `inference_gap` "the selected
  estimates mix a replicate variance with another variance" when only some carry it, and returns
  `None` when none do. `estimate_covariance` (`:405-454`) returns
  `replicate_covariance(curves, rw)` on the reported scale's curves. `smooth_contrast`
  (`:458-532`) passes `replicates=rw` to `make_estimate`. The transform and ratio routes (`:669`)
  carry it the same way. Because the operator is linear, no gradient needs stacking.
- Summary: `src/cleverly/estimators/_point_summary.py:946` adds `replicate_summary_line`
  ("Variance: replicate weights, BRR with 32 replicates (full-sample centring), design df 31. Each
  standard error replicates the estimate's influence curve under every replicate weight column;
  intervals use t(31)."). `:1095` marks the variance source.
- Support key (`src/cleverly/_support.py`): `_with_dependence` (`:553-555`) returns
  `dependence="replicate"` when `data.replicates is not None` and the fit's smallest per-estimate
  df is at least `REPLICATE_DF_FLOOR` (new, `_inference_status.py`, 15 after S1 passes), and
  `"replicate_below_floor"` otherwise. Options (`:1259-1272` point, `:1530-1548` longitudinal)
  add `("replicate_type", type)`. The `unbalanced_psu_folds` qualifier joins `qualifiers` when a
  cross-fitted replicate fit declares no `strata=`. `SupportKey`'s docstring (`:319-380`) lists the
  new values.
- `Inference` (`src/cleverly/methods.py:948-990`) and the engine signatures (`tmle.py:1297-1311`,
  `longitudinal/estimator.py:5627`, `:10000-10116`): add `replicate_variance:
  Literal["linearized"] = "linearized"`. `"refit"` raises the 1.2 refusal. The `__post_init__`
  checks add the two-variance refusals beside the jackknife's (`methods.py:976-990`; `tmle.py:1653-1701`).

### 3.5 Bands, sensitivity and the remaining readers

- Bands (`src/cleverly/inference/multiplier.py`, `simultaneous_bands` `:735-`): under
  `shared_replicates`, the multiplier process is $Z=B^\top\xi$ over the $R$ rows of
  `replicate_band_units`, with $\xi$ of the configured `multiplier_kind`. Then
  $\operatorname{Cov}(Z)=\hat\Sigma_{\text{rep}}$ exactly, and the band's critical value matches
  the pointwise replicate intervals. `band_reference="t"` reads each estimate's replicate df. The
  basis: the $k$-vector is asymptotically normal with covariance consistently estimated by
  $\hat\Sigma_{\text{rep}}$ (2.3 row 3, applied to a fixed-dimension stack), a natural extension.
  `JACKKNIFE_BAND_REFUSAL` (`:248-260`) is unchanged.
- Every `influence_variance(..., cluster)` and `influence_covariance(..., cluster)` call outside
  the estimate builders (22 calls in 9 files: `sensitivity/omitted_variable.py`,
  `sensitivity/marginal.py`, `inference/results.py`, `inference/influence.py`,
  `validation/nuisance.py`, `longitudinal/structural.py`, `longitudinal/estimator.py`,
  `estimators/ctmle.py`, `inference/cluster.py`) is classified the same way as in 3.2. The
  omitted-variable limits (`omitted_variable.py:1218`, `:2101-2111`), the marginal-bound limits
  (`marginal.py:478`, `:1067`), the tilt and tipping computations
  (`sensitivity/_tilt_targeting.py:783`, `_mechanism_stack.py:845`, `_outcome_moments.py:71`) and
  the truncation curve read a new `variance_operator(data)` (in `inference/replicate.py`, with
  `.variance(ic)`, `.covariance(ics)` and `.reference_df(rows)`), which dispatches to the replicate
  or the cluster form. The structural model and the baselines are refused before they reach it.

### 3.6 PR 2 wiring

`LTMLE`, `SDR` and `IPSI` (`src/cleverly/longitudinal/estimator.py`, where the jackknife is
applied, `:5985`, `:6762`, `:7150`, `:7490`); the binned survival results (the same
`LongitudinalResult`); `src/cleverly/survival/result.py` and `longitudinal_result.py`; the
boundary-node supplement composition (3.4); and the two-variance refusals of
`longitudinal/estimator.py:5848-5900`. The longitudinal support key (`_support.py:1530-1555`)
gets the same dependence and options.

## 4. Tests (fast tier)

New file `tests/unit/test_replicate_weights.py`, unless a row below names another file. Every
"must fail" mutation is a parametrized test that monkeypatches the named constant or line and
asserts the identity breaks by more than a named floor (`MUTATION_FLOOR = 1e-6` relative; never
`atol=0`).

| # | witness | what it pins | mutation control |
| --- | --- | --- | --- |
| T1 | hand-computed `svrVar` on a fixed $6\times5$ multiplier matrix and a fixed non-mean-zero curve, for each type and both `mse` | the constants of 1.1, and the non-MSE centre over positive rscales | drop Fay's $(1-\rho)^{-2}$; JK1 scale to 1; the bootstrap $1/(R-1)$ to $1/R$; non-MSE centre over all replicates when one rscale is 0 |
| T2 | linear identity: $L=4$ strata, 2 PSUs each, unequal PSU weight masses, a curve with non-zero stratum means; BRR (columns 2..5 of `scipy.linalg.hadamard(8)`), Fay($\rho=0.5$), JKn and JKn with `mse=False` each equal $\sum_h(T_{h1}-T_{h2})^2/n^2$ to `rtol=1e-12` | that the operator is Kolenikov's (1) / Karim's (3) on the curve | Fay with BRR constants (off by 4); JKn rscales omitted (off by 2); the multiplier formed on normalized full weights against raw replicate weights (off by the mean weight) |
| T3 | JK1 on $J=7$ PSUs equals `influence_variance(ic, psu)` (`cluster.py:135-165`) exactly, for a curve whose sum is not 0 | that the replicate route reproduces the cluster IC variance where they must agree | centre at 0 instead of $t_0$ (fails because $\sum\mathrm{IC}\ne0$) |
| T4 | bootstrap: all $2^4$ half-samples of a 4-stratum design as replicates; `mse=True` gives $\frac{R}{R-1}$ times T2's value exactly | the expectation identity of 2.2 | `bootstrap_average` ignored when $K=2$ |
| T5 | a positive replicate weight where $w_i=0$ refuses with the 1.2 text | the zero-mass guard (a vanishing block: the term is 0 at any truth) | skip the guard: a finite variance comes back, and the test asserts it must not |
| T6 | `combined=False` with multipliers $m$ equals `combined=True` with $mw$; scaling `weights` and every replicate column by 7.3 changes nothing | multiplier recovery; scale invariance | read `combined=False` columns as analysis weights |
| T7 | df: BRR $L=4$, $R=8$ gives 4; JKn gives $L$; JK1 gives $J-1$; bootstrap $R=50$, $L=4$ gives 4; a domain on 2 strata gives 2; `degf=3` caps; equals `qr(...)$rank-1` of `survey` on the same matrix (hard-coded expectations) | 3.3 | rank on rows instead of PSU groups for a calibrated matrix (gives more than $L$) |
| T8 | `psu_groups` recovers the PSU of every row for BRR, JKn and bootstrap; Fay without `id=` refuses cross-fitting; an `id=` finer than the PSU refuses; a coarser `id=` passes | fold units and the C2 guards | allow the finer `id=`: the refusal must fire |
| T9 | `psu_balanced_folds` puts the two PSUs of each stratum in different folds and keeps fold PSU counts within 1 | Karim's cyclic allocation | unbalanced draw |
| T10 | end to end, `TMLE` ATE on a small clustered frame whose replicates are the JK1 deletions of each PSU: the replicate SE equals the `id=` cluster-IC SE to `rtol=1e-10`, the point estimate is unchanged bit for bit, `variance_source == "replicate"`, `reference_df == J-1` and `interval_scale == "identity"` | the stamping reads the estimate's own curve and keeps the point | stamp the curve of `ey1` onto `ate` |
| T11 | `contrast(ey1 - ey0)` replicate variance equals `ate`'s; `covariance()` equals $\lambda^\top\hat\Sigma\lambda$; `replicate_band_units` satisfies $B^\top B=\hat\Sigma_{\text{rep}}$ exactly; a `rr` estimate's replicate variance is that of its log-scale curve | linearity and the delta method | the ratio route uses the level curve |
| T12 | `subset(rows)` keeps the replicate rows, and a domain estimate's variance equals the replicate variance of the zero-padded curve; repeated indices refuse | domains; the bootstrap refusal | drop the replicate subset (shape error expected, asserted) |
| T13 | statuses: a replicate fit with 8 PSU groups takes no `few_cluster_plugin`; a constant arm cell keeps `constant_arm_cell_plugin`; a guarded DR-TMLE with an estimated mechanism takes `reduced_regression_plugin` and with a declared one shows an interval | 3.4, 2.5 | map every status to `influence_curve` |
| T14 | every refusal of 1.2 by text, code and roadmap (`tests/unit/test_refusal_texts.py` style pins) | refusal surface | none |
| T15 | `Inference()` default and a fit without `replicates=` replay byte-identically (the A/B replay of `docs/architecture-invariants.md` "Option defaults keep the shipped code path") | defaults keep the shipped path | none |
| T16 | `result.save()` / `cleverly.load()` round-trips a replicate fit and its record | serialization of the new field | none |

The capability sweep and plot matrix tests of 6.2 are also fast tier.

## 5. Studies

Both studies are `publication_policy="gated"`, run through the declared-run harness, and use
`stream_seed(STUDY, "property", cell, replicate)`. The pilot reads the `"pilot"` stream. Seeds are
distinct per cell. The variance controls are **paired arms on the same draws**, following the
precedent of `clustered-few-cluster-tmle` and the X54 floor studies (`iid_t_control`,
`tests/studies/evidence/property_verdicts.py:2146-2190`). The unweighted-bias control is its own
cell, with its own stream.

### 5.1 S1 `replicate-weight-tmle` (PR 1, gates PR 1)

**Law** (`tests/studies/replicate_weight_laws.py`). This is the super-population, with-replacement
first stage of Krewski-Rao and Karim (2.1). Strata $h=1..L$ have equal population shares and a
stratum score $Z_h$ equally spaced on $[-1.5,1.5]$. Each sampled PSU is a fresh draw from its
stratum's PSU law, so the first-stage fraction is 0 and the selection is with replacement:
$c\sim N(0,\sigma_c^2)$ and $b\sim N(0,\sigma_b^2)$, with $M=200$ units each having
$W_1=c+e_1$, $e_1\sim N(0,1)$; $W_2\sim N(0,1)$; $W_3\sim\text{Bern}(0.5)$;
$\operatorname{logit}P(A=1)=-0.2+0.5W_1-0.4W_2+0.3W_3+0.3Z_h$; and
$Y=\kappa Z_h+(\tau_0+\alpha Z_h+\beta W_1)A+W_1+0.5W_2+0.5W_3+b+\varepsilon$, $\varepsilon\sim N(0,1)$.
Within a PSU, $m=20$ units are drawn with replacement with probability $\propto\exp(\gamma W_1)$
(Hansen-Hurwitz). The weight is $w_i=\frac{1}{2}\cdot\frac{1}{m\,p_i}$ with $p_i$ normalized
within the PSU. Selection on $W_1$ tilts the marginal of $W_1$, so the unweighted ATE is biased by
about $\beta\,E_s[W_1]$. Selection does not change the conditional laws. The truth is
$\Psi=\tau_0+\alpha\bar Z=\tau_0$, exactly. The starting values are $\tau_0=1$, $\alpha=0.5$,
$\beta=1$, $\kappa=2$, $\gamma=0.8$, $\sigma_b=1$ and $\sigma_c=0.7$. The pilot sets
$\sigma_b,\sigma_c,\kappa,\gamma$ before the declaration commit so that the control targets hold:
IID-to-BRR SE ratio $\le0.70$, cluster-IC-to-BRR SE ratio $\ge1.15$, and unweighted bias/SD
$\ge1.5$ at $L=31$. The design test recomputes all three from the pilot and fails below them.
`q_bounds` for the cross-fitted cells is declared from the law: $\pm$ the 1e-7 quantile of
$|Y|$, computed in the design test.

**Replicates** (`tests/studies/replicate_weight_designs.py`, test code). BRR uses columns
$2..L+1$ of `scipy.linalg.hadamard(R)`, $R=L+1$, a power of 2 (16, 32, 64). Fay uses
$\rho=0.5$ on the same matrix. JKn has $R=2L$, with rscales derived from `strata=`. The Rao-Wu
bootstrap has $m_h=n_h-1$ and $R=200$. JK1 has $R=J$. P builds post-stratified BRR (below).

**Configurations.** A: in-sample, `outcome_learner=LinearRegression()` with `outcome_by_arm=True`,
`treatment_learner=LogisticRegression(max_iter=1000)`; both are correct. B: cross-fitted, $V=5$,
PSU-balanced folds (`strata=` declared); the outcome learner is
`SuperLearner([LinearRegression(), HistGradientBoostingRegressor(max_depth=2, max_iter=50)])`
per arm and the treatment learner is logistic.

**Cells** ($m=20$ units per PSU).

| cell | design | n | df | config | arms (positive) | R |
| --- | --- | --- | --- | --- | --- | --- |
| A15, A31, A63 | $L=15,31,63$, $n_h=2$ | 600, 1,240, 2,520 | 15, 31, 63 | A | BRR, Fay, JKn, bootstrap | 5,200 |
| B15, B31, B63 | same | same | same | B | BRR, Fay, JKn, bootstrap | 5,200 |
| S3 | $L=10$, $n_h=3$ | 600 | 20 | B | JKn (rscales 2/3), bootstrap ($m_h=2$) | 5,200 |
| U | one stratum, $J=31$ PSUs ($Z$ drawn per PSU) | 620 | 30 | B | JK1, bootstrap ($m=J-1$) | 5,200 |
| P | as B31, full weights post-stratified to the known population share of $W_3$, BRR re-post-stratified in every replicate (Rao 1994 Sec. 3), `weights_estimated=True` | 1,240 | 31 | B | BRR | 5,200 |
| R0 (reporting) | as B31, no `strata=` (random whole-PSU folds) | 1,240 | 31 | B | BRR, JKn | 3,200 |
| UW (control) | as A31 | 1,240 | 31 | A without weights | (control) | 2,000 |

**Paired arms on A31 and B31 (controls and witnesses).**

| arm | failure it targets | rule |
| --- | --- | --- |
| `iid_control`: the same point with the IID curve variance | that the law has PSU dependence an IID variance misses, so the positive cells can see clustering | paired IID/BRR SE ratio, 99% upper end $<0.80$ (`FEW_CLUSTER_IID_CONTROL_CEILING`) |
| `cluster_ic_witness`: the same point with the `id=` cluster-IC variance | that the replicate variance credits stratification and is not the cluster-IC variance relabelled | paired cluster/BRR SE ratio, 99% lower end $\ge1.05$ |
| `fay_with_brr_constants` (mutation) | a dropped scale constant | SE ratio 99% upper end $<0.80$ (expected 0.5) |
| `jkn_with_jk1_constants` (mutation) | wrong rscales | SE ratio 99% lower end $>1.20$ (expected about $\sqrt2$) |

UW: an unweighted TMLE on its own draws must be biased, with the 99% lower end of |bias|/SD at
least 0.5. This shows the weights carry the estimand.

**Gates on every positive arm.** (G0) the SE-ratio 99% bootstrap interval inside
$[0.93,1.07]$; (G1) the exact 99% lower end of all-draw coverage at t(df) at least 0.90, with lost
draws as misses; (G2) bias inside 0.25 empirical SD. **Reported:** coverage against the
calibration band $(0.92, 0.98)$, the normal-reference coverage, the mean df, the simultaneous
coverage of the $(\text{ey}_0, \text{ey}_1, \text{ate})$ band, and R0's coverage. The design test
checks that every arm's df equals its declared df.

**Sizing** (computed in `tests/unit/test_replicate_weight_design.py`; `rows/X2/size.py`
is the plan-time version). Under a correctly calibrated variance at df $\nu$, the SE ratio has
expectation $c_4(\nu)=\sqrt{2/\nu}\,\Gamma(\frac{\nu+1}2)/\Gamma(\frac\nu2)$: 0.9835 at 15,
0.9876 at 20, 0.9917 at 30, 0.992 at 31 and 0.996 at 63. Its SD is about
$\sqrt{((\kappa-1)/4+1/(2\nu))/R}$, with kurtosis $\kappa=3.5$ until the pilot measures it. With
$\pm2.576$ SD for the 99% interval, the pass probability of G0 at R = 5,200 is 0.985 (df 15),
0.995 (df 20), 0.998 (df 30, 31) and 0.9997 (df 63). The family of the nine gated cells, taken
as independent, is 0.960, which meets the 0.95 family rule. Arms within a cell share the draws and
are nearly perfectly correlated in the SD term, so the family count is cells, not arms. R steps by
400 up to 6,000 if the pilot's kurtosis lowers the family below 0.95. G1 passes with probability
above 0.9999 at coverage 0.93 or higher. **Control power:** at the pilot targets (IID ratio 0.70,
cluster ratio 1.15, mutation ratios 0.5 and 1.41, bias/SD 1.5), each control passes with
probability above 0.999 at its R. The design test recomputes each from the pilot and requires at
least 0.95.

**Comparator.** R `survey` 4.5 (CRAN, mirror commit pinned at the first run), local and
non-blocking, in a later PR. For the first 200 draws of each positive cell, the study writes
$z_i=\mathrm{IC}_i/(n\,w_i)$ for the ATE curve, the full and replicate weights, and the
declaration. R computes `svytotal(~z, svrepdesign(..., type, rho, rscales, scale, mse=TRUE))` and
`degf()`. The comparison is the SE to `rtol=1e-10` and the df exactly. This makes the variance
arithmetic and constants comparator-backed. It says nothing about the coverage claim. Until it
runs, the record sets `pending_reference=` and `pending_reason=`, and the docs call the evidence
"Python property evidence, comparator runs pending".

**Declared red-cell reading (before the run).** A red G0 row is a finite-sample red only when the
99% interval of its SE ratio contains $c_4(\nu)$ (the expectation under calibration, at its df),
its coverage is consistent with 0.95, and the diagnosis finds no defect. It then goes to
`reporting` with an owner row. A red control, or any other red row, is a defect suspect. A red
df-15 row with green df-31 and df-63 rows sets `REPLICATE_DF_FLOOR` to 31, a declared outcome
with no rerun. The rerun rule is `guide/studies.md` "Red cells".

**Budget.** Measured on this 4-vCPU machine, single-threaded (2026-11-29): a config-B fit takes
8.8 s at n = 600 and 9.5 s at n = 2,520, and a config-A fit about 0.05 s (counted as 0.3 s). The
replicate arithmetic ($n\times R\le2{,}520\times200$) and P's re-post-stratification are
negligible. Config B: 6 cells × 5,200 + R0 3,200, about 35,000 fits × 10 s = 97 CPU-h. Config
A: 3 × 5,200 + UW 2,000 at 0.3 s = 1.5 CPU-h. Pilot (400 draws per cell): 9 CPU-h. With a 25%
margin, the total is **about 135 CPU-h**. Placement follows `guide/studies.md` "Where a study runs"
at brief time. The cloud estimate is 4 runners, sharded by cell, about 9 h each plus setup.

### 5.2 S2 `replicate-weight-ltmle` (PR 2, gates PR 2)

The law is S1's PSU and stratum structure at $L=31$ ($n=1{,}240$), on two nodes: baseline $W$,
$A_1$, time-varying $L_1$ (with a PSU effect), $A_2$, and a binary end-of-study $Y$ with a PSU
random effect on the logit. The target is the always-treat versus never-treat contrast. Its truth
is computed by exact enumeration of the binary nodes and quadrature over the PSU effect in the
design test. The estimator is LTMLE, cross-fitted with $V=5$ PSU-balanced folds, with GLM nuisances
and `q_bounds` not needed (binary). The arms are BRR and JKn (positive) plus `iid_control` and
`cluster_ic_witness`. The gates are G0, G1 and G2 as in S1, and the controls' rules as in S1.
R = 5,200: G0 pass probability 0.998 per arm at df 31. Two correlated positive arms give a family
probability of at least 0.996. The budget is a measured LTMLE GLM cross-fitted fit at
n = 1,240 (to measure in the smoke; 2 s assumed), so 5,200 × 2 s ≈ 2.9 CPU-h, plus a 0.3 CPU-h
pilot and margin, **about 4 CPU-h**. The comparator is the same as in S1, for the contrast's curve.

### 5.3 What the studies do not cover

Binary-outcome point targets near the boundary, ratios, survival curves, IPSI, SDR, MSMs, DR-TMLE
with a declared mechanism, `"other"` designs, and calibrated JKn. Each of these takes the
experimental label (no registered row) and states so on its evidence page.

## 6. Plots and assessment

### 6.1 Operations

"Supported" means the operation runs on a replicate fit and reads the replicate variance where it
reads a variance. The test that runs it is the capability sweep row of the kind in 6.2, or the
plot matrix cell, unless the table says otherwise.

| operation | status | reason / test |
| --- | --- | --- |
| `plotting.forest` | supported | reads `ci`; plot matrix `point_tmle_replicate`, `ltmle_replicate` |
| `plotting.curve` | supported (PR 2) | survival and longitudinal curves read each estimate's `ci`; `ltmle_replicate` |
| `plotting.influence` | unchanged | draws the stored curve, which the option does not change |
| `plotting.overlap`, `balance`, `learners`, `calibration` | unchanged | read nuisance fits and full-sample weights, which the option does not change |
| `plotting.weights` | unchanged | draws the full-sample weights. The replicate columns are a variance device, not the tilt |
| `plotting.repeats` | supported | per-split points and intervals; sweep kind `replicate_brr_repeats` |
| `plotting.bootstrap` | refuses, as today ("refuses": no bootstrap replicates, because `n_bootstrap` is refused) | plot matrix |
| `plotting.sensitivity`, `confounding`, `targeting`, `zipper` | take other objects. Supported where the producing operation below is | — |
| `refute`: `placebo`, `random_common_cause`, `negative_control_outcome`, `dummy_outcome`, `simulated_outcome`, `plasmode` | supported | refit on the same rows, carrying the design; sweep `refute` row |
| `refute`: `subset` | supported | domain subset carries the replicate rows (T12) |
| `refute`: `bootstrap_stability`, `bootstrap_measurement_error` | refused, `invalid_declaration` (1.2) | `tests/unit/test_replicate_weights.py::test_bootstrap_refutations_refuse` |
| `nuisance_models`, `score_equations`, `support` | unchanged | diagnostics of the nuisance fits; any cluster-robust diagnostic SE reads the PSU groups (conservative) |
| `evalue` | supported | reads the replicate interval |
| omitted-variable `elements`, `omitted_confounding`, `robustness_value`, `contour`, `benchmark` | supported | the bound points are unchanged. The limits read `variance_operator` (3.5); `benchmark` refits with the design |
| `marginal_bounds` | supported where it runs today | limits through `variance_operator` |
| `truncation_curve` | supported | each re-targeted point's curve through the operator (no refit is needed, unlike the jackknife's `JACKKNIFE_TRUNCATION_REFUSAL`) |
| `missingness` (tilt), `tipping_gamma` | supported | through the operator; sweep kind `replicate_jkn_missing` |
| `corrections` (DR-TMLE) | unchanged | reads the correction terms |
| simulated confounding, variable importance | supported | refits carry the design. `variable_importance` refuses at entry on withheld rows as today |
| `simultaneous_bands` | supported | 3.5; T11 |
| `TMLEResult.bootstrap`, `run_bootstrap` | refused (1.2) | T14 |

No new refusal here has code `implementation_gap`. The only one with a roadmap id is the interim
PR-1 engine refusal of 1.3 (X2), which PR 2 removes. The `inference_gap` refusals of 1.2 carry no
roadmap id, because a missing first-hand source owns them, not a roadmap row (9, Q4).

### 6.2 Capability sweep and plot matrix

`tests/unit/_capability_sweep_support.py` `KINDS` (`:3199-`) gains:

| kind | fit | rows (`_ARM`, `_LIVE`, ... at `:3160-3173`) |
| --- | --- | --- |
| `replicate_brr` | point TMLE ATE, BRR, in sample, GLM | `marginal_bounds`, `*_ARM` |
| `replicate_fay_crossfit` | Fay with `id=`, cross-fitted, `strata=` | `marginal_bounds`, `*_ARM` |
| `replicate_jkn_missing` | JKn, missing outcome, baseline `strata=` (target strata) | `marginal_bounds`, `*_LIVE`, `*_TILT`, `*_BOUND` |
| `replicate_brr_repeats` | BRR, `repeats=2` | `*_READ` |
| `replicate_drtmle_known` | DR-TMLE, declared mechanism, BRR | `marginal_bounds`, `*_LIVE`, `corrections` |
| `replicate_ltmle_jk1` (PR 2) | LTMLE, JK1 | `*_READ`, `*_POINT` |
| `replicate_survival_brr` (PR 2) | binned `TimeToEvent`, BRR | `*_READ`, `*_POINT` |

`tests/unit/test_plotting_result_matrix.py` `FAMILIES` (`:419-`) gains `point_tmle_replicate`
(`sweep.fit_replicate_brr`) and, in PR 2, `ltmle_replicate` (`sweep.fit_replicate_ltmle_jk1`),
each with one `EXPECTED` entry per plot as in 6.1.

### 6.3 What the row adds

- **Result classes:** none. Fitted methods: none. **Public objects:** `cleverly.ReplicateDesign`;
  `ParameterEstimate.replicate` (`ReplicateVariance`); `Inference.replicate_variance` and the
  engine keyword.
- **Engines and target families:** none new. **Estimands:** none.
- **`variance_source` value:** `"replicate"`.
- **Support-key values:** `dependence` ∈ {`"replicate"`, `"replicate_below_floor"`}; option
  `("replicate_type", "BRR" | "Fay" | "JK1" | "JKn" | "bootstrap" | "other")`; qualifier
  `unbalanced_psu_folds`.
- **Support rows** (`src/cleverly/_support_rows.py`), registered by S1: the point TMLE ATE, with
  weighting `"fixed"`, dependence `"replicate"`, splitting `in_sample` (types BRR, Fay, JKn,
  bootstrap) and `stacked` (BRR, Fay, JKn, bootstrap, JK1), plus `"estimated"` weighting (BRR,
  stacked) from cell P. Registered by S2: LTMLE (BRR, JKn, cross-fitted). Every other
  composition reads experimental.

## 7. Docs

| page | change |
| --- | --- |
| `src/cleverly/data/weighting.py` docstring (`:202-203`, `:251-252`, `:262-267`) | replace "Rejected" with the replicate contract: the estimand is unchanged, the route-L variance, what it rests on (2.3), and why route R is refused |
| `src/cleverly/data/causal_data.py:18-35` | the `replicates=` row in the argument table |
| new `docs/technical-reference/replicate-weights.md` | the method page: estimand, 2.2, the claim table of 2.3, constants, centring, df, folds and (C2), refusals, (C4) |
| `docs/technical-reference/inference.md` | a "Replicate weights" section after "Cluster jackknife" (`:711`), plus the band paragraph |
| `docs/technical-reference/scope-and-refusals.md:170` | replace the row with the 1.2 rows |
| `docs/user-guide/data-design.md` "Observation weights are not estimand weights" (`:430-`) | a "Replicate-weight designs" subsection with a NHANES-style example (BRR and declared `degf=`) |
| `docs/technical-reference/method-evidence/replicate-weight-tmle.md`, and `replicate-weight-ltmle.md` (PR 2) | evidence pages through `tests/studies/evidence/claims.py`, stating what they do not cover (5.3) |
| `docs/technical-reference/evidence.md`, `index.md` | manifest rows and validation-grid rows |
| `docs/technical-reference/natural-extension-verdicts.md` | an X2 entry: base result Karim Theorems 1-2 plus the linear identity; route R's objection (no first-hand source) |
| `docs/technical-reference/validation-methods.md` | the two bootstrap refutation refusals |
| `docs/references.md` | Kolenikov 2010, Krewski and Rao 1981, Judkins 1990, Fay 1989, Rao 1994, Ash 2014, Karim 2026, R `survey` 4.5 |
| the four `method-evidence/*weighted*` pages that say "replicate weights remain outside this row" (`learned-weighted-point-treatment-tmle.md:147`, `weighted-point-treatment-tmle.md:165`, and the two longitudinal pages `:201`, `:244`) | point to the replicate pages |
| `docs/roadmap.md` | PR 1 leaves X2 in place (its PR-2 part still open); PR 2 deletes the "X2. Replicate-weight designs" section (`:720-724`) and its main-roadmap line |

Run `python -m tests.docs_impact --worktree --body-file <draft>` and `nox -s docs` before each
handoff.

## 8. Order of work and dependencies

1. PR 1, code: data layer (3.2), operator (3.1), stamping and derived estimates (3.4), bands and
   sensitivity readers (3.5), refusals, tests (4), sweep kinds; A/B replay (T15).
2. S1: law and design test; pilot; design review (`guide/studies.md` "The path of a study"); smoke;
   brief; run; register. PR 1 merges when S1 passes.
3. PR 2: longitudinal, survival and continuous wiring (3.6); S2 through the same path; docs; X2
   leaves the roadmap.
4. Comparator PR (later, local, non-blocking): the `survey` 4.5 runner on committed subject rows.

No other row must land first. Overlaps: X54 owns the cluster floors and the jackknife, which this
row reads but does not change. F22 owns clustered C-TMLE. X50 and X62 own DR-TMLE compositions;
the `reduced_regression_plugin` extension (2.5) is this row's. A row that later changes the
`"centered"` curve of any estimator moves S1 or S2 only if it changes the ATE curve of their
configurations.

## 9. Open questions, with recommended answers

1. **Default centring.** `mse=True` (the sources' full-sample centre) or `survey`'s `FALSE`?
   *Recommend `True`* (3.3). The comparator passes `mse` explicitly, so it does not depend on the
   default.
2. **df under calibrated replicates.** The rank rule can exceed the design df when every replicate
   is recalibrated, notably for JKn. *Recommend* the rank rule on PSU-group totals (`survey`'s, on
   aggregated rows), with `degf=` documented as the agency-published value to declare. A
   scheme-specific count (L for BRR and JKn) would need design strata the package often lacks.
3. **t at every df, or normal from 40 as for clusters?** *Recommend t at every df*: it is the
   practice Karim states for this design and has the same limit.
4. **Route R.** *Recommend* keeping it refused with the 1.2 text, opening no roadmap row, and
   asking the local research thread once more for Binder (1983) and Rao, Wu and Yue (1992). If
   either is read and covers smooth M-estimators, R for GLM nuisances becomes a natural extension
   that a later row can take.
5. **Derived PSU groups or a required `id=`.** *Recommend* deriving them from zero patterns for
   designs that delete PSUs. They never split a PSU, because deletion is PSU-wide even after
   calibration. Require `id=` only for zero-free designs that cross-fit.
6. **Cross-fitting without design strata** (Karim's balance clause not met). *Recommend* the
   experimental label through `unbalanced_psu_folds`, with R0 reporting its coverage. Refusing
   would block most agency files with BRR but no stratum column. If R0 is clearly calibrated, a
   later registration can lift the qualifier.
7. **SDR and ACS.** *Recommend* refusing them (no consistency source), with `type="other"` open
   for users who take the claim on themselves under the experimental label.
8. **Paired control arms against the distinct-seed design rule.** *Recommend* paired arms for the
   variance controls, as the registered clustered and few-cluster studies do, because a paired
   ratio is the measurement. The bias control UW gets its own cell and stream.
