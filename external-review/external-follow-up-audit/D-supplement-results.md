# D supplement review at deb6934a0ce41c0042e8c43c6571e70758535cf1

This is a source and deposit review at library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Study and canonical paths below refer to `tests/studies/` and `tests/canonical/` in that tree. The [original interpretation](D-scope-results.md) remains the record of the first reconciliation. The [supplement](briefs/D-supplement.md) refines the links. One **additional attribution candidate** arose while checking the red-cell disposition table. [G10 categorical vs continuous](reviews/D-supplement-challenge.md) gives the exact law, two canonical comparisons, public reproduction and its evidentiary limits.

## Accounting and controls

[Checks](runs/D-supplement/checks.json), [study records](runs/D-supplement/issues.jsonl), [weak links](runs/D-supplement/links.jsonl), [compact 77-row view](runs/D-supplement/weak.md). Every original check has a location. Each cell is counted once even if several support rows cite it. The 72 missing-method adapters were inventoried, including modules with no linked checks. The by-adapter inventory also includes modules that do expose declarations but have individual mismatches. Its totals include controls and diagnostics in the 72. A zero total is an empty subject property inventory, and an empty linked count means no linked *check*. Neither implies no primary evidence.

| Original check | Linked | Other | All |
|---|---:|---:|---:|
| Target mapped and n, requested R and role agree | 214 | 132 | 346 |
| Completed R plus recorded failures equals requested R | 20 | 16 | 36 |
| Different R with no lost draws | 0 | 4 | 4 |
| No independent map in this probe | 480 | 664 | 1,144 |
| Total | 714 | 816 | 1,530 |

The 694 absent single-cell declarations explain the simultaneous role and count flags. Two n values were already null. The other 20 linked R flags are the balanced rows below. The four registry flags are derived Riesz readings. There were no adapter exceptions, description errors, missing registered subject cells or mapped keys absent from the subject tables. A successful description lookup confirms only that the document reader knows the label.

All **16 controls** are true. In [the probe](probes/D/scope_supplement.py) `balance` changes one lost draw to two, `blank` removes the target and `duplicate` duplicates a declaration. `negative` rejects a control. `horizon` and `split` reject per-horizon and in-sample siblings. `projection` discriminates 2k and 4k designs. `optional_setting` rejects a missing projection group but preserves both G63 targets. `d07` requires the three in-sample targets, `d08` two controls and a diagnostic, `g46` no learned positive, and `transfer` only transferred readings for the two T58 rows. `sample_design` checks the declared case-cohort ATE and four design I targets. `failed` keeps the G34 failure, `multinode` the two G63 balances and `joint` both marginal and joint evidence for each G66 key. These are discrimination and retention checks, with no simulation or independent recalculation of verdicts.

## All replicate discrepancies

| Locations in the canonical tables | Actual accounting | Interpretation |
|---|---|---|
| `hazard_multinode/properties.csv` 14, 17–19, 58, 70 | 5,198 + 2 = 5,200 in six linked rows | G62 three-node calibration, power and joint coverage use the same base fit. |
| `hazard_time_varying_multinode/properties.csv` 15, 18 | 15,599 + 1 = 15,600 twice | G63 cross-fitted contrast and policy. The two declarations have no optional projection setting. |
| `structural_nested_mean_study/properties.csv` 90, 93, 96, 99 | 7,994 + 6 = 8,000 four times | G42 two-node M law, ATE, both blips and EY0. |
| `structural_nested_mean_repeated/properties.csv` 80, 86, 92, 98 and 83, 89, 95, 101 | 7,598 + 2 = 7,600 four times and 7,593 + 7 = 7,600 four times | Repeated fits use the unsuffixed labels. The `_k5` comparison is one five-fold split. Do not borrow a repeated variance verdict for a single fit, even where an unsuffixed citation also links G42.two_nodes. See `structural_nested_mean_repeated.py` lines 35–46, 115–117, 146–154. |
| `npcausal_stratified_incremental/properties.csv` 206–248 every third line and 252 | 1,999 + 1 = 2,000 in 16 unlinked rows | Fifteen stratum targets and one joint check. The T15 limit explicitly discloses the worst-case failure for V=0, odds ×2. |
| `multi_arm_drtmle/properties.csv` 5, 7, 11, 13 | 600 for each outer-rung coverage verdict, 73,000 per outer rung for fitting the slope | Both one-correct scenarios at n=2,000 and 8,000. `multi_arm_drtmle_properties.py` lines 72–85, 159 and 292 separate these budgets before grading. The middle rung already uses 600. This explains all four unlinked R mismatches. |

