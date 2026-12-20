# X151-F5 in 0.2.12: re-select the arm-leverage multiplier on the calibrated SE

Rev 4.1, 2026-12-20

Plan only. No library code changes here, and no study draws beyond the cheap re-reads in `probes/`.

This is **step 5** of the X151-F18 plan (`../../F18/plan.md`, section 5, and section 6, "Interaction
with the 0.2.12 F5 multiplier replacement"). F18 adds a calibrated variance propensity (R1s). F18's
rule is: **F5's 0.2.12 selection runs on the calibrated SE, and never tunes on the uncalibrated
SE.** This plan selects the multiplier and its labels on that SE, and folds in every over-width red
and every F5-owned follow-up that X151 parked for 0.2.12.

Inputs (provenance):

- Library: cleverly-tmle `claude/x151-f18-calibrated-g` at `8e45c131`, which sets
  `PROPENSITY_CALIBRATION_MIN_TREATED = 20` (D-F18-2).
- Plans: main at `42c11ee3`.
- D-F18-2 records: plans branches `claude/x151-f18-d1-out-0` (`b49b1822`) and
  `claude/x151-f18-d1-out-1` (`bb684010`), under `rows/X151/fixes/F18/d1/out/`. Results:
  `../../F18/d1/results.md`.
- F5's own plan: `../plan.md` (6b.2 to 6b.5, 6b.7 item 3), the registered run
  (`../registered/result/`), D6 (`../d6/result/result.md`) and D7 (`../d7/result/result.md`).
- Progress notes: `../../../progress.md` ("0.2.12 F5 follow-ups", the Q3 note, and Eric's 12-13
  15:53Z and 22:43Z answers).
- The study standard: `guide/studies.md`, "Sizing" (lines 248-258).

Every number marked **(exploratory)** comes from `probes/` in this folder. The probes fit nothing:
they re-read the D-F18-2 dev and held records. Dev records select later in this plan, so a dev
number is a design input here, not evidence for the claim. The held block has also been read
(section 6.4); no grid, bar or rule in this plan was chosen on a held number.

## 1. What the multiplier is today

An inverse-propensity arm estimate takes:

- the variance factor m = 1 + (2 + b + κ·[clustered, treatment varies within clusters]) / c_fac;
- a Student t reference at min(F1 cluster df, c_lab − 1);
- the label `sparse_arm_plugin` when c_lab is below its floor.

The constants (`src/cleverly/_inference_status.py`):

| constant | value | line | selected by |
| --- | --- | --- | --- |
| b, `ARM_LEVERAGE_ALLOWANCE` | 0.0 | 189 | D5 (plans `83106aa1`) |
| κ, `CLUSTER_ARM_ALLOWANCE` | 2.4207 = (z² + 1)/2 | 205 | D6 (plans `71d1882a`) |
| `CLUSTER_ARM_TRANSFER` | False (constant κ, the "bracket") | 210 | D6 |
| F, `ARM_SUPPORT_FLOOR` | 20 | 223 | D5 |
| F_is, `ARM_SUPPORT_FLOOR_IN_SAMPLE` | 160 | 230 | D5 (rungs 20, 40, 80 failed) |
| F_att, `ATT_ARM_FLOOR` | 24 | 240 | D7 |
| k_min, `PROPENSITY_CALIBRATION_MIN_TREATED` | 20 | 248 | D-F18-2, provisional until this step |

The factor is `LeverageCorrection.multiplier` (`src/cleverly/inference/influence.py:1497`). The
clustered term is `cluster_arm_allowance` (`src/cleverly/estimators/_arm_leverage.py:101-138`),
added at `_arm_leverage.py:423`. c_fac is the variance-share count (Σh²)²/Σh⁴ of the arm weights
(the cluster-level count vs_cl on a clustered fit). c_lab is the row count. For a contrast both
are the minimum over its arms. `CLUSTER_ARM_LABEL` (line 216) is off.

On the F18 branch both counts already read the **calibrated** variance propensity
(`_arm_leverage.py:300-306`: `variance.mean` when calibration is on). So "a count that reads
calibrated weights" is already shipped by F18. This plan does not add it; it re-selects the
constants that sit on top of it.

The shipped interval has three shapes, which `probes/parity.py` rebuilds from (psi, `se_ic`, m, df)
on 16,440 records to below 1e-8: range-logit for an unclustered mean; correlated MOVER for an
unclustered difference (the arms take the difference's multiplier and df, the correlation comes
from the three raw variances); the identity t for the ATT and for every clustered estimate.

## 2. Inventory: every over-width and F5-owned item

The ledger `CLAIMS["X151-F5"]` (`tests/studies/evidence/red_cells.py:1202`) holds **540 red keys**
on the F18 branch. By study and family (read with the library's own `red_cells.CLAIMS`):

| study | kind | keys | families carrying keys |
| --- | --- | --- | --- |
| few-cluster-arm-means | property | 313 | `tmle_stacked_estimated` 72, `tmle_stacked_known` 47, `tmle_in_sample_estimated` 47, `tmle_stacked_d5_estimated` 36, `tmle_in_sample_known` 36, `tmle_stacked_d5_known` 26, `drtmle_known` 21, `tmle_fold_evaluated_estimated` 19, `tmle_fold_evaluated_known` 9 |
| few-cluster-floor-stacked | property / truth | 85 / 1 | `stacked_estimated` 32, `stacked_known` 24, `stacked_d5_estimated` 18, `stacked_d5_known` 11 |
| few-cluster-point-estimands | property / truth | 62 / 1 | `tmle_stacked` 20, `tmle_in_sample` 19, `drtmle_known` 16, `tmle_fold_evaluated` 7; estimands include rr, or, paf, par, `arms3_*` and `stratum_*` |
| few-cluster-floor-tmle | property | 46 | the nine arm-means families on equal10 and unequal_informative |
| few-cluster-fold-variance | property / truth | 16 / 3 | `cluster_covariate` and `equal10` (v2, v5) deflated controls |
| case-control-known-prevalence | property | 3 | |
| case-control-known-prevalence-small | truth | 1 | |
| clustered-unequal-cvtmle | property | 2 | |
| stacked-mar-arm-indexed-cvtmle | property | 2 | |
| ctmle-oat-per-arm-parametric | property (also `ACCEPTED_BY_EXCEPTION`, `red_cells.py:203-216`) | 1 | |
| learner-assessment-point, learner-assessment-reassignment | truth | 1, 1 | |
| canonical-stratified-drtmle | paired | 1 | |
| adaptive-iptw-pairing | accounting | 1 | |

The table below gives each item, its evidence, its mechanism and where it is handled. "Selection"
means this study's candidates must move it. "Regen" means its verdict is re-read in step 7's
library-wide regeneration, with no selection of its own. "Small fix" means a separate change in the
same 0.2.12 PR. "Route" means F5 cannot clear it (S-6 rule, below) and it goes to its owner with the
record.

**Which reds F5 can clear.** For each over-width red, step 5b computes F5's share of the SE from the
red's own record: √m − 1 on the reading, against the excess of the reading's 99% upper end over its
clause. A red whose F5 share is below its excess cannot clear by any multiplier, so it is routed,
not claimed as "Selection".

**A Regen or Selection key still red after step 7.** Every key of `CLAIMS["X151-F5"]` stays owned
until step 7 reads it, including the 40 jackknife keys of I2 and the keys of I3, I14 and I15. After
the regeneration, the S-6 rule is applied again to each key still red, on the regenerated record:

- where F5's share of the SE exceeds the key's excess, the key is re-declared under X151-F5 with the
  new record's numbers, and its xfail or pin keeps the owner (section 8 item 7);
- where it does not, the key is routed to its study's owner with the record, and removed from
  `CLAIMS["X151-F5"]` in the same commit.

No key is left red without one of these two dispositions.

| # | item | evidence | mechanism | handled by |
| --- | --- | --- | --- | --- |
| I1 | Few-cluster over-width | `tests/canonical/few_cluster_floor_stacked/properties.csv`, `t_reference` positives: median SE ratio 1.34-1.52 (equal10) and 1.43-1.70 (unequal_informative) at J = 4-10; `stacked_d5_estimated` to 1.57-1.67 at J = 4-9; the `*_fixed_bounds` rows 1.80-2.48 (shown to 3.71 at J = 4; they hold no ledger key, but the regeneration moves them); 1.18-1.20 at J = 20; 1.09 at J = 39; shown coverage 0.96-0.99. Pre-F5 0.93-0.99 (progress 12-13 15:40Z). Property shards P0-P11: 1.21-1.42 at J ≤ 10 | κ = 2.42 was selected by D6 on ~100-cluster laws. At few clusters the reference already reads F1's t(K_eff − 2); κ/c_fac prices that small-count t term again. The refit of 25 draws a cell showed the multiplier is the whole jump (median ×1.70 at equal10 J = 8) | **Selection** (clustered shape and κ, block C) |
| I2 | Few-cluster controls and floor routes | 313 + 85 + 46 + 16 property keys; `iid_t_control`, `deflated_control`, `cluster_jackknife` candidates fail because the positive they are read against is over-wide | follows from I1. The 40 floor-stacked candidate keys (20 `cluster_jackknife`, 16 `reference_for_cluster_jackknife`, 4 pooled) read the jackknife's coverage gain over the reference (`few_cluster_floor.candidate_rule`, S7); block C does not fit the jackknife (5.3) | **Regen**, after I1 |
| I3 | Q3 package floors | `few_cluster_point_estimands/point-floors.csv` raises 62 keys (up to 30-40 clusters) on IID-control reds alone. Strict xfail `test_the_package_tables_are_the_floor_table` (`tests/unit/test_few_cluster_point_estimands_record.py:150`), pinned by `test_every_raise_over_the_package_tables_is_over_width` (:201) | follows from I1; positive SE ratio past the clause-2 ceiling 1.20 | **Regen**: re-derive the floor table; if no key is raised, remove the xfail and the pin; else re-declare the package floors |
| I4 | F5-owned strict xfails: **10** on the branch | `test_few_cluster_floor_design.py:1377, 1768, 2376`; `test_few_cluster_floor_stacked_design.py:289`; `test_few_cluster_arm_means_design.py:684`; `test_fold_training_floor.py:62`; `test_few_cluster_fold_variance_design.py:744, 771`; `test_few_cluster_point_estimands_record.py:150` (I3); `test_rm19_one_sided_increment_diagnostic.py:1318` (reads the regenerated `tests/canonical/drtmle/replicates.parquet`). Pins: `test_few_cluster_floor_design.py:1837`, `test_few_cluster_point_estimands_record.py:201` | each reason names a value moved by F5's widening (boundary SE-ratio SD 0.18, routes, the 3.63-SD witness). The two witness xfails (`arm_means_design.py:684`, `floor_stacked_design.py:289`) **fit live**: `_se_over_sd()` reads under 3.0 today against the 3.63 their reasons cite | **5e** for the two live witnesses (they flip when the constants change, so 5e re-runs and re-declares them); **Regen** for the other eight (section 8 item 7) |
| I5 | Clustered-unequal-cvtmle | `cluster_robust_fold_evaluated_cluster_covariate` SE ratio 1.05-1.11 and its IID control (progress 12-13 16:40Z) | κ at moderate cluster counts | **Selection** (block C reading on its own clause), or Route if F5's share is below its excess |
| I6 | Case-control known prevalence, design II j2 | `case_control_design_ii_j2_{ate,ey1,rr}` SE ratio 1.039-1.048, 99% upper 1.071-1.083 over 1.07; prior record 1.00-1.01; empirical SE unchanged (progress 12-13 17:20Z) | heavy known design weights: c_fac reads vs on h = w/g, which F5's plan calls a conservative bound (`../plan.md` 6b.7 item 3, "Weighted fits"). The rise since the prior record (about 0.04) exceeds the excess (0.001-0.013) | **Selection** (weighted count C2, block H) |
| I7 | Learner assessment L1/ate (reassignment and point) | reassignment: SE ratio 1.041 → 1.135, coverage 0.958 → 0.986, n = 1000; point: 1.155, 99% to 1.231 past the 1.20 screen (progress 12-19 01:40Z) | heavy arm weights (Kish-small) on an unclustered law; the rise since the prior record (about 0.09) exceeds the excess. Whether the weight is a design weight or an extreme 1/ĝ is read in block H's timing smoke | **Selection** (block H) |
| I8 | Stacked-mar-arm-indexed-cvtmle, 2 cells | `l3_ate_low`, `l3_rr_low` learned nuisances, SE-ratio 99% upper 1.0714 / 1.0737 over 1.07; F5 raised SE 0.45%; coverage 0.957 / 0.961 (progress 12-13 07:10Z) | contrast factor reads the minimum count over arms. F5's whole share is 0.0048 on the ratio against an excess of 0.0014-0.0037, and C3 removes only part of it (a count about ×1.08 larger cuts m − 1 by about 7%, so the SE by about 0.03%) | **Route** unless block H's dev reading shows the candidate clearing it; read, not claimed |
| I9 | ctmle-oat kappa_cubic ATE | SE ratio 1.068, 99% 1.054-1.082 over 1.07; coverage 0.961 (`red_cells.py:203-216`) | same as I8, on a contrast | **Selection** (C3, block H) if 5b's share exceeds the excess; else keep the exception |
| I10 | Compositions that skip the correction and the label | `TMLE._leveraged` returns the report unchanged for regimes, policies, incremental, msm, effect_modification, treatment_observation, an intermediate value, a learned rule and a non-discrete treatment (`tmle.py:5090-5106`); the longitudinal engines never call `with_arm_leverage` | each ships a supported interval on a sparse arm with no correction and no label | **Small fix**, one decision per composition (section 2.1) |
| I11 | `median_bands` critical value | `multiplier.py:1693` standardizes the per-draw curves by `_band_std_error` (which carries √m); the single-draw path (:937) and the replicate path (:1671) use `_critical_std_error`. Review 1 ran it: at m = 1.5 on the per-draw estimates every band is 15.6% narrow (ratio 0.8442 = 1/√m up to the z floor). The same line ignores the `variance="switched"` branch of `_critical_std_error` (:1295-1316) | the band loses the multiplier **only when per-draw estimates carry a scaling `LeverageCorrection`**. No shipped path does at `8e45c131` (callers `tmle.py:5359`, `longitudinal/estimator.py:10987`, `longitudinal/structural.py:2725`, `study.py:4408` carry no leverage, and a point TMLE with `repeats > 1` builds no band). A latent wrong-result defect that turns live when any per-draw estimate takes leverage | **Small fix**, landing before or with I10 (section 8 item 1) |
| I12 | `replicate.py` `_plugin_variance` | `replicate.py:726`, used at :835. Review 1 ran it: `with_linearized(apply_leverage(est, LeverageCorrection(20, 20, 2)), rw)` gives `influence_variance / est.variance` = 1.2000 = m; `restamped.variance` is right | the diagnostic `influence_variance` carries m, against its docstring ("before any supplement"); it reaches users as `to_frame()["influence_curve_std_err"]` (`influence.py:2806`) and feeds `survival/result.py:851` | **Small fix** (section 8 item 3) |
| I13 | Stale C-TMLE derivative numbers and empty ledger keys | `src/cleverly/_support_rows.py:2921` prints "coverage 0.9263, SE ratio 0.9318"; `red_cells.py:471, 476, 509` hold empty keys `ctmle-derivative-coverage-draws`, `strata-boundary-mean`, `F4-calibration-draws` | stale text after the regeneration | **Small fix** |
| I14 | canonical-stratified-drtmle `stratified_both_correct/ate[V=2]` | paired calibration leg 0.0618 against 0.05 (progress 12-13 16:40Z); stale `MEASURED_LIMITS` in the few-cluster design | DRTMLE takes R1s (F18 D5), so this moves | **Regen**: compare with the prior record; small fix to the stale limits |
| I15 | adaptive-iptw-pairing hook agreement | accounting red, pending rerun L-A2R | AdaptiveIPTW keeps its own g (F18 D5) | **Regen** |
| I16 | Shared seed roots | `tests/unit/test_study_seed_roots.py` (`SHARED_ROOTS` at :183, `RunPin` at :86) | the regeneration reruns studies on their own seeds | **Small fix**: record `RunPin`s for the regenerated same-seed reruns; do not reseed (section 8) |
| I17 | Findings F15 (ATT near floor), F16 (steep tails), F17 (L0.01) | await Eric's acceptance | residual families below the floors | **Regen**: re-read under the final constants; not selected here |

### 2.1 The compositions that skip the correction (I10)

The rule (CLAUDE.md, "Scientific changes"): an unsupported composition is labelled or refused, never
given an approximation. A composition is **corrected** only where its clever covariate is an arm
indicator over a propensity, so the arm-mean derivation applies unchanged and a witness can show it.
Elsewhere it is **labelled**: the `sparse_arm_plugin` status, stamped when the smallest row count
among the arms its clever covariate divides by is under F (so a well-supported fit is unchanged),
with the reason text widened to say the correction is not derived for this estimand
(`NO_ARM_COUNT_REASON` is renamed and its callers updated, no alias).

| composition | what the clever covariate reads | decision | witness |
| --- | --- | --- | --- |
| regimes (static and dynamic, deterministic) | 1{A = d(W)} / g(d(W) ∣ W): an arm indicator | **corrected** for a regime mean (c_S and c_lab on the rows that follow the regime) and for a contrast of regimes that share no row on the fit (C3). **Labelled** for a contrast of regimes that share rows: C3 has no cross-term for covarying residual parts (4.3) | a static regime equal to arm 1 gives exactly the arm-mean factor and label; a dynamic regime on a sparse arm gives a factor that differs from both arms'; two static regimes give the ATE's factor; two dynamic regimes sharing most rows give a labelled contrast |
| learned rule | the indicator of a rule learned across folds | **labelled** (count: rows that follow the rule in the evaluation folds) | a sparse-arm fit labelled; a balanced fit not |
| policies (stochastic) | π(A ∣ W) / g(A ∣ W), not an indicator | **labelled** (count: arms with policy mass) | as above |
| incremental | the odds-shift ratio over every arm | **labelled** (count: every arm) | as above |
| msm | each arm weighted by its row of the design inverse | **labelled** (count: arms the design reads). The "contrast rule over the design's arms" is not derived: a coefficient's IC weights each arm by its design-inverse row, so a share-weighted count needs those weights | a sparse-arm MSM coefficient labelled; a mutation that skips it fails |
| effect_modification | projection coefficients, as msm | **labelled** | as msm |
| treatment_observation | arm weight divided by P(Δ_A = 1 ∣ W) | **labelled** (count: rows with A = a observed) | as above |
| intermediate value (controlled direct effect at Z = z) | arm weight divided by P(Z = z ∣ A, W) | **labelled** (count: rows with A = a and Z = z) | as above |
| non-discrete treatment | a density ratio; no arm, so no row count | **exempt**: the label's trigger and the factor's count are both arm row counts, which do not exist here. Documented as out of the correction's scope in `inference.md` | a docs test that the scope sentence names it |
| longitudinal engines | sequential regressions over discrete treatments, with arm row counts at every time; no `with_arm_leverage` call | **labelled** (card O-6, recommended option): the count is the smallest number of rows that follow the arm or regime history through any time. The correction is not derived for a sequential fluctuation, which is the MSM situation | a sparse-history LTMLE fit labelled at the time its count falls under F; a balanced fit not; a mutation that skips the engine fails |

The longitudinal row covers `LTMLE`, SDR and the longitudinal `IPSI` (implementation review 1, M5):
IPSI's count is the same Kish count of its final node's weighted clever covariate, the incremental
weights times w over the cumulative censoring mechanism. `ContinuousLongitudinalTMLE` is **exempt,
documented**: its clever covariate weights each unit at each grid time by 1/max(∏π · S_c(u−), δ),
which moves with the censoring survival inside a node, so no single count of a regime's rows is
defined. Its support rule already reads `experimental` where a regime has fewer than 49 followers
at risk at the last target time (`LONGITUDINAL_FOLLOWERS`). Witnesses: IPSI labelled below the floor
and not above it, and unlabelled when dropped from the engines; a test pins the continuous-time
exemption's sentence and its follower floor.

The longitudinal row is card O-6's; the table is written for its recommended option, and under the
other option the row reads "exempt, documented". The labels change verdicts only on sparse fits in
the studies of these compositions, the longitudinal studies included. Step 7's
regeneration reads them; none is selected here.

## 3. How R1s moves the multiplier's inputs

R1s changes both inputs of m. Medians over the dev block, raw (today's estimator) against k_min =
20 (**exploratory**, `probes/out/inputs.txt`):

| reading | c_fac raw → k20 | m raw → k20 | base SE k20/raw (10th / 50th / 90th pct) |
| --- | --- | --- | --- |
| scale_L0.0065_noid EY1 | 34.4 → 34.2 | 1.058 → 1.058 | 1.115 / 1.178 / 1.294 |
| scale_L0.0065_id EY1 | 30.5 → 30.4 | 1.145 → 1.145 | 1.114 / 1.177 / 1.286 |
| scale_IS EY1 (in sample) | 34.3 → 33.9 | 1.058 → 1.059 | 1.151 / 1.208 / 1.298 |
| L0.02_noid EY1 | 23.2 → 23.0 | 1.086 → 1.087 | 1.061 / 1.134 / 1.243 |
| L0.01_noid EY1 | 13.7 → 13.5 | 1.146 → 1.148 | 1.234 / 1.472 / 1.907 |
| IS_L0.02_noid EY1 (in sample) | 23.7 → 23.4 | 1.084 → 1.085 | 1.143 / 1.216 / 1.339 |
| S0.01_4 EY1 (steep tail) | 20.9 → 16.2 | 1.096 → 1.124 | 1.073 / 1.212 / 1.384 |
| SATT0.02_4 ATT | 27.4 → 22.5 | 1.073 → 1.089 | 1.046 / 1.148 / 1.303 |
| IS_S0.03_3 EY1 (in sample) | 37.6 → 28.7 | 1.053 → 1.070 | 1.013 / 1.098 / 1.201 |
| ct_equal100 ATT (control) | 9.2 → 9.1 | 1.217 → 1.219 | 0.858 / 0.958 / 1.014 |
| iid_equal100 EY1 (control) | 78.9 → 77.6 | 1.056 → 1.057 | 0.977 / 0.999 / 1.025 |

What this shows:

- **The base SE rises by 3-47% (median) on sparse arms.** That is the learner shrinkage and the
  auto-bound clip that F18 diagnosed. F5's docs say b covers "learner shrinkage of the propensity
  in the sparse stratum" (`_inference_status.py:184`). R1s now covers it in the base SE. A b, F or
  F_is tuned to cover the same shortfall in the factor counts it twice.
- **c moves little on the mixture laws, and falls 15-25% on steep tails and some in-sample cells**
  (S0.01_4, SATT*, IS_S0.03_3). Calibration pools the steep tail into level sets, whose rescaled
  weights are more concentrated. A lower c raises m and moves the label count c_lab too, so a
  fixed floor labels a different set of fits.
- **On the controls the base SE does not rise** (iid 1.00; ct 0.96). So the over-width of the
  controls is the multiplier's alone.

Consequences for each constant:

| constant | why it must be re-selected | exploratory reading at k20 (dev, R = 600 per cell) |
| --- | --- | --- |
| b | b's stated job (learner shrinkage) moved into the base SE | every b in {−1, −0.5, 0, 1} passes D-F18-2's bars on the sparse pool; lowest SE/SD at b = −1 is 0.943 (ATT30_0.8_noid ATE) (`probes/out/summ.txt`) |
| κ | D6 chose κ to lift the clustered stratum from about 0.94; R1s lifts the base SE on the same fits | with no clustered term the stratum (c_fac < 20 ≤ c_lab) reads 0.954 at b = 0 (99% lower 0.944, n 3,064), against 0.964 at κ = 2.42; at b = −1 with no term it fails (arm 0.9503, 99% lower 0.934; contrast 0.9479, 0.931) (`probes/out/bands.txt`, `out/sel2_160.txt`) |
| F | the near-floor bands it was set on now read higher | arm-mean band [20, 26.7) 0.966 (n 3,802), contrasts 0.965 (n 3,795), at b = 0 |
| F_is = 160 | it exists because in-sample g overfits a sparse arm (F18 plan section 6); R1s addresses that cause | in-sample fits with c_lab ≥ r, labels ignored: [20, 40) 0.955 (raw today 0.914, n 3,424), [40, 80) 0.956 (raw 0.936), [80, 160) 0.955 (raw 0.943). These read the subsample with c_lab ≥ r, which on a cell like scale_IS is a selected minority of draws, so they are conditional readings |
| F_att = 24 | D7 chose 24 because [20, 40) read 0.937 at 20 | pooled ATT, bar and witness cells: [20, 24) 0.951 (n 347), [24, 32) 0.951 (n 1,083) |
| k_min = 20 | chosen on today's multiplier (F18 step 4 says re-read it) | re-read after the selection (section 5.6 step 3) |

**Where F1's t binds.** "Binds" means the shipped df is F1's, below c_lab − 1. It does on 33-95% of
the fits in the sparse clustered cells (`probes/out/f1binds.txt`: L0.04_id 0.95, L0.03_id 0.69,
L-id and ATT30-id about 0.35; scale_L0.0065_id and iid_equal100 0). That is not where a
reference-aware term vanishes: it vanishes only where the reference df ≤ c_fac − 1, and c_fac is
often a third of c_lab. Review 1's re-read (`k1share.py`, in the review) finds the term zero on
3-7% of the L-law fits and 30-33% of the ATT30 fits; on binding L fits it keeps 10-22% of κ.

## 4. Candidate remedies

### 4.1 The allowance b, on the calibrated SE

Theory (`../plan.md` 6b.2, made exact for weights in 4.3): the fluctuation's residuals are shrunk
by their leverage, so the plug-in variance has relative bias −(2A − B), which is −1/c on an
unweighted fit. The factor 1/(1 − 2A + B), c/(c − 1) unweighted, removes that bias exactly: this
plan calls it **the unbiased level** (b = −1). The jackknife level (b = 0) is the jackknife and
HC3 **to first order** (1 + 2/c unweighted). At heavy weights it reads below both: at A = 0.41 the
b = 0 factor is 2.57, against 2.81 for the refit jackknife and 2.89 for HC3 (review 3). It stays
above the unbiased level, so validity does not depend on the gap, and "the jackknife level" in card
O-5 means it to first order. It adds about B, and covers the second-order term (the negative correlation of V̂
with |error| that D3 showed). b > 0 was an empirical allowance for learner shrinkage. R1s fixes the
variance's level on every level set and, by Cauchy-Schwarz across level sets, is exact with one
level set and conservative with more (F18 plan section 3). It does nothing about residual
shrinkage, so the leverage term is still needed. It does cover what b > 0 was for.

Grid: b ∈ {−1, −0.5, 0, 1}. b = −1 was short on D3 (hc2t, `../plan.md` 6b.2), but D3 had no level
calibration. b = 1 is the margin above the jackknife. Whether b is selected from the grid or fixed
at 0 is card O-5; this plan is written for its recommended option, b fixed at 0, with the other
values read and reported.

### 4.2 The clustered term

The cluster-summed variance has Satterthwaite df near its count (`../plan.md` 6b.3), so its t
penalty over z is about κ/c with κ = (z² + 1)/2. In this section c_fac is that Satterthwaite count:
today's c_fac (vs_cl) on an unweighted fit, and c_S of 4.3 on a weighted one (they agree at
w ≡ 1). The shipped reference is t(df_ref) with df_ref = min(F1 df, c_lab − 1) (capped at c_S − 1
on a weighted fit, 4.3), and it already carries a penalty of about κ/(df_ref + 1). The t term the
reference does not carry is therefore κ(1/c_fac − 1/(df_ref + 1))₊. That is the only derived form.
Its pieces are all on the S records (c_fac, c_lab and the shipped df), so it is read exactly on
block S, with no refit.

| id | term added to 2 + b in the numerator over c_fac | status | where it differs |
| --- | --- | --- | --- |
| K0, bracket | κ, whatever the reference | today (D6's choice); empirical | prices the reference's t a second time wherever df_ref is small |
| T, D6 transfer | κ(1 − c_fac/c_lab)₊ | D6 arm A1, except that c_lab is the library's label count where D6 read `row_factor_count`; the two differ on the ATT and ATC, so there T is not D6's A1 (implementation review 1, m4); takes the reference to be t(c_lab − 1) | ignores F1. **D6 rejected it** on the pre-R1s SE: A1's pooled contrast read 0.9414 and its arm mean 0.9401 (`../d6/result/result.md:12`); on ~100-cluster laws the needed term exceeded the t term. R1s has since raised the base SE, so it is re-read, not assumed |
| K1, reference-aware | κ(1 − c_fac/(df_ref + 1))₊ | **derived** | equals T where F1 sets no reference or does not bind; smaller where F1 binds |

κ size: {0, 1.21, 2.42} for K0 (κ = 0 is "no term", common to every shape), {2.42} for T, and
{1.21, 2.42} for K1. A K1 at κ ≠ 2.42 is no longer the derived term; it stays in the grid only as a
measured scale on it.

**Continuity at 40 clusters.** F1 sets a reference only below `FEW_CLUSTER_THRESHOLD` = 40
(`cluster.py:1603-1610`, `_inference_status.py:149`). Under K1 the reference and the variance
term trade the same penalty: at J = 39 the reference is about t(37) and the term about
κ(1/c_fac − 1/38); at J = 40 the reference is t(c_lab − 1) and the term κ(1/c_fac − 1/c_lab). With
q² ≈ z²(1 + κ/(df_ref + 1)), m·q² is about 1 + (2 + b + κ)/c_fac whatever df_ref is, so the
half-width is continuous to first order. That holds only where the K1 term is positive on both
sides of 40 (df_ref + 1 > c_fac at J = 39). Where it is zero, the width carries κ/(df_ref + 1), not
κ/c_fac, and does move with the reference. K0 and T jump with the reference: their width falls by
about κ/(2·38), some 3%, between 39 and 40 clusters. Block C's widths at J ∈ {36, 39, 40, 44} decide
it for every shape (5.3).

**The F1-only form.** A term that subtracts only F1's t, κ(1/c_fac − 1/(F1 df + 1))₊, keeps K0 where
F1 sets no reference. On S its verdicts are bracketed by K1 (its lower end) and by "K1 where F1
binds, K0 elsewhere" (its upper end). On the dev re-read the two ends give the same verdict on
every bar at κ = 2.42 and every b; at κ = 1.21 they differ only at b = −1, where the lower end fails
the contrast stratum (0.9499, 99% lower 0.934) (**exploratory**, `out/sel2_160.txt`, shapes `rt`
and `k1hi`). It is not derived and is not a candidate.

**K2 (the factor reads the row count where F1 sets a reference)** is not a candidate. It has no
derivation (its premise, that F1's CV3-type V3 carries the cluster-level leverage, is read from
pre-F5 SE ratios of 0.93-0.99), and it jumps at 40 clusters by up to √(1 + 4.42/c_fac) against
√(1 + 2/c_row), which makes the width non-monotone in K. Block C measures it, at κ = 2.42 and the
chosen b, only as an input to card O-2.

**The sparse-arm few-cluster witness.** K1 removes most of κ exactly where clusters are few, so a
sparse arm at few clusters is where K1 could under-cover. Block C adds a law with a sparse treated
arm (c_lab near F, treatment varying within clusters) at J ∈ {6, 10, 20}. It reads shown-fit
coverage on the arm mean and on the ATE, pooled per estimand over the three J, in the 5.5 form: a
candidate **fails only if** the one-sided 95% Clopper-Pearson upper bound of pooled coverage is below
0.94. Each J is also reported. It reads coverage only: at a small-df t reference the few-cluster
rule's own claim is coverage, and an SE ratio there reads the quantile as width (5.5). Its power
(exact binomial, `scipy.stats`) at the pooled n of about 1,200-1,800 supported dev fits is:

| pooled n | fails when the point is at most | P(fail), true 0.95 | 0.94 | 0.92 | 0.90 |
| --- | --- | --- | --- | --- | --- |
| 600 | 0.922 | 0.002 | 0.04 | 0.58 | 0.97 |
| 1,200 | 0.928 | 0.0004 | 0.04 | 0.84 | 1.00 |
| 1,800 | 0.930 | 0.0001 | 0.04 | 0.95 | 1.00 |

So a calibrated candidate fails it with probability under 0.001 per estimand. A candidate that
under-covers at 0.92 fails it with probability 0.84-0.95, and one at 0.90 almost surely. The 0.92
lower-end claim belongs to the registered run at N ≥ 2,000; a 600-draw dev block cannot show it,
and this form does not ask it to. The law is chosen so that at least half its J = 6 fits are
supported. If the smoke finds fewer, J = 6 runs 2,400 draws a block. A candidate that fails the
witness is not eligible (5.6).

### 4.3 The factor counts: derived forms in place of two conservative bounds

F5's plan (6b.7 item 3) chose two **conservative bounds** in place of derived counts. Both now show
up as over-width reds (I6, I8, I9). Both are replaced by one derived factor.

**Weighted fits (C2).** For an arm with clever covariate h and observation weights w, under a
one-parameter fluctuation (ε̂ = Σwhe/Σwh²), write S = Σwh², T = Σw²h², A = Σw³h⁴/(S·T) and
B = Σw²h⁴/S². Under homoskedastic residuals E[êᵢ²] = σ²(1 − 2wᵢhᵢ²/S + hᵢ²T/S²) exactly, so
E[HC0] = σ²(T/S²)(1 − 2A + B), while Var(ε̂) = σ²T/S². Hence:

- **the unbiased level** is 1/(1 − 2A + B), exact in expectation at any weights;
- the jackknife level (HC3, and the delete-one refit jackknife) multiplies HC0 by 1 + 2A to first
  order, about B above the unbiased level;
- dividing ê² by 1 − ℓᵢ (ℓᵢ = wᵢhᵢ²/S), the weighted HC2, multiplies HC0 by about 1 + A. It is
  unbiased only at w ≡ 1, so the plan does not use that name.

The factor is

m = (1 + (1 + b)·B) / (1 − 2A + B), plus the clustered term of 4.2.

b = −1 is the unbiased level, exactly. b = 0 is (1 + B)/(1 − 2A + B). On review 2's three n = 400
designs (`m2b.py`, exact trace expectations) that matches E[HC3]/E[HC0] within 0.0002 (1.0587,
1.0424, 1.0139) and the refit jackknife within 0.003 (1.0560, 1.0398, 1.0115), while 1 + 2/vs on
h (today's form with w ignored) and 1 + 2(2A − B) (the bias count in HC3 form) miss by 0.02-0.04. At
heavy weights (A = 0.36-0.41, `m2.py`) a first-order form fails: 1 + 2A − B read 1.47-1.53 against
a Monte Carlo truth of 1.91-2.15, while 1/(1 − 2A + B) matched it within 1-2%. b counts margin in
units of B over the unbiased level.

At w ≡ 1, A = B = 1/c and m = (c + 1 + b)/(c − 1). That exceeds today's 1 + (2 + b)/c by
(2 + b)/(c(c − 1)): 0.005 at c = 20, 0.1 at c = 5, 0.33 at c = 3 and 1.0 at c = 2 (b = 0). Every
candidate moves by that much. The shift matters most on block C's cluster counts, so the count floor
below bounds it and gives its size there. It is exact from S's records, because A = B = 1/c_fac on an unweighted fit, and the probe numbers in
this plan still use today's first-order form.

**The clustered and weighted pieces, written out.** For an arm, let ℓᵢ = wᵢhᵢ²/S be row i's leverage
mass and qᵢ = wᵢ²hᵢ²/T its variance share. Then A = Σ ℓᵢqᵢ, B = Σ ℓᵢ² and c_S = 1/Σ qᵢ². On a clustered
fit the library sums each within a cluster first (`arm_variance_share`, `influence.py:1166-1173`):
ℓ_g = Σ_{i∈g} ℓᵢ and q_g = Σ_{i∈g} qᵢ, and A = Σ_g ℓ_g q_g, B = Σ_g ℓ_g², c_S = 1/Σ_g q_g². At
w ≡ 1, ℓ = q, so A = B = 1/c_S, which is vs on an unclustered fit and vs_cl on a clustered one.
Review 3 checked that the cluster form is the exact unbiased level at w ≡ 1 under independent errors
(E[CR0] = (σ²/S)(1 − 1/vs_cl)). The weighted cluster form is not checked (section 10).

**A floor on the count.** (c + 1 + b)/(c − 1), and 1/(1 − 2A + B) in general, grow without bound as
one row or one cluster takes all the leverage (c → 1). Today's first-order form is bounded: 2.98 at
the library's `LEVERAGE_FACTOR_COUNT_MIN` = 1.01 (`influence.py:1447`), against 201 for the exact form.
The rule:

- Where c < 2 (on a weighted fit, where 1 − 2A + B < 1/2), more than half the leverage sits in one
  unit and the variance has under one degree of freedom. The estimate is labelled
  `sparse_arm_plugin`, with a reason that names the concentrated leverage, and m and the df are held
  at their values at c = 2 (m = 3 + b, df = 1).
- At c ≥ 2 the exact form applies.

On block C the count is the cluster count, and c_fac ≤ J. On the few-cluster laws (known g, 300 draws
a cell, `probes/cshift.py`, `out/cshift.txt`) the median c_fac is 2.7-3.4 at J = 4, 4.1-4.9 at J = 6
and 6.5-8.1 at J = 10. c < 2 holds on 1-9% of J = 4 fits and none at J ≥ 6. At b = 0 the exact form
raises the SE over today's form by these medians (90th percentiles):

| J | 4 | 6 | 8 | 10 | 20 | 30 |
| --- | --- | --- | --- | --- | --- | --- |
| equal10 | 7.7% (11.3%) | 3.7% (5.6%) | 2.2% | 1.4% | 0.4% | 0.2% |
| unequal_informative | 11.6% (21.7%) | 5.3% (8.4%) | 3.1% | 2.1% | 0.6% | 0.3% |

That pushes against I1 at J ≤ 6. K1 removes more: about 17% of SE at c_fac = 3.35 under κ = 2.42.
The selection reads the net effect, and the labels at c < 2 enter block C's shown fits.

**The count for the t term and the df.** The weighted plug-in Σw²h²ê² has Satterthwaite df c_S, the
reciprocal of Σq² above. On review 2's designs it is 4.7, 25.9 and 41.8, where 1/B is 57-132
(`m2c.py`; review 3 confirmed 2E[HC0]²/Var(HC0) = 4.65 against c_S = 4.66 by simulation).

- **The clustered term and K1 read c_S as their c_fac** (4.2).
- **The df cap.** The reference is t(min(df_ref, c_S − 1)) on every fit within the cap's scope. The
  scope is a selection candidate: "weighted fits only" or "every fit" (5.6). On an unweighted fit
  c_S = vs(h), so "every fit" caps today's t(c_lab − 1) at vs(h) − 1. At vs = 20 and c_lab = 60
  that is t(19) against t(59), 4.6% wider. It is exact from the S′ records. It can win only where
  the uncapped form fails a bar, so the rule reads the evidence that D5 and D-F18-2 gave for
  t(c_lab − 1) against the theory that gives the cap.
- **"Weighted" means non-constant weights.** A fit with `weights` all equal (max/min − 1 < 1e-12)
  is read as unweighted, and its interval equals the unweighted one exactly. Under the
  "weighted fits only" scope the cap therefore switches on discontinuously as weights start to
  vary. The switch is at most the width of t(vs(h) − 1) over t(c_lab − 1). Under "every fit" there
  is no switch.
- **The cap is a conservative bound, not the derived df.** c_S is the df of the residual part. The
  plug-in Q-term, and for the ATT and ATC the P(A = 1) term, have df of order n. The Satterthwaite
  df of the whole variance is about c_S/s_R², with s_R the residual share. The factor m likewise
  applies to the whole variance though only the residual part is leverage-shrunk. That is the same
  bound F5 shipped, conservative by the Q-term share. Both stay bounds in 0.2.12. S′ records R_a
  and the total, so 5d reports s_R and c_S/s_R² per cell.
- **A contrast's df** is capped at the minimum c_S over the arms it reads, as c_lab is. That too is
  a bound; 5d reports the Satterthwaite combination over arms beside it.
- **The library's floors.** Unclustered estimates read max(df, 5) (`influence.py:1909-1932`), so the
  cap binds only where c_S > 6. The heavy-weight cells are designed with c_S of 8-15 so that it
  binds. Clustered estimates have no df floor; the count floor above holds their df at 1 or more.
- **The t penalty is priced once.** Where the df is capped at c_S − 1, K1 = κ(1/c_S − 1/c_S) = 0,
  but K0 and T would still add their term on top of the capped t. On every fit inside the cap's
  scope the clustered term is therefore K1, whatever shape the selection picks for the rest.
  `W_heavy_cl` then reads one shape, and it does not separate the shapes for this reason alone.

Block W's heavy-weight cells (5.3) test C2 and the df cap on coverage.

**Contrasts (C3).** A contrast's IC is a sum over the arms it reads, Σ_a γ_a·IC_a, with γ_a the
delta-method gradient on the contrast's interval scale: ±1 for a difference; ±1/μ_a for a log
risk ratio; the log-odds gradient 1/(μ_a(1 − μ_a)) for an odds ratio; the gradients of PAF and PAR
in every arm mean they read; and only the two named arms for a multi-arm `ate[a vs b]`. Each arm's
leverage acts on its own residual part. So the factor is

m = 1 + Σ_a s_a·(m_a − 1), with s_a = γ_a²·R_a / Σ_a′ γ_a′²·R_a′,

where m_a is arm a's factor above (its own A_a, B_a, c_S,a and clustered term), and R_a =
Σ_{i in a} w_i²h_i²ε̂_i² is arm a's residual (leverage-shrunk) part of the IC variance, computed in
the library from h and the targeted residuals. R_a reads only residual parts. The plug-in Q-term,
and for the ATT and ATC the term from estimating P(A = 1), are not leverage-shrunk and are left out,
as for the arm means. With one arm, s = 1 and m is the arm's factor. Each arm's count keeps the
`LEVERAGE_FACTOR_COUNT_MIN` floor. The ATT's and ATC's pooled column is a contrast of this form, with
the control arm's weight g/(1 − g) in h. The label and the df still read the minimum c_lab over the
arms.

The shares assume arms with disjoint rows, so that their residual parts do not covary. Arm contrasts
and contrasts of static regimes satisfy that. Two dynamic regimes share every row where
d₁(W) = d₂(W), and their parts covary through a cross-term the formula lacks. Such contrasts are
labelled (2.1), not corrected.

A share built from the arms' `se_ic` (se₁²/(se₁² + se₀²)) would include each arm's plug-in Q-term and
drop Cov(IC₁, IC₀), so it estimates a different quantity. The records must carry s_a, which is why
block S is refitted (S′, 5.3).

### 4.4 The floors

F ∈ {15, 20, 25}; F_att ∈ {20, 24, 28, 32} (never below F); F_is on the rungs {20, 40, 80, 160}.
The weighted in-sample W family drove D5's F_is failures (`../d5/result/result.md`: IS_L0.02_noid,
W0.03, W, IS_L0.05_noid ATT) and is not in the D-F18-2 pool, so block W is needed before F_is can
move. A rung whose reading has fewer than 200 supported fits is unread and cannot be selected. At
F_is ≥ 40 scale_IS's EY1 and ATE readings are unread on both blocks (71 / 600 dev and 73 / 600 held
EY1 fits have c_lab ≥ 40; none has c_lab ≥ 80) (**exploratory**, `out/sel2_40.txt`).

### 4.5 Rejected

- **Drop t(c − 1).** It is an allowance for the outcome fit's df, not derived (`../plan.md`
  6b.2), but it is small where c is large and it is what keeps the near-floor bands up.
- **Bootstrap or refit jackknife for the arm term.** It reads the leverage itself but costs a
  refit per replicate; F5 already exempts refit routes (`influence.py:3127-3128`, `apply_leverage`).
- **A width cap.** It caps a symptom. The candidates above remove causes.
- **"Label and df only at few clusters"** (the 12-13 card's alternative). It drops a correction the
  sparse clustered stratum needs (stratum 0.964 → 0.954 at κ = 0 on the pool, and a fail at b = −1)
  and labels nothing new.

### 4.6 The route

1. The factor is m = (1 + (1 + b)·B)/(1 − 2A + B) plus the clustered term at c_S, with contrasts by
   C3, and a count floor at c = 2 below which the fit is labelled. The reference is
   t(min(F1 df, c_lab − 1)), capped at c_S − 1 inside the cap's scope (weighted fits, or every fit:
   a selection candidate), where the clustered term is K1.
2. The derived forms C2 and C3 replace the two bounds. They are F5's own derivations, made exact in
   4.3. The bounds were stand-ins for them and are the cause of I6 and of part of I8 and I9. They are
   not a selection factor, because theory fixes them. Block W's heavy-weight cells test them before
   anything ships.
3. The clustered shape and κ are selected from {K0, T, K1} (4.2) by the rule of 5.6.
4. b follows card O-5. F, F_att and F_is are then re-selected on the calibrated SE by the same rule.
5. k_min = 20 is re-read under the final constants on the same draws.

## 5. The selection study (D-F5-12)

### 5.1 What the records must hold

A candidate is read by post-processing when each record holds: psi; the raw IC SE (`se_ic`); the
shipped multiplier and its pieces (c_fac, c_lab, the allowance, `scales_variance`); the final df;
and, for a MOVER difference, its arms' records. The D-F18-2 records hold all of these
(`../../F18/d1/d1_select.py`, `_read`). `probes/parity.py` rebuilds every record's interval from
them (section 1), and `probes/reread.py` re-reads all 22,200 dev draws at k20 with parity 2.8e-16.

What the D-F18-2 records lack: each arm's A, B, c_S and residual part R_a (C2 and C3), and the row
factor count of a clustered fit. K1 needs nothing new on an unweighted fit, where c_S is c_fac.

### 5.2 Library work before any draw (step 5a)

On `claude/x151-f18-calibrated-g`, with today's defaults unchanged:

- Module constants for the candidates: `CLUSTER_ARM_SHAPE` ("bracket", "transfer", "reference")
  replacing `CLUSTER_ARM_TRANSFER`, and `ARM_DF_CAP_SCOPE` ("weighted", "every"). Remove
  `CLUSTER_ARM_TRANSFER`, `CLUSTER_ARM_LABEL` and whichever scope loses in 5e (no aliases). C2, the
  count floor and C3 replace the bounds outright, behind one switch that 5e deletes.
- `LeverageCorrection` stores each arm's A, B, c_S, R_a and s_a, the total IC variance and the row
  factor count, so every record carries them. 5d can then report each fit's first-order error, s_R
  and the derived df c_S/s_R².
- Unit tests with nonzero witnesses:
  - **C2, exact expectations.** On a moderate-weight design (n = 400, A ≈ 0.02-0.03, A/B ≥ 1.4,
    like review 2's first design: A 0.0282, B 0.0175), compute E[HC0], E[HC3], the delete-one refit
    jackknife and Var(ε̂) by traces, as `m2b.py` does. These are exact, so the tolerances carry no
    sampling error. The library's b = 0 factor must lie within 0.005 of both E[HC3]/E[HC0] (gap
    0.0001) and E[JK]/E[HC0] (gap 0.0027). On that design 1 + 2/vs(h) and 1 + 2(2A − B) miss by at
    least 0.019, so a mutation to either fails. The b = −1 factor must equal Var(ε̂)/E[HC0] to 1e-10
    on that design and on a heavy one (A ≈ 0.36), where a first-order 1 + 2A − B misses by about
    0.6.
  - **C2, the library's own fluctuation.** On the same design with a continuous outcome and the
    linear (identity-link) fluctuation, so that the trace target applies, refit the library's
    weighted fluctuation with each row deleted on 2,000 noise draws. Compare the ratio of means,
    mean(JK)/mean(HC0), with E[JK]/E[HC0] = 1.0560. Review 3 measured a single-draw SD of 0.0089, so
    the Monte Carlo SE of the ratio of means is about 0.0002. The tolerance is 0.001 (5 SE), so a
    correct implementation fails it with probability under 1e-6. It catches a mutation in the
    library's weighted fluctuation or its leverage terms A and B (for example unweighted A, which
    moves the ratio by more than 0.01); today's factor is not in this comparison.
  - **The count floor.** An unweighted fit with c = 2.5 takes the exact factor; one with c = 1.5 is
    labelled, with m = 3 + b and df = 1. A mutation that drops the floor gives m = 5 at c = 1.5 and
    fails.
  - **The df cap.** A weighted unclustered fit with c_S ≈ 10 (so c_S − 1 is above the library's
    floor of 5) and c_lab − 1 > c_S − 1 reads t(c_S − 1); a mutation that reads c_lab − 1 fails. Under
    the "weighted" scope an unweighted fit keeps t(c_lab − 1); under "every", it reads
    t(min(c_lab, vs(h)) − 1).
  - **Constant weights.** `weights = np.ones(n)` and `weights = 3·np.ones(n)` give the unweighted
    interval to 1e-12, under both scopes.
  - **One t penalty.** On a weighted clustered fit with the df capped, the clustered term is K1 (0)
    under each of the shapes K0, T and K1; a mutation that adds K0's κ/c_S fails.
  - **C3.** One arm gives s = 1 and the arm's factor; unequal shares give a factor between the arms'
    own; a mutation that swaps the arms' residual parts fails; a log-RR witness reads γ_a = 1/μ_a; an
    ATT on a weighted design with a sparse control arm leaves the P(A = 1) term out of R_a (a mutation
    that includes it fails).
  - **Regime contrasts.** Two static regimes give the ATE's factor; two dynamic regimes that share
    most rows give a labelled contrast.
  - **K1.** Zero where df_ref ≤ c_fac − 1; equal to T where F1 sets no reference; a mutation that
    reads c_lab − 1 in place of F1's df fails on a fit where F1 binds.
  - **Continuity.** Hold one 40-cluster draw fixed, with c_fac ≈ 25 and the K1 term positive on both
    sides, and toggle F1's reference by setting `FEW_CLUSTER_THRESHOLD` to 41 and then 40. The K1
    half-widths must agree within 0.5%. The first-order residual is of order κ²/df² ≈ 0.4%; K0's
    jump of about 3% is recorded and fails the same tolerance.
