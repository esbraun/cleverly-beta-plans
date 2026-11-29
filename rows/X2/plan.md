# X2 plan: replicate-weight designs

Rev 2, 2026-11-29

Code read at cleverly-tmle `main` = `305c37ce3` (branch `claude/project-thread-xe2yph`). Every
`file:line` below is at that commit. Sources: `rows/X2/sources.md` (cloud reading: Kolenikov 2010,
R `survey` 4.5, Karim 2026) and `rows/X2/sources-local.md` (local reading, plans commit
`1805e361`: Krewski and Rao 1981, Judkins 1990, Fay 1989, Rao 1994, Ash 2014). Rust and Rao 1996,
Binder 1983 and Shao 1996 were **not** read (closed), and Rao, Wu and Yue 1992 was refused. This
plan cites none of them first-hand, and no claim below rests on them. The sizing script is
`rows/X2/size.py`; the review's check scripts are in `rows/X2/checks/`.

## Summary

The row ships two replicate-weight variances.

- **Linearized (L), the default.** Every estimate's influence curve is replicated under each
  replicate weight column, and the replicate deviations go through the declared design's
  constants, as R `survey`'s `svrVar` does (`surveyrep.R` l. 733-763). It is computed from the
  curves the estimators already build, so one operator reaches every target, contrast,
  covariance, band and sensitivity limit, with no refit. For BRR, Fay, JK1 and JKn on
  uncalibrated weights it is algebraically the stratified with-replacement linearization
  variance of the influence curve, which is Karim's eq. (3), so Karim's Theorems 1 and 2 cover
  it for the point TMLE of the ATE under his conditions.
- **Refit (R), opt-in.** `replicate_variance="refit"` refits the whole estimator once per
  replicate weight column and takes the replicate variance of the refitted estimates, as
  `survey::withReplicates` does. It is restricted to what the shipped delete-one-cluster
  jackknife covers (`src/cleverly/inference/cluster_jackknife.py:22-34`): GLM nuisances or a
  declared mechanism, in sample, on `TMLE` and `LTMLE`. On those fits it is the jackknife's
  one-step M-estimator argument with replicate weights in place of cluster deletion, so it is a
  natural extension. It captures the nuisance-estimation term that the efficient-curve variance
  misses when a parametric nuisance is misspecified.

Two cleverly-tmle PRs, each gated by its own Python study. **PR 1** covers the data layer, both
variances on the point engines, and study S1 (`replicate-weight-tmle`). **PR 2** covers the
longitudinal and binned-survival engines and study S2 (`replicate-weight-ltmle`), and removes X2
from the roadmap. An R `survey` comparator of the variance arithmetic follows in a later PR and
blocks nothing.

## Decisions not reopened

TMLE estimators first, and non-TMLE estimators only as auxiliaries. No backward compatibility.
Every estimate carries a support label (`src/cleverly/_support_rows.py`). Unsupported but
well-posed compositions are refused explicitly. Python studies gate the merge, and R comparator
runs follow and never block. The best option on merits is chosen, never a cheaper or weaker one.
Issues are fixed in this row, not deferred to new roadmap items.

**Decision recorded in this row (review F15).** S1 and S2 read a red G0 row against the
SE-ratio expectation under calibration at the arm's df, $c_4(\nu)$, in place of 1, which is
`guide/studies.md` "Red cells". The SE ratio is mean(SE)/SD
(`tests/studies/evidence/properties.py:1129-1150`), whose expectation under an unbiased
variance at $\nu$ df is $c_4(\nu)<1$: 0.9835 at df 15. Reading against 1 would misreport a
calibrated df-15 cell. The coordinator copies this decision to `guide/decisions.md` before the
declaration commit.

## 0. Sources read

| source | locator | what it gives this plan |
| --- | --- | --- |
| Kolenikov (2010), *Stata J.* 10(2):165-199, doi:10.1177/1536867X1001000201 | Sec. 2, eqs. (1)-(4) (`kol.txt` l. 273-410) | the with-replacement stratified variance of a total over PSU totals, with no FPC; the Hájek mean's linearization by PSU totals of $w(x-\bar x)$; the estimating-equation sandwich (citing Binder) |
| same | Sec. 3, eqs. (5)-(7) (l. 412-450) | $v_m=\frac AR\sum_r(\hat\theta^{(r)}-\tilde\theta)^2$, with $\tilde\theta$ the replicate mean or the full-sample estimate; each replicate estimate "is computed using the same estimation procedure as that for the original data"; "In most cases, $v_m/v_L\to1$" |
| same | Sec. 3.1, eqs. (8)-(9) | BRR ($A=1$, weights $2w$ and 0); Fay ($A=1/(1-k)^2$) |
| same | Sec. 3.2, eq. (10) | the delete-one-PSU jackknife, $v_{J1}$ and $v_{J2}$, factor $(n_h-1)/n_h$ |
| same | Sec. 3.3, eqs. (12)-(13); l. 846-848 | Rao-Wu rescaling bootstrap weights; $m_h=n_h-1$ needs no rescaling; "the design degrees of freedom, $n-L$", and $R\ge n-L$ for full rank; the mean bootstrap needs $A=K$ |
| same | Sec. 3.4 (l. 875-900) | "In the special case of linear statistics … the variance estimators coincide: $v_L=v_J=v_{BRR}=v_{BOOT}$" |
| same | Sec. 5.1 (l. 1326-1330); Sec. 6 | post-stratification redone inside each replicate; replicates can lose a domain or separate a logistic fit, which Fay avoids |
| R `survey` 4.5, `R/surveyrep.R` (CRAN mirror) | `svrepdesign.default` l. 437-600; `svrVar` l. 733-763; `degf.svyrep.design` l. 2049-2056 | types and constants; $v=\text{scale}\sum_r\text{rscale}_r(\theta_r-c)(\theta_r-c)^\top$, with non-MSE $c$ the mean of the replicates with positive rscale; NA replicates dropped with a warning; df = QR rank of the analysis replicate weights minus 1 |
| Karim (2026), arXiv:2606.30918v2 | Sec. 3.1, eqs. (1)-(2); Sec. 3.2, eq. (3) (`karim.txt` l. 205-225); Sec. 3.3; Sec. 4, (C1)-(C4), Theorems 1-2 (l. 255-360) | the survey-weighted TMLE and its per-unit $D_i$; eq. (3) on PSU totals of $w_i(D_i-\bar D_{svy})$, factor $m_h/(m_h-1)$, over $\hat N^2$; (C2) folds of whole PSUs "balanced within every stratum … with $m_h=2$, leave-one-PSU-per-stratum" (l. 285-292); eq. (3) on the cross-fitted curve is design-consistent; the single fit is covered for fixed-dimensional parametric nuisances; t on PSUs minus strata in finite samples |
| Krewski and Rao (1981), *Ann. Stat.* 9(5):1010-1019 | (2.2)-(2.4), (2.12)-(2.14); p. 1013; Theorems 3.3-3.5, C1-C6 (`sources-local.md` (a), (b)) | jackknife and BRR forms; the linear case reduces to the usual estimator; consistency of linearization, all six jackknife and the three BRR variances for a smooth $g(\bar Y)$ with each replicate fully recomputed, $L\to\infty$, with-replacement PSUs, bounded $n_h$; t asymptotically N(0, 1) |
| Judkins (1990), *J. Off. Stat.* 6(3):223-239 | p. 225; Sec. 2; pp. 224, 226, 229-230, 236 | Fay factors $2-k$ and $k$ and variance $\frac{1}{(1-k)^2}\frac1T\sum(\hat\theta_t-\hat\theta)^2$; the linear case equals the usual estimator; redo every weighting stage in each replicate; BRR can fail on noisy denominators |
| Fay (1989), ASA Proc. SRM 212-217 | (3.1); p. 214 | the Fay form; "algebraic degrees of freedom" as the number of non-zero eigenvalues of the variance's quadratic form |
| Rao (1994), ASA Proc. | Results 1-2; Sec. 1; Sec. 3, (3.2)-(3.4); p. 36 | Fay equals the usual estimator in the linear case for every $\varepsilon$; recompute calibration and post-stratification in every replicate; resampling "handles" linear and logistic regression (a statement, no theorem); a with-replacement treatment of a without-replacement first stage over-estimates the variance |
| Ash (2014), *Survey Methodology* 40(1) | Sec. 2.1, Theorem 1 | successive-difference factors and form for systematic samples; no consistency result |
| package | `src/cleverly/data/weighting.py:1-279` | $\Psi(P_w)$; the curve $\tilde w_iD^*_i$; the Hájek centring (`:142-148`); today's refusal of replicate weights (`:202-203`, `:251-252`, `:262-267`) |
| package | `src/cleverly/inference/cluster_jackknife.py:1-43`, `:22-34` | the X54 (c) precedent: the one-step expansion of the stacked estimating equations of a GLM-nuisance TMLE; the learner rule; failed refits withhold the interval |

Not read, and not cited: Rust and Rao (1996), Binder (1983), Shao (1996), Rao, Wu and Yue (1992),
and Karim's web appendices A-G. Section 2.3 says which claims would be stronger with them.

## 1. Scope

### 1.1 What ships

**The declaration.** `cleverly.ReplicateDesign` (new, `src/cleverly/data/replicates.py`) is passed
as `replicates=` on `PointTreatment`, `LongitudinalTreatment`, `TimeToEvent` (binned grids) and
`LongPanel`, and on `CausalData.from_frame` / `from_arrays` and the longitudinal containers.

| field | meaning | rule |
| --- | --- | --- |
| `columns` | the replicate weight columns, in order | at least 2; finite and non-negative; no column all zero |
| `type` | `"BRR"`, `"Fay"`, `"JK1"`, `"JKn"`, `"bootstrap"`, `"other"` | successive-difference, ACS, JK2 and an `fpc` are refused (1.2) |
| `rho` | Fay's $k$ | required for `"Fay"`, $0<\rho<1$; refused for every other type |
| `rscales` | per-replicate factors | `"JKn"`: given, or derived (1.1, *Groups*) and refused when the derivation does not apply; never guessed. `"other"`: given. Refused for BRR, Fay, JK1 and bootstrap |
| `scale` | the overall factor | `"other"` only, and required there |
| `combined` | `True` (default): the columns are analysis weights. `False`: they are multipliers of `weights=` | as `combined.weights` in `survey` |
| `mse` | the centre | default `True` for BRR, Fay, JK1, JKn and other, and `False` for bootstrap (3.3) |
| `bootstrap_average` | $K$ of the mean bootstrap | bootstrap only, default 1 |
| `degf` | a declared design df | caps the computed df; **required** when the replicates are row-adjusted (3.3) |
| `strata` | the design-strata column | optional; balances folds within strata and derives JKn rscales |

| type | scale | rscales | source of the constant |
| --- | --- | --- | --- |
| BRR (needs $R\ge L+1$ for full balance) | $1/R$ | 1 | Krewski-Rao (2.12); Kolenikov (9) |
| Fay | $1/(R(1-\rho)^2)$ | 1 | Judkins p. 225; Fay (3.1); Kolenikov 3.1 |
| JK1 | $(R-1)/R$ | 1 | Krewski-Rao (2.2) |
| JKn | 1 | $(n_h-1)/n_h$ per replicate | Krewski-Rao (2.3)-(2.4) |
| bootstrap (Rao-Wu, $m_h=n_h-1$) | $K/(R-1)$ | 1 | Kolenikov (13), Sec. 3.3; `survey` l. 437-600 |
| other | declared | declared | the user's design |