`evidence/property_failures.py` lines 416–418 and 2633–2644 apply the loss bound first and then the worst case of each gated clause. The 1% bounds appear in `hazard_multinode_properties.py` line 1154, `hazard_time_varying_multinode_properties.py` line 871, `canonical_structural_nested_mean.py` line 164, `structural_nested_mean_repeated.py` line 128 and `stratified_incremental_msm_properties.py` line 1242. The observed counts are within those bounds. All 20 linked balances have recorded true verdicts. An arithmetic balance cannot decide a clause. T15 demonstrates the distinction. These rows do not count independent loss events because one failed fit can affect several estimands.

## Every registry difference

All 267 extra subject rows come from summary builders. The registered grid enumerates draw-level cells. A positive summary may be a genuine gate even when absent from that grid.

| Study | CSV-only rows by family | Generating source |
|---|---|---|
| riesz-direct | 29 c1 edges, 5 oracle conditions, 12 outcome limits, 4 representer levels, 8 representer rates, 6 root-n rates = 64 | `riesz_direct_properties.py` lines 216–283, 285–327 append edge and representer summaries and fit three pairs of rate rows. |
| riesz-point | 68 c1 edges, 20 direct/analytic SE comparisons, 5 oracle conditions = 93 | `riesz_point_properties.py` lines 253–306. |
| riesz-regimen | 27 c1 edges, 12 direct/analytic SE comparisons, 7 oracle conditions, 58 unsolved-fit shares = 104 | `riesz_regimen_properties.py` lines 210–271. |
| riesz-weak-overlap | 4 response readings, 2 oracle conditions = 6 | `riesz_weak_overlap_properties.py` lines 161–229 and 235–263. |

The four linked extras were `riesz_direct/properties.csv` line 69 (arm-1 D-sieve representer level on DL-NA, n=4,000), lines 90 and 94 (reported-SE slopes on DL-MAR and DL-point ATE, 14,400 pooled records each) and `riesz_weak_overlap/properties.csv` line 7 (direct severe diagnostic response, R=3,200). The last measures the diagnostic flag under weak overlap. Its sibling `direct_moderate` is a coverage floor for ATE at n=2,000. See `riesz_direct.py` lines 105–115 and 155–170 and `riesz_weak_overlap.py` lines 72–78, 97–101. No severe-overlap interval license follows from a diagnostic-response success.

## What the 77 weak rows gained