- **5b parity checks on the harness:**
  - A known-g family's replay equals its fit. On two equal10 J = 10 draws, `drtmle_known`,
    `tmle_in_sample_known` and `tmle_stacked_known` give the same SE with the variance calibration on
    and off (ratio exactly 1; `probes/known_check.py`, `out/known_check.txt`), because a declared
    mechanism is not calibrated (`tmle.py:9602-9640`). 5b repeats the check on 20 draws a block C law
    before the run, over every variant (raw, k1, k5, k10, k20, toggling
    `PROPENSITY_CALIBRATION_MIN_TREATED` as the harness does), and compares psi, SE, df, interval,
    support label and floor reason, not only the SE (review 4, m4-4).
  - S′ against S (5.3).
- Join `tests/docs_map.py` and `tests/tiers.py` if a module is added.

### 5.3 Blocks, cells and draws

Every block fits each draw once. **Variants.**

- On blocks S′ and W, each draw replays `raw`, `known` (closed-form laws), `k1`, `k5`, `k10` and
  `k20`, as `d1_select.VARIANTS` does (`d1_select.py:56-57`). A replay re-runs targeting, the
  calibration and the interval.
- On blocks C and H, the estimated-g families replay `raw`, `k1`, `k5` and `k10`; the fit itself is
  `k20`.
