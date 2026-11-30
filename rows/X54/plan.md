# X54 plan, part (l): interval floors for the other estimates of the floor families

Rev 2.1, 2026-11-30 (2.1: section 2 states that no learner is a key, per X129)

cleverly-tmle base `69f2ff1e7` (main). Every `file:line` below is at that commit. Roadmap:
`docs/roadmap.md` X54 row (l) (line 1256), the owner rows `X54-cluster-floor` and
`X54-estimand-floor` (616-617, prose 493-531), F28 (2536-2591), "Eligibility" and "Definition of
done". Earlier X54 plans, cited as "plan A" (parts (a) to (i), `git show a591619:rows/X54/plan.md`)
and "plan JK" (parts (j) and (k), `git show 2e67dd2:rows/X54/plan.md`, with its reviews at the
same commit). Pilots and probes of this plan: `rows/X54/diag/l-pilot/` (README there). Review 1:
`rows/X54/plan-review.md`.

## Summary

A floor family's floor certifies one contrast; part (k) certified the two arm means. Every other
estimate of a floor-family fit reads the default floor (10 for a point fit, 20 for `LTMLE`) under
`few_cluster_estimand_plugin`, a claim no study measured, and part (k) found arm means failing at
the default. Part (l) gives **every** estimate a floor-family fit computes with clusters either a
measured floor or, where this plan decides it is not measured (1.3), the label at every count
below `FEW_CLUSTER_THRESHOLD` (40) under a new status that says so.

Three studies set the measured floors: `few-cluster-point-estimands` (S-l1: every point estimate
of 1.1, with the ATE and both arm means gated as transfer checks on every new law),
`few-cluster-longitudinal-designs` (S-l2: every `LTMLE` estimate except working-model
coefficients, on a grid of 30 panel designs, both `LTMLE` families, known and estimated
mechanisms) and `few-cluster-longitudinal-msm` (S-l3: `LTMLE` working-model coefficients on the
28 categorical designs). The floors ship in two tables keyed by estimate kind that replace
`ARM_MEAN_INTERVAL_FLOORS` and `MEASURED_LONGITUDINAL_DESIGNS`. No new theory for the measured
kinds (the cluster-as-unit argument holds at every count); the learned and optimal rules lack it
(1.3).

**The shipped in-sample ATE floor is in question first.** On the share law S-l1 needs, review 1
read the in-sample `TMLE` ATE, whose shipped floor is 6, at coverage 0.909 (SE ratio 0.907) at 10
clusters on 1,000 draws, the same shortfall as the ATT on the same draws. A registered result that
contradicts a shipped label is a bug and goes first: a confirmation on 3,000 disjoint draws per
cell, with a diagnosis, is the first step of the work (5.1, 8), and S-l1, which gates the ATE and
the arm means of every configuration as transfer checks, is the first study run and registered.
The tables cannot key a floor by law, so a confirmed shortfall raises the family's shipped floor
(5.4).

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
| `src/cleverly/_inference_status.py` | 115-249, 284-414, 417-455, 940-1030, 1380-1395 | the floors, the floor families, `estimand_interval_floor`, `floor_table`, the two status records, `PARAMETER_STATUSES` |
| `src/cleverly/inference/cluster.py` | 751-815 | `unmeasured_estimand_status`, the one place a parameter status is set from a floor |
| `src/cleverly/estimators/tmle.py` | 844-972 (equal total mass 916-920), 3470-3493, 3545-3560, 4019-4027, 7016-7036 | the fold-evaluated cluster refusal, the nonlinear `cv_evaluation` refusal, the bootstrap floors, the per-name point status |
| `src/cleverly/estimators/drtmle.py` | 478-500, 1049-1051, 1818-1831 | the `DRTMLE` refusals of `msm=` and of ATT and ATC |
| `src/cleverly/targets/__init__.py`, `targets/builtin.py` | `TARGETS`; 753-806, 1240-1260 | every point target by group (mean, att, atc, regime, ipsi, mtp, effect modification, msm); the known-regime and natural-course values of a learned-rule fit |
| `src/cleverly/longitudinal/estimator.py` | 548-583, 2483-2545, 4975-5220, 5221-5292, 5295, 5658-5708, 5972, 12449-12479 | the policy-weighted refusals (a clustered fit is refused, 556 and 581-583), the result's `contrast`, the per-level and per-contrast `LTMLE` status, `measured_contrast`, `measured_design`, `_static_arm`, the policy branch, the MSM status, the `msm=`/`reference=` refusal, the replay call of `_estimates` |
| `src/cleverly/longitudinal/data.py` | 701-704, 2392-2394 | censoring is declared for every node or none; `has_censoring` is declared columns **and** a realized event |
| `src/cleverly/longitudinal/regimen.py` | 201-300 | `Regimen`, `DynamicRegimen` (known rules, known `Stochastic` nodes; estimated rules refused) |
| `src/cleverly/inference/results.py` | 133-157, 457-545, 1544-1650 | a derived estimate takes its inputs' status (`inference_status`, `smooth_contrast`); the bootstrap summary's `estimand_floors` stamp |
| `src/cleverly/estimators/base.py` | 961-1010 | `TMLEResult.contrast` |
| `src/cleverly/_support.py` | 495-559, 1146-1195 | the floor family and dependence tier of a support key; `point_fit_floor_family` (the target does not change the family) |
| `src/cleverly/sensitivity/marginal.py`, `inference/cluster_jackknife.py`, `assessment.py` | 550-556; 600-615; 6921 | the operations that read `few_cluster_estimand_plugin`: the marginal bound refuses it, the jackknife excludes it from its withholding statuses, the assessment prints the unavailable sentence |
| `tests/studies/few_cluster_floor.py` | 268-317, 1204-1225, 1753-1771, 1968-2196 | the readings, the red readings, `estimand_floor`, `arm_mean_floor`, the pass-probability helpers |
| `tests/studies/few_cluster_floor_ltmle.py`, `canonical_ltmle.py` | 1-60, 260-290; 181-221 | the S-b subject (`ParametricKnownMechanism`, known mechanisms only); `KnownLongitudinalMechanism`, keyed by design width, binary classes |
| `tests/studies/few_cluster_arm_means.py`, `few_cluster_arm_means_ltmle.py`, `few_cluster_floor_tmle.py`, `clustered_unequal_laws.py`, `clustered_longitudinal_laws.py` | module docstrings and constants | the part (k) design this plan reuses, the laws and fits |
| `tests/unit/_capability_sweep_support.py`, `test_capability_row_sweep.py`, `test_plotting_result_matrix.py`, `test_cross_fitted_longitudinal_msm.py` | 1793-1810, 3662-3666; 169-176; 520-524; 897-903 | the clustered few-cluster sweep kinds `floor_mixed_tmle` and `floor_mixed_ltmle`, their readers, the MSM status test at 19 clusters |
| committed `tests/canonical/few_cluster_arm_means*/properties.csv`, `pilot-timing.csv` | summarized by script | arm-mean coverage by family and count (5.0), per-fit CPU seconds |
| review 1 checks | `/tmp/claude-0/-home-user/d6768e48-deb6-5aeb-8415-45262193202c/scratchpad/x54l-review/` (`ate_check.py`, `ate_check2.py`, `ref_check.py`, `scope_probe.py`), cited in the review as C1 to C11 | the in-sample ATE shortfall on the share law (B1), the reference-fit equality (m7) |
| rev 2 probes and checks | `diag/l-pilot/`: `probe.py` (loop fixed), `probe_scope.py`, `probe_ltmle_stochastic.py`, `time_rev2.py`, `hazard_range.py`, `end_range.py`, `key_power.py`, `budget_rev2.py`, each with its `.txt` | 1.1's table, the timings of 5.2 and 5.3, the panel law's ranges (5.2), the per-key pass probabilities (5.0), the budgets |

## 1. Scope

### 1.1 What the floor families compute with clusters

From the code and the probes at 8 clusters (`probe.py`, `probe_scope.py`, `probe_l2.py`,
`probe_l4.py`, `probe_crd.py`, `probe_ltmle_stochastic.py`; outputs beside them). Every computed
estimate other than the measured contrast reads `few_cluster_estimand_plugin` today, from
`tmle.py:7023-7034` (point) and `estimator.py:5038-5060`, `5185-5200`, `5703-5708` (`LTMLE`). The
target never changes the floor family (`_support.py:1170-1195`).

**Point fits** (in-sample, stacked, fold-evaluated `TMLE`; declared-mechanism foldwise `DRTMLE`):

