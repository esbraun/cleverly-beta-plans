# Linear-remainder audit: every shipped estimator and inference path

Reference for the rule in [science.md](science.md#the-linear-remainder-check). The files it cites
(`X21-validity-verification.md`, `DRTMLE-dr-validity.md`, `X17-red-diagnosis.md`) left the tree in
the 2026-10-23 cleanup; read them with `git show 669391b9e6:<file>`.

Auditor report, 2026-10-08. Code read at `origin/main` = `572501b8`, in a temporary detached
worktree that was removed afterwards. Follows `X21-validity-verification.md`,
`DRTMLE-dr-validity.md` and `X17-red-diagnosis.md`.

## The pattern

A reduced regression or mechanism is fitted on an estimated index (`g_n(W)` or `Q̄_n(a, W)`).
The theory then conditions on the pair `(index_n, index_0)` and calls the swap to `index_0`
second order. By the X21 step 3 identity the swapped term is exactly

```text
P_0[ (F_0 − E[F_0 | index_0]) · (index_0 − index_n) / index_n ]
```

for the relevant residual `F_0`. That term is **linear** in `index_n − index_0`. It vanishes only
in four cases: H1 (`F_0` is a function of `index_0`), H2 (`index_n` is a function of `index_0`,
for example a known mechanism), both nuisances consistent, or an error direction orthogonal to
`F_0` by accident. For a correctly specified parametric index the term has variance only, so the
interval is conservative (projection). For a data-adaptive index whose error breaks the level sets
of `index_0`, the bias is of order `√n r_n` SDs and grows with `n`.

## Verdict

**Only the DR-TMLE family is exposed and still publishes an interval.** Every other exposed path
already withholds its interval, and every path that publishes one outside DR-TMLE has a plain
product remainder.

| exposed shipped path that publishes an interval | exposed branch | evidence |
| --- | --- | --- |
| `DRTMLE`, complete outcome, `reduction="univariate"` or `"bivariate"`, any arm count, `strata=`, fixed weights, clusters, guards `("Q","g")`, `("Q",)`, `("g",)` | Q wrong: `R_3`. g wrong: `R̃_5` | `DRTMLE-dr-validity.md`, sims `qwrong_gslow` and `qslow2_gwrong2` |
| `DRTMLE(randomized=True)` or `treatment_probabilities=` with `delta=`: Díaz and van der Laan (2017), two or more arms | outcome wrong: the eq. (21) term, linear in `ĝ_A ĝ_Δ − g_0`. A known `g_A` does not make it H2, because `ĝ_Δ` is estimated | **new**, section 3 of this report (simulation 1) |
| `DRTMLE` composite route (`delta=` without a declaration, or `treatment_delta=`) | Theorem 1 of Benkeser et al. (2017) on `C_a`: the same `R_3` and `R̃_5`, with the composite mechanism as the index | by construction (`composite.py:17-22`); the complete-outcome sims apply |
| consumers of those intervals: `variable_importance` with a `DRTMLE`, E-values, truncation curves, the full-refit bootstrap percentile range | inherit the estimator's bias | `variable_importance.py:170-178` refuses only non-inferential statuses |

The status of every one of them is `"influence_curve"` (`drtmle.py:579-611`; the hook withholds
only estimated weights). **No registered study cell can detect the term**: each DR-TMLE law is H1
or hands the consistent nuisance an exact table (H2). Section 2 gives the cell-by-cell reading.

## 1. The audit table

"Exposure" asks whether the interval's validity rests on a remainder of this kind. "Detecting
cell" asks whether a registered study has a non-H1 law with an estimated index on the consistent
side. Contract lines are at `572501b8`.

| method / path | source | condition the interval rests on | linear-remainder exposure | current status | detecting cell | evidence | recommended action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **DR-TMLE, complete outcome** (binary and multi-arm, univariate and bivariate reductions, strata, fixed weights, clusters) | Benkeser, Carone, van der Laan & Gilbert (2017), Theorem 1, Appendices A and B; van der Laan (2014), Theorem 3 (bivariate) | `R_{Q,n}, R_{g,n} = o_P(n^-1/2)`. `R_{3,n}` conditions `Q̄_{0n,r}` on `(g_n, g_0)` and `R̃_{5,n}` conditions `g_{2,0n,r}` on `(Q̄_n, Q̄_0)`: `docs/technical-reference/dr-tmle/theorem.md:340-381`. The bivariate `Q_r` conditions on `g_n` too, so the bivariate option has the same `R_3` | **yes**. Both one-wrong branches | `influence_curve` (`drtmle.py:579-611`; `inference.md:88`) | **no**. `drtmle` and `drtmle_stratified` laws are H1 by symmetry. `multi_arm_drtmle` is non-H1 with a correct GLM g, so it can show only the conservative direction (measured SE ratio 1.00 to 1.04), and has no data-adaptive g | `DRTMLE-dr-validity.md`: slow g, bias/SD −0.66, −0.84, −1.22 and coverage 0.928, 0.918, 0.867 at n = 1k, 4k, 16k. Mirror: coverage 0.845, 0.752, 0.680. GLM g: conservative, SE ratio 1.14 to 1.23 | the remedy in `DRTMLE-dr-validity.md` section 5: correct the contract and the claims, record the Benkeser et al. gloss as a source defect, and add non-H1 witness cells (GLM-g `conservative`, slow-g control that must fail, mirror control) under the `reporting` policy. Also correct `reduced.py:37-41`, which says what survives "is a **product**" |
| **DR-TMLE, randomized missing outcome** (`randomized=True` or `treatment_probabilities=`, `delta=`, two or more arms) | Díaz & van der Laan (2017), Theorem 2 (p. 20) under Conditions 2 and 3; the drift expansion is Theorem 1, proof in Appendix A.1 | Condition 3 (`n^-1/4` rates) plus the proof step at eq. (21). There `ê_0 = E[Y − m_1 \| A=1, M=1, g_0(W), ĝ(W)]` is replaced by `e_0 = E[· \| g_0(W)]`, and the difference is called `O_P(‖ĝ − g_0‖²)`. The mirror branch does the same with `r̂_{A,0}`, `r̂_{M,0}` conditioned on `(m_1, m̂)`. Contract: `theorem.md:95-192`, conditions row `theorem.md:175` | **yes**. Outcome-wrong branch: linear in `ĝ − g_0` with `g = g_A g_Δ`. A known `g_A` leaves `ĝ_Δ` estimated, so it is **not** H2 | `influence_curve` | **no**. `drtmle_mar` and `drtmle_mar_multi_arm` drift cells hand the consistent nuisance its exact law table (`OracleOutcome`, `OracleMissingness`; `tests/studies/mar_drtmle_properties.py:72-82`), so the term is identically 0 | simulation 1, section 3: arm-mean bias grows with `n` under a slow level-set-breaking `π̂`: `ey[1]` bias/SD −0.24, −0.60, −0.98 and coverage 0.893, 0.920, 0.850 at n = 1k, 4k, 16k. The known-`π` control is calibrated | same remedy as complete-outcome DR-TMLE, applied to `theorem.md:95-192` and the method-evidence pages for `drtmle_mar` and `drtmle_mar_multi_arm`. Record the Appendix A.1 eq. (21) step of the Theorem 1 proof as a source defect of Díaz & van der Laan (2017). Lemma 1 and Theorem 2 inherit it. Add a witness cell: outcome wrong, continuous `W`, slow level-set-breaking `ĝ_Δ`, known `g_A` |
| **DR-TMLE, composite indicator** (observational `delta=`, `treatment_delta=`) | Benkeser et al. (2017), Theorem 1 applied to `(W, C_a, C_a Y)` | the same `R_3` and `R̃_5`, with the index `g_{c,a} = π_A g π` (`composite.py:9-22`; `theorem.md:194-280`) | **yes** | `influence_curve` | **no**. `drtmle_composite` drift cells use exact tables (`composite_drtmle_properties.py:232-243`) | the complete-outcome sims apply unchanged: this route is the complete-outcome theorem on a recoded treatment | same remedy; one composite witness cell is enough, because the theory is shared |
| DR-TMLE with a **known** complete-data treatment mechanism (`treatment_probabilities=`, no `delta=`) | as above | `R_3 ≡ 0` (H2); the g-wrong branch cannot occur | **no** | `influence_curve` | not needed | `DRTMLE-dr-validity.md` sim `qwrong_gknown`: SE ratio 0.98 to 1.05, coverage 0.93 to 0.96 | state this as the one established DR case (the X15 note in `DRTMLE-dr-validity.md` section 5) |
| DR-TMLE with estimated weights | as above | weight contribution not derived | not assessed (different gap) | `estimated_weight_plugin` (`_inference_status.py`, `drtmle.py:605-611`) | — | — | none |
| `DRTMLE(guard=())` | ordinary TMLE | product remainder | no | `influence_curve` | — | — | none |
| **C-TMLE, outcome-adaptive** (`strategy="oat"`, shared multinomial design) | Benkeser, Cai & van der Laan (2020), Theorem 1, condition (v); remainder `R24` (preprint Appendix F) | `R24 = P_0[{G_0(·\|Q_n) − G_0(·\|Q_n, Q_0)}/G_0(·\|Q_n) (Q*_n − Q_0)]`, bounded through condition (v), a bounded derivative of `pr(A=1 \| Q_n=u, Q_0=v)` in `v`. That fails for a root-n parametric `Q̄_n` on continuous `W` | **yes** (the X17 diagnosis; the shared design is a superset of the per-arm one) | `generated_design_plugin`, every `oat` fit (`ctmle.py:698-732`; `inference.md:90`) | the `ctmle3_oat` and `multi_arm_ctmle3_oat` studies are under the `reporting` policy, and no interval ships | `X17-red-diagnosis.md`: the per-arm interval runs short (SE ratio 0.78 to 0.89); with `Q̄` fixed in advance it is calibrated (0.997, 1.009) | keep withheld. Write condition (v) and `R24` into F19 (`roadmap.md:328`) as the named missing condition, so F19 cannot reopen on a theorem that assumes it away. Adopt X17 option (b) |
| **C-TMLE, selector paths** (`greedy`, `ordered`/scalable, `discrete`) | van der Laan & Gruber (2010), Theorems 2 and 4; Ju et al. (2019) | Theorem 4 *assumes* the mean-zero rate and the adaptive-mechanism expansion (`collaborative-tmle.md:226-233`). The working mechanism adapts to `Q̄_n` through the selector loss | **unclear**. The assumed expansion is where such a term would sit, and no source rules it out | `working_mechanism_plugin` (`ctmle.py:729-731`; `inference.md:89`) | interval not shipped | — | keep withheld. Add to F18 (`roadmap.md:327`) that any reopening result must bound the adaptive-mechanism term without conditioning on `(Q̄_n, Q̄_0)` pairs, or must show it is a product |
| C-TMLE `discrete`, one declared candidate equal to the full set | ordinary TMLE | product remainder | no | TMLE status (`ctmle.py:727-728`) | — | — | none |
| C-TMLE `plugin_logistic_` (R `ctmle` `calc_varIC`) | R `ctmle` | diagnostic | n/a | diagnostic only (`ctmle.py:1993-2010`) | — | its curve `D* + term1 I^-1 S` has the form of the parametric-g projection correction of X21 step 4. I did not verify that the two are equal | none; F18 can check the connection |
| `AdaptiveIPTW` (X21) | van der Laan (2012/2014), WP302 Theorem 1 | WP302's second negligibility term | **yes** | **not shipped** (roadmap only) | — | `X21-validity-verification.md` | the X21 scope there |
| **TMLE, counterfactual means, ATE, RR, OR, multi-arm** | van der Laan & Rubin (2006) | product remainder `P_0[(g_0 − g_n)/g_n (Q̄_0 − Q̄_n)]`; both nuisances consistent at a product rate (`tmle.py:22-31`; `drtmle.py:69-76`) | **no**. No reduced regression; `g_n` and `Q̄_n` are regressions on `W` | `influence_curve` | — | — | none |
| TMLE ATT and ATC | van der Laan (2010) | product remainder | no | `influence_curve` | — | — | none |
| TMLE `screen_treatment=True` | R `tmle` `prescreenW.g` | the treatment screen is fitted inside the propensity pipeline with the treatment as target (`_nuisance.py:989-1002`; `screeners.py`), so it is not outcome-adaptive | no | `influence_curve` | — | — | none |
| TMLE with a known treatment mechanism (`treatment_probabilities=`) | ordinary TMLE | H2 for g | no | `influence_curve` | — | — | none |
| Missing outcomes (ordinary TMLE route), natural-course mean, PAR, PAF | Díaz, Carone & van der Laan (2016), Section 2 and eq. (3) only | product remainders `E_0[(1 − π_0/π̂)(m̂ − m_0)]` and the arm-mean remainder (`point-treatment-tmle.md:318`). The package does not implement that paper's second-order kernel construction | no | `influence_curve` | — | — | none |
| Controlled direct effect | van der Laan & Petersen; `direct_effect.py:176` | product remainder | no | `influence_curve` | — | — | none |
| Known deterministic, dynamic and stochastic regimes | Robins (2004); Díaz & van der Laan (2013) | product remainder. Rules and densities must be declared known (`refuse_regime_densities`) | no | `influence_curve` | — | — | none |
| Learned treatment rule (CV-TMLE of the fold-average value) | van der Laan & Luedtke (2015), Theorem 6, Corollary 3 | C3 limiting rule and C4 fold-average product remainder (`point-treatment-tmle.md:663-668`). The rule is fitted on the estimated blip, but no regression conditions on it | **no** (C3 is a different non-regularity, already measured by the boundary study: coverage 0.894 and 0.895) | `influence_curve` | the boundary study reads C3 | `learned-rule-cvtmle-boundary` | none for this audit |
| Continuous and point modified treatment policies (MTP, lmtp style) | Díaz Muñoz & van der Laan (2012); Haneuse & Rotnitzky (2013); Díaz et al. (2023) | product of the density-ratio error and the outcome error. The policy is a declared known function | no | `influence_curve` | — | — | none |
| Incremental propensity-score interventions (IPSI) | Kennedy (2019) | every term of the remainder carries `(ĝ − g_0)`; there is a squared term and a cross term (`incremental.py:57-73`; `point-treatment-tmle.md:907`). The mechanism tilt (`fluctuation/mechanism.py`) uses `H_g = ∂m/∂g` and does not condition on a fitted index | no | `influence_curve` | — | — | none |
| Point and longitudinal MSM projections | Neugebauer & van der Laan (2007); Rosenblum & van der Laan (2010) | product remainder. Estimated designs and weights are refused (`msm.py:313-389`, texts at `:318` and `:354`) | no | `influence_curve` | — | — | none |
| LTMLE, end-of-study (in sample and cross-fitted), categorical, known stochastic policies, longitudinal MTP | Bang & Robins (2005); van der Laan & Gruber (2012); Díaz, Williams, Hoffman & Schenck (2023), Theorem 3 | sum over nodes of products. Each sequential regression regresses a generated *outcome* on the observed history `H_t`, never on a fitted index (`sequential.py:1-60`) | no | `influence_curve` (`few_cluster_plugin` below the floor) | — | — | none |
| Longitudinal survival and competing risks; point-treatment survival | Stitelman et al. (2012); Benkeser, Carone & Gilbert (2018) | sum of products over the hazard nodes | no | `influence_curve` | — | — | none |
| CV-TMLE: stacked, fold-evaluated, fold-targeted, clustered, repeated | Zheng & van der Laan (2011); Levy (2018); Chernozhukov et al. (2018) | a product rate on both nuisances (`cv-tmle.md:29`, `:407`) | no | `influence_curve` | — | — | none |
| Fixed and learned-nuisance weights (TMLE); clusters; few clusters | weighting and cluster pages | the interval conditions on the weights; clusters change the variance only | no | `influence_curve` or `few_cluster_plugin` | — | — | none |
| `StructuralNestedMean` (g-estimation of a linear SNMM), cross-fitted, any learner. Added 2026-10-22 by X82 part D | Lewis & Syrgkanis (2021), supplement Theorem 8 (arXiv Theorems 4 and 8) | node remainder `R_t = E[δ_{t,t} δ_q] − Σ_{j≥t} E[δ_{t,t} δ_{j,t}'] ψ_j`: a sum of products of out-of-fold nuisance errors. Every nuisance regresses an observed variable on `H_t`; none is fitted on an estimated index (`structural-dynamic-effects.md`, "The estimating equation") | **no** | `influence_curve` | not needed | the derivation on that page | none |
| `StructuralNestedMean`, `n_folds=1`, every learner a `GLM` | correct parametric nuisances | as above | no | `influence_curve` | — | — | none |
| `StructuralNestedMean`, `n_folds=1`, another learner | no source | no interval | no | `adaptive_baseline_plugin` | — | — | none |
| Omitted-variable bound | Chernozhukov et al. (2022) | refuses `drtmle` fits (`omitted_variable.py:186-188`, `:335`) | no | — | — | — | none |
| E-value, truncation curve, MNAR sweep, `variable_importance`, full-refit bootstrap | transformations of a fit | inherit the fit's interval | **inherited** on DR-TMLE fits only | the fit's status | — | — | carry the DR-TMLE contract correction into the pages for these consumers |

## 2. Why no registered cell can detect the term

| study | consistent-side nuisance | law | can it detect? |
| --- | --- | --- | --- |
| `drtmle` | GLMs, 10-fold cross-fit | Benkeser §5.1 law, H1 in both branches by symmetry (`DRTMLE-dr-validity.md` step 5) | no, at any `n` |
| `drtmle_stratified` | GLMs per stratum | the same symmetry per stratum | no |
| `multi_arm_drtmle` | correct multinomial GLM (`canonical_multi_arm_drtmle.py:248-251`) | non-H1 | conservative direction only. The coverage floor (0.90) never flags over-coverage; the SE screen (0.8 to 1.2) passes 1.04 |
| `drtmle_mar`, `drtmle_mar_multi_arm` | exact law tables | discrete `W` | no: H2, the term is identically 0 |
| `drtmle_composite` | exact law tables | discrete | no: H2 |

A detecting cell needs three things: a non-H1 law (continuous `W`, residual not a function of the
consistent index), a data-adaptive or deliberately slow consistent nuisance whose error breaks
the level sets, and a predicted term computed before the run, as `_drdr_predict.py` and
`_lra_mar_predict.py` do.

## 3. Simulation 1: the randomized missing-outcome path

Script `_lra_mar_sim.py` (own code), prediction `_lra_mar_predict.py`, summary
`_lra_analyze.py`, rows in `_lra_runs/`. It calls the shipped `cleverly.DRTMLE` at `572501b8`
(`cleverly.__file__` asserted under the temporary worktree), in one process with one thread.

**Law M.** `W1, W2 ~ N(0, 1)`. `A ~ Bern(0.5)`, known and passed as `treatment_probabilities`.
`π_0(a, W) = expit(0.4 + 0.2a + 0.6 W1 + 0.3 W2)` and `Q_0(a, W) = expit(−0.2 + 0.5a − W1 + 2 W2)`.
`Y` is recorded when `Δ = 1`. The outcome learner is a wrong GLM on `(A, W1)`, and
`L2(Q_0 − Q̄ − e_0) = 0.265` per arm, so the law is not H1.

**Fit.** `DRTMLE(randomized=True, cross_fit=False, guard=("Q","g"))`, so the route is
`randomized_missing_outcome`. The five reduced regressions are cubic polynomials in their scalar
designs.

**Settings.**

| setting | missingness learner | role |
| --- | --- | --- |
| `pislow` | correct GLM plus logit offset `2 n^-1/3 W2` | a slow learner whose error breaks the level sets of `g_0 = 0.5 π_0` |
| `piglm` | correct GLM | predicted conservative |
| `piknown` | the true `π_0` | H2 control: the term is identically 0 |

**Prediction** (`_lra_mar_predict.py`, at constant 1; the run uses constant 2, which doubles it).
The arm-1 term is −0.0084, −0.0052 and −0.0033 at n = 1k, 4k and 16k. Arm 0 is similar and has
the same sign, so the term nearly cancels in `ate`. The arm means `ey[a]` are the witnesses.

**Results** (`_lra_runs/summary.log`; committed copy with commands and seeds: `reviews/rm40/lra_summary.log` on `agent/beta-rm40a`, commit 4da8ce36). Bias/SD uses the empirical SD of `psi`. `term/SD` is the
in-sample proxy of the eq. (21) term, built from the true law and the *initial* `Q̄_n`. SE
ratio = mean SE / empirical SD. The status is `influence_curve` in every cell.

| setting | n | R | estimand | bias/SD (MC SE) | `term/SD` | SE ratio | coverage (MC SE) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `pislow` | 1,000 | 300 | `ey[1]` | −0.24 (0.06) | −0.58 | 0.88 | 0.893 (0.018) |
| | | | `ey[0]` | −0.34 (0.06) | −0.69 | 1.00 | 0.940 (0.014) |
| | | | `ate` | +0.05 (0.06) | +0.04 | 0.92 | 0.940 (0.014) |
| `pislow` | 4,000 | 200 | `ey[1]` | −0.60 (0.07) | −0.89 | 1.07 | 0.920 (0.019) |
| | | | `ey[0]` | −0.52 (0.07) | −0.92 | 1.04 | 0.915 (0.020) |
| | | | `ate` | −0.03 (0.07) | +0.06 | 1.06 | 0.960 (0.014) |
| `pislow` | 16,000 | 60 | `ey[1]` | −0.98 (0.13) | −1.06 | 1.10 | 0.850 (0.046) |
| | | | `ey[0]` | −0.84 (0.13) | −1.00 | 0.98 | 0.867 (0.044) |
| | | | `ate` | −0.01 (0.13) | +0.06 | 0.98 | 0.967 (0.023) |
| `piknown` (H2) | 4,000 | 150 | `ey[1]`, `ey[0]`, `ate` | −0.02, +0.05, −0.05 (0.08) | 0 | 1.01, 1.05, 1.01 | 0.973, 0.960, 0.940 |
| `piglm` | 4,000 | 150 | `ey[1]`, `ey[0]`, `ate` | +0.03, −0.26, +0.21 (0.08) | −0.02 | 0.93, 1.03, 1.00 | 0.933, 0.947, 0.947 |

How to read the rows:

- **Slow `π̂`.** The arm-mean bias grows with `n`: by a factor of 4.1 (`ey[1]`) and 2.5 (`ey[0]`)
  from 1k to 16k. Coverage falls to 0.85 and 0.87. The SE ratio stays near 1, so the failure is
  bias, not variance. At 16k the bias matches the initial-`Q̄_n` proxy (−0.98 against −1.06). At
  smaller `n` the proxy overstates the bias. A refinement probe at n = 4k, R = 40
  (`_lra_mar_probe_targeted.py`, `_lra_runs/sim2.log`, tracked in the plans repo; RM40a does not commit it) uses the targeted `Q̄*`, which is what the
  drift reads. It gives −0.76 and −0.91 against a bias of −0.63 and −0.73, with an MC SE of about
  0.16. The `D_Y` equation's share of the term is about 0 on this law (`_lra_mar_predict2.py`).
- **`ate`.** The slow error moves both arms' missingness the same way, so the arm terms cancel in
  the contrast. A slow error that differs by arm would bias `ate` as well. The arm means are
  reported estimands with their own intervals, so the arm rows are the witness.
- **Known `π` (H2).** Calibrated: no bias, SE ratio 1.01 to 1.05. With the known `g_A`, this is
  the one missing-outcome configuration in which the term is identically 0.
- **GLM `π`.** No conservative excess is visible at this R. The projection gain `c' I^-1 c` is
  law-dependent and may be small here. The arm-0 bias of −0.26 SD (3.1 MC SE) is not explained by
  the term (`term/SD` −0.02). It may be a finite-sample effect of the wrong outcome regression. I
  did not pursue it, and I make no claim from this row.

Time: 8.5 minutes for simulation 1 (160, 180 and 168 s) and about 6 minutes for simulation 2 (the
two controls and the probe). Each ran in one process with one thread, under 1 GB. Two of the three
permitted simulations were used.

## 4. What this does not cover

- I did not re-read Benkeser, Cai & van der Laan (2020) or Benkeser et al. (2017). Those readings
  are the ones in the three source notes.
- The Díaz & van der Laan (2017) reading is from the arXiv v1 text at `_f4_diaz2017.txt`
  (Appendix A.1, eq. (14) to (21); Lemma 1; Lemma 2). Lemma 2 bounds a kernel regression on `ĝ`
  against `E[· | g_1]`. That is a different comparison and may hold under smoothness. The defect is
  in the Theorem 1 proof, which conditions on the pair `(g_0, ĝ)`.
- The mirror term on law M is small (predicted about 0.1 SD at n = 4k, `_lra_mar_predict_mirror.py`),
  so I did not simulate it. Its structure is the same as `R̃_5`.
- I did not simulate the composite route or the bivariate reduction. Their exposed regressions
  (`Q_r` on `g_n`) are the ones already simulated.
- One check would need journal access: the published versions of WP302 and WP356 were not read
  (as in the source notes).