- **Known-g families replay nothing.** Their variants are identical, because R1s does not calibrate
  a declared mechanism (5.2). That includes `drtmle_known`, whose replay would otherwise re-run its
  reduced regressions inside targeting: 84-95% of its fit (`out/timing4.txt`). Every known-g
  reading is still read under every candidate, as a post-processing of its one record.

Every (b, shape, κ, df-cap scope, floor) candidate is a post-processing of those records. Dev seeds
select; held seeds forecast; the fresh pilots (5.7) have their own seeds.

| block | cells | draws | new fits? |
| --- | --- | --- | --- |
| S | the 37 D-F18-2 cells (sparse-arm-support gated cells, the 5 scale cells, D7's witnesses) | 600 dev + 600 held each, on `[18, 5, ...]` / `[18, 6, ...]` | none: the committed records. Used for K1, T and K0 now (exploratory) and as the parity reference for S′ |
| S′ | the same 37 cells and seeds, refitted with the extended records (A, B, c_S, R_a, s_a, the total) | 600 dev + 600 held each | yes. Must reproduce S's psi and today's interval bit for bit (parity gate) before any reading. Accepted tolerance (implementation review 1, m8): psi bit for bit; the interval, df and SE to 1e-12 absolute where a cell's Satterthwaite df sums over three or more arms (A3, A3_0.12), whose summation order the refactored count code changed (5.7e-13 measured) |
| W | the weighted and in-sample gaps: W, W0.03, W0.08, W0.16 (in sample, weighted), IS_L0.05_noid, C4 (weighted); F18 step 7's new cells without dev data: `A3_ATT`, `ladder_n4000`; and two **heavy-weight cells**: `W_heavy` (unclustered, observation weights log-normal and independent of h, scaled so c_S is 8-15 at c_lab in the hundreds, above the library's df floor) and `W_heavy_cl` (the same weights on a clustered law) | 600 dev + 600 held | yes |
| C | the few-cluster laws and families below | 600 dev + 600 held per (law, J), except as stated | yes |
| H | heavy weights and contrast reds: case-control design II j2 (ATE, EY1, RR); learner-assessment L1 ATE (reassignment law); stacked-mar `l3_ate_low`, `l3_rr_low` (learned nuisances); ctmle-oat `kappa_cubic` ATE. Every record carries c_S | 600 dev + 600 held | yes |

