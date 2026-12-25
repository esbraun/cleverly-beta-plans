# X54 plan, part (l): interval floors for the other estimates of the floor families

Rev 7.13, 2026-12-25 (after S-l2's independent review: 1.2 item 3 "As built", 5.8's table and errors)

cleverly-tmle base `69f2ff1e7` (main). Every `file:line` below is at that commit. Roadmap:
`docs/roadmap.md` X54 row (l) (line 1256), the owner rows `X54-cluster-floor` and
`X54-estimand-floor` (616-617, prose 493-531), F28 (2536-2591), "Eligibility" and "Definition of
done". Earlier X54 plans, cited as "plan A" (parts (a) to (i), `git show a591619:rows/X54/plan.md`)
and "plan JK" (parts (j) and (k), `git show 2e67dd2:rows/X54/plan.md`, with its reviews at the
same commit). Pilots and probes of this plan: `rows/X54/diag/l-pilot/` (README there). Reviews:
`rows/X54/plan-review.md` (review 1), `rows/X54/plan-review-2.md` (review 2),
`rows/X54/plan-review-3.md` (review 3) and `rows/X54/plan-review-4.md` (review 4), each with its
remediation table.

## Summary

A floor family's floor certifies one contrast; part (k) certified the two arm means. Every other
estimate of a floor-family fit reads the default floor (10 for a point fit, 20 for `LTMLE`) under
`few_cluster_estimand_plugin`, a claim no study measured, and part (k) found arm means failing at
the default. Part (l) gives **every** estimate a floor-family fit computes with clusters either a
measured floor or, where this plan decides it is not measured (1.3), the label at every count
below `FEW_CLUSTER_THRESHOLD` (40) under a new status that says so, with the reason recorded on
the estimate.

