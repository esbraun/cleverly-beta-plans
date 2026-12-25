# X336 plan rev 1: review 1

**Verdict: amend then implement.** Plans commit read: `1854aa3d`. Code read at cleverly-tmle `36e56a91`. "Prototype" is the checkout of `probes/prototype.patch`.

Counts: **2 blockers, 6 majors, 7 minors, 1 nit.**

The four gaps are real, and withholding empty and constant cells is right. The variance rule needs a change. The corrected curve in a replicate form is not unbiased, and the plan's own identity test and dense-width gate would fail on it. B1 gives a rule that works in the cases tried.

The scratch scripts are in `/tmp/x336rev`. Each command below ran from there with `OMP_NUM_THREADS=1`, and `PYTHONPATH` set to the `src` of the prototype or of main.

## Verified plan claims

| claim | verdict |
| --- | --- |
| The linearized variance reads the uncorrected curve on replicate fits (`tmle.py:11384-11391`, `estimator.py:6952`, `effect_curves.py:2402`) | verified |
| `_centring_factor`, `correct`, `correct_working_model`, `PointLeverage`, `_corrected_coefficients`, `_msm_estimates`, `with_linearized`, `uncentred_estimates` at the cited lines | verified |
| `make_estimate` overwrites `reference_df` on replicates (`influence.py:5038-5049`); the test's `recorded` excludes replicates (`effect_curves.py:295`) | verified |
| The score route lacks the constant-cell rule and corrects only the calibration (`effect_curves.py:2401-2450`, `2546-2552`) | verified |
| No replicate variance divides by a unit's share | verified, but the conclusion drawn from it is false (B1) |
| JK1 at equal units equals the clustered variance exactly (T1) | **false** (B1) |
| Each replicate form of the corrected curve has expectation $\sum_g \operatorname{Var}(T_g)$ | **false** for fitted totals (B1) |
| $\nu = \min(\nu_{design}, K-1)$ | **too large** when thin units share a stratum (M1) |
| Risk difference: derivative $-2(s-\hat\tau_{ATE})$, the plug-in piece, and the log-ratio loadings | verified by hand. $c$ minimizes the constant's risk, so it adds no term |
| $\omega$ lies in the fluctuation's span, on both scales | verified. The difference span is $(1,s)$. The log-ratio columns hold both arm constants and $(\ell_t(s),\ell_r(s))$ (`effect_curves.py:1984-2009`). It holds to 1e-3 on a reduced-span fit, which is already experimental |
| Joint patterns are read "when their number equals the rank of the pooled span" | **wrong rule** (M4) |
| A pair-stratified coefficient without degrees of freedom "is withheld" | **understated**: the whole fit is withheld (M5) |
| Under a refit, 3 to 39 deciding units give a t (T6) | **false** for BRR, and at 3 units for JK1 (M6) |
| `replicate_weight_*` studies report no projection | verified: a search of their files for `msm`, `ConditionalContrast` and `assess_score` finds nothing |
| `few_cluster_floor*` studies use the jackknife without a projection | verified. The plan does not name them, but they are unaffected |
| `with_linearized` "carries the rule" for learner assessment (`_learner_assessment.py:754`) | **false** on a refit fit (m1) |
| The linear-remainder verdict | verified. No regression on an estimated index is added and no estimate changes |

## Blockers

**B1. The corrected curve is not unbiased in a replicate form, and T1 and T2 fail as written.** (Section 2; T1 to T3 and T8; row check b.)

The correction gives $E[T_g^2]=\operatorname{Var}(u_g)$, but the fitted totals sum to 0. The plan calls their correlation weak. Among $K$ thin units it is about $-1/(K-1)$, and a form that subtracts stratum means already pays for it. So the leverage is counted twice wherever thin units share a stratum.

`exact.py` computes the exact expectation of the variance over the truth, for a difference of two cell means with iid rows:

| design | first-order | corrected, no factor (plan) | corrected, factor kept |
| --- | --- | --- | --- |
| JK1, 40 unequal units, 7 thin | .874 | **1.026** (= 40/39) | .992 |
| JK1, 8 equal units, 4 thin | .857 | **1.143** (= 8/7) | 1.000 |
| JKn, BRR, Fay: 7 thin units in 7 pairs | .857 | 1.005 | .971 |
| JKn, BRR, Fay: 8 thin units filling 4 pairs | .997 | **1.138** | 1.095 |
| JKn, BRR: 4 thin units filling 2 pairs | 1.000 | **1.303** | 1.270 |
| JKn: 4 thin units filling one stratum of 4 | 1.000 | **1.303** | 1.270 |