`weights=` is required when `combined=True`, because the multiplier is $m_{ri}=w_{ri}/w_i$.

**Groups (the PSU units).** The fit needs the PSUs for three things: fold assignment, the df,
and the row-adjustment check. They are resolved once, in this order.

1. `id=`, when declared.
2. Otherwise, for the types whose replicates delete whole PSUs (BRR, JK1, JKn, bootstrap, and
   `"other"` with zeros): the rows with positive full-sample weight and **at least one** zero
   multiplier, grouped by their zero pattern (the set of replicates in which $m_{ri}=0$). If any
   positive-weight row is never zeroed (a certainty PSU, a JK2-shaped design), the units of
   those rows cannot be told apart, and `id=` is required (1.2).
3. For Fay: rows grouped by the pattern of $m_{ri}>1$ across replicates. Fay's factors $2-\rho$
   and $\rho$ straddle 1 by $1-\rho$, so the pattern identifies each PSU exactly as BRR's zero
   pattern does.
4. `"other"` without zeros needs `id=`.

Rows with zero full-sample weight carry no mass in any fit, so each one is its own group, left
out of the df rank and the row-adjustment check. A group never splits a PSU: deletion, and Fay's
perturbation, act on whole PSUs. Two PSUs can share a pattern only by construction error, and
merging them is a coarsening, which every use below tolerates.

**JKn rscales.** When `rscales=` is not given and `strata=` is declared, the rscale of replicate
$r$ is $(n_h-1)/n_h$ for the stratum $h$ of the one group it deletes. This holds only when, in
every stratum, each group is deleted in exactly one replicate and that replicate deletes nothing
else. Otherwise the declaration is refused with a request for `rscales=`. This catches JK2-shaped
columns declared as JKn, whose derived rscale would halve the variance (`checks/jk2.py`).

**The variances.** `Inference(replicate_variance="linearized" | "refit")`, with the same keyword on
the engines, defaults to `"linearized"`. Both replace the influence-curve variance of every
estimate they reach (2.2, 2.3). Each keeps its point estimate, takes the identity (or log, or
transform) scale, and uses a Student t reference with the design's degrees of freedom at every
df (3.3).

**Folds.** Cross-fitting draws folds over the groups. When `strata=` is declared, groups are
allocated cyclically within design strata with $V=\min(n_\text{folds},\min_h n_h)$ folds where a
stratum has fewer PSUs than the requested fold count. At $n_h=2$ that is Karim's
leave-one-PSU-per-stratum ($V=2$). A fit with `n_folds` above $\min_h n_h$, or with no
`strata=` on a stratified type, keeps its folds and takes the qualifier `unbalanced_psu_folds`
(2.3). The groups become `CausalData.cluster`, so every clustered refusal and fold rule of the
package applies unchanged (3.2).

**Where (L) reaches.** Every TMLE-family estimate built under the `"centered"` covariance rule,
on every engine table 1.3 marks as shipping. That covers estimates, `contrast()`, the ratio and
transform routes, `covariance()`, simultaneous bands, repeated splits, baseline strata (domain
estimates), missing outcomes and treatments, the composite indicator, regimes, policies, shifts,
MSMs, the incremental intervention, the controlled direct effect, stacked learned rules where
clustered fits admit them, and the sensitivity and assessment operations of section 6.

**Where (R) reaches.** `TMLE` (PR 1) and `LTMLE` (PR 2), in sample (`cross_fit=False`), with every
nuisance the fit uses passing the jackknife's learner rule (`jackknife_learner`,
`cluster_jackknife.py:290-318`: `LogisticRegression`, `LinearRegression`, `GLM`, a declared
parametric class, or a Super Learner of those, or a declared mechanism). The discrete treatment,
`repeats=1`, and none of the constructions `_jackknife_configuration_refusal` refuses
(`src/cleverly/estimators/tmle.py:1653-1701`: fold evaluation, fold targeting, a learned rule, an
incremental intervention, an effect-modification projection, an engine other than `"tmle"`).
All of BRR, Fay, JK1, JKn, bootstrap and other are admitted. S1 and S2 register rows for BRR, Fay
and JKn.

### 1.2 Refused, with text

Every refusal is a `Refusal` (`src/cleverly/_refusal.py:62-118`) raised as `CapabilityError`
before any learner runs, unless the table says otherwise. An `inference_gap` refusal whose gap is
a missing first-hand source names no roadmap id, as the omitted-variable refusals do
(`docs/technical-reference/scope-and-refusals.md:178-181`).

| request | code | text (condition, then alternative) |
| --- | --- | --- |
| `replicate_variance="refit"` with a nuisance learner that is not parametric | `inference_gap`, roadmap F28 | `jackknife_learner_refusal(what)` with the sentence adapted: "replicate_variance='refit' refits every nuisance under each replicate weight column and redoes the targeting. Its variance agrees with the linearized replicate variance to first order when each nuisance is a finite-dimensional model fitted by smooth estimating equations: a GLM, a Super Learner of GLMs, or a declared known mechanism. {what} is not, and no published result read here shows that refits of {what} under replicate weights linearize." Alternative: "Use the default replicate_variance='linearized', or pass GLM learners." |
| `replicate_variance="refit"` on a construction the jackknife refuses (the list above), on SDR or IPSI (`SDR_JACKKNIFE_CONSTRUCTION`, `IPSI_JACKKNIFE_CONSTRUCTION`, `cluster_jackknife.py:91-95`), or on DR-TMLE, C-TMLE or AdaptiveIPTW (`tmle.py:1643-1651`) | `inference_gap`, F28 | the same refusal, naming the construction |
| `replicate_variance="refit"` with `cross_fit=True` | `inference_gap`, no roadmap | "replicate_variance='refit' holds the drawn split fixed, and a replicate that zeroes every PSU a fold trains on changes the estimator it is meant to resample. GLM nuisances need no cross-fitting." Alternative: "Fit in sample (cross_fit=False), or use the default replicate_variance='linearized'." |
| successive-difference or ACS (`type="successive-difference"`, `"ACS"`) | `inference_gap`, no roadmap | "Successive-difference replication is built for systematic samples. Ash (2014, Theorem 1) gives the form of its variance and no consistency result, and this package has read none for a smooth function of totals, so no interval is claimed for it." Alternative: "If the agency publishes the constants of a design that BRR, Fay, JK1, JKn or bootstrap covers, declare that type, or declare type='other' with scale= and rscales= and read the experimental label." |
| `type="JK2"` | `invalid_declaration` | "type='JK2' is the paired-PSU jackknife of some agency files, and its constants differ by agency. Declare type='JKn' with rscales= from the agency's documentation, or type='other' with scale= and rscales=." |
| `fpc=` | `different_estimand` | "A finite-population correction targets the finite-population parameter. This package estimates the super-population parameter Psi(P_w) of the tilted law (cleverly.data.weighting), whose with-replacement variance carries no correction (Krewski and Rao 1981 assume with-replacement PSUs; Rao 1994 p. 36 notes that the uncorrected form over-estimates the finite-population variance)." Alternative: "Drop fpc=." |
| `combined=True` without `weights=` | `invalid_declaration` | "replicates= with combined=True reads each replicate column as analysis weights, and the multiplier of row i is w_ri / w_i, so the full-sample weights= column is needed." |
| a positive replicate weight where the full-sample weight is zero | `invalid_declaration` | "Replicate column {col} gives weight {value} to {count} rows whose full-sample weight is zero. Those rows carry no mass in the estimate, and their influence-curve value is not defined, so the replicate would estimate the tilt of a different population." |
| positive-weight rows that no replicate zeroes, without `id=`, on a zero-deleting type | `invalid_declaration` | "{count} rows with positive weight are set to zero by no replicate (a certainty PSU, or a design that deletes only some PSUs), so the package cannot tell their PSUs apart. Pass id= with the PSU or the variance pseudo-PSU." |
| `"other"` without zeros and without `id=` | `invalid_declaration` | "These replicates delete no PSU and have no Fay pattern, so the package cannot recover the units they were built on. Pass id= with the unit the replicate weights were assigned to: the PSU, the variance pseudo-PSU, or the household of a person-level file." |
| `id=` that splits a unit the replicates treat as one | `invalid_declaration` | "id= puts rows that the replicate weights treat identically (zeroed, or perturbed upward, in exactly the same replicates) into {k} different groups (for example {a} and {b}), so a fold could split the unit the replicates were built on. Pass the PSU or a coarser unit as id=." The comparison runs only within non-empty patterns |
| JKn without `rscales=`, where the derivation does not apply | `invalid_declaration` | "type='JKn' derives each replicate's rscale (n_h - 1)/n_h only when, in every declared stratum, each PSU is deleted in exactly one replicate that deletes nothing else. Stratum {h} holds {n_h} PSU groups and {d} deleting replicates. Pass rscales= from the agency's documentation." |
| row-adjusted replicates (multipliers that differ between rows of one group in some replicate, as recalibration or non-response adjustment makes them) without `degf=` | `invalid_declaration` | "The replicate weights of column {col} differ between rows of one PSU, so they were adjusted within each replicate (calibration, post-stratification or non-response). That is the right construction (Rao 1994, Section 3), but it makes the rank of the replicate weights larger than the design degrees of freedom. Declare degf= from the agency's documentation, for example the number of PSUs minus the number of strata." |
| `n_bootstrap>0` beside `replicates=` | `invalid_declaration` | "n_bootstrap resamples rows or clusters independently, which ignores the strata the replicate weights encode, and the fit would report two variances for one interval." Alternative: "Use the replicate variance alone (n_bootstrap=0)." |
| `cluster_variance="jackknife"` beside `replicates=` | `invalid_declaration` | "cluster_variance='jackknife' and replicates= both replace the influence-curve variance, so the fit would report two variances for one interval. A JK1 or JKn replicate design with replicate_variance='refit' is the delete-one-PSU jackknife refit, with the design's stratum rescaling." |
| `cv_evaluation=True` (`CrossFitting(fold_evaluation=True)`) beside `replicates=` | `inference_gap`, no roadmap | "The fold-evaluated estimate averages fold plug-ins whose curves are uncentred within each fold (cluster.cross_validated_variance), and no replicate form of that variance is derived here." Alternative: "Use the default stacked report, cv_evaluation=False, which the replicate variance covers." This runs before the unequal-mass cluster refusal (`scope-and-refusals.md:165`), so a replicate fit always meets this text |
| `variance="policy_weighted"` (LTMLE, SDR) | `inference_gap`, no roadmap | "variance='policy_weighted' raises the curve variance to a policy-weighted second moment that is not a total of the curve, and no replicate form of it is derived here." Alternative: "Use variance='influence_curve'." |
| the stacked cross-fitted natural-course mean (`covariance_rule="second_moment"`) | `inference_gap`, no roadmap | "This estimate reports the uncentred second moment of its curve, which has no replicate form here." Alternative: "Fit it in sample (cross_fit=False)." |
| non-TMLE engines: `GComputationMethod`, `IPWMethod`, `ParametricGFormulaMethod`, `AdaptiveIPTWMethod`, the structural nested mean model | `api_redirection` | "replicates= is read by the TMLE estimators. {engine} is a baseline or an auxiliary of them, and no new work extends it (decision 2026-11-14)." Alternative: "Fit TMLE, LTMLE, SDR or IPSI with the same design." |
| the `bootstrap_stability` and `bootstrap_measurement_error` refutations; `CausalData.subset` with repeated indices | `invalid_declaration` | "This refutation refits on rows drawn with replacement, which duplicates rows of a replicate design: a duplicated row carries its replicate weights twice, and the columns stop describing the design." |