Three studies set the measured floors: `few-cluster-point-estimands` (S-l1: every point estimate
of 1.1 that 1.3 does not exclude, the learned-rule value included, with the ATE and both arm means
gated as transfer checks on every new law), `few-cluster-longitudinal-designs` (S-l2: every
`LTMLE` estimate except working-model coefficients, on a grid of 30 panel designs, both `LTMLE`
families, known and estimated mechanisms) and `few-cluster-longitudinal-msm` (S-l3: `LTMLE`
working-model coefficients on the 28 categorical designs). The floors ship in two tables keyed by
estimate kind that replace `ARM_MEAN_INTERVAL_FLOORS` and `MEASURED_LONGITUDINAL_DESIGNS`. A kind
whose estimand carries a user-set magnitude (an IPSI or tilt ratio, a shift, a regime's treated
share, a rule's or a stochastic regimen's follow share, a working model's size) covers only the
measured range of that magnitude, read from the data and the declared configuration before any
learner. The learned-rule kinds cover the measured range of the follow share of the rule the fit
learned, the one magnitude read after the fit, because that rule is the target's own parameter
(1.2 item 2). A derived estimate (`contrast()`, `ratio()`, `rmst()`, a stored restricted mean) of a
clustered floor-family fit is labelled below 40, in its analytic and its bootstrap interval, at the
functions every such route passes through. The row adds no theory and claims no missing theory.

**The shipped in-sample ATE floor is in question first.** On the share law S-l1 needs, review 1
read the in-sample `TMLE` ATE, whose shipped floor is 6, at coverage 0.909 (SE ratio 0.907) at 10
clusters on 1,000 draws, the same shortfall as the ATT on the same draws. A registered result that
contradicts a shipped label goes first: a confirmation on 3,000 disjoint draws per cell, with a
diagnosis and declared readings, is the first run of the work (5.1, 8), and S-l1, which gates the
ATE and the arm means of every configuration as transfer checks, is the first study run and
registered. The confirmation detects a shortfall below 0.90 with family-wise error at most 0.005
(`confirm_power.txt`); it cannot separate 0.909 from 0.90, so S-l1's transfer cells decide that
case. The tables cannot key a floor by law, so a measured shortfall raises the family's shipped
floor (5.4).

## 0. Sources read

Published sources: the theory is plan A section 2.1 (the cluster-as-unit influence-curve argument
and its references, among them Wang, Park, Small and Li 2024, accepted manuscript PMC11795269) and
plan JK section 2, which this plan does not reopen. For the kinds added in rev 2, the remainder
forms and their sources are the rows of `guide/linear-remainder-audit.md` named in section 2
(lines 64-75): van der Laan & Rubin (2006); Díaz, Carone & van der Laan (2016); Robins (2004) and
Díaz & van der Laan (2013); van der Laan & Luedtke (2015), Theorem 6 and Corollary 3; Kennedy
(2019); Neugebauer & van der Laan (2007) and Rosenblum & van der Laan (2010); Bang & Robins (2005),
van der Laan & Gruber (2012) and Díaz, Williams, Hoffman & Schenck (2023), Theorem 3. Code and
committed artifacts read at `69f2ff1e7`:

| source | locator | what it gives |
| --- | --- | --- |
| `src/cleverly/_inference_status.py` | 115-249, 284-414, 417-455, 635, 940-1030, 1380-1395, 1496-1528 | the floors, the floor families, `estimand_interval_floor`, `floor_table`, `STATUS_RECORDS` (whose order `precedent_status` reads: `few_cluster_plugin` at 940 before `few_cluster_estimand_plugin` at 995), the two status records, `PARAMETER_STATUSES`, `precedent_status` |
| `src/cleverly/inference/influence.py` | 1073-1307 | `ParameterEstimate` and its fields: no field holds an estimate's floor or its reason |
| `src/cleverly/inference/cluster.py` | 538-590, 740-748, 751-815 | `fewest_clusters` (the fewest positive-mass clusters in total or in one baseline stratum), `cluster_inference_status`, `unmeasured_estimand_status` |
| `src/cleverly/estimators/tmle.py` | 844-972 (equal total mass 916-920), 1555, 3209-3263, 3470-3493, 3545-3560, 4019-4027, 6317-6345, 7004-7036 | the fold-evaluated cluster refusal, the `ratio=` route and how `ratio=None` resolves, the nonlinear `cv_evaluation` refusal, the bootstrap floors, the contrast references, the per-name point status (strata passed at 7006) |
| `src/cleverly/estimators/drtmle.py` | 478-500, 1049-1051, 1818-1831 | the `DRTMLE` refusals of `msm=` and of ATT and ATC |
| `src/cleverly/targets/__init__.py`, `targets/builtin.py` | `TARGETS`; 226-260, 683-701, 753-806, 851-870, 1240-1260 | every point target by group; the optimal-rule value's conditions (C3 with $d_1 = d_0$, 252); every contrast is taken against one reference (`_difference_against_reference`); the learned-rule values and their comparators |
| `src/cleverly/interventions/policy.py` | 272-300, 694-720, 800-830 | `Shift` (`delta=0.0` is the natural course), `ModifiedPolicy` (declared pieces or a map), `RiskRatioTilt` (`delta=1` is the natural course) |
| `src/cleverly/longitudinal/estimator.py` | 548-583, 1248-1262, 2483-2545, 2585-2725, 2832, 2988-3020, 4975-5220, 5221-5292, 5295, 5658-5708, 5972, 8888-8910, 12449-12479 | the policy-weighted refusals, the stored restricted means, the result's `contrast`, `ratio`, `rmst` and `_linear`, the per-level and per-contrast `LTMLE` status, `measured_contrast`, `measured_design`, `_static_arm`, the policy branch, the MSM status, the `msm=`/`reference=` refusal, `ratio_route`, the replay call of `_estimates` |
| `src/cleverly/longitudinal/data.py` | 701-704, 2392-2394 | censoring is declared for every node or none; `has_censoring` is declared columns **and** a realized event |
| `src/cleverly/longitudinal/regimen.py` | 201-300, 1973-1980, 2611-2618 | `Regimen`, `DynamicRegimen`; a static dose at a continuous node is refused; a `NaturalCourse` node is refused |
| `src/cleverly/longitudinal/policy_variance.py` | 184-209 | `natural_levels`: a plan that moves no dose at any node is the natural course |
| `src/cleverly/inference/results.py` | 133-157, 457-545, 1157-1300, 1300-1395, 1427-1495, 1544-1650 | a derived estimate takes its inputs' status (`inference_status`); `smooth_contrast`, `ratio_contrast` and `linear_functional` (which calls `smooth_contrast`); `derived_bootstrap`, which takes `below_floor` and `cluster_floor` from the inputs' summaries (1366-1373), and `with_derived_bootstrap` (1375-1394), the one function every derived route's bootstrap passes through (`base.py:1040`, 1137; `estimator.py:2560`, 2731, 3025); the bootstrap summary's `estimand_floors` stamp and its `cluster_floor` filter (1627) |
| `src/cleverly/interventions/learned.py` | 382-383, 421, 1672-1693 | the plug-in rule is the sign of the fit's own outcome regression's blip; `loss` in `{"plug_in", "blip", "weighted_classification", "ep"}`; `realized_arms`, the rule each row received |
| `src/cleverly/estimators/base.py` | 961-1030, 1049-1130 | `TMLEResult.contrast` and `ratio` |
| `src/cleverly/_support.py` | 495-559, 813, 856, 1146-1195 | the floor family and dependence tier of a support key; the one learner read (`adaptive_nuisance`); `point_fit_floor_family` |
| `src/cleverly/sensitivity/marginal.py`, `inference/cluster_jackknife.py`, `assessment.py` | 550-556; 600-615; 6921 | the operations that read `few_cluster_estimand_plugin` |
| `tests/studies/few_cluster_floor.py` | 97-101, 268-317, 1204-1225, 1753-1771, 1968-2232 | the sizing constants, the readings, the red readings, `estimand_floor`, `arm_mean_floor`, the pass-probability helpers (`predictive_g1`, `control_pass_probability`, `expected_floor`, `family_pass_probability`) |
| `tests/studies/few_cluster_floor_ltmle.py`, `canonical_ltmle.py` | 1-60, 260-290; 181-221 | the S-b subject; `KnownLongitudinalMechanism`, keyed by design width, binary classes |
| `tests/studies/few_cluster_arm_means.py`, `few_cluster_arm_means_ltmle.py`, `few_cluster_floor_tmle.py`, `clustered_unequal_laws.py` (96-122), `clustered_longitudinal_laws.py` | module docstrings and constants | the part (k) design this plan reuses, the laws (how the latents enter the outcome logit) and fits |
| `tests/studies/_learned_rule_law.py`, `learned_rule_cvtmle.py`, `learned_rule_cvtmle_boundary.py` | 1-30, 139-146, 395-397, 443-590; `CONFIGURATION["truth"]`; 1-80 | the per-replicate truth of a learned-rule value: refit each fold's rule on its training rows, require the fit's rule, integrate with the known $\bar Q_0$; the declared outcome learner of the earlier learned-rule studies (every pairwise product of $(A, W_1, W_2)$, logistic), so that the rule varies with the covariates; `rule_of`; the trapezoid value integral on $W_1 \sim U(-1, 1)$ and binary $W_2$, which the rule laws here do not have (3.2) |
| `tests/unit/_capability_sweep_support.py`, `test_capability_row_sweep.py`, `test_plotting_result_matrix.py`, `test_cross_fitted_longitudinal_msm.py` | 1793-1810, 3662-3666; 169-176; 520-524; 897-903 | the clustered few-cluster sweep kinds, their readers, the MSM status test at 19 clusters |
| committed `tests/canonical/few_cluster_arm_means*/properties.csv`, `pilot-timing.csv` | read by `sizing_rev3.py` | arm-mean coverage, SE-ratio and paired-ratio dispersion by count (5.0); per-fit CPU seconds by count |
| review 1 checks | `/tmp/claude-0/-home-user/d6768e48-deb6-5aeb-8415-45262193202c/scratchpad/x54l-review/`, cited in review 1 as C1 to C11 | the in-sample ATE shortfall on the share law, the reference-fit equality |
| review 2 checks | `/tmp/claude-0/-home-user/d6768e48-deb6-5aeb-8415-45262193202c/scratchpad/x54l-review2/`, cited in review 2 as D1 to D7 | G1 pass probabilities, the pilot-noise simulation of the rev 2 sizing rule, the `LTMLE` rates per count with one thread (D5), the point option rates (D6) |
| review 3 checks | `/tmp/claude-0/-home-user/d6768e48-deb6-5aeb-8415-45262193202c/scratchpad/x54l-review3/scripts/`, cited in review 3 as E1 to E6 | the constant learned rule under the main-terms learner (`probe_rule.py`, `probe_rule2.py`, E5); the fail probabilities by true coverage at 6,000 and 8,000, the restricted predictive's dependence on the pilot, and the Jeffreys mass below 0.90 by pilot reading (`worst.py`, E4) |
| review 4 checks | `/tmp/claude-0/-home-user/d6768e48-deb6-5aeb-8415-45262193202c/scratchpad/x54l-review4/scripts/`, cited in review 4 as F1 to F8 | the follow shares of the rev 4 regimes and the noise of the rev 4 bound (`follow_share.py`, F4); the tensor Gauss-Hermite error on a rule indicator (`gh_step.py`, F7); the latent each learned-rule-fit estimand carries (`rule_law_latent.py`, F8); the witness's chance of failing (F5) |
| probes and checks of this plan | `diag/l-pilot/`: `probe.py`, `probe_l2.py`, `probe_l4.py`, `probe_crd.py`, `probe_scope.py`, `probe_ltmle_stochastic.py`, `time_rev2.py`, `range_rev3.py`, `sizing_rev3.py`, `confirm_power.py`, `probe_learned_rule.py`, `time_learned_rule.py`, `sizing_rev4.py`, `follow_share_rev5.py`, `rule_laws_rev5.py`, `probe_learned_rule_rev5.py`, `sizing_rev5.py`, each with its `.txt` | 1.1's table, the timings, the ranges of every declared regimen (5.1, 5.2), the confirmation's readings (5.1), the learned-rule witness and its price (5.1, test 13), the follow-share bounds and their noise (1.2 items 2 and 3, test 13; `follow_share_rev5.txt`), the exact rule-law value and the latent each learned-rule estimand carries (3.2, 5.1; `rule_laws_rev5.txt`), the learned rule on the anti-aligned laws (5.1; `probe_learned_rule_rev5.txt`), the sizing check and budgets (5.0 to 5.3; `sizing_rev5.txt` supersedes `sizing_rev4.txt` and `sizing_rev3.txt` for the figures) |

## 1. Scope

### 1.1 What the floor families compute with clusters

From the code and the probes at 8 clusters (`probe.py`, `probe_scope.py`, `probe_l2.py`,
`probe_l4.py`, `probe_crd.py`, `probe_ltmle_stochastic.py`, each with its `.txt` beside it). Every
computed estimate other than the measured contrast reads `few_cluster_estimand_plugin` today, from
`tmle.py:7023-7034` (point) and `estimator.py:5038-5060`, `5185-5200`, `5703-5708` (`LTMLE`). The
target never changes the floor family (`_support.py:1170-1195`). `probe_l2.txt`'s two refusals on
the package's generic competing and repeated panels are GLM separation on those data at 8
clusters, not package refusals; S-l2's pilot measures the lost share on its own law (5.2).

**Point fits** (in-sample, stacked, fold-evaluated `TMLE`; declared-mechanism foldwise `DRTMLE`):

| estimate (names) | in-sample, stacked `TMLE` | fold-evaluated `TMLE` | `DRTMLE` |
| --- | --- | --- | --- |
| ATT, ATC (`att`, `atc`) | computed | computed only when every positive-mass cluster holds the same total mass (`tmle.py:916-920`) and the same treated (ATT) or control (ATC) mass (`probe_crd.txt`); otherwise refused, `fold_evaluated_cluster_refusal` (844-972, raised 3555-3560) | refused, `drtmle.py:1818-1831` (F5) |
| `rr`, `or` | computed | refused, `tmle.py:3470-3493` (X61) | computed |
| `ey_obs`, `par`, `paf` | computed | computed | computed |
| point working model `msm[...]` | computed | refused (X61) | refused, `drtmle.py:1049-1051` (X50) |
| regime means and contrasts `ey_regime[...]`, `ate_regime[...]` of a `Static`, a known `Rule` or a known `Stochastic` regime, each contrast against the one reference regime (`builtin.py:683-701`, `tmle.py:6317-6324`) | computed | computed | refused (`interventions=`) |
| IPSI `ey_ipsi[...]`, `ate_ipsi[...]` (at `g_bounds="auto"`) | computed | computed | refused (`incremental=`) |
| risk-ratio tilt `ey_rr_tilt[...]`, `ate_rr_tilt[...]` | computed | computed | refused (`policies=`) |
| a `Shift` or `ModifiedPolicy` on a continuous treatment, `ey_policy[...]`, `ate_policy[...]`, by the classifier or the binned-density ratio route (`tmle.py:1555`, 3209-3263) | computed (code; probe in step 3) | computed (code; probe in step 3) | refused (`policies=`) |
| learned-rule fit: `ey_learned_rule`, `ate_learned_rule`, `ey_optimal_rule`, `ate_optimal_rule`, and beside them `ey_known_regime`, `ey_natural_course` | computed | computed | refused (F27) |
| effect-modification projections `cate_projection[...]`, `log_crr_projection[...]` | computed | refused (nonlinear `cv_evaluation`) | computed |
| a treatment with three or more arms: `ey[a]`, `ate[a vs b]`, `rr[...]`, `or[...]` | computed | `ey`, `ate` computed; `rr`, `or` refused | computed with a declared mechanism naming every arm |
| stratum estimates (`strata=`): `name[S=s]` for every estimate above the family computes | computed | `ey`, `ate`, `ey_regime`, `ate_regime` only (the refusal names the list) | computed (`ate`, `ey1` probed) |
| derived: `result.contrast(...)` and `result.ratio(...)` (`base.py:961`, 1049) | computed | computed | computed |

**`LTMLE` fits** (in-sample, cross-fitted):

| estimate | both families |
| --- | --- |
| a static plan's mean, risk or incidence; a static contrast | computed |
| a known deterministic rule's level; a rule against a static plan | computed (`probe_l2.txt`) |
| a known `Stochastic` node regimen's level and its contrasts (`probe_ltmle_stochastic.txt`) | computed |
| a node `Shift` or `ModifiedPolicy` on a continuous node, and the natural course `Shift(0.0)` (`policy.py:272-300`, `policy_variance.py:184-209`) | computed (code; probe in step 3) |
| a static dose or a `NaturalCourse` node at a continuous node | refused (`regimen.py:1973-1980`, 2611-2618) |
| survival risks and contrasts, competing-risk incidences and contrasts | computed |
| working-model coefficients `msm_regimen[...]` (no `reference=`, `estimator.py:5972`) | computed (`probe_l2.txt`) |
| three-level designs (`probe_l4.txt`) | computed |
| stored restricted means (`restricted_horizons=`, `_restricted_estimates`, `estimator.py:1248-1262`) | computed |
| derived: `result.contrast(...)`, `result.ratio(...)`, `result.rmst(...)` (2483, 2585, 2832) | computed |
| `variance="policy_weighted"` | **refused for every clustered fit** (`estimator.py:556`, text 581-583) |

The refused cells need no measurement: the estimate does not exist for that fit, and the refusal
names the missing construction and its roadmap item. A composition a later row unlocks (X61, F5,
X50, F27) has no table entry, so it takes the unmeasured status below 40 (1.3) until a study
measures it, by construction (test 6).

### 1.2 What ships

1. **Two floor tables** in `_inference_status.py`, keyed by estimate kind (3.1):
   `POINT_ESTIMAND_FLOORS[(family, kind)]` and `LONGITUDINAL_ESTIMAND_FLOORS[(family, design,
   kind)]`. They replace `ARM_MEAN_INTERVAL_FLOORS` (202-209), `ARM_MEAN_POINT_ESTIMANDS` (191) and
   `MEASURED_LONGITUDINAL_DESIGNS` (246-249). PR 1 moves every measured key in unchanged: the
   point `arm_mean` entries of all four point families (in-sample 10, stacked 10, fold-evaluated
   8, `DRTMLE` 15; part (k) measured all four, including the two equal to the default), the
   `LTMLE` `arm_mean_always_never` entries (in-sample 12 on (1, 2, none, end), cross-fitted 9 on
   (2, 2, censored, end)) and the `contrast_always_never` entries equal to the family floors (6,
   4) on those designs. `CLUSTER_INTERVAL_FLOORS` (179-188) stays the fit-level floor and the point
   ATE floor.
2. **Point kinds.** A kind is one floor; it covers only estimates that a study measures together,
   so a measured estimate never shares a kind with an unmeasured one. A kind whose estimand
   carries a user-set magnitude covers only the magnitudes S-l1 measures, read from the fit's
   configuration and data before any learner; outside that range the kind is `None`.

   | kind | names | magnitude covered (read before any learner) |
   | --- | --- | --- |
   | `arm_mean` | `ey0`, `ey1` | none |
   | `att`, `atc`, `rr`, `or`, `ey_obs`, `par`, `paf` | the name itself | none |
   | `msm_identity`, `msm_log`, `msm_logit` | every coefficient of a known working model with that link | exactly 4 terms (the measured model) |
   | `regime_mean` | `ey_regime` of a `Static` regime, or of a known `Rule` or known `Stochastic` regime | for a non-static regime, its treated share, the weighted mean over the fit's rows of its probability of arm 1, in $[0.2, 0.8]$, **and** its follow share on the fit's rows at least the measured $f_{min}$ (below) |
   | `regime_contrast` | `ate_regime` of such a regime against a `Static` reference | as `regime_mean`; the reference is static |
   | `ipsi_mean`, `ipsi_contrast` | `ey_ipsi`; `ate_ipsi` against the reference $\delta = 1$ | $\delta \in [0.5, 2]$ |
   | `tilt_mean`, `tilt_contrast` | `ey_rr_tilt`; `ate_rr_tilt` against the reference ratio 1 | ratio in $[0.5, 2]$ |
   | `shift_mean`, `shift_contrast` | `ey_policy` of a `Shift` with a fixed cap or none; `ate_policy` against `Shift(0.0)` | $\lvert\delta\rvert / \mathrm{sd}(A) \le b_{shift}$ on the fit's rows, and the classifier ratio route |
   | `learned_rule_mean` | `ey_learned_rule`, for every `loss=` | the follow share of the rule the fit learned (`realized_arms`) on the fit's rows at least the measured $f_{min}$ of the learned-rule kinds (below) |
   | `learned_rule_contrast_static` | `ate_learned_rule` against a `Static` comparator | as `learned_rule_mean` |
   | `learned_rule_contrast_natural` | `ate_learned_rule` against `NaturalCourse()` | as `learned_rule_mean` |
   | `known_regime_mean`, `natural_course_mean` | `ey_known_regime`, `ey_natural_course` of a learned-rule fit | none |
   | `cate_projection`, `log_crr_projection` | every coefficient | a linear projection on one modifier (2 terms) |
   | `arms3_mean`, `arms3_contrast`, `arms3_rr`, `arms3_or` | `ey[a]`, `ate[a vs b]`, `rr[...]`, `or[...]` on a treatment with exactly three arms | none |
   | `stratum_<kind>` | `name[S=s]` for `arm_mean`, `ate`, `att`, `atc`, `rr`, `or`, `ey_obs`, `par`, `paf` on a binary stratum | the count is the package's, the fewest clusters in one stratum (3.1) |

   The ranges are the measured ones (5.1): IPSI and tilt at 0.5 and 2 with the natural course 1
   between them, shifts of $\pm 0.5$ on a dose of standard deviation 1.446 (0.346 SD) with the
   natural course between them, treated shares 0.2, 0.5 and 0.8 for rules and for stochastic
   regimes (the two adverse rules of 5.1 treat 0.5). These are the measured magnitudes' population
   values; on a draw the realized treated share and the realized $\lvert\delta\rvert /
   \mathrm{sd}(A)$ spread on both sides of them. The
   shift bounds are declared from the pilot, before the run: $b_{shift}$ ($b_{policy}$ for
   `LTMLE`) is the smallest, over the ladder counts, of the pilot's 95th percentile of the
   realized ratio of the measured shifts, so that the measured draws reach the bound at every
   count (planning values about 0.36 for the point dose law, whose population ratio is 0.346, and
   about 0.47 for the panel law, whose per-node maximum is 0.464). A rule, a stochastic regime or a
   shift outside its range, a working model with
   another term count, a `ModifiedPolicy`, the binned-density route and a contrast against a
   reference outside the table read `None`.

   **Follow share.** A treated share does not order regimes by what drives their weights: on a row
   a deterministic rule's weight is $1/g(d(W) \mid W)$, so $1\{g(W) < 0.5\}$ treats about half the
   rows, inside $[0.2, 0.8]$, and carries the large weights of both arms at once. The follow share
   does order them. For a regime $q^*$ (an indicator for a rule) it is
   $\hat f = \sum_i w_i\, q^*(A_i \mid W_i) / \sum_i w_i$ on the fit's rows, with $w_i$ the fit's row
   weights (1 on an unweighted fit; a zero-weight row does not count, as it does not count in the
   floor's count of positive-mass clusters): the share of rows whose observed treatment the regime
   would assign, the empirical $E[g(d(W) \mid W)]$ for a rule. It is read from the data and the
   declared regime only, before any learner.

   *The measured range.* The regime fit of 5.1 measures six favourable regimes (the three $W_1$
   thresholds and the three stochastic regimes, population follow shares 0.509 to 0.549 on the
   share law, against 0.500 for a static arm or any rule independent of the treatment) and two
   adverse rules, $1\{W_1 < 0\}$ (0.451) and the propensity-index rule $1\{\text{index} < 0\}$
   (0.319 on the share law, with $E[1/g(d \mid W)] = 3.94$ against 2.72 for a static arm;
   `follow_share_rev5.txt`). On the share law the propensity-index rule is $1\{g < 0.5\}$, whose
   follow share $E[\min(g, 1-g)]$ is the smallest of any rule on that law, so the measured range
   reaches the most adverse deterministic rule of the law. With the favourable regimes alone the
   bound would sit inside the sampling noise of the regimes users declare (review 4 M1: a neutral
   rule read unmeasured on a third of draws).

   *The bound.* $f_{min}$ for (family, `regime_mean`) and (family, `regime_contrast`) is declared
   from S-l1's pilot before the run, as the shift bound is: at each ladder count, the smallest,
   over the measured non-static regimes and the laws, of that regime's 5th percentile of the
   realized follow share; $f_{min}$ is the largest of these over the ladder counts, so that the
   measured draws reach it at every count. A non-static regime whose follow share is below
   $f_{min}$ reads `None` with `"outside the measured magnitudes"`. The planning value is 0.277,
   set at 39 clusters by the propensity-index rule on the equal share law (the per-count values
   rise from 0.212 at 6 clusters). The 5th percentile is taken per regime and law rather than
   over the pooled draws, because the regime fit runs on seven laws and only the two share laws
   carry the most adverse rule: pooled, the percentile is 0.348, and the propensity-index rule's
   own draws fall below it on 0.66 to 0.87 of draws, so the bound would leave the most adverse
   measured regime mostly unmeasured. At 0.277 the noise is away from the regimes users declare:
   at every ladder count the six favourable regimes fall below it on at most 0.0001 of draws,
   $1\{W_1 < 0\}$ on at most 0.003 and a neutral rule on at most 0.0003. The propensity-index
   rule's own draws fall below it on 0.13 of draws at 6 clusters, 0.09 at 10 and 0.02 at 39, and a
   constructed rule twice as adverse (follow share 0.216, $E[1/g] = 18.4$) reads covered on 0.15 of
   draws at 6 clusters, 0.10 at 10 and 0.006 at 39. That is the noise at the bound itself, which
   the design test reports (test 13).

   *What the adverse rules cost.* A kind is one floor over its estimates, so the two adverse rules,
   whose weights are larger than any static arm's, can raise the `regime_mean` and
   `regime_contrast` floors above what the favourable regimes alone would give. That is the price
   of a range that covers neutral and adverse regimes; a kind that covered only favourable regimes
   would leave most declared regimes unmeasured.

   *Static regimes.* A static regime has no follow-share condition: `Static(1)` and `Static(0)` are
   measured as such. This is intended, and it errs toward the label: on data with $E[g] = 0.2$,
   `Static(1)` has follow share 0.2 and reads `regime_mean`, while a rule that treats 80% of rows
   has follow share 0.32 when it is independent of the treatment, less when it treats the rows
   least likely to be treated, and reads `None` once it falls below the bound. The static arms are
   measured at every law's propensity, so their claim needs no follow-share range.

   *The claim.* The follow share orders regimes by their mean weight, not by the weights'
   dispersion across rows; the docs state the claim as "measured for regimes whose follow share on
   the fit's rows is at least the measured bound (0.277 at planning), which covers every rule of the
   study laws down to the rule against the propensity", which is what the cells support.

   **The learned-rule kinds** carry the same weights as a known rule, $1/g(d_n(W) \mid W)$ on each
   row, so they are keyed on the same scalar: the follow share of the rule the fit learned, read
   from the fit's realized rule (`realized_arms`, `learned.py:1672-1693`) and the data, weighted as
   above. This is the one magnitude read after the fit: the rule is the target's own parameter
   (the per-draw estimand is that rule's value), not a learner's class or settings (2, "No learner
   is a key"). The measured range comes from six rule laws (5.1): on the four aligned laws the
   blip $4W_1$ and the propensity rise together, so the learned rule is about $1\{W_1 > 0\}$
   (follow share 0.549); on the two anti-aligned laws the blip is $-4W_1$, so the learned rule is
   about $1\{W_1 < 0\}$ (0.451), the common case in which those who benefit are treated less.
   $f_{min}$ for each (family, learned-rule kind) is declared from the pilot by the rule above,
   over the six rule laws and both configurations; the planning value is 0.354, set at 39
   clusters by the unequal anti-aligned law (the per-count values are 0.312 at 6 clusters and
   0.300 at 10; `probe_learned_rule_rev5.txt`, 100 draws per cell, 50 at 39), so a learned rule
   that ignores the treatment (follow share about 0.5) is covered. A learned rule below it reads
   `None` with `"outside the measured magnitudes"`. The kinds cover every `loss=` of `LearnedRule`
   (`learned.py:421`): the other losses fit a declared rule learner, which is a nuisance, so the
   label does not key on the loss (X129); the docs claim states that the cells used the plug-in
   loss.

   **One quantity, two kinds.** `ey_regime[Static(1)]` of a regime fit and `ey1` of a plain fit
   estimate one quantity but read `regime_mean` and `arm_mean`, whose floors can differ. That is
   intended: the regime fit is another fit, with its own targeting step and its own cells (S-l1
   measures both on the same draws), and a kind is a floor for one fit's output. Mapping the static
   `ey_regime` to `arm_mean` would put the regime fit's cells into the shipped `arm_mean` key,
   whose transfer reading is defined on the plain fit part (k) measured.
3. **Longitudinal kinds**, per panel design:

   | kind | estimates |
   | --- | --- |
   | `contrast_always_never` | the top level at every node against level 0 at every node, either order |
   | `arm_mean_always_never` | the mean, risk or incidence of those two plans |
   | `arm_mean_static`, `contrast_static` | any other static plan's level; any other static pair |
   | `rule_mean`, `rule_contrast` | a known deterministic rule's level; the rule against a static plan; the rule's follow share on the fit's rows at least the design's measured $f_{min}$ |
   | `stochastic_mean`, `stochastic_contrast` | a known `Stochastic` node regimen's level; it against a static plan; follow share at least the design's measured $f_{min}$ |
   | `policy_mean`, `policy_contrast` | a node `Shift` with a fixed cap or none, $\max_k \lvert\delta_k\rvert / \mathrm{sd}(A_k) \le b_{policy}$ on the fit's rows, on the classifier route, on a continuous-node design; it against the natural course `Shift(0.0)` at every node |
   | `msm_identity`, `msm_log`, `msm_logit` | every coefficient of a known working model with that link and the measured term count (5 on an end-of-study design, 6 on a curve design) |

   A rule's or a stochastic regimen's floor is not bounded by the static plans it tends to: on a
   row a deterministic rule's cumulative weight is $\prod_k 1/g_k(d_k(H_k) \mid H_k)$, the weight
   of the static plan it follows on that row, so a rule that takes the level the mechanism makes
   least likely given $L_k$ has a larger weight than every static plan on every row. The scalar
   that orders regimens by their weights is the **follow share**, read from the data and the
   declared regimen before any learner:
   $\hat f = \sum_i w_i\, U_i \prod_{k \le K_i} q_k(A_{ik} \mid H_{ik}) / \sum_i w_i$ over the
   fit's rows, with $w_i$ the fit's row weights, $q_k$ the regimen's assignment probability at node
   $k$ (an indicator for a rule), $K_i$ the last treatment node row $i$ reaches (the final node, or
   on a curve outcome the node of its event, after which the row has no treatment node), and
   $U_i = 1$ when the row is uncensored through $K_i$ and 0 when it is censored. So $\hat f$ is the
   share of rows that follow a rule at every node they reach and stay under observation, the rows
   that carry weight at the end. A censored row counts as not following: it carries no weight at
   the final node, so heavier censoring lowers $\hat f$, as it lowers the effective sample (with the
   product over the reached nodes alone, a row censored after node 1 would count as a follower on
   one node and heavier censoring would raise $\hat f$, review 4 m5). A row whose event comes at node
   $k$ is counted through node $k$, the weight it carries at its event.

   *The measured range.* S-l2 measures two known rules per categorical design: the favourable
   rule of 5.2 (top level at node 1, then the top level when $L_k = 1$; $1\{W_1 > 0\}$ at one node)
   and an adverse rule (the top level when $W_2 < 0$ at node 1 and when $L_k = 0$ at node $k \ge 2$,
   level 0 otherwise), which takes at every node the direction the mechanism makes less likely.
   Population follow shares at 39 clusters (`follow_share_rev5.txt`): favourable 0.049 to 0.500
   on the end-of-study designs and 0.183 to 0.382 on the curve designs, adverse 0.014 to 0.422 and
   0.121 to 0.305, against a neutral rule (a level drawn independently of the data) at 0.028 to
   0.499 and 0.173 to 0.373. At one node the adverse rule is the level the mechanism makes least
   likely, the most adverse deterministic rule; at two and three nodes the least likely level
   (test 1's witness) follows a little less often (0.010 to 0.298), because it also reads $W_2$
   after node 1. The stochastic kind keeps one measured regimen, the favourable
   $q_k(\text{top}) = \mathrm{expit}(0.4 + 0.8L_k)$.

   *The bound.* $f_{min}$ for each (family, design, `rule_*`) and (family, design, `stochastic_*`)
   key is declared from S-l2's pilot before the run by the rule of item 2: at each ladder count,
   the smallest, over the kind's measured regimens and the two size laws, of that regimen's 5th
   percentile of the realized follow share; $f_{min}$ is the largest of these over the family's
   ladder (both mechanisms see the same draws). A regimen whose follow share is below it reads
   `None` with `"outside the measured magnitudes"`. Planning values for the rule keys run from
   0.009 on (3, 3, censored, end) to 0.401 on (1, 2, none, end), set at 39 clusters by the adverse
   rule; with the favourable rule alone they would be 0.040 to 0.479, and a neutral rule read
   unmeasured on up to 0.88 of draws at 4 clusters and on all of them at 39 on the deep designs. At
   the rev 5 bound a neutral rule reads unmeasured on at most 0.081 of draws at 4 clusters
   ((3, 2, censored, curve)), 0.006 at 10 and none at 39; the favourable rule's own draws on at most
   0.094, 0.022 and 0; the adverse rule's own draws, at the bound itself, on 0.28 to 0.36 at 4
   clusters, 0.19 to 0.23 at 10 and 0.03 to 0.07 at 39, which the design test reports (test 13).

   *The claim, in plain words.* For a rule: "measured for known rules whose follow share on the
   fit's rows is at least the design's bound, which covers rules that take the level the mechanism
   makes less likely at every node; a rule that follows the observed treatment still less often
   reads unmeasured". For a stochastic regimen the measurement is narrow: "measured for stochastic
   regimens at least as often followed as the measured regimen, which raises the top level's
   probability where the mechanism does; a stochastic regimen that ignores the mechanism or leans
   against it mostly reads unmeasured". An adverse stochastic regimen per design
   would cost as much again as the adverse rule (one more regimen per categorical design, 5.2) and
   is not added.

   *As built (rev 7.13, `independent-review-l2-check.md` and `independent-review-l2-2-check.md`).*
   In the population the inverse of $\hat f$ is the average inverse probability over the followers;
   it does not order the variance of the weights and is a condition for reading an entry, not
   evidence that coverage carries over. So three things were added. (a) The kind is that of the plan
   the fit ran: a callable or density that gives every row one level is the static plan, and a
   one-hot density is a rule. (b) A stochastic entry also needs every assigned probability to be at
   most the measured density's largest, $\mathrm{expit}(1.2)$; otherwise the estimate reads 40. This
   was chosen over raising each entry to the design's largest static or rule entry, which would give
   up most of what the study measured. A constant density at the cap covered 0.90 to 0.95 at the
   measured floors on five end-of-study designs (2,000 unregistered draws each, equal clusters).
   (c) An estimated mechanism under a lower bound below `"auto"`'s reads 40, and a fit with every
   factor declared and read as declared does not. No floor covers a law in which a rare kind of
   cluster decides the estimate.

   As for the point regimes, a curve design's kind covers every horizon and cause.
   A **design** is `PanelDesign(nodes, levels, censoring, outcome)`: 1 to 3 treatment nodes;
   `levels` 2 or 3 or `"continuous"` (3.1 gives the rule); censoring `"none"` or `"censored"`,
   where `"censored"` is `has_censoring` (declared columns and a realized event,
   `data.py:2392-2394`; columns are declared for every node or none, 701-704), so declared columns
   without an event read `"none"`, whose estimator is the uncensored one; outcome `"end"`,
   `"survival"` or `"competing"`. The grid: the 12 categorical end-of-study designs (1, 2 or 3
   nodes by 2 or 3 levels by the two censoring values), the 16 categorical curve designs (2 or 3
   nodes by 2 or 3 levels by the two censoring values, for each curve outcome) and 2 continuous
   end-of-study designs (1 node uncensored, 2 nodes censored): 30 designs. S-l2 fills the non-MSM
   kinds for both `LTMLE` families on every design, S-l3 the MSM kinds on the 28 categorical
   designs (and on the two continuous ones if `msm=` composes with a node policy; the step-3 probe
   decides, and a refusal joins 1.1's refused list).
4. A measured floor may lie below the default or above it, up to 40 when the top count fails (plan
   JK 5.2). Below a measured floor an estimate takes `few_cluster_estimand_plugin`.
5. **The unmeasured status.** An estimate of a floor-family fit whose key has no table entry (kind
   `None`, a magnitude outside its range, a design outside the grid, a kind 1.3 leaves unmeasured)
   takes the new parameter status `unmeasured_estimand_plugin` at every count below 40: its
   interval is shown on $t_{J-2}$ under the experimental label, exactly as
   `few_cluster_estimand_plugin`. The status record has one text, which says that no study
   measured the estimate below 40 clusters. The reason is per estimate: the result records it in
   `estimand_floor_reasons[name]`, beside `estimand_floors[name]`, as one of the closed set
   `UNMEASURED_REASONS` (1.3's items: `"optimal target needs C3"`, `"data-tuned policy"`,
   `"four or more arms"`, `"outside the measured designs"`, `"two non-static regimens"`,
   `"outside the measured magnitudes"`, `"derived after the fit"`, `"no study"`), and `summary()`
   prints it beside the labelled estimate (test 2). A derived estimate takes the same status (3.1).
   **Precedence.** `precedent_status` returns the first applied status in `STATUS_RECORDS` order
   within a tier (`_inference_status.py:1496-1528`), and `few_cluster_plugin` (940) precedes
   `few_cluster_estimand_plugin` (995). The new record sits between them. So a fit below its
   family floor keeps the fit status `few_cluster_plugin` on every estimate, derived ones
   included, and the summary names the fit floor; at or above the family floor an unmeasured
   estimate reads `unmeasured_estimand_plugin`, and a derived estimate of inputs labelled
   `few_cluster_estimand_plugin` reads `unmeasured_estimand_plugin` with its reason, not its
   inputs' status (test 8). **Where the floor and reason live.** `ParameterEstimate`
   (`influence.py:1073-1307`) has no floor or reason field today. It gains
   `estimand_floor: int | None` and `floor_reason: str | None`, set wherever the estimate's status
   is set (the fit for a reported estimate, the choke point of 3.1 for a derived one). The result's
   `estimand_floors` and `estimand_floor_reasons` are built from the reported estimates' fields,
   and `summary()` and the printed tables read the fields of the estimate they print, so a derived
   estimate returned by `result.contrast(...)`, which is in neither map, prints its floor 40 and
   `"derived after the fit"`.
6. Status texts, `floor_table()`, the bootstrap stamp and the support rows read the tables (3.1).
   Every clustered floor-family result records each estimate's own floor (`estimand_floors`, on
   analytic fits too, not only the bootstrap) and, for an unmeasured one, its reason, and
   `summary()` prints both beside a labelled estimate. The three studies join `EXEMPT_STUDIES`
   (`_support_rows.py:7491`) with the reason the arm-mean studies carry (7533-7548): they set
   floors the t-tier rows read, and their reds are held.

### 1.3 What is not measured, and why

Each item takes `unmeasured_estimand_plugin` below 40 clusters (1.2 item 5), decided on statistical
merits and cost, with the reason recorded on the estimate. None of these items rests on a theory
claim: each says only that no study measures the estimate below 40 clusters, and why this row does
not. The inference reference's Clusters section states each claim in the words given.

- **Optimal-rule values and their contrasts** (`ey_optimal_rule`, `ate_optimal_rule`). Their
  interval is the learned-rule value's, "read as an estimate of another target"
  (`builtin.py:244-247`), and it covers the optimal value $\Psi_{d_0}$ only under C3 with
  $d_1 = d_0$ (252-255). On the rule laws of S-l1, $\bar Q_0$ is the outcome law integrated over
  the cluster latent $u$, which is not logistic in $(A, W_1, W_2, V)$, so the study arm's limit
  rule is not $d_0$ in general; on the unequal laws $d_0$ also integrates the arm-by-size term over
  the size law, a boundary no main-effect interaction represents. The laws therefore give no
  parametric rule arm known to satisfy C3 with $d_1 = d_0$, and a measurement would mix the
  estimator's coverage with C3's failure. Reason `"optimal target needs C3"`. Claim: "the optimal-rule value: not
  measured below 40 clusters; its interval is the learned-rule value's, and it covers the optimal
  value only under C3 with $d_1 = d_0$, which the study laws cannot provide with a parametric
  arm". The learned-rule value of the same fit is measured (S-l1, 5.1), because its per-draw
  target is the value of the rules the fit learned, which needs no such condition.
- **Policies with a data-tuned cap or a fitted policy** (a `DoseQuantile` or `SupportBoundary`
  cap, a `FittedPolicy`, a trimmed ratio `ratio_trim=`), point or longitudinal. Measuring one needs
  a per-draw truth of the tuned policy and a range of the tuning setting, and a `FittedPolicy` is
  estimated from the data, so its target moves with each draw and has no truth harness here. The
  row measures the fixed-cap shift only. Reason `"data-tuned policy"`. Claim: "a data-tuned policy: not measured
  below 40 clusters".
- **Magnitudes outside the measured ranges**, a `ModifiedPolicy`, the binned-density route and
  working models of another size (1.2 items 2 and 3). As $\delta \to \infty$ an IPSI mean tends to
  the always-treat arm mean, a large shift puts mass where the density ratio is extreme, a rule
  that treats 3% of rows behaves like one arm mean, a rule, a learned rule or a stochastic regimen
  with a smaller follow share than the measured ones carries larger weights than any measured
  regimen (a rule of
  the least likely level at every node has a larger weight than every static plan on every row),
  and a working model with more terms divides the same clusters among more coefficients, so a
  measured magnitude does not bound another. A
  `ModifiedPolicy` is a declared map with no magnitude the fit can read, and the binned-density
  route is a different estimator of the same ratio. Reason `"outside the measured magnitudes"`.
  Claim: "measured for the magnitudes in the floor table only".
- **Treatments with four or more arms.** A three-arm floor does not bound four arms: the
  smallest arm's share, which carries the cluster effect into an arm mean in full, falls with the
  arm count, so S-l1's three-arm law gives no bound beyond three. Reason `"four or more arms"`.
  Claim: "measured for two and three arms only".
- **Panel designs outside the grid**: 4 or more treatment nodes, 4 or more levels, nodes with
  different level sets, a held design, a mixed node, a continuous-node design other than the two
  of 1.2 item 3, or a repeated (non-absorbing) outcome. The design key is read from the data
  (`panel_design`, 3.1), and the grid's measurements bound only what they measured: cumulative
  inverse weights grow with nodes and levels, and part (k) found arm means failing at the default,
  so the default is not a safe extrapolation. Reason `"outside the measured designs"`. Claim:
  "outside the measured designs (1 to 3 nodes, 2 or 3 levels at every node or the two measured
  continuous designs, censoring at every node or none, an end-of-study, survival or competing-risk
  outcome)".
- **Contrasts between two non-static regimens**, point or `LTMLE` (rule against rule, rule
  against a stochastic regimen; a point fit whose `reference=` names a rule or a stochastic regime
  makes every `ate_regime` such a pair). Every measured contrast kind has a static side, which on
  `LTMLE` is what makes the `with_components` composition read one level the study also gates; a
  contrast of two non-static levels has no measured side. One reason for both estimators. Reason
  `"two non-static regimens"`. Claim: "a contrast of two non-static regimens is not measured".
- **Derived estimates**: `result.contrast(...)`, `result.ratio(...)` and `result.rmst(...)` on a
  clustered floor-family fit, and the restricted means a fit stores under `restricted_horizons=`
  (the same linear functional of the curve as `rmst()`, `estimator.py:1248-1262`). Each is a
  function the user chooses (a callable, a pair, a horizon set), so the code cannot match it to a
  reported kind, and marginal coverage of the inputs does not bound a combination's (a difference
  can cancel a cluster effect, a ratio can skew it, plan JK 2). Measuring one horizon set would not
  bound another. Reason `"derived after the fit"`. Claim: "an estimate derived from reported
  estimates is labelled below 40 clusters; read the reported estimate for a measured interval".

Unchanged: every fit outside the six floor families (SDR, the longitudinal IPSI estimator,
structural fits, repeated splits, AIPTW, C-TMLE, a stacked fit with a narrower fixed truncation
bound) already reads the default floor for the whole fit (`point_floor_family`,
`longitudinal_floor_family`, 284-356); that is a fit-level claim of plan A, not an estimate of a
floor-family fit, and part (l) does not change it.

### 1.4 Out of scope

X54 part (h) (adaptive learners) and F28 (below 4 clusters); new theory. The shipped contrast and
arm-mean floors are **in scope as transfer checks**: S-l1 gates the point ATE and arm means and
S-l2 the measured `LTMLE` design's contrast and arm means on the new laws, and a measured failure
raises them (5.4). A shipped floor never falls in this row.

## 2. Theory

The estimands, identification and efficient influence curves are those of the shipped
estimators; the cluster-as-unit variance sums each estimate's influence curve within cluster and
reads $t_{J-2}$ (plan A 2.1). What changes from the measured contrast is only the curve whose
cluster sums the interval reads, which is why each kind needs its own cells.

| kind | estimand | influence curve (per row, summed within cluster) | smooth at the truth? | remainder (`linear-remainder-audit.md` row) |
| --- | --- | --- | --- | --- |
| ATT | $E[Y^1 - Y^0 \mid A = 1]$ | $\{A - (1-A) g/(1-g)\}(Y - \bar Q_A)/p + A(\bar Q_1 - \bar Q_0 - \psi)/p$, $p = P(A=1)$ | yes for $p \in (0,1)$ and $g < 1$ | second order (64) |
| ATC | $E[Y^1 - Y^0 \mid A = 0]$ | the mirror image | yes for $g > 0$ | as ATT |
| `rr` | $\log(\psi_1/\psi_0)$ (interval on the log scale) | $D_1/\psi_1 - D_0/\psi_0$ | yes for $\psi_a > 0$ | arm-mean remainders plus a quadratic delta-method term (64) |
| `or` | $\log\{\psi_1/(1-\psi_1)\} - \log\{\psi_0/(1-\psi_0)\}$ | $D_1/\{\psi_1(1-\psi_1)\} - D_0/\{\psi_0(1-\psi_0)\}$ | yes for $\psi_a \in (0,1)$ | as `rr` |
| `ey_obs`, `par`, `paf` | $E[Y]$; $E[Y] - E[Y^0]$; $\{E[Y] - E[Y^0]\}/E[Y]$ (log scale where the estimate reports one) | $Y - \psi_{obs}$; that minus $D_0$; the delta method on both | yes for $E[Y] > 0$ | product, plus the arm-mean remainder (68) |
| point MSM, projections | $\beta$ of a known working model over arms, or of the CATE (or log CRR) on known modifiers | $M^{-1}$ times the design-weighted arm curves | yes, $M$ invertible, known design | product (74) |
| regime mean, contrast | $E[Y^{g^*}]$ for a static, known deterministic or known stochastic $g^*$ | $\sum_a g^*(a \mid W)\{1(A=a)/g(a \mid W)\}(Y - \bar Q_a) + \sum_a g^*(a\mid W)\bar Q_a - \psi$ | yes: $g^*$ is known | product (70) |
| IPSI | $E[Y^{Q_\delta}]$, odds of treatment multiplied by $\delta$ | Kennedy (2019) | yes, for every $g$ | every term carries $g_n - g$ (73) |
| risk-ratio tilt, shift | the mean under a declared randomized or modified policy | the policy-ratio weighted residual plus the plug-in curve (density ratio for a continuous treatment) | yes, under positivity of the policy | product (75; the point policy is its one-node case) |
| learned-rule value and its contrasts | a per-draw target: for the stacked and fold-evaluated fits, the fold average of the values of the rules the fit learned; for the in-sample fit (`cross_fit=False`, `builtin.py:245-246`), the value of the single rule learned on all rows | the fold-average curve (van der Laan & Luedtke 2015, Theorem 6); one fold in sample | under C3 (a limiting rule): on S-l1's six rule laws the blip ($4W_1$, or $-4W_1$ on the anti-aligned laws) varies continuously with $W_1$, so the laws are non-exceptional and the study arm's limit rule is a non-constant threshold rule | C3 and the fold-average product (71) |
| known-regime and natural-course values of a learned-rule fit | $E[Y^{g^*}]$, $E[Y]$ | as the regime row, fold-averaged | yes | product (68, 70) |
| three-arm means and contrasts | per arm | per arm | yes | product (64) |
| stratum estimate | the kind's estimand within $S = s$ | the kind's curve times $1(S=s)/P(S=s)$, minus the share term | yes for $P(S=s) > 0$ | the kind's |
| static plan, rule, stochastic regimen (`LTMLE`) | $E[Y^{d}]$ and differences, per horizon and cause | the sequential-regression curve of each regimen | yes under positivity; rules and densities are known | sum over nodes of products (75) |
| node policy (`LTMLE`) | the mean under a node shift, or the natural course | the density-ratio weighted sequential curve | yes | sum over nodes of products (75) |
| `LTMLE` MSM | $\beta$ of a known working model over regimens (and horizons) | $M^{-1}$ times the design-weighted sum of the regimen curves | yes | product (74) |

The learned-rule row uses the cluster as the observation in the theorem's iid sampling, the move
plan A 2.1 makes for every fixed parameter; the row measures the kind and adds nothing to the
theory. The optimal-rule value is not measured because the study laws cannot supply C3 with
$d_1 = d_0$ (1.3), which is a condition of the shipped estimator, not a missing theory.

**Linear-remainder verdict.** No measured kind has the linear-remainder form of
`guide/linear-remainder-audit.md`. TMLE and `LTMLE` fit no reduced regression on an estimated
index, so every measured kind has a product (second-order) remainder, and the ratios, links and
the stratum share add only quadratic delta-method terms. `DRTMLE` is the one estimator whose
remainder is linear in one nuisance's error (audit row 53, which covers multi-arm and strata), and
its floor family is the declared-mechanism one (`point_floor_family`, `_inference_status.py:325-330`),
where every remainder term carries $g_n - g = 0$: its `rr`, `or`, `ey_obs`, `par`, `paf`,
three-arm and stratum estimates are smooth functions of its arm means, and its projections are
not, but their product remainders carry the same vanishing factor. An estimated-mechanism
`DRTMLE` stays outside every family, so this row adds no non-H1 cell.

**Non-smooth targets.** The ratios need their means inside $(0, 1)$, and every law keeps every
gated mean, risk and incidence in $[0.2, 0.8]$ (a design test, 4; `range_rev3.txt`: point share
laws 0.464 to 0.567, panel curves 0.217 to 0.703, panel end-of-study means 0.361 to 0.776). The
rule indicator and stochastic densities are known functions of the observed history. The
optimal-rule value, non-regular at exceptional laws, is not measured (1.3); S-l1's rule laws are
non-exceptional (the blip varies continuously with $W_1$, so it vanishes on a null set).

**What the label can key on.** A floor holds for a family, an estimate kind with its magnitude
and, for `LTMLE`, a panel design: all are read from the fit's configuration and data before any
learner. A law is not a key. The share law of S-l1 differs from the registered laws by a
cluster-level covariate that moves both the treated share and the outcome level, and nothing the
fit observes says whether a covariate's between-cluster variation travels with the cluster effect.
So a transfer red on a new law cannot be confined to that law: its consequence is family-wide
(5.4). The one route to a narrower key is a data feature the fit can read, such as a covariate
constant within every cluster; the confirmation's row-level arm (5.1) tests whether the shortfall
needs one, and only then does the row propose such an axis to the coordinator (9). The magnitudes
of 1.2 (an IPSI or tilt ratio, a shift in units of the observed dose SD, a regime's treated share,
a regimen's follow share, a working model's term count) are configuration and data, not laws: the
fit reads them before any learner, and a measured magnitude does not bound another (1.3). The one
magnitude read after the fit is the follow share of a learned rule, which is the fit's output and
the target's own parameter (next paragraph).

**No learner is a key** (X129, Eric 2026-11-29, `guide/decisions.md`: the library does not track
nuisance learners). No floor, status or qualifier this row adds names a learner class, a learner
family or a learner's settings. The study learners of 5 (the package `GLM`, the declared known
mechanisms, the `GLM` classifier of the ratio route, the treatment-interacted logistic outcome
learner of the learned-rule fit) are the estimator-isolating parametric arm that X129 keeps for
validating an estimator; they are study choices, they certify the estimator at those counts, not the
learner, and a fit with any other learner reads the same floor. The learned-rule fit's arm has
treatment interactions only so that its rule varies with the covariates (5.1); the interaction is
not read by any label. The learned-rule kinds key on the follow share of the rule the fit learned
(1.2 item 2). That reads the target's own rule, which is part of the estimand (the learned-rule
value is the value of that rule), from the data and `realized_arms`; it reads no learner's class,
family or settings, and two fits with different learners that learn the same rule read the same key.
The thread owner accepted this reading under X129 on 2026-11-30, as the review 4 M2 remediation
asked. `LearnedRule`'s `loss=` is not a key either: the losses other than the plug-in fit a declared
rule learner, a nuisance. The optimal-rule value is left unmeasured for C3 (1.3), a condition of the
estimator, not for a learner. The ratio route (classifier or binned density) is an estimator
construction, the route the result records (`ratio_route`, `estimator.py:8888-8910`;
`tmle.py:3209-3263`), not a learner, and the policy kinds key on it. The one learner read on these
fits stays the existing few-cluster regime gate (`adaptive_nuisance`, `_support.py:813`, 856, X54
(h)), which X129 keeps as an estimator condition without its default-library exception (Eric
2026-11-30: X129 removes `adaptive_nuisance_shortfall` and the default-library cells). No part of
this row reads that exception, so the removal changes no floor, study or test here.

Finite-sample behaviour of the $t_{J-2}$ interval is what differs by kind: a contrast cancels part
of a cluster effect, an arm mean carries it in full (plan JK 2; inference.md 674-680), an ATT
reweights clusters by their treated share, a log ratio is skewed at small $J$, and a design with
more nodes or levels puts more mass in the inverse cumulative propensity weights. These are
measurements, not theory.

## 3. Code

### 3.1 Package

- **`src/cleverly/_inference_status.py`.**
  - `POINT_ESTIMAND_KINDS`, `LONGITUDINAL_ESTIMAND_KINDS` (frozensets of the kind names of 1.2)
    and `KIND_RANGES` (the measured magnitude range of each magnitude-bearing kind, 1.2 item 2,
    the policy kinds' route `"classifier"` and the working models' term counts), and
    `MEASURED_FOLLOW_SHARES: Mapping[key, float]` (the declared $f_{min}$ of each point
    non-static regime key, each learned-rule key and each `LTMLE` rule and stochastic key, 1.2
    items 2 and 3; empty in
    PR 1, which ships no such entry), so the ranges live in one table the docs generate from.
  - `follow_share(probabilities, observed, *, weights=None, uncensored=None) -> float` (new): the
    weighted mean over rows (the fit's row weights; 1 when unweighted) of the product, over the
    treatment nodes each row reaches, of the regimen's probability of the observed treatment, with
    a row censored before its last node counted as 0 (1.2 item 3). It reads the data and the
    declared regimen only (no learner, no fitted mechanism); for a learned rule the probabilities
    are the indicator of the fit's realized rule (1.2 item 2).
  - `PanelDesign` (frozen dataclass: `nodes: int`, `levels: int | Literal["continuous"]`,
    `censoring: Literal["none", "censored"]`, `outcome: Literal["end", "survival",
    "competing"]`; its docstring states that `"censored"` is a realized censoring event on
    declared columns, `has_censoring`, and that declared columns without an event read `"none"`
    because the estimator is then the uncensored one) and `MEASURED_DESIGNS` (the 30 grid
    designs).
  - `POINT_ESTIMAND_FLOORS: Mapping[tuple[str, str], int]` and
    `LONGITUDINAL_ESTIMAND_FLOORS: Mapping[tuple[str, PanelDesign, str], int]`, with an entry for
    **every measured key, including one whose floor equals the default** (so a lookup of a
    measured key never falls through; test 2). PR 1 holds the shipped entries of 1.2 item 1.
  - `UNMEASURED_ESTIMAND_STATUS = "unmeasured_estimand_plugin"`, added to `PARAMETER_STATUSES`
    (1390), with its status record placed in `STATUS_RECORDS` after `few_cluster_plugin` (940) and
    before `few_cluster_estimand_plugin` (995), the precedence of 1.2 item 5.
    `UNMEASURED_REASONS`, the closed set of 1.2 item 5.
  - `ParameterEstimate` (`inference/influence.py:1073-1307`) gains `floor_family`,
    `floor_count`, `estimand_floor` and `floor_reason` (1.2 item 5, 3.1 "Derived estimates"); the
    printed tables and `summary()` read them.
  - `estimand_interval_floor(family, kind, *, design=None, follow=None, longitudinal) ->
    tuple[int, InferenceStatus, str | None]` replaces the `arm_mean: bool` signature (381-414).
    It holds the follow-share comparison, so the key, family included, is read in one place: when
    the key has a `MEASURED_FOLLOW_SHARES` entry and `follow` is below it, or `follow` is given and
    the key has no entry, it returns 40, `unmeasured_estimand_plugin` and `"outside the measured
    magnitudes"`. Otherwise it returns the entry,
    `few_cluster_estimand_plugin` and no reason when the key is present; `FEW_CLUSTER_THRESHOLD`,
    `unmeasured_estimand_plugin` and the reason when the family is a floor family and the key is
    absent (kind `None` included, with the reason the classifier gives); the default floor and
    `few_cluster_estimand_plugin` for `family=None` (whose fit status already applies). The fit's
    status is read at the family floor first (`cluster.py:751-815` keeps that), and a registry
    test asserts every entry is at least the family floor.
  - `MEASURED_CONTRASTS` (225-244) and the status records: the reason names the tables, the
    unmeasured status and the three new studies beside the arm-mean ones. `floor_table()`
    (417-455) prints each family's contrast floor and "per-estimate floors:
    POINT_ESTIMAND_FLOORS and LONGITUDINAL_ESTIMAND_FLOORS; an estimate without an entry, 40
    (docs/technical-reference/inference.md, Clusters)"; each estimate's own floor and reason are
    on the result (1.2 item 6).
  - `MEASURED_LONGITUDINAL_DESIGNS`, `ARM_MEAN_INTERVAL_FLOORS`, `ARM_MEAN_POINT_ESTIMANDS` are
    removed and their callers updated (no compatibility aliases, CLAUDE.md).
- **`src/cleverly/estimators/tmle.py`.** `point_estimand_kind(name, *, arms, msm_terms, msm_link,
  regime, magnitude, route, reference, stratum) -> tuple[str | None, str | None]` (new, beside the
  status hook) implements 1.2 item 2 and returns the kind, or `None` with its reason. It reads the
  name's stem, the treatment's arm count, the working model's link and term count (read at 7985),
  the regime type of an `ey_regime` name and its treated share (weighted by the fit's row
  weights), the reference of
  a contrast (6317-6345), an IPSI $\delta$ or tilt ratio, a shift's $\lvert\delta\rvert / \mathrm{sd}(A)$ on
  the fit's rows, the resolved ratio route (3209-3263), and whether the name carries a stratum; any
  other name gives `None` (four or more arms, optimal values, tuned caps, `ModifiedPolicy`).
  `estimand_status` (7023-7034) reads `estimand_interval_floor(family, kind, follow=...)`, with
  `follow` the follow share on the fit's rows of a non-static regime (`follow_share` of its
  declared probabilities at the observed treatments) or of the fit's learned rule (`follow_share`
  of the `realized_arms` indicator), and `None` for every other kind; the ATE keeps the fit
  status. The bootstrap's `estimand_floors` (4019-4027) and the analytic result record every
  reported name's floor and reason, read from the estimates' fields.