The heavy-weight cells read EY1 and the ATE with the 5.5 coverage and SE/SD bars. They are
eligibility readings (5.6 (a)). If C2 with the df cap under-covers there under every scope, no
candidate is eligible and the plan returns to review with the reading.

**Block C, by (study, law, J, family).** Each draw of a (law, J) fits every family listed for that
law on the same data, as the property studies do, and reports every estimand its keys name.

| part | study and keys | laws | J | families |
| --- | --- | --- | --- | --- |
| C-a | few-cluster-floor-stacked (45 of its 85 property keys, below), few-cluster-floor-tmle (46), few-cluster-arm-means on its equal10 and unequal_informative keys; the point-estimands kinds ate, att, atc, rr, or, paf, par on these two laws | equal10, unequal_informative | 4, 6, 8, 9, 10, 15, 20, 30 | `stacked_{estimated,known}`, `stacked_d5_{estimated,known}`, `stacked_d5_estimated_fixed_bounds`, `stacked_estimated_fixed_bounds`; and the nine arm families below |
| C-b | few-cluster-arm-means (313); the point-estimands kinds `arm_mean`, att, atc, rr, or, paf and par, which the study also reads on these laws (`BINARY_LAWS` includes `ARM_MEAN_LAWS`, `few_cluster_point_estimands.py:84-88`) | equal10_arms, unequal_arms | 4, 6, 8, 9, 10, 15, 20, 30, on each family's ladder (`tmle_in_sample` from 6, `tmle_fold_evaluated` and `drtmle_known` from 8, `few_cluster_arm_means.py:113-118`) | `tmle_in_sample_{estimated,known}`, `tmle_fold_evaluated_{estimated,known}`, `tmle_stacked_{estimated,known}`, `tmle_stacked_d5_{estimated,known}`, `drtmle_known` |
| C-c | few-cluster-point-estimands (62 floor keys: `stratum_*` 21, binary contrasts 17, `arms3_*` 14, att/atc 6, `arm_mean` 4) on the laws C-a and C-b do not fit | `equal10_strata`, `unequal_strata` (stratum kinds, both options `stratum_row` and `stratum_cluster`); `equal10_share3`, `unequal_share3` (arms3 kinds); `equal10_share`, `unequal_share`, `equal10_crd` (binary kinds, the `plain` option) | 6, 8, 10, 15, 20, 30, 39 | `tmle_stacked`, `tmle_in_sample`, `tmle_fold_evaluated` (where the study fits it: not on strata or unequal laws), `drtmle_known` (from J = 8). On the strata laws `drtmle_known` runs on the dev block only, at J ∈ {8, 10, 20, 39} (below) |
| C-d | few-cluster-fold-variance (16) | cluster_covariate; equal10 (v2, v5) | 4, 8, 10, 12, 20 | the fold-evaluated families its keys name |
| C-e | witnesses (4.2) | the sparse-arm law (new) at J ∈ {6, 10, 20}; equal10 at J ∈ {36, 39, 40, 44} for the width at the threshold | as listed | the nine arm families; K2 read here too |
| C-f | clustered-unequal-cvtmle (2) | its `cluster_robust` cell | its own | its own |