| estimate (names) | in-sample, stacked `TMLE` | fold-evaluated `TMLE` | `DRTMLE` |
| --- | --- | --- | --- |
| ATT, ATC (`att`, `atc`) | computed | computed only when every positive-mass cluster holds the same total mass (`tmle.py:916-920`) and the same treated (ATT) or control (ATC) mass; otherwise refused, `fold_evaluated_cluster_refusal` (844-972, raised 3555-3560) | refused, `drtmle.py:1818-1831` (F5) |
| `rr`, `or` | computed | refused, `tmle.py:3470-3493` (X61) | computed |
| `ey_obs`, `par`, `paf` | computed | computed | computed |
| point working model `msm[...]` | computed | refused (X61) | refused, `drtmle.py:1049-1051` (X50) |
| regime means and contrasts `ey_regime[...]`, `ate_regime[...]` of a `Static`, a known `Rule` or a known `Stochastic` regime | computed | computed | refused (`interventions=`) |
| IPSI `ey_ipsi[...]`, `ate_ipsi[...]` (at `g_bounds="auto"`) | computed | computed | refused (`incremental=`) |
| risk-ratio tilt `ey_rr_tilt[...]`, `ate_rr_tilt[...]` | computed | computed | refused (`policies=`) |
| a `Shift` or `ModifiedPolicy` on a continuous treatment, `ey_policy[...]`, `ate_policy[...]` | computed (code; probe in step 3) | computed (code; probe in step 3) | refused (`policies=`) |
| learned-rule fit: `ey_learned_rule`, `ate_learned_rule`, `ey_optimal_rule`, `ate_optimal_rule`, and beside them `ey_known_regime`, `ey_natural_course` | computed | computed | refused (F27) |
| effect-modification projections `cate_projection[...]`, `log_crr_projection[...]` | computed | refused (nonlinear `cv_evaluation`) | computed |
| a treatment with three or more arms: `ey[a]`, `ate[a vs b]`, `rr[...]`, `or[...]` | computed | `ey`, `ate` computed; `rr`, `or` refused | computed with a declared mechanism naming every arm |
| stratum estimates (`strata=`): `name[S=s]` for every estimate above the family computes | computed | `ey`, `ate`, `ey_regime`, `ate_regime` only (the refusal names the list) | computed (`ate`, `ey1` probed) |

**`LTMLE` fits** (in-sample, cross-fitted):

| estimate | both families |
| --- | --- |
| a static plan's mean, risk or incidence; a static contrast | computed |
| a known deterministic rule's level; a rule against a static plan | computed |
| a known `Stochastic` node regimen's level and its contrasts (`probe_ltmle_stochastic.txt`) | computed |
| a node `Shift` or `ModifiedPolicy` on a continuous node | computed (code; probe in step 3) |
| survival risks and contrasts, competing-risk incidences and contrasts | computed |
| working-model coefficients `msm_regimen[...]` (no `reference=`, `estimator.py:5972`) | computed |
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
   (2, 2, declared, end)) and the `contrast_always_never` entries equal to the family floors (6,
   4) on those designs. `CLUSTER_INTERVAL_FLOORS` (179-188) stays the fit-level floor and the point
   ATE floor.
2. **Point kinds.** A kind is one floor; it covers only estimates that a study measures together
   (B2: a measured estimate never shares a kind with an unmeasured one).

   | kind | names |
   | --- | --- |
   | `arm_mean` | `ey0`, `ey1` |
   | `att`, `atc`, `rr`, `or`, `ey_obs`, `par`, `paf` | the name itself |
   | `msm_identity`, `msm_log`, `msm_logit` | every coefficient of a known working model with that link |
   | `regime_mean`, `regime_contrast` | `ey_regime`, `ate_regime` of `Static`, known `Rule` and known `Stochastic` regimes (S-l1 measures all three types and every pair) |
   | `ipsi_mean`, `ipsi_contrast` | `ey_ipsi`, `ate_ipsi` |
   | `tilt_mean`, `tilt_contrast` | `ey_rr_tilt`, `ate_rr_tilt` |
   | `shift_mean`, `shift_contrast` | `ey_policy`, `ate_policy` of a `Shift` or `ModifiedPolicy` with a fixed cap or none, on a continuous treatment |
   | `known_regime_mean`, `natural_course_mean` | `ey_known_regime`, `ey_natural_course` of a learned-rule fit |
   | `cate_projection`, `log_crr_projection` | every coefficient |
   | `arms3_mean`, `arms3_contrast`, `arms3_rr`, `arms3_or` | `ey[a]`, `ate[a vs b]`, `rr[...]`, `or[...]` on a treatment with exactly three arms |
   | `stratum_<kind>` | `name[S=s]` for each kind above that a stratified fit reports (S-l1 measures a row-level and a cluster-level binary stratum) |