- **`src/cleverly/longitudinal/estimator.py`.**
  - `panel_design(data) -> PanelDesign | None` replaces `measured_design` (5245-5280). `levels`
    is $L$ when every node is categorical and every node observing more than one value observes
    exactly $\{0, \dots, L-1\}$; a node observed at a single value is a constant node, which the
    fit already labels (`constant_node_plugin`, through `precedent_status`), and does not set $L$.
    `levels` is `"continuous"` for the two measured continuous shapes, and the design is `None`
    for nodes with different multi-value level sets, no node observing two values, a held design
    (`is_held_node`), a mixed node, $L$ outside $\{2, 3\}$, more than 3 nodes, three continuous
    nodes, one continuous node with censoring, or a repeated outcome. `censoring` is `"censored"`
    when `data.has_censoring` (`data.py:2392-2394`) and `"none"` otherwise.
  - `regimen_kind(regimen, design, data) -> tuple[Literal["always", "never", "static", "rule",
    "stochastic", "policy"] | None, str | None, float | None]` (kind, reason, follow share)
    replaces `_static_arm` (5282-5292). It classifies
    by the node values first: a `Regimen`, or a `DynamicRegimen` whose every node is a constant,
    reads `"always"` or `"never"` at the design's top level or 0 at every node and `"static"`
    otherwise; then `"rule"` for a `DynamicRegimen` declared `rule_kind="known"` with a rule node,
    `"stochastic"` for one with a known `Stochastic` node, each returned with its `follow_share`
    on the fit's rows (weighted and with censored rows at 0, 1.2 item 3), which
    `estimand_interval_floor` compares with the key's entry, `"policy"` for a node `Shift` with a
    fixed cap or none inside the policy range and on the classifier route (the natural course
    `Shift(0.0)` included), and `None` with its reason otherwise (tuned caps, fitted policies,
    trimmed ratios, `ModifiedPolicy`, a shift outside its range, the binned-density route).
  - `_estimates` (4975-5220): `general` and `arm_general` (5038-5060) become a per-estimate status
    read through `estimand_interval_floor(family, kind, design=..., follow=...)`, the level's kind
    from its
    `regimen_kind` (`arm_mean_always_never`, `arm_mean_static`, `rule_mean`, `stochastic_mean`,
    `policy_mean`) and the contrast's from its pair (`contrast_always_never` for always against
    never; `contrast_static`, `rule_contrast` or `stochastic_contrast` for a pair with one static
    side; `policy_contrast` for a policy against the natural course; `None` for two non-static
    regimens). The curve case reads the same table under its curve design, so the
    `not data.reports_curve` guard (5048) goes. `floors[name]` (5136-5139) records every floor and
    reason. The replay call (12449-12479) passes the design in place of `measured_design`.
  - **The contrast composition.** Today an unmeasured contrast also takes the statuses of its two
    levels (5185-5187), and only the measured contrast reads its levels at the family floor
    (5175-5184). With per-kind floors a contrast's floor can lie below its levels' (a cluster
    effect partly cancels), so every contrast with a kind reads its two levels at **its own**
    floor, as the measured branch does now, and keeps the levels' non-floor statuses (constant
    node, out of range) through `precedent_status`. A contrast with no kind takes the unmeasured
    status. `measured_contrast` (5221-5243) is removed.
  - `_msm_estimates` (5658-5708): the coefficient status reads `msm_<link>` on the fit's design
    when the working model has the measured term count, and `None` otherwise.
  - `_policy_estimates` (5295) is unreachable with clusters (the policy-weighted refusal, 556);
    no change.
- **Derived estimates.** The rule lives in the two functions every derived route passes through,
  `smooth_contrast` (`results.py:457`) and `ratio_contrast` (1157); `linear_functional` (1427-1495)
  calls `smooth_contrast`, so `rmst()` (`estimator.py:2832`, through `_linear`, 2988) and the stored
  restricted means (`_restricted_estimates`, 1248-1262) pass through it too. The public methods
  (`base.py:961`, 1049; `estimator.py:2483`, 2585, 2832) do not apply it. A floor-family fit records
  on each estimate it reports its floor family and the count its status compared
  (`ParameterEstimate.floor_family` and `ParameterEstimate.floor_count`, the `fewest_clusters` value
  the fit used: the fewest positive-mass clusters, in one stratum for a stratified fit,
  `cluster.py:538-590`, `tmle.py:7006`), set where the fit sets the estimate's status. The choke
  points receive only `cluster=` and so cannot count strata or positive mass; they read both fields
  from their inputs and no caller passes them: when any input carries a floor family and the
  smallest `floor_count` of those inputs is below 40, the derived estimate takes
  `unmeasured_estimand_status` with floor 40, `unmeasured_estimand_plugin` and reason `"derived
  after the fit"`, after `inference_status` (`results.py:133-157`) takes its inputs' statuses.
  `precedent_status` then decides by the order of 1.2 item 5: an input at `few_cluster_plugin` (its
  fit below the family floor) keeps that status and the fit floor; otherwise the derived estimate
  reads `unmeasured_estimand_plugin`, also when an input reads `few_cluster_estimand_plugin`. The
  derived estimate records `estimand_floor=40`, `floor_reason="derived after the fit"` (when its
  status is the unmeasured one), `floor_family` and that `floor_count` itself, so a derived estimate
  of a derived estimate keeps the label. **The derived bootstrap.** Every derived route ends in
  `with_derived_bootstrap` (`results.py:1375-1394`), whose `derived_bootstrap` summary takes
  `below_floor` and `cluster_floor` from the inputs' own summaries (1366-1373). The rule is applied
  there from the derived estimate's status, so the analytic and the bootstrap interval of one
  estimate carry one label: when the derived estimate reads `unmeasured_estimand_plugin` (or
  `few_cluster_estimand_plugin`), the summary reads `below_floor=True` and `cluster_floor` equal to
  the derived estimate's floor (40), and otherwise it keeps the inputs' flags as today. Reading the
  derived estimate's status, not re-deriving the rule from the inputs, keeps a single source for the
  label. `median_derived` (repeated splits) is outside every floor family and unchanged. The other
  callers of the two functions (`survival/result.py:1358`, 1414, `longitudinal/structural.py:2528`,
  `atmle_result.py:503`) build from estimates outside the floor families, which carry no floor
  family, so they are unchanged (test 8). `CausalStudy.contrast` (`study.py:371`) delegates and
  needs no change.
- **`src/cleverly/inference/cluster.py:751-815`.** `unmeasured_estimand_status` gains `status=`
  (the parameter status to set below the floor) and `reason=`. The count it compares is
  `fewest_clusters` (538-590), which for a stratified fit is the fewest positive-mass clusters in
  one stratum (740-748), so a stratum kind's floor is read on that count; S-l1 measures it on the
  same count (5.1). **`inference/results.py:1544-1650`.** Docstrings of `estimand_floors` and
  `estimand_floor_reasons`. **Status readers.** `sensitivity/marginal.py:556` (which *refuses* the
  marginal bound for `few_cluster_estimand_plugin`), `assessment.py:6921`,
  `cluster_jackknife.py:600-615`, the bootstrap `cluster_floor` filter (`results.py:1627`) and
  `is_labelled` (plots) treat `unmeasured_estimand_plugin` as they treat
  `few_cluster_estimand_plugin` (test 9). A new floor changes which estimates `marginal_bounds`
  answers; section 6 says so.
- **`src/cleverly/_support.py`, `_support_rows.py`.** `interval_floor` (529-543) stays the fit
  floor. The t-tier support rows that read `ARM_MEAN_INTERVAL_FLOORS` read the tables; the
  `EXEMPT_STUDIES` entries of 1.2 item 6.

### 3.2 Studies (cleverly-tmle, declared before their runs)

- **`tests/studies/few_cluster_floor.py`.** `arm_mean_floor` (1968) generalizes to
  `kind_floor(cells, *, family, kind, anchor, contrast_floor, ladder, owner, prefix,
  clause_one_laws, lost)`: the same rule (the smallest ladder count, at least the contrast floor,
  from which every count passes for every estimate of the kind, every configuration and law; a
  red at or above the anchor raises it; a red at 39 gives 40; never chance; the same owners
  loop). No entry is bounded by another kind's (1.2 item 3). `clause_one_laws` becomes a per-kind
  mapping. `arm_mean_floor`
  becomes a call of it with `kind="arm_mean"`, and a test pins that the committed S-k and S-k2
  floors are reproduced. `estimand_floor` (1753-1771) reads the tables by kind and design.
  `transfer_floor(cells, *, shipped, ...)` gives `max(shipped, kind_floor(...))` for a transfer
  key (5.4). The sizing helpers of 5.0: `ADEQUATE_COVERAGE` (`EXPECTED_FLOOR_COVERAGE`, 0.925),
  `ADEQUATE_BIAS` (0.10), `ADEQUATE_RATIO` (0.70), `ADEQUATE_SE_RATIO` (1.10),
  `CHANCE_RAISES` (0.5), `STUDY_REPLICATES` (8,000); `boundary_pass_probability(R)` (G1, G2 and
  both control clauses of one cell at the adequacy boundary, the product
  `family_pass_probability` takes at 2197-2222); `predicted_floor(pilot_cells, ladder)`;
  `worst_case_chance_raises(keys, R)`; `follow_share_bound(pilot_rows, ladder)` (the declared
  $f_{min}$ of 1.2 items 2 and 3: per count the smallest per-(regimen, law) 5th percentile, then
  the largest over the ladder).
- **`tests/studies/clustered_unequal_laws.py`.** Keywords on `informative_mean` (96-122) and
  `draw_informative`, all defaulting to the registered values so every committed draw is
  unchanged (a pin test): the cluster covariate coefficients `share_propensity`, `share_outcome`
  and `share_modifier` (0); `design="bernoulli" | "complete"`; `arms=2 | 3`; `treatment="binary" |
  "dose"` with the dose latent coefficient `dose_latent` (5.1); `strata="none" | "complete"` (the
  strata laws of 5.1); `treatment_terms` (the treatment main and interaction coefficients of the
  outcome logit, default the registered $0.8a$, so the rule laws of 5.1 set $4\,aW_1$, and the
  anti-aligned rule laws $-4\,aW_1$, in place of $0.8a + 0.8aV$). Exact truths for every gated
  estimate of 5.1.
 The share-law keywords and
  the truths of the ATE, `ey0`, `ey1` and ATT land first, in step 2 (8).
- **`tests/studies/few_cluster_confirm.py`** (new, step 2): the confirmation of 5.1, its declared
  seed `CONFIRM_SEED` (a test asserts it differs from every registered study seed and from the
  streams S-l1 later declares), its readings and its diagnosis.
- **`tests/studies/clustered_panel_laws.py`** (new): the panel law of 5.2 with exact truths for
  every regimen, horizon, cause and working model of the grid, and **`PanelKnownMechanism(design,
  role)`**: the generating treatment and censoring probabilities with the design passed
  explicitly (nodes, levels, censoring), `classes_ = range(levels)` per node, and the columns it
  reads named, never inferred from the design width.