The point-estimands laws are from `tests/studies/few_cluster_point_estimands.py:84-105`. Its rule,
dose and learned-rule laws carry none of the 62 keys and are not fitted.

**`drtmle_known` on the strata laws.** At 3.56 s an option, it is 83% of a strata draw
(`out/timing4.txt`). Its six `stratum_*` keys read a known-g fit, which R1s leaves unchanged, so
its reading moves only through the multiplier, a post-processing that is smooth in J. It therefore
runs on the dev block at four J (8, 10, 20, 39), and its keys at the other J are band forecasts. Its
held read is the regeneration's. That saves about 19 core-hours against both blocks at six J.

**J grid.** J = 39 carries no ledger key in C-a and C-b and is left to C-e's threshold widths; J = 9
(52 arm-means keys, 14 floor-tmle, 6 floor-stacked) is fitted. J = 5 and 7 carry 57 arm-means keys
and 12 floor-stacked keys and are not fitted. Each is forecast from its J-band ({4-6} and {7-10}),
and `select.json` names those keys as band forecasts.

**Keys moved to Regen.** 40 floor-stacked keys (20 `cluster_jackknife`, 16
`reference_for_cluster_jackknife`, 4 pooled) read the jackknife candidate's coverage gain over the
reference (`few_cluster_floor.candidate_rule`, clause S7). Block C does not fit the jackknife, for
these reasons:

- No multiplier candidate selects the jackknife. The S7 verdict moves only through the reference's
  coverage, which block C reads.
- Fitting it would cost about 4-5 core-hours: `jackknife_seconds` is 0.21-0.27 s a family at J = 10
  and 0.40-0.48 s at J = 20, on C-a's four stacked families at J ∈ {10, 15, 20, 30}
  (`few_cluster_floor_stacked/pilot-timing.csv`).
- An unpaired forecast is free. R1s does not move point estimates or the jackknife's own interval,
  so the committed jackknife coverage stands. `select.json` sets it against block C's reference
  coverage for each key, and names the forecast as unpaired.

The keys are read in step 7's regeneration (I2), and section 2 says what happens if one is still
red.

**Families not fitted:** the LTMLE few-cluster families (`ltmle_in_sample` and the `*_ltmle`
studies). No candidate's factor moves them; F moves their labels under card O-6, and the
regeneration reads that.

Block C runs under R1s too. With k_min counted in treated clusters, an arm with fewer than k_min
treated clusters calibrates to one level set (F18 plan 4.1, merge rule 3): a global level rescale of
the variance weights that keeps ĝ's shape. That is a change on every estimated-g few-cluster fit, so
block C cannot reuse the committed few-cluster records:

- they store no counts (`few_cluster_floor_stacked/property-replicates.parquet` has `std_error` and
  `half_width` only);
- for the known-g families, recomputing the counts would be possible, but the selection would then
  read the very draws the regeneration re-reads on the same seeds (I16).

**Descoping order and the cap.** Block C's cap is 70 core-hours.

- **Before the run.** If the smoke projects C over its cap, C shrinks by this order, without a new
  decision, until it fits. Each dropped step's keys are forecast from their J-band or law kind and
  named as such in `select.json`. Figures are from `probes/cost4.py`:
  1. C-c's `equal10_share`, `unequal_share` and `equal10_crd`. Their kinds are also read on C-a's and
     C-b's four laws. Saves about 12.6 core-hours.
  2. The two `*_fixed_bounds` families (no ledger key): about 1.3.
  3. J = 30 in C-a and C-b (8 keys), and J = 39 in C-c: about 7.5.
  4. C-c's `equal10_share3` and `unequal_share3` (14 `arms3_*` keys): about 12.1.

  Steps 1-4 save about 33 core-hours and leave C at about 28. The strata laws, C-a and C-b at
  J ≤ 20, and C-d to C-f are never dropped.
- **Past step 4.** If the smoke still projects C over its cap after step 4, C does not start. The
  runner files the smoke's figures, the other blocks run, and card O-1 goes back to Eric with the
  measured cost.
- **During the run.** A block that reaches its cap stops. Its unfinished (law, J) cells are unread
  and listed, never passed, and the selection reads what finished. No block runs past its cap.

### 5.4 Readings

- **Gated readings**: every reading the registered sparse-arm-support run gates (its CALIBRATION and
  COVERAGE readings, the ATT pool, and F18 step 7's new cells: EY1 and the ATE on the five scale
  cells), read on S′ and W. `A3_ATT` and `ladder_n4000` have no dev data before block W, so their
  B-1 reading and their N are unread until 5d reads W's dev block.
- **Bar readings** (as D-F18-2): the near-floor bands, the clustered stratum, the pooled coverage, the
  unaffected-rise and control readings, and block W's heavy-weight cells.
- **Owned-clause readings**: for each red of section 2 that F5 can clear, **every clause its owning
  verdict gates** on its own estimand, read on block H or C at the owning study's registered R. That
  includes the clause that is red now and the clauses that are not. C2 with the df cap moves width
  from the SE into the t quantile, which an SE-ratio clause does not see, so a candidate could
  otherwise clear I6 on the SE ratio while turning its coverage red. I6's cells are calibration
  cells, whose coverage is gated on both sides (`Margins.calibration_coverage = (0.92, 0.98)`,
  `tests/studies/evidence/registry.py`).