Only the two learned G46 rows remain empty. Only two T58 stochastic rows rely entirely on the declared transfer from the combined fit. The other 73 have at least one retained candidate of another kind. The five unmatched study references are unchanged. G46 twice, G30.survival, T03.binary and D08 have individual dispositions [in the preceding review](D-scope-results.md#five-unmatched-citations). D08's two controls and one diagnostic survive as role evidence only.

**All six unknown-target rows** can be read from their source. None of the blanks was an additional marginal calibration.

- T47, two `drop_w1_z{0,1}__targeted` positives. `learned_rule_intermediate_properties.py` lines 80–83, 187–209 read `fitted.estimate(z)` against the same level's truth, with the untargeted control on that result, n=2,000 and R=1,200. These test targeting necessity. Learned and known calibration use R=20,000 and 10,000 respectively.
- T49.known, `heterogeneity__sharp_null` and `heterogeneity__slope_0.10`. `conditional_projection.py` lines 530–539 and `conditional_projection_properties.py` lines 12–16, 147–165 read the two-degree-of-freedom heterogeneity statistic and rejection at the registered alpha. Null n=2,000/R=2,400 and power n=4,000/R=1,000. The separate trial coefficient cells read the intercept, W1 and W3.
- G29.g1, g2_g5, g3 and g4, two rate readings each. `canonical_parametric_gformula.py` lines 102, 631–642, `parametric_gformula_properties.py` lines 790–796 and `evidence/property_verdicts.py` lines 585–607, 878–906 read empirical SD and reported SE slopes on the named contrast. G1 and G2 use treat-all minus treat-none, G3 the relapse contrast at horizon 4 and G4 shift-half minus natural. Each uses 1,000 draws at each of 2,000, 4,000 and 8,000. The published 8,000 and 3,000 are the maximum size and aggregate draws. G5 has no additional slope here.

**All 13 set-aside links** are accounted for. Three D07 `q_wrong_g_glm_cf` targets belong to stacked fitting. One weighted and one clustered G31 per-horizon cell belong to separate keys. One in-sample G34 dropout contrast is outside the five-fold key. The seven G29 Monte Carlo accounting checks cover G2 treat-all and treat-none, G5 both plus odds ×2, and G4 dose and shift. Their `n_draws_1` experiment concerns simulation accounting. Preserve it as related evidence outside the literal support citations. The G66 joint readings remain separate from coefficient-wise calibration. The G31 weighted contrast and clustered arm-0 risk remain single-target readings.

The 214 linked target maps with matching size, role and R comprise case-control 12, conditional projection 45, DR one-wrong 9, learned-rule comparators 26, learned-rule intermediate 4, point shift 3, projection compositions 42, projection evidence 14, projection methods 8, Riesz direct 11, point 4 and regimen 30, and two-phase 6. Among these, the three design II failures below remain failures. The six two-phase readings across four keys do not authorize inference on every returned target. Likewise, separate Wald and bootstrap coefficients are visible on T49/T50 in-sample, and the T49 collaborative point rows carry no interval warrant.

## Negative results and owners

Of 714 linked checks, 701 have raw true verdicts and **13 have raw false verdicts**. The following disposition references are in `evidence/support_dispositions.py`. They identify what the package records and do not regrade the evidence.

| Canonical property locations | Reader and decision |
|---|---|
| `drtmle` 11, 16, 17 | D01 treatment-correct first rung and the two one-correct arms, all n=1,500/R=800. Lines 432–459 limit the point claims. |
| `case_control_known_prevalence` 38, 44, 47 | Design II ATE, EY1 and RR, n=2,000 cases/R=3,600. Lines 1411–1441 record conservative intervals. EY0's own verdict passes. Design I OR is a separate coverage question. |
| `full_refit_bootstrap` 2, 3, 8 | Clustered ATE and five-fold ATE and EY. `canonical_full_refit_bootstrap.py` lines 50, 84–90 use n=1,500 or 1,000 with R=4,000 and 200 inner draws. `full_refit_bootstrap_properties.py` lines 280–301 and 304–335 use longitudinal fits for these cells. Lines 1145–1172 and 1543–1545 of the disposition source explicitly treat them as experimental outside T01.binary. The broad G01 links are inapplicable. G02 has no bootstrap kind and discloses the SE ratio. G05.in_sample has point only. |
| `tmle_mar_arm_indexed_cvtmle` 26, 40 | T26.three_arm low ATE and RR. Lines 1443–1461 retain the conservative-interval limit. |
| `weighted_ltmle` 13 and `weighted_lmtp_ltmle` 13 | G03 and G04 static weighted calibration. Lines 542–549 and 575–582 give separate ordinary and cross-fitted limits. |

The two **unlinked** raw failures are T15 above and `ctmle_oat_per_arm_parametric`'s `kappa_cubic__ate__corrected`, a conservative interval explicitly limited on C11.binary at lines 1486–1493. The 77-row screen also retains failures that were already classified without checks. T16.logit_binary's V=2 slope has a Wald shortfall. G29.g1 treat-all and G34.competing have row limits at lines 1175–1193. Do not add those three into the 13.

## Remaining mapping limits and targeted follow-up design

The 480 linked records without a generated target map include **90 fitted root-n slopes**. Treat these as transformations of the corresponding ladder, as in the G29 example. The remaining 390 comprise 266 interval calibrations, 17 joint families, 12 conservative coverage checks, one coverage floor, one bootstrap coverage check, 21 targeting checks, 17 double-robustness checks, 16 stratified and six other contraction checks, 12 corrected MAR readings, four bias checks, four type-I-error checks, three locality and three generated-design witnesses, two known-mechanism accuracies, two ordinary targeting readings, one power, one representer level and one diagnostic response. The 664 unlinked records with no map include 161 root-n slopes and 49 interval calibrations. Absence from this subset of citations does not prove an unmeasured target. The 49 include 31 extra parametric per-arm calibration cells and the C11 failure above.

For an independent machine-readable comparison of those residual records, the following is the source-specific design. These groups partition all 480 and include the manual resolutions above. They give the estimand and gate selectors to use before interpreting a disputed scope. No additional run occurred in this review.

| Linked count | Reader selection and required discriminator |
|---:|---|
| 32 | Four categorical and 19 other ordinary or cross-fitted longitudinal records plus nine canonical DR. Use `categorical_longitudinal_properties.py` lines 38–39, 150 onward and the named LTMLE property modules' `_fit_replication`, keeping label, horizon, risk vs contrast and joint membership. DR uses three nuisance arms and two three-size contraction ladders. Separate own-rung budgets. |
| 14 | Composite MAR readers split 12 corrected records from two ordinary ATE records. Use [the engine correction](D-scope-results.md#d10-engine-attribution-and-stale-caveat) for the primaries. |
| 2 | Conditional projection null and power, resolved above. |
| 69 | Parametric per-arm ordinary 2, cross-fitted 19 and extensions 48. Join each corresponding `canonical_ctmle_oat_per_arm_parametric*` module's `CELLS` to `GROUPS`, then read `cell.estimand`, fit and recipe in `_measure_cell` and `_rows`. Preserve joint families, test-only rows and the covariance or shipped-curve comparators. |
| 7 | Foldwise DR `_fit_key` in `drtmle_foldwise_properties.py` line 765 and `drtmle_foldwise_n1500.py` line 365. Distinguish four marginal or stratum ATE readings, the multi-arm reading and the two n=1,500 nuisance settings. |
| 4 | Eliminated competing events `_fit_key` line 176. Two calibration targets at n=16,000/R=4,800 and two robustness witnesses. |
| 57 | `fold_evaluated_strata_properties.py` lines 112–116, 272–290. Keep the exact setting prefix and `law.parameter` suffix, including the stratum and fold report. Separate 48 calibration readings from nine targeting witnesses. |
| 18 | Full refit cells. Join each specification's law, folds, n, bootstrap count and group to `_rows`. Its Wald log ratios, derived RMST and actual bootstrap readings differ. |
| 24 | Hazard root-n slopes across MSM, MTP, multinode, held time-varying and time-varying multinode. Use the original label with the two slope suffixes removed and the same study's ladder only. |
| 3 | `known_mechanism_properties.py` lines 134–198. ATE and incremental accuracy, and a percentile ATE bootstrap with wrong Q. |
| 88 | Learned regimen 11 and learned rule 77. Use each property module's actual draw label, learner, level and report. Keep `learned_rule_contrast_properties.py`'s ten conservative and ten calibration records distinct. `learned_rule_strata_properties.py` lines 282–346 separates 16 calibrations from three targeting checks. The intermediate targeting pair was resolved above. |
| 35 | Longitudinal incremental and SDR two rates each, MSM two calibrations and repeated outcome 29. Read `longitudinal_msm_properties.py` line 200 and `ltmle_repeated_properties.py` lines 866–871 onward for the exact coefficient or outcome time. Separate the 28 repeated calibration cells from their joint check. |
| 14 | Eight parametric g-formula slopes above and six point-survival slopes across three distinct readers. Preserve the treatment and hazard formulation when selecting each ladder. |
| 8 | `projection_evidence_properties.py` lines 121–145 and 185–265. Four CDE bias cells by term and level and four joint bands for ordinary, clustered, repeated and log-risk-ratio fits. |
| 5 | Four derived Riesz readings plus the moderate-overlap coverage floor, resolved above. |
| 5 | Separable effects `_fit_key` line 215, two calibration targets at n=16,000/R=4,400 and three robustness witnesses. |
| 26 | MAR arm-indexed stacked CV-TMLE, `mar_arm_indexed_cvtmle_properties.py` lines 133, 203 and 294. Keep each of 22 scalar readings by law and arm apart from the four joint cells. |
| 16 | `stratified_drtmle_foldwise_ladder.py` lines 450 and 583. Four ATE targets, each with treatment-correct n=2,000/4,000/8,000 and the associated fitted rate. |
| 46 | Structural nested mean rate rows, eight single and 38 repeated-study. Retain law, split, intervention and time. Distinguish the single-split comparison even within the repeated study. |
| 7 | Survival DR `_fit_key` line 248 has two robustness readings and one calibration at n=16,000/R=3,600. The remaining four weighted LTMLE readings use the two split-specific adapters to `weighted_longitudinal_properties_common.py` lines 38–39 and 357 onward. |

A follow-up extractor should consume these exact deposited locations including the 664 unlinked candidates, keep summary-only transformations separate, join on study, family and cell, and require unique role, n, requested budget and target matches. Reject mutations that swap the law, fold count, estimator guard, hazard formulation, target level, joint membership or bootstrap count. Restrict it to literal design metadata and read-only source tables. A study getter that fits even a design regression is outside that scope. Preserve unknowns for targets computed only after fitting. The source review resolves the specific exceptions above. It does not provide independent numerical revalidation or an automated equivalence proof for all constructor options.