- **`tests/studies/few_cluster_point_estimands.py`** (+ `_properties.py`), **`few_cluster_
  longitudinal_designs.py`** (+ `_properties.py`), **`few_cluster_longitudinal_msm.py`** (+
  `_properties.py`): `StudyRecord`s, pilots writing the outputs of 5.7 (rev 6.1), new
  slugs and named seed streams (`stream_seed(STUDY, ...)`, with a `rerun` stream for 5.0's at-cap
  rule), `--shard` support for all three, `DIFFERENTIAL_BUDGET`,
  `SYNTHETIC_MODULES`/`UNCOMMITTED_MODULES` registration, tier entries in `tests/tiers.py` within
  `tests/ci-budget.json`, and areas in `tests/docs_map.py`. Each `StudyRecord`'s `limits` lists
  the learners the study fitted, as information (`guide/studies.md`, "Nuisances in estimator
  studies"): the package `GLM` (binomial or multinomial by node), the declared known mechanisms,
  the `GLM` classifier of the ratio route, and on S-l1 the treatment-interacted logistic outcome
  learner of the learned-rule fit, each named as a study arm that isolates the estimator, not as a
  recommendation (7). S-l1's learned-rule cells carry a
  per-draw truth (`truth_varies_by_replicate=True`), from a harness that reuses
  `_learned_rule_law`'s fold refit (`fold_rule`, 468-540, and the refit check of `harness`) and
  refuses a replicate whose refit rule differs from the fit's (rule L4). Its value integral is new:
  `rule_value` (443-462) runs the trapezoid rule on $W_1 \sim U(-1, 1)$ for each level of a binary
  $W_2$, while the rule laws have $W_1, W_2, V \sim N(0, 1)$ and the latent $u$. The new
  `rule_law_value(rule, law)` uses the half-space structure (review 4 m2: a tensor Gauss-Hermite
  rule in $(W_1, W_2, V)$ converges slowly on the rule's jump, 5 to 73 Monte Carlo SEs off at 20
  to 60 nodes). A fold rule of the interacted arm is $1\{z > 0\}$ with
  $z = b_0 + b^\top(W_1, W_2, V)$, and on the rule laws $\bar Q_0(a, w) = h_a(x_a)$ with
  $h_a(x) = E_u\, \mathrm{expit}\{x + (c + m a)u\}$ and $x_a$ linear in $(W_1, W_2, V)$ plus the
  size terms. The value is $E[h_0(x_0)] + E[h_1(x_1) 1\{z > 0\}] - E[h_0(x_0) 1\{z > 0\}]$, and
  $(x_a, z)$ is bivariate normal for each size, so each term is
  $\int_0^\infty \phi_z(z)\, E[h_a(x_a) \mid z]\, dz$, a one-dimensional integral of a smooth
  function over a half-line: 64-node Gauss-Legendre in $z$ to 12 SD, the inner mean by 40-node
  Gauss-Hermite in $x_a$ given $z$, with $h_a$ tabulated once per law (60-node Gauss-Hermite in
  $u$ on 6,001 points, cubic interpolation). A constant rule and a rule whose $z$ is an exact
  multiple of $x_a$ are exact half-line integrals. On the unequal laws the value sums over the
  size law with row weights, as the other truths do. `rule_laws_rev5.txt`: against an adaptive
  evaluation of the same reduction the tabulated rule differs by at most $8 \times 10^{-8}$, and
  both agree
  with a Monte Carlo of $10^7$ rows within 1.3 MC SEs on every probed rule (the tensor rule was off
  by 5 to 73). The integral costs 0.46 ms per rule and size (38.8 ms for a stacked draw on an
  unequal law, five fold rules over 17 sizes), whatever the count, and the budget of 5.1 prices
  it per draw (2.8 CPU s per replicate). Test 10 pins it. The per-draw target is
  the fold average of the fold rules' values for the stacked and fold-evaluated fits, and the
  value of the one rule learned on all rows for the in-sample fit (`cross_fit=False`,
  `builtin.py:245-246`; `fold_rule` already treats its one pseudo-fold as all rows). The
  learned-rule fit's outcome learner is declared in the study module as its arm (5.1), not read
  by any label. Every

  study fit runs with one BLAS thread (the timings of 5.1 to 5.3 assume it), and every stratified
  draw records the package's count (`fewest_clusters`).
- **`tests/studies/evidence/red_cells.py:730`.** The `X54-estimand-floor` keys gain the three
  slugs; `X54-cluster-floor` gains S-l1's transfer cells (5.5).

## 4. Tests (fast tier)

Each check names the component that can vanish at the truth and the witness or mutation that
catches it.

1. **Kind classification.** `point_estimand_kind` and `regimen_kind` on every name and regimen the
   probes produced (`probe_scope.txt`, `probe_ltmle_stochastic.txt`, `probe_l2.txt`,
   `probe_l4.txt`), each mapped to its 1.2 kind or to `None` with its reason. Witnesses:
   `att[1 vs 0]` on three arms reads `None`; `ey[0]` on three arms reads `arms3_mean` and on four
   arms `None`; `ate[S=0]` reads `stratum_ate`; `first` on the cross-fitted measured design reads
   `arm_mean_static`, never `arm_mean_always_never`; `DynamicRegimen("x", (1, 1),
   rule_kind="known")` reads `arm_mean_always_never`, as `Regimen((1, 1))` does. One witness
   outside each measured range reads `None` with `"outside the measured magnitudes"`:
   `Incremental(3.0)`, `RiskRatioTilt(0.25)`, a `Shift` of 0.6 observed dose SD, a rule treating
   5% of rows, a stochastic regime of treated share 0.9, a three-term working model, a projection
   on two modifiers, the binned-density route, a `ModifiedPolicy`, an `LTMLE` node shift of 0.6 SD,
   and `ate_ipsi[2 vs 0.5]` (reference outside the table); with each, the in-range witness beside
   it reads its kind. `ate_regime` on a fit whose reference is a rule reads `None` with `"two
   non-static regimens"`. Follow-share witnesses, on a fit whose `MEASURED_FOLLOW_SHARES` entries
   are patched to a known $f_{min}$: on a point fit on the share-law covariates with the
   propensity index doubled, the rule $1\{\text{index} < 0\}$ (treated share about 0.5, inside
   $[0.2, 0.8]$, follow share the mean of $\min(g, 1-g)$, about 0.22, below a patched 0.277)
   reads `None` with `"outside the measured magnitudes"` while $1\{W_1 > 0\}$ reads
   `regime_mean`; on an `LTMLE` fit, the rule "the level the mechanism makes least likely given
   $(W_2, L_k)$" reads `None` below a patched bound above its follow share while the measured
   rule reads `rule_mean`, and a stochastic regimen with $q_k$ the less likely level's
   probability 0.9 reads `None`; on a learned-rule fit of a constructed anti-aligned law, whose
   realized rule follows on about 0.45 of rows, `ey_learned_rule` reads `None` under a patched
   0.50 and `learned_rule_mean` under 0.40, and the three learned-rule kinds read the same
   comparison. The follow share is computed from the data and the regimen (for a learned rule,
   from `realized_arms`) with the fit's mechanism replaced by a constant, and the reading does
   not change (no learner is read). **Weights and censoring** (review 4 m5): a weighted point fit
   whose zero-weight rows all follow the rule reads `None` (their inclusion would lift the share
   above the patched bound); an `LTMLE` fit whose censored rows followed the rule up to their
   censoring reads `None` when the censoring rate is doubled (the share falls), while the same
   fit without the extra censoring reads `rule_mean`. Mutations: classifying by stem alone (so
   `att[...]` reads `att`), `first` as always (so it reads entry 9), constant nodes read as a
   rule, ignoring each magnitude or the route (so the out-of-range witness reads the kind),
   ignoring the follow share (so the adverse rules and the anti-aligned learned rule read their
   kinds), counting zero-weight rows, counting a censored row through its reached nodes (so the
   doubled censoring raises the share) and comparing against another family's entry (the bound
   looked up without the family) each fail.
2. **No silent fallback, and the reason.** One constructed clustered fit per (family, design) at
   a count $c$ at or above the family floor; on that fit, every kind's entry is patched to $c$ and
   then $c + 1$, and the estimate reads the fit's status and then `few_cluster_estimand_plugin`;
   a lookup that falls back to a default ignores the patch and fails. For an entry equal to the
   family floor, the estimate one count below reads `few_cluster_plugin` (the fit status). A key
   without an entry reads `unmeasured_estimand_plugin` at 39 and the fit status at 40, and its
   `estimand_floor_reasons` entry and the `summary()` line name the reason the classifier gave
   (mutation: a reason dropped or replaced by a constant fails). The same pair runs on the
   bootstrap stamp (`cluster_floor` names the entry, `results.py:1645`) and on the analytic
   `estimand_floors`.
3. **Design key.** `panel_design` on one panel per factor value, and: declared censoring with
   events reads `"censored"`; declared censoring without any event and no declared columns both
   read `"none"`; a binary 2-node panel whose second node is observed only at 0 keeps `levels=2`;
   a one-node panel observed only at 0 reads `None`. Witnesses that read `None`, each with a
   mutation that makes it read a grid design and fails: 4 nodes, 4 levels, node 1 on
   $\{0, 1, 2\}$ with node 2 on $\{0, 1\}$, a held design, a mixed node, a repeated outcome,
   3 continuous nodes, 1 continuous node with censoring. Mutations that ignore levels, read the
   declared columns in place of `has_censoring` (so "declared, no event" reads `"censored"`), or
   ignore the outcome type each make a fit read another design's entry and fail.
4. **Contrast composition.** A rule-against-never contrast whose kind floor is below the rule
   mean's floor, at a count between them, keeps the fit status while the rule mean is labelled.
   Mutation: restoring the level-status precedence (5185-5187) labels it and fails. A constant-node
   level still passes its status to the contrast (witness on a constructed constant node). A
   rule-against-rule contrast reads `unmeasured_estimand_plugin`. A shift against the natural
   course reads `policy_contrast`.
5. **MSM link and size.** A logit working model reads `msm_logit` and an identity one
   `msm_identity`, on a fit where the two entries differ; mutation ignoring the link fails. A
   working model with one term more than the measured count reads `None`; mutation ignoring the
   term count fails.
6. **Registry.** Every entry is at least its family's contrast floor and at most 40; every point
   non-static regime key, every learned-rule key and every `LTMLE` rule and stochastic key with an
   entry has a
   `MEASURED_FOLLOW_SHARES` entry equal to the study module's declared $f_{min}$; every computed
   composition of 1.1 maps to a kind with an entry once its study registers, or to a 1.3 item; no
   key names a refused composition; every kind of 1.2 has an owner study; `KIND_RANGES` equals the
   magnitudes the study modules declare.
7. **No floor falls in PR 1.** A snapshot of every estimate's floor and status on a grid, generated
   by a script run on a worktree of `69f2ff1e7` and committed as a fixture with the script (so the
   old rule is the old code, not a copy): each family; every point name of 1.1; `LTMLE` designs at
   1 to 3 nodes, 2 and 3 levels, continuous nodes, declared censoring with and without events,
   end, survival and competing outcomes; regimens never, always, first, middle, rule, stochastic;
   counts on both sides of every floor; a derived log ratio, a point `ratio`, an `rmst` and a
   stored restricted mean. PR 1's floors and statuses on the same grid are asserted never below the
   snapshot's, and equal except a declared list, each with its reason: (a) an estimate with no
   entry, old default, new 40 under `unmeasured_estimand_plugin` (1.3); (b) a derived estimate,
   the same; (c) a one-node panel observed at one level, old measured design, new `None`. `first`
   on the cross-fitted measured design is the witness: its floor moves from 20 to 40, never to 9.