- **Block C readings**: per (part, family, law, J-band) with J-bands {4-6}, {7-10}, {11-20},
  {21-39}. A band's SE ratio is the mean over its (law, J) cells of each cell's mean(hw)/sd(psi),
  with a bootstrap within cells. Coverage pools as counts. (A ratio of pooled means over cells whose
  ψ SDs differ is a ratio of mixtures.)
- **Witness readings**: D7's rule, as in D-F18-2; the 4.2 sparse-arm witness.
- **Minimum n.** A reading with fewer than 200 supported fits is **unread**: listed with its n, never
  a pass. At n = 200 the coverage bar of 5.5 still fails a true 0.90 with P = 0.63 and a true 0.95
  with P = 0.006.

### 5.5 Bars

Validity bars on S′, W and H, read with their SE (Eric 2026-12-19 23:50Z):

| bar | a reading fails only if |
| --- | --- |
| coverage | the one-sided 95% Clopper-Pearson upper bound of supported coverage < 0.940 |
| SE/SD | point + 1.28·SE < 0.97 (SE from 2,000 bootstrap resamples, as `sparse_arm_support.se_ratio`) |
| near-floor bands | per group (arm means, contrasts), supported fits with c_lab in [F, 4F/3) and in [F, 2F): 99% Clopper-Pearson lower end < 0.92 (the registered `BANDS` bar) |
| clustered stratum | supported fits with c_fac < F ≤ c_lab, pooled per group: 99% lower end < 0.935 (`STRATUM_BAR`) |
| ATT pool | D7's rule 2': Holm against 0.945 rejects, or a band's 99% lower end < 0.92 |
| pooled coverage | pooled supported coverage over the common readings < 0.945, read as a point: at n ≈ 20,000 its SE is about 0.0015 |
| unaffected rise | on readings F18 does not affect (raw SE/SD within 0.03 of known g), the median SE/SD rises more than 0.03 over raw |
| control share, rule 3' (a) | law-average share of control fits with c_lab ≥ floor < 0.99 |
| control width, rule 3' (b) | `iid_equal100_noid` width multiplier median > 1.02 or 90th percentile > 1.06 |
| width guard on S′ and W | point − 1.28·SE > 1.10. It reads the width the user receives. Under K0 at small c_fac it fails where the t term sits in the variance (c_fac = 10 reads √(1 + 4.42/10) = 1.20 on a perfect base SE): that width is real, so it counts |

**Validity bars on block C** are the owning few-cluster rule's own, not the sparse-arm-support
constructs above (bands, stratum, ATT pool and the 0.94 coverage bar do not read block C):

