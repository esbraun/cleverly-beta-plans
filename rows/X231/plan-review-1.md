**Verdict: amend then implement.** The choice (HC2-type correction, unchanged df, warning at 10, floor at 5) is right for unclustered, equal-weight fits. The clustered variance, two theory sentences, the study sizes and the test claims need changes first.

Counts: 2 blockers, 5 majors, 9 minors, 3 nits.

# X231 plan review 1

Reviewed: plan.md rev 1, scope.md and pilot/ against cleverly-tmle `4940e26b`. Scripts and commands are in the last section. `S` is `src/cleverly/longitudinal/structural.py`.

## Verified claims

| plan claim | result |
| --- | --- |
| `S:709-752`, `720-734`, `737-752`, `770-789`, `1093`, `1124-1156`, `2597-2617`, `2619-2690`, `3204`, `3656` | each holds the code the plan describes |
| `_carrying_curve` counts rows whose curve is not 0 | true (`influence.py:2093`), unclustered only |
| unclustered SNMM of a binary outcome reads the normal reference | true (`effective_df`, `influence.py:2136`) |
| exact expansion; bias formula for fixed `M_i`; `sum M_i = I`; T x T equals P x P | derived; `sum M - I` is 7e-14 or less, pilot form check 3e-13 or less |
| `M_i` block triangular, eigenvalues in [0, 1] | derived and checked: 0 to 0.1666 on the rare laws |
| K at least 6 follows from the floor | derived: `K m / (K + m) < K`, so K = 5 refuses. Conditioning on K >= 6 loses nothing |
| plain ratio 0.913, mean ratio 0.913 x 0.952 | 0.9129, 0.9515, product 0.8686 (audit 0.871) |
| cell-floor `glm_k10`, [10, 20) mean coverage 0.9511 | reproduced |
| P(K >= 6) = 0.000682 | reproduced |
| uncorrected 0.932 passes with probability below 1e-6 | 2e-16 |
| 0.947 passes above 0.995 at R = 30,000 | 0.9962, but see M1 |
| linear-remainder check | **passes**: every nuisance regresses an observed variable on `H_t`; the docs page says so |

**Cause.** Established for the audit law and its mirror. With the *true* nuisances plugged in (24,000 draws each), the shortfall is still there and the correction removes it:

| law, estimate | plain coverage, rms SE / SD | corrected |
| --- | --- | --- |
| rare A2 = 0, first blip | 0.9331, 0.914 | 0.9475, 0.996 |
| rare A2 = 0, modifier | 0.9343, 0.913 | 0.9485, 0.996 |
| rare A2 = 1, modifier | 0.9342, 0.918 | 0.9498, 1.001 |
| rare A2 = 1, contrast | 0.9351, 0.921 | 0.9508, 1.004 |
| rare A2 = 1, level of `a` | 0.9346, 0.919 | 0.9501, 1.003 |

For r04b, and for flexible learners, the cause is only consistent with the data (m1).

## Blockers

**B1. The clustered path would correct twice.** The plan never mentions that `influence_variance` (`src/cleverly/inference/cluster.py:196-256`) is already a delete-one-cluster jackknife (CV3) that divides by `1 - s_g`. The plan applies `(I - M_g)^{-1/2}` to the curve and then passes it to that rule. On a one-node slope with 20 clusters (20,000 draws, MCSE 0.01), variance over truth:

| design | shipped | with the plan's correction |
| --- | --- | --- |
| 20 equal clusters | 0.997 | 1.049 |
| 16 clusters of 10, 4 of 60 | 1.045 | 1.157 |

The section 2 cluster claim is therefore false for the reported number. `s_g` is a row share, so CV3 alone does not repair a thin cell; with 9 thin rows in 9 of 200 clusters the uncorrected sum reads 0.893 and the corrected sum 1.001.
*Remediation:* state one variance for clustered fits. Either pair the corrected curve with the plain sum of squared cluster totals, or scale out the CV3 factor. Check bands and `covariance()` use the same form. Add a test that fails on the double count with unequal clusters, and one thin-cell clustered witness.