8. **Derived estimates.** One witness per route on a clustered floor-family fit, each reading
   `unmeasured_estimand_plugin` with reason `"derived after the fit"` below 40 and the ordinary
   status at 40: on a fold-evaluated fit at 8 clusters, where `ey0` and `ey1` read
   `influence_curve` (floor 8), `result.contrast(lambda x: np.log(x[0] / x[1]), ["ey1", "ey0"],
   scale="ratio")` and `result.ratio("ey1", "ey0")`; on a cross-fitted `LTMLE` fit at 12 clusters,
   `result.ratio(...)` of two arm means; on a cross-fitted survival fit, `result.rmst(...)` and a
   restricted mean stored under `restricted_horizons=`. Mutations: applying the rule in
   `TMLEResult.contrast` only (the other four witnesses stay unlabelled), and inheriting only the
   inputs' statuses, each fail. **Bootstrap witness** (review 3 M1): a clustered in-sample point
   fit with a cluster bootstrap at 8 clusters, between the inputs' floor (`ey0`, `ey1` at their
   patched entry 6) and 40; `result.contrast(...)`'s bootstrap summary reads `below_floor` with
   `cluster_floor == 40`, as its analytic status does; mutation: leaving `with_derived_bootstrap`
   unchanged (the summary keeps the inputs' unflagged summaries) fails. **Count witness** (review
   3 m4): a stratified point fit at 80 clusters with 39 in one stratum, whose reported estimates
   read `floor_count == 39`; `result.contrast(...)` reads `unmeasured_estimand_plugin`; a weighted
   fit at 41 clusters with 2 of zero mass reads the same; mutation: counting `len(unique(cluster))`
   at the choke point fails both. **Non-family witness** (review 3 m5, review 4 m4): a clustered
   SDR fit at 25 clusters (outside every floor family, `longitudinal_floor_family`, 333-356; at
   25, above SDR's default floor of 20, its inputs read `influence_curve`), whose
   `result.contrast(...)` keeps `influence_curve`; mutation: the rule keys on clusters alone (any
   clustered input) labels it and fails. **Precedence witnesses** (review 4 m4): a stacked fit at
   8 clusters whose `ey1` reads `few_cluster_estimand_plugin` below its `arm_mean` entry 10, and whose
   `result.contrast(...)` of `ey1` and `ey0` must read `unmeasured_estimand_plugin` with
   `estimand_floor == 40` and `floor_reason == "derived after the fit"`, and `summary()` of the
   returned estimate prints both; mutation: the new record placed after
   `few_cluster_estimand_plugin` in `STATUS_RECORDS` (the derived estimate then reads its input's
   status and loses the reason) fails. A fold-evaluated fit at 7 clusters, below its family
   floor 8, whose estimates read `few_cluster_plugin`: its derived estimate also reads
   `few_cluster_plugin`, and the summary names the fit floor 8; mutation: the new record placed
   before `few_cluster_plugin` fails.
9. **Status readers.** Parametrized over the readers of 3.1 (the marginal bound, the jackknife,
   the assessment, the bootstrap `cluster_floor` filter at `results.py:1627`, `is_labelled`): each
   treats `unmeasured_estimand_plugin` as `few_cluster_estimand_plugin`. Mutation: a reader that
   tests equality with `few_cluster_estimand_plugin` only fails.
10. **Laws.** Each new law's truths against a Monte Carlo of $4 \times 10^6$ rows within 4 MC
    standard errors (point laws: ATT, ATC, the MSM and projection coefficients, the regime
    grid, the IPSI, tilt and shift means, the three-arm means, the stratum estimands; panel law:
    every regimen, horizon and cause of the grid, and the working models). Nonzero witnesses: on
    the share law $|\mathrm{ATT} - \mathrm{ATC}| \ge 0.02$ (from the $0.8\,aV$ term; 0.0034
    without it), so a swapped truth key fails by more than 10 bias SEs at $R = 6{,}000$; dropping
    $V$ from the truth's propensity moves the ATT truth by at least 0.01; on the
    complete-randomization law $\mathrm{ATT} = \mathrm{ATE}$ exactly and a Bernoulli draw breaks
    the fold-evaluated admission (the refusal fires); on the dose law the shift contrasts are
    $+0.026$ and $-0.027$ (`range_rev3.txt`), and dropping the dose latent term moves them by more
    than 6 MC SEs; on the strata laws the two strata's ATEs differ by at least 0.02, so a swapped
    stratum key fails, and every draw's package count is $J$ (row stratum) or $\lfloor J/2
    \rfloor$ (cluster stratum); on the survival and competing laws, a mutation that shares one
    latent across event nodes moves the risk at the last horizon by more than 6 MC SEs. The
    learned-rule harness reproduces the fit's rule on every validation row of 20 smoke draws per
    family, and a mutation that refits on another fold's training rows fails. The rule laws'
    value integral (`rule_law_value`, the half-space reduction of 3.2) against a Monte Carlo of
    $4 \times 10^6$ rows ($u$ integrated by quadrature) within 4 MC standard errors, for five fixed
    rules: $1\{W_1 > 0\}$, $1\{W_1 + 0.5V > 0\}$, $1\{W_2 > 1\}$ and two oblique rules with an
    intercept, $1\{0.3 + W_1 - 0.4W_2 + 0.6V > 0\}$ and $1\{-0.5 + 0.6W_1 + 0.8V > 0\}$, on an
    equal and an unequal strong rule law, and $1\{W_1 < 0\}$ on the equal anti-aligned law
    (`rule_laws_rev5.txt`: within 0.8 SE of a $10^7$-row Monte Carlo on all eight); the tabulated
    implementation equals an adaptive-quadrature evaluation of the same reduction to $10^{-7}$; a
    constant rule and a rule with $z$ a multiple of $x_a$ (the degenerate branches) against their
    closed half-line forms. Nonzero witness: dropping the integral over $u$ (using $u = 0$) moves
    the value of $1\{W_1 > 0\}$ by 0.0061, 25 MC SEs. Range checks per
    outcome type: every gated mean, risk and incidence, of every regimen, horizon and cause, lies
    in $[0.2, 0.8]$ (`range_rev3.txt`: curves 0.217 to 0.703, end-of-study means 0.361 to 0.776,
    point share laws 0.464 to 0.567), and the regime grid's treated shares are 0.20, 0.50 and
    0.80 to 0.01. Registered draws of `clustered_unequal_laws` and `clustered_longitudinal_laws`
    are reproduced bit for bit at the default keywords.
11. **Known panel mechanism.** `PanelKnownMechanism` against the generating probabilities on every
    design, node and level (three-level multinomial included), and for censoring, to `1e-12`.
    Mutation: swapping two columns of the same width (`L_2` and `A_1` on a two-node design) fails.
12. **Scale reading.** The study reads every estimate on its inference scale (`log_psi` against
    the log truth for `rr`, `or`, `paf`, `arms3_rr`, `arms3_or`, `log_crr_projection`). A
    constructed estimate covered on the raw scale and not on the log scale catches a reader that
    compares `psi`.
13. **Study design tests** (`tests/unit/test_few_cluster_point_estimands_design.py` and two
    longitudinal ones): the sizing check of 5.0 from the committed pilot tables (the adequacy
    constants, each key's predicted floor and its cells at or above it, each key's boundary pass
    probability at the study R of 8,000, the worst-case expected number of chance raises at
    8,000 over the three studies, at most 0.5, and the keys below the per-key target, which must
    be none unless the step-3 probes changed a key's cells); predicted reds and floors; the
    declared follow-share bounds $f_{min}$ (1.2 items 2 and 3) from the pilot rows, by
    `follow_share_bound`, with **two noise readings per key and count, declared now** (review 4 M1):
    (i) the share of each measured regimen's own pilot draws below $f_{min}$, and (ii) the share of
    draws at or above $f_{min}$ of the test-1 witness on the study law's covariates (point: the
    doubled propensity index; `LTMLE`: the least likely level, on the two- and three-node designs,
    since at one node it is the measured adverse rule). Gated, each share pooled over the laws
    (point) or the two size laws (`LTMLE`): for every point key, (i) is at most 0.01 at every ladder
    count for the six favourable regimes and $1\{W_1 < 0\}$, and for a neutral rule (an independent
    fair coin per row) the share below $f_{min}$ is at most 0.01 (`follow_share_rev5.txt`: at most
    0.0001, 0.003 and 0.0003); for every `LTMLE` rule key, (i) for the favourable rule and the
    neutral-rule share below $f_{min}$ are at most 0.15 at every count and at most 0.05 from 10
    clusters (planning, worst design: 0.094 and 0.081 at 4 clusters, 0.022 and 0.006 at 10).
    Reported, not gated, because they measure the noise at the bound itself: (i) for the
    propensity-index rule and the `LTMLE` adverse rule (planning 0.02 to 0.13 and 0.03 to 0.36), and
    (ii) (planning: point 0.15 at 6 clusters to 0.006 at 39; `LTMLE` 0.36 to 0.94 on the two- and
    three-node designs, the least likely level following almost as often as the adverse rule). The
    stochastic keys' readings are reported only (1.2 item 3 states their narrow claim). A gated
    reading that fails sends the key's bound back to the row thread before the declaration;
 `clause_one_laws` per kind from the
    pilot ratios, the terminal clause-1 rule (5.0), the primary rule, the budget projection,
    ladders and laws, and the declared readings. `kind_floor` and `transfer_floor` on constructed
    summaries: the four cases of plan JK 3.2 (a red at 10 gives 15, reds at 10 and 20 give 30, a
    red at 39 gives 40, reds only below 8 give 8) per kind, a kind whose estimates fail at
    different counts takes the highest, a transfer key never falls below its shipped entry,
    and the anchor-cap mutation fails. `boundary_pass_probability` equals
    `family_pass_probability` at the boundary values, and at 8,000 the study's largest key
    passes the per-key target (`sizing_rev5.txt`: 0.999944 for S-l2's 1,824 cells, the largest key).
    The
    at-cap list: the cells of any key whose boundary pass probability at 8,000 falls below the
    target, with each key's predicted floor (empty on the declared design). **Learned-rule pilot
    witness** (review 3 B1, review 4 m1), on every pilot cell of the learned-rule fit (each
    configuration, rule law and count): the learned rule's treated share on the fit's rows
    (`realized_arms`) lies in $(0.05, 0.95)$ on at least 0.90 of the draws, its median lies in
    $[0.25, 0.75]$, and the rule is constant on the fit's rows on at most 0.05 of the draws. A
    400-draw cell at a true constant share of 0.02 exceeds 0.05 with probability 0.0001 (review 4
    F5). An SE of 0 is not a witness criterion: such a draw counts as withheld in the study (5.0),
    so it is a miss, never a covered zero-width interval. The share of SE-0 draws is reported per
    cell. **Consequence of a failed witness**, declared now: the learned-rule kinds' cells at that
    count, on every law and configuration of the family, read below floor (a count at which the
    cells cannot hold a varying rule measures arm means, not the learned rule), so the kinds'
    predicted floor is at least the smallest count from which every pilot cell passes. No law is
    changed for it: the declared latent step raises $|c|$ and $m$, which moves the fitted
    treatment coefficient further and would make a constant rule more likely, not less. Mutation:
    the same pilot with the study's main-terms outcome learner must fail
    (`probe_learned_rule.txt`: it fails in every cell, with constant rules on 0.47 to 1.00 of draws,
    against at most 0.02 for the declared learner on the rule laws; `probe_learned_rule_rev5.txt`
    for the anti-aligned laws). The design test also reports each learned-rule key's $f_{min}$ and
    its two noise readings as for the regime keys.

14. **Reference composition.** On 20 smoke draws per design, the contrasts against `always` that
    S-l2 composes from the `reference="never"` fit (the levels' estimates through
    `with_components`, as `_estimates` composes them) equal the package's `reference="always"`
    rows to `1e-12` in estimate, SE and interval.
15. **Post-run.** Each table entry equals `kind_floor` or `transfer_floor` recomputed from the
    committed summary (5.7: S-l1 to S-l3 commit summaries and moments, not every per-draw row);
    every red is owned (5.5); any other red raises.
16. **Confirmation readings and defect check.** The readings of 5.1 on constructed hit counts: at
    3,000 draws and 112 cells a cell with 2,633 covered draws fails Holm's first step and one with
    2,634 does not (`confirm_power.txt`), the Holm steps after the first on a constructed set, and
    the adequate and inconclusive readings at the 99% lower end. The defect check's recomputation
    (the cluster sandwich from the stored curves) equals the package SE to `1e-10` on 20 smoke
    draws per configuration, and a mutation that drops one cluster's sum fails.

17. **Moment record** (rev 6.1, 5.7): the five fast-suite checks of 5.7 on S-l1's committed record
    (artifact tier, measured time added to `tests/ci-budget.json`), and their unit witnesses on
    constructed cells and on whole cells of part (k)'s `few-cluster-floor-tmle` (six light cells read
    through `read_row_columns`; a sample of a cell's rows cannot reproduce its bootstrap, m4).
18. **Sequential looks** (rev 7.2, 5.8). (a) The boundaries (interim 3.89, fail 3.29 from 3,000,
    final 2.584 within 0.002) and the pass error 0.005 within 0.0002 at the threshold, by
    numerical integration on a grid of 0.001. (b)
    Deterministic witnesses on constructed per-look moments, each of which a named wrong
    implementation fails (plan review 7, M6): a G1 statistic between 2.576 and 2.584 at the final
    look reads red (catches the fixed-R level); a cell that passes at 2,000 and whose 8,000
    reading is red stays green (the lock); a configuration with one undecided cell continues and
    its decided cells keep their verdicts (stopping on some cells); a clause-2 failure at 2,000
    does not fail before 3,000 and fails at 3,000 (early fails); G2 at +0.30 SD and at -0.30 SD each
    fail, from 3,000 only (a sign error in either half); a clause-1 failure fails on a licensed
    law and is reported only on an unlicensed one; a configuration with 11 losses at 1,000 and 25 at
    3,000 is not red at 3,000, one with 31 at 3,000 is, and the imputation legs read at the
    look's level; a cell at 0.95
    with fixed counts passes at 1,000. (c) The clause bounds are the normal bound on the log ratio
    with the moments' delta-method SE, recomputed from the per-look blocks. (d) A process killed between the decision write and the checkpoint
    resumes with the same decisions. (e) A smoke key's decisions equal a recomputation from its
    rows.

## 5. Studies

### 5.0 Common rules

- **Cell rule** (unchanged): `few_cluster_rule(shown_only=True)`: G1, all-draw coverage with
  withheld and lost draws counted as misses, exact 99% lower end at least 0.90; G2, standardized
  bias equivalent within 0.25 SD. Control: clause 1, the paired IID-to-cluster SE ratio's 99% upper
  end below 0.80; clause 2, the positive's shown-only SE-ratio upper end at most 1.20. Arms per
  gated estimate: `t_reference` (positive) and `iid_t_control` (control), with the reported
  `normal_reference` and `t_j_minus_1_reference`. A cell whose lost fits exceed its failure bound
  (0.01) reads red in every role and takes a below-floor reading. **A zero standard error** on an
  estimate of a learned-rule kind (a draw whose learned rule is constant makes
  `ate_learned_rule` against the matching static arm exactly 0 with SE 0) counts as withheld: a
  miss under G1's all-draw rule, never a covered zero-width interval, and the draw leaves both
  control clauses' SE ratios (the clause-1 paired ratio would be 0/0, the clause-2 ratio 0). This
  removes the coverage inflation of a covered $[0, 0]$ interval against a zero truth (review 4 m1).
- **Which laws gate clause 1** (the part (k) IID control rule, extended per kind): before the
  property run, the design test reads each kind's pilot paired ratio on each law. A law gates
  clause 1 for a kind when the ratio is at most 0.70 at every pilot count; otherwise clause 1 is
  reported there and a red failing only it reads `control unpowered by law`. Clause 2 and the
  two-shown-draws condition gate on every law. Every kind must have at least one licensed law of
  each size type (equal, unequal), except the fold-evaluated family, which refuses every estimand
  at unequal total mass (`tmle.py:916-920`) and so has equal laws only. If a kind has none, the
  law's latent rises by the declared step (5.1, 5.2) and that kind's pilot repeats, recorded in
  `diag/`. **Terminal rule**, declared before the pilot: after the last declared step (S-l1: two
  steps; S-l2: one), clause 1 is reported only for that kind on that size type, its reds read
  `control unpowered by law`, and the docs state that the kind's floor rests on its positives and
  clause 2.
- **Clause-1 dispositions** (design review M1, declared 12-02 from the corrected pilot and the
  step pilot `diag/l-steps`; `CLAUSE_ONE_DISPOSITIONS` and `CLAUSE_ONE_STEP_CELLS` in the study
  module, recomputed by test 13). Licensing is read per (law, estimate) (design review point 1):
  100 of 331 estimates license no pilot law, 26 of them structurally (best ratio at least 0.95:
  MSM and projection slopes, the three-arm middle arm, the natural contrast on weak laws), the rest
  borderline (0.70 to 0.95, mostly at 6 to 8 clusters). Thirty keys miss a size type:
  - *Step 1 licenses* five keys, and the licensed step-law cells join the property run for that
    key's estimate and family only (36 draw keys, 118 estimate cells): fold-evaluated and stacked
    `known_regime_mean` on `equal10_ruleanti_step1`; fold-evaluated and stacked
    `learned_rule_mean` on `equal10_ruleweak_step1` (stacked also `unequal_ruleweak_step1`);
    stacked `att` on `unequal_share_step1`. Clause 1 gates on those cells; the key's floor reads
    every one of its cells, the step cells included.
    After the `DRTMLE` rerun at bounds 0.01 (re-review finding 1), `drtmle_known` `arms3_mean`
    joins at step 2 (`equal10_share3_step2`, `ey[2.0]`): six keys, 43 draw keys, 125 cells.
  - *Terminal rule* for 13 keys: `drtmle_known` `stratum_ate`, `stratum_paf`, `stratum_par` on
    the equal size type (steps 1 and 2 of `equal10_strata` license none), `shift_contrast` and
    `learned_rule_contrast_natural` in every family, and `stratum_ey_obs` in the `drtmle_known`,
    in-sample and stacked families (structural, no step run). Their reds failing only clause 1 on the missing
    size type read `control unpowered by law`; the docs name these keys.
  - Registration gates clause 1 on the committed `pilot-clause-one.csv` licensing plus the
    joining step cells (`clause_one_licensing`, M4); a key with no licensed estimate gates
    clause 1 nowhere (an explicit empty entry), never everywhere.
- **S-l2 and S-l3** read clauses 1 and 2 as a normal bound on the log ratio with the
  delta-method SE from the cell moments, at every look of 5.8, not the percentile bootstrap
  (rev 7.2: a percentile at the interim levels rests on under one resample of 10,000, and the
  per-look record can recompute only the moments' SE). Every other rule of this section holds for
  them as stated.
- **Positives gate on every law** the fit reads (a floor must hold where the dependence is weak).
- **Sizing**, declared before any pilot (`sizing_rev5.py`, output `sizing_rev5.txt`). A key's
  floor is raised by any red at or above it, so with many cells per key a calibrated interval can
  raise it by chance. The rule bounds the expected number of such chance raises over the three
  studies.
  - *Adequacy.* A chance raise is a raise of a key whose every cell at or above its predicted floor
    is adequate: all-draw coverage at least 0.925, $|$standardized bias$|$ at most 0.10 SD, the
    control's paired ratio at most 0.70 on a clause-1 law, and the positive's SE ratio at most
    1.10. The coverage 0.925 is the registered `EXPECTED_FLOOR_COVERAGE`
    (`few_cluster_floor.py:97`), the level the shipped floor studies are sized to resolve,
    not a cost choice. A cell between 0.90 and 0.925 satisfies the claim but is below the study's
    resolution; its red raises the floor, which errs toward the label, and the design test lists
    the pilot cells whose posterior lies mostly there as predicted reds. At 8,000 draws such a cell
    raises its key with probability 0.020 at a true 0.915 and 0.33 at 0.91 (review 3 E4).
  - *Predicted floor*, declared now: the smallest ladder count, at least the contrast floor, from
    which no pilot cell of the key has a Jeffreys 99% upper end below 0.90. Cells below it are
    predicted reds, owned below the floor, and leave the product. The pilot runs at **every
    ladder count** (400 draws per cell), so the predicted floor is read at the count itself, with
    no interpolation.
  - *Pass probability*, declared at the boundary: a cell's pass probability is G1, G2, clause 1 (on
    a licensed law) and clause 2 with every component on the adequacy boundary (coverage 0.925,
    bias 0.10, ratio 0.70, SE ratio 1.10, the standard errors of the last two rescaled to R from
    the committed arm-mean rows), the product `family_pass_probability` (2197-2222) takes. A key's
    pass probability is that value raised to its cell count at or above its predicted floor. For
    every adequate cell the true pass probability is at least the boundary value, so the bound
    holds whatever the pilot reads. The boundary is used in place of a pilot posterior: the
    posterior adds nothing at the declared R, and it would make the bound depend on the pilot. (A
    400-draw pilot leaves from under 0.1% of posterior mass below 0.90, at a reading of 0.95, to
    over 4% at 0.925 and 9% at 0.92, review 3 E4; G1 dominates the product to eight places.)

  - *S-l2 and S-l3* (rev 7.6; Eric, 2026-12-22: all gated cells of a new study together pass at
    least 90% of the time when the method is right). Each study's chance of any false red, its
    primary and every property key together, is at most 0.10, by a union bound: 0.05 for the
    primary and 0.05 over the keys, with every cell on the adequacy boundary. The design test
    checks it under the sequential rule. With every cell on the boundary the keys add 0.00026 for
    S-l2 (448 keys) and 0.00016 for S-l3 (180), so the cap stays at 8,000. This replaces the 0.5
    target below, which stays S-l1's record.
  - *Target and R.* At most 0.5 expected chance raises over all keys of the three studies: with
    $K = 752$ keys (S-l1 124, S-l2 448, S-l3 180: rev 7.3 added S-l3's two continuous designs), the
    per-key target is $1 - 0.5/K = 0.99934$ (S-l1 was sized at 740 keys, 0.99932).
    **Every study runs at R = 8,000**, the smallest R in steps of 2,000 from 4,000 at which each
    study's largest key reaches the target on the boundary (1,800, 1,824 and 456 cells: 0.999945,
    0.999944 and 0.999986 at 8,000, against 0.9858, 0.9856 and 0.9964 at 6,000). With every cell of
    the three studies on the boundary, the expected number of chance raises is 0.0076 at 8,000 and
    1.96 at 6,000 (`sizing_rev5.txt`), so 6,000 meets the target only under a pilot posterior and
    8,000 meets it for every adequate key. The design test reports the worst-case count at 8,000.
  - *At the cap.* If the step-3 probes or the declared pilot add cells so that a key's boundary
    pass probability at 8,000 falls below the target, the design test lists the key and its cells.
    Then a red in a listed cell at or above **the key's predicted floor (declared before the run)**
    is re-run once on the fresh `rerun` stream at 8,000 draws, and the cell's verdict is G1 and G2
    on the pooled 16,000 draws, declared now; the first run's row stays in `diag/`. A pooled red
    raises the floor (a below-floor reading for the cells under it), and the two-stage rule at
    most doubles G1's error at a cell on 0.90, from 0.005 to 0.01, a cost stated in the evidence
    page. On the declared design no key is listed (a key would need about 22,000 cells).
  - The planning figures of 5.1 to 5.3 are at R = 8,000; the pilot re-projects them.
- **Primaries** at 3,000 replications, `failure_bound=0.01`, no comparator (no pinned R package
  cross-fits with cluster sums; `docs/development/method-benchmarking.md`). Rule per study: the
  first listed cell whose pilot predictive G1 pass probability at 3,000 reaches 0.90; for S-l2 and
  S-l3 (rev 7.6), 8,000 replications and 0.95. A primary red
  below its kind's floor is held by `X54-estimand-floor`; one at or above it is a defect suspect.
- **Policy** `reporting`, declared before any run. Pilots: 400 draws per cell on the `pilot`
  stream, at every ladder count, before the declaration; a pilot cell's figures feed the design
  test only. The pilot writes the outputs 5.7 declares into `diag/l-pilot2/` (summary, moments and a
  compact per-draw file for the regime and learned-rule cells), summarized by script, never printed.

### 5.1 S-l1: `few-cluster-point-estimands`

- **Confirmation first** (its own early step, `diag/l-confirm/`, `few_cluster_confirm.py` with its
  own declared seed, disjoint from the pilot and property streams; declared here, before any run;
  its law keywords, truths and pins land before it, 8). Cells: in-sample and stacked `TMLE`, each
  with the known and the estimated mechanism; the ATE, `ey0`, `ey1` and ATT from one fit per draw;
  `equal10_share` and `unequal_share` as declared below (with the $0.8\,aV$ term); 6, 8, 10, 12,
  15 and 20 clusters; **3,000 disjoint draws per cell** (`guide/studies.md`, "Coverage readings").
  The gating cells are the ATE at or above its family floor (6) and `ey0`, `ey1` at or above the
  arm-mean floor (10): 48 plus 64, 112 cells.
  - *Readings*, declared now (`confirm_power.py`). Per gating cell, the exact one-sided p-value of
    coverage at least 0.90, $P(\mathrm{Bin}(3000, 0.90) \le \text{hits})$, which is the 99%
    Clopper-Pearson upper-end test. A cell reads **fail** when its Holm-adjusted p-value over the
    112 cells is at most 0.005, **adequate** when its 99% lower end is at least 0.90, and
    **inconclusive** otherwise. The confirmation reads **confirmed** when at least one cell fails.
    The family-wise chance of a false confirmation is at most 0.005 (0.0047 with every cell at
    0.90, 0 to five decimals at 0.91 and above). Power: one cell at 0.87 confirms with 0.90, at
    0.88 with 0.36; the 12 ATE cells of one configuration and law at 0.88 confirm with 0.995, the
    48 ATE cells at 0.89 with 0.58. A cell at the reviewed 0.909 reads inconclusive with
    probability 0.84 and adequate with 0.16: the confirmation does not resolve 0.909 from 0.90, and
    S-l1's transfer cells, at R = 8,000, do (5.4).
  - *Diagnosis* on the same draws, for every cell: (i) the oracle curve, the cluster sums of the
    efficient influence curve at the true $\bar Q$, $g$ and $\psi$, read on $t_{J-2}$; (ii) the
    package's SE against the oracle SE and the empirical SD; (iii) stacked against in-sample on
    the same draws; (iv) at 10 clusters only, the law with $V$ drawn per row (same marginal) in
    place of per cluster, which tells whether the shortfall needs a covariate constant within
    clusters (2, "What the label can key on"; with $V$ per row the joint law of
    $(W_1, W_2, V, u)$ for a row is unchanged, so its population truths are the cluster-level
    law's and PR 0 needs no extra truth); and, reported only, (v) the interval on
    $t_{J-2-p_c}$ with $p_c$ the cluster-level terms of the outcome and propensity models (1 for
    $V$), which shows how much of a shortfall the degrees of freedom $V$ spends account for.
  - *Defect*, declared now: a discrepancy against an independent recomputation, either the
    cluster sandwich recomputed from the stored influence curves differing from the package SE
    beyond `1e-8` relative, or a refit with the true nuisances failing to reproduce the oracle
    estimate and SE to `1e-8`. An SE shortfall without such a discrepancy is finite-sample: at
    $J = 10$ with about 100 rows the cluster sandwich built on estimated nuisances is expected to
    fall below the oracle SE, which is the property the floor labels. It goes to S-l1's transfer
    cells (5.4), not to a fix PR.
  - The law is never weakened to make a cell pass (`guide/studies.md`). A confirmed result goes
    to the coordinator at once with the diagnosis. The confirmation sets no floor: S-l1's
    registered transfer cells do (5.4). About 0.8 CPU-h (144,000 fits at 0.012 to 0.025 s) plus
    the diagnosis, **declared 2 CPU-h**, one process.
- **Fits per draw** (1.1), each configuration on each binary law: the plain fit with
  `estimands=("ey0", "ey1", "ate", "att", "atc", "rr", "or", "ey_obs", "par", "paf")` (ATT and
  ATC dropped for `DRTMLE`; `rr` and `or` for fold-evaluated); one fit per link with
  `msm=MSM(design=(1, a, W1, a·W1), design_kind="known", link=...)` (4 terms; the row covariate
  keeps the model from being saturated); a regime fit with `interventions=[Static(1), Static(0),
  Rule(1{W1 > 0.8416}), Rule(1{W1 > 0}), Rule(1{W1 > -0.8416}), Stochastic(q_{-1.45}),
  Stochastic(q_0), Stochastic(q_{1.45}), Rule(1{W1 < 0}), Rule(1{index < 0})]`, rules
  `rule_kind="known"`, stochastic regimes `density_kind="known"` with
  $q_b(1 \mid W) = \mathrm{expit}(b + 0.5 W_1)$, treated shares 0.20, 0.50 and 0.80 for both
  types, the two adverse rules of 1.2 item 2 at treated share 0.5 (index $0.3W_1 + 0.6W_2 + 0.8V$
  on the share laws and $0.3W_1 + 0.6W_2$ on the laws without $V$, so the rule reads only the
  fit's covariates; on the complete-randomization law both are neutral, follow share 0.5), and the
  reference `Static(1)` first, so every `ate_regime` has a static side (10 regimes); an IPSI fit
  `incremental=[Incremental(1.0), Incremental(2.0), Incremental(0.5)]` at
  `g_bounds="auto"` (the natural course first, so `ate_ipsi` is the effect of tilting); a tilt fit
  `policies=[RiskRatioTilt(1.0), RiskRatioTilt(2.0), RiskRatioTilt(0.5)]`; projection fits on the
  difference and ratio scales, `EffectModification(Linear(["W1"]), Modifiers(["W1"]), scale)`
  (2 terms). **On the six rule laws only** (below), the learned-rule fit,
  `LearnedRule(loss="plug_in")` beside `Static(1)` and `NaturalCourse()`, with the family's two
  configurations (known, estimated) and no five-covariate configuration: its learned-rule value
  and contrasts gated against the per-draw truth (3.2), its known-regime and natural-course
  values gated, its optimal-rule values reported (1.3). Its outcome learner is the study's
  declared arm, a logistic regression (`C=1e6`) on $(A, W_1, W_2, V)$ with the treatment
  interactions $A W_1$, $A W_2$, $A V$, so the plug-in rule $\arg\max_a \bar Q_v(a, w)$ can vary
  with the covariates; under the main-terms learner of the other fits the blip has the sign of the
  treatment coefficient at every $w$, so every fold's rule treats everyone or no one (review 3 E5),
  and the cells would measure arm means. The interacted arm is a study choice, as the pairwise
  products of the earlier learned-rule studies were (`_learned_rule_law.py:139-146`), not a key.
  The pilot witness of test 13 holds the cells to a varying rule. On the
  three-arm laws, the plain multi-arm fit (multinomial treatment learner; `DRTMLE` with the
  three-arm declared mechanism). On the dose laws, a fit with `policies=[Shift(0.0, cap=None),
  Shift(0.5, cap=None), Shift(-0.5, cap=None)]` on the classifier route (`ratio="classifier"`, GLM
  classifier, the route `ratio=None` resolves to for a continuous dose), estimated mechanism only.
  On the strata laws, two stratified fits with the plain fit's estimands: on `S_row` at $J$
  clusters and on `S_cluster` at $2J$ clusters, so that the package's count, the fewest clusters
  in one stratum, is $J$ for both. `DRTMLE` runs the plain, stratified and projection fits (it
  refuses the rest). The step-3 probe confirms each composition with clusters before the
  declaration; a refusal joins 1.1's refused list and its cells drop.
- **Configurations**: in-sample `TMLE` (known, estimated at `"auto"`), stacked `TMLE` (known,
  estimated at `"auto"`, and the five-covariate known and estimated configurations on the unequal
  binary laws, as part (k)), fold-evaluated `TMLE` (known, estimated; equal-size laws only, and ATT
  and ATC on `equal10_crd` only, the one law that admits them), declared-mechanism foldwise
  `DRTMLE` (`DRTMLE_G_BOUNDS`, 0.01 on every law). On the V laws a row's exact propensity falls
  outside [0.01, 0.99] on up to about 1% of draws at 39 clusters, which the package refuses for a
  known mechanism; such a draw is replaced for the `DRTMLE` fits only (a `positivity` sub-stream,
  each replacement recorded), so the `drtmle_known` cells on these laws read the law conditional
  on every propensity lying in the bounds. The truth shift is of the order of the excluded mass
  (under 1e-4 per row) and is ignored; the evidence page states the condition. Loosening the
  bound instead is not an option: it also sets a reduced regression's truncation and inflated the
  standard error by 1.2 to 1.7 times (re-review finding 1). Fits are `few_cluster_floor_tmle.point_result`'s, with the
  learned-rule fit's outcome learner overridden by its declared arm.
- **Transfer checks.** The ATE, `ey0` and `ey1` of every configuration are gated on every new
  binary law (`equal10_share`, `unequal_share`, `equal10_crd`), at every count of the family's
  ladder, as S-l2 does for the measured `LTMLE` design. Their keys are the family's ATE floor and
  its `arm_mean` entry, read by `transfer_floor` (5.4). Each kind's evidence table shows the ATE
  cell of the same law and count beside each kind cell, and a kind floor above its family's ATE
  floor on a law is narrated as the kind's only where the ATE cell at that law and count passes;
  otherwise the page attributes the shortfall to the family on that law.
- **Laws** (declared before the pilot). The ATE laws `equal10`, `unequal_informative`, the
  arm-mean laws `equal10_arms`, `unequal_arms` (part (k)), and:
  - `equal10_share` and `unequal_share`: the outcome logit of `informative_mean`
    (`clustered_unequal_laws.py:110-120`), $-0.4 + 0.8a + 0.5W_1 + 0.3W_2 + c\,u + m\,a\,u$ plus
    the size terms, with the latent coefficients of `equal10_arms` ($c = -4$, $m = 8$, so both arms
    and the contrast carry the cluster latent $u$) and the size terms of the base law, plus a
    cluster-level observed covariate $V_j \sim N(0, 1)$ entering the propensity logit
    $0.3W_1 + 0.6W_2$ with 0.8 and the outcome logit with $0.5 V + 0.8\,aV$. The fit reads
    $(W_1, W_2, V)$; the known configuration declares the propensity with $V$. $V$ makes the
    treated share vary across clusters and correlate with the cluster's outcome level, which is
    what separates the ATT's cluster sums from the ATE's; the $aV$ term makes ATT and ATC differ
    (test 10).
  - `equal10_rule` and `unequal_rule` (the learned-rule fit's laws, with the share law's latent
    $c = -4$, $m = 8$) and `equal10_ruleweak` and `unequal_ruleweak` (the ATE laws' latent,
    $c = 3$, $m = 0$, so the dependence is weak and the floor must hold there too): the share law
    with the outcome logit's treatment terms $4\,aW_1$ in place of $0.8a + 0.8aV$. The blip then
    changes sign with $W_1$, a row covariate, so the learned rule varies within every cluster and
    the law is non-exceptional (the blip vanishes on a null set). The rev 3 choice, the learned-rule
    fit on every binary law with the share law's terms, fails the witness of test 13 even with the
    interacted learner: on `equal10_share` and `unequal_share` at 10 clusters the in-sample rule is
    constant on 0.07 and 0.04 of the draws and inside $(0.05, 0.95)$ on 0.89 and 0.84, because the
    cluster latent moves the fitted treatment coefficient across zero; on the laws without a
    modifier the limit rule is "treat all". On the rule laws the interacted learner passes the
    witness in all 20 probed cells (6, 10 and 39 clusters, both configurations, both size types;
    constant rules on at most 0.02 of draws, an SE of 0 on at most 0.01), and the main-terms
    learner fails it in all 20 (`probe_learned_rule.txt`, 100 draws per cell). Population means
    (equal sizes, Monte Carlo): $E[Y^1]$ 0.474 and 0.472, $E[Y^0]$ 0.464 and 0.455, the value of
    $1\{W_1 > 0\}$ 0.577 and 0.585, inside $[0.2, 0.8]$; the design test checks every gated value.
  - `equal10_ruleanti` and `unequal_ruleanti` (review 4 M2): the strong rule laws with the
    treatment terms $-4\,aW_1$, so the blip falls as the propensity rises and the learned rule is
    about $1\{W_1 < 0\}$ (population follow share 0.451 against 0.549 on the aligned laws, and
    $E[1/g(d \mid W)]$ 3.13 against 2.32), the common case in which those who benefit are treated
    less. The laws are non-exceptional for the same reason. On them the interacted learner passes
    the witness of test 13 in all 12 probed cells (6, 10 and 39 clusters, both configurations,
    both size types; constant rules on at most 0.02 of draws) and the main-terms learner fails it
    in all 12 (`probe_learned_rule_rev5.txt`, 100 draws per cell, 50 at 39 clusters). The same
    probe on fresh draws of the aligned strong laws passes in all 12 cells, with constant rules on
    up to 0.04 of draws (unequal sizes, 6 clusters, in sample), close to the 0.05 criterion; a
    failed witness there puts the learned-rule kinds' floor of that family above 6 (test 13). Means
    (equal sizes): $E[Y^1]$ 0.471, the value of $1\{W_1 < 0\}$ 0.592 (`rule_laws_rev5.txt`). The
    six rule laws give learned rules whose follow shares span about 0.45 to 0.55.
  - *Clause 1 by kind on the rule laws* (review 4 m3). On the strong laws
    $\lvert c \rvert = \lvert c + m \rvert = 4$ with opposite signs, so a mixture of the arms that
    treats about half the rows cancels the latent. The SD over clusters of each estimand given $u$
    (`rule_laws_rev5.txt`, equal sizes; strong, weak, anti-aligned strong): `Static(1)` mean 0.256,
    0.210, 0.289; learned-rule mean 0.068, 0.285, 0.072; natural-course mean 0.076, 0.280, 0.067;
    learned rule against `Static(1)` 0.310, 0.085, 0.336; against the natural course 0.042, 0.034,
    0.082. So `known_regime_mean` (the static mean) is expected to license clause 1 on every rule
    law; `learned_rule_mean` and `natural_course_mean` on the two weak laws only, which carry the
    cluster effect through $c = 3$; `learned_rule_contrast_static` on the four strong laws only;
    and `learned_rule_contrast_natural` on none, so it is expected to end on the terminal rule of
    5.0 after the latent steps (which keep most of the cancellation, since they raise $\lvert c
    \rvert$ and $m$ together). Each kind except the last keeps a licensed law of each size type.
    `ate_learned_rule` against `Static(1)` and against `NaturalCourse()` are separate kinds for this
    reason: in one kind the natural-course contrast would leave the strong laws unlicensed for the
    static contrast too.
    *Pilot reading (design review m8):* `known_regime_mean` licenses less than expected. On
    `equal10_ruleweak` its paired ratio is 0.74 to 0.82 at every count and on the strong equal
    laws 0.71 to 0.74 at 6 and 7 clusters, so its equal size type is licensed only through step
    1 of `equal10_ruleanti` (5.0, clause-1 dispositions).

  - `equal10_crd`: `equal10_arms` with treatment assigned by complete randomization of 5 of the 10
    rows in each cluster, propensity 0.5 declared known. Every cluster holds 5 treated and 5
    control rows, so the fold-evaluated fit admits ATT and ATC (`probe_crd.txt`), and there
    ATT = ATE in truth.
  - `equal10_share3` and `unequal_share3`: the share law with a three-arm treatment, multinomial
    logits $(0, 0.3W_1 + 0.4V, 0.6W_2 + 0.8V)$, the outcome logit's treatment terms per arm
    ($0.5$, $0.8$) with the latent coefficients $m_a = (0, 4, 8)$, every arm share in
    $[0.2, 0.5]$ (design test).
  - `equal10_dose` and `unequal_dose`: the share law with a continuous treatment
    $A \mid W, V \sim N(0.3W_1 + 0.6W_2 + 0.8V, 1)$, of marginal mean 0 and SD
    $\sigma_A = \sqrt{2.09} = 1.446$. The outcome logit's treatment terms are $0.8A + 0.3AV$ in
    place of $0.8a + 0.8aV$, and the latent enters as $(c + m_d A/\sigma_A)\,u$ with $c = -4$ and
    $m_d = 4$, the law's constant $\sigma_A$ (not the sample's), so a shift $\delta$ moves the
    latent coefficient by $m_d\delta/\sigma_A$ (1.38 at $\delta = 0.5$) and the policy contrast
    carries the cluster latent. Shift contrasts $+0.026$ and $-0.027$, means 0.514 to 0.567
    (`range_rev3.txt`). Clause-1 licensing for `shift_*` is predicted from that coefficient: the
    binary pilot read paired ratios 0.42 to 0.60 at a contrast coefficient of 8 and 0.76 to 0.96
    at 0, so at 1.38 the dose laws are expected not to license clause 1; the latent step raises
    $|c|$ and $m_d$ by 2, twice at most, and then the terminal rule applies (5.0).
  - `equal10_strata` and `unequal_strata`: the share law with two strata columns assigned by
    design, so the package's count is fixed. `S_row`: in each cluster of $n_j$ rows,
    $\lfloor n_j/2 \rfloor$ rows chosen at random have $S_{row} = 1$, and $W_1 \mid S_{row} = s
    \sim N(\pm 0.8, 0.6^2)$ (marginal variance 1); every cluster has rows in both strata (sizes
    are at least 2), so the count is $J$. `S_cluster`: $\lfloor J/2 \rfloor$ clusters chosen at
    random have $S_{cluster} = 1$, and $V_j \mid S_{cluster} = s \sim N(\pm 0.8, 0.6^2)$, so the
    count is $\lfloor J/2 \rfloor$; the cluster-stratum fit runs at $2J$ clusters to put its
    count on the ladder count $J$. The strata carry different effects through $W_1$ and $V$
    (test 10).
  - Truths exact: each mean is a sum over $N$ with row weights of a logistic-normal integral over
    the outcome index given the propensity index (both linear in jointly normal variables), by
    1-D or 2-D Gauss-Hermite; regime, IPSI, tilt and shift means integrate the policy's
    treatment law the same way; MSM and projection coefficients solve the population normal
    equations on a Gauss-Hermite grid in $W_1$ (Newton steps for the log and logit links);
    stratum estimands restrict the same integrals to $S = s$, with $W_1$ or $V$ given $S$; the
    learned-rule value per draw integrates the true $\bar Q_0$ along each refit fold rule, or the
    one in-sample rule, by `rule_law_value` (3.2).

- **Why the share law, from the pilot** (`diag/l-pilot/`, 800 to 1,000 draws per cell, **on the
  share law without the $0.8\,aV$ term**; the step-3 pilot repeats on the declared law before the
  declaration). With the part (k) coefficients $c = 3$, $m = 0$ plus $V$, the contrasts' latent
  cancels: the ATT and ATC controls' paired ratios read 0.76 to 0.96 (stacked estimated 0.85 to
  0.96, upper ends to 1.03), so clause 1 could not be licensed. With $c = -4$, $m = 8$ they read
  0.42 to 0.60 (upper ends at most 0.65). Coverage on that law, in-sample known: ATT 0.862 (J6),
  0.905 (J10); ATC 0.881, 0.914; `rr` 0.945, 0.968; `or` 0.935, 0.971. Stacked estimated: ATT
  0.905, 0.928; ATC 0.895, 0.932; `rr` 0.971, 0.978; `or` 0.962, 0.979. Review 1 read the in-sample
  known ATE at 0.909 and the ATT at 0.895 on the same 1,000 draws at 10 clusters (stacked
  estimated: 0.935 and 0.922), and at 15 clusters 0.930 and 0.935: the in-sample shortfall is the
  family's on this law, which is why the transfer checks and the confirmation exist. None of these
  readings is narrated before the confirmation's 3,000 draws. Stacked ATC at 6 clusters reads SE
  ratio 1.121 [1.006, 1.249]; `control_pass_probability` with the pilot SDs rescaled to 6,000
  draws gives 0.978 for both clauses (review 1 C9), so no red is predicted there; the design test
  computes every predicted red. Latent steps for 5.0's licensing rule: $|c|$ and $m$ up by 1,
  twice at most.
- **Ladders**: in-sample and stacked 6 to 10, 15, 20, 30, 39 (both contrast floors are 6); fold-
  evaluated and `DRTMLE` 8 to 10, 15, 20, 30, 39. The cluster-stratum fits run at twice each count.
  If a transfer key raises a family floor, the counts below the new floor stay in the study as
  below-floor readings.
- **Floors**: `kind_floor` per (family, kind), over every configuration and law of that family
  that computes the kind (the learned-rule, known-regime and natural-course kinds over the six
  rule laws); `transfer_floor` for the ATE and `arm_mean` keys. Configurations within
  a family share the floor, as for the contrast.
- **Primary**: the first of stacked estimated ATT on `unequal_share` at 10, 20 and 39 clusters
  whose pilot predictive G1 pass probability at 3,000 reaches 0.90 (the earlier pilot's 0.928 at 10
  gives 0.998; the declared-law pilot decides).
- **Budget** (`sizing_rev5.py`): CPU s per fit by count from the committed `pilot-timing.csv`
  (in-sample about 0.011, stacked 0.024, fold-evaluated 0.023 to 0.029, `DRTMLE` 0.87 at 8 to
  0.68 at 39 clusters), and per option from review 2 D6, the larger of the in-sample known and
  stacked estimated ratios to the plain fit, scaled to the declared option sizes: regime fit (10
  regimes, at 1.03 per four regimes) 3.58, IPSI (3) 1.47, tilt (3) 1.5, the learned-rule fit with
  the interacted learner
  2.20 with its truth refits (`time_learned_rule.txt`: 1.58 plus 0.62 for stacked at 10 clusters,
  the largest of in-sample and stacked at 10 and 39; the main-terms learner it replaces cost
  1.36 there) on the six rule laws with two configurations, plus the truth's exact value integral
  at 0.46 ms per rule and size (3.2), each
  projection 1.02, each MSM link 1.0, three-arm 1.5, dose (3 shifts, density ratio) 6.0, each
  stratified fit 1.0 (the cluster-stratum fit at twice the count, priced linearly in rows above
  39). That is 261 CPU s per replicate over the ladders (`sizing_rev5.txt`; of which 10 for
  the two adverse regimes, the two anti-aligned laws and the value integral): 581 CPU-h at
  R = 8,000; pilot at every count
  29; confirmation 2; primary 3. **Declared 640 CPU-h**; the smoke and pilot re-project it, and a
  projection above 800 (1.25 times) returns to the row thread.
  - *Rev 6 re-declaration.* The implemented module's steady-state rate, single-threaded with the
    truths cached, is about 18 CPU s per replicate at 6 and 7 clusters and 47 to 52 s at 8 to 39,
    about 380 s per replicate over the ladders (261 planned): `DRTMLE` takes about 30 of the 50 s
    (1.5 s per fit against 0.87 planned; its difference projection alone about 12 s per replicate)
    and the learned-rule fits about 9 s with their harness refits. That is about 845 CPU-h at
    R = 8,000, above the 800 line. The row thread keeps every cell (cutting the `DRTMLE`
    projection or options would drop measured kinds for cost, which the project rules do not
    allow: "pick the option that is best on theoretical and statistical merits, never a cheaper
    one") and **re-declares 900 CPU-h** for the property run, plus pilot 42, primary 3 and
    confirmation 2 (done): 945 CPU-h in all, including each of about 170 shard processes'
    one-time truth integrals (about 45 CPU s each, 2 CPU-h). The in-shard summary (bootstraps of
    about 130,000 arm cells and 22,555 controls) adds about 35 CPU-h (re-review m2), so the
    property run is **935 CPU-h and the total 980 CPU-h**; the smoke re-projection includes the
    summary and the peak memory per process (n3). Decided by the row thread under
    the plan's own 800 line and the project rule above (2026-12-02; the card put to Eric was
    closed on that basis, and he can still overrule it). A smoke
    re-projection above 1,125 (1.25 times) returns to the row thread.
    **Pilot projection** (12-03, `pilot-sizing.csv`, after the `DRTMLE` rerun): 898 CPU-h of fits
    at R = 8,000, the 43 joining step keys (5.0) at their all-configuration step-pilot timing (an
    upper bound); with the summary (about 35) about 933 against the declared 935. Peak memory of
    the largest key (114 cells) 5.2 GB at 8,000 draws.

### 5.2 S-l2: `few-cluster-longitudinal-designs`

- **Law** (`clustered_panel_laws`, declared before the pilot). Baseline $W_1, W_2 \sim N(0,1)$.
  At node $k = 1, \dots, K$: a binary covariate $L_k \sim \mathrm{Bern}\{\mathrm{expit}(-0.3 +
  0.5W_1 + 0.6\,a_{k-1}/(\ell-1))\}$ for $k \ge 2$, and $L_1 \equiv 0$; the treatment $A_k$
  on $\{0, \dots, \ell-1\}$ with known probabilities $\propto \exp\{(j - (\ell-1)/2)(0.4W_2 +
  0.5L_k)\}$ for level $j$; on the continuous designs $A_k \sim N(0.4W_2 + 0.5L_k, 1)$, and
  $a_k/(\ell-1)$ below reads $a_k$; under censoring, $C_k \sim
  \mathrm{Bern}\{\mathrm{expit}(-2.5 + 0.3W_1 + 0.3L_k)\}$ after $A_k$, monotone (about 8% per
  node, so every censored design's draw realizes an event at every count). End-of-study
  outcome: $p = \mathrm{expit}(-0.4 + 0.4W_1 + 0.3W_2 + \sum_k 0.5\,a_k/(\ell-1) + 0.4L_K)$,
  redrawn as $p + \delta u \min(p, 1-p)$ with $\delta = 0.95$ and $u$ the cluster's latent for the
  row's $A_1$ level (one independent latent per level per cluster; on the continuous designs, per
  sign of $A_1$; the scaled latent of `clustered_longitudinal_laws`, $u = sv$, $s$ Rademacher,
  $v \sim U[0.5, 1]$). Survival: a hazard $h_k = \mathrm{expit}(b_k + 0.4W_1 + 0.3W_2 -
  0.4\,a_k/(\ell-1) + 0.3L_k)$ with $b_1 = 0.2$ and $b_k = -1.5$ for $k \ge 2$, each perturbed by
  its own independent latent per node and $A_1$ level. Competing: the same all-cause hazard and a
  cause share $\pi_k = \mathrm{expit}(0.15 + 0.3W_1 - 0.3\,a_k/(\ell-1))$ perturbed by a further
  independent latent. Computed on every declared regimen (`range_rev3.txt`, $2 \times 10^6$
  draws, the stochastic regimen at its declared $\mathrm{expit}(0.4 + 0.8L_k)$): every risk and
  cause incidence of every regimen and horizon lies in $[0.217, 0.703]$, every categorical
  end-of-study mean in $[0.407, 0.776]$, and the continuous designs' means under the three shifts
  in $[0.361, 0.582]$. Sizes `equal40` and `unequal40` (10 to 70, independent of the rows), as S-b
  and S-k2.
- **Exact truths.** $E[u] = 0$ and the latents are independent of each other and of every
  variable before the node they perturb, so each regimen's risk, being a sum of products of one
  perturbed factor per node, has expectation equal to the unperturbed value (the argument of
  `clustered_longitudinal_laws` lines 30-38, extended to one latent per node: a node-1 latent
  selects the node-2 risk set, but no later variable reads it, so the products factor). Truths by
  enumeration over $(L_2, \dots, L_K)$ and two-dimensional Gauss-Hermite in $(W_1, W_2)$, with a
  Gauss-Hermite node per continuous treatment; the one-node rule $1\{W_1 > 0\}$ by half-line
  quadrature. Test 10 pins them against Monte Carlo, with the shared-latent mutation as the witness
  that the independence matters.
- **Mechanisms.** Two configurations, gated together as the point families' are (a count passes
  only when both do, `_support.py:1150-1152`): the known mechanism
  (`clustered_panel_laws.PanelKnownMechanism`, declared parametric as S-b's) and the estimated one
  (the package `GLM`, binomial or multinomial by node, for treatment and censoring; on the
  continuous designs the classifier ratio route of 5.1). An estimated fit costs 1.0 to 1.2 times
  a known one (`time_rev2_one_thread.txt`, `time_rev2_threads.txt`); 1.15 is used below.
- **Regimens** per design: static plans `never` (level 0 at every node), `always` (the top level
  at every node), for binary designs with $K \ge 2$ `first` (top level at node 1, then 0), for
  three-level designs the middle constant level; the known rule (top level at node 1, then the top
  level at node $k$ if $L_k = 1$ and 0 otherwise; $1\{W_1 > 0\}$ at one node); the known adverse
  rule of 1.2 item 3 (the top level at node 1 when $W_2 < 0$ and at node $k \ge 2$ when $L_k = 0$,
  level 0 otherwise; at one node $1\{W_2 < 0\}$); the known
  stochastic regimen with $q_k(\text{top} \mid H_k) = \mathrm{expit}(0.4 + 0.8L_k)$ and level 0
  otherwise. On the continuous designs, where a static dose is refused (`regimen.py:1973-1980`):
  the natural course `Shift(0.0, cap=None)`, `Shift(0.5, cap=None)` and `Shift(-0.5, cap=None)` at
  every node (0.452 and 0.464 of the per-node dose SDs 1.105 and 1.077), with
  `reference="natural course"`. **One fit per draw**, `reference="never"` on the categorical
  designs (the level fits do not read `reference=`; review 1 C11 found the second fit's common
  rows equal to 0.0 in estimate and SE). The contrasts against `always` are composed from that
  fit's levels as `_estimates` composes them, and test 14 checks the composition against the
  package's `reference="always"` rows.
- **Kinds read**: every kind of 1.2 item 3 except the MSM ones, on every design. On each family's
  already measured design, (1, 2, none, end) for in-sample and (2, 2, censored, end) for
  cross-fitted, the `contrast_always_never` and `arm_mean_always_never` cells are **transfer
  checks** on a new law, in both mechanism configurations: gated, a red at or above the shipped
  entry is diagnosed, and with no defect found the entry becomes $\max(\text{shipped}, F)$ (5.4).
  In-sample `LTMLE` on the one-node design reads the panel law with $K = 1$.
- **Fits**: in-sample `LTMLE` (`n_folds=1`) and cross-fitted `LTMLE` ($V = \min(5, J)$
  whole-cluster folds), the study quasibinomial GLM with `numerical_separation=True`, as S-b
  (`few_cluster_floor_ltmle.subject`).
- **Ladders**: in-sample 6 to 20, 30, 39; cross-fitted 4 to 20, 30, 39 (every integer below the
  anchor, as S-k and S-k2).
- **Clause 1 licensing**: 5.0's rule; the one latent step is $v \sim U[0.75, 1]$, then the
  terminal rule. S-k2's probe read regimen-mean ratios 0.64 to 0.81 on the scaled latent, and
  per-node latents dilute the cluster effect on curves, so some curve kinds may end on the
  terminal rule; the pilot says which, and the design test records it.
- **Floors**: `kind_floor` per (family, design, kind) over both size laws and both mechanisms;
  `transfer_floor` on the measured designs. The rule and stochastic entries are measured, not
  bounded by the static entries (1.2 item 3), and cover regimens down to their declared
  follow-share bound $f_{min}$, which the pilot sets from the realized follow shares of the
  measured rules (favourable and adverse) and the stochastic regimen per design and count before
  the declaration (on (3, 3), for example, the population follow share of `always` is about
  $(0.36)^3 \approx 0.05$, the figure below). Rev 5 adopts review 3 M2's option (b) inside
  option (a): one adverse rule per categorical design, so that the rule keys' bound lies below the
  regimens users declare (review 4 M1; 1.2 item 3 gives the bounds and their noise). It costs 64
  node-regimen units, 224 CPU-h: 18.6% of S-l2 and 4.9% of S-l2 and S-l3 together, since S-l3's
  working model keeps the other regimens (5.3). The stochastic kinds keep one favourable regimen
  and the narrow claim of 1.2 item 3.

- **What the pilot must show**: three-level, three-node designs follow `always` with probability
  about $(0.36)^3 \approx 0.05$, about 2 rows of 40 per cluster, so fits at few clusters may fail
  and withhold. The pilot measures the lost and withheld (`constant_node_plugin`, and
  `truncated_cumulative_plugin` in the estimated configuration, 5.9) shares per design,
  kind and count, and a design whose cells cannot be read at 39 clusters takes 40 (labelled below
  40), which the docs state. That is a measurement, not a reason to drop the design. The adverse
  rule follows still less often on the deep end-of-study designs (population 0.014 to 0.018 on
  (3, 3, ·, end), under one row per cluster of 40; `follow_share_rev5.txt`), so its cells may be
  unreadable where the favourable rule's are not. Declared now: on a design where the adverse
  rule's pilot cells lose or withhold more than the failure bound at 39 clusters, the adverse
  rule leaves that design's rule kinds before the declaration, the design's rule bound is set from
  the favourable rule alone, and the docs state the narrow claim for that design ("rules
  at least as often followed as the measured favourable rule"). The design test lists such
  designs. Otherwise a single unreadable regimen would put the whole rule kind of the design at 40.
- **Primary**: the first of cross-fitted rule against never on (2, 2, censored, end), `equal40`,
  known mechanism, at 10, 20 and 39 clusters whose pilot predictive G1 pass probability at 8,000
  reaches 0.95 (rev 7.6).
- **Replications**: the sequential looks of 5.8, capped at 5.0's R = 8,000.
- **Budget** (`sizing_rev5.py`): CPU s per node-regimen unit at 10 clusters of 40 rows with one
  BLAS thread, 0.012 cross-fitted and 0.0063 in sample (`time_l.py`, `time_rev2_one_thread.txt`),
  scaled by count with the one-thread rates of review 2 D5 (cross-fitted 0.064, 0.060, 0.069 and
  0.086 s per fit at 4, 10, 20 and 39 clusters; in sample 0.042, 0.037, 0.043, 0.048). The 30
  designs hold 409 units (382 categorical, with the stochastic regimen and the adverse rule; the
  continuous designs' three shifts over 1 + 2 nodes at three times the rate), both mechanisms
  (1 + 1.15) and 2 size laws: 645 CPU s per replicate over both ladders, 1,434 CPU-h at R = 8,000
  (in-sample 456, cross-fitted 977; without the adverse rule 1,209). The test-1 witnesses add no
  regimen. Those rates under-price a runner: S-l1's runners recorded 901 CPU-h against 581
  planned from rates of the same kind (1.55), and on one machine the subject fits 1.29 to 1.79
  times slower at `fbfcb1369` than at `69f2ff1e7` (plan review 7, B1). cleverly-tmle #1236
  (stored support classifications, result-neutral) takes a median 0 to 20% off a fit at
  `fbfcb1369` (`diag/l-seq/time_fits_cache.txt`; this machine's timings are noisy, three
  alternating runs; plan review 7b m-a), and step 6 builds on it. Factor 1.45 on the planning
  rates (1.55 x 0.93; S-l1 ran at `9029c60e`, which fits this subject no faster than
  `fbfcb1369`), until the smoke measures the runner rate at the run commit. With the
  sequential looks of 5.8 at 0.80 of the fixed-R cost for S-l2 (about 36 gated cells per fit
  configuration; the S-l1 replay at 30.8 cells per configuration reads 0.798 at interim z 3.89,
  plan review 7, M2): property 1,434 x 1.45 x 0.80 = 1,663 CPU-h (fixed R at the same rate:
  2,079). Pilot at every count 105, primary 3. **Declared 1,770 CPU-h**, re-projected from the
  smoke and pilot, returning above 2,210.
- **Pilot reading** (rev 7.7, `diag/l23-read/`; 1,140 keys, 400 draws).
  - *Error.* Primary at 10 clusters, pass probability 0.980; property keys add 0.0002; chance of
    any false red 0.020 against the 0.10 allowed. 8,000 replications stand.
  - *Predicted floors.* 5 to 13 for most cross-fitted keys and 6 to 18 for most in-sample ones. On
    the three-level, three-node designs most keys read 30 to 40, the sparse support this section
    expected; the adverse rule leaves all six of those designs in both families.
  - *Cost.* The pilot's measured rate gives 3,513 CPU-h at the cap, against 2,079 planned: the
    factor 1.45 was too low on the runners. The expected cost is 3,271 CPU-h, above the 2,210
    return line, so the study returned to review; the deferral of 5.8 brings it to 2,195. The
    budget is declared again after the step pilot.
  - *Licensing.* 192 of 896 (family, design, kind, size law) combinations, on 100 of 448 keys,
    license clause 1 on no estimate. All are end-of-study designs, and the paired ratio rises with
    the count (median 0.70 at 4 clusters, 0.80 at 39). So the declared step pilot runs, on the 20
    affected (design, size law) pairs at every count: 380 keys, about 28 CPU-h
    (`pilot-l2-step-brief.md`). A 200-draw probe at 20 clusters on four of the designs lowered the
    median ratio by 0.04 to 0.12.
- **Step cells in the property run** (rev 7.8, design review 4 M4).
  - A step reading licenses only a (family, design, kind, size law) that the scaled pilot left with
    no licensed estimate. Other step readings are ignored. The rule is 5.0's, unchanged: the largest
    ratio over the family's counts and both mechanisms at most 0.70.
  - The licensed estimates of such a combination join the run under both mechanisms at **every**
    ladder count of the family. They gate G1, G2 and both clauses, and count in the key's floor. For
    a transfer key that means the shipped entry.
  - They are separate draw keys, with size-law names `equal40_step` and `unequal40_step`, on their
    own stream `property-step`. The `step` stream belongs to the step pilot, whose draws chose them.
  - Only the licensed estimates gate there; the others of the same fit are not read. Every regimen
    stays in the fit unless its adverse rule left the design (5.9).
  - Their heavy-tail flags, predicted floors and clear reds come from the step pilot. Deferral pools
    both latents. A key whose scaled pilot has a clear red at 39 clusters takes no step (rev 7.10):
    its floor reads 40, so a licence there decides nothing, and its missing size laws go to the
    terminal rule. The page names these keys as skipped, not as refused by the
    step.
  - The sizing table is made again with these cells and checked against the 0.10 study error.
    Combinations the step does not license take the terminal rule of 5.0 and are listed on the page.
- **Step reading** (rev 7.9; 380 keys, 29 CPU-h; `diag/l23-read/s-l2/`).
  - The step licenses 31 of the 192 missing combinations. The other 161, on 84 keys, take the
    terminal rule: clause 1 is reported only, and the docs name the keys
    (`terminal_size_types` in `pilot-sizing.csv`).
  - 1,402 step cells on 239 draw keys join the run, 161 of them deferred. Three in-sample keys'
    predicted floors rise: `k2_l3_censored_end` `arm_mean_static` 7 to 8, and `k3_l2_none_end`
    `arm_mean_always_never` 7 to 15 and `arm_mean_static` 6 to 11.
  - The primary stays at 10 clusters (0.980), and the chance of any false red at 0.020.
  - Expected cost 2,310 CPU-h (3,714 at the cap). **S-l2 is declared again at 2,500 CPU-h**, which
    covers the primary, the resolution run and reruns, returning above 3,100.

### 5.3 S-l3: `few-cluster-longitudinal-msm`

- **Law, mechanisms, fits and ladders**: S-l2's, on its own seed streams, on the 28 categorical
  designs (and the two continuous ones if the step-3 probe finds `msm=` composes with a node
  policy).
- **Working model**: over the regimens of S-l2's fit other than the adverse rule (the MSM kinds
  key on the link and term count, not on a follow share, so the adverse rule would add cost and a
  second rule indicator without changing what the kinds cover), known
  design $(1, s, r, q, W_1 s)$, $s$ the
  mean level of a static plan divided by $\ell - 1$ (so `middle` reads 0.5 and `never` 0; 0 for
  the rule and the stochastic regimen), $r$ the rule indicator, $q$ the stochastic-regimen
  indicator; curve designs add the horizon $t$ (5 terms at the end of study, 6 on curves, the
  counts 1.2 item 3 keys on). One fit per link (identity, log, logit), each without `reference=`
  (`estimator.py:5972`): each link's targeting solves its own score, so the links cannot share a
  fit. Truths: the population normal equations with $E[Y^d \mid W_1]$ from S-l2's truth
  machinery, Newton steps for the log and logit links.
- **Kinds**: `msm_identity`, `msm_log`, `msm_logit`, one floor per (family, design, link) over
  every coefficient.
- **Primary**: the first of cross-fitted `msm_identity` coefficient on $s$ on (2, 2, censored,
  end), `equal40`, known mechanism, at 10, 20 and 39 clusters, by 5.0's rule.
- **Size.** The full cross of three links by 28 designs by two families by two mechanisms
  (decided, review 1 open question 1): each link is its own fit, each design its own claim, and the
  roadmap's acceptance needs every count from the contrast floor; no design of equal merit with
  fewer cells was found, and the equal-merit saving is S-l2's single reference fit.
- **Budget** (`sizing_rev5.py`): an MSM fit measured at the plain fit's cost with one BLAS thread
  (cross-fitted 0.059 s against 0.077 for the plain fit over the same three regimens, in-sample
  0.038 against 0.038, `time_rev2_one_thread.txt`), so S-l3 is priced at S-l2's rates per count:
  three links over the 318 categorical units, both mechanisms, 2 size laws, 1,505 CPU s per
  replicate over both ladders, 3,344 CPU-h at R = 8,000 (in-sample 1,065, cross-fitted 2,280).
  At S-l2's factor 1.45 and the sequential fraction 0.61 (5.6 gated cells per configuration, as
  S-l1's 6.8, whose replay reads 0.587 at interim z 3.89): property 3,344 x 1.45 x 0.61 = 2,958
  CPU-h (fixed R at the same rate: 4,849). Pilot at every count 242. **Declared 3,200 CPU-h**,
  re-projected from the smoke and pilot, returning above 4,000.
- **Pilot reading** (rev 7.10, `diag/l23-read/s-l3/`; 1,140 keys, 400 draws, 304 CPU-h).
  - *Error.* Primary at 10 clusters, pass probability 0.953; property keys add 0.0001; chance of any
    false red 0.047 against the 0.10 allowed. 8,000 replications stand.
  - *Predicted floors.* 5 to 18 on the end-of-study designs except the three-level, three-node ones.
    12 to 30 on six survival designs and the two smallest competing-risk ones. 40 on the other ten
    designs (60 of 180 keys): eight because `msm=` refuses the fit when every follower of a regimen
    holds one outcome value, as 5.9 expected, and `k3_l3_*_end` on coverage (0.77 to 0.94 at 39).
  - *Cost.* 6,072 CPU-h at the cap and 1,116 expected: deferral removes most of the low counts. Under
    the 3,200 declared; declared again after the step reading.
  - *Licensing.* 91 of 360 combinations, on 49 of 180 keys, license no estimate. Eleven (design, size
    law) pairs belong to a key that is not clearly red at 39, so the step pilot runs on those: 209
    keys, about 39 CPU-h (`pilot-l3-step-brief.md`).
- **Step reading** (rev 7.12; 209 keys, 30 CPU-h).
  - The step licenses 12 of the 91 missing combinations. The other 79, on 45 keys, take the terminal
    rule: clause 1 is reported only, and the page names the keys.
  - 930 step cells on 91 draw keys join the run, 204 of them deferred. The three cross-fitted keys of
    `k2_l2_censored_end` move their predicted floor from 5 to 6.
  - The primary stays at 10 clusters (0.953), and the chance of any false red at 0.047.
  - Expected cost 1,171 CPU-h (6,178 at the cap). **S-l3 is declared again at 1,400 CPU-h**, which
    covers the primary, the resolution run and reruns, returning above 1,750. It runs in 14
    assignments (`property-l3-brief.md`).
- **Replications**: the sequential looks of 5.8, capped at R = 8,000; the stopping unit is one
  link's fit configuration.

### 5.7 Storage: verdicts computed in shards, cell moments as the committed record (rev 6.1)

**Why.** S-l1's `grid()` has 3,217 (configuration, option, law, count) combinations, about 28,000
estimate cells and about 130,000 arm cells (one replicate of shard 0 of 40, 17 draws, wrote 3,262
arm rows). At R = 8,000 the per-draw arm rows the part (k) studies commit would be about 1.04
billion, about 23 GB at part (k)'s density (`few_cluster_floor_tmle`: 139 MB for 6.3 million
rows), against a 2.4 GB repository whose largest study is 577 MB. The pilot alone (400 draws)
would be 52 million rows, about 1 GB. S-l2 and S-l3 are larger. Per-draw rows cannot be the
committed record of these studies.

**Rev 6 replaced the rules' bootstrap by moments; review 6 showed that this re-implements the
whole shared summary** (the failure accounting's worst-case fills, B1; a dozen published columns,
m1; the bias set, m2) and that the delta method and the registered percentile bootstrap part by
up to 0.11 in cells with heavy-tailed standard errors (M1). Rev 6.1 keeps the registered rules
and code unchanged and moves where they run:

- **Shards by draw key, not by draw index.** A draw key is a (law, option, count); every
  configuration fits every draw of it, so a key holds every draw of each of its cells. A shard
  takes whole keys (all R replicates), packed by the pilot's measured per-key CPU (greedy,
  largest first, target 5.6 CPU-h). A key whose projected cost exceeds 8 CPU-h splits into
  $\lceil$cost / 5.6$\rceil$ replicate parts, all assigned to one runner's shards, whose per-draw
  rows stay on that runner's scratch disk until its summarize step reads the whole key (re-review
  m1). Before summarizing, a shard sorts its rows by (property, cell, replicate), so a key run
  whole and in parts gives the same summary (m3; tested).