| bar | a reading fails only if |
| --- | --- |
| shown coverage (the few-cluster rule's coverage floor) | the 99% Clopper-Pearson upper end of shown-fit coverage < 0.90, per band |
| SE/SD floor | only where the reference is not a small-df t (C-e at J ∈ {40, 44}): point + 1.28·SE < 0.97 |
| the 4.2 sparse-arm witness | pooled over J per estimand: the one-sided 95% Clopper-Pearson upper bound of shown coverage < 0.94 (the 5.5 coverage bar's form) |

A stricter bar than the owner's would reject candidates for properties the few-cluster claim never
makes. At J = 4 the committed positives read all-draw coverage 0.84-0.88 against shown coverage
0.985-0.991, which is why the bar reads shown fits. The witness reads the sparse-arm coverage bar,
because it tests the sparse-arm correction, in the same fail-only-if form as every other dev bar.

Over-width on the owned reds is read on the clause that makes each one red, not on 1.10:

| red | clause, at the owning study's registered R |
| --- | --- |
| I6 | every clause its calibration verdict gates: the SE ratio's 99% interval within [0.93, 1.07], and coverage within `Margins.calibration_coverage` (0.92, 0.98) |
| I8, I9 | 99% upper end of the SE ratio ≤ 1.07, and their coverage clauses |
| I7 | the 1.20 screen at the 99% end, and the learner-assessment verdict's coverage clause |
| I1-I3, I5 (block C) | the few-cluster clause 2: 99% upper end ≤ 1.20 on the positive; the IID control's clause as its study gates it |

Each owned clause gets a dev plug-in forecast of passing at that R, with the same formula as the
gated readings (6.2), mirrored to the upper end for an upper clause. A red counts as cleared only
when every clause of its owning verdict forecasts at least 0.90.

What a false failure costs, per validity reading, at R = 600 (n ≈ 600 supported) and a ratio SE of
about 0.03: coverage at a true 0.950 fails when the point is under about 0.924, P ≈ 0.002; SE/SD
fails when the point is under 0.932, P ≈ 0.012 at a true 1.00 and 0.002 at 1.02. At the levels
D-F18-2 measured the expected count of false failures over about 140 readings is under 0.5.

### 5.6 The rule (fixed before any new draw is read)

Selection reads the dev block only.

1. **Shape, κ and b.** Candidates: {no term, K0 at 1.21 and 2.42, T at 2.42, K1 at 1.21 and 2.42},
   each read under both df cap scopes {weighted fits only, every fit} (4.3), at b = 0 (card O-5,
   recommended option; the other options are below). Inside the cap's scope the clustered term is
   K1 whatever the shape (4.3). C2, the count floor and C3 are in place, and the floors are at today's values (F_is at 160 for this step; scale_IS's readings
   join at step 2). A candidate is **eligible** when all of these hold:
   - (a) no validity bar of 5.5 fails on S′, W, C or H (each block on its own bars);
   - (b) **B-1:** every gated reading has a dev plug-in pass probability of at least 0.90 on the
     registered reading at its registered N, with each cell's N sized by 6.2 and at most N_max
     (6.2);
   - (c) the 4.2 sparse-arm witness passes;
   - (d) the sized sparse-arm-support part of the registered run costs at most twice its declared
     size: 28 core-hours against the declared 14. `select` reads the ratio, sized cost over
     declared cost, both on the study's `COST` basis, which prices the declared run at about 8.5
     core-hours. A sized run at most twice that passes (implementation review 2, R2).

   Among eligible candidates, take the one that:
   - (i) clears the most owned reds. The unit is a red of section 2 that F5 can reach (I3, I5, I6,
     I7, I9; I8 is routed), each counted once, so C-b's control keys do not outweigh an H red. I1
     counts once per J-band ({4-6}, {7-10}, {11-20}, {21-39}), so that a J ≤ 6 band no candidate
     clears (step 6) does not stop (i) ranking on the others. A red counts as cleared when every
     clause of its owning verdict forecasts at least 0.90 (5.5).
   - (ii) then has the smallest pooled mean SE/SD over the readings every candidate reads (the
     narrowest valid interval);
   - (iii) then has the fewest added registered draws.

   Remaining ties go to K1, then T, then K0, then the smaller κ.

   **The df cap's scope (review 4, M4-1).** (ii) reads SE/SD with the t quantile divided out, so it
   cannot see the cap, which acts on the quantile, and inside the cap's scope K1 is zero, so (ii)
   would always favour "every fit". The scope is therefore chosen after shape, κ and b, as a
   post-processing: a shape is eligible if it is eligible under either scope, and its scope is
   "weighted fits only" unless that scope fails an eligibility condition (a)-(d) the "every fit"
   scope passes, or loses on (i). Only then does "every fit" ship, as 4.3 says ("it can win only
   where the uncapped form fails a bar"). Ties go to "weighted fits only".

   Under O-5's other options, step 1 changes only here. "Narrowest eligible": b joins the
   candidates, b ∈ {−1, −0.5, 0, 1}, and ties after (iii) go to the smaller b. "Narrowest within
   0.01": b joins the candidates; (ii) keeps every eligible candidate within 0.01 of the smallest
   pooled mean SE/SD and takes the largest b among them, then (iii). Under the recommended option,
   b ∈ {−1, −0.5, 1} are read at the chosen shape and reported in `select.json`.
2. **F, then F_att, then F_is**, at the chosen (b, shape, κ): the smallest F, then the smallest
   F_att ≥ F, at which that value and every larger grid value pass the bars restricted to fits at
   or above it (D7's monotone rule). F_is: the smallest read rung r of {20, 40, 80, 160} at which
   the in-sample group, restricted to fits with c_lab ≥ r, passes the coverage, SE/SD and band bars,
   and at which every in-sample gated reading still meets B-1. scale_IS joins B-1 here: at the
   chosen F_is its readings are read or unread, and card O-3 says what follows.
3. **k_min re-read** (F18 step 4): at the final constants, re-run D-F18-2's rule over k ∈ {1, 5, 10,
   20} on S′, W and C. If 20 still passes, keep it; else take the smallest k that passes, and repeat
   steps 1-2 once at that k. A second change returns the plan to review. `d2_select.select` runs
   the repeat in code (implementation review 1, m10): a k passes when none of D-F18-2's bars fails
   (its per-reading coverage and SE/SD on its bar readings and on W, the pooled coverage and the
   unaffected rise) and no block C shown-coverage band fails.
4. **D7's witness rule** (F18 plan 4.2) at the final constants over both blocks.
5. **No eligible candidate.** Take the fewest failures, then the narrowest, and return to review
   with the failures listed (as `d1_select.select`'s fallback). Nothing ships.
6. **Few-cluster over-width left over.** Over-width is a preference (i), not an eligibility bar. If
   the chosen candidate's forecast for the few-cluster clause 2 at J ≤ 6 is under 0.90, the
   selection stands and card O-2 decides what ships for those fits.

Each step's output goes into `select.json` with the per-reading numbers, every unread reading with
its n, every band-forecast key, the owned-clause forecasts, the over-width shares (fits whose SE
exceeds the cell's SD by 15%), the quantiles of the largest calibrated weight over the auto
ceiling, and the first-order error of C2 (|(1 + 2A − B)(1 − 2A + B) − 1| quantiles per cell).

**Cap stops and unread validity cells (review 4, m4-1).** The runner brief orders block C so each
J-band's validity cells (5.5) run before its ledger-only cells. If a cap stop still leaves a validity
cell unread, no candidate is eligible on that band by default: the selection lists it and returns
to review rather than treating the bar as passed.

### 5.7 Held read and the fresh pilots

After steps 1-4 the held block is read once more, at the final constants. It has already been read
twice (6.4). The read covers every validity bar of 5.5, every owned clause, and every gated
reading's plug-in at its sized N. Nothing reselects. The responses are declared now:

- **A held failure of a dev-passed validity bar** returns the plan to review.
- **The scale cells' forecasts come from fresh draws alone.** Their held numbers were read under
  three candidates while this plan was written, so each of the five scale cells gets a fresh pilot
  of 1,200 draws on seeds `[18, 7, ...]`, never used to select. Its filed forecast reads that pilot
  only.
- **Any other gated reading whose held plug-in is under 0.90** gets a fresh pilot of 2,400 draws on
  the same seed stream (`guide/studies.md`, Sizing). Its forecast reads held and fresh draws
  together.
- **A flagged scale reading** (fresh plug-in under 0.90) gets 1,200 more fresh draws.
- If a flagged reading's plug-in reaches 0.90 at some N ≤ N_max, the cell registers at that N.
- If not, the departure is **confirmed** and is diagnosed before the declaration: the base SE
  against known g, the factor's pieces, ψ's SD by seed range, and whether the gap between blocks
  exceeds what their bootstrap SDs allow. Card O-4 then applies.
- **An owned clause whose held forecast is under 0.90** is listed in the declaration as a red step 7
  is not expected to clear, with its route.

The family figure is filed from a posterior-predictive simulation, reported beside the guide's
standard (6.3).

### 5.8 Cost

**Measured.**

- D-F18-2 (`../../F18/d1/runner-brief.md`), all six variants: about 0.25 s a draw on clustered
  three-estimand cells, 2.3 s on cells with the ATT, and 3.8-4.6 s on the n = 8,000 scale cells.
  About 22 core-hours for both blocks of S.
- The 5b timing probe (`probes/timing4.py`, `out/timing4.txt`; about 2 core-minutes on this
  machine), main fit per draw, unprofiled:

| fit | law, J | seconds | targeting share of the fit (profiled) |
| --- | --- | --- | --- |
| `drtmle_known` | equal10, 10 / 20 | 0.75 / 0.74 | 0.86 / 0.86 |
| `tmle_in_sample_estimated` | equal10, 10 | 0.021 | 0.30 |
| `tmle_stacked_estimated` | equal10, 10 | 0.035 | 0.19 |
| `tmle_stacked_d5_{known, estimated}` | equal10, 10 | 0.034 / 0.036 | 0.09 / 0.16 |
| `tmle_fold_evaluated_estimated` | equal10, 10 | 0.043 | 0.29 |
| `tmle_in_sample_{known, estimated}` | equal10_strata, 10, each option | 0.050-0.054 / 0.066-0.074 | 0.58-0.62 |
| `tmle_stacked_{known, estimated}` | equal10_strata, 10, each option | 0.075-0.076 / 0.088-0.105 | 0.46-0.51 |
| `drtmle_known` | equal10_strata, 10, each option | 3.55-3.57 | 0.94-0.95 |

  This machine is about 1.36 times slower than the point-estimands pilot's (the strata draw:
  3.87 s here against 2.85 s in its `pilot-timing.csv`). The share3 and share/crd laws, which the
  probe did not time, use that file's medians (2.0 s and about 1.1 s a draw over every family) times
  1.36.

**Assumptions.** A replay costs 0.6 of its family's main fit: the targeting share measured above
plus the calibration and interval. Estimated families replay four variants on block C; known-g
families replay none (5.3). The probe did not time the fixed_bounds families, which take the stacked
family's figure.

| item | core-hours |
| --- | --- |
| S: re-read of the committed records | 0.2 |
| S′: 37 cells × 1,200 draws, refitted with the extended records | about 22 (cap 26) |
| W: 6 cells × 1,200 at about 2.3 s; `A3_ATT` 1,200 at about 6 s; `ladder_n4000` 1,200 at about 2 s; the two heavy-weight cells 1,200 each at about 2.3 s | about 9 (cap 11) |
| C-a: 2 laws × 8 J × 1,200, 15 families (about 1.9 s a draw at J ≥ 8, 0.9 s below) | about 8.7 |
| C-b: 2 laws × 8 J × 1,200, 9 families (about 1.3 s at J ≥ 8, 0.4 s below) | about 5.8 |
| C-c strata, TMLE families: 2 laws × 7 J × 1,200 × 2 options | about 6.6 |
| C-c strata, `drtmle_known`: 2 laws × 4 J × 600 dev × 2 options × 3.56 s | about 9.5 |
| C-c share3: 2 laws × 7 J × 1,200 at about 3.0 s | about 14.1 |
| C-c share/crd: 3 laws × 7 J × 1,200 at about 1.8 s | about 12.6 |
| C-d, C-e (7 J, with J = 6 at 2,400 draws a block, +3,600 over both blocks), C-f | about 1, 3.4 and 0.2 |
| C in all | about 62 (cap 70; 5.3's descoping order and stop rule hold it) |
| H: 5 readings × 1,200; learner-assessment and C-TMLE fits timed first | about 5 (cap 8) |
| timing smoke (20 draws a cell, every block; about 140 cells) | about 2 |
| fresh pilots: 5 scale cells × 1,200 at 4.2 s; up to 3 flagged scale cells × 1,200 more; one ATT cell × 2,400 at 2.3 s | up to 13 |
| **total** | **about 113, cap 130** |

If descoping steps 1-4 run up front, the total is about 79 core-hours and the cap about 92. Two
Sonnet runners with 4 cores each need about 13-15 hours of wall time for 5c, under a runner brief
like `../../F18/d1/runner-brief.md`. The smoke precedes the run. Block C descopes by 5.3's order and
stops past it. Every other block that projects over its cap stops for a decision before it starts.
During the run, every block stops at its cap.

## 6. The registered reading and the forecasts

### 6.1 The gates read their 99% lower ends

The registered study's code passes a gate on its **99% lower end**: coverage when its 99%
Clopper-Pearson lower end is at least `COVERAGE_BAR` = 0.92 (`coverage()["pass"]`,
`tests/studies/sparse_arm_support.py:1354-1360`; bars at :229-231); the SE ratio when its 99%
percentile-bootstrap lower end is at least `RATIO_BAR` = 0.92 (`ratio_pass`, :1379-1392); the
stratum against `STRATUM_BAR` = 0.935. F18 step 7 wrote its new cells' gates as points ("coverage ≥
0.935 and shipped SE/SD ≥ 0.93"). **Every gate of the revision-F18 run uses the registered reading**,
because it is what the code runs, it reads each bar with its SE as Eric chose for the development
rule, and one study reads one kind of bar. Step 6's declaration states this and withdraws step 7's
point text.

What it changes, at N = 2,000 fits:

| clause | lower-end reading passes when the point is about | P(pass) at the truth |
| --- | --- | --- |
| coverage, lower end ≥ 0.92 | ≥ 0.933 | 0.9998 at 0.950; 0.92 at 0.940 |
| SE ratio, lower end ≥ 0.92 | ≥ 0.961 | 0.99 at 1.00; 0.88 at 0.98; 0.71 at 0.97 |

The ratio threshold assumes the dispersion of near-normal ψ. Each reading's own threshold is
derived from its stored `ratio_ci99`, as `passprob.py` does, because each cell's dispersion differs
from normal ψ's: the relative bootstrap SD √n·sd(r)/r reads 0.66-0.82 on the scale cells
(`out/targetsize.txt`) against about 0.71 for normal ψ.

### 6.2 Sizing each cell (the guide's rule)

`guide/studies.md` lines 248-258 set the standard. Each cell's registered N is the largest of:

1. the declared R;
2. **at target**: the smallest multiple of 400 at which the family product over every gated reading,
   each read at coverage 0.95 and SE ratio 1.00 with its own pilot dispersion, is at least 0.95
   (allocated as 0.95^(1/K) a reading, K = 39);
3. **plug-in**: the smallest multiple of 400 at which each of the cell's readings has a dev plug-in
   pass probability of at least 0.90 (B-1).

**N_max** is set from cost: a cell's sized registered draws may cost at most 7 core-hours, half the
declared 14-core-hour registered run. That is 6,000 draws at 4.2 s on the n = 8,000 scale cells and
12,000 at about 2 s elsewhere. It was set after the held scale_rigidQ readings had been seen (about
5,600 draws needed at b = 0, 12,000 at b = −1), and so was O-4's threshold. Their derivation from
cost is what is filed, but they were not chosen blind. A cell whose N would pass N_max fails B-1 for
that candidate, and 5.6 (d) bounds the whole registered run. The plug-in probability is
P(CP99 lower ≥ 0.92 | coverage) × Φ((r − 0.92)/(sd(r)·√(n/N)) − 2.576), with n the pilot's supported
fits and N the registered supported fits (the share of supported fits carries over).

**At target (exploratory, `out/targetsize.txt`).** Every cell of the existing registered study
already meets rule 2 at its declared R. The new scale cells do not at 2,000: scale_L0.0065_noid
3,200, scale_L0.0065_id 2,400-2,800, scale_rigidQ 3,200-3,600, scale_noise30 2,800-3,200, and
scale_IS 3,600 when it is read (F_is = 20). The family product at target is then 0.986 (F_is = 160,
scale_IS not gated) or 0.996 (F_is = 20).

**Plug-in on dev (exploratory, `out/sel2_160.txt`, `out/sel2_20.txt`).** At F_is = 160 every
candidate's gated readings are at least 0.90 at their registered N, except scale_IS, which is
unread. At F_is = 20 scale_IS needs 3,600-4,000 draws at b = −1 and 2,400 at b = 0; only b = +1
clears it at 2,000 unsized. Readings that need N above the declared R on some candidates
(b = −1, bracket at 0) include A3_0.12 ate[1 vs 0] (6,000 supported) and ey[2] (4,800),
IS_iid_equal100_noid ATT (5,600), L0.02_id ATE (4,400) and scale_L0.0065_id EY1 (2,400); all are
within their cells' declared R except the scale cell.

### 6.3 The family figure

The standard is the guide's: each gated reading's plug-in at its N (at least 0.90) and the at-target
family product (at least 0.95). Step 6 files both. It also reports a **posterior-predictive family
figure**: for each cell, Bayesian-bootstrap weights over its held
(and fresh) draws, N draws from them, and the registered CP99 and ratio lower-end gates applied
to every estimand of the cell on the same draws. EY1 and the ATE of a cell are then correlated as in
a real run; cells are independent. The simulation also carries the pilot's own uncertainty, which a
plug-in product does not. At 600 pilot draws that uncertainty dominates, which is why it reads 0.251
against a product of 0.612 in 6.4. It is reported, not a gate.

### 6.4 What the held block shows today (exploratory)

The held block of D-F18-2 has been read twice: by `passprob.py` at today's constants, and by
`joint2.py` for three candidates. Neither read chose a grid value, bar or rule. N_max and O-4's
threshold were set with those numbers in view (6.2). The reads showed that a held departure exists,
which the guide's extended pilot answers. Because every scale cell's held numbers have been read,
the scale cells' filed forecasts read fresh draws alone (5.7); other flagged readings read held and
fresh draws together.

At the at-target N of 6.2 (`out/joint2_target.txt`):

| candidate | held plug-in under 0.90 | family: product / simulation |
| --- | --- | --- |
| b = 0, K0 at 2.42 (today), F_is 160 | scale_rigidQ EY1 0.735; scale_IS unread | 0.612 / 0.251 (scale_IS left out) |
| b = −1, K1 at 2.42, F_is 160 | scale_rigidQ EY1 0.348 and ATE 0.629; scale_IS unread | 0.195 / 0.125 (scale_IS left out) |
| b = 0, K0 at 2.42, F_is 20 | scale_IS EY1 0.404 and ATE 0.564; scale_rigidQ EY1 0.697 and ATE 0.808; IS_S0.03_3 ATT 0.827 | 0.106 / 0.120 |

At the declared R (2,000 on the scale cells, `out/joint2.txt`) the same reads are lower: b = −1 K1
F_is 20 gives 0.001 / 0.025, and b = 0 K0 F_is 20 gives 0.018 / 0.067.

- **scale_rigidQ is a departure on every candidate**: SE/SD 1.045 on dev and 0.960 on held at b = 0
  (0.947 on held at b = −1). The gap is about 1.8 SDs of the difference, so it may be noise. The
  fresh pilot decides. If it is confirmed at 0.960, the cell needs N ≈ 5,600 for 0.90; at 0.947,
  about 12,000, past N_max. That is card O-4.
- **Narrower b lowers the registered forecast.** The rule's B-1 constraint binds on dev only on
  scale_IS, so it does not stop the narrowest candidate from being one the registered run cannot
  pass. That trade is card O-5. On dev at b = 0 the narrowest eligible shape is no clustered term
  (mean SE/SD 1.0104), then K1 at 1.21 (1.0120) and at 2.42 (1.0135); b = −1 with K1 at 2.42 reads
  1.0044 (**exploratory**, `out/sel2_160.txt`, first-order factor). "Narrowest within 0.01, larger
  b" also lands on b = 0.
- **scale_IS** reads only at F_is = 20, and its held readings there (SE/SD 0.946-0.952 at b = 0) are
  below its dev readings (0.97-0.98). That is card O-3.
- **IS_S0.03_3 ATT** sits on its coverage clause (held coverage 0.930-0.931 at N = 8,800).

## 7. Sequence and costs

| step | what | who | core-hours |
| --- | --- | --- | --- |
| 5a | library candidates, the derived counts and extended records (5.2), I11 and I12 with their witnesses, unit tests, `nox -s docs` | implementer, then Opus implementation review | 0 |
| 5b | harness `d2_select.py` (extends `d1_select.py`: blocks S′, W, C, H; the rule of 5.6; the parity gates, including the known-g replay check; the F5 share of each owned red), runner brief; the timing probe of 5.8 rerun on the runners' machines | planner, then Opus design review **before any new draw** | 0 |
| 5c | timing smoke, then the run (card O-1); block C descopes by 5.3's order if over cap and stops past it; every block stops at its cap | 2 Sonnet runners | about 100 (cap 117) |
| 5d | select (dev), k_min re-read, D7 re-read, held read, fresh pilots | row thread, runners for the pilots | under 1, plus up to 13 |
| 5e | constants with provenance comments on the F18 branch; the two live witness xfails re-run and re-declared (I4); the I10 labels (2.1), including the longitudinal ones under O-6; this plan's results file | implementer | 0 |
| 6 | sparse-arm-support declaration, revision F18, carrying F5's replacement: new cells at their sized N, gates on the lower-end reading, the forecasts of 6.2-6.3, each confirmed departure's diagnosis | planner, then Opus design review | 0 |
| 7 | one registered run (F18 step 7's cells and controls), at the sized N | runners | about 20-24 (14 before sizing; at most 28 by 5.6 (d)), plus the SuperLearner row (about 83, `../plan.md` 6b.6) |
| 7 | one library-wide regeneration for R1s and F5's replacement together (F18 D10) | runners | about 2,400 (F5 `probes/r51_regen.py`; F18 D2) |
| 7 | re-read the regen outcomes of section 2 (I2-I4, I14, I15, I17); re-declare the strict xfails and package floors | row thread | 0 |

Step 5 in all: about 113 core-hours, cap 130 (about 79, cap about 92, if O-1 descopes). The registered run grows by about 6-10 core-hours for the
scale cells' sizing (4,000-6,000 more draws at about 4.2 s), plus up to about 3 if O-4 gates
scale_rigidQ at 6,000.

The selection and its development compute need Eric's go (card O-1). Nothing in step 5 changes a
shipped default until 5e.

## 8. Separate small fixes in the same 0.2.12 PR

Each fix has a nonzero witness or a mutation control (CLAUDE.md, "Scientific changes"). None is
selected by the study; each one's studies move only through step 7's regeneration.

1. **I11, `median_bands`.** `multiplier.py:1693` reads `_critical_std_error`, as :937 and :1671
   do, including its `variance="switched"` branch. It lands **before or with** any change that puts
   leverage on per-draw estimates (2.1's regime correction is one). Witness: `median_bands` over two
   identical draws must equal `simultaneous_bands` on one, on estimates whose per-draw records carry
   m ≈ 1.2 (critical 2.32 → 2.12, above the z floor) and m = 1.5 (where the z floor masks part of the
   loss), plus a `variance="switched"` member. The current body fails it.
2. **I10, the compositions of 2.1.** Regime means, and contrasts of regimes that share no row, take
   the correction through `with_arm_leverage` on the regime's rows; every labelled composition
   (contrasts of regimes that share rows, and the longitudinal engines under O-6, included) takes the
   label below F with the widened reason; the exempt one (non-discrete treatment) is named in the
   docs. Witnesses as in 2.1; a mutation that returns the report
   unchanged (today's `_leveraged` early return) fails each.
3. **I12, `_plugin_variance`.** Divide the multiplier out, as the docstring says ("before any
   supplement"). Witness: `to_frame()["influence_curve_std_err"]` on a linearized replicate fit with
   m ≠ 1 equals the uncorrected curve SE; the current body (which gives √m times it) fails.
4. **I13.** Re-read the C-TMLE derivative support row and replace `_support_rows.py:2921`'s
   numbers. Drop the three empty keys at `red_cells.py:471, 476, 509`.
5. **I14.** Compare canonical-stratified-drtmle's `ate[V=2]` paired leg with the prior record and
   replace the few-cluster design's stale `MEASURED_LIMITS` from the regenerated records.
6. **I16, seed roots.** The regeneration reruns each study on its own seeds at a new RUN. Record a
   `RunPin` for each in `test_study_seed_roots.py`. Do not reseed: a reseed changes verdicts for no
   reason, and the same seeds make the before-and-after comparison paired.
7. **I3 and I4.** At 5e, re-run and re-declare the two live witness xfails. After the regeneration,
   re-derive the other eight strict xfails' subjects and the two pins. Where one passes, remove the
   xfail and its pin; where it still fails, re-declare it with the new record's numbers and keep the
   owner. If I9 clears, `OWNED_PARAMETRIC_KEY` and `EXCEPTION_DECISIONS`
   (`test_red_cell_ledger.py:147-171`) and `ACCEPTED_BY_EXCEPTION` change in the same commit.
8. **Docs.** `docs/technical-reference/inference.md` ("Arm leverage correction"): the final
   constants, the derived counts, the clustered term, the compositions corrected, labelled and
   exempt, and that they were selected on the calibrated SE. Remove the "provisional" wording from
   `_inference_status.py` only after step 7 passes.

## 9. Decision cards for Eric

**Decided (Eric, 2026-12-20).** Every card below was answered with its recommended option:

| card | decision |
| --- | --- |
| O-1 | Go at full size, about 113 core-h (cap 130) |
| O-2 | Owned exception for J ≤ 6 over-width; those intervals stay wide |
| O-3 | Gate scale_IS only if F_is falls to 20 |
| O-4 | Gate scale_rigidQ at a sized N up to 6,000 |
| O-5 | Fix b at 0, the jackknife level; b = −1, −0.5 and 1 are read and reported |
| O-6 | Label sparse-arm longitudinal fits below the floor in 0.2.12 |

The harness (`d2_select.py`) implements these, and `impl-notes.md` records the step 5a and 5b
implementation and its departures. The timing smoke projects block C at about 74 core-h at full
size, over its 70 cap. `runner-brief.md` is a draft that assumes the cap is raised to 76, pending
that card and the implementation review (`impl-notes.md`, "Timing smoke").

**O-1. Approve step 5c's development run at about 113 core-hours?**

| option | consequence |
| --- | --- |
| Go at full size, about 113 core-h | Every ledger law and family, the C3 refit and the fresh pilots run; cap 130, and every block stops at its cap. |
| Go descoped, about 79 core-h | 5.3's descoping steps 1-4 run up front; share, crd and three-arm keys and J = 30 are forecast, not fitted; cap 92. |
| Hold step 5c | F18 proceeds on today's F5 constants and the 540 F5 reds stay red. |

Recommend **Go at full size, about 113 core-h**: the dropped laws hold the sparse-share keys the
floor table is derived on; 34 core-h is small against a red 2,400 core-h regeneration.

**O-2. If no derived shape fixes few-cluster J ≤ 6 over-width, then what?**

| option | consequence |
| --- | --- |
| Ship K2 (row count below F1) | An empirical form ships whose width jumps at 40 clusters. |
| Owned exception for J ≤ 6 over-width | Those intervals stay conservative and valid; their keys stay red under an owner. |
| Label J ≤ 6 fits sparse_arm_plugin | The claim narrows: users get labelled intervals at the fewest clusters. |

Recommend **Owned exception for J ≤ 6 over-width**: an over-wide interval is valid; K2 has no
derivation and a jump at 40; a label would withhold a valid interval.

**O-3. Should scale_IS stay gated in the revision-F18 run?**

| option | consequence |
| --- | --- |
| Gate it if F_is falls to 20 | Gated at about 3,600 draws if F_is = 20; reported otherwise. |
| Gate it at any F_is, R sized | At F_is = 40 it needs about 17,000 draws (about 20 core-h) and reads a selected 12% of fits. |
| Move it to reported | Narrows F18's approved step 7 for in-sample scale fits. |

Recommend **Gate it if F_is falls to 20**: at 20 every fit is supported and sizing is cheap; above
it the reading is a selected minority that no N makes a fair test.

**O-4. Gate a confirmed departure (scale_rigidQ) at larger N, or report it?**

| option | consequence |
| --- | --- |
| Gate at sized N up to 6,000 | Gated if a 0.90 forecast needs at most 6,000 draws (about 7 core-h); reported otherwise. |
| Gate at whatever N it needs | At a true SE/SD of 0.947 that is about 12,000 draws, about 14 core-h. |
| Report it, with its shortfall | Its SE ratio is reported, not gated, which narrows the claim on rigid-Q laws. |

Recommend **Gate at sized N up to 6,000**: the claim is a 0.92 lower end, and sizing to read it is
the guide's rule; past 6,000 the shortfall is near the bar and reporting is honest.

The 6,000 threshold was set with the held scale_rigidQ readings in view (6.2). Under O-5's
recommended option the held level is 0.960, which needs about 5,600 draws.

**O-5. Should the selection take the narrowest candidate, or keep margin in b?**

| option | consequence |
| --- | --- |
| Narrowest eligible | On dev it picks b = −1; held scale_rigidQ (0.947) then needs about 12,000 draws, so O-4 likely reports it. |
| Narrowest within 0.01, larger b | Takes the largest b within 0.01 of the narrowest mean SE/SD; on dev that is b = 0. |
| Fix b at 0 (the jackknife level) | b stays at the jackknife level; shape and κ are selected; b = −1 is read and reported. |

Recommend **Fix b at 0 (the jackknife level)**: b = 0 is the derived jackknife level that covers
D3's second-order term; b = −1 buys under 1% of width with no margin, and its held forecast fails.

**O-6. Should longitudinal sparse arms get the sparse-arm label in 0.2.12?**

| option | consequence |
| --- | --- |
| Label below F in 0.2.12 | Sparse LTMLE histories are labelled; verdicts in the longitudinal studies move at step 7. |
| Document as out of scope | Sparse-arm LTMLE intervals ship supported, uncorrected and unlabelled; only the docs say so. |

Recommend **Label below F in 0.2.12**: CLAUDE.md asks that an unsupported composition be labelled or
refused; a docs note alone ships an unflagged interval on a sparse arm.

## 10. What is not verified

- **I7's weight.** Whether learner-assessment L1's heavy weight is a design weight or an extreme
  fitted 1/ĝ. Block H's timing smoke records it. If it is 1/ĝ, R1s already moves it.
- **Block C's cost.** The main fits are measured (5.8). The replay factor of 0.6, the share3 and
  share/crd per-draw times (from the pilot's file, scaled) and the fixed_bounds times are not. The
  smoke times them, the descoping order and the stop rule hold the cap, and 5b reruns the probe on
  the runners' machines.
- **The weighted factor's clustered form.** A, B and c_S over cluster sums (4.3) reduce to vs_cl
  at w ≡ 1, where review 3 checked that the cluster form is exactly unbiased. With weights, that is
  not checked. `W_heavy_cl` tests it on coverage only; 5a has no delete-one-cluster witness.
- **The Q-term bound.** m and the df cap treat the whole variance as leverage-shrunk residual, which
  is conservative by the Q-term share. 5d reports s_R and the derived df c_S/s_R², but 0.2.12 keeps
  the bound.
- **`drtmle_known` on the strata laws** is read on the dev block at four J only; its held read is
  the regeneration's.
- **Regime contrasts that share rows** have no cross-term derivation, so they are labelled.
- **K1's continuity at 40 clusters** is a first-order argument, and it holds only where the K1 term
  is positive on both sides (4.2). The C-e widths measure it.
- **Whether the 2,400 core-hours include the few-cluster property reruns.** The 12-13 card
  estimated about 1,100 core-hours for P0-P11 and six clustered rows; F5's `r51_regen.py` list
  predates them.
- **The I10 and O-6 labels' reach.** How many registered cells of the regime, policy, MSM and
  longitudinal studies sit below F is not counted; the regeneration reads it.
- **Band-forecast keys.** The J = 5 and 7 keys, the strata `drtmle_known` keys at unfitted J, and any
  key a descoping step drops are forecast from their band, not read. The 40 jackknife keys have an
  unpaired forecast only.
- All dev numbers above are from draws that later select. They chose nothing here.

## Probes

`probes/` (run from the F18 worktree with `PYTHONPATH=src:.:<plans>/rows/X151/fixes/F18/d1`; the
records are on the two D-F18-2 output branches):

- `parity.py`: rebuilds each record's shipped interval from its pieces (`out/parity.txt`).
- `reread.py`: re-reads every dev draw at k20 under b ∈ {−1, −0.5, 0, 1} and κ on or off; writes a
  JSON that is not committed (about 17 MB).
- `summ.py`, `bands.py`: per-reading and per-band tables from that JSON (`out/summ.txt`,
  `out/bands.txt`).
- `inputs.py`: c_fac, m and the base SE, raw against k20 (`out/inputs.txt`).
- `f1binds.py`: where F1's cluster t binds (`out/f1binds.txt`).
- `passprob.py`: pass probabilities on the held block at today's constants (`out/passprob.txt`).
- `passdev.py`: the same forecast per candidate from the dev re-read (`out/passdev.txt`).
- `reread2.py`: re-reads a block (dev or held) at k20 under b ∈ {−1, −0.5, 0, 1} and the clustered
  shapes `br` (K0 at κ), `tr` (T), `rt` (K1) and `k1hi` (the upper end of the F1-only form); writes a
  JSON of about 33 MB a block that is not committed.
- `sel2.py`: per candidate, the 5.5 validity bars with n ≥ 200, the width guard, and B-1's dev
  plug-in at the registered R with the N each reading needs (`out/sel2_160.txt`, `out/sel2_20.txt`,
  `out/sel2_40.txt`, one per F_is).
- `targetsize.py`: the at-target sizing of 6.2 (`out/targetsize.txt`).
- `joint2.py`: the held read of one candidate at sized N and the family figure of 6.3, product and
  simulation (`out/joint2.txt` at the declared R, `out/joint2_target.txt` at the at-target N).
- `timing4.py`: block C's per-fit times and the targeting share of each fit (`out/timing4.txt`).
- `known_check.py`: a known-g fit's SE with the variance calibration on and off (`out/known_check.txt`).
- `cshift.py`: the cluster-level count c_fac on the few-cluster laws and the exact factor's SE shift
  (`out/cshift.txt`).
- `cost4.py`: block C's re-cost and the descoping steps from those times (`out/cost4.txt`).