**Inherited refusals (the engine refuses weights or clusters today).**

| request | code, roadmap | where |
| --- | --- | --- |
| `TimeToEvent(grid="continuous", replicates=...)` | `implementation_gap`, X6 | `replicates` joins the declared list of `study.py:1863-1885`, whose text already names clusters and weights |
| the continuous-time longitudinal design with `replicates=` | `implementation_gap`, X6 | it takes weights only through a private seam (`survival/_longitudinal_data.py:355-377`), and its `id=` is the unit key. New refusal text: "The continuous-time longitudinal TMLE takes no observation weights or clusters, so it has no replicate design (roadmap X6)." |
| `SurvivalDRTMLE` with `replicates=` | `implementation_gap`, X62 | `WEIGHTS_REFUSAL` (`scope-and-refusals.md:848`), because `replicates=` requires weights |
| `SurvivalCTMLE` with `replicates=` | `implementation_gap`, X51 | `CLUSTER_REFUSAL` (`longitudinal/collaborative.py:215-221`), because the groups are its clusters |
| `TrialWithExternalData` / `AdaptiveTMLEMethod` with `replicates=` | `implementation_gap`, F40 | the design's weight and cluster refusal (`scope-and-refusals.md:330`); `replicates` joins its declared list |
| C-TMLE, every strategy except `"derivative"` | `implementation_gap`, F22 | `ctmle.py:4238-4260` |
| learned-rule cluster compositions | as today | `interventions/learned.py:2935-` rows 7 and 8 |

**Withheld rather than refused (the linear-remainder rule, 2.5).** A guarded `DRTMLE` fit with an
estimated treatment mechanism and `replicates=` takes `"reduced_regression_plugin"`. Its point
estimate stands, and no interval is shown. With a declared mechanism (H2) it keeps its interval.
A refit replicate that raises, or whose estimate takes a parameter status, leaves the refit
variance undefined. The estimate then takes the new status `"replicate_refit_plugin"` and
withholds its interval (3.4). Replicates are not dropped, as `svrVar` drops NA replicates
(l. 735-743), because dropping a replicate breaks the Hadamard balance of BRR and Fay and the
one-deletion-per-PSU structure of the jackknife.

### 1.3 Engines, by PR

| engine / result | PR | (L) | (R) |
| --- | --- | --- | --- |
| `TMLE` / `TMLEMethod` (`TMLEResult`, `TMLEResultSet`), every point target | 1 | ships | ships within 1.1's limits |
| `EPMethod` | 1 | ships | refused (F28, construction) |
| `CollaborativeTMLEMethod(strategy="derivative")` | 1 | ships (the TMLE clustered result, `ctmle.py:4238`); other strategies refused (F22) | refused |
| `DRTMLEMethod` | 1 | ships with a declared mechanism; `"reduced_regression_plugin"` with an estimated mechanism and a guard; `guard=()` is the ordinary TMLE and ships | refused |
| `DoseResponseResult`, `EffectCurveResult` | 1 | ships where the estimate is `"centered"`; `low_dose_support_plugin` stays | refused (continuous treatment, as the jackknife's data refusal, `tmle.py:1726-1729`) |
| `AdaptiveTMLEMethod` | — | refused (F40, inherited) | — |
| `LTMLE` (`LongitudinalResult`), binned `TimeToEvent` through LTMLE | 2 | ships under `variance="influence_curve"`; the boundary-node supplement adds to the replicate variance (as `with_jackknife` does, `cluster_jackknife.py:686-693`) | ships within 1.1's limits |
| `SDR`, `IPSI` | 2 | ships under `variance="influence_curve"` | refused (F28) |
| `SurvivalDRTMLE`, `SurvivalCTMLE` | — | refused (X62, X51, inherited) | — |
| `ContinuousSurvivalTMLE`, continuous-time longitudinal | — | refused (X6, inherited) | — |
| baselines and the structural nested mean model | 1 (point), 2 (longitudinal) | refused, `api_redirection` | — |

Between PR 1 and PR 2, `LTMLE`, `SDR`, `IPSI` and the binned survival route raise
`implementation_gap` with roadmap `X2` when given `replicates=`, so no fit silently reports the
cluster variance. PR 2 removes that refusal together with the roadmap row.

### 1.4 Out of scope

- Building replicate weights. The package reads agency or user columns. The studies build theirs
  in test code.
- A design-based (Horvitz-Thompson or finite-population) estimand. The target stays $\Psi(P_w)$.
- Weighted or clustered continuous-time TMLE (X6), weighted SurvivalDRTMLE (X62), clustered
  SurvivalCTMLE (X51), weighted adaptive TMLE (F40). Each engine refuses weights or clusters
  today, and a replicate design needs both.
- Frequency weights, which stay refused (`weighting.py:269-278`).

## 2. Theory

### 2.1 Estimand and identification

Unchanged: $\Psi_w(P)=\Psi(P_w)$ with $dP_w=w\,dP/E_P[w]$ (`weighting.py:10-37`). For known
inclusion probabilities and $w=1/\pi$, $P_w$ is the population law and $\Psi(P_w)$ the
super-population parameter of Karim's combined framework (Sec. 2). Identification is the
package's, under $P_w$. Replicate weights add no identification and change only what the
interval's variance is a variance of.

The **reported interval is for the super-population parameter $\Psi(P_w)$**, with the PSU as
the independent unit and a with-replacement first stage. This is Krewski and Rao's model and
Karim's (asymptotics in the number of PSUs, vanishing first-stage fraction). For a
without-replacement first stage with a non-negligible fraction, the interval is conservative for
the finite-population parameter (Rao 1994, p. 36). No FPC is applied.

### 2.2 The linearized replicate (L)

Every reported estimate stores $\mathrm{IC}_i=\tilde w_iD_i$, $\tilde w_i=nw_i/\sum_jw_j$, with
$D_i$ the influence function of $\Psi$ at the tilted law. That function is built from the fitted
nuisances and centred at the weighted plug-in (`weighting.py:39-79`, `:142-148`; the arm-mean
curve at `influence.py:3348-3405`). Derived curves are linear in these. With $m_{ri}=w_{ri}/w_i$
(0 where $w_i=0$, which 1.2 forces),

$$t_r=\frac1n\sum_i m_{ri}\,\mathrm{IC}_i,\qquad t_0=\frac1n\sum_i\mathrm{IC}_i,\qquad
\hat\Sigma_{\text{rep}}=\text{scale}\sum_r\text{rscale}_r\,(t_r-c)(t_r-c)^\top,$$

with $c=t_0$ under `mse=True` and $c$ the mean of the $t_r$ with positive rscale otherwise.
$t_r-t_0=\sum_i(w_{ri}-w_i)D_i/\sum_jw_j$ is the change in the weighted total of the fixed values
$D_i$ when replicate $r$'s weights replace the full-sample weights. That is the replicate of
Kolenikov's eq. (2) linearized statistic. It carries no denominator of its own, so one formula
serves marginal means, domain (stratum) means, the ATT and every derived curve, each of which
already carries its own Hájek centring. It is linear in the curve, so
$\lambda^\top\hat\Sigma_{\text{rep}}\lambda$ equals the variance of the curve
$\lambda^\top\mathrm{IC}$ exactly.

**Centring (review F9).** Karim's eq. (3) centres explicitly, at $D_i-\bar D_{svy}$. The
operator does not re-centre the stored curve. A single re-centring $\mathrm{IC}_i-\tilde
w_i\,\overline{\mathrm{IC}}$ uses the marginal Hájek mass, which is wrong for a domain or ATT
curve: their own denominators are the domain mass and the treated mass. Instead the operator
relies on $\sum_i\mathrm{IC}_i=0$ to the targeting tolerance, which every admitted estimate
satisfies. The plug-in part sums to 0 exactly, and the residual part is the solved score. A
residual mean $\bar\epsilon$ moves $\hat v_{\text{rep}}$ by $O(\bar\epsilon\cdot n^{-1/2})$
through the replicate masses (`checks/identity.py`: a shift of 0.7 in $D$ moves BRR from
0.0227416 to 0.0221074), which is second order when $\bar\epsilon=o(n^{-1/2})$. The stopping
rules guarantee that. The one estimate whose curve is not mean-zero by construction, the
fold-evaluated average, is refused (1.2). At stamping, the operator checks
$|t_0|\le0.01\sqrt{\hat v_{\text{rep}}}$. A failure records a fit warning naming the estimate,
and T13 asserts that no sweep kind raises it.

**The linear identity.** For BRR with full balance, Fay at any $\rho$, JK1 and JKn (under
`mse=True`, and under `mse=False`, because the deviations of a linear statistic sum to zero
within strata), $\hat v_{\text{rep}}$ of a mean-zero curve equals exactly the with-replacement
stratified variance of $\frac1n\sum\mathrm{IC}_i$ over PSU totals. This is Krewski-Rao p. 1013,
Kolenikov 3.4, and Judkins Sec. 2 with Rao 1994 Result 1 for Fay. On the cross-fitted curve that
is Karim's eq. (3). The review reproduced it: Karim eq. (3) = BRR = BRR non-MSE = Fay(0.5) = JKn
= JKn non-MSE = 0.0227415609857 (`checks/identity.py`). For the Rao-Wu bootstrap with
$m_h=n_h-1$, the non-MSE form is unbiased for it over bootstrap draws. The MSE form over
enumerated draws is $R/(R-1)$ times it (Kolenikov 3.4, eq. 13; `identity.py`: 16/15).

### 2.3 The refitted replicate (R)

On an admitted fit (1.1), the estimator is the solution $\hat\theta$ of a stacked system of
weighted estimating equations $\sum_iw_iU(O_i;\theta)=0$. The stack holds the GLM score of each
nuisance, the logistic fluctuation scores of a fixed number of targeting steps, and the
weighted plug-in means. This is X54's stack (`cluster_jackknife.py:22-34`). The replicate
estimate $\hat\theta_r$ solves the same system with $w_{ri}$, under the same seed. A one-step
expansion around $\hat\theta$, with $\sum_iw_iU_i(\hat\theta)=0$, gives

$$\hat\theta_r-\hat\theta=-\hat A_r^{-1}\frac{\sum_i(w_{ri}-w_i)U_i(\hat\theta)}{\sum_jw_j}+\rho_r,\qquad
\hat A_r=\frac{\sum_iw_{ri}\partial_\theta U_i}{\sum_jw_{rj}}\to A,$$

with $\|\rho_r\|=O_p(\|\hat\theta_r-\hat\theta\|^2+\|\hat A_r-A\|\,\|\hat\theta_r-\hat\theta\|)$. A
delete-one-PSU replicate moves the weights of one PSU and rescales its stratum, so
$\hat\theta_r-\hat\theta=O_p(J^{-1})$ and $\rho_r=O_p(J^{-2})$. That is X54's statement
verbatim, with the stratum partition and its rescaling added. A BRR, Fay or bootstrap replicate
is a weighted subsample of order $n$, so $\hat\theta_r-\hat\theta=O_p(n^{-1/2})$ and
$\rho_r=O_p(n^{-1})$. The leading term is therefore the replicate of the linearized total of
$\tilde\psi_i=-A^{-1}U_i$, the stack's influence curve with every nuisance-estimation term. By
2.2's linear identity, its replicate variance is the design variance of that linear term. The
remainder's contribution, $\text{scale}\sum_r\text{rscale}_r\rho_r^2$, is $O_p(n^{-2})$ against
a variance of order $n^{-1}$.

This is the standard-step chain of `guide/science.md` "Natural extensions": stacked estimating
equations, a cluster as the unit, a finite partition (strata), and linearity. It is Krewski and
Rao's Theorem 3.4-3.5 argument (Taylor expansion of each fully recomputed replicate, with the
remainder controlled replicate by replicate) applied to an implicit smooth functional, as X54
applies it to deletion. **Natural extension: ships.** The step that a first-hand Binder (1983)
would make explicit is the uniform control of $\rho_r$ over the $R$ replicates. Like X54, the
plan does not claim it from a source. S1's refit arms and the misspecified cell A31m are its
evidence.