- **The registered summary runs inside the shard**, on the shard's complete per-draw rows of its
  cells: `summarize_cells`, the failure accounting of `few_cluster_rule(shown_only=True)` and
  `few_cluster_reference_verdicts`, with the study's `StudyRecord` margins. Every bootstrap draws
  from `stream_seed(record, family, cell)`, a function of the cell alone, so a cell's summary is
  the same whichever shard computes it. Each shard writes its cells' rows of `properties.csv`,
  `property-failure-accounting.csv` and `property-failures.csv`; the record is their
  concatenation (cells are disjoint across shards; a test checks that every declared cell appears
  exactly once). Floors, routes and every key-level reading read the concatenated summary, as for
  part (k).
- **The shards also write the cell moments** (`property-moments.parquet`, by block) and the
  **audit block** (`property-audit-rows.parquet`: the arm rows of replicates 0 to 99 of every
  estimate cell, one row per estimate and draw: $\hat\psi$, $\psi$, each arm's SE, degrees of
  freedom and trigger, `kind`, `package_kind`, `follow_share`, `fallbacks`; about 2.3 million rows,
  about 60 to 80 MB; the arm rows are rebuilt from them by the module's `arm_row` (re-review m6).
  S-l2's and S-l3's sizes are stated in their briefs from their smokes). The full per-draw rows are
  scratch, written outside `--output` (a stated deviation from `guide/studies.md`'s "commit every
  file a declared run writes"), and deleted after the shard's outputs are pushed; a regeneration
  reproduces them from the declared seeds. A runner restart loses at most the unfinished key's
  rows since its last local 1,000-replicate checkpoint (m5). **Combine step**: after every
  shard's outputs are on the brief's branch, the row thread runs `--combine`, which concatenates
  the shard summaries, checks each declared cell appears once, runs the floors and key readings,
  and writes the manifest (m5). The at-cap pooled reading of 5.0 reads the two runs' moments and
  summaries, never deleted rows (n2).

**The moments** are checks, not verdicts. Per estimate cell and block, additive sums and extrema
over the kept rows of the positive arm (`t_reference`, $s_c$) and the control arm
(`iid_t_control`, $s_i$), with $e = \hat\psi - \psi$ against the draw's truth: the requested,
kept, lost and non-finite-estimate counts; per arm the `withheld == 0` count, the shown count,
the covered and rejected counts and the shown half-width sum (every arm the fit writes, five for
in-sample and stacked fits with `wang_inflated`, five for fold-evaluated fits with
`t_j_minus_2_reference`); $\sum e$, $\sum e^2$, $\min e$, $\max e$, $\sum\hat\psi$, $\sum\psi$ over
kept rows; on the positive shown set $n$, $\sum e^k$ ($k \le 4$), $\sum s_c^k$ ($k \le 4$, after
subtracting a declared per-cell reference, the block-0 mean of $s_c$), $\sum s_c e$,
$\sum s_c e^2$, $\min s_c$, $\max s_c$; on the paired set $n$, $\sum s_i^k$, $\sum s_c^k$ ($k \le 4$,
shifted likewise), $\sum s_i s_c$; and a replicate checksum ($\sum$ id and $\sum$ id² as
integers). Sums accumulate exactly (each float added as an integer mantissa at a fixed exponent
into a Python integer, review 6 m4), so totals are order- and shard-independent and compare
exactly; derived quantities compare at `rtol=1e-10` with `atol = 1e-12 ×` the cell's empirical SE.

**Fast-suite checks** (test 17, artifact tier, declared now):

1. *G1 and G2 from moments.* Every cell's coverage, its exact interval, the all-draw and shown
   coverage, the rejection rate, the bias, its Student interval, the margin, the standardized bias
   and `bias_equivalent` recomputed from `property-moments.parquet` equal the committed
   `properties.csv` at the tolerance above; a cell with a non-finite estimate fails G2 as now.
2. *Ratio ends against the delta method* (at R = 8,000 only; at the pilot's 400 draws the gap
   reaches 0.010, m4). In every cell whose SE sample kurtosis (either arm) is
   at most 20, the committed bootstrap upper ends of the positive SE ratio and the control's paired
   ratio lie within 0.005 of the log-scale delta-method ends computed from the moments (review 6
   measured at most 0.002 on part (k)'s 155 such cells). This catches a summary that does not
   belong to its moments. Cells above the flag are listed with their count and compared on verdict
   only where their committed end lies farther from its threshold than 0.15.
3. *Audit block.* The block-0 moments recomputed from `property-audit-rows.parquet` equal the
   committed block-0 moments exactly; the checksums equal those of $\{0,\dots,R-1\}$ minus the
   listed lost ids; every declared cell appears once in the summary.
4. *Lost fits.* A lost fit is written per fit; the module declares the estimand list of each
   (configuration, option, law), pinned against the step-3 probe, and the lost draw is added as
   lost to every one of its cells; the accounting's lost counts equal the moments'.
5. *Mutation witnesses.* Replacing $s_i$ by $s_c$ in a constructed cell's moments makes check 2
   fail on the control; multiplying every $s_c$ by $a$ multiplies the delta end of the SE ratio by
   $a$ and divides the paired end by $a$ to `1e-12`; for each learned-rule kind, replacing the
   per-draw truth by its cell mean in the audit rows changes $\sum e^2$ by more than `1e-6`
   relative (and the audit rows show $\mathrm{Var}(\psi_n) > 0$).

**Heavy-tailed SEs** (review 6 M1). In cells with SE kurtosis above 20 (near-singular fits giving
rare SEs hundreds of times the mean, seen at 6 to 10 clusters in part (k)), neither the registered
bootstrap nor the delta method holds the ratios' level (plasmode one-sided misses 0.13 to 0.28 at
8,000 draws). The rule is unchanged; the evidence page and the red reading mark such cells
"control clause readings unreliable (heavy-tailed SE)", and the moments publish each arm's SE
kurtosis and $\max s/\bar s$. A change of the rule for those cells is not part of this row.

**Spread of errors.** For the learned-rule kinds (per-draw truth) the SE ratio's spread is of
errors, as `summarize_cells` reads with `truth_varies_by_replicate`; S-l1 passes
`truth_varies=True` to `few_cluster_reference_verdicts`, `few_cluster_rule`, `paired_positive_se_clause` and
`_family_readings`' `shown_se_ratio` through one new keyword (default unchanged, so part (k)'s
records do not move). At a fixed truth the two readings are equal.