**B2. Two theory sentences are false.** Section 2 says the correction is unbiased in "the homoskedastic case" and "in general removes the leading term". Neither holds outside one node with equal weights. Fixed design, homoskedastic residuals, expected variance over truth:

| design | plain | corrected |
| --- | --- | --- |
| one node, equal weights | 0.964 | 1.000 |
| two nodes, n = 60, first blip | 0.986 | 1.021 |
| one node, lognormal weights, n = 60 | 0.860 | 0.956 |
| thin cell, 9 weighted rows, Kish count at least 5 (243 designs) | mean 0.766 | mean 0.943, lowest 0.845 |

The remaining term is `-(V_i M_i' + M_i V_i)/2 + M_i V M_i'`, the same order as the one removed unless `V_i = M_i V`. Also, `M_i` holds the later treatment, so at node 1 the scores need not have mean zero given `M_i` (r04b, where A2 reads L2). The argument that does hold: the thin cell enters through the last-node scores, which are mean zero given `(H_t, A_t)`, and there `M_i` is close to 1/K. All three audit-type designs give 1.000.
*Remediation:* claim unbiasedness for one node with equal weights, and near-exactness for a thin cell of equal-weight rows. Say that weighted fits improve but stay low. `G42.weighted` is a supported row, so put this in its limits and add the weighted design as an algebra test.

## Majors

**M1. The rare cells do not reach the 0.90 joint pass probability.** The plan sizes at an assumed coverage of 0.947. The pilot's own pooled values are lower for two targets.

| target | pooled fits | corrected coverage | pass at that value, R = 30,000 |
| --- | --- | --- | --- |
| rare0 first blip | 7,996 | 0.9471 | 0.997 |
| rare0 modifier | 7,996 | 0.9451 | 0.885 |
| rare1 modifier | 3,118 | 0.9496 | 1.000 |
| rare1 contrast | 3,118 | 0.9439 | 0.607 |
| r04b, both | 3,998 | 0.9500, 0.9507 | 1.000 |

The product is 0.54, and 0.36 after averaging over pilot error. At 0.947 for all six it is 0.977. The true-nuisance values (0.9475 to 0.9508) suggest the correction is fine and the size is the problem.
*Remediation:* use R = 60,000 in the three rare cells: pass 0.996 at 0.945 and 0.946 at 0.944, with the uncorrected 0.9355 below 1e-12. Compute the joint probability from the pilot's distribution, not from 0.947. Do not widen the gate to 0.935: the uncorrected 0.9355 would then pass 1% to 2% of the time.

**M2. `bands` has no size, and its SE-ratio gate is not reachable on the spline arm.** No R is given; 10 CPU-hours is about 5,250 fits in each of 24 cells. I projected the correction on the committed cell-floor draws. Spline r04 at n = 500 reads a corrected ratio of 0.952 with 99% limits 0.929 to 0.978. It passes the [0.93, 1.07] gate with probability 0.16 at R = 2,400, 0.40 at 5,250 and 0.98 at 20,000. The same draws read 1.007 with the GLM, so the gap is learner error, and gating it breaches point 3 of the nuisance standard. Coverage is safe: 0.950 to 0.963 projected.
*Remediation:* gate the GLM arm on both rules. Report the spline arm, or gate only its coverage. State R per cell and include `bands` in the joint probability.

**M3. The statement that W2 stays exact is false.** W2 reads `result.covariance()` and `contrast.std_error` (`tests/unit/test_structural_econml_parity.py:102-105, 173, 201`), which become corrected. I ran both files with the plan's correction patched into `_estimates`: 12 failed, 193 passed. Ten are W2. Two are W8, including `test_w8_the_variance_sums_the_curve_within_a_cluster`, which asserts equal curves with and without `id=`. The unpatched tests pass. W3 stays exact only if `_solution.psi_curve`, `mu0_curve` and `_level_curve` remain pure: the test reads all three, and section 3 changes the last two.
*Remediation:* rebuild W2 from the pure curve and say in the docs that EconML parity covers the uncorrected sandwich. Keep a pure and a reported version of `mu0` and level curves. Rewrite the W8 curve assertion. Keep M6's mutated source line in step.