**(R) against (L), on merits.** When every nuisance is consistent, the stack's curve
$\tilde\psi$ and the efficient curve coincide in their linear term, and (L) and (R) agree to
first order (Kolenikov Sec. 3; Krewski-Rao, shared limits). When a parametric nuisance is
misspecified, $\tilde\psi$ carries the nuisance-estimation term the efficient curve omits. (R)
then estimates the actual variance, and (L) does not (conservatively, with a correctly
specified mechanism and a misspecified outcome regression; `weighting.py:218-225` states the
direction for weights). (L) stays the default because it covers data-adaptive cross-fitted
learners, the package default, for which (R) has no argument at all. It also never fails a
replicate, and it reaches every target through one operator. (R) is the better choice for
in-sample GLM fits, where the user's model may be wrong. The method page says so.

### 2.4 What the intervals rest on, claim by claim

| claim | basis | kind |
| --- | --- | --- |
| (L): the point TMLE ATE, cross-fitted by whole PSUs with $V=n_h$ allocated within strata (Karim's leave-one-PSU-per-stratum at $n_h=2$), uncalibrated BRR, Fay, JK1 or JKn weights | the linear identity (2.2) makes $\hat v_{\text{rep}}$ equal Karim's eq. (3); Karim Theorems 1-2 under (C1)-(C4) | **first-hand theorem** plus an exact identity |
| (L): the same, in sample, with fixed-dimensional parametric nuisances | Karim Sec. 4, "Scope" | first-hand |
| (L): other TMLE-family targets, engines and contrasts | the linear identity applied to the estimator's curve; the package's stated asymptotic linearity; Karim's eq. (3) consistency argument, which uses only that the leading term is a weighted total of a fixed function | **natural extension** (linearity; the delta method; a cluster as the unit; a fixed-dimension stack) |
| (L): $V>\min_hn_h$, or folds not allocated within strata (`unbalanced_psu_folds`) | Karim's (C2) balance clause is not met as stated; whole-PSU folds still make each held-out PSU independent of its nuisances | **natural extension without (C2)'s balance; experimental label**; S1 cell R0 reports it |
| (L): Rao-Wu bootstrap | the unbiasedness identity of 2.2; a mean-zero Monte Carlo term of relative variance about $2/R$ | natural extension (linearity); Rao, Wu and Yue 1992 refused |
| (L): row-adjusted (recalibrated, post-stratified) replicates, `weights_estimated=True` | Rao (1994) Sec. 3 and Judkins p. 224 (recompute every weighting stage in each replicate), applied to the fixed total of 2.2: the replicate variance of the calibrated total of $D$, the leading term under calibrated weights | **natural extension**; S1 cell P, with a control that fails if the replicates are not recalibrated |
| (R): in-sample GLM-nuisance TMLE and LTMLE, every type | 2.3: X54's one-step expansion of the stacked equations with replicate weights | **natural extension**; S1 refit arms and A31m, S2 refit arms |
| type `"other"` | the user's construction | no claim beyond it: always experimental |
| the t reference at the design df | Kolenikov l. 846-848 ($n-L$ "design degrees of freedom"); Karim Sec. 4 (t on PSUs minus strata, the "standard small-sample calibration"); Fay 1989 p. 214 (algebraic df); `survey` `degf`. Krewski and Rao give the normal limit, which t shares | **convention**, no theorem; S1 measures coverage at df 15 |
| (L) for a data-adaptive fit, beyond Karim's ATE | `sources-local.md` (b): nothing read treats it | rests on row 3 and the package's own conditions; no new limit theorem is invoked |

**Assumption (C4)**, no memorization of the finite population, is a learner assumption the
package cannot check. The method page states it.

### 2.4a Remainder

Neither variance changes an estimator, a fluctuation or a remainder. Each estimator keeps its
second-order remainder: the product remainder for TMLE, LTMLE, SDR and IPSI, and Karim's $T_2$
for the point ATE. (L) adds the replicate variance's own design-df noise. (R) adds $\rho_r$ (2.3).

### 2.5 The linear-remainder check (guide/science.md)

**Verdict: neither variance adds a reduced regression on an estimated index, so neither creates
a linear remainder.** (L) is linear in a fixed curve, and (R) re-solves the same stack. Each
path's exposure is inherited.

| path | exposure | status under `replicates=` |
| --- | --- | --- |
| TMLE, EP, CTMLE `"derivative"`, LTMLE, SDR, IPSI, binned survival TMLE | product remainder (`guide/linear-remainder-audit.md` sec. 1) | the interval ships |
| DR-TMLE, guard non-empty, estimated mechanism | **linear** ($R_3$, $\tilde R_5$) | `"reduced_regression_plugin"` (withheld). The trigger (`drtmle.py:836-849`) extends to `data.replicates is not None`. Its plain reason (`_inference_status.py:647-653`) gains: "With replicate weights, the replicate variance does not remove that term, so no interval is shown either." |
| DR-TMLE, declared mechanism (H2) | vanishes | the interval ships |
| C-TMLE `"oat"` and selector strategies | linear / unclear | refused (F22) |
| AdaptiveIPTW | linear without H2 | refused (non-TMLE) |

The derived groups and fold rule read only the design. They add no index.

## 3. Code

### 3.1 New modules

- `src/cleverly/data/replicates.py`
  - `ReplicateDesign`: frozen, the declaration of 1.1, with its refusal constants.
  - `ReplicateWeights`: frozen, the resolved design. It holds the `(n, R)` multipliers $m$,
    `scale`, `rscales (R,)`, `mse`, `type`, `rho`, `columns`, `degf`, `groups (n,) int64`,
    `group_source` (`"id"`, `"zero_pattern"`, `"fay_pattern"`), `strata`, and `row_adjusted:
    bool`. Its method `subset(idx)` refuses repeated indices, and `replicate_weights(r)` returns
    the analysis weights of column $r$.
  - `resolve_replicates(columns, weights, design, cluster)` and `derive_groups(m, w, type)`, which
    implement 1.1's group rules.
  - `check_groups(cluster, m, type)`, which compares only within non-empty patterns.
  - `row_adjusted(m, groups)`: whether some group's multipliers differ across its rows in some
    replicate, beyond `1e-9` relative.
  - `jkn_rscales(m, groups, strata)`, with 1.2's completeness condition.
- `src/cleverly/inference/replicate.py`
  - The operator: `replicate_statistics`, `replicate_variance`, `replicate_covariance`,
    `replicate_df(rw, rows=None)` (3.3).
  - `ReplicateVariance`, the record on an estimate. Its fields are `design: ReplicateWeights`
    (shared, compared by identity), `route: Literal["linearized", "refit"]`,
    `influence_variance` (kept as a diagnostic), `df`, and for refit, `covariance:
    RefitCovariance` with `gradient` and `failed_replicates`.
  - `RefitCovariance`, the refit analogue of `JackknifeCovariance` (`cluster_jackknife.py:443-503`),
    with `names`, `matrix`, `values (R, k)`, `failures` and `quadratic(gradient)`.
  - `replicate_estimates(estimates, rw, *, support_of)` (L) and `refit_estimates(estimates,
    refits, rw, *, support_of)` (R), the stamping of 3.4.
  - `replicate_summary_line`, `replicate_band_units`, `variance_operator(data)` (3.5), and the
    refusal constants of 1.2.
- Both modules join `tests/docs_map.py`: `data/replicates.py` in the data area,
  `inference/replicate.py` in the inference area.

### 3.2 The data layer

- `CausalData` (`src/cleverly/data/causal_data.py:328-431`) gains the field `replicates:
  ReplicateWeights | None = None`. `from_frame` (`:442-713`) and `from_arrays` (`:715-803`) take
  `replicates: ReplicateDesign | None`. `_build` (`:805-1000`) resolves it after
  `_prepare_weights` (`:909-915`) and sets `cluster` to the resolved groups: `id=` at `:916`, or
  the derived groups. `subset` (`:1610-1654`) carries `replicates.subset(idx)`. The module
  docstring (`:18-35`) changes as section 7 says.
- The longitudinal containers (`src/cleverly/longitudinal/data.py`, `panel.py`) get the same field
  and rules. PR 1 adds the field and the PR-2 interim refusal; PR 2 wires the engines.
- Designs (`src/cleverly/study.py`) gain `replicates: ReplicateDesign | None = None` on
  `PointTreatment` (fields at `:675-693`, passed at `:806-809`, checked against supplied data at
  `:871`), `LongitudinalTreatment` (`:1477`, `:1565`), `TimeToEvent` (`:1802`, `:1945`; the
  continuous branch adds it to the refused list at `:1863-1885`), `LongPanel` (`:2116`, `:2190`)
  and `TrialWithExternalData` (`:1120`; refused, F40).
- Folds: `psu_balanced_folds(groups, strata, n_folds, seed)` goes in
  `src/cleverly/learners/crossfit.py`, beside the cluster fold draw. It allocates groups
  cyclically within strata in a seeded order, with $V$ as in 1.1.
- **The `data.cluster` audit.** 71 sites read `data.cluster is not None` or `is None` (count
  verified by the review). The PR body lists each with one of:
  - *refusal, inherits*;
  - *fold draw, reads groups*;
  - *variance, replaced by stamping (3.4)*;
  - *diagnostic, cluster-robust on PSU groups*, which ignores strata and is conservative.

  The 20 out-of-builder calls to `influence_variance` and `influence_covariance` (9 files) are
  classified the same way (3.5).

### 3.3 Centre, df and reference

- **Centre.** `mse=True` for BRR, Fay, JK1, JKn and other. Krewski-Rao (2.12), Judkins p. 225,
  Fay (3.1), Rao (1994) (3.2) and (4.1) and Ash all centre at the full sample, and under (L) the
  full-sample value $t_0$ is the linearized statistic's own centre. `mse=False` for bootstrap.
  The non-MSE bootstrap is unbiased for 2.2's target, while the MSE form carries the factor
  $R/(R-1)$ (0.25% in SE at $R=200$). That matches `survey`'s default. A declared `mse=` wins.
- **df.**
  - If `degf=` is declared, it is the design df.
  - Else, if the replicates are row-adjusted, the declaration is refused (1.2).
  - Else, `replicate_df(rw, rows)` is the QR rank (`tol=1e-5`, as `degf.svyrep.design` l.
    2049-2056) of the $G\times R$ matrix of group multipliers, over the groups holding `rows`,
    minus 1. Uncalibrated multipliers are constant within a group, so this equals `survey`'s rank
    on rows. It equals $L$ for BRR, Fay, JKn and the $m_h=n_h-1$ bootstrap with $R\ge L$, and
    $J-1$ for JK1: Kolenikov's $n-L$ and Karim's PSUs minus strata. On a domain the rank runs
    over the domain's groups, as `cluster_reference_df` restricts to `rows`
    (`src/cleverly/inference/cluster.py:809-864`).

  The row-adjustment check is why calibration cannot inflate the df: the review's `calib_rank.py`
  shows the rank on group totals rises from 4 to 7 under recalibration, and the check refuses
  that case instead of reporting 7.
- **Bootstrap df.** The bootstrap arm's reference uses
  $\nu_{\rm eff}=\lfloor(1/\text{df}+1/(R-1))^{-1}\rfloor$. This is a Satterthwaite combination
  of the design df and the Monte Carlo df, a derivation (13.9 at df 15 and $R=200$; `size.py`).
- **Reference.** `reference_df` is the df at every df. This departs from the cluster rule's
  normal reference from 40 (`_inference_status.py:96-108`), on Karim's stated practice, and has
  the same limit. Setting `reference_df` routes the interval to the identity, log or transform
  scale with that df: `_range_scale`, `_mover_arms` and `_skew_reference` return `None` when it
  is set (`src/cleverly/inference/influence.py:1401-1480`). A df below 1 gives
  `"no_cluster_variance_plugin"`.

### 3.4 Stamping estimates

- `ParameterEstimate` (`influence.py:1073-1310`) gains `replicate: ReplicateVariance | None =
  None`. `variance_source` (`:1310-1326`) returns `"replicate"` first when it is set, and the
  `VarianceSource` literal gains `"replicate"`. The report dictionary (`:2093-2130`) adds
  `variance_source`, `replicate_route` and `replicate_df`.
- `make_estimate` (`influence.py:2752-2983`) gains a new keyword, `replicates: ReplicateWeights |
  None`.
  - In the `"centered"` branch (`:2946`) it computes `replicate_variance(ic, replicates)`, plus
    `node.node_variance` with a node supplement. It builds the record and sets `reference_df` to
    `replicate_df` over the curve's non-zero rows.
  - The keyword `refit=(RefitCovariance, gradient, failed)` gives the refit form. Its variance
    is `covariance.quadratic(gradient)`, as `jackknife=` gives the jackknife's (`:2861-2896`).
  - Any other covariance rule, or `policy`, `switched` or `jackknife` beside either form, raises
    the 1.2 refusal for that rule.
- `replicate_estimates` (L) rebuilds each estimate that supplies inference through
  `make_estimate(..., replicates=rw)`. It first maps the cluster-count statuses
  (`"few_cluster_plugin"`, `"few_cluster_estimand_plugin"`, `"no_cluster_variance_plugin"`,
  `_inference_status.py:89-91`) to `"influence_curve"`, because they speak of a variance no
  longer reported. Every parameter status is kept.
- `refit_estimates` (R) is `jackknife_estimates` (`cluster_jackknife.py:546-620`) with the
  replicate constants. `TMLE._replicate_refit` mirrors `TMLE._jackknife` (`tmle.py:3996-4080`).
  It refits on `data.with_replicate_weights(r)` (new: weights $w_{ri}$, normalized; `replicates`
  dropped; rows and `cluster` kept), under the full fit's seed, with `refitter.replicate_variance
  = "linearized"`, `simultaneous=False` and `n_jobs=1`, through `map_parallel`. A replicate that
  raises, or whose estimate `refit_withheld` (`cluster_jackknife.py:521-543`) flags, gives
  `"replicate_refit_plugin"`.
- **The new status** `"replicate_refit_plugin"` joins `InferenceStatus` and `PARAMETER_STATUSES`
  (`_inference_status.py:75-95`) and gets a `StatusRecord`: interval withheld, plain reason "A
  refit under replicate weight column {col} raised or withheld this estimate, so its refitted
  replicate variance is undefined. The point estimate stands." It carries the experimental
  label. `tests/unit/test_inference_status_registry.py` pins the two lists.
- **Where it runs.**
  - Point: `TMLE._fit_single` calls the stamping after `_combine_repeats`, where the jackknife
    runs (`tmle.py:3793-3801`).
  - (L) on repeated splits: the stamping runs per split inside the repeat loop, so the median rule
    reads each split's replicate variance. `median_estimates` (`influence.py:3133-3283`; its
    constructor at `:3262-3283`) and `restamp_parameter_statuses` carry `replicate=parts[0].replicate`,
    since every split shares one design object.
  - The other direct `ParameterEstimate(...)` constructors carry the field the same way:
    `tmle.py:8916`, `_strata.py:910` and `atmle_result.py:1069`, the last unreachable because F40
    refuses, but kept consistent.
  - The EP, CTMLE and DR-TMLE builders, `estimators/dose_response.py` and `effect_curves.py`
    (`:2002`) call the (L) stamping where they finish.
- **Derived estimates.** `shared_replicates(estimates, names)` sits in `inference/results.py`
  beside `shared_jackknife` (`:301-343`).
  - It returns the one shared design.
  - It raises `inference_gap` with "the selected estimates mix a replicate variance with another
    variance" when only some estimates carry one.
  - `estimate_covariance` (`:405-454`) returns `replicate_covariance` under (L), and the refit
    quadratic forms under (R), as the jackknife's (`:439-449`).
  - `smooth_contrast` (`:458-532`) and the transform route (`:667-673`) pass `replicates=` under
    (L), and stack the refit gradient under (R) as `_reported_stack` does for the jackknife
    (`:345-388`).
- **Summary** (`estimators/_point_summary.py:946`, `:1095`). The (L) line reads: "Variance:
  replicate weights, BRR with 32 replicates (full-sample centring), design df 31; each standard
  error replicates the estimate's influence curve under every replicate weight column;
  intervals use t(31)." The (R) line reads: "… from 32 refits, one per replicate weight column,
  each refitting every model; …"
- **Support key** (`src/cleverly/_support.py`).
  - `_with_dependence` (`:553-555`) returns `dependence="replicate"` when
    `data.replicates is not None` and the fit's smallest per-estimate df is at least
    `REPLICATE_DF_FLOOR` (new in `_inference_status.py`: 15 when S1 passes at df 15, else 31).
    Otherwise it returns `"replicate_below_floor"`.
  - Options (point `:1259-1272`, longitudinal `:1530-1548`) add `("replicate_type", type)` and
    `("replicate_variance", route)`.
  - Qualifiers add `unbalanced_psu_folds` when a cross-fitted replicate fit declares no
    `strata=` on a stratified type, or draws $V>\min_hn_h$.
  - The four readers of the dependence tier (review F11), each with a test in T17:
    - `_adaptive_qualifiers` (`:838-850`) keeps `dependence == "t"`, so the X54 (h)
      `adaptive_nuisance` qualifier does not attach to replicate fits. The replicate rows name
      their learner classes directly: S1 config B registers the adaptive Super Learner.
    - The shown-reason builder (`:1965-1975`) maps `replicate_below_floor` to a new sentence:
      "This fit's design has {df} degrees of freedom, below the {floor} the registered replicate
      study measures."
    - `:2025-2032` (`ADAPTIVE_NUISANCE` reason) keeps `!= "t"` and returns `None`.
    - `_fit_outcome` (`:2288-2293`) reads `dependence != "iid"` as clusters known, which is
      right for replicate fits.
  - `SupportKey`'s docstring (`:319-380`) lists the new values.
- **`Inference`** (`src/cleverly/methods.py:948-990`) and the engine signatures (`tmle.py:1297-1311`,
  `longitudinal/estimator.py:5627`, `:10000-10116`) gain `replicate_variance: Literal["linearized",
  "refit"] = "linearized"`. The `__post_init__` checks add the two-variance refusals beside the
  jackknife's (`methods.py:976-990`; `tmle.py:1653-1701`).

### 3.5 Bands, sensitivity and the remaining readers

- **Bands** (`inference/multiplier.py`, `simultaneous_bands` at `:735-`). Under (L), the
  multiplier process is $Z=B^\top\xi$ with $\xi\sim N(0,I_R)$ over the $R$ rows of
  `replicate_band_units`, where $B_r=\sqrt{\text{scale}\cdot\text{rscale}_r}(t_r-c)$ and
  $B^\top B=\hat\Sigma_{\text{rep}}$. $Z$ is then Gaussian with covariance $\hat\Sigma_{\text{rep}}$,
  which the basis requires: the $k$-vector is asymptotically normal with that covariance
  (2.4 row 3, on a fixed-dimension stack). `multiplier_kind` is not read under replicates,
  because Rademacher or Mammen signs over $R$ rows are not Gaussian, and the summary says so.
  `band_reference="t"` reads each estimate's df. Under (R) the band draws
  $Z\sim N(0,\hat\Sigma_{\text{refit}})$ through a Cholesky factor, with a pseudo-inverse
  square root for a rank-deficient matrix.
- **Sensitivity readers.** The omitted-variable limits (`sensitivity/omitted_variable.py:1218`,
  `:2101-2111`), the marginal-bound limits (`sensitivity/marginal.py:478`, `:1067`), the tilt and
  tipping computations (`sensitivity/_tilt_targeting.py:783`, `_mechanism_stack.py:845`,
  `_outcome_moments.py:71`) and the truncation curve read `variance_operator(data)`. It has
  `.variance(ic)`, `.covariance(ics)` and `.reference_df(rows)`, and dispatches to the
  replicate (L) or the cluster form. Under (R), each of those limits is refused with the
  jackknife's refusals adapted: `JACKKNIFE_TRUNCATION_REFUSAL` (`cluster_jackknife.py:186-197`)
  and the omitted-variable and marginal ones (`omitted_variable.py:2101`, `marginal.py:478`).
  Each would need a refit per replicate at every point, and the alternative they name is
  `replicate_variance='linearized'`.

### 3.6 PR 2 wiring

- `LTMLE`, `SDR` and `IPSI` (`longitudinal/estimator.py`): (L) where the jackknife is applied
  (`:5985`, `:6762`, `:7150`, `:7490`); (R) for LTMLE through the jackknife's refit path
  (`:5848-6010`), with the replicate weights in place of deletion. SDR and IPSI refuse (R) with
  `SDR_JACKKNIFE_CONSTRUCTION` and `IPSI_JACKKNIFE_CONSTRUCTION` (`:5860`).
- The binned survival results (`LongitudinalResult`) and the boundary-node supplement
  composition (3.4).
- The longitudinal support key (`_support.py:1530-1555`).
- The inherited refusals of 1.2, each pinned in T14.

## 4. Tests (fast tier)

New file `tests/unit/test_replicate_weights.py`, unless a row names another. Every "must fail"
mutation is a parametrized test that monkeypatches the named constant or line and asserts that the
identity breaks by more than `MUTATION_FLOOR = 1e-6` relative (never `atol=0`).

| # | witness | pins | mutation control |
| --- | --- | --- | --- |
| T1 | hand-computed `svrVar` on a fixed $6\times5$ multiplier matrix and a fixed curve, for each type and both `mse` values | the constants of 1.1; the non-MSE centre over positive rscales | drop Fay's $(1-\rho)^{-2}$; JK1 scale to 1; bootstrap $1/(R-1)\to1/R$; non-MSE centre over all replicates when one rscale is 0 |
| T2 | the linear identity: $L=4$ strata, 2 PSUs each, unequal PSU masses, a mean-zero curve with non-zero stratum means. BRR (columns 2..5 of `hadamard(8)`), Fay($\rho=0.5$), JKn, and JKn non-MSE each equal $\sum_h(T_{h1}-T_{h2})^2/n^2$ to `rtol=1e-12` (`checks/identity.py`'s construction) | the operator is Kolenikov (1) and Karim (3) | Fay with BRR constants (×1/4); JKn without rscales (×2); multiplier on normalized full weights against raw replicate weights |
| T2b | the centring dependence: the same design with the curve shifted by a constant gives the BRR value `identity.py` prints (0.0221074 against 0.0227416), and the stamping's $|t_0|$ check flags it | 2.2's stated assumption | remove the check: the shifted curve must still warn |
| T3 | JK1 on $J=7$ PSUs equals `influence_variance(ic, psu)` (`cluster.py:135-165`) exactly, for a mean-zero curve and for one whose sum is not 0 | agreement with the cluster IC variance | centre at 0 instead of $t_0$ (fails for the nonzero-sum curve) |
| T4 | bootstrap: all $2^4$ half-samples of a 4-stratum design as replicates. MSE gives $\frac{R}{R-1}\times$ T2's value; the default (non-MSE) gives T2's value times $\frac{R}{R-1}$ when centred at the enumeration mean, which equals 0 there | the expectation identity and the bootstrap default | default `mse=True` for bootstrap; `bootstrap_average` ignored at $K=2$ |
| T5 | a positive replicate weight where $w_i=0$ refuses | the zero-mass guard | skip the guard: a finite variance must not come back |
| T6 | `combined=False` with $m$ equals `combined=True` with $mw$; scaling the weights and every column by 7.3 changes nothing | multiplier recovery; scale invariance | read multipliers as analysis weights |
| T7 | df: BRR $L=4$, $R=8$ gives 4; Fay gives 4; JKn gives $L$; JK1 gives $J-1$; bootstrap $R=50$ gives 4 and its arm $\nu_{\rm eff}$ = floor(1/(1/4+1/49)); a domain on 2 strata gives 2; `degf=3` caps. **Calibrated:** BRR on $L=4$ with all 16 rows of `hadamard(16)` ($R=16>L+1$), each replicate post-stratified (`checks/calib_rank.py`'s construction): the declaration refuses without `degf=` and gives 4 with `degf=4` | 3.3 and 1.2's row-adjustment refusal | skip `row_adjusted`: the rank on group totals exceeds 4, and the test must see the refusal, not a number |
| T8 | groups: `derive_groups` recovers every PSU for BRR, JKn and bootstrap (zero pattern) and for Fay ($m>1$ pattern); zero-weight rows are singletons | 1.1, *Groups* | pool every never-zeroed row into one group |
| T8b | **JK2-shaped columns** declared JKn with `strata=` (`checks/jk2.py`: one replicate per stratum) refuse rscale derivation; with `rscales=1` the variance equals Karim eq. (3) (`jk2.py`: ratio 1.0) | F2's rscale case | derive $(n_h-1)/n_h$ anyway: the variance halves (`jk2.py`: 0.5), so the refusal must fire |
| T8c | **certainty stratum** (one stratum never zeroed) without `id=` refuses; with `id=` it resolves, and `check_groups` does not refuse the correct `id=` | F2's never-zeroed case | compare `id=` across the empty pattern too: the correct `id=` would be refused |
| T8d | an `id=` finer than the PSU refuses; a coarser one passes | the split check | allow the finer `id=` |
| T9 | `psu_balanced_folds` with $n_h=2$ and `n_folds=5` gives $V=2$, one PSU per stratum per fold; $n_h=3$ gives $V=3$; `unbalanced_psu_folds` attaches when $V>\min_hn_h$ or `strata=` is absent | Karim (C2) | allocate without strata |
| T10 | end to end, `TMLE` ATE on a small clustered frame whose replicates are the JK1 deletions of each PSU: the (L) SE equals the `id=` cluster-IC SE to `rtol=1e-10`; the point estimate is unchanged bit for bit; `variance_source == "replicate"`, `reference_df == J-1`, `interval_scale == "identity"` | the stamping reads the estimate's own curve | stamp `ey1`'s curve onto `ate` |
| T11 | `contrast(ey1 - ey0)` (L) variance equals `ate`'s; `covariance()` equals $\lambda^\top\hat\Sigma\lambda$; $B^\top B=\hat\Sigma_{\text{rep}}$ exactly; an `rr` estimate's variance is its log-curve's; the band's critical value with Gaussian $\xi$ matches a direct `multivariate_normal` max-t quantile to Monte Carlo tolerance | linearity, the delta method, the band | the ratio route uses the level curve; Rademacher $\xi$ at $R=4$ gives a visibly different quantile (asserted) |
| T12 | `subset(rows)` keeps the replicate rows, and a domain estimate's variance equals the replicate variance of the zero-padded curve; repeated indices refuse | domains; the bootstrap refusal | drop the replicate subset |
| T13 | statuses: a replicate fit with 8 PSU groups takes no `few_cluster_plugin`; a constant arm cell keeps its status; a guarded DR-TMLE with an estimated mechanism takes `reduced_regression_plugin`, and with a declared one shows an interval; no sweep kind of 6.2 raises the $t_0$ warning | 3.4, 2.5 | map every status to `influence_curve` |
| T14 | every refusal of 1.2 (both tables) by text, code and roadmap, including the inherited X6, X62, X51 and F40 rows and the interim X2 row | the refusal surface | none |
| T15 | the defaults and a fit without `replicates=` replay byte for byte (the A/B replay of `docs/architecture-invariants.md` "Option defaults keep the shipped code path") | defaults keep the shipped path | none |
| T16 | `result.save()` / `cleverly.load()` round-trips a replicate fit with both routes' records | serialization | none |
| T17 | **repeats** (review F6): on a `repeats=2` (L) fit, every estimate keeps `replicate`; `contrast`, `covariance` and the band use the replicate operator, so the contrast's variance differs from the cluster-IC one by the witness's design ratio | the median rule carries the record | drop `replicate` in `median_estimates`: the contrast must raise the mix refusal or move, and the test asserts it does not silently fall back |
| T18 | (R) end to end: JK1 refit replicates on an in-sample GLM TMLE equal X54's `cluster_variance="jackknife"` refits on the same frame to `rtol=1e-10` (the same refits, with weight $J/(J-1)$ against deletion, a scale the fit normalizes away), and the variances agree after the constants; a BRR refit on a frame where one replicate separates the logistic fit takes `replicate_refit_plugin` | 2.3's reduction to X54; the failure path | drop failed replicates as `svrVar` does: the status must still be withheld |
| T19 | (R) refusals: a non-parametric learner, `cross_fit=True`, SDR, IPSI, DR-TMLE, EP and a continuous treatment each refuse with the 1.2 texts | the learner and construction rules | none |
| T20 | the four support-key readers of 3.4 on a `"replicate"` and a `"replicate_below_floor"` key | review F11 | none |

The capability sweep and plot-matrix tests of 6.2 are also fast tier.

## 5. Studies

Both studies are `publication_policy="gated"`, run through the declared-run harness, and draw
from `stream_seed(STUDY, "property", cell, replicate)`. Pilots use the `"pilot"` stream, and the
seeds are distinct per cell. The variance controls are paired arms on the same draws, following
`clustered-few-cluster-tmle` and the X54 floor studies (`iid_t_control`,
`tests/studies/evidence/property_verdicts.py:2146-2190`). The bias control has its own cell and
stream.

### 5.1 S1 `replicate-weight-tmle` (PR 1, gates PR 1)

**Law** (`tests/studies/replicate_weight_laws.py`). The first stage is super-population and with
replacement (2.1).
- **Strata.** $h=1..L$, with equal population shares and a stratum score $Z_h$ equally spaced on
  $[-1.5,1.5]$.
- **PSUs.** Each sampled PSU is a fresh draw: $c\sim N(0,\sigma_c^2)$ and $M=200$ units with
  $W_1=c+e_1$, $e_1\sim N(0,1)$; $W_2\sim N(0,1)$; $W_3\sim\text{Bern}(0.5)$.
- **Treatment.** $\operatorname{logit}P(A=1)=-0.2+0.5W_1-0.4W_2+0.3W_3+0.3Z_h$.
- **Outcome.** $Y=2Z_h+(\tau_0+\alpha Z_h+\beta W_1)A+W_1+0.5W_2+0.5W_3+\varepsilon$, with
  $\varepsilon\sim N(0,1)$.
- **Within-PSU sampling.** $m=20$ units are drawn with replacement with probability
  $\propto\exp(\gamma W_1)$, normalized within the PSU, and weighted
  $w_i=\frac12\cdot\frac1{m\,p_i}$.

**The learners' covariates are $(W_1,W_2,W_3,Z_h)$.** $Z_h$ is a recorded stratum score and an
adjustment column, so both nuisances are correctly specified in config A and selection on $W_1$
leaves the conditional laws unchanged. The truth is $\Psi=\tau_0+\alpha\bar Z=\tau_0=1$ exactly.

**Pilot levers and targets (review F7).** The levers are $(\alpha,\sigma_c,\gamma)$. $\beta=1$
is fixed (P varies it, below), and the PSU random effect and $\kappa$ of rev 1 are dropped:
neither moved the curve's PSU dependence (`checks/law_grid.py`). The plan-time grid
(`rows/X2/checks/grid2.py`, oracle curves, $L=31$, 200 draws) sets the starting values
**$\alpha=2.0$, $\sigma_c=1.2$, $\gamma=0.8$**:

| $(\alpha,\sigma_c)$ | IID/stratified SE | cluster/stratified SE |
| --- | --- | --- |
| (2.0, 1.2) | 0.693 | 1.559 |
| (2.5, 1.5) | 0.677 | 1.617 |

The targets, recomputed by the design test from the pilot before the declaration commit, are:
- IID/BRR SE ratio at most 0.72;
- cluster/BRR SE ratio at least 1.15;
- unweighted bias/SD at least 1.5 at $L=31$.

**Replicates** (`tests/studies/replicate_weight_designs.py`, test code).
- BRR uses columns $2..L+1$ of `scipy.linalg.hadamard(R)`, with $R=L+1$ a power of 2 (16, 32,
  64).
- Fay uses $\rho=0.5$ on the same matrix.
- JKn has $R=2L$, with rscales derived from `strata=`.
- The Rao-Wu bootstrap has $m_h=n_h-1$ and $R=200$.
- JK1 has $R=J$.

**Configurations.**
- **A**: in sample, `LinearRegression()` with `outcome_by_arm=True`, and
  `LogisticRegression(max_iter=1000)`. Both are correct.
- **A-mis**: as A, but the outcome learner omits $W_1$. A test-side declared-parametric class,
  `ColumnSubsetLinear` with `cleverly_learner_family = "parametric"`, keeps it inside (R)'s
  learner rule. The treatment learner stays correct.
- **B**: cross-fitted with PSU-balanced folds, `strata=` declared, `n_folds=5`, which gives
  $V=n_h$. The outcome learner is `SuperLearner([LinearRegression(),
  HistGradientBoostingRegressor(max_depth=2, max_iter=50)])` per arm, the treatment learner is
  logistic, and `q_bounds` is declared from the law (the 1e-7 quantile of $|Y|$, computed in the
  design test).

**Cells** ($m=20$ units per PSU).

| cell | design | n | df | config | positive arms | R |
| --- | --- | --- | --- | --- | --- | --- |
| A15, A31, A63 | $L=15,31,63$, $n_h=2$ | 600, 1,240, 2,520 | 15, 31, 63 | A | (L) BRR, Fay, JKn, bootstrap; (R) BRR, Fay, JKn | 5,600 |
| A31m | as A31 | 1,240 | 31 | A-mis | (R) BRR, Fay, JKn | 5,600 |
| B15, B31, B63 | as A | same | same | B ($V=2$) | (L) BRR, Fay, JKn, bootstrap | 5,600 |
| S3 | $L=10$, $n_h=3$ | 600 | 20 | B ($V=3$) | (L) JKn (rscales 2/3), bootstrap ($m_h=2$) | 5,600 |
| U | one stratum, $J=31$ PSUs, $Z$ drawn per PSU | 620 | 30 | B ($V=5$, unstratified, so balanced) | (L) JK1, bootstrap ($m=J-1$) | 5,600 |
| P | as B31, with full weights post-stratified to the known population shares (1/3 each) of the tertiles of $W_1$, and BRR re-post-stratified within every replicate (Rao 1994 Sec. 3); `weights_estimated=True`, `degf=31` | 1,240 | 31 | B | (L) BRR | 5,600 |
| R0 (reporting) | as B31, no `strata=`, $V=5$ (`unbalanced_psu_folds`) | 1,240 | 31 | B | (L) BRR, JKn | 3,200 |
| UW (control) | as A31, own stream | 1,240 | — | A without weights | — | 2,000 |

**Paired arms (controls and witnesses).**

| arm | on | failure it targets | rule |
| --- | --- | --- | --- |
| `iid_control`: the same point with the IID curve variance | A31, B31 | the law has PSU dependence an IID variance misses | paired IID/(L)-BRR SE ratio, 99% upper end $<0.80$ (`FEW_CLUSTER_IID_CONTROL_CEILING`) |
| `cluster_ic_witness`: the same point with the `id=` cluster-IC variance | A31, B31 | the replicate variance credits stratification and is not the cluster IC relabelled | paired cluster/(L)-BRR SE ratio, 99% lower end $\ge1.05$ |
| `fay_with_brr_constants` (mutation) | A31, B31 | a dropped scale constant | SE ratio 99% upper end $<0.80$ (expected 0.5) |
| `jkn_with_jk1_constants` (mutation) | A31, B31 | wrong rscales | SE ratio 99% lower end $>1.20$ (expected about $\sqrt2$) |
| `p_not_recalibrated`: the full-sample post-stratified weights times the uncalibrated BRR multipliers, with no recalibration | P | the replicates' recalibration is what the calibrated variance reads | SE ratio 99% lower end $>1.20$ (plan-time oracle check, `rows/X2/checks/pcell.py`: recalibrated SE/SD 0.988, not-recalibrated/recalibrated 1.627 at $\beta=1$, 150 draws) |
| `linearized_under_misspecification`: (L) BRR | A31m | where (R)'s nuisance term matters | **reported**: the paired (L)/(R) SE ratio. The gated claim is (R)'s calibration |

UW: an unweighted TMLE on its own draws must be biased, with the 99% lower end of |bias|/SD at
least 0.5.

**Gates on every positive arm.**
- **G0**: the SE-ratio 99% bootstrap interval inside $[0.93,1.07]$.
- **G1**: the exact 99% lower end of all-draw coverage at t(df) at least 0.90, with lost draws
  and withheld refits as misses.
- **G2**: bias inside 0.25 empirical SD.

**Reported:** coverage against $(0.92,0.98)$, normal-reference coverage, mean df, the
$(\text{ey}_0,\text{ey}_1,\text{ate})$ band's simultaneous coverage, the withheld-refit share by
type (the share of BRR half-samples that separate), and R0's coverage. The design test checks
that each arm's df equals its declared df.

**Sizing** (`rows/X2/size.py`; the design test `tests/unit/test_replicate_weight_design.py`
recomputes it from the pilot). Under a calibrated variance at $\nu$ df the SE ratio centres at
$c_4(\nu)$. Its SD is $\sqrt{((\kappa-1)/4+1/(2\nu)+mc)/R}$, with kurtosis $\kappa=3.5$ until
the pilot measures it and $mc=1/(2R_{\rm boot})$ on a bootstrap arm. A bootstrap arm reads
$\nu_{\rm eff}$ (13.9, 18.2, 26.1, 26.8 and 47.9 at df 15, 20, 30, 31 and 63). Arms of one cell
share the draws, so the family counts the ten gated cells and takes each cell's worst arm. At
R = 5,600:

| cell | pass probability |
| --- | --- |
| A15, B15 | 0.987 |
| A31, B31 | 0.999 |
| A63, B63 | 0.9998 |
| A31m | 0.9993 |
| S3 | 0.996 |
| U | 0.999 |
| P | 0.9993 |
| **family of ten** | **0.965** |

The family is 0.944 at R = 5,200. At kurtosis 4 it is 0.899 at R = 5,600 and 0.932 at R = 6,000.
The design test therefore steps R by 400 from 5,600, with a cap of 8,000, until the pilot's
family reaches 0.95. Every cell is at least 0.90 at the declared R.

G1 passes with probability above 0.9999 at coverage 0.93. **Control power** (`size.py`): the IID
control at 0.69, the cluster witness at 1.5, the two mutations and `p_not_recalibrated` at 1.6
each pass with probability above 0.999. The design test recomputes each from the pilot and
requires at least 0.95.

**Comparator.** R `survey` 4.5 (CRAN, mirror commit pinned at the first run) runs locally in a
later, non-blocking PR. For the first 200 draws of each positive cell, the study writes:
- for (L): $z_i=\mathrm{IC}_i/(n\,w_i)$, the weights and the declaration, compared through
  `svytotal(~z, svrepdesign(...))` and `degf()`;
- for (R): the replicate estimates $\hat\theta_r$, compared through `svrVar(thetas, scale,
  rscales, mse=, coef=)`.

Both comparisons require the SE to `rtol=1e-10` and the df exactly. They make the variance
arithmetic comparator-backed, not the coverage claim. Until the comparator runs,
`pending_reference=` and `pending_reason=` are set.

**Declared red-cell reading.** A red G0 row is a finite-sample red only when all three hold:
- the 99% interval of its SE ratio contains $c_4(\nu)$, at the arm's $\nu$ or $\nu_{\rm eff}$;
- its coverage is consistent with 0.95;
- the diagnosis finds no defect.

It then goes to `reporting` with an owner row. A red control, or any other red row, is a defect
suspect. A red df-15 row with green df-31 and df-63 rows sets `REPLICATE_DF_FLOOR` to 31, a
declared outcome with no rerun. A red (R) arm with green (L) arms on the same cell, and no
defect, withdraws that type's (R) row and keeps the route experimental for it.

**Budget.** Measured on this 4-vCPU machine, single-threaded, 2026-11-29: a config-B fit takes
8.8 to 9.5 s at n = 600 to 2,520, counted as 10 s, and an in-sample GLM fit 0.01 to 0.05 s,
counted as 0.1 s for a refit and 0.3 s for a full fit. $V=2$ makes config B cheaper than
measured; the budget keeps the 5-fold figure.

| item | count | cost |
| --- | --- | --- |
| config B | 6 cells × 5,600 + R0 3,200 = 36,800 fits × 10 s | 102 CPU-h |
| config A full fits | 4 × 5,600 + UW 2,000 at 0.3 s | 2 CPU-h |
| (R) refits | 5,600 × (62 + 126 + 254 + 126) = 3.18M × 0.1 s | 88 CPU-h |
| pilot (400 draws per cell, with refits) | | 15 CPU-h |
| 25% margin | | |
| **total** | | **about 260 CPU-h** |

Placement follows `guide/studies.md` "Where a study runs" at brief time. The refit cells shard by
cell and by type.

### 5.2 S2 `replicate-weight-ltmle` (PR 2, gates PR 2)

**Law (review F8).** S1's PSU and stratum structure at $L=31$, with two binary nodes and every
variable binary, so that saturated GLMs are correct by construction:
- Baseline $W\in\{0,1\}$, a PSU-level binary covariate $V$ (one draw per PSU, $P=0.5$), and the
  stratum-group indicator $S=1\{h>L/2\}$.
- $A_1$, then $L_1$, then $A_2$, then $Y$. Each node is logistic in the full observed history,
  including $V$ and $S$, with interaction terms.
- The PSU dependence enters only through $V$ and $S$, which every nuisance reads. So there is no
  unobserved PSU effect, and each sequential regression is a saturated logistic regression over
  binary cells.
- Unit selection within a PSU depends on $W$ (with probability $\propto e^{\gamma W}$).

The target is the always-treat versus never-treat contrast. Its truth comes from exact
enumeration over the binary cells, computed in the design test.

**Fit.** In sample, with saturated logistic regressions (a test-side declared-parametric class
over the interaction design) for every node, so both variances apply.

**Arms.** Positive: (L) BRR, (L) JKn, (R) BRR, (R) JKn. Controls: `iid_control` and
`cluster_ic_witness`, as in S1. The pilot reads the paired cluster-IC SE ratio and the
IID/stratified ratio before the declaration, so that a red G0 can be read.

**Sizing.** R = 5,600. The G0 pass probability is 0.9993 per arm at df 31 (`size.py`), and the
four correlated arms give a family probability above 0.997.

**Budget.** An in-sample saturated LTMLE fit is assumed at 0.3 s, until the smoke measures it.
5,600 × (1 + 32 + 62) fits × 0.3 s ≈ 44 CPU-h, plus a 3 CPU-h pilot and a 25% margin, comes to
**about 60 CPU-h**.

**Comparator.** As S1.

### 5.3 What the studies do not cover

The following take the experimental label (no registered row), and their evidence pages say so:
- binary-outcome point targets near the boundary, ratios, survival curves, IPSI, SDR, MSMs, and
  DR-TMLE with a declared mechanism;
- `"other"` designs, calibrated JKn, (R) on the bootstrap, and cross-fitting with $V>n_h$.

## 6. Plots and assessment

### 6.1 Operations

"Supported" means the operation runs on a replicate fit and reads the replicate variance where it
reads a variance. Its test is the capability-sweep row of the kind in 6.2, or the plot-matrix
cell.

| operation | (L) | (R) | reason / test |
| --- | --- | --- | --- |
| `plotting.forest` | supported | supported | reads `ci`; plot-matrix families `point_tmle_replicate`, `point_tmle_replicate_refit`, `ltmle_replicate` |
| `plotting.curve` | supported (PR 2) | supported (PR 2) | `ltmle_replicate` |
| `plotting.influence` | unchanged | unchanged | draws the stored curve, which neither route changes |
| `plotting.overlap`, `balance`, `learners`, `calibration` | unchanged | unchanged | read nuisance fits and full-sample weights |
| `plotting.weights` | unchanged | unchanged | draws the full-sample weights; the replicate columns are a variance device, not the tilt |
| `plotting.repeats` | supported | — ((R) needs `repeats=1`) | sweep kind `replicate_brr_repeats` |
| `plotting.bootstrap` | refuses, as today | refuses | no bootstrap replicates (`n_bootstrap` refused) |
| `plotting.sensitivity`, `confounding`, `targeting`, `zipper` | take other objects; supported where the producing operation is | | — |
| `refute`: `placebo`, `random_common_cause`, `negative_control_outcome`, `dummy_outcome`, `simulated_outcome`, `plasmode`; longitudinal `future_treatment` (`validation/refute.py:851-862`) | supported | supported | refit on the same rows, carrying the design and the route (the refit route then refits per replicate inside each refutation refit; the sweep row runs it on the 12-replicate sweep frame) |
| `refute`: `subset` | supported | supported | the domain subset carries the replicate rows (T12) |
| `refute`: `bootstrap_stability`, `bootstrap_measurement_error` | refused, `invalid_declaration` (1.2) | refused | `test_replicate_weights.py::test_bootstrap_refutations_refuse` |
| `nuisance_models`, `score_equations`, `support`, `positivity_report`, `balance_time` | unchanged | unchanged | diagnostics of the nuisance fits and the propensity distribution; any cluster-robust diagnostic SE reads the PSU groups (conservative) |
| `evalue` | supported | supported | reads the interval |
| omitted-variable `elements`, `omitted_confounding`, `robustness_value`, `contour`, `benchmark`; the learned-rule bound | supported: the points are unchanged and the limits read `variance_operator` | points supported; limits refused (`inference_gap`, F28, the jackknife's omitted-variable refusal adapted, 3.5) | sweep kinds |
| `marginal_bounds` | supported where it runs today | limits refused (`marginal.py:478` adapted, F28) | sweep kinds |
| `truncation_curve` | supported: each re-targeted point through the operator | refused (`JACKKNIFE_TRUNCATION_REFUSAL` adapted, F28) | sweep kinds |
| `missingness` (tilt), `tipping_gamma` | supported | refused (same reason, F28) | `replicate_jkn_missing` |
| `corrections` (DR-TMLE) | unchanged | — | reads correction terms |
| simulated confounding, `variable_importance` | supported | supported | refits carry the design; `variable_importance` refuses withheld rows at entry, as today |
| `simultaneous_bands` | supported (Gaussian, 3.5) | supported (Gaussian over the refit covariance) | T11 |
| `run_bootstrap` | refused (1.2) | refused | T14 |

The `inference_gap` refusals under (R) name F28, as the jackknife's refusals do
(`cluster_jackknife.py:186-197`): F28 is the item that owns refit variances for these
operations. The only `implementation_gap` refusals are the inherited ones (X6, X62, X51, F40) and
the interim PR-1 refusal (X2), which PR 2 removes.

### 6.2 Capability sweep and plot matrix

`tests/unit/_capability_sweep_support.py` `KINDS` (`:3199-`) gains:

| kind | fit | rows (`:3160-3173`) |
| --- | --- | --- |
| `replicate_brr` | point TMLE ATE, BRR, in sample, GLM, (L) | `marginal_bounds`, `*_ARM` |
| `replicate_brr_refit` | the same with `replicate_variance="refit"` | `*_READ`, `refute`, `evalue`; the refused rows listed as refusals |
| `replicate_fay_crossfit` | Fay, derived groups, cross-fitted, `strata=` | `marginal_bounds`, `*_ARM` |
| `replicate_jkn_missing` | JKn, missing outcome, target `strata=` | `marginal_bounds`, `*_LIVE`, `*_TILT`, `*_BOUND` |
| `replicate_brr_repeats` | BRR, `repeats=2` | `*_READ` plus the contrast and band rows (T17) |
| `replicate_drtmle_known` | DR-TMLE, declared mechanism, BRR | `marginal_bounds`, `*_LIVE`, `corrections` |
| `replicate_ltmle_jk1` (PR 2) | LTMLE, JK1, (L) | `*_READ`, `*_POINT` |
| `replicate_ltmle_refit` (PR 2) | LTMLE, BRR, (R) | `*_READ`, `refute` |
| `replicate_survival_brr` (PR 2) | binned `TimeToEvent`, BRR | `*_READ`, `*_POINT` |

`tests/unit/test_plotting_result_matrix.py` `FAMILIES` (`:419-`) gains `point_tmle_replicate`,
`point_tmle_replicate_refit` and, in PR 2, `ltmle_replicate`, each with one `EXPECTED` entry per
plot as in 6.1.

### 6.3 What the row adds

- **Result classes:** none. **Fitted methods:** none.
- **Public objects:** `cleverly.ReplicateDesign`, `ParameterEstimate.replicate`
  (`ReplicateVariance`), and `Inference.replicate_variance` with the engine keyword.
- **Engines, target families, estimands:** none new.
- **`variance_source` value:** `"replicate"`. **Inference status:** `"replicate_refit_plugin"`.
- **Support-key values:**
  - `dependence` ∈ {`"replicate"`, `"replicate_below_floor"`};
  - options `("replicate_type", "BRR" | "Fay" | "JK1" | "JKn" | "bootstrap" | "other")` and
    `("replicate_variance", "linearized" | "refit")`;
  - qualifier `unbalanced_psu_folds`.
- **Support rows** (`src/cleverly/_support_rows.py`), registered by S1 for the point TMLE ATE
  with weighting `"fixed"` and dependence `"replicate"`:
  - (L), `in_sample`, GLM learners: BRR, Fay, JKn, bootstrap;
  - (L), `stacked` with the adaptive Super Learner: BRR, Fay, JKn, bootstrap, JK1;
  - (L), `"estimated"` weighting: BRR, stacked (cell P);
  - (R), `in_sample`, GLM learners: BRR, Fay, JKn.

  S2 registers LTMLE, in sample, GLM: (L) BRR and JKn, and (R) BRR and JKn. Every other
  composition reads experimental.

## 7. Docs

| page | change |
| --- | --- |
| `src/cleverly/data/weighting.py` docstring (`:202-203`, `:251-252`, `:262-267`) | replace "Rejected" with the replicate contract: the estimand is unchanged; both routes; 2.4's claim table in brief |
| `src/cleverly/data/causal_data.py:18-35` | the `replicates=` row |
| new `docs/technical-reference/replicate-weights.md` | the method page: 2.1-2.5, constants, groups, centring, df and the row-adjustment rule, folds and (C2), when to choose (R), refusals, (C4) |
| `docs/technical-reference/inference.md` | a "Replicate weights" section after "Cluster jackknife" (`:711`); the band paragraph; the new status in "Inference status" (`:301`) |
| `docs/technical-reference/point-treatment-tmle.md` "Weights, strata and clusters" and `longitudinal-tmle.md` | the replicate paragraph and links |
| `docs/user-guide/settings.md` | `Inference.replicate_variance`, beside `cluster_variance` |
| `docs/user-guide/data-design.md` "Observation weights are not estimand weights" (`:430-`) | a "Replicate-weight designs" subsection with a NHANES-style example (BRR, `id=` pseudo-PSU, `strata=`, declared `degf=`) |
| the API reference | `cleverly.ReplicateDesign` |
| `docs/technical-reference/scope-and-refusals.md:170` | replace the row with 1.2's rows; add `replicates` to the X6 (`study.py` continuous), X62, X51 and F40 rows (`:330`, `:848`) |
| `docs/technical-reference/method-evidence/replicate-weight-tmle.md`, and `replicate-weight-ltmle.md` (PR 2) | the evidence pages, quoting `tests/studies/evidence/claims.py`, with 5.3's non-coverage |
| `docs/technical-reference/evidence.md`, `index.md` | manifest and validation-grid rows |
| `docs/technical-reference/natural-extension-verdicts.md` | an X2 entry: (L)'s base result (Karim Theorems 1-2 plus the linear identity); (R)'s base result (X54's expansion plus Krewski-Rao Theorems 3.4-3.5) |
| `docs/technical-reference/validation-methods.md` | the bootstrap-refutation refusals; the (R) limit refusals |
| `docs/references.md` | add Kolenikov 2010, Krewski and Rao 1981, Judkins 1990, Fay 1989, Rao 1994, Ash 2014, Karim 2026 and R `survey` 4.5. Remove the unread Rust and Rao (1996) entry (`:2845-2848`), whose only citation is roadmap X2 |
| the four `method-evidence/*weighted*` pages ("replicate weights remain outside this row": `learned-weighted-point-treatment-tmle.md:147`, `weighted-point-treatment-tmle.md:165`, the two longitudinal pages `:201`, `:244`) | point to the replicate pages |
| `docs/roadmap.md` | PR 1 keeps X2 (its PR-2 part is open). PR 2 deletes the "X2. Replicate-weight designs" section (`:720-724`), its priority-line mention (`:76`) and its table line (`:157`) |

Run `python -m tests.docs_impact --worktree --body-file <draft>` and `nox -s docs` before each
handoff.

## 8. Order of work and dependencies

1. **PR 1, code.** The data layer (3.2), the (L) operator and stamping (3.1, 3.4), (R) for `TMLE`,
   the new status, bands and sensitivity readers (3.5), refusals, tests (4), sweep kinds, and the
   A/B replay (T15).
2. **S1.** Law and design test; pilot (which sets the law's levers and R); design review; smoke;
   brief; run; register. PR 1 merges when S1 passes.
3. **PR 2.** Longitudinal and binned-survival wiring (3.6), (R) for `LTMLE`, the inherited
   refusals, and S2 through the same path; docs; X2 leaves the roadmap.
4. **Comparator PR** (later, local, non-blocking): the `survey` 4.5 runner.

No other row must land first. X54 owns the jackknife, and (R) reuses its learner rule, refit
helpers and failure semantics without changing them. F22, X51, X62, X6 and F40 own the inherited
refusals. The `reduced_regression_plugin` extension (2.5) is this row's.

## 9. Open questions, with recommended answers

1. **`mse` default.** *Recommend* `True` for BRR, Fay, JK1, JKn and other, and `False` for the
   bootstrap (3.3). The comparator passes `mse` explicitly.
2. **df under row-adjusted replicates.** *Recommend* refusing without `degf=` (1.2, 3.3). No
   structural count recovers $L$ without the design strata, and the rank inflates (`calib_rank.py`).
   Users of agency files declare the published df.
3. **t at every df.** *Recommend* yes, on Karim's stated practice and the same normal limit.
4. **(R)'s scope beyond the jackknife's.** *Recommend* not widening it in this row. (R) under
   cross-fitting, for SDR and IPSI, and for adaptive learners stays refused with X54's F28 texts.
   Widening it would need the stability bound X54 also lacks.
5. **Fay groups from the $m>1$ pattern.** *Recommend* yes. It is exact for uncalibrated Fay, and a
   recalibrated Fay design already needs `degf=`. For $\rho$ near 1 a recalibration could flip a
   factor across 1, so groups from the pattern are refused when $1-\rho<0.2$ and the replicates
   are row-adjusted: `id=` is then required.
6. **Folds without design strata, or $V>\min_hn_h$.** *Recommend* the experimental label through
   `unbalanced_psu_folds`, with R0 reporting. If R0 is clearly calibrated, a later registration
   can lift it.
7. **Successive-difference and ACS.** *Recommend* refusing them, with `type="other"` available.
8. **Paired control arms.** *Recommend* paired arms for the variance controls, as the registered
   clustered studies do, and an own-stream cell for the bias control.