- At equal units, JK1 equals the clustered variance with the factor **kept**, not dropped. On an in-sample `TMLE(msm=)` fit with the prototype, `t1.py t1` gives a JK1 over clustered variance ratio of 1.0126582278 for all four coefficients, which is 80/79. T1 asks for equality to 1e-10. The mutation "keep the factor" is the version that passes it.
- T2 asserts that the mean equals the truth for JK1, JKn, BRR and Fay. It fails on every row above.
- Where the thin level fills its strata, main's variance is already unbiased and the plan inflates it. A level that is a property of the stratum, such as a region or urban area, is common in survey data.
- `mse=True` and `mse=False` agree to four decimals in every balanced design, and the nonzero mean of the corrected curve has no visible effect with unequal units. No finding on those two parts of check b.

*Remediation.* Match the correction to the form. Let $V$ be the working covariance of the coefficient vector and $E_1$ the working expectation of the design's own quadratic form on the first-order totals. Both are $p \times p$ and follow from the per-unit matrices that `correct` holds. Use the first-order curve times $C^\top$, with $C E_1 C^\top = V$. Every coefficient, contrast, band and covariance is then unbiased under the working law for that design. `cover2.py` tries the scalar case with M1's degrees of freedom: coverage is .951 to .965 on seven layouts, where the plan gives .941 to .967.

If the plan's curve is kept instead, state its expectation (between 1 and about $K/(K-1)$, and $J/(J-1)$ for JK1), rewrite T1 to T3 and T8 to those values, and gate the filled-stratum case (M2).

**B2. The dense-width gate of the new study is red by construction.** (Section 5.)

The gate asks that dense estimates widen by less than .5% (`WIDTH_LIMIT = 1.005`, `projection_thin_cells.py:319`). `width.py` fits the pilot's cells on the same seeds under the prototype and main, 12 seeds a cell and 6 for LTMLE. The mean SE ratios are:

| cell | dense estimate | ratio |
| --- | --- | --- |
| dense cell, JKn | intercept, V | 1.0071, 1.0069 |
| `proj_jkn`, `proj_brr` | intercept | 1.0067, 1.0066 |
| `msm_boot` | 1, a | 1.0065, 1.0069 |
| `ltmle_jkn` | 1, d | 1.0069, 1.0075 |

This is B1's double count: $\sqrt{80/79}=1.0063$. The plan says that a failed width gate stops the merge, so the study cannot pass.

*Remediation.* Fix B1, which removes the .63%, and measure the ratio again before the declaration. Do not raise the limit.

## Majors

**M1. The cap ignores the strata of the deciding units.** $\nu_{design}$ counts the units with any nonzero curve row. A coefficient such as V reads every unit, so it is 40 in the study's designs. When thin units pair up, each pair gives one degree of freedom. `cover.py` (200,000 draws, 80 units, pairs unless stated) gives:

| thin units | plan's $\nu$ | true df of the form | SE ratio, plan | coverage: plan | cap only | main |
| --- | --- | --- | --- | --- | --- | --- |
| 7, in 7 pairs | 7.4 | 7.1 | 1.001 | .951 | .938 | .902 |
| 4, filling 2 pairs | 3.4 | 2.2 | 1.148 | .944 | .928 | .844 |
| 6, filling 3 pairs | 6.0 | 3.4 | 1.089 | .941 | .928 | .884 |
| 8, filling 4 pairs | 8.9 | 4.8 | 1.063 | .942 | .931 | .905 |
| 14, filling 7 pairs | 19.4 | 10.0 | 1.033 | .945 | .938 | .930 |
| 8, two strata of 4 | 8.9 | 7.2 | 1.063 | .956 | .946 | .918 |
| 4, one stratum of 4 | 3.4 | 3.2 | 1.148 | .967 | .954 | .875 |

The inflated variance hides part of the error, so fixing B1 alone would lower coverage. *Remediation.* Take the Satterthwaite degrees of freedom of the design's form under the working covariance, $(\operatorname{tr}S)^2/\operatorname{tr}S^2$, combined with the bootstrap's Monte Carlo term. Apply the 3 and 40 thresholds as they stand, and say which count they read. Add a filled-pair case to T6.

**M2. No cell can see B1 or M1, and the red-cell fallback ships an interval that fails the same gate.** `pilot.py` draws the thin units at random among 80, so they rarely share a pair, and there the plan's rule works. The 20,000-fit BRR pilot reads .948 for that reason. The declared fallback for a cell above its band is "the cap and the withholding only". That interval covers .928 to .938 on five of the seven layouts of M1, below the .94 floor, and nothing gates it.

*Remediation.* Add a gated JKn or BRR cell whose level fills whole strata, for example 8 units in 4 pairs, and pilot it first. Change the reading of a cell above its band to a return to the plan, or gate the fallback too. Remove the claim in section 9, question 1, that the cap alone covers .945 to .96, or limit it to one unit a stratum.