**Pilot.** The pilot shards the same way and writes, into `diag/l-pilot2/`, the same summary
files and moments, plus a compact per-draw file for the regime, stochastic and learned-rule cells
only (cell code, replicate, follow share, treated share, constant-rule flag, trigger, SE-zero flag;
about 4 million rows, about 30 MB), which test 13's percentiles, medians and witness read
(review 6 M3 (b)). Test 13 reads every other pilot figure from the pilot summary.

**Shared machinery** (review 6 M4). These studies commit no `property-replicates.parquet`. The
regeneration path is the module's own `main` (declared run, `--output`, `--jobs`, `--fresh`
only), which writes and the manifest hashes `properties.csv`, the accounting files,
`property-moments.parquet` and the audit parts. `StudyRecord` gains `record_kind="moments"`; every
shared entry point that reads `property-replicates.parquet` (the fast-suite property recompute,
`verification.py` subsets, `interval_audit.screen_row`, `red_cells`, the band and asymmetric
tools) branches on it to test 17 or refuses it with a message naming the moment record; none
falls back to reading the audit block as the cell. The interval-audit disposition of S-l1 to S-l3:
screened on the audit block, with the reason recorded.

**Checkpoints.** A shard writes its finished keys' outputs (summary rows, moments, audit rows) as
it goes, atomically, and resumes after the last finished key; within a key it checkpoints its
per-draw rows every 1,000 replicates to local disk. Runners push finished keys' outputs to the
brief's branch at least hourly.

**Not changed.** Laws, cells, seeds, R, thresholds, sizing, keys, floors and every rule. The
S-l2 and S-l3 modules use the same layout, with two declared changes (5.8): they run the cell
rule look by look, and their clauses 1 and 2 read the delta-method SE from the moments
(`few_cluster_moments.se_ratio`, `paired_ratio`) in place of the percentile bootstrap, under a
clause form of their own registered in `PROPERTY_RULES`. Their record tests recompute those
clauses exactly from the per-look moment blocks, in place of test 17 check 2's bootstrap
comparison; 5.7's heavy-tailed-SE mark ("control clause readings unreliable") stays on such
cells.

### 5.8 Sequential looks for S-l2 and S-l3 (rev 7.2)

Eric (2026-12-05) asked for S-l2 and S-l3 to take less time without weakening them. Rev 7.2 keeps
every law, design, mechanism, family, link, count and gate of 5.2 and 5.3, and every error level
of 5.0, and stops a fit configuration once its cells are decided. The boundaries are chosen so
that every cell's chance of passing stays close to the fixed-R study's (table below; the loss is at
most 1.49 points, at a true coverage of 0.9085, and not the 0.2 points of rev 7.2, which came from a
normal approximation: the last look allows 730 misses where the fixed run allows 731); the cheaper boundary that loses up to 3 points of power was
rejected (plan review 7, M1).

- **Stopping unit.** A *fit configuration*: one family, mechanism, design, size law and count
  (on S-l3 also one link). Every estimate of a configuration comes from the same fit, so it runs
  until each gated cell it feeds is decided. A cell with no gated component (reported arms,
  diagnostics, `t_j_minus_1_reference`, `normal_reference`) never holds a configuration.
- **Looks** at 1,000, 2,000, 3,000, 5,000 and 8,000 replicates of the configuration, on the
  property stream in replicate order, so a look's draws are the first n of the fixed-R run. Each
  look boundary is a multiple of the 200-replicate checkpoint.
- **Components and their statistics.** G1: all-draw coverage against 0.90, the exact
  Clopper-Pearson bound at the look's level. G2: each one-sided half of the equivalence test of
  the bias against the 0.25 SD margin, the normal bound of the registered bias SE. Clause 1 (the
  paired ratio against 0.80, licensed laws only) and clause 2 (the shown-only SE ratio against
  1.20): a normal bound on the log ratio with the delta-method SE from the cell moments
  (`few_cluster_moments.se_ratio`, `paired_ratio`), at every look including the final one (plan
  reviews 7 M4 and 7b M-a). A one-sided percentile of a 10,000-resample bootstrap at level
  0.00005 would rest on under one resample, and only the moments' SE can be recomputed from the
  per-look record; the normal bound is also what the boundaries' Brownian calibration assumes.
  This is a declared change of the clause form for these two studies (5.0, 5.7); test 18 pins it.
- **Lost fits** (rev 7.5). At the final look the registered accounting
  (`tests/studies/evidence/failures.py`) holds unchanged: at most `floor(0.01 n)` lost draws, and
  every verdict leg passes with the failed values imputed over the unfavourable candidates. At
  every look the legs are imputed the same way, each at the look's level. At the interim looks the
  lost share is itself read with error control: a pass needs its exact upper bound at z 3.89 to be
  at most 0.01 (at most 0, 4, 10 and 24 losses at the four looks), and a fail, from 3,000 draws,
  needs its exact lower bound at z 3.29 to exceed 0.01 (50 losses at 3,000, 76 at 5,000). Rev 7.2
  applied the point allowance at each look, which reddened a cell at a true lost share of 0.008
  with probability 0.118 against the fixed-R study's 0.022, and at 0.011 let 0.59 through one of
  the first three looks against 0.21 (code review m1). The new rule's chance of a red equals the
  fixed-R study's to 0.0001 at every true share from 0.001 to 0.012 (exact recursion). It costs
  draws only where fits are lost.
- **Heavy-tailed standard errors** (rev 7.5, code review M3). A rare very large SE (200 times the
  usual, 1 draw in 1,000) is mostly absent at 1,000 draws, so clause 2 at a true ratio of 1.3
  passed with probability 0.29 under the looks against 0.001 at fixed R, unmarked. So a cell
  passes at an interim look only if its own SE kurtosis is at most 20 and the pilot did not flag
  it; otherwise it can fail early but passes at the final look only, where it reads as the fixed-R
  study does. The pilot flags a cell when a pilot cell of the same estimate and family, on either
  size law and under either mechanism, at its count, any larger count or at most two ladder steps below has a kurtosis above 20 or a
  largest SE above 10 means. 5.7's mark goes on every flagged cell. The pilot flag does the
  work, since the tail is absent from the draws that would pass early; it is weakest at the largest
  counts, where few pilot cells speak for a count (re-review: 0.10 against 0.003 at 39 clusters in
  the case above before the pooling over size laws and mechanisms). In the first 84 finished
  pilot keys one cell of 3,942 is flagged by its own draws; the 99.9th percentile of the largest
  over the mean SE is 5.
- **Pass boundary.** At looks 1 to 4 a cell passes when every component's one-sided bound at
  level 0.00005 (z 3.89) clears its threshold at the same look. At the final look each
  component's level is set so that its total probability of a pass at its threshold, over the
  five looks, is 0.005, the registered level: z 2.584 (one-sided about 0.0049), computed by the
  design test by numerical integration of the five-look path and pinned.
- **Fail boundary.** From the 3,000 look on (guide/studies.md "Coverage readings": an
  under-coverage reading rests on at least 3,000 disjoint draws), a cell fails when any
  component's one-sided bound at level 0.0005 (z 3.29) lies wholly on the failing side of its
  threshold. At looks 1 and 2 no cell fails. The fail boundary only lowers the pass error.
- **Operating characteristic of G1** (exact binomial recursion, rev 7.13; pinned by
  `test_the_pages_operating_figures_are_exact`). G2's pass error at a bias of exactly 0.25 SD is
  about 0.0054 for normal errors, not 0.005, because its margin uses the estimated SD. A replay
  with the corrected variance changes no S-l2 verdict:

  | true coverage | fixed R = 8,000 pass | rev 7.1 (interim 3.89, final 2.584) |
  | --- | --- | --- |
  | 0.895 | 0.000028 | 0.000030 |
  | 0.900 | 0.004920 | 0.004492 |
  | 0.905 | 0.1384 | 0.1305 |
  | 0.910 | 0.6749 | 0.6613 |
  | 0.915 | 0.9797 | 0.9777 |

- **Verdict lock.** A cell's verdict is the one decided at its first deciding look; draws its
  configuration adds later do not change it, because reading again at a later count would be a
  further look outside the error control. A cell undecided at 8,000 takes the final look's
  verdict.
- **Published figures** (plan review 7, M7). A figure read at the deciding look is biased away
  from the threshold it crossed: a cell at true coverage 0.925 that passes at 1,000 reads +0.010
  on average (1.2 of its Monte Carlo SE), against +0.0001 at 0.95. So the evidence page publishes
  each cell's figures at its configuration's final count, with both counts and their Monte Carlo
  SEs, and the verdict as decided at the deciding look; the deciding-look figures stay in the
  audit block. The page carries this bias table and states that only verdicts gate.
- **Sizing (5.0) under the rule.** A boundary-adequate cell (coverage 0.925, bias 0.10 SD,
  paired ratio 0.70, SE ratio 1.10) can now also fail at a fail look, and its final level differs
  slightly from 0.005. The design test recomputes `family_pass_probability` per key under the
  sequential rule by numerical integration of the five-look path and checks the study
  error of 5.0 (at most 0.10 a study, rev 7.6). If a key misses, R's cap rises by 2,000 as 5.0 says.
- **At the cap** (5.0; plan review 7, m1): a red in a listed key, decided at whichever look, is
  rerun once on the `rerun` stream at 8,000 draws, and its verdict is G1 and G2 on the first run's
  draws up to its deciding look pooled with the fresh 8,000. The two-stage error stays at most
  0.01 (Bonferroni over the two stages).
- **Expected saving.** Replayed on S-l1's gated cells (`diag/l-seq/replay_sl1.py`, simulated paths
  from each cell's final moments, cost per configuration from `property-timing.csv`): 0.587 of
  the fixed-R CPU with these looks and boundaries (0.563 at interim z 3.29; 0.533 if cells could
  fail at 1,000, which the 3,000-draw rule forbids). The fraction grows with the gated cells a
  configuration feeds: S-l1 has 6.8 per configuration, S-l2 about 36 and S-l3 5.6; S-l1's cells
  grouped to 30.8 per configuration read 0.798 (plan review 7, M2). Components and cells are
  simulated independently: across cells this overstates how often a configuration continues,
  within a cell (G1 against clause 2) the direction is unknown. The pilot's moments re-project
  both fractions before the declaration.
- **Deferred cells** (rev 7.7; rule and record fixed in rev 7.8, design review 4). A key's floor is
  the smallest count above its highest red (`kind_floor`), so a cell at or below a red count of its
  own key cannot move the floor, whatever it reads.
  - *A red* is a gated cell that `kind_floor` counts: its sequential decision is a fail on its
    gated components. A control failing only an unlicensed clause 1 is not a red.
  - *Which cells.* A pilot cell is a *clear red* when its Jeffreys posterior is at least 0.95 that
    its coverage is below 0.90, or that its lost share is above 0.01. For each (family, design,
    kind), let $T$ be the largest count with a clear red. Every gated cell of the key at a count of
    at most $T$ is deferred, except the clear reds at $T$. Both size laws, both mechanisms and both
    latents are pooled, as in the floor.
  - *In the run.* A deferred cell does not hold its configuration open. It is read at every look its
    configuration reaches, by the same rule. A configuration with only deferred cells does not run.
    A deferred cell stays gated, and its regimen stays in the fit.
  - *Resolution.* After reruns (5.0) and defect repairs (5.4), every gated cell without a verdict
    needs a standing red of its key at its own or a larger count. Deferred cells' own reds count.
    A cell with one is *not decided*. For a cell without one, the resolution run fits its
    configuration again from replicate 0 on the same stream and looks, into a directory of its own,
    until the cell is decided. The draws are seeded by replicate, so the verdict is the one an
    undeferred run gives, and the configuration's records replace the first run's. This repeats
    until no cell is left. At these thresholds about 0.6 of 448 keys are expected to need it.
  - *Error.* Deferral cannot change a floor. Fewer cells are read, so the chance of a false red only
    falls. Which cells below a floor carry a verdict does depend on the pilot.
  - *Record.* A cell that is not decided is neither a pass nor a red. It leaves `properties.csv` and
    goes to its own table (cell, draws, the deciding red cell and its count). The floor code takes
    that table as an argument and refuses a cell with no standing red at or above it, and any gated
    cell in neither table. `replay` reads a configuration to the look it stopped at.
  - *Page.* It gives, per key, how many cells were not decided and which red decided the key. It
    says that a reader does not learn which size law or mechanism fails below the floor there, and
    that figures of such cells come from a data-dependent stop.
  - *Price* on the S-l2 pilot: the expected cost falls from 3,271 to 2,195 CPU-h. S-l3's waits for
    its pilot.