**M4. Two registered studies on the changed path are missing.** `refuter_calibration_longitudinal` fits `StructuralNestedMean` in cell SN1 with gates that read its SE (`refuter_calibration_longitudinal.py:553`; negative-control z, subset rho). `blip_projection` fits it in `snm_s` and `snm_p0` (`blip_projection.py:986-987, 1028`), as descriptive rows. Both should stand: n is large and cells are dense, so the SE moves by about P/2n.
*Remediation:* add both calls, with a paired probe of SN1's subset rule (14 of 200 against a limit of 17).

**M5. No evidence covers clustered or weighted fits near the floor.** Both are supported rows, the correction changes both, and B1 and B2 show both behave differently. The study has neither.
*Remediation:* add one weighted and one clustered thin cell, reported if not gated, or state in both rows' limits that near-floor calibration was not measured.

## Minors

**m1. "The nuisances play no part" is too strong.** On the cell-floor draws in [5, 10), r04 at n = 500 reads an uncorrected ratio of 0.936 with the GLM and 0.884 with the spline. Limit the sentence to correct parametric nuisances and cite the true-nuisance run above.

**m2. `check_model` would compare a corrected curve with an uncorrected one.** Where the two contrasts nearly coincide, the difference gains a spurious variance of 0.009 (K = 6) or 0.003 (K = 10) of the contrast variance. `RANK_FLOOR` is 1e-6, so a check that now reports no information could report a p-value. Read the pure curve there, which also keeps the published size table valid. Section 6 says validation answers are unchanged; that is true only with this fix. I did not simulate the check's size.

**m3. The repeated-split call is likely to change.** Projecting on the three named arms of `spline_k2_r11` in [10, 20) gives coverage 0.975 to 0.979 and 99% upper ends 0.9792, 0.9831 and 0.9805. This scales the spread term too, so it is an upper bound; at half the widening they are 0.9771 to 0.9801. Above 0.98 the study's declared reading is `conservative` if the width ratio is at most 1.10, not a failure (`snmm_few_folds.py`, module notes). Use that rule, and probe [5, 10) too (upper ends 0.9806 to 0.9818).

**m4. Two ledger rows cannot be written.** A `recorded-before.md` row pins a `manifest.json`. `snmm_cell_floor` and `snmm_few_folds` have none. Put their note on the docs page. `structural_nested_mean_study` already has a row to extend.

**m5. A new refusal contradicts "every refusal unchanged".** The eigenvalue rule above `1 - 1e-8` refuses fits that run today, such as a feature carried by one cluster. List it under Ships, give it a code and a refusal-table row, and test it at one row and one cluster.

**m6. The reference mean and levels do not inherit unbiasedness exactly.** Their own terms also use the fitted blips. The effect is negligible here (level of `a`: 0.9501, ratio 1.003), so call it approximate. The level is as exposed as the contrast when A2 = 1 is rare, but no cell reports it. Report `ey_reference` and both levels in every cell.

**m7. The assessment answer is stale.** `assessment.py:695` tells users to read `smallest_eigenvalue` and `extreme_share`. Neither shows a thin cell. Add `limiting_cell` to that redirect; section 6 says nothing changes.

**m8. Docs and test list gaps.** Missing: `docs/examples/model-based-over-time.ipynb` with its `tutorial_semantics` module (it pins printed SNMM intervals; run the slow marker), the refuter-calibration and blip-projection evidence pages, the page's Memory section with the `DRAW`/`BAND` constants, the EconML parity README, and the `summary_fixtures`. The "Sources" table already cites Bell and McCaffrey and Imbens and Kolesár for the model check; do not extend that citation to the correction until someone reads them.

**m9. Withholding is not reported.** The acceptance criteria ask for refusal, withholding, warning and issuance. Section 5 omits withholding. Report it, zero or not.

## Nits

- `rare1` returned 3,118 of 8,000 attempts (0.390), so 30,000 fits need about 77,000 attempts, not 75,000. At R = 60,000, about 154,000.
- The (I - M)^-1 range is 0.954 to 0.959; the plan gives 0.956.
- I could not reproduce "SE ratios read 0.947 to 1.046". Correctly specified cells read 0.963 to 1.021. Cite the file and filter.