**M3. The joint test would read the clustered law on a stratified design.** Line 7 of section 3 passes replicate fits to `_joint_law`. That law takes $S$ as the sum of squares of independent units' corrected totals (`docs/technical-reference/inference.md`, "Joint test of projection coefficients"). A JKn or BRR covariance is a sum over strata, with about half the degrees of freedom for filled pairs (M1), and a bootstrap covariance adds the noise of its draws. The Hotelling bound reads 40, so it does not protect a thin term. T8 checks only JK1 at equal units, where the two laws agree up to $J/(J-1)$.

*Remediation.* Draw $S$ through the design's own form, or refuse the test on a stratified design when a tested term is thin and say why. Add a size check of T8 on a filled-pair JKn design.

**M4. The risk difference's cell rule misses an empty joint cell and can withhold a sound paired row.** (Row check d.)

- *Wrong interval shown.* Take two binary scores, with no untreated row where $s_1=1, s_2=0$. The paired weight there is $-2$. Neither score alone has an empty cell, and the joint span has rank 3 for 4 patterns, so `empty_cells` returns nothing in all three calls (`paired.py`). On main, `score2.py 60` covers .13 for `risk_difference[S - S2]`, with bias -.24 and SE .067. The plan's rule leaves it shown. Its documented limit, "a score with more values than the span has terms", does not cover two binary scores.
- *Sound row withheld.* If $s_1=1$ only where $s_2=1$, an empty cell at $s_1=1$ has paired weight 0. A rule read from each score alone flags it.
- *Log-ratio scale.* The pooled span's rank counts both arms: `rank.py` gives rank 4 for a binary score (2 patterns), 5 for a three-valued one (3) and 6 for two binary scores (4). So "patterns equal rank" is false for a saturated score. "More values than the span has terms" would treat a three-valued score as saturated.

*Remediation.* The risk weights are known functions of the scores, so no saturation argument is needed for them. For scores with few distinct values, form the joint patterns, evaluate the loading of each risk row at each pattern and arm, and withhold the row where that loading is nonzero at an empty or constant cell. Keep the rank test, against the two columns $(1,s)$, for the calibration only. Add three tests: an empty joint cell, nested scores, and the log-ratio scale. State the number of values beyond which the check stops.

**M5. One coefficient without design degrees of freedom withholds the whole fit.** (Acceptance criterion 2.) The plan says "a coefficient ... is withheld" and calls it conservative. `replicate_estimates` gives `no_cluster_variance_plugin` to every estimate of the fit when any has a df below 1 (`replicate.py:910-932`). `t1.py cells` fits a JKn design with an indicator-coded working model whose thin level sits in one unit of 7 pairs. All four coefficients lose their intervals, the two dense ones included, on main and on the prototype. With an empty arm at that level the dense cells are withheld too, while the empty one takes `few_deciding_units_plugin`. The same data under BRR keep every interval.

*Remediation.* Let a coefficient that carries a deciding record take its own withheld status, and keep the fit status for a design whose own df is below 1. Test it with an indicator-coded model under JKn. If this stays out of the row, correct the sentence, document it, and narrow the acceptance criterion.

**M6. Inside refits, X319's cap already withholds sound estimates, and T6 is false.** (Row check c.) A refit runs without `replicates`, with the units as clusters, so it applies X319's rule. `few_deciding_units_plugin` is a parameter status, so `refit_withheld` counts the refit as failed (`replicate.py:942-973`, `cluster_jackknife.py:624-653`). `t1.py refit` gives the same statuses on main and the prototype:

| thin units | JK1 refit | BRR refit |
| --- | --- | --- |
| 3 | both thin terms withheld | every coefficient withheld |
| 4 | V withheld, A V shown | both thin terms withheld |
| 5 | shown | both thin terms withheld |
| 8 | shown | both thin terms withheld |

A half-sample replicate leaves about half the units, so BRR withholds at 8. The refit's point value is defined there. Its few units say only that its own variance cannot be read, which the refit variance never uses. X336 does not add to this, so nothing shown today is newly lost inside a refit. But the plan claims a t from 3 to 39 units and lists failed refits as "untouched".

*Remediation.* Have both `refit_withheld` functions count this status as failed only when the refit reads an empty or unread direction, where its point value is extrapolated. Test BRR with 8 thin units, and an emptied cell as the control. Then T6 can hold.

## Minors

