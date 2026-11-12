# Fix-2: diagnosis of the three remaining red default-band cells, and a correction route

Status: diagnosis and planning input, 2026-11-12, written for the Fix-2 plan (`plan.md` beside
this file). Read-only on cleverly-tmle: nothing committed, no artifact changed. Code: cleverly-tmle
`origin/main` `11367449` (merge of #629), the repository venv, one thread per BLAS library. The
scripts are in `diag/`: `refit.py <cell> 0 2400 <out>` refits every committed replicate from its
seed and records each coordinate's estimate, SE, band scale, Kish count, IC skewness and kurtosis
and a second-seed critical value; `dfpass.py` adds a model-assisted df; `analyze.py`, `split.py`,
`extra.py`, `screen.py`, `screen2.py` and `screen3.py` read them; `sizing.py` is the arm-pooled
predictive rule. Run them from a cleverly-tmle checkout with `PYTHONPATH` set to it. The parquet
outputs are not kept. Compute used: about 1.4 CPU-h (refits of 7,200 replicates at 0.4 to 0.55 s each, a
second df pass at 0.1 to 0.45 s each).

**Where the plan supersedes this file.** Sections 1 to 4 (the decomposition and the screening)
stand. Section 5's route was drafted before the plan and its reviews; where they differ, `plan.md`
(rev 3) governs. In particular: the study is `band-t-reference`, not `small-sample-t-reference`;
its paired controls are `__normal_reference_control`, not `__identity_reference_control`;
pointwise intervals are Fix-3's, whose rev 2 puts bounded binary-outcome targets on the
range-logit scale with no df and other targets on a t at `max(2K / (1 - K/m), 5)`, so this file's
shared "logit plus t(Kish)" pointwise route is withdrawn;
and `T_REFERENCE_BAND_REFUSAL` (F28) stays, because Fix-4 owns F28, so the band does not lift
it.

Paper facts come only from `rows/Fix-3/sources.md` (plans repo main, first-hand read 2026-11-12) and
`band-finite-sample-sources.md`. Anything else is marked **unread**. **[derivation]** marks my own
reasoning; **[guess]** marks a guess.

## Summary

| question | categorical_ltmle | cde_z0 | strata |
| --- | --- | --- | --- |
| committed coverage (99% CP) | 0.9333 (0.9191 to 0.9458) | 0.9267 (0.9119 to 0.9397) | 0.9337 (0.9196 to 0.9462) |
| reproduced | yes: all 2,400 refitted from the committed seeds; statistic, critical value and verdict equal the committed rows on every replicate | yes, same | yes, same |
| the main driver | **SE level**: the IC SE is 2.8% below the Monte Carlo SD on average, on all nine coordinates (0.952 to 0.991) | **SE level and heavy tails**: SE 2.6% below the SD, plus tail mass beyond c 1.46 times nominal, led by `ey0` (IC kurtosis 107, Kish count 18.6) | **the estimates' own tails**: even studentized by the true SD the band covers only 0.935; tail mass beyond c is 1.29 times nominal, spread over many of the 24 coordinates |
| coupling of SE and error | not the driver (cost about 0.003) | not the driver: on the logit scale it slightly helps (+0.002) | strongly helpful on the logit scale: with the SE shuffled across replicates the band would cover 0.915 |
| bias | none (0.001) | 0.002 | 0.001 |
| multiplier critical value | 0.001; Monte Carlo SD of c at 10,000 draws 0.016, and 20,000 draws change nothing | 0.005: c averages 0.020 below the oracle c; this is a bias, not draw noise (20,000 draws change nothing) | none |
| a `cleverly` defect | no | no | no |

The three cells are not the six-regimen SDR cell. There the loss was the error-SE coupling, which the logit scale removed. Here the logit scale already does that job (the identity band would cover 0.925, 0.916 and 0.911), and what is left is that each coordinate's tail beyond the band's critical value (2.3 to 2.8) is 1.3 to 1.5 times the nominal mass, because in low-Kish coordinates the studentized estimate has heavier tails than the normal reference, and in the two default-band cells also because the IC SE is a few percent low.

The correction that fits all three is a per-coordinate heavier-tailed reference on the existing max-t band: keep the multiplier critical value c, map it to each coordinate's t quantile at an IC-based df. On these seeds (post hoc, diagnostic) a feasible-Welch df (the Kish count of the IC, `(sum D^2)^2 / sum D^4`) gives 0.9421, 0.9458 and 0.9437; the model-assisted normal-working df that the source read prefers gives 0.938, 0.934 and 0.938 (section 4). Nothing cheap reaches 0.95 in every cell.

## 1. What each cell bands

All three: n = 2,000, R = 2,400, default band (range-logit scale, Mammen, 10,000 draws, `random_state=0`), no failed or refused replicates.

| cell | family | bounded | nuisances | Kish count, median over replicates (minimum coordinate) | joint coverage of the pointwise intervals (committed control) | design p0 (MC correlation) |
| --- | --- | --- | --- | --- | --- | --- |
| `default-simultaneous-bands:categorical_ltmle` | 9: five regimen means `ey_regimen[...]` (truths 0.47 to 0.66) and four contrasts against `low` | all 9 (means on (0,1), contrasts on (-1,1)) | g known, Q and pseudo-outcome by quasi-binomial GLMs | 64 (`standard`) to 225 | 0.6829 | 0.721 |
| `default-simultaneous-bands:cde_z0` | 5: `ate`, `ey1`, `ey0` (truth 0.75), `rr`, `or` | 3; `rr`, `or` on the log scale | all four nuisances are oracles; clever covariate up to 1/(0.25*0.25*0.5) = 32 | 18.6 (`ey0`; minimum over replicates 4.0), `ey1` 101 | 0.8458 | 0.880 |
| `canonical-stratified-tmle:strata` | 24: six marginal parameters and the same six in each of three strata (ey[1], ey[0], ate, att, atc, par) | all 24 | main-terms logistic Q and g, correctly specified | 8.8 (`ey[1][V=2]`, truth 0.936; minimum 1.0), 27 to 49 for the other stratum-2 parameters, 156 to 800 elsewhere | 0.5950 | 0.623 |

The Kish count here is `(sum D_i^2)^2 / sum D_i^4` of the centred curve, the BAND_OBSERVER's `kish_count`, so it equals n divided by the curve's kurtosis.

Pointwise 95% coverage per coordinate on the same fits (identity Wald, the shipped pointwise interval; then the same Wald interval on the band's logit scale):

- `categorical_ltmle`: identity 0.936 to 0.947, logit 0.941 to 0.948. The source study's own calibration cells read 0.939 (`static`) and 0.949 (`dynamic`) over 4,000 replicates.
- `cde_z0`: identity `ey0` **0.914**, `ey1` 0.939, `ate` 0.940 (the source study's ATE cell: 0.942 over 12,000), `rr` 0.989 and `or` 0.998 (identity Wald on a ratio); logit/log `ey0` 0.926, others 0.940 to 0.948.
- `strata`: identity `ey[1][V=2]` **0.921** (the committed `v2_ey1` cell reads 0.9208), `ey[1][V=1]` 0.938, marginal `ate`, `att`, `par` 0.939 to 0.941, the rest 0.943 to 0.956. On the logit scale `ey[1][V=2]` covers **0.950** and `ey[1][V=1]` 0.952.

## 2. Decomposition of the loss

On the band (range-logit) scale. "Oracle c" is the 95% quantile of the Gaussian max over the Monte Carlo correlation of the band-scale estimates (2,000,000 draws). "True SD" is the Monte Carlo SD of each band-scale estimate across the 2,400 replicates. 99% Clopper-Pearson intervals in brackets.

| reading | categorical_ltmle | cde_z0 | strata |
| --- | --- | --- | --- |
| A. true SD, oracle c, centred at the MC mean (shape only) | 0.9500 [0.937, 0.961] | 0.9454 [0.932, 0.957] | **0.9354** [0.921, 0.948] |
| B. true SD, oracle c, centred at the truth (+ bias) | 0.9492 | 0.9437 | 0.9346 |
| C1. reported SE rescaled per coordinate to mean SE = SD, oracle c (variability and coupling only) | 0.9467 | 0.9400 | 0.9458 |
| C2. reported SE shuffled across replicates, oracle c (level and variability, no coupling) | 0.9375 | 0.9292 | 0.9146 |
| C. reported SE, oracle c (+ studentization) | 0.9342 | 0.9313 | 0.9333 |
| D. reported SE, package c (shipped) | **0.9333** | **0.9267** | **0.9337** |
| D3. reported SE, mean of two independent 10,000-draw c (about 20,000 draws) | 0.9337 | 0.9267 | 0.9333 |
| robust oracle: SD from the IQR, oracle c | 0.9500 | 0.9387 | **0.9221** |
| oracle c; package c mean (SD across replicates) | 2.692; 2.685 (0.016) | 2.337; 2.316 (0.018) | 2.841; 2.834 (0.016) |
| Monte Carlo SD of c from the draws alone at 10,000 (sd(c_seed0 - c_seed1)/sqrt 2) | 0.016 | 0.018 | 0.015 |
| mean SE / MC SD over coordinates (range) | 0.972 (0.952 to 0.991) | 0.974 (0.960 to 0.983) | 0.981 (0.922 to 1.000) |
| mean SE / robust SD | 0.966 | 0.982 | 0.995 |
| two-sided tail mass beyond package c, summed over coordinates, against nominal | 0.087 vs 0.065 | 0.150 vs 0.103 | 0.142 vs 0.111 |
| smallest uniform SE inflation reaching 0.95 at package c | 1.04 | 1.085 | 1.04 |

How the shortfall from 0.95 splits (coverage points):

| component | categorical_ltmle | cde_z0 | strata |
| --- | ---: | ---: | ---: |
| shape of the estimates' joint law at c (A − 0.95) | 0.000 | −0.005 | **−0.015** |
| bias (B − A) | −0.001 | −0.002 | −0.001 |
| studentization (C − B) | **−0.015** | **−0.012** | −0.001 |
| of which SE level (C − C1) | −0.013 | −0.009 | (−0.013) |
| of which SE variability and coupling (C1 − B) | −0.003 | −0.004 | (+0.011) |
| critical value (D − C) | −0.001 | −0.005 | +0.000 |
| total (D − 0.95) | −0.017 | −0.023 | −0.016 |

The strata column in brackets: the MC SD of the near-boundary coordinates on the logit scale is inflated by a few extreme replicates (robust SD / MC SD down to 0.93), so "level" and "variability" do not separate cleanly there. What is robust in that cell: (i) the true-SD band already under-covers; (ii) the reported SE matches the core spread (0.995 of the robust SD) and grows with the error (corr(SE, error) on the logit scale 0.92 for `ey[1][V=2]`, 0.86 to 0.87 for `ey[0][V=2]` and `ey[1][V=1]`), which helps; (iii) the excess tail is spread: no coordinate's removal gains more than 0.006 (`ey[1]` 0.0058, `ey[0][V=2]` 0.0042, `ey[1][V=2]` 0.0038).

### Per-coordinate notes

- **categorical_ltmle.** Bias within 0.03 SD everywhere (MCSE 0.02). SE ratio 0.952 (`high`) to 0.991 (`respond`), every one below 1. corr(SE, error) on the logit scale −0.32 to +0.50, mixed in sign. Tail beyond c per coordinate 0.0067 to 0.0121 against 0.0073 nominal. Misses are spread (largest argmax share 26 of 160). **[guess]** The low SE is the second-order variance of the two fitted GLM regressions and the targeting step, which the IC does not carry; X39 found the same component (the estimate's SD 3.6% above the IC SE with fitted node regressions).
- **cde_z0.** `ey0`: IC skewness −7.5, kurtosis 107, Kish 18.6 (minimum 4.0), identity corr(SE, error) −0.72, which the logit scale turns into +0.27; bias 0.09 SD (MCSE 0.02); tail beyond c 0.0375 against 0.0205. `ey1` 0.024, `ate` 0.030, `or` 0.032, `rr` 0.026. The package c is 0.020 below the oracle c on average while the draw noise averages out (20,000 draws give the same coverage), so the multiplier's own law is the source **[guess: the Mammen max over a curve with kurtosis 107 has lighter tails than the Gaussian max, the X39 pattern for Rademacher]**. All nuisances are oracles, so no nuisance variance is missing; the SE shortfall is the targeting step and the curve's heavy tail **[guess]**.
- **strata.** `ey[1][V=2]`: about 157 treated rows in stratum 2 and 9 expected non-events; IC skewness −14, kurtosis 228; on the logit scale bias 0.14 SD and SE ratio 0.92 against the MC SD. Tail mass excess is spread over `ey[1]` (0.0092), the three stratum-2 contrasts (0.0071 to 0.0075), `att[V=1]` and `ey[0]` (0.006 to 0.007), against 0.0046 nominal.

## 3. Candidate corrections

"Read" means first-hand in `rows/Fix-3/sources.md` (or `band-finite-sample-sources.md`). Code points are in cleverly-tmle `11367449`.

| candidate | what it changes in the code | pointwise too (Fix-3) | what supports it (read) | addresses which driver here |
| --- | --- | --- | --- | --- |
| **T. Per-coordinate t reference on the max-t band, IC-based df** (recommended) | `multiplier_critical_value` keeps the Gaussian-calibrated c. `simultaneous_bands` and `_band_endpoints` (multiplier.py:576, :809) use per-estimand `c_j = F_{t,nu_j}^{-1}(Phi(c))`, i.e. the same marginal tail probability 2(1 − Phi(c)) on each coordinate's t reference; `SimultaneousBands` records `c` and the `c_j`. `ParameterEstimate.reference_df` (influence.py:416, today `int`, used for few clusters) carries `nu_j`; `T_REFERENCE_BAND_REFUSAL` (multiplier.py, roadmap F28) is replaced by the mapping. The df is computed from the IC in `influence_estimate` (influence.py:1361ff) or in the band. The joint rows keep a scalar critical value by recording max_j Phi^{-1}(F_{t,nu_j}(\|T_j\|)) as the statistic against c | **yes, shared**: the pointwise interval is `wald_ci(..., df=nu)`, which already exists (delta.py:303); the df rule is one function | Read: Satterthwaite t references with a working-model df (Bell and McCaffrey 2002; Imbens and Kolesar 2016, WP; Fay and Graubard 2001; Pustejovsky and Tipton 2018, arXiv), all for regression or estimating equations, none for an IC estimator. Rothe (2017, IZA DP): coverage set by the count of contributing units. CCK theory is first-order only (vacuous at this size). The df rule for an IC and the max-t mapping are **[derivation]**. Equal-marginal-tail mapping across coordinates with different df is the construction of Pipper, Ritz and Bisgaard (2012, *JRSS C* 61(2):315-326), **unread** | all three: it widens exactly the low-Kish coordinates whose tails are heavy (strata, cde) and gives a small uniform widening where df is moderate (categorical, df 64 to 225: c_j/c about 1.02) |
| T-df choice (a): feasible Welch, nu = Kish count (realised `D_i^2` as `s_i^2`) | one line: `(sum d^2)^2 / sum d^4` of the centred curve | yes | Bell and McCaffrey §4 and Imbens and Kolesar §2-3 found the feasible version noisy and conservative in regression | works best here (section 4); its use is empirical |
| T-df choice (b): model-assisted, normal working model, nu = `(sum s_i^2)^2 / sum s_i^4` with `s_i^2` from a working model | needs a working conditional variance of each IC term (here approximated by cell means of `D_i^2` over the non-outcome columns) | yes | the source read's own pick (**[derivation]** in that file) | too mild here: nu is 1.5, 2.4 and 2.1 times the Kish count (median; categorical, cde, strata), and the band covers 0.938, 0.934 and 0.938. **[derivation]** Under normal working terms, Var(D_i^2) = 2 s_i^4; a binary residual times a large weight has per-unit kurtosis far above 3, so a normal working model overstates the df. A working model with per-unit fourth moments (nu = 2 (sum s_i^2)^2 / sum Var(D_i^2)) is the general Satterthwaite; its realised-moment version 2n/(kappa − 1) gave 0.938 |
| V. SE inflation, a small-sample variance factor | multiply `variance` in `influence_estimate`; every downstream CI, p-value, band and joint row moves | yes | HC1/HC2/HC3 (MacKinnon and White, WP) need the hat matrix of a linear smoother; the source read judges HC2-type corrections to have nothing to repair under cross-fitting | the level component only; the needed factor is 1.04 to 1.085 and differs by cell; it moves the calibration SE-ratio clause (0.93, 1.07) of every pointwise cell, which a t reference does not |
| B1. Bootstrap variance of the targeting step (Tran et al. 2023 §4) or targeted bootstrap (Coyle 2017 dissertation ch. 1) | a resampling SE per estimand in the fit, B refits of the targeting step; the band then needs the bootstrap SE in place of the IC SE | yes | read: Tran et al. (n = 500, parametric nuisances, coverage 0.95 to 0.97); Coyle (n = 100 to 1,000, BCa closest). Neither covers sparse arms or means near 1; Tran Appendix B unread | the SE level (categorical) and the missing second-order variance, if that is what it is; does not address the tail shape at fixed SD (strata) |
| B2. Tran et al. robust EIF variance | a second variance formula per target | yes | read; over-covers by construction under positivity (0.98 to 1.00) | a diagnostic upper bound, not a calibrated interval |
| E. Edgeworth (Cornish-Fisher) correction of each c_j from the IC's sample skewness and kurtosis | per-coordinate c_j from Hall's two-sided n^-1 term | yes | Hall (1986, AoS) §3.3: a corrected two-sided percentile-t reaches O(n^-2); Hall (1992) eq. 2.55 **unread** (book closed). The term is for a smooth function of means, not a TMLE, and the sample kurtosis of a curve with kurtosis 107 to 228 is itself very noisy | the shape component in principle; not screened (the sample cumulants at Kish 9 to 19 are unstable) **[guess]** |
| R. Restudentized (bootstrap-t) multiplier | per-draw SE inside `_two_point_statistics` | no | no source analyses a max with SE re-estimated per draw (`band-finite-sample-sources.md`); the SDR cell lost coverage with it | not the driver; not recommended |
| M. More multiplier draws | `DEFAULT_N_REPLICATES` | no | | nothing: 20,000 draws give the same coverage in all three cells |
| S. Arcsine-sqrt scale for the means | `_range_transform` | yes | BCD 2001 (read): arcsine coverage drops near the edges | worse than logit in all three (0.930, 0.925, 0.929) |
| W. Wilson-type score band | needs a variance function of psi | yes | BCD 2001 (read); the source read notes a TMLE IC has no variance function of psi alone **[derivation]** | not applicable as such |

## 4. Screening on the refitted replicates (diagnostic only, post hoc, on the committed seeds; never a verdict)

Each coordinate's band critical value is `c_j = F_{t,nu_j}^{-1}(1 − (1 − Phi(c)))`, two-sided at the same tail as the package c; same fits, same c.

| band | categorical_ltmle | cde_z0 | strata |
| --- | --- | --- | --- |
| shipped (logit, package c) | 0.9333 [0.919, 0.946] | 0.9267 [0.912, 0.940] | 0.9337 [0.920, 0.946] |
| t reference, nu = Kish (feasible Welch) | **0.9421** [0.929, 0.954] | **0.9458** [0.933, 0.957] | **0.9437** [0.931, 0.955] |
| t reference, nu = Kish − 1 | 0.9429 | 0.9458 | 0.9437 |
| t reference, nu = 2n/(kappa − 1) (realised-moment Satterthwaite) | 0.9371 | 0.9383 | 0.9400 |
| t reference, nu model-assisted (normal working model, cell-mean `s_i^2`) | 0.9379 | 0.9342 | 0.9375 |
| mean c_j / c at nu = Kish | 1.019 | 1.054 | (very large on a few replicates with Kish near 1: Kish is at least 1, and at Kish 1 the unfloored `c_j / c` is about 48, a `t_1` quantile of 137 at c = 2.83; the floor of 5 bounds it at 1.75) |
| the same t reference on the identity scale | 0.9367 | 0.9421 | 0.9404 |
| uniform SE x 1.03 | 0.9467 | 0.9358 | 0.9471 |

Pointwise, the same df on the logit scale (the Fix-3 cells):

| coordinate | identity Wald | logit Wald | logit, t(Kish) | identity, t(Kish) |
| --- | --- | --- | --- | --- |
| strata `ey[1][V=2]` (`v2_ey1`, Kish 8.8) | 0.9208 | **0.9496** | 0.9696 | 0.9738 |
| strata `ey[1][V=1]` | 0.9379 | 0.9517 | 0.9579 | 0.9479 |
| strata `ate[V=2]` / `atc[V=2]` | 0.9388 / 0.9392 | 0.9392 / 0.9408 | 0.9500 / 0.9500 | 0.9500 / 0.9496 |
| cde `ey0` (Kish 18.6) | 0.9138 | 0.9258 | 0.9488 | 0.9412 |
| categorical, worst (`high`) | 0.9358 | 0.9412 | 0.9433 | 0.9408 |

Readings:

- The feasible-Welch t reference recovers 0.009 to 0.019 and leaves every cell 0.004 to 0.008 short of 0.95. On a fresh run the cells would be expected to pass the (0.92, 0.98) rule with high probability (section 6), but this is a selection on the same seeds.
- The model-assisted normal-working df, the pick of the source read, is too mild here. The realised-moment Satterthwaite df sits between.
- For Fix-3's `strata-boundary-mean` pointwise cell, the **logit scale alone** moves `v2_ey1` from 0.921 to 0.950. The t reference on top over-covers it (0.970, near the 0.98 ceiling at R = 2,400). For `cde ey0` the logit alone is not enough (0.926) and logit + t(Kish) reaches 0.949. A shared pointwise rule "logit scale for bounded estimates, t(Kish) reference" fits both, with an over-coverage risk at Kish below about 10.
- Rejected: more draws (no effect), arcsine (worse), identity scale with t (worse than logit with t in every cell).

## 5. Recommendation

**Route: a per-coordinate Student t reference for the default band and the pointwise intervals, with an IC-based df, registered as its own study.** Concretely:

1. `nu_j = kish(D_j) = (sum d_i^2)^2 / sum d_i^4` (feasible Welch, normal working model with the realised terms) as the primary rule, with the general Satterthwaite (`2n/(kappa − 1)`) and the model-assisted normal-working df as declared secondary arms read on the same fits (diagnostic). The primary rule is chosen on this diagnosis' post hoc reading; the study must say so.
2. Band: c from the existing multiplier (Mammen, 10,000 draws, logit scale), then `c_j = F_{t,nu_j}^{-1}(Phi(c))`. Asymptotics: `nu_j = n / kappa_j -> infinity` when the curve's kurtosis is bounded, so `c_j -> c` and the first-order validity the CCK results give is unchanged **[derivation]**. The critical value stays one number, so a reader's `SimultaneousBands.critical_value` keeps its meaning; the per-coordinate `c_j` are new fields.
3. Pointwise (shared with Fix-3): Wald on the logit scale for bounded estimates, t(`nu_j`) reference. This changes the shipped pointwise interval, so it is a larger change than the band alone, and Fix-3 should register it in the same study or a sibling.
4. A df floor: Bell and McCaffrey and Pustejovsky and Tipton report trouble below about 4 to 5 df. On `strata`, 20% of replicates have some coordinate with Kish − 1 below 5 (`ey[1][V=2]`), 71% below 10. A refusal below 5 would refuse a fifth of those bands, so the floor should cap the t quantile (use nu = 5) rather than refuse; the screen shows the cap does not change coverage. This is a declared choice to make before the run, not a source fact.

Why this over the others: it is the only candidate that acts on the component every cell shares (excess tail at c on low-Kish coordinates), it leaves estimates, SEs and the SE-ratio clauses untouched, it keeps the multiplier and the logit scale, it reuses the existing `reference_df` and `wald_ci(df=)` plumbing, and it lifts F28's refusal at the same time. Its weakness is the df rule: no source derives a df for an IC estimator, the feasible-Welch version is the one the regression literature calls conservative, and here it is the only one that comes close.

### Study design (its own registered study)

- **Name and stream.** `small-sample-t-reference` (say), seed root `stream_seed(STUDY, "property_sample", ...)` under its own slug, so no draw is shared with `default-simultaneous-bands` or `canonical-stratified-tmle`. Salted pilot stream `small-sample-t-reference/pilot` for planning only.
- **Cells (positive, joint rule: 99% CP inside [0.92, 0.98]).** `categorical_ltmle__t_band`, `cde_z0__t_band`, `strata__t_band` at n = 2,000 on the source laws (the red cells' own fits); plus the Fix-3 pointwise cells `v2_ey1__t_logit`, `cde_ey0__t_logit` under the calibration rule.
- **Over-correction and vanishing (positive, same rule).** The same three shapes at n = 8,000 (Kish four times larger, c_j/c near 1): the band must stay inside 0.98. One green default-band shape with high Kish (for example `ordinary_binary`, n = 1,000) and the cross-fitted strata shape: the correction must not push a passing cell above 0.98.
- **A non-H1 law** (the source read's (b)): one cell on a law whose heavy coordinate comes from a different mechanism, e.g. the `longitudinal-sdr` six-regimen fit (heavy `always` path, Kish 37 to 52) or the multi-arm MAR DR-TMLE.
- **Nonzero witness / mutation control.** Each positive band cell carries a paired control read on the same fits: the uncorrected band (`__identity_reference_control`, i.e. nu = infinity). Clause: the 99% lower bound of the paired coverage gain must reach `SCALE_GAIN_FLOOR`-style 1e-4, which a correction that does nothing (nu = infinity, or the t quantile computed at the wrong tail) fails exactly, as `simultaneous.py` already does for the logit scale (`SCALE_CONTROL`). Unit tests: (i) a constructed curve set with one heavy column (Kish about 10) and others light, where `c_j` must exceed c only in the heavy column (catches a df taken from the wrong column or pooled over columns); (ii) `c_j == c` to rounding when every Kish exceeds 1e7; (iii) the joint row's statistic equals max_j Phi^{-1}(F_{t,nu_j}(\|T_j\|)) and `covered == (statistic <= c)`.
- **Replicate counts.** By the arm-pooled predictive rule (normal-normal pooling of the three positive band cells, tau at its one-sided 80% Q-profile bound, Monte Carlo noise drawn, family-wise pass of the CP rule): from these post hoc planning values (0.9421, 0.9458, 0.9437 at R_pilot = 2,400) the smallest multiple of 400 is **3,200** (pass 0.970; 2,800 reads 0.947); deflating each planning value by 0.003 for selection gives **4,400** (0.964), by 0.005 **5,600** (0.966). Planned from a fresh 800-replicate pilot at the same means, **4,000** (0.961). These use 40,000 planning draws; an earlier pass at 20,000 draws and one seed read 2,800, 4,000 and 5,200, within the rule's noise of 0.95. Recommendation: run an 800-replicate pilot per cell on the salted stream, then size by the rule; budget on the order of 4,000 per positive cell. Under the realised-moment Satterthwaite planning values (0.937 to 0.940) the rule needs 5,600 and a family-wise pass at 2,400 is only 0.54, so that df is not viable for these cells.
- **Cost.** About 0.4 s a replicate for the default-band shapes and 0.25 s for strata at n = 2,000, four times that at n = 8,000: three shapes x 4,000 x (2,000 and 8,000) is about 12 to 15 CPU-h, plus the green and non-H1 cells **[estimate]**.

### Risks

1. **Selection.** The df rule and the logit-plus-t pointwise rule were picked on the committed seeds of the three red cells. Fresh seeds may read 0.003 to 0.005 lower (the planning deflation above), which leaves the categorical cell near the 0.92 floor's power limit at R below 4,000.
2. **The df rule has no derivation for an IC estimator**, and the feasible Welch df is noisy (Kish minimum 1.0 on strata). The source read's model-assisted alternative is principled but too mild here. If the study fails, the honest fallback is the re-declaration route the owner rows already allow (larger n for the low-Kish cells).
3. **Over-coverage** of a single very sparse coordinate (`v2_ey1` logit + t at 0.970; identity + t 0.974): a pointwise cell may exceed 0.98 at a larger R. The df floor and a ceiling cell guard this.
4. **Scope.** The correction changes every default band and, for Fix-3, every pointwise interval of a bounded estimate: every registered study with a band or calibration cell would need a targeted re-read like Wave 2 (`band_rerun`), which is far larger than this study. A narrower first step is to ship it as an option (`band_reference="t"`) with this study as its evidence, and flip the default only after a wave.
5. **The multiplier's own bias in `cde_z0`** (c 0.020 below the oracle) is not addressed by the t mapping, except through the uniform widening; it costs 0.005 there.
6. **categorical_ltmle's SE level** looks like missing second-order nuisance variance **[guess]**; a t reference covers it only because df there is moderate. If a law with a large Kish but fitted nuisances shows the same 3% level shortfall, the t reference will not fix it and a variance correction (B1) would be needed.

## Papers to read first-hand before the study is declared (unread so far)

- Pipper, C. B., Ritz, C. and Bisgaard, H. (2012). A versatile method for confirmatory evaluation of the effects of a covariate in multiple models. *Journal of the Royal Statistical Society, Series C* 61(2):315-326. (Per-coordinate df in a max-t over models; the closest published form of candidate T.)
- Hothorn, T., Bretz, F. and Westfall, P. (2008). Simultaneous inference in general parametric models. *Biometrical Journal* 50(3):346-363. (Multivariate-t max-t calibration with one common df.)
- Hall, P. (1992). *The Bootstrap and Edgeworth Expansion*. Springer. Sec. 2.6 (eq. 2.55) and 3.6 (symmetric intervals). Still closed.
- Hall, P. (1988). On symmetric bootstrap confidence intervals. *JRSS B* 50(1):35-45.
- Tran et al. (2023), Appendix B (bootstrap consistency); Fay and Graubard (2001), Appendix A; the published versions of Imbens and Kolesar (2016, *REStat* 98(4):701-712) and Pustejovsky and Tipton (2018, *JBES* 36(4):672-683), which the source read had only as working papers.
- Kauermann, G. and Carroll, R. J. (2001). A note on the efficiency of sandwich covariance matrix estimation. *JASA* 96(456):1387-1396 (not obtained).
- van der Laan, M. J. (2017). Finite sample inference for targeted learning. arXiv:1708.09502 (abstract only so far).