3. **Longitudinal kinds**, per panel design:

   | kind | estimates |
   | --- | --- |
   | `contrast_always_never` | the top level at every node against level 0 at every node, either order |
   | `arm_mean_always_never` | the mean, risk or incidence of those two plans |
   | `arm_mean_static`, `contrast_static` | any other static plan's level; any other static pair |
   | `rule_mean`, `rule_contrast` | a known deterministic rule's level; the rule against a static plan |
   | `stochastic_mean`, `stochastic_contrast` | a known `Stochastic` node regimen's level; it against a static plan |
   | `policy_mean`, `policy_contrast` | a node `Shift` or `ModifiedPolicy` with a fixed cap or none, on a continuous-node design; it against a static plan |
   | `msm_identity`, `msm_log`, `msm_logit` | every coefficient of a known working model with that link |

   A curve design's kind covers every horizon and cause. A **design** is `PanelDesign(nodes,
   levels, censoring, outcome)`: 1 to 3 treatment nodes; `levels` 2 or 3 (every node categorical
   on `{0, ..., L-1}`) or `"continuous"`; censoring `"none"` or `"declared"` (censoring columns
   are declared for every node or for none, `data.py:701-704`, and a declared column counts
   whether or not an event occurs, m8); outcome `"end"`, `"survival"` or `"competing"`. The grid:
   the 12 categorical end-of-study designs (1, 2 or 3 nodes by 2 or 3 levels by the two censoring
   patterns), the 16 categorical curve designs (2 or 3 nodes by 2 or 3 levels by the two censoring
   patterns, for each curve outcome) and 2 continuous end-of-study designs (1 node without
   censoring, 2 nodes with declared censoring): 30 designs. S-l2 fills the non-MSM kinds for both
   `LTMLE` families on every design, S-l3 the MSM kinds on the 28 categorical designs (and on the
   two continuous ones if `msm=` composes with a node policy; the step-3 probe decides, and a
   refusal joins 1.1's refused list).
4. A measured floor may lie below the default or above it, up to 40 when the top count fails (plan
   JK 5.2). Below a measured floor an estimate takes `few_cluster_estimand_plugin`.
5. **The unmeasured status.** An estimate of a floor-family fit whose key has no table entry (kind
   `None`, a design outside the grid, a kind 1.3 leaves unmeasured) takes the new parameter status
   `unmeasured_estimand_plugin` at every count below 40: its interval is shown on $t_{J-2}$ under
   the experimental label, exactly as `few_cluster_estimand_plugin`, and its status text says that
   no study measured the estimate below 40 clusters and names the reason class of 1.3. So is a
   derived estimate (3.1, M2).
6. Status texts, `floor_table()`, the bootstrap stamp and the support rows read the tables (3.1).
   Every clustered floor-family result records each estimate's own floor (`estimand_floors`, on
   analytic fits too, not only the bootstrap), and `summary()` prints it beside a labelled
   estimate. The three studies join `EXEMPT_STUDIES` (`_support_rows.py:7491`) with the reason the
   arm-mean studies carry (7533-7548): they set floors the t-tier rows read, and their reds are
   held.

### 1.3 What is not measured, and why

Each item takes `unmeasured_estimand_plugin` below 40 clusters (1.2 item 5), decided on statistical
merits, and the inference reference's Clusters section states the claim in the words given.

- **Learned-rule and optimal-rule values and their contrasts** (`ey_learned_rule`,
  `ate_learned_rule`, `ey_optimal_rule`, `ate_optimal_rule`; status set at `tmle.py:7023-7034`).
  The target is data-adaptive: it is the value of a rule the fit learns from the same $J$
  clusters, so its truth changes with each draw and with the rule learner. Its interval rests on
  van der Laan & Luedtke (2015) C3, a limiting rule, which the fit cannot check; the
  IID boundary study already reads 0.894 and 0.895 where C3 fails
  (`linear-remainder-audit.md:71`, `learned-rule-cvtmle-boundary`), and the optimal-rule value is
  non-regular at exceptional laws. Plan A 2.1's cluster-as-unit argument is written for a fixed
  parameter; for a data-adaptive one it needs that limiting-rule condition at the cluster level,
  which no source writes. Missing theory blocks this claim, so cells on S-l1's laws, all
  non-exceptional, would certify a different claim from the one the label makes. Claim: "a
  data-adaptive rule value: no floor is measured below 40 clusters (the limiting-rule condition
  is not established for clusters)". The known-regime and natural-course values of the same fit
  are fixed parameters and are measured (S-l1).
- **Policies with a data-tuned cap or a fitted policy** (a `DoseQuantile` or `SupportBoundary`
  cap, a `FittedPolicy`, a trimmed ratio `ratio_trim=`), point or longitudinal. The cap, policy or
  trimming is estimated from the sample, so the target is data-adaptive, with the same missing
  cluster-level condition. Claim: "a data-adaptive policy: no floor is measured below 40
  clusters".
- **Treatments with four or more arms.** A three-arm floor does not bound four arms: the
  smallest arm's share, which carries the cluster effect into an arm mean in full, falls with the
  arm count, so S-l1's three-arm law gives no bound beyond three. Claim: "measured for two and
  three arms only".
- **Panel designs outside the grid**: 4 or more treatment nodes, 4 or more levels, nodes with
  different level sets, a held treatment, a mixed node, a continuous-node design other than the
  two of 1.2 item 3, or a repeated (non-absorbing) outcome. The design key is read from the data
  (`panel_design`, 3.1), and the grid's measurements bound only what they measured: cumulative
  inverse weights grow with nodes and levels, and part (k) found arm means failing at the default,
  so the default is not a safe extrapolation. Claim: "outside the measured designs (1 to 3 nodes,
  2 or 3 levels at every node or the two measured continuous designs, censoring declared at every
  node or none, an end-of-study, survival or competing-risk outcome)".
- **`LTMLE` contrasts between two non-static regimens** (rule against rule, rule against a
  stochastic regimen). Every measured contrast kind has a static side, which is what makes the
  `with_components` composition read one level the study also gates; a contrast of two non-static
  levels has no measured side. Claim: "a contrast of two non-static regimens is not measured".
- **Derived estimates** (`result.contrast(...)` on a clustered floor-family fit, 3.1): any smooth
  function of reported estimates. Marginal coverage of the inputs does not bound a combination's
  (a difference can cancel a cluster effect, a ratio can skew it, plan JK 2), and the function is
  a callable the code cannot match to a reported kind. Claim: "a contrast built after the fit is
  labelled below 40 clusters; read the reported estimate for a measured interval".

Unchanged: every fit outside the six floor families (SDR, the longitudinal IPSI estimator,
structural fits, repeated splits, AIPTW, C-TMLE, a stacked fit with a narrower fixed truncation
bound) already reads the default floor for the whole fit (`point_floor_family`,
`longitudinal_floor_family`, 284-356); that is a fit-level claim of plan A, not an estimate of a
floor-family fit, and part (l) does not change it.

### 1.4 Out of scope

X54 part (h) (adaptive learners) and F28 (below 4 clusters); new theory, including the
cluster-level limiting-rule condition of 1.3. The shipped contrast and arm-mean floors are **in
scope as transfer checks**: S-l1 gates the point ATE and arm means and S-l2 the measured `LTMLE`
design's contrast and arm means on the new laws, and a confirmed failure raises them (5.4). A
shipped floor never falls in this row.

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
| risk-ratio tilt, shift, modified policy | the mean under a declared randomized or modified policy | the policy-ratio weighted residual plus the plug-in curve (density ratio for a continuous treatment) | yes, under positivity of the policy | product (75; the point policy is its one-node case) |
| known-regime and natural-course values of a learned-rule fit | $E[Y^{g^*}]$, $E[Y]$ | as the regime row, fold-averaged | yes | product (68, 70) |
| three-arm means and contrasts | per arm | per arm | yes | product (64) |
| stratum estimate | the kind's estimand within $S = s$ | the kind's curve times $1(S=s)/P(S=s)$, minus the share term | yes for $P(S=s) > 0$ | the kind's |
| static plan, rule, stochastic regimen (`LTMLE`) | $E[Y^{d}]$ and differences, per horizon and cause | the sequential-regression curve of each regimen | yes under positivity; rules and densities are known | sum over nodes of products (75) |
| node policy (`LTMLE`) | the mean under a node shift or modified policy | the density-ratio weighted sequential curve | yes | sum over nodes of products (75) |
| `LTMLE` MSM | $\beta$ of a known working model over regimens (and horizons) | $M^{-1}$ times the design-weighted sum of the regimen curves | yes | product (74) |
| learned and optimal rule values (not measured, 1.3) | the value of a rule learned from the sample | fold-average curve (van der Laan & Luedtke 2015, Theorem 6) | only under C3 (a limiting rule); non-regular at exceptional laws | C3 and the fold-average product (71) |

**Linear-remainder verdict.** No measured kind has the linear-remainder form of
`guide/linear-remainder-audit.md`. TMLE and `LTMLE` fit no reduced regression on an estimated
index, so every measured kind has a product (second-order) remainder, and the ratios, links and
the stratum share add only quadratic delta-method terms. `DRTMLE` is the one estimator whose
remainder is linear in one nuisance's error (audit row 53, which covers multi-arm and strata), and
its floor family is the declared-mechanism one (`point_floor_family`, `_inference_status.py:325-330`),
where that term vanishes; `rr`, `or`, `ey_obs`, `par`, `paf`, its projections, three-arm and
stratum estimates are smooth functions of its arm means, so their remainders inherit the vanishing
term. An estimated-mechanism `DRTMLE` stays outside every family, so this row adds no non-H1 cell.

**Non-smooth targets.** The ratios need their means inside $(0, 1)$, and every law keeps every
gated mean, risk and incidence in $[0.2, 0.8]$ (a design test, 4; for the panel law see 5.2). The
rule indicator and stochastic densities are known functions of the observed history. The one
non-regular target is the optimal-rule value, which 1.3 leaves unmeasured.

**What the label can key on.** A floor holds for a family, an estimate kind and, for `LTMLE`, a
panel design: all three are read from the fit's configuration and data before any learner. A
law is not a key. The share law of S-l1 differs from the registered laws by a cluster-level
covariate that moves both the treated share and the outcome level, and nothing the fit observes
says whether a covariate's between-cluster variation travels with the cluster effect. So a
transfer red on a new law cannot be confined to that law: its consequence is family-wide (5.4).
The one route to a narrower key is a data feature the fit can read, such as a covariate constant
within every cluster; the confirmation's row-level arm (5.1) tests whether the shortfall needs
one, and only then does the row propose such an axis to the coordinator (9).

**No learner is a key** (X129, Eric 2026-11-29, `guide/decisions.md`: the library does not
track nuisance learners). No floor, status or qualifier this row adds names a learner class, a
learner family or a learner's settings. The study learners of 5 (the package `GLM`, the declared
known mechanisms, the `GLM` classifier of the ratio route) are the estimator-isolating
parametric arm that X129 keeps for validating an estimator; they certify the estimator at those
counts, not the learner, and a fit with any other learner reads the same floor. The one learner
read on these fits stays the existing few-cluster regime gate (`adaptive_nuisance`, X54 (h)),
which X129 keeps as an estimator condition without its default-library exception (Eric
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
  - `POINT_ESTIMAND_KINDS`, `LONGITUDINAL_ESTIMAND_KINDS` (frozensets of the kind names of 1.2).
  - `PanelDesign` (frozen dataclass: `nodes: int`, `levels: int | Literal["continuous"]`,
    `censoring: Literal["none", "declared"]`, `outcome: Literal["end", "survival",
    "competing"]`; its docstring states that censoring is the declared columns, not the realized
    events) and `MEASURED_DESIGNS` (the 30 grid designs).
  - `POINT_ESTIMAND_FLOORS: Mapping[tuple[str, str], int]` and
    `LONGITUDINAL_ESTIMAND_FLOORS: Mapping[tuple[str, PanelDesign, str], int]`, with an entry for
    **every measured key, including one whose floor equals the default** (so a lookup of a
    measured key never falls through; test 2). PR 1 holds the shipped entries of 1.2 item 1.
  - `UNMEASURED_ESTIMAND_STATUS = "unmeasured_estimand_plugin"`, added to `PARAMETER_STATUSES`
    (1390) with its status record beside the two at 940-1030; `precedent_status` ranks it with
    `few_cluster_estimand_plugin`.
  - `estimand_interval_floor(family, kind, *, design=None, longitudinal) -> tuple[int,
    InferenceStatus]` replaces the `arm_mean: bool` signature (381-414): the entry and
    `few_cluster_estimand_plugin` when the key is present; `FEW_CLUSTER_THRESHOLD` and
    `unmeasured_estimand_plugin` when the family is a floor family and the key is absent (kind
    `None` included); the default floor and `few_cluster_estimand_plugin` for `family=None`
    (whose fit status already applies). The fit's status is read at the family floor first
    (`cluster.py:751-815` keeps that), and a registry test asserts every entry is at least the
    family floor.
  - `MEASURED_CONTRASTS` (225-244) and the status records: the reason names the tables, the
    unmeasured status and the three new studies beside the arm-mean ones. `floor_table()`
    (417-455) prints each family's contrast floor and "per-estimate floors:
    POINT_ESTIMAND_FLOORS and LONGITUDINAL_ESTIMAND_FLOORS; an estimate without an entry, 40
    (docs/technical-reference/inference.md, Clusters)"; each estimate's own floor is on the
    result (1.2 item 6).
  - `MEASURED_LONGITUDINAL_DESIGNS`, `ARM_MEAN_INTERVAL_FLOORS`, `ARM_MEAN_POINT_ESTIMANDS` are
    removed and their callers updated (no compatibility aliases, CLAUDE.md).
- **`src/cleverly/estimators/tmle.py`.** `point_estimand_kind(name, *, arms, msm_link, regime,
  stratum)` (new, beside the status hook) implements 1.2 item 2 from the name's stem, the
  treatment's arm count, the working model's link (read at 7985), the regime type of an
  `ey_regime` name, and whether the name carries a stratum; any other name gives `None`
  (multi-arm with four or more arms, learned and optimal values, tuned caps). `estimand_status`
  (7023-7034) reads `estimand_interval_floor(family, point_estimand_kind(...))`; the ATE keeps the
  fit status. The bootstrap's `estimand_floors` (4019-4027) and the analytic result record every
  reported name's floor.
- **`src/cleverly/longitudinal/estimator.py`.**
  - `panel_design(data) -> PanelDesign | None` replaces `measured_design` (5245-5280): `levels` is
    $L$ when every node is categorical with observed values inside $\{0, \dots, L-1\}$ and some
    node observes $L-1$ (so a node held at 0 on a binary design keeps $L = 2$), `"continuous"` for
    one or two continuous nodes, and `None` for a held treatment, a mixed node, $L$ outside
    $\{2, 3\}$, more than 3 nodes, or a repeated outcome; censoring is `"declared"` when
    `data.censoring_names` is non-empty, whatever `has_censoring` (`data.py:2392-2394`) says.
  - `regimen_kind(regimen, design) -> Literal["always", "never", "static", "rule", "stochastic",
    "policy"] | None` replaces `_static_arm` (5282-5292): `"always"` and `"never"` for a
    `Regimen` at the design's top level or 0 at every node, `"static"` for any other `Regimen`,
    `"rule"` for a `DynamicRegimen` declared `rule_kind="known"` whose nodes are constants or
    rules, `"stochastic"` for one with a known `Stochastic` node, `"policy"` for a node `Shift` or
    `ModifiedPolicy` with a fixed cap or none, `None` otherwise (tuned caps, fitted policies,
    trimmed ratios).
  - `_estimates` (4975-5220): `general` and `arm_general` (5038-5060) become a per-estimate status
    read from `LONGITUDINAL_ESTIMAND_FLOORS[(family, design, kind)]`, the level's kind from its
    `regimen_kind` (`arm_mean_always_never`, `arm_mean_static`, `rule_mean`, `stochastic_mean`,
    `policy_mean`) and the contrast's from its pair (`contrast_always_never` for always against
    never; `contrast_static`, `rule_contrast`, `stochastic_contrast` or `policy_contrast` for a
    pair with one static side; `None` for two non-static regimens). The curve case reads the same table under its curve design, so the
    `not data.reports_curve` guard (5048) goes. `floors[name]` (5136-5139) records every floor.
    The replay call (12449-12479) passes the design in place of `measured_design`.
  - **The contrast composition.** Today an unmeasured contrast also takes the statuses of its two
    levels (5185-5187), and only the measured contrast reads its levels at the family floor
    (5175-5184). With per-kind floors a contrast's floor can lie below its levels' (a cluster
    effect partly cancels), so every contrast with a kind reads its two levels at **its own**
    floor, as the measured branch does now, and keeps the levels' non-floor statuses (constant
    node, out of range) through `precedent_status`. A contrast with no kind takes the unmeasured
    status. `measured_contrast` (5221-5243) is removed.
  - `_msm_estimates` (5658-5708): the coefficient status reads `msm_<link>` on the fit's design.
  - `_policy_estimates` (5295) is unreachable with clusters (the policy-weighted refusal, 556);
    no change.
- **Derived estimates (M2).** `TMLEResult.contrast` (`estimators/base.py:961`) and the `LTMLE`
  result's `contrast` (`estimator.py:2483-2545`), and the ratio helper they share, apply
  `unmeasured_estimand_status` with floor 40 and `unmeasured_estimand_plugin` to the derived
  estimate when the result is a clustered floor-family fit, after `inference_status`
  (`results.py:133-157`) takes its inputs' statuses; `precedent_status` keeps the more restrictive.
  The result records its floor family at fit time for this. `CausalStudy.contrast`
  (`study.py:371`) delegates and needs no change; continuous-time results are outside the
  families.
- **`src/cleverly/inference/cluster.py:751-815`.** `unmeasured_estimand_status` gains `status=`
  (the parameter status to set below the floor). **`inference/results.py:1544-1650`.** Docstring
  of `estimand_floors`. **Status readers.** `sensitivity/marginal.py:556` (which *refuses* the
  marginal bound for `few_cluster_estimand_plugin`), `assessment.py:6921`,
  `cluster_jackknife.py:600-615` and `is_labelled` (plots) treat `unmeasured_estimand_plugin` as
  they treat `few_cluster_estimand_plugin` (test 9). A new floor changes which estimates
  `marginal_bounds` answers; section 6 says so.
- **`src/cleverly/_support.py`, `_support_rows.py`.** `interval_floor` (529-543) stays the fit
  floor. The t-tier support rows that read `ARM_MEAN_INTERVAL_FLOORS` read the tables; the
  `EXEMPT_STUDIES` entries of 1.2 item 6.

### 3.2 Studies (cleverly-tmle, declared before their runs)

- **`tests/studies/few_cluster_floor.py`.** `arm_mean_floor` (1968) generalizes to
  `kind_floor(cells, *, family, kind, anchor, contrast_floor, ladder, owner, prefix,
  clause_one_laws, lost)`: the same rule (the smallest ladder count, at least the contrast floor,
  from which every count passes for every estimate of the kind, every configuration and law; a red
  at or above the anchor raises it; a red at 39 gives 40; never chance; the same owners loop).
  `clause_one_laws` becomes a per-kind mapping. `arm_mean_floor` becomes a call of it with
  `kind="arm_mean"`, and a test pins that the committed S-k and S-k2 floors are reproduced.
  `estimand_floor` (1753-1771) reads the tables by kind and design. `transfer_floor(cells, *,
  shipped, ...)` gives `max(shipped, kind_floor(...))` for a transfer key (5.4).
  `key_pass_probability(pilot_cells, R)` (M4): the product over a key's cells at or above its
  predicted floor of the plug-in G1 and G2 pass probabilities.
- **`tests/studies/clustered_unequal_laws.py`.** Keywords on `informative_mean` and
  `draw_informative`, all defaulting to the registered values so every committed draw is
  unchanged (a pin test): the cluster covariate coefficients `share_propensity`, `share_outcome`
  and `share_modifier` (0); `design="bernoulli" | "complete"`; `arms=2 | 3`; `treatment="binary" |
  "dose"`; the strata columns `S_row` and `S_cluster`. Exact truths for every gated estimate of
  5.1.
- **`tests/studies/clustered_panel_laws.py`** (new): the panel law of 5.2 with exact truths for
  every regimen, horizon, cause and working model of the grid, and **`PanelKnownMechanism(design,
  role)`** (M6): the generating treatment and censoring probabilities with the design passed
  explicitly (nodes, levels, censoring), `classes_ = range(levels)` per node, and the columns it
  reads named, never inferred from the design width.
- **`tests/studies/few_cluster_point_estimands.py`** (+ `_properties.py`), **`few_cluster_
  longitudinal_designs.py`** (+ `_properties.py`), **`few_cluster_longitudinal_msm.py`** (+
  `_properties.py`): `StudyRecord`s, pilots writing `pilot-*.csv` as the arm-mean studies do, new
  slugs and named seed streams (`stream_seed(STUDY, ...)`, with a `confirm` stream for 5.1's
  confirmation), `--shard` support for all three, `DIFFERENTIAL_BUDGET`,
  `SYNTHETIC_MODULES`/`UNCOMMITTED_MODULES` registration, tier entries in `tests/tiers.py` within
  `tests/ci-budget.json`, and areas in `tests/docs_map.py`. Every study fit runs with one BLAS
  thread (the timings of 5.2 and 5.3 assume it).
- **`tests/studies/evidence/red_cells.py:730`.** The `X54-estimand-floor` keys gain the three
  slugs; `X54-cluster-floor` gains S-l1's transfer cells (5.5).

## 4. Tests (fast tier)

Each check names the component that can vanish at the truth and the witness or mutation that
catches it.

1. **Kind classification.** `point_estimand_kind` and `regimen_kind` on every name and regimen the
   probes produced (`probe_scope.txt`, `probe_ltmle_stochastic.txt`), each mapped to its 1.2 kind
   or to `None`. Witnesses: `att[1 vs 0]` on three arms reads `None`; `ey[0]` on three arms reads
   `arms3_mean` and on four arms `None`; `ate[S=0]` reads `stratum_ate`; `first` (top level at node
   1, then 0) on the cross-fitted measured design reads `arm_mean_static`, never
   `arm_mean_always_never` (B2). Mutations: classifying by stem alone (so `att[...]` reads `att`),
   or `first` as always (so it reads entry 9), each fail.
2. **No silent fallback** (m4). One constructed clustered fit per (family, design) at a count
   $c$ at or above the family floor; on that fit, every kind's entry is patched to $c$ and then
   $c + 1$, and the estimate reads the fit's status and then `few_cluster_estimand_plugin`; a
   lookup that falls back to a default ignores the patch and fails. For an entry equal to the
   family floor, the estimate one count below reads `few_cluster_plugin` (the fit status). A key
   without an entry reads `unmeasured_estimand_plugin` at 39 and the fit status at 40. The same
   pair runs on the bootstrap stamp (`cluster_floor` names the entry, `results.py:1645`) and on
   the analytic `estimand_floors`.
3. **Design key.** `panel_design` on one panel per factor value, and: declared censoring with
   events and declared censoring without any event both read `"declared"`; no declared columns
   reads `"none"`; a binary 2-node panel whose second node is observed only at 0 keeps `levels=2`;
   a one-node panel observed only at 0 reads `None`. Mutations that ignore levels, read
   `has_censoring` in place of the declared columns, or ignore the outcome type each make a fit
   read another design's entry and fail.
4. **Contrast composition.** A rule-against-never contrast whose kind floor is below the rule
   mean's floor, at a count between them, keeps the fit status while the rule mean is labelled.
   Mutation: restoring the level-status precedence (5185-5187) labels it and fails. A constant-node
   level still passes its status to the contrast (witness on a constructed constant node). A
   rule-against-rule contrast reads `unmeasured_estimand_plugin`.
5. **MSM link.** A logit working model reads `msm_logit` and an identity one `msm_identity`, on a
   fit where the two entries differ; mutation ignoring the link fails.
6. **Registry.** Every entry is at least its family's contrast floor and at most 40; every
   computed composition of 1.1 maps to a kind with an entry once its study registers, or to a
   1.3 item; no key names a refused composition; every kind of 1.2 has an owner study.
7. **No floor falls in PR 1** (M3). The pre-PR rule is frozen in the test (`_inference_status.py:
   381-414`, `estimator.py:5038-5060`, `5131-5133`, `5175-5187`, `tmle.py:7023-7034`,
   `results.py:133-157`). On a grid (each family; every point name of 1.1; `LTMLE` designs at 1
   to 3 nodes, 2 and 3 levels, continuous nodes, declared censoring with and without events,
   end, survival and competing outcomes; regimens never, always, first, middle, rule, stochastic;
   counts on both sides of every floor; a derived log ratio), the test computes every estimate's
   floor and status under both rules and asserts the new floor is never below the old one, and the
   two are equal except a declared list, each with its reason: (a) an estimate with no entry, old
   default, new 40 under `unmeasured_estimand_plugin` (1.3); (b) a derived estimate, the same; (c)
   a one-node panel with declared censoring and no event, old measured design (1, False), new
   (1, 2, declared, end), unmeasured until S-l2 registers (m8); (d) a one-node panel observed at
   one level, old measured design, new `None`. `first` on the cross-fitted measured design is the
   witness: its floor moves from 20 to 40, never to 9 (B2).
8. **Derived estimates** (M2). On a fold-evaluated fit at 8 clusters, where `ey0` and `ey1` read
   `influence_curve` (floor 8),
   `result.contrast(lambda x: np.log(x[0] / x[1]), ["ey1", "ey0"], scale="ratio")` reads
   `unmeasured_estimand_plugin`, and at 40 the ordinary status; a cross-fitted `LTMLE` arm-mean
   ratio at 12 likewise. Mutation: inheriting only the inputs' statuses leaves it unlabelled and
   fails.
9. **Status readers.** Parametrized over the readers of 3.1: each treats
   `unmeasured_estimand_plugin` as `few_cluster_estimand_plugin` (the marginal bound refuses, the
   jackknife does not withhold, the assessment prints its sentence, `is_labelled` is true).
   Mutation: a reader that tests equality with `few_cluster_estimand_plugin` only fails.
10. **Laws.** Each new law's truths against a Monte Carlo of $4 \times 10^6$ rows within 4 MC
    standard errors (point laws: ATT, ATC, the MSM and projection coefficients, the regime,
    IPSI, tilt and shift means, the three-arm means, the stratum estimands; panel law: every
    regimen, horizon and cause of the grid, and the working models). Nonzero witnesses: on the
    share law $|\mathrm{ATT} - \mathrm{ATC}| \ge 0.02$ (from the $0.8\,aV$ term; m2 found 0.0034
    without it), so a swapped truth key fails by more than 10 bias SEs at $R = 6{,}000$; dropping
    $V$ from the truth's propensity moves the ATT truth by at least 0.01; on the
    complete-randomization law $\mathrm{ATT} = \mathrm{ATE}$ exactly and a Bernoulli draw breaks the
    fold-evaluated admission (the refusal fires); on the survival and competing laws, a mutation
    that shares one latent across event nodes moves the risk at the last horizon by more than 6 MC
    SEs. Range checks per outcome type (M7): every gated mean, risk and incidence, of every
    regimen, horizon and cause, lies in $[0.2, 0.8]$ (`hazard_range.txt`: 0.217 to 0.703 for the
    declared hazards; `end_range.txt`: 0.407 to 0.776). Registered draws of
    `clustered_unequal_laws` and `clustered_longitudinal_laws` are reproduced bit for bit at the
    default keywords.
11. **Known panel mechanism** (M6). `PanelKnownMechanism` against the generating probabilities on
    every design, node and level (three-level multinomial included), and for censoring, to
    `1e-12`. Mutation: swapping two columns of the same width (`L_2` and `A_1` on a two-node
    design) fails.
12. **Scale reading.** The study reads every estimate on its inference scale (`log_psi` against
    the log truth for `rr`, `or`, `paf`, `arms3_rr`, `arms3_or`, `log_crr_projection`). A
    constructed estimate covered on the raw scale and not on the log scale catches a reader that
    compares `psi`.
13. **Study design tests** (`tests/unit/test_few_cluster_point_estimands_design.py` and two
    longitudinal ones): R per key from the committed pilot tables by the M4 rule (5.0), predicted
    reds and floors, each key's pass probability and the expected number of keys raised by chance,
    `clause_one_laws` per kind from the pilot ratios, the terminal clause-1 rule (5.0), control
    power under both clauses computed with `control_pass_probability` (m1), the primary rule, the
    budget projection, ladders and laws, and the declared readings. `kind_floor` and
    `transfer_floor` on constructed summaries: the four cases of plan JK 3.2 (a red at 10 gives 15,
    reds at 10 and 20 give 30, a red at 39 gives 40, reds only below 8 give 8) per kind, a kind
    whose estimates fail at different counts takes the highest, a transfer key never falls below
    its shipped entry, and the anchor-cap mutation fails.
14. **Reference composition** (m7). On 20 smoke draws per design, the contrasts against `always`
    that S-l2 composes from the `reference="never"` fit (the levels' estimates through
    `with_components`, as `_estimates` composes them) equal the package's `reference="always"`
    rows to `1e-12` in estimate, SE and interval.
15. **Post-run.** Each table entry equals `kind_floor` or `transfer_floor` recomputed from the
    committed rows; every red is owned (5.5); any other red raises.

## 5. Studies

### 5.0 Common rules

- **Cell rule** (unchanged): `few_cluster_rule(shown_only=True)`: G1, all-draw coverage with
  withheld and lost draws counted as misses, exact 99% lower end at least 0.90; G2, standardized
  bias equivalent within 0.25 SD. Control: clause 1, the paired IID-to-cluster SE ratio's 99% upper
  end below 0.80; clause 2, the positive's shown-only SE-ratio upper end at most 1.20. Arms per
  gated estimate: `t_reference` (positive) and `iid_t_control` (control), with the reported
  `normal_reference` and `t_j_minus_1_reference`. A cell whose lost fits exceed its failure bound
  (0.01) reads red in every role and takes a below-floor reading.
- **Which laws gate clause 1** (the part (k) IID control rule, extended per kind): before the
  property run, the design test reads each kind's pilot paired ratio on each law. A law gates
  clause 1 for a kind when the ratio is at most 0.70 at every pilot count; otherwise clause 1 is
  reported there and a red failing only it reads `control unpowered by law`. Clause 2 and the
  two-shown-draws condition gate on every law. Every kind must have at least one licensed law of
  each size type (equal, unequal), except the fold-evaluated family, which refuses every estimand
  at unequal total mass (`tmle.py:916-920`) and so has equal laws only (M8 (a)). If a kind has
  none, the law's latent rises by the declared step (5.1, 5.2) and that kind's pilot repeats,
  recorded in `diag/`. **Terminal rule** (M8 (b)), declared before the pilot: after the last
  declared step (S-l1: two steps; S-l2: one), clause 1 is reported only for that kind on that
  size type, its reds read `control unpowered by law`, and the docs state that the kind's floor
  rests on its positives and clause 2.
- **Positives gate on every law** the fit reads (a floor must hold where the dependence is weak).
- **Sizing** (M4). A key's floor is raised by any red at or above it, so with many cells per key a
  calibrated interval can raise it by chance: at all-draw coverage 0.92 a cell passes G1 and G2
  (bias 0.1 SD) with 0.9977 at R = 6,000, and a key of 180 cells passes all of them with 0.660
  (`key_power.txt`). The R of a key's cells is the smallest of 4,000, 6,000, 8,000, 10,000, ...
  (steps of 2,000, no cap) at which `key_pass_probability` over its cells at or above the predicted
  floor, at their pilot coverage and bias, reaches 0.95. At 0.92 that is 8,000 for 180 cells
  (0.981) and 10,000 for 400 (0.998). Cells the pilot puts below 0.92 are the deciding cells; the
  design test lists them with their own pass probability. A study's R is the largest of its keys';
  the design test reports the expected number of keys raised by chance at that R. Budgets below
  are planning figures at R = 10,000, re-projected from the pilot.
- **Primaries** at 3,000 replications, `failure_bound=0.01`, no comparator (no pinned R package
  cross-fits with cluster sums; `docs/development/method-benchmarking.md`). Rule per study: the
  first listed cell whose pilot plug-in G1 pass probability at 3,000 reaches 0.90. A primary red
  below its kind's floor is held by `X54-estimand-floor`; one at or above it is a defect suspect.
- **Policy** `reporting`, declared before any run. Pilots: 400 draws per cell on the `pilot`
  stream, at the counts named per study, before the declaration; a pilot cell's figures feed the
  design test only. Pilot per-draw CSVs are kept in `diag/` and summarized by script, never
  printed (m3).

### 5.1 S-l1: `few-cluster-point-estimands`

- **Confirmation first** (B1, its own early step, `diag/l-confirm/`, on the `confirm` stream,
  disjoint from the pilot and property streams; declared here, before any run). Cells:
  in-sample and stacked `TMLE`, each with the known and the estimated mechanism; the ATE, `ey0`,
  `ey1` and ATT from one fit per draw; `equal10_share` and `unequal_share` as declared below (with
  the $0.8\,aV$ term); 6, 8, 10, 12, 15 and 20 clusters; **3,000 disjoint draws per cell**
  (`guide/studies.md`, "Coverage readings"). Diagnosis on the same draws: (i) the oracle curve,
  the cluster sums of the efficient influence curve at the true $\bar Q$, $g$ and $\psi$, read on
  $t_{J-2}$: if it covers and the package's interval does not, the shortfall is estimation
  (in-sample overfit of the outcome fit at about 100 rows), else it is the reference
  distribution of the cluster sums; (ii) the package's SE against the oracle SE and the
  empirical SD; (iii) stacked against in-sample on the same draws; (iv) at 10 clusters only, the
  law with $V$ drawn per row (same marginal) in place of per cluster, which tells whether the
  shortfall needs a covariate constant within clusters (2, "What the label can key on"). The law
  is never weakened to make a cell pass (`guide/studies.md`). Reading: **confirmed** when a cell of
  the ATE at a count at or above its family floor (6), or of `ey0` or `ey1` at or above its
  arm-mean floor (10), fails G1 at 3,000 draws. A confirmed result goes to the coordinator at once
  with the diagnosis; a defect found (for example the oracle covering and the package SE below
  the oracle SE beyond the empirical SD's error) is fixed before anything else, in its own PR. The
  confirmation sets no floor: S-l1's registered transfer cells do (5.4). About 0.8 CPU-h (144,000
  fits at 0.012 to 0.025 s) plus the diagnosis, **declared 2 CPU-h**, one process.
- **Fits per draw** (1.1), each configuration on each binary law: the plain fit with
  `estimands=("ey0", "ey1", "ate", "att", "atc", "rr", "or", "ey_obs", "par", "paf")` (ATT and
  ATC dropped for `DRTMLE`; `rr` and `or` for fold-evaluated); one fit per link with
  `msm=MSM(design=(1, a, W1, a·W1), design_kind="known", link=...)` (the row covariate keeps the
  model from being saturated); a regime fit with `interventions=[Static(1), Static(0),
  Rule(1{W1 > 0}, rule_kind="known"), Stochastic(q, density_kind="known")]`, $q(1 \mid W) =
  \mathrm{expit}(0.5 W_1)$; an IPSI fit `incremental=[Incremental(2.0), Incremental(0.5)]` at
  `g_bounds="auto"`; a tilt fit `policies=[RiskRatioTilt(2.0)]`; projection fits on the difference
  and ratio scales, `EffectModification(Linear(["W1"]), Modifiers(["W1"]), scale)`; a learned-rule
  fit, `LearnedRule(loss="plug_in")` beside `Static(1)` and `NaturalCourse()` (its known-regime and
  natural-course values gated, its learned values reported, 1.3); a stratified fit on `S_row =
  1{W1 > 0}`, and on the share laws a second on `S_cluster = 1{V > 0}`, each with the plain fit's
  estimands. On the three-arm laws, the plain multi-arm fit (multinomial treatment learner;
  `DRTMLE` with the three-arm declared mechanism). On the dose laws, a `Shift(0.5, cap=None)` fit
  with the package's density-ratio route (`ratio="classifier"`, GLM classifier), estimated
  mechanism only. `DRTMLE` runs the plain, stratified and projection fits (it refuses the rest).
  The step-3 probe confirms each composition with clusters before the declaration; a refusal
  joins 1.1's refused list and its cells drop.
- **Configurations**: in-sample `TMLE` (known, estimated at `"auto"`), stacked `TMLE` (known,
  estimated at `"auto"`, and the five-covariate known and estimated configurations on the unequal
  laws, as part (k)), fold-evaluated `TMLE` (known, estimated; equal-size laws only, and ATT and
  ATC on `equal10_crd` only, the one law that admits them), declared-mechanism foldwise `DRTMLE`
  (`DRTMLE_G_BOUNDS`). Fits are `few_cluster_floor_tmle.point_result`'s.
- **Transfer checks** (B1). The ATE, `ey0` and `ey1` of every configuration are gated on every new
  law (`equal10_share`, `unequal_share`, `equal10_crd`), at every count of the family's ladder, as
  S-l2 does for the measured `LTMLE` design. Their keys are the family's ATE floor and its
  `arm_mean` entry, read by `transfer_floor` (5.4). Each kind's evidence table shows the ATE cell
  of the same law and count beside each kind cell, and a kind floor above its family's ATE floor
  on a law is narrated as the kind's only where the ATE cell at that law and count passes;
  otherwise the page attributes the shortfall to the family on that law.
- **Laws** (declared before the pilot). The ATE laws `equal10`, `unequal_informative`, the
  arm-mean laws `equal10_arms`, `unequal_arms` (part (k)), and:
  - `equal10_share` and `unequal_share`: the latent coefficients of `equal10_arms` ($c = -4$,
    $m = 8$, so both arms and the contrast carry the cluster latent) with the size terms of the
    base law, plus a cluster-level observed covariate $V_j \sim N(0, 1)$ entering the propensity
    logit with 0.8 and the outcome logit with $0.5 V + 0.8\,aV$. The fit reads $(W_1, W_2, V)$;
    the known configuration declares the propensity with $V$. $V$ makes the treated share vary
    across clusters and correlate with the cluster's outcome level, which is what separates the
    ATT's cluster sums from the ATE's; the $aV$ term makes ATT and ATC differ (test 10).
  - `equal10_crd`: `equal10_arms` with treatment assigned by complete randomization of 5 of the 10
    rows in each cluster, propensity 0.5 declared known. Every cluster holds 5 treated and 5
    control rows, so the fold-evaluated fit admits ATT and ATC (`probe_crd.py`), and there
    ATT = ATE in truth.
  - `equal10_share3` and `unequal_share3`: the share law with a three-arm treatment, multinomial
    logits $(0, 0.3W_1 + 0.4V, 0.6W_2 + 0.8V)$, the outcome logit's treatment terms per arm
    ($0.5$, $0.8$) with the latent coefficients $m_a = (0, 4, 8)$, every arm share in
    $[0.2, 0.5]$ (design test).
  - `equal10_dose` and `unequal_dose`: the share law with a continuous treatment
    $A \mid W, V \sim N(0.3W_1 + 0.6W_2 + 0.8V, 1)$ and outcome logit terms $0.4A + 0.3\,AV$ in
    place of the binary ones.
  - Truths exact: each mean is a sum over $N$ with row weights of a logistic-normal integral over
    the outcome index given the propensity index (both linear in jointly normal variables), by
    1-D or 2-D Gauss-Hermite; regime, IPSI, tilt and shift means integrate the policy's
    treatment law the same way; MSM and projection coefficients solve the population normal
    equations on a Gauss-Hermite grid in $W_1$ (Newton steps for the log and logit links);
    stratum estimands restrict the same integrals to $S = s$.
- **Why the share law, from the pilot** (`diag/l-pilot/`, 800 to 1,000 draws per cell, **on the
  share law without the $0.8\,aV$ term**, m2; the step-3 pilot repeats on the declared law before
  the declaration). With the part (k) coefficients $c = 3$, $m = 0$ plus $V$, the contrasts'
  latent cancels: the ATT and ATC controls' paired ratios read 0.76 to 0.96 (stacked estimated 0.85
  to 0.96, upper ends to 1.03), so clause 1 could not be licensed. With $c = -4$, $m = 8$ they read
  0.42 to 0.60 (upper ends at most 0.65). Coverage on that law, in-sample known: ATT 0.862 (J6),
  0.905 (J10); ATC 0.881, 0.914; `rr` 0.945, 0.968; `or` 0.935, 0.971. Stacked estimated: ATT
  0.905, 0.928; ATC 0.895, 0.932; `rr` 0.971, 0.978; `or` 0.962, 0.979. Review 1 read the in-sample
  known ATE at 0.909 and the ATT at 0.895 on the same 1,000 draws at 10 clusters (stacked
  estimated: 0.935 and 0.922), and at 15 clusters 0.930 and 0.935: the in-sample shortfall is the
  family's on this law, which is why the transfer checks and the confirmation exist. None of these
  readings is narrated before the confirmation's 3,000 draws. Stacked ATC at 6 clusters reads SE
  ratio 1.121 [1.006, 1.249]; `control_pass_probability` with the pilot SDs rescaled to 6,000
  draws gives 0.978 for both clauses (review C9), so no red is predicted there; the design test
  computes every predicted red (m1). Latent steps for 5.0's licensing rule: $|c|$ and $m$ up by 1,
  twice at most.
- **Ladders**: in-sample and stacked 6 to 10, 15, 20, 30, 39 (both contrast floors are 6); fold-
  evaluated and `DRTMLE` 8 to 10, 15, 20, 30, 39. If a transfer key raises a family floor, the
  counts below the new floor stay in the study as below-floor readings.
- **Floors**: `kind_floor` per (family, kind), over every configuration and law of that family
  that computes the kind; `transfer_floor` for the ATE and `arm_mean` keys. Configurations within
  a family share the floor, as for the contrast.
- **Primary**: the first of stacked estimated ATT on `unequal_share` at 10, 20 and 39 clusters
  whose pilot G1 pass probability at 3,000 reaches 0.90 (the m2-pilot's 0.928 at 10 gives 0.998;
  the declared-law pilot decides).
- **Budget** (`budget_rev2.py`) from the committed per-fit costs (`pilot-timing.csv`, CPU s per
  plain fit: in-sample 0.012, stacked 0.025, fold-evaluated 0.027, `DRTMLE` 0.77), every other fit
  of a family priced at its plain fit and a dose fit at 4 times (the pilot measures each, m9), at
  R = 10,000: in-sample 50 CPU-h, stacked 145, fold-evaluated 28, `DRTMLE` 449 (7 counts by 7
  binary laws by 4 fits, plus the three-arm laws), the cluster-level stratified fits about 40.
  Property phase about 710, pilot 17, confirmation 2, primary 3. **Declared 750 CPU-h**; the smoke
  and pilot re-project it, and a projection above 940 (1.25 times) returns to the row thread.

### 5.2 S-l2: `few-cluster-longitudinal-designs`

- **Law** (`clustered_panel_laws`, declared before the pilot). Baseline $W_1, W_2 \sim N(0,1)$.
  At node $k = 1, \dots, K$: a binary covariate $L_k \sim \mathrm{Bern}\{\mathrm{expit}(-0.3 +
  0.5W_1 + 0.6\,a_{k-1}/(\ell-1))\}$ for $k \ge 2$, and $L_1 \equiv 0$ (n4); the treatment $A_k$
  on $\{0, \dots, \ell-1\}$ with known probabilities $\propto \exp\{(j - (\ell-1)/2)(0.4W_2 +
  0.5L_k)\}$ for level $j$; on the continuous designs $A_k \sim N(0.4W_2 + 0.5L_k, 1)$, and
  $a_k/(\ell-1)$ below reads $a_k$; under declared censoring, $C_k \sim
  \mathrm{Bern}\{\mathrm{expit}(-2.5 + 0.3W_1 + 0.3L_k)\}$ after $A_k$, monotone. End-of-study
  outcome: $p = \mathrm{expit}(-0.4 + 0.4W_1 + 0.3W_2 + \sum_k 0.5\,a_k/(\ell-1) + 0.4L_K)$,
  redrawn as $p + \delta u \min(p, 1-p)$ with $\delta = 0.95$ and $u$ the cluster's latent for the
  row's $A_1$ level (one independent latent per level per cluster; on the continuous designs, per
  sign of $A_1$; the scaled latent of `clustered_longitudinal_laws`, $u = sv$, $s$ Rademacher,
  $v \sim U[0.5, 1]$). Survival (M7): a hazard $h_k = \mathrm{expit}(b_k + 0.4W_1 + 0.3W_2 -
  0.4\,a_k/(\ell-1) + 0.3L_k)$ with $b_1 = 0.2$ and $b_k = -1.5$ for $k \ge 2$, each perturbed by
  its own independent latent per node and $A_1$ level. Competing: the same all-cause hazard and a
  cause share $\pi_k = \mathrm{expit}(0.15 + 0.3W_1 - 0.3\,a_k/(\ell-1))$ perturbed by a further
  independent latent. Every risk and cause incidence of every regimen and horizon lies in
  $[0.217, 0.703]$ and every end-of-study mean in $[0.407, 0.776]$ (`hazard_range.txt`,
  `end_range.txt`, $2 \times 10^6$ draws), where rev 1's intercept $-2$ gave risks of 0.09 to 0.13
  at the first horizon (review C8). Sizes `equal40` and `unequal40` (10 to 70, independent of the
  rows), as S-b and S-k2.
- **Exact truths.** $E[u] = 0$ and the latents are independent of each other and of every
  variable before the node they perturb, so each regimen's risk, being a sum of products of one
  perturbed factor per node, has expectation equal to the unperturbed value (the argument of
  `clustered_longitudinal_laws` lines 30-38, extended to one latent per node: a node-1 latent
  selects the node-2 risk set, but no later variable reads it, so the products factor). Truths by
  enumeration over $(L_2, \dots, L_K)$ and two-dimensional Gauss-Hermite in $(W_1, W_2)$, with a
  Gauss-Hermite node per continuous treatment; the one-node rule $1\{W_1 > 0\}$ by half-line
  quadrature. Test 10 pins them against Monte Carlo, with the shared-latent mutation as the witness
  that the independence matters.
- **Mechanisms** (M5, M6). Two configurations, gated together as the point families' are (a count
  passes only when both do, `_support.py:1150-1152`): the known mechanism
  (`clustered_panel_laws.PanelKnownMechanism`, declared parametric as S-b's) and the estimated one
  (the package `GLM`, binomial or multinomial by node, for treatment and censoring; on the
  continuous designs the density-ratio route of 5.1). An estimated fit costs 1.0 to 1.2 times a
  known one (`time_rev2_one_thread.txt`, `time_rev2_threads.txt`); 1.15 is used below.
- **Regimens** per design: static plans `never` (level 0 at every node), `always` (the top level
  at every node), for binary designs with $K \ge 2$ `first` (top level at node 1, then 0), for
  three-level designs the middle constant level; the known rule (top level at node 1, then the top
  level at node $k$ if $L_k = 1$ and 0 otherwise; $1\{W_1 > 0\}$ at one node); the known
  stochastic regimen with $q_k(\text{top} \mid H_k) = \mathrm{expit}(0.4 + 0.8L_k)$ and level 0
  otherwise. On the continuous designs: `Shift(0.5, cap=None)` at every node and the static
  plan at dose 0 at every node (`never`). **One fit per draw**, `reference="never"` (m7: the level fits do not read
  `reference=`, review C11 found the second fit's common rows equal to 0.0 in estimate and SE).
  The contrasts against `always` are composed from that fit's levels as `_estimates` composes them,
  and test 14 checks the composition against the package's `reference="always"` rows.
- **Kinds read**: every kind of 1.2 item 3 except the MSM ones, on every design. On each family's
  already measured design, (1, 2, none, end) for in-sample and (2, 2, declared, end) for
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
  `transfer_floor` on the measured designs.
- **What the pilot must show**: three-level, three-node designs follow `always` with probability
  about $(0.36)^3 \approx 0.05$, about 2 rows of 40 per cluster, so fits at few clusters may fail
  and withhold. The pilot measures the lost and withheld (`constant_node_plugin`) shares per design,
  kind and count (M7), and a design whose cells cannot be read at 39 clusters takes 40 (labelled
  below 40), which the docs state. That is a measurement, not a reason to drop the design.
- **Primary**: the first of cross-fitted rule against never on (2, 2, declared, end), `equal40`,
  known mechanism, at 10, 20 and 39 clusters whose pilot G1 pass probability at 3,000 reaches 0.90.
- **Budget** (`budget_rev2.py`): CPU s per fit at 10 clusters of 40 rows with one BLAS thread:
  cross-fitted end-of-study, two nodes, three regimens 0.071 to 0.077 and in-sample 0.038
  (`time_l.py`, `time_rev2_one_thread.txt`), flat in $J$ (`time_rev2_threads.txt` at 4, 10 and 39
  clusters); per node and regimen about 0.012 s cross-fitted and 0.0063 in sample. The 30 designs
  hold about 334 node-regimen units (rev 1's 252, one stochastic regimen per design, the
  continuous designs at three times the rate); with both mechanisms that is 8.6 s per draw
  cross-fitted and 4.5 s in sample; times 19 (17) counts, 2 size laws and R = 10,000: 910 and 430
  CPU-h. Pilot (7 counts at 400 draws) about 20, primary 2. **Declared 1,360 CPU-h**, re-projected
  from the smoke and pilot, returning above 1,700.

### 5.3 S-l3: `few-cluster-longitudinal-msm`

- **Law, mechanisms, fits and ladders**: S-l2's, on its own seed streams, on the 28 categorical
  designs (and the two continuous ones if the step-3 probe finds `msm=` composes with a node
  policy).
- **Working model**: over the regimens of S-l2's fit, known design $(1, s, r, q, W_1 s)$, $s$ the
  mean level of a static plan divided by $\ell - 1$ (so `middle` reads 0.5 and `never` 0, n3; 0 for
  the rule and the stochastic regimen), $r$ the rule indicator, $q$ the stochastic-regimen
  indicator; curve designs add the horizon $t$. One fit per link (identity, log, logit), each
  without `reference=` (`estimator.py:5972`): each link's targeting solves its own score, so the
  links cannot share a fit. Truths: the population normal equations with $E[Y^d \mid W_1]$ from
  S-l2's truth machinery, Newton steps for the log and logit links.
- **Kinds**: `msm_identity`, `msm_log`, `msm_logit`, one floor per (family, design, link) over
  every coefficient.
- **Primary**: the first of cross-fitted `msm_identity` coefficient on $s$ on (2, 2, declared,
  end), `equal40`, known mechanism, at 10, 20 and 39 clusters, by 5.0's rule.
- **Size.** The full cross of three links by 28 designs by two families by two mechanisms
  (decided, review open question 1): each link is its own fit, each design its own claim, and the
  roadmap's acceptance needs every count from the contrast floor; no design of equal merit with
  fewer cells was found, and the equal-merit saving is S-l2's single reference fit (m7).
- **Budget** (`budget_rev2.py`; m9): an MSM fit measured at the plain fit's cost with one BLAS
  thread (cross-fitted 0.059 s against 0.077 for the plain fit over the same three regimens,
  in-sample 0.038 against 0.038, `time_rev2_one_thread.txt`; rev 1's 0.21 s from `msm1.py` does not
  reproduce, and with multithreaded BLAS both fits read about 0.19 s), flat across 4, 10 and 39 clusters (`time_rev2_threads.txt`). Priced at the
  plain rates, three links, both mechanisms and 316 categorical units: 24.5 s per draw
  cross-fitted and 12.8 s in sample; times the ladders, 2 size laws and R = 10,000: 2,580 and
  1,210 CPU-h. Pilot about 60. **Declared 3,860 CPU-h**, re-projected from the smoke and pilot,
  returning above 4,830.

### 5.4 Declared consequences (fixed before the runs)

| study | outcome | ships | docs |
| --- | --- | --- | --- |
| confirmation (5.1) | confirmed, no defect | nothing by itself; the coordinator is told at once, and S-l1 runs and registers before any `LTMLE` study | the confirmation's README in `diag/l-confirm/` |
| confirmation | a defect found | fix it in its own PR first; the confirmation reruns on the fix | per the fix |
| S-l1 | a transfer red of the ATE at or above the family's shipped floor, no defect found | the family's `CLUSTER_INTERVAL_FLOORS` entry becomes $\max(\text{shipped}, F)$ for **every fit of the family** (the label cannot key on the law, 2), which raises the fit-level floor and, by the registry rule, every entry of the family below it | `few-cluster-floor-tmle` or `few-cluster-floor-stacked`'s page notes the second law; inference Clusters; F28 |
| S-l1 | a transfer red of `ey0` or `ey1` at or above the shipped `arm_mean` entry, no defect found | the family's `arm_mean` entry becomes $\max(\text{shipped}, F)$ | the arm-mean page notes the second law; F28 |
| S-l2 | a transfer red on a measured design at or above the shipped entry, no defect found | the entry becomes $\max(\text{shipped}, F)$; for `contrast_always_never` that is the family's fit floor, family-wide as for S-l1 | S-b's or S-k2's page; F28 |
| S-l1, S-l2, S-l3 | `kind_floor` gives $F$ for a key | the table entry $F$, whether below, equal to or above the default | the inference floor tables; the study's evidence page; F28's table where $F$ is above the default |
| any | a red at or above the default, no defect found | the entry is the raised $F$, or 40 when 39 is red | the page and F28 state the measured failure |
| any | a design or kind whose cells lose more than the failure bound at 39 | entry 40 | the docs name it as labelled below 40 clusters |
| any | a defect found | fix it, redeclare and rerun the affected cells only | per the fix |

### 5.5 Red readings and owners

`X54-estimand-floor` holds the reds of the three studies below each key's floor, under its
readings (`below floor (availability)`, `below floor (finite-sample)`, `control power`), a red
control failing only clause 1 on an unlicensed law at any count (`control unpowered by law`), and
a primary red below its floor. `X54-cluster-floor` holds S-l1's and S-l2's transfer reds of a
family's measured contrast below its (possibly raised) fit floor. The owner rows and prose in
`docs/roadmap.md` (616-617, 493-531) and `red_cells.py:730` gain the slugs, declared in the
declaration commit. Any other red at or above a floor is a defect suspect, never chance
(`kind_floor` has no chance reading; M4's sizing is what keeps chance raises rare). The cells stay
red as a standing record and gate no release.

### 5.6 Where the runs go

By `guide/studies.md` "Where a study runs", re-estimated in each brief from the smoke's measured
rate. Cloud runners have about 4 cores, so about 4 CPU-h per wall hour.

- **Confirmation** (2 CPU-h): one process, local or one cloud runner, first.
- **S-l1** (750 CPU-h): twelve shards (`DRTMLE` by law, eight; everything else, four), about 60
  CPU-h and 16 h each; three waves on four runners, about 50 h, or one wave on twelve if the
  coordinator agrees, about 17 h. Cloud.
- **S-l2** (1,360 CPU-h): sixteen shards by family, mechanism and design group, about 85 CPU-h and
  22 h each; two waves on eight runners, about 46 h. The local rate measured for queue item 63
  (about 16 CPU-h per hour) gives about 85 h plus the queue. Cloud.
- **S-l3** (3,860 CPU-h): forty shards of about 24 h each; eight concurrent runners, five waves,
  about 5 days; local about 10 days plus the queue. Cloud.
- No R phase in any of them.

## 6. Plots and assessment

This row adds no estimator, engine, target or option. It changes which estimates carry
`few_cluster_estimand_plugin`, adds `unmeasured_estimand_plugin`, labels derived estimates on
clustered floor-family fits, and changes the floor a summary names.

- **Read the status**: `summary()` and the printed tables (which now print a labelled estimate's
  floor); the forest and estimate plots' experimental marker (through `is_labelled`);
  `assessment.py:6921`'s unavailable sentence for a labelled estimate;
  `sensitivity/marginal.py:556`, which **refuses** the marginal bound for a labelled estimate, so
  a new floor changes which estimates `marginal_bounds` answers, in both directions;
  `cluster_jackknife.py:611`, which excludes it from the withholding statuses; the bootstrap
  summary's `cluster_floor` (`results.py:1627-1645`). Each reads the status or the stamped floor,
  not the tables; test 9 makes each treat the new status as the old one, and test 2 extends the
  existing `few_cluster_estimand_plugin` tests with one estimate of each new kind on each side of
  its floor.
- **Read the interval**: refutation, validation and sensitivity operations read the interval,
  which is shown with or without the label; no value changes.
- **Capability sweep.** The clustered few-cluster kinds `floor_mixed_tmle` and `floor_mixed_ltmle`
  (`_capability_sweep_support.py:1793-1810`, `3662-3666`), read by
  `test_capability_row_sweep.py:169-176` and `test_plotting_result_matrix.py:520-524`, gain one
  estimate of a new kind on each side of its floor and one unmeasured estimate. The other kinds
  that fit these estimates with clusters (`msm`, `longitudinal_msm`, the competing and categorical
  kinds) keep their expectations, which their fast tests re-read after PR 1.
  `test_cross_fitted_longitudinal_msm.py:897-903` asserts `few_cluster_estimand_plugin` on the
  MSM at 19 clusters: after PR 1 it reads `unmeasured_estimand_plugin`, and it reads the fit
  status if S-l3 registers a floor at or below 19; each PR updates it.

## 7. Docs

- `docs/technical-reference/inference.md`: the status table rows (321-322) and a row for
  `unmeasured_estimand_plugin`; Clusters (625-680): the floor table becomes the two tables, one
  row per family and kind for point fits and a design grid table per `LTMLE` family and kind (or
  a linked generated table if it outgrows a page; the docs build reads it), what a kind covers,
  the design definition (declared censoring), the claims of 1.3, the derived-estimate rule in
  place of "A contrast built after the fit ...", and the transfer consequence if one fires.
- `docs/user-guide/inference.md:190-200` and `302-305`, `docs/user-guide/data-design.md`,
  `docs/user-guide/longitudinal.md` (floor sentences; link the reference, do not copy the table).
- `docs/technical-reference/point-treatment-tmle.md`, `cv-tmle.md:588, 612` (fold-evaluated ATT and
  ATC on equal treated counts), `longitudinal-tmle.md:2772-2843`, the `DRTMLE` page (`rr`, `or`),
  `scope-and-refusals.md:152` ("lower or higher for their arm means").
- New evidence pages `method-evidence/few-cluster-point-estimands.md`,
  `few-cluster-longitudinal-designs.md`, `few-cluster-longitudinal-msm.md`; their validation-grid
  rows; `evidence.md`; `method-evidence/red-cells.md`; the two arm-mean pages (the tables replace
  `ARM_MEAN_INTERVAL_FLOORS`; S-l1's and S-l2's transfer readings);
  `few-cluster-floor-tmle.md:1563`, `few-cluster-floor-stacked.md` and
  `few-cluster-floor-cross-fitted-ltmle.md:399` (the names, and a transfer note if one fires).
- `tests/canonical/few_cluster_arm_means{,_ltmle}/README.md:16` and `regenerate.py:11` (the
  table names).
- Tests that name the removed symbols or the status (m6): `test_longitudinal_mixed_node.py:550`
  (the registry naming `measured_design`), `test_cluster_interval_floors.py:115`,
  `test_cluster_status.py:679-748`, `test_few_cluster_floor_design.py:1323-1859`,
  `test_few_cluster_reference.py:767`, `test_support_review_fixes.py:20, 156`,
  `test_inference_status_registry.py`, `test_longitudinal_cluster_status.py`,
  `tests/e2e/test_ltmle_multivalue.py:205`; PR 1 runs `git grep` for the three removed names,
  `measured_design`, `measured_contrast` and both statuses over `src`, `tests` and `docs`, and
  updates every hit.
- `docs/roadmap.md`: X54 row (l)'s request becomes "cells for the estimates of the floor families
  below 40 clusters", and it is deleted when S-l3 registers (it narrows as S-l1 and S-l2 register);
  X54 keeps part (h), so it stays in the roadmap; its default-library exception is removed by X129, not this row. The 1.3 items without theory join F28's prose as
  named gaps (the cluster-level limiting-rule condition). The owner rows and prose (616-617,
  493-531); F28's floor prose (2540-2556) and measured-limit table gain the raised floors;
  `roadmap-delivered.md` gains (l).
- Notebooks: check `docs/examples/cross-fitting.ipynb`, `discharge-to-readmission.ipynb`,
  `learner-choice.ipynb` against the new floors and the derived-estimate rule; an edit waits for
  the release thread's go-ahead.
- Prose ledger and `python -m tests.docs_impact` per CLAUDE.md; `nox -s docs`.

## 8. Order of work and PRs

1. Plan review, remediation, repeat until clean.
2. **The confirmation (5.1), first**, with its diagnosis; the result and the diagnosis go to the
   coordinator at once. A defect it finds is fixed in its own PR before step 3.
3. Implementation on the row branch: the tables, kinds, design key, `unmeasured_estimand_plugin`,
   the derived-estimate rule and the per-estimate floors on the result, with only the shipped
   entries (tests 1 to 9, including the PR-1 equivalence test 7); the probes of every composition
   1.1 marks "probe in step 3".
4. **PR 1**: the package change of step 3. It lowers no floor (test 7) and labels every unmeasured
   estimate below 40, which is the honest label until the studies register.
5. S-l1: `kind_floor` and `transfer_floor` with the S-k and S-k2 reproduction test, the point laws
   and their pins (test 10), the module, pilots on the declared law, design tests; design review,
   remediation; smoke; declaration; run; **PR 2**: S-l1 registered with its entries and any
   transfer raise, docs, post-run tests. It goes ahead of the `LTMLE` studies because it may move
   a shipped label.
6. S-l2 and S-l3: the panel law, `PanelKnownMechanism` (test 11), the two modules, pilots
   (lost and withheld shares, MSM timing by family and count), design tests, reference
   composition (test 14); design review, remediation; smoke; **PR 3**: the modules, declarations
   and pilots, no floor change, so S-l3's long run proceeds from a commit on main.
7. Implementation review of the code so far, remediation.
8. Runner briefs and runs (S-l2 first; S-l3 in waves).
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