- **m1. Learner assessment on a refit fit mixes two curves.** `_unit_se` promises the variance that a share-1 refit reproduces. After this row a refit fit stores the first-order curve and its linearized refits carry the corrected one, so the unit is 7% to 10% short on a thin term (`width.py`: 1.07 to 1.11). Store the linearized corrected variance on the refit record, or compute it there.
- **m2. `assess_score` ignores `replicate_variance="refit"` and `cluster_variance="jackknife"`.** `_check_score_settings` (`study.py:5909`) has no check. `silent.py` gives the same variance to every digit with each option on and off (.002514455989798634; .0025261913828939116). Section 1 item 2 names these routes. Refuse both options before any learner.
- **m3. A coefficient below 3 units under a refit** is dropped before the refits are read (`replicate.py:1014`), so it keeps `few_deciding_units_plugin`. "`replicate_refit_plugin` ... still win" is wrong in that case. State the precedence and test it.
- **m4. Two scores' plug-in pieces are correlated.** As separate pieces they give the paired row a deciding variance that is a sum, not the variance of the difference. Pass them as one piece with two residuals, as `working_model_piece(causes=)` does. Assert the paired count in T10.
- **m5. T9 cannot hold on `LTMLE(msm=)`.** Its centring check leaves working-model coefficients unchecked (`estimator.py`, docstring of `_longitudinal_centring_warning`). Name the routes that T9 covers: point, SDR and IPSI.
- **m6. Studies.** `conditional_projection` has an `assess_score_2k` group (`conditional_projection.py:496`, `900`) that the plan does not classify. Give it a *stands* or *unaffected* reading with the two score studies.
- **m7. Docs list.** The blip text is in `blip-projections.md:264`, not `structural-dynamic-effects.md`. Also missing: `longitudinal-tmle.md` (its replicate table, "linearized" and "reference and bands"), `architecture-invariants.md:343`, and the docstrings at `targets/base.py:593`, `tmle.py:11380`, `effect_curves.py:550` and `longitudinal/msm.py:563`, which say that replicate variances price leverage themselves.

## Nit

- **n1.** The section called "Size of the joint test" is titled "Joint test of projection coefficients".

## The checks

| check | result |
| --- | --- |
| 1. code claims | verified, except the rows marked in the table |
| 2. theory | B1, M1, M3. The linear-remainder verdict passes |
| 4. scope | M4, M5, m2. No choice trades statistical quality for study time |
| 5. tests | T1 and T2 fail under the plan's own rule (B1); T6 (M6), T8 (M3), T9 (m5) and T11 (M4) need changes. The other mutations can fail |
| 6. studies | B2, M2. The control fails its band as designed, and the size rule is sound |
| 7. plots and assessment | m1. Otherwise no finding |
| 8. docs | m7, n1 |
| 10. nuisances | no finding. GLM learners with the law's terms, a declared propensity, and no key or gate that reads a learner |
| a. routes | m2. The other entry points of `correct` are the working models, hazard, blip, contrasts, DR-TMLE projection and score, and the plan lists them all |
| b. exact expectation | B1 |
| c. refits | M6. No new withholding inside a refit |
| d. risk difference | M4 |
| e. untouched studies | m6. The three replicate-weight studies report no coefficient |

## Open questions

1. **Correct the variance, or only cap?** Correct it, but with the design's own form (B1) and degrees of freedom (M1). The cap alone covers .928 to .938 on five of the seven layouts of M1.
2. **Include the risk difference?** Yes, with M4's rule.
3. **Put the cells in `projection-thin-cells`?** No, for the reason given. Add the filled-stratum cell to the new study.

## Limits of this review

`exact.py` and `cover.py` use a difference of two cell means with Gaussian iid rows, not full TMLE fits. `t1.py` and `width.py` confirm the $J/(J-1)$ part on real fits. The filled-stratum part was not run as a TMLE coverage simulation, so M2's cell needs a pilot. The pilot of the score cell had not finished, and its numbers were not reviewed.

## Remediation

Plan rev 2, written by the row's session.

| finding | answer |
| --- | --- |
| B1 | Fixed. Section 2 now matches the correction to the design's own form, as proposed, in matrix form for every piece. Checked exactly on 11 layouts (`probes/cov3.py`) and piloted. T1 to T3 are rewritten |
| B2 | Fixed by B1. On the same samples the dense SEs now move by about .1% |
| M1 | Fixed. Satterthwaite degrees of freedom of the design's form (section 2); T6 has filled pairs |
| M2 | Fixed. New gated cell `proj_fill`, piloted (.954 against .898 on main). No failed gate ships a part of the change |
| M3 | Fixed. The joint law is drawn through the design's form; T8 tests its size on filled pairs, and `proj_fill` gates it |
| M4 | Fixed. The risk rows read their known loadings on the joint patterns, up to 10 patterns; T11 has the three cases |
| M5 | Fixed. The nonzero-row count is replaced by the form's own degrees of freedom, so it cannot withhold a fit; T6b |
| M6 | Fixed. A refit counts as failed only when its point value is extrapolated; T6 |
| m1 | Fixed: section 3, line 10 |
| m2 | Fixed: both options are refused; T13b |
| m3 | Fixed: section 3, trap 6 |
| m4 | Fixed: one piece with two residuals; T10 |
| m5 | Fixed: T9 names its routes |
| m6, m7, n1 | Fixed: sections 5 and 7 |