## Checks with no finding

- **Choice.** No better alternative. With correct nuisances the correction gives 0.9475 to 0.9508. (I - M)^-1 and the design df over-cover at 0.954 to 0.962. A higher floor refuses fits that calibrate. A label change would need a data-dependent support key.
- **Honest test.** The pilot chose among four candidates on the same laws. Fresh seeds, gates fixed first and excluded pilot draws make the study a fair test. `bands` is the only evidence from laws that did not choose the correction, so keep it.
- **Gates.** Two-sided and not vacuous. The mutation fails with near certainty.
- **Learner separation (`rare1`).** By the pilot note the failing regression is A1 x A2 on W, which reads no outcome; I did not trace each refusal. It shifts K (81% at K = 6 against 86%). Report coverage as conditional on return.
- **Sources.** The derivation needs none of the unread papers, and the plan says so.
- **Nuisance standard.** Points 1, 2 and 4 pass. Point 3 is M2.
- **`structural-nested-mean` studies.** Both stand: the change is at most 0.5% unclustered, and about 1% in variance for the 200-cluster law.

## Open questions

1. **Binary outcomes: yes, with a condition.** Set `curve_t_reference=True` only if the probe shows a shortfall, and only for interval scales that read it. Add a test for the bands, and claim no calibration.
2. **Repeated splits: yes.** The bias sits in each split's variance. Describe the route as conservative (m3).
3. **Dose nodes: yes.** Apply it, report `largest_share`, claim nothing.

## Acceptance criteria

| criterion | met |
| --- | --- |
| show the limiting decision and its coefficients; keep the learner-rate sentence | yes, after m7 |
| both rare directions, original workflow, dense control | yes, after M1 |
| refusal, withholding, warning and issuance apart from coverage, with error | no: m9 |
| prespecified calibration criteria; earlier blip checked | yes, after M1 and M2 |
| preserve identification and training-fold refusals | yes; m5 adds one |
| protect dense cases | yes unclustered; no for clustered fits until B1 |
| independent evidence for the change; published tolerance against nominal | yes, after B2 and M5 |

## Commands

Run in `/tmp/x231-review` with the repo venv and one BLAS thread. Each script prints the numbers quoted.

| command | gives |
| --- | --- |
| `python oracle.py 24000 rare10`, then `rare11` | the true-nuisance table |
| `python theory.py`; `weights.py`; `cl.py` | B2 table; weighted thin cell; clustered 0.893 and 1.001 |
| `python cv3.py` | B1 table |
| `python pilot.py`; `power.py` | M1 and M2 probabilities, from `/tmp/x231/*.json` |
| `python bands.py`; `k2r11.py`; `gap.py` | M2 and m1 projections; m3; m2 |
| `pytest -n 2 -p x231plug tests/unit/test_structural_econml_parity.py tests/unit/test_structural_nested_mean.py` | `12 failed, 193 passed` |
| `pytest -n 2` on ten structural and SNMM test files, unpatched | `585 passed` in 549 s, over the 5-minute limit |

`bands.py` and `k2r11.py` are projections: they widen each committed interval by `(1 - 1/k_eff)^{-1/2}`. That is right for one thin level (r04, complement, product) and too much for the balanced law.

## Remediation (plan rev 2, 2026-12-22)

All adopted, none rejected.

| finding | section changed |
| --- | --- |
| B1 | 2 (clusters: a factor that cancels the row-share jackknife, with measured table), 3, 4. The factor option was chosen over a plain sum because variance, covariance and bands then need no second rule |
| B2 | 2 (exact case stated, two remaining cases quantified), 4, limits of `G42.weighted` |
| M1 | 5: R = 60,000, a second excluded pilot, and a stop rule |
| M2 | 5: GLM arm gated, spline reported, R stated, `bands` in the joint probability |
| M3 | 3, 4 |
| M4, m3, m4 | 5, study table |
| M5 | 5, reported weighted and clustered cells |
| m1, m5 | 1 |
| m2 | 3, 4, 6 |
| m6 | 2, 5 |
| m7, m8 | 3, 6, 7 |
| m9 | 5 |
| nits | 1, 5 |