- **Rejected levers** (`diag/l-seq/`): stopping counts below a decided red of every key a
  configuration feeds saves 0.01 to 0.02 more on S-l1 (rev 7.7 adopts it cell by cell, above,
  because an S-l2 configuration feeds about 36 cells); sharing the estimated mechanism's fits across the
  S-l3 links and S-l2's fit saves about 5% and needs a caching learner the studies do not have.
  Narrowing designs, mechanisms or links changes the claim (plan review 1) and is not done. The
  support-classification cache (#1236) is adopted, in the library, for every fit.
- **Code** (step 6): the shard runs each draw key look by look; at each look it runs the
  registered summary and verdict code on the rows so far for each configuration still open and
  drops the decided configurations from the key's fit list. The look's decisions
  (`property-looks`, a CSV per key and one Parquet file in the record, rev 7.6: cell, look, decision, statistics) and the checkpoint that carries the
  open set are written in one atomic step (one file renamed into place), so a restart between
  them cannot resume with a stale open set (plan review 7, m5). The moments record holds one
  block per look interval (0-1,000, 1,000-2,000, 2,000-3,000, 3,000-5,000, 5,000-8,000) per cell
  (plan review 7, M5), so the fast suite can recompute every look's statistics; 5.7's storage
  estimate grows by the extra blocks (about 2.5 times S-l1's two blocks per cell).
- **Tests.** Test 18 (section 4) and the record test of each study, which replays the sequential
  rule from the committed per-look moments, over every 200th key in the fast suite (rev 7.13; the
  combine and the independent review's check replayed every key), and asserts that the
  stored deciding look is the first that decides and that the stored verdict is that look's.

### 5.9 Step-6 declarations for S-l2 and S-l3 (rev 7.5)

The study design review of the pilot code (`design-review-l23.md`, cleverly-tmle
`claude/x54-l23-code`) found where the code had to fill gaps in 5.2 and 5.3 or depart from them.
Each is declared here, before the pilot, except the weight bound (rev 7.4), which was declared
after the first pilot keys had been read.

- **Weight bounds** (rev 7.4). As in S-l1 (5.1), the known mechanism takes
  `g_bounds=(1e-8, 1.0)`, which never binds on these laws, and the estimated mechanism takes the
  package default `"auto"`: a cumulative bound of 0.01 at every row count here (it is exactly 0.01
  up to 3,702 rows). Rev 7.3 stated no bound, and the first pilot launch (`109b7231`) ran both at
  1e-8. The first 55 finished keys showed the fault: near separation of the censoring model an
  estimated cumulative probability goes to 0, a weight reaches about 1e8, and cross-fitted
  estimated cells read standard error ratios up to 4,127 where the known mechanism reads 1.02.
  That is a setting no default user has, and it hid behind normal coverage. Every estimated fit of that
  launch is discarded and the pilot reruns in full on the same seeds, so the known cells must
  repeat the first launch exactly (a check). The pilot sets designs and budget, never a floor.
- **Withheld by truncation.** Under `"auto"` an estimate whose scored node clips more than 5% of
  its rows is stamped `truncated_cumulative_plugin` and its interval is withheld, which G1
  counts as a miss (5.0). At 39 clusters (20 draws a design, cross-fitted) this is 3 to 40% of
  the other regimens' estimates and 23 to 95% of the adverse rule's on the six three-level
  three-node designs, 3% of the adverse rule's on (2, 3, censored, competing), and none elsewhere.
  So the adverse-rule removal below is expected on those designs, and their other kinds are
  expected to be raised, to 40 where the share stays above about 3%. The cause is positivity: under the known law too, 9 to 12% of the adverse rule's
  rows at a node lie below 0.01 on two of them. The docs name that reading "withheld by truncation
  (positivity)", apart from low coverage. The design test tabulates withheld shares by mechanism
  and reports the floors the known mechanism alone would give, as an ungated reading. **S-l3**:
  `msm=` carries no truncation status, so clipping bias must show in its coverage and bias
  clauses, and the docs say that its coefficients carry no truncation warning.

- **Estimated mechanisms.** Treatment: a near-unpenalized main-effects multinomial logit
  (`ParametricMultinomialLogit`, `C = 1e6`). Censoring: the study's quasibinomial IRLS with
  `numerical_separation=True` (`SeparationTolerantLogit`). Both are correctly specified for the
  law and declared parametric. The package `GLM` that 5.2 named refuses at separation: on
  20-90% of the censored curve fits at 10 clusters (censoring, `diag/l-step6`), and on up to 17
  of 40 three-level fits at 4 clusters (treatment, review B4). That is a learner refusing, not
  an interval failing, and the library leaves the learner to the user (X129). It would raise
  floors through lost fits.
- **Continuous designs** run the estimated configuration only (the classifier ratio route,
  whose classifier is the ratio estimator; there is no known-mechanism input), as S-l1's shift
  option does. Their `policy_*` keys gate on that configuration alone, not on two mechanisms
  "gated together". `msm=` composes with a node `Shift` (probe at `e98db350`), so 5.3's
  condition holds and S-l3 covers the two continuous designs too, estimated configuration only,
  with the five-term model $(1, \delta, \delta^2, W_1, W_1\delta)$ over the three shifts. That is
  the measured end-of-study term count, which the three shifts and $W_1$ identify.
- **Unfollowed regimens (S-l2).** `LTMLE` refuses the whole fit when one regimen has no
  follower, or no unit of positive probability under a policy regimen, in a fold or at a node.
  The draw is refitted without that regimen. Each estimate does not read the other regimens
  (tested exactly), so only the cells that read the refused regimen lose the draw. When the
  refused regimen is the reference, the refit takes `reference=None` and the declared contrasts
  are not reported by the fit and are rebuilt by the package's own contrast builder, called
  again on the fit's recorded arguments with `always` as the reference, so levels whose
  restamped statuses differ compose exactly as a `reference="always"` fit reports them
  (re-review R1; test 14 with its witness draws). **S-l3**: a refusal loses the whole fit,
  because dropping a regimen changes the projection.
- **S-l3 availability on the curve designs** (re-review R2). `msm=` also refuses a whole fit
  when every follower of a regimen has one outcome value at a node: 20/20 fits on
  `k3_l3_none_competing` at 10 clusters, about half on `k3_l2_censored_survival` at 6 and 10,
  and on a rough projection near 10% still at 39. This is the shipped behaviour, so those
  configurations' floors go to 40 by availability, which is a correct reading. The pilot
  tabulates lost fits by design, count and error class (`property-lost.csv`). In the property
  run, the looks of 5.8 stop such a configuration at the first look at which its availability
  clause is decided red (from 3,000 draws), rather than spending its full sequence on fits that
  refuse; the design test prices S-l3 with the pilot's lost shares.
- **Declared pairs.** A contrast of two plans that assign the same level at every node through
  its horizon is identically 0 with standard error 0. On the curve designs these are `rule` and
  `first` against `always` at $t = 1$: 5,184 cells that would read red by construction. They
  are not declared. The levels of those plans at $t = 1$, which equal `always`'s level, stay
  declared as cells of their own kind.
- **Unreadable cells.** A cell that keeps fewer than two draws is listed in
  `property-unreadable.csv` and reads red in every role (a lost share above the failure bound).
- **The pilot computes no summary** (rev 7.4; rev 7.3 declared S-l1's, with its bootstrap
  clauses). Every reading of the pilot comes from the moments, and the summary with its imputed
  accounting cost up to 45 minutes a key with many lost fits. The rows are still checked against
  the lost records. The property run reads the looks of 5.8 with the
  delta-method clauses. The design test reads licensing ratios from the pilot's moments.
- **The pilot writes**, per key: the lost records, unreadable cells,
  moments, compact per-draw rows of the rule, stochastic and policy cells, and
  `pilot-follow.csv`. That file holds each rule and stochastic regimen's follow share on every
  draw, read from the frame whatever the fit did, and the continuous designs' shift ratio
  $\max_k |\delta| / \mathrm{sd}(A_k)$. Also `key.csv`, the CPU of every configuration with
  lost fits included. $f_{min}$ and $b_{policy}$ read `pilot-follow.csv`.
- **Removing the adverse rule** (5.2, "What the pilot must show"), stated as a probability. On a
  design and family, the adverse rule leaves the rule kinds when, at 39 clusters, the Jeffreys
  posterior of its cells' lost-plus-withheld share, from the pilot's 400 draws, puts probability
  at least 0.9 on a share above the failure bound 0.01. A median rule (0.5) would decide on the
  point estimate, a coin flip at the bound (re-review R5); at 0.9 the rule is removed only on
  evidence, and a kept rule's availability is then the property run's to read. The design test
  reports that probability per design, so a design near the bound is visible.
  A removed rule leaves the fit as well as the gated cells of that family and design (rev 7.5);
  no other estimate reads it (tested exactly).
- **The gates table** (rev 7.5). The pilot reading writes one row per estimate cell: in the study
  or not, clause 1 licensed or not, heavy-tailed or not. The property command reads that table and
  no other source; a missing, repeated or malformed row is refused.
- **Checkpoints carry the declaration** (rev 7.5, code review B1): a digest of the key's gates, the
  bounds, looks, stream, commit and library versions. A restart, or a finished key, under another
  one is refused. At every look each gated cell's kept and lost draws must add up to the look.
- **Replay.** The record test reads every verdict again from the per-look moments, the lost
  records and the gates. It shares the decision function with the run, so the property brief also
  refits a random sample of keys on another machine and judges them at their deciding looks with
  the registered G1 and G2 code and separately written ratio bounds.
- **Clause-1 step pilot.** The runner takes `--latent step` on the `step` stream. It runs only
  for a kind and size type that the design test finds unlicensed. If it licenses one, the property
  driver gains the step latent (its key, stream and gates) before the declaration; today it runs
  the scaled law only (code review M2).
- **Seeds.** S-l2 20261230 and 20261231; S-l3 20261232 and 20261233. Each study draws from
  its own seed (tested).

### 5.4 Declared consequences (fixed before the runs)

| study | outcome | ships | docs |
| --- | --- | --- | --- |
| confirmation (5.1) | confirmed (a Holm fail), no defect | nothing by itself; the coordinator is told at once; the shortfall is finite-sample, and S-l1's transfer cells, which run and register before any `LTMLE` study, set the consequence | the confirmation's README in `diag/l-confirm/` |
| confirmation | inconclusive or adequate everywhere | nothing; S-l1's transfer cells decide, as above | the same README |
| confirmation | a defect (a discrepancy against the recomputation of 5.1) | fix it in its own PR first; the confirmation reruns on the fix | per the fix |
| S-l1 | a transfer red of the ATE at or above the family's shipped floor, no defect found | the family's `CLUSTER_INTERVAL_FLOORS` entry becomes $\max(\text{shipped}, F)$ for **every fit of the family** (the label cannot key on the law, 2), which raises the fit-level floor and, by the registry rule, every entry of the family below it | `few-cluster-floor-tmle` or `few-cluster-floor-stacked`'s page notes the second law; inference Clusters; F28 |
| S-l1 | a transfer red of `ey0` or `ey1` at or above the shipped `arm_mean` entry, no defect found | the family's `arm_mean` entry becomes $\max(\text{shipped}, F)$ | the arm-mean page notes the second law; F28 |
| S-l2 | a transfer red on a measured design at or above the shipped entry, no defect found | the entry becomes $\max(\text{shipped}, F)$; for `contrast_always_never` that is the family's fit floor, family-wide as for S-l1 | S-b's or S-k2's page; F28 |
| S-l1, S-l2, S-l3 | `kind_floor` gives $F$ for a key | the table entry $F$, whether below, equal to or above the default | the inference floor tables; the study's evidence page; F28's table where $F$ is above the default |
| any | a red at or above the default, no defect found | the entry is the raised $F$, or 40 when 39 is red | the page and F28 state the measured failure |
| any | a red in a cell the cap left below target (5.0) | the pooled reading on the `rerun` stream decides | the page states the two-stage cells |
| any | a design or kind whose cells lose more than the failure bound at 39 | entry 40 | the docs name it as labelled below 40 clusters |
| any | a defect found | fix it, redeclare and rerun the affected cells only | per the fix |

**Predicted by the corrected pilot** (design review m6; readings, not declarations; the run
decides). The stacked `ate` key is predicted at 7 against the shipped 6, from GLM losses at 6
clusters on `unequal_share` and in the five-covariate configurations on `unequal_informative`. If
the run confirms it, the S-l1 transfer row applies: the stacked family's `CLUSTER_INTERVAL_FLOORS`
entry becomes 7 for every stacked fit, a product change narrated in the stacked floor page, the
inference Clusters section and F28. Every other shipped entry is predicted at its shipped value
(`drtmle_known` `arm_mean` 15, `ate` 8; fold-evaluated 8 and 8; in-sample 10 and 6; stacked
`arm_mean` 10). New kinds predicted well above their contrast floor: in-sample
`learned_rule_mean` and `learned_rule_contrast_natural` 40 (in-sample optimism of the learned
rule: coverage 0.63 to 0.79 at 39), so the docs label them as unsupported below 40 clusters and
point to the stacked or fold-evaluated fit; stacked learned-rule mean and natural contrast 30;
in-sample `msm_logit` and fold-evaluated `paf` 15. The pilot's per-key chances of a raise above the
predicted floor at R = 8,000 sum to about 102 (G1) and 58 (failure bound) over the 121 keys
(re-review finding 4: these are key counts, not cell counts), so most keys are expected to land
above their predicted floors; `pilot-risky-cells.csv` lists the 6,308 cells whose chance exceeds
0.05.

### 5.5 Red readings and owners

`X54-estimand-floor` holds the reds of the three studies below each key's floor, under its
readings (`below floor (availability)`, `below floor (finite-sample)`, `control power`), a red
control failing only clause 1 on an unlicensed law at any count (`control unpowered by law`), and
a primary red below its floor. `X54-cluster-floor` holds S-l1's and S-l2's transfer reds of a
family's measured contrast below its (possibly raised) fit floor. The owner rows and prose in
`docs/roadmap.md` (616-617, 493-531) and `red_cells.py:730` gain the slugs, declared in the
declaration commit. Any other red at or above a floor is a defect suspect, never chance
(`kind_floor` has no chance reading; the sizing rule of 5.0 is what keeps chance raises at most
0.5 expected over the three studies). A first-run red that the at-cap pooled reading clears stays
in `diag/` as a record and is not a study row. The cells stay red as a standing record and gate no
release.

### 5.6 Where the runs go

By `guide/studies.md` "Where a study runs", re-estimated in each brief from the smoke's measured
rate. Cloud runners have about 4 cores, so about 4 CPU-h per wall hour.

- **Confirmation** (2 CPU-h): one process, local or one cloud runner, first.
- **S-l1** (945 CPU-h, rev 6.1): sharded by draw key (5.7), packed from the pilot's per-key
  timings into about 160 single-process shards of about 5.6 CPU-h, four at a time per 4-core
  runner; eight runners (the coordinator agreed, 2026-12-02), five waves of about 6 h, about 30 h. Cloud. The pilot
  (42 CPU-h, 16 shards packed by the module's per-key timing estimate) runs first on two runners,
  about 6 h.
- **S-l2** (1,770 CPU-h, rev 7.2): sharded by draw key as S-l1 (5.7), each shard running its
  keys look by look (5.8); eight cloud runners, about 55 h. Cloud.
- **S-l3** (3,200 CPU-h, rev 7.2): the same layout; eight cloud runners, about 100 h, or GCP spot
  if the cloud runners cannot hold that long (Eric 12-18: cloud runners first, GCP when a study
  would take too long there). The brief decides from the smoke.
- No R phase in any of them.
- **Timing against the consolidated re-run** (Eric 2026-12-20: no study is paid for twice). The
  audit map (`861e276f:rows/X151/fixes/regen/screen/audit-map.md`, 2026-12-20) lists three pending rows
  whose fixes can reach a module `LTMLE` reads for its interval (`inference/cluster.py`, which
  `longitudinal/estimator.py:195-203` imports, `inference/cluster_jackknife.py`,
  `longitudinal/estimator.py`): X187 (M, the shared clustered variance code), X238 (C, it traces
  `_effective_on` behind `effective_clusters`) and X151 F5's 0.2.12 change (card O-6's
  sparse-history label withholds no interval and leaves S-l2's rows unchanged, plan review 7, but
  its branch also edits the shared cluster code). X184 (M) is already in `fbfcb1369`. So: the
  pilots run now (they set designs, licensing and the budget, not floors); S-l2 and S-l3 are
  declared, and their property runs start, at a cleverly-tmle commit that holds X187, F5 0.2.12
  and X238 (or X238's plan choosing the label remedy). If the property runs would otherwise wait
  on one of them for more than a week, the row asks Eric on a card whether to run and replay the
  brief's three smoke keys bit-identically at that row's merge commit. They run on spot or cloud
  runners with streamed, resumable results, as the consolidated run does.
  *Settled 2026-12-23 (rev 7.11).* The condition holds. X187 is on main (`0ebd1067c`), F5 0.2.12 is
  merged, and X238 took the label remedy (Eric: "Keep supported, state the limit"). Its library
  change adds a count that only the summary reads. Six draws of four keys (two on each study, both
  families and mechanisms) are identical on the study branch before main, with main merged, and with
  X238's branch merged on top. The runs start from the study branch, which holds main.
- **S-l2's placement** (rev 7.11): 28 assignments of eight shards, about 83 CPU-h and 23 h each,
  fourteen runners at a time (`property-l2-brief.md`).

## 6. Plots and assessment

This row adds no estimator, engine, target or option. It changes which estimates carry
`few_cluster_estimand_plugin`, adds `unmeasured_estimand_plugin` with a per-estimate reason,
labels derived estimates on clustered floor-family fits, and changes the floor a summary names.

- **Read the status**: `summary()` and the printed tables (which now print a labelled estimate's
  floor and, for an unmeasured one, its reason); the forest and estimate plots' experimental
  marker (through `is_labelled`); `assessment.py:6921`'s unavailable sentence for a labelled
  estimate; `sensitivity/marginal.py:556`, which **refuses** the marginal bound for a labelled
  estimate, so a new floor changes which estimates `marginal_bounds` answers, in both directions;
  `cluster_jackknife.py:611`, which excludes it from the withholding statuses; the bootstrap
  summary's `cluster_floor` (`results.py:1627-1645`). Each reads the status or the stamped floor,
  not the tables; test 9 makes each treat the new status as the old one, and test 2 extends the
  existing `few_cluster_estimand_plugin` tests with one estimate of each new kind on each side of
  its floor.
- **Read the interval**: refutation, validation and sensitivity operations read the interval,
  which is shown with or without the label; no value changes. A derived estimate (`contrast`,
  `ratio`, `rmst`, a stored restricted mean) of a clustered floor-family fit now carries the label
  below 40, so the operations above treat it as labelled.
- **Capability sweep.** The clustered few-cluster kinds `floor_mixed_tmle` and `floor_mixed_ltmle`
  (`_capability_sweep_support.py:1793-1810`, `3662-3666`), read by
  `test_capability_row_sweep.py:169-176` and `test_plotting_result_matrix.py:520-524`, gain one
  estimate of a new kind on each side of its floor and one unmeasured estimate. The other kinds
  that fit these estimates with clusters (`msm`, `longitudinal_msm`, the competing and categorical
  kinds) keep their expectations, which their fast tests re-read after PR 1.
  `test_cross_fitted_longitudinal_msm.py:897-903` asserts `few_cluster_estimand_plugin` on the
  MSM at 19 clusters: after PR 1 it reads `unmeasured_estimand_plugin`, and it reads the fit
  status if S-l3 registers a floor at or below 19 for its design and term count; each PR updates
  it.

## 7. Docs

- `docs/technical-reference/inference.md`: the status table rows (321-322) and a row for
  `unmeasured_estimand_plugin` with its reasons; Clusters (625-680): the floor table becomes the
  two tables, one row per family and kind for point fits and a design grid table per `LTMLE`
  family and kind (or a linked generated table if it outgrows a page; the docs build reads it),
  what a kind covers with its measured magnitude range (generated from `KIND_RANGES` and
  `MEASURED_FOLLOW_SHARES`), the follow share (weighted by the fit's row weights; on `LTMLE`,
  a censored row counts as not following) and its claims in the words of 1.2 items 2 and 3: for
  point regimes, coverage down to the rule against the propensity; for learned rules, the measured
  range of the learned rule's follow share, on laws whose learned rules follow the observed
  treatment on about 0.45 to 0.55 of rows, with the cells fitted under the plug-in loss; for
  `LTMLE` rules, coverage down to the measured adverse rule (the favourable rule alone on any
  design the pilot lists, 5.2); for `LTMLE` stochastic regimens, the narrow claim in plain words.
  Each claim adds that the follow share orders the mean weight, not its spread across rows, and
  none says that a rule is bounded by the static plans it tends to. Also the design definition
  (censoring is a realized event on declared columns), the claims of 1.3 (the optimal-rule
  value's in the C3 wording of 1.3, with no advice about learners), the derived-estimate rule
  (`contrast`, `ratio`, `rmst` and stored restricted means; analytic and bootstrap intervals
  alike, on the count the fit used; a derived estimate prints its floor 40 and reason) in place of
  "A contrast built after the fit ...", and the transfer consequence if one fires.

- `docs/user-guide/inference.md:190-200` and `302-305`, `docs/user-guide/data-design.md`,
  `docs/user-guide/longitudinal.md` (floor sentences; the censoring reading of the design; link
  the reference, do not copy the table).
- `docs/technical-reference/point-treatment-tmle.md`, `cv-tmle.md:588, 612` (fold-evaluated ATT and
  ATC on equal treated counts), `longitudinal-tmle.md:2772-2843`, the `DRTMLE` page (`rr`, `or`),
  `scope-and-refusals.md:152` ("lower or higher for their arm means").
- New evidence pages `method-evidence/few-cluster-point-estimands.md`,
  `few-cluster-longitudinal-designs.md`, `few-cluster-longitudinal-msm.md`, each stating the
  sizing rule's resolution (coverage 0.925 against 0.90) and any two-stage cells, and the
  nuisance standard of `guide/science.md` (points 3 and 4) in these words: the study's learners
  (the package `GLM`, the declared known mechanisms, the `GLM` classifier of the ratio route, and
  on S-l1 the treatment-interacted outcome learner of the learned-rule fit) are study choices that
  isolate the estimator; a user picks and validates their own learners, with the validation tools
  of X130 to X133; the interacted arm exists only so that the measured rule varies, and the
  main-terms mutation of the learned-rule witness shows a study design check, not a recommendation
  of either learner. Each page's `StudyRecord` `limits` list the learners fitted (3.2). Their
  validation-grid rows; `evidence.md`; `method-evidence/red-cells.md`; the two arm-mean pages
  (the tables replace `ARM_MEAN_INTERVAL_FLOORS`; S-l1's and S-l2's transfer readings);
  `few-cluster-floor-tmle.md:1563`, `few-cluster-floor-stacked.md` and
  `few-cluster-floor-cross-fitted-ltmle.md:399` (the names, and a transfer note if one fires).
- `tests/canonical/few_cluster_arm_means{,_ltmle}/README.md:16` and `regenerate.py:11` (the
  table names).
- Tests that name the removed symbols or the status: `test_longitudinal_mixed_node.py:550`
  (the registry naming `measured_design`), `test_cluster_interval_floors.py:115`,
  `test_cluster_status.py:679-748`, `test_few_cluster_floor_design.py:1323-1859`,
  `test_few_cluster_reference.py:767`, `test_support_review_fixes.py:20, 156`,
  `test_inference_status_registry.py`, `test_longitudinal_cluster_status.py`,
  `tests/e2e/test_ltmle_multivalue.py:205`; PR 1 runs `git grep` for the three removed names,
  `measured_design`, `measured_contrast` and both statuses over `src`, `tests` and `docs`, and
  updates every hit.
- `docs/roadmap.md`: X54 row (l)'s request becomes "cells for the estimates of the floor families
  below 40 clusters", and it is deleted when S-l3 registers (it narrows as S-l1 and S-l2
  register); X54 keeps part (h), so it stays in the roadmap; its default-library exception is
  removed by X129, not this row. The 1.3 items are documented as unmeasured with their reasons in
  the inference reference, not as theory gaps. The owner rows and prose (616-617, 493-531); F28's
  floor prose (2540-2556) and measured-limit table gain the raised floors; `roadmap-delivered.md`
  gains (l).
- Notebooks: check `docs/examples/cross-fitting.ipynb`, `discharge-to-readmission.ipynb`,
  `learner-choice.ipynb` against the new floors and the derived-estimate rule; an edit waits for
  the release thread's go-ahead.
- Prose ledger and `python -m tests.docs_impact` per CLAUDE.md; `nox -s docs`.

## 8. Order of work and PRs

1. Plan review, remediation, repeat until clean.
2. **PR 0 and the confirmation (5.1), first.** PR 0: the share-law keywords of
   `clustered_unequal_laws`, the exact truths of the ATE, `ey0`, `ey1` and ATT on
   `equal10_share` and `unequal_share`, their test-10 Monte Carlo pins, the pin of the registered
   draws at the default keywords, and `few_cluster_confirm.py` with its declared seed, readings,
   diagnosis and test 16. Then the run, on the merged PR 0; the result and the diagnosis go to the
   coordinator at once. A defect it finds is fixed in its own PR before step 3.
3. Implementation on the row branch: the tables, kinds and ranges, the design key,
   `unmeasured_estimand_plugin` and its reasons, the derived-estimate rule at the choke points,
   and the per-estimate floors and reasons on the result, with only the shipped entries (tests 1
   to 9, including the PR-1 equivalence test 7 against the snapshot generated at `69f2ff1e7`); the
   probes of every composition 1.1 marks "probe in step 3" (point and `LTMLE` shifts with clusters
   on the classifier route, the `LTMLE` natural course `Shift(0.0)` as a reference with clusters,
   `msm=` with a node policy, the learned-rule harness and `rule_law_value` on the rule laws).
4. **PR 1**: the package change of step 3. It lowers no floor (test 7) and labels every unmeasured
   estimate below 40, which is the honest label until the studies register.
5. S-l1: `kind_floor`, `transfer_floor` and the sizing helpers with the S-k and S-k2 reproduction
   test, the remaining point laws and their pins (test 10), the module, pilots at every count on
   the declared laws, design tests; design review, remediation; smoke; declaration; run; **PR 2**:
   S-l1 registered with its entries and any transfer raise, docs, post-run tests. It goes ahead of
   the `LTMLE` studies because it may move a shipped label.
6. S-l2 and S-l3: the panel law, `PanelKnownMechanism` (test 11), the two modules, the
   sequential driver and its tests (5.8, test 18), pilots at every
   count (lost and withheld shares, MSM timing by family and count), design tests, reference
   composition (test 14); design review, remediation; smoke; **PR 3**: the modules, declarations
   and pilots, no floor change, so S-l3's long run proceeds from a commit on main.
7. Implementation review of the code so far, remediation.
8. Runner briefs and runs (S-l2 first; S-l3 in waves), each look checkpointed and pushed (5.8).
9. **PR 4**: S-l2 registered, its entries and any transfer raise, docs. **PR 5**: S-l3 registered,
   its entries, docs; X54 (l) deleted.

No dependency on another open row. X61, F5, X50 and F27 would each unlock a composition 1.1 lists
as refused; whichever lands later finds the unmeasured status for it (tests 2 and 6 make that
explicit) and adds its own cells.

## 9. Open questions

1. **A law-specific axis for the point families** (only if the confirmation reaches it). If the
   confirmation's row-level arm (5.1 (iv)) shows that the in-sample shortfall needs a covariate
   constant within every cluster, the fit can read that feature before any learner, and a family
   axis on it (as `measured_truncation` split the stacked family) would keep the shipped floor for
   fits without such a covariate. Recommend proposing it then, with the diagnosis, and shipping the
   family-wide raise of 5.4 until the coordinator rules; if the row-level arm also fails, there is
   no axis to propose.
