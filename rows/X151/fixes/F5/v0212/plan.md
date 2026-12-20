# X151-F5 in 0.2.12: re-select the arm-leverage multiplier on the calibrated SE

Rev 0, 2026-12-20. Plan only, for an Opus design review and then the owner (Eric). No library
code changes here, and no study draws beyond the cheap re-reads in `probes/`.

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
  (`../registered/result/`), and D7 (`../d7/result/result.md`).
- Progress notes: `../../../progress.md` ("0.2.12 F5 follow-ups", the Q3 note, and Eric's 12-13
  15:53Z and 22:43Z answers).

Every number marked **(exploratory)** comes from `probes/` in this folder. The probes fit nothing:
they re-read the D-F18-2 dev and held records. Dev records select later in this plan, so a dev
number is a design input here, not evidence for the claim.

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
are the minimum over its arms.

On the F18 branch both counts already read the **calibrated** variance propensity
(`_arm_leverage.py:300-306`: `variance.mean` when calibration is on). So "a count that reads
calibrated weights" is already shipped by F18. This plan does not add it; it re-selects the
constants that sit on top of it.

## 2. Inventory: every over-width and F5-owned item

The ledger `CLAIMS["X151-F5"]` (`tests/studies/evidence/red_cells.py:1202`) holds **540 red keys**
on the F18 branch. By study (read with the library's own `red_cells.CLAIMS`):

| study | kind | keys |
| --- | --- | --- |
| few-cluster-arm-means | property | 313 |
| few-cluster-floor-stacked | property / truth | 85 / 1 |
| few-cluster-point-estimands | property (the Q3 raised floor keys) / truth | 62 / 1 |
| few-cluster-floor-tmle | property | 46 |
| few-cluster-fold-variance | property / truth | 16 / 3 |
| case-control-known-prevalence | property | 3 |
| case-control-known-prevalence-small | truth | 1 |
| clustered-unequal-cvtmle | property | 2 |
| stacked-mar-arm-indexed-cvtmle | property | 2 |
| ctmle-oat-per-arm-parametric | property (also `ACCEPTED_BY_EXCEPTION`, `red_cells.py:203-216`) | 1 |
| learner-assessment-point, learner-assessment-reassignment | truth | 1, 1 |
| canonical-stratified-drtmle | paired | 1 |
| adaptive-iptw-pairing | accounting | 1 |

The table below gives each item, its evidence, its mechanism and where it is handled. "Selection"
means this study's candidates must move it. "Regen" means its verdict is re-read in step 7's
library-wide regeneration, with no selection of its own. "Small fix" means a separate change in the
same 0.2.12 PR.

| # | item | evidence | mechanism | handled by |
| --- | --- | --- | --- | --- |
| I1 | Few-cluster over-width | `tests/canonical/few_cluster_floor_stacked/properties.csv`, `t_reference` positives: median SE ratio 1.34-1.52 (equal10) and 1.43-1.70 (unequal_informative) at J = 4-10; 1.18-1.20 at J = 20; 1.09 at J = 39; shown coverage 0.96-0.99. Pre-F5 0.93-0.99 (progress 12-13 15:40Z). Property shards P0-P11: 1.21-1.42 at J ≤ 10 | κ = 2.42 was selected by D6 on ~100-cluster laws. At few clusters F1 already reads t(K_eff − 2); κ/c_fac prices the same small-count t term again. The refit of 25 draws a cell showed the multiplier is the whole jump (median ×1.70 at equal10 J = 8) | **Selection** (κ form and size, block C) |
| I2 | Few-cluster controls and floor routes | 313 + 85 + 46 + 16 property keys; `iid_t_control`, `deflated_control`, `cluster_jackknife` candidates fail because the positive they are read against is over-wide | follows from I1 | **Regen**, after I1 |
| I3 | Q3 package floors | `few_cluster_point_estimands/point-floors.csv` raises 62 keys (up to 30-40 clusters) on IID-control reds alone. Strict xfail `test_the_package_tables_are_the_floor_table` (`tests/unit/test_few_cluster_point_estimands_record.py:150`), pinned by `test_every_raise_over_the_package_tables_is_over_width` (:200) | follows from I1; positive SE ratio past the clause-2 ceiling 1.20 | **Regen**: re-derive the floor table; if no key is raised, remove the xfail and the pin; else re-declare the package floors |
| I4 | F5-owned strict xfails in few-cluster tests (the "6 X54 xfails"; the branch has 9) | `test_few_cluster_floor_design.py:1377, 1768, 2376`; `test_few_cluster_floor_stacked_design.py:289`; `test_few_cluster_arm_means_design.py:684`; `test_fold_training_floor.py:62`; `test_few_cluster_fold_variance_design.py:744, 771`; plus I3's | each reason names a value moved by F5's widening (boundary SE-ratio SD 0.18, routes, the 3.63-SD witness) | **Regen**: re-declare each against the regenerated record, in the same PR |
| I5 | Clustered-unequal-cvtmle | `cluster_robust_fold_evaluated_cluster_covariate` SE ratio 1.05-1.11 and its IID control (progress 12-13 16:40Z) | κ at moderate cluster counts | **Selection** (block C reading) |
| I6 | Case-control known prevalence, design II j2 | `case_control_design_ii_j2_{ate,ey1,rr}` SE ratio 1.039-1.048, 99% upper 1.071-1.083 over 1.07; prior record 1.00-1.01; empirical SE unchanged (progress 12-13 17:20Z) | heavy known design weights: c_fac reads vs on h = w/g, which F5's own plan calls a conservative bound below the derived weighted count (`../plan.md` 6b.7 item 3, "Weighted fits") | **Selection** (count form C2, block H) |
| I7 | Learner assessment L1/ate (reassignment and point) | reassignment: SE ratio 1.041 → 1.135, coverage 0.958 → 0.986, n = 1000; point: 1.155, 99% to 1.231 past the 1.20 screen (progress 12-19 01:40Z) | heavy arm weights (Kish-small) on an unclustered law; whether the weight is a design weight or an extreme 1/ĝ is not checked yet (section 10) | **Selection** (block H) |
| I8 | Stacked-mar-arm-indexed-cvtmle, 2 cells | `l3_ate_low`, `l3_rr_low` learned nuisances, SE-ratio 99% upper 1.0714 / 1.0737 over 1.07; F5 raised SE 0.45%; coverage 0.957 / 0.961 (progress 12-13 07:10Z) | contrast factor reads the minimum count over arms (conservative bound, `../plan.md` 6b.7 item 3, "Contrasts") | **Selection** (count form C3, block H reading) |
| I9 | ctmle-oat kappa_cubic ATE | SE ratio 1.068, 99% 1.054-1.082 over 1.07; coverage 0.961 (`red_cells.py:203-216`) | same as I8, on a contrast | **Selection** (C3; block H reading) |
| I10 | MSM coefficients do not take the multiplier | progress 12-14 handoff; `with_arm_leverage` corrects only built-in arm stems (`_arm_leverage.py:443-446`) | MSM coefficients read the same inverse-propensity weights without the correction | **Small fix** (section 8) |
| I11 | `multiplier.py` band critical value | `src/cleverly/inference/multiplier.py:1693` standardizes the per-draw curves by `_band_std_error` (which carries √m); the single-draw path (:937) and the replicate path (:1671) use `_critical_std_error` (√m divided out, :1295-1313) | on a repeated-split band the critical value shrinks by about √m and the half-width multiplies it back, so the band loses the multiplier: an under-width, not an over-width | **Small fix** |
| I12 | `replicate.py` `_plugin_variance` | `src/cleverly/inference/replicate.py:726`, used at :835 | the diagnostic `influence_variance` reads `estimate.variance`; the docstring says "before any supplement". If the leverage record is applied first, the diagnostic carries √m | **Small fix** (verify order first) |
| I13 | Stale C-TMLE derivative numbers and empty ledger keys | `src/cleverly/_support_rows.py:2921` prints "coverage 0.9263, SE ratio 0.9318"; `red_cells.py:471, 476, 509` hold empty keys `ctmle-derivative-coverage-draws`, `strata-boundary-mean`, `F4-calibration-draws` | stale text after the regeneration | **Small fix** |
| I14 | canonical-stratified-drtmle `stratified_both_correct/ate[V=2]` | paired calibration leg 0.0618 against 0.05 (progress 12-13 16:40Z); stale `MEASURED_LIMITS` in the few-cluster design | DRTMLE takes R1s (F18 D5), so this moves | **Regen**: compare with the prior record; small fix to the stale limits |
| I15 | adaptive-iptw-pairing hook agreement | accounting red, pending rerun L-A2R | AdaptiveIPTW keeps its own g (F18 D5) | **Regen** |
| I16 | Shared seed roots | `tests/unit/test_study_seed_roots.py` (`SHARED_ROOTS` at :183, `RunPin` at :86) | the regeneration reruns studies on their own seeds | **Small fix**: record `RunPin`s for the regenerated same-seed reruns; do not reseed (section 8) |
| I17 | Findings F15 (ATT near floor), F16 (steep tails), F17 (L0.01) | await Eric's acceptance | residual families below the floors | **Regen**: re-read under the final constants; not selected here |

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
| b | b's stated job (learner shrinkage) moved into the base SE | every b in {−1, −0.5, 0, 1} passes D-F18-2's bars on the sparse pool; lowest SE/SD at b = −1 is 0.943 (ATT30_0.8_noid ATE), above the bar read with its SE (`probes/out/summ.txt`) |
| κ | D6 chose κ to lift the clustered stratum from about 0.94; R1s lifts the base SE on the same fits | at κ = 0 the clustered stratum (c_fac < 20 ≤ c_lab) reads 0.954 at b = 0 (99% lower 0.944, n 3,064), against 0.964 at κ = 2.42; clustered readings fall from SE/SD 1.05-1.15 to 1.00-1.10 (`probes/out/bands.txt`, `summ.txt`) |
| F | the near-floor bands it was set on now read higher | arm-mean band [20, 26.7) 0.966 (n 3,802), contrasts 0.965 (n 3,795), at b = 0 |
| F_is = 160 | it exists because in-sample g overfits a sparse arm (F18 plan section 6); R1s addresses that cause | in-sample fits, labels ignored: [20, 40) 0.955 (raw today 0.914, n 3,424), [40, 80) 0.956 (raw 0.936), [80, 160) 0.955 (raw 0.943) (`probes/out/bands.txt` and the raw column computed with it) |
| F_att = 24 | D7 chose 24 because [20, 40) read 0.937 at 20 | pooled ATT, bar and witness cells: [20, 24) 0.951 (n 347), [24, 32) 0.951 (n 1,083) |
| k_min = 20 | chosen on today's multiplier (F18 step 4 says re-read it) | re-read after the selection (section 5.7) |

These readings decide nothing. They show that each constant can move and which way. They also
show one design problem in F18 step 7: **the gated cell `scale_IS` has no supported EY1 or ATE
fits at F_is = 160** (its c_lab is about 34). A gate on it fails with n = 0. Either F_is falls below
its count, or `scale_IS` becomes reported (section 6).

## 4. Candidate remedies

### 4.1 The allowance b, on the calibrated SE

Theory (`../plan.md` 6b.2): the fluctuation's residuals are shrunk by their leverage, so the plug-in
variance has relative bias −1/c. HC2 (factor 1 + 1/c, b = −1) removes that bias. HC3 (1 + 2/c,
b = 0) is also the delete-one jackknife and covers the second-order term (the negative correlation
of V̂ with |error| that D3 showed). b > 0 was an empirical allowance for learner shrinkage. R1s
fixes the variance's level on every level set and, by Cauchy-Schwarz across level sets, is exact
with one level set and conservative with more (F18 plan section 3). It does nothing about residual
shrinkage, so the leverage term is still needed. It does cover what b > 0 was for.

- **Grid:** b ∈ {−1, −0.5, 0, 1}. b = −1 is the HC2 level. It was short on D3 (hc2t, `../plan.md`
  6b.2), but D3 had no level calibration. b = 1 is kept as the margin above HC3.
- **Prediction:** the selected b is at most 0. On the sparse pool every b passes, and the
  narrowest is b = −1 (exploratory). The new blocks (W, C, H below) and the band rules decide
  whether it holds.

### 4.2 The clustered term κ

Theory. The cluster-summed variance has Satterthwaite df near c_fac (`../plan.md` 6b.3). Its t
penalty is about κ/c with κ = (z² + 1)/2. D6 added that whole term to the variance because, on its
~100-cluster laws, the reference read the row count. Two things changed. F1 now reads t(K_eff − 2)
whenever it sets a cluster reference, and on the sparse pool F1's t already binds on 33-95% of the
fits in the sparse clustered cells (`probes/out/f1binds.txt`: L0.04_id 0.95, L0.03_id 0.69,
L-id and ATT30-id about 0.35; scale_L0.0065_id and iid_equal100 0). Where it binds, κ prices the
t penalty twice. Three forms:

| id | form | theory | prediction |
| --- | --- | --- | --- |
| K0 | today: κ/c_fac added, whatever the reference | none for the double count | few-cluster SE ratio stays 1.3-1.7 at J ≤ 10 |
| K1 | **reference-aware**: add κ·(1/c_fac − 1/(df_ref + 1))₊, with df_ref the F1 cluster reference df (∞ when F1 sets none) | the t term the reference does not already carry. With no F1 reference it equals K0 (D6's laws keep D6's term). Where F1's df ≤ c_fac − 1 it is 0 | removes κ at few clusters; the SE falls by √((1 + 2/c)/(1 + 4.42/c)), 0.79-0.90 for c from 2 to 8, so the J ≤ 10 SE ratios 1.34-1.70 become about 1.1-1.5. K1 alone may leave the smallest J above the 1.20 ceiling |
| K2 | K1, and where F1 sets a reference the factor reads the **row** count, not c_fac | F1's V3 is a delete-one-cluster (CV3-type) variance; at few clusters with treatment varying by row, the measured pre-F5 SE ratio was 0.93-0.99, so the cluster-level leverage term looks largely carried by V3 already. This is a reading, not a derivation | few-cluster SE ratio near the pre-F5 0.93-0.99 times 1 + 1/c_row; risk: a sparse arm at few clusters loses its correction |

κ size: {0, 1.21, 2.42} under K1. (κ = 0 makes K1, K0 and "no term" the same.) The 12-13 card's
alternative "label and df only at few clusters" is not a candidate: it drops a correction the
sparse clustered stratum needs on the pool (stratum 0.964 → 0.954 at κ = 0) and labels nothing
new, so it does not reduce width where the label is not stamped.

### 4.3 The factor counts: two conservative bounds F5 itself flagged

F5's plan (6b.7 item 3) chose two **conservative bounds** in place of derived counts. Both now
show up as over-width reds.

- **C3, contrasts.** Today a contrast reads the minimum count over its arms. The derived factor
  is 1 + 2(s/c₁ + (1 − s)/c₀), with s the treated arm's share of the IC variance. F5 measured
  the share-weighted count 3-30% larger (median ×1.08). On the dev re-read, contrasts are the
  widest readings: L0.04_id ATE 1.149 against EY1 1.111 and EY0 1.086; ATT30_0.85_id ATE 1.145.
  I8 and I9 are contrasts.
- **C2, weighted fits.** With observation weights w, the derived relative bias is
  −2Σw³h⁴/(Σwh²·Σw²h²) + Σw²h⁴/(Σwh²)² (h the clever covariate). vs on w/g understates the derived
  count by a median ×1.23-1.49 (F5's numbers). I6 is a weighted, known-design-weight fit.

Both are derived, not tuned. With w ≡ 1 C2 equals today's count exactly, and with one arm C3 does
(nonzero witnesses for the unit tests: a weighted law, and an ATE with unequal arm shares). The
label count c_lab and the df are unchanged by both.

### 4.4 The floors

F ∈ {15, 20, 25}; F_att ∈ {20, 24, 28, 32} (never below F); F_is on the rungs {20, 40, 80, 160}.
The prediction (exploratory, section 3): F stays 20 or falls to 15; F_att falls to 20 (it equals F);
F_is falls to 20 or 40. The weighted in-sample W family drove D5's F_is failures (`../d5/result/
result.md`: IS_L0.02_noid, W0.03, W, IS_L0.05_noid ATT) and is not in the D-F18-2 pool, so block W
is needed before F_is can move.

### 4.5 Rejected

- **Drop t(c − 1).** It is an allowance for the outcome fit's df, not derived (`../plan.md`
  6b.2), but it is small where c is large and it is what keeps the near-floor bands up. Not a
  candidate.
- **Bootstrap or refit jackknife for the arm term.** It reads the leverage itself but costs a
  refit per replicate; F5 already exempts refit routes (`influence.py:3127-3128`, `apply_leverage`).
- **A width cap.** It caps a symptom. The candidates above remove causes.

### 4.6 Recommended route

1. Keep m = 1 + (2 + b + clustered term)/c and t(min(F1 df, c_lab − 1)).
2. Replace the two conservative counts by the derived ones (C2, C3). Decision card V2.
3. Make the clustered term reference-aware (K1) and select its size, with K2 as a measured
   alternative. Decision card V3.
4. Re-select b, then F, F_att and F_is, on the calibrated SE, by the rule in section 5.6, with an
   over-width bar. Decision card V1.
5. Re-read k_min = 20 under the final constants on the same draws.

## 5. The selection study (D-F5-12)

### 5.1 What the records must hold

A candidate is read by post-processing when each record holds: psi; the raw IC SE (`se_ic`); the
shipped multiplier and its pieces (c_fac, c_lab, the allowance, `scales_variance`); the final df;
and, for a MOVER difference, its arms' records. The D-F18-2 records hold all of these
(`../../F18/d1/d1_select.py`, `_read`).

**Parity, checked (exploratory, `probes/parity.py`, `out/parity.txt`).** From (psi, se_ic, mult,
df) the probe rebuilds the shipped interval of every record it read: 16,440 records (the first 10
draws of every unit file, both shards, `raw` and `k20`), max error below 1e-8. The shapes are:
range-logit for an unclustered mean; correlated MOVER for an unclustered difference (arms at the
difference's multiplier and df, correlation from the three raw variances); the identity t for the
ATT and for every clustered estimate. `probes/reread.py` then re-reads all 22,200 dev draws at k20
with parity 2.8e-16.

What the D-F18-2 records lack:

- **F1's own reference df** (only the capped df is stored). K1 and K2 need it on clustered fits.
- **The row count of a clustered factor** (stored only as c_lab, which equals it except on the
  ATT), and the derived counts C2 and C3. C3 can be emulated from the arms' `se_ic`
  (s = se₁²/(se₁² + se₀²)), but only a parity check against the implemented rule makes that exact.

### 5.2 Library work before any draw (step 5a)

On `claude/x151-f18-calibrated-g`, with today's defaults unchanged:

- Module constants for the candidates: `CLUSTER_ARM_SHAPE` ("bracket", "reference", "row_below_f1")
  replacing `CLUSTER_ARM_TRANSFER`; `ARM_COUNT_FORM` ("bound", "derived") for C2 and C3. Remove
  `CLUSTER_ARM_TRANSFER` and `CLUSTER_ARM_LABEL` if the selection drops them (no aliases).
- `LeverageCorrection` stores F1's df, the row factor count, and both count forms, so every record
  carries them.
- Unit tests with nonzero witnesses: K1 is 0 when F1's df ≤ c_fac − 1 and equals K0 with no F1
  reference, and a mutation that ignores the reference fails; C2 equals vs at w ≡ 1 and differs on
  a weighted law; C3 equals the minimum with one arm and differs at unequal shares; a mutation
  that swaps the arms fails.
- Join `tests/docs_map.py` and `tests/tiers.py` if a module is added.

### 5.3 Blocks, cells and draws

Every block fits each draw once and replays the variants `raw`, `known` (closed-form laws), `k5`,
`k10` and `k20`, as `d1_select.py` does. Every (b, κ, shape, count form, floor) candidate is a
post-processing of those records. Dev seeds select; held seeds forecast.

| block | cells | draws | new fits? |
| --- | --- | --- | --- |
| S | the 37 D-F18-2 cells (sparse-arm-support gated cells, the 5 scale cells, D7's witnesses) | 600 dev + 600 held each, on `[18, 5, ...]` / `[18, 6, ...]` | **none**: re-read the committed records |
| S′ | S's 11 clustered cells refitted with extended records (F1 df, row factor count); a 50-draw parity subset of every S cell for C3 | 1,200 a clustered cell; 50 a cell | yes, on the same seeds as S |
| W | the weighted and in-sample gaps: W, W0.03, W0.08, W0.16 (in sample, weighted), IS_L0.05_noid, C4 (weighted); and F18 step 7's new cells without dev data: `A3_ATT`, `ladder_n4000` | 600 dev + 600 held | yes |
| C | few-cluster: laws equal10, unequal_informative (floor-stacked), equal10_arms, unequal_arms (arm-means) at J ∈ {4, 6, 8, 10, 15, 20, 30, 39}; families TMLE in sample (estimated g), TMLE fold-evaluated (estimated g), DRTMLE (known g); the `t_reference` positive and its IID control; plus clustered-unequal-cvtmle's `cluster_robust` cell | 600 dev + 600 held per (law, J, family) | yes |
| H | heavy weights and contrast reds: case-control design II j2 (ATE, EY1, RR); learner-assessment L1 ATE (reassignment law); stacked-mar `l3_ate_low`, `l3_rr_low` (learned nuisances); ctmle-oat `kappa_cubic` ATE | 600 dev + 600 held | yes |

Block C runs under R1s too. With k_min counted in treated clusters, an arm with fewer than k_min
treated clusters calibrates to one level set (F18 plan 4.1, merge rule 3): a global level rescale of
the variance weights that keeps ĝ's shape. That is a change on every few-cluster fit, so block C
cannot reuse the committed few-cluster records, which store no counts
(`few_cluster_floor_stacked/property-replicates.parquet` has `std_error` and `half_width` only).

### 5.4 Readings

- **Bar readings** (as D-F18-2): the study's gated calibration and coverage readings, its ATT pool
  ATT readings, EY1 and the ATE on the scale cells; block W's gated readings (EY1, ATE, ATT where
  carried); block H's readings named in section 2.
- **Block C readings** are pooled, to keep the count of bars small: per law × family × J band
  ({4-6}, {7-10}, {11-20}, {21-39}), the positive's shown fits over its estimands. About 48
  readings of 2,400-3,600 fits each. The IID control's reading is the over-width clause its study
  gates (clause 2 of the few-cluster rule).
- **Witness readings** (D7's rule only): as in D-F18-2.

### 5.5 Bars, each read with its SE (Eric 2026-12-19 23:50Z)

| bar | a reading fails only if |
| --- | --- |
| coverage | the one-sided 95% Clopper-Pearson upper bound of supported coverage < 0.940 |
| SE/SD | point + 1.28·SE < 0.97 (SE from 2,000 bootstrap resamples, as `sparse_arm_support.se_ratio`) |
| over-width (new; card V1) | point − 1.28·SE > U, with U = 1.10 |
| near-floor bands | per group (arm means, contrasts), supported fits with c_lab in [F, 4F/3) and in [F, 2F): 99% Clopper-Pearson lower end < 0.92 (the registered `BANDS` bar) |
| clustered stratum | supported fits with c_fac < F ≤ c_lab, pooled per group: 99% lower end < 0.935 (`STRATUM_BAR`) |
| ATT pool | D7's rule 2': Holm against 0.945 rejects, or a band's 99% lower end < 0.92 |
| pooled coverage | pooled supported coverage over the common readings < 0.945 |
| unaffected rise | on readings F18 does not affect (raw SE/SD within 0.03 of known g), the median SE/SD rises more than 0.03 over raw |
| control share, rule 3' (a) | law-average share of control fits with c_lab ≥ floor < 0.99 |
| control width, rule 3' (b) | `iid_equal100_noid` width multiplier median > 1.02 or 90th percentile > 1.06 |

What a false failure costs, per reading, at R = 600 (n ≈ 600 supported) and a ratio SE of about 0.03:

- coverage at a true 0.950: fails when the point is under about 0.924, P ≈ 0.002;
- SE/SD: fails when the point is under 0.932; P ≈ 0.012 at a true 1.00 and 0.002 at 1.02;
- over-width at U = 1.10: fails when the point is over 1.138; P ≈ 0.002 at a true 1.05 and 0.03 at
  1.08.

At the levels D-F18-2 measured (SE/SD 1.00-1.05 on most bars) the expected count of false
failures over about 140 bar readings is under 0.5.

### 5.6 The rule (fixed before any new draw is read)

Selection reads the dev block only. Steps, in order:

1. **(b, κ form, κ size).** Candidates: b ∈ {−1, −0.5, 0, 1} × {K0 at 2.42, K1 at 0, 1.21 and 2.42,
   K2 at 1.21 and 2.42}, with the count form fixed by card V2 and the floors at today's values. A
   candidate passes when no bar of 5.5 fails on blocks S, S′, W, C and H. Among passing candidates
   take the one with the smallest pooled mean SE/SD over the readings every candidate reads (the
   narrowest valid interval). Ties go to the smaller b, then to K1 over K2, then to the smaller κ.
2. **F, then F_att, then F_is**, at the chosen (b, κ): the smallest F, then the smallest F_att ≥ F,
   at which that value and every larger grid value pass the bars restricted to fits at or above it
   (D7's monotone rule). F_is: the smallest rung r of {20, 40, 80, 160} at which the in-sample
   group, restricted to fits with c_lab ≥ r, passes the coverage, SE/SD and band bars.
3. **k_min re-read** (F18 step 4): at the final constants, re-run D-F18-2's rule over k ∈ {1, 5, 10,
   20} on blocks S, S′ and W (and C, where clusters bind). If 20 still passes, keep it; else take the
   smallest k that passes, and repeat steps 1-2 once at that k. A second change returns the plan to
   review.
4. **D7's witness rule** (F18 plan 4.2) at the final constants over both blocks.
5. **No pass.** If no candidate in step 1 passes, take the fewest failures, then the narrowest, and
   return to review with the failures listed (as `d1_select.select`'s fallback). Nothing ships.

Each step's output goes into `select.json` with the per-reading numbers, the over-width shares
(fits whose SE exceeds the cell's SD by 15%), and the quantiles of the largest calibrated weight
over the auto ceiling.

### 5.7 Held-out forecast for step 6

After step 1-4 the held-out block is read once at the final constants. Its readings file step 6's
forecast on the M5 reading (section 6). A gated reading whose forecast pass probability is under
0.80 gets 1,200 more held-out draws before filing (a "top-up"), because at 600 draws the
forecast's own uncertainty dominates (section 6). The top-up selects nothing.

### 5.8 Cost

Measured costs from D-F18-2 (`../../F18/d1/runner-brief.md`): about 0.25 s a draw (clustered
three-estimand cells), 2.3 s (cells with the ATT), 3.8-4.6 s (n = 8,000 scale cells), all
variants. Few-cluster fits take 0.03 s a main fit (`few_cluster_floor_stacked/pilot-timing.csv`).

| item | core-hours |
| --- | --- |
| S: re-read of the committed records | 0.2 |
| S′: 11 clustered cells × 1,200 draws, plus the C3 parity subset | about 3.5 |
| W: 6 cells × 1,200 at about 2.3 s, `A3_ATT` 1,200 at about 6 s, `ladder_n4000` 1,200 at about 2 s | about 7.5 |
| C: 4 laws × 8 J × 3 families × 1,200, at about 0.3 s a draw with variants (timed first) | about 10 (cap 12) |
| H: 5 readings × 1,200; learner-assessment and C-TMLE fits are the unknowns (timed first) | about 5 (cap 8) |
| held-out top-ups | up to 6 |
| **total** | **about 32, cap 40** |

Two Sonnet runners with 4 cores each, about 4-5 hours of wall time, under a runner brief like
`../../F18/d1/runner-brief.md`. A timing smoke (20 draws a cell) precedes the run.

## 6. M5: which reading the step-6 and step-7 gates use

**The conflict.** The registered study's code passes a gate on its **99% lower end**:

- coverage passes when its 99% Clopper-Pearson lower end is at least `COVERAGE_BAR` = 0.92
  (`coverage()["pass"]`, `tests/studies/sparse_arm_support.py:1354-1360`; bars at :229-231);
- the SE ratio passes when its 99% percentile-bootstrap lower end is at least `RATIO_BAR` = 0.92
  (`ratio_pass`, :1379-1392);
- the stratum reads its lower end against `STRATUM_BAR` = 0.935.

F18 step 7 wrote its new cells' gates as points ("coverage ≥ 0.935 and shipped SE/SD ≥ 0.93") and
computed its pass probability (0.34) on points.

**Settled: every gate of the revision-F18 run uses the registered reading, the 99% lower ends**
(card V4). Reasons: it is what the code runs; it reads each bar with its SE, as Eric chose for the
development rule; and one study should not read two kinds of bar.

What it changes, at N = 2,000 fits:

| clause | lower-end reading passes when the point is about | P(pass) at the truth |
| --- | --- | --- |
| coverage, lower end ≥ 0.92 | ≥ 0.933 | 0.9998 at 0.950; 0.92 at 0.940 |
| SE ratio, lower end ≥ 0.92 | ≥ 0.962 (ratio SE about 0.016) | 0.99 at 1.00; 0.86 at 0.98; 0.69 at 0.97 |
| point coverage ≥ 0.935 (step 7 text) | ≥ 0.935 | 0.999 at 0.950; 0.85 at 0.940 |
| point SE/SD ≥ 0.93 (step 7 text) | ≥ 0.93 | 0.99 at 0.97 |

So the lower-end reading is slightly looser on coverage and **stricter on the SE ratio**: a cell
needs a true SE/SD of about 0.98 or more to pass with high probability. That is why the selection's
narrowest-valid preference (5.6 step 1) must be checked against the forecast (5.7), and why the
top-up exists.

**Pass probabilities on that reading, today** (k = 20, today's multiplier, D-F18-2's held-out
block, the study's own predictive formulas `p_coverage` and `p_ratio`; `probes/passprob.py`,
`out/passprob.txt`). These are refiled at step 6 under the final constants.

| new gated cell (F18 step 7) | coverage / SE ratio (held) | P, lower-end reading | P, point reading |
| --- | --- | --- | --- |
| scale_L0.0065_noid EY1 / ATE | 0.958 / 0.993; 0.957 / 1.003 | 0.838 / 0.890 | 0.968 / 0.975 |
| scale_L0.0065_id EY1 / ATE | 0.975 / 1.076; 0.970 / 1.073 | 0.999 / 0.999 | 1.000 / 1.000 |
| scale_rigidQ EY1 / ATE | 0.950 / 0.960; 0.950 / 0.968 | 0.423 / 0.484 | 0.744 / 0.785 |
| scale_noise30 EY1 / ATE | 0.973 / 1.080; 0.978 / 1.079 | 1.000 / 1.000 | 1.000 / 1.000 |
| scale_IS EY1 / ATE | no supported fit at F_is = 160 | fails (n = 0) | fails (n = 0) |
| **joint of the 8 readable** | | **0.152** | **0.552** |

- The binding clause is scale_rigidQ's SE ratio: 0.960 / 0.968 on the held block (1.045 on dev, a
  difference of about two SEs). Its P(ratio) is 0.47 / 0.53.
- The existing gated readings (CALIBRATION and COVERAGE) multiply to about 0.39 on the lower-end
  reading. Every reading is between 0.62 (IS_S0.03_3 ATT) and 1.00.
- A joint figure over about 40 readings forecast from 600 draws each is low even for a calibrated
  study: each reading's forecast carries its own uncertainty. The registered F5 run passed every
  gate after the amendment (`../registered/result/summary-report-amended.txt`). So step 6 files the
  per-reading probabilities and the joint, tops up the weak readings (5.7), and asks the owner
  (card V5) for the bar the joint must meet.
- **scale_IS.** If the selection lowers F_is to at most 20 or 40, scale_IS's EY1 and ATE are read
  (dev: coverage 0.950, SE/SD 0.97-0.98 at b = −1 to 0, P on the lower-end reading 0.48-0.65
  (exploratory, `out/passdev.txt`)). If F_is stays above its c_lab, scale_IS moves to reported in
  step 6's declaration.

## 7. Sequence and costs

| step | what | who | core-hours |
| --- | --- | --- | --- |
| 5a | library candidates and extended records (5.2), unit tests, `nox -s docs` | implementer, then Opus implementation review | 0 |
| 5b | harness `d2_select.py` (extends `d1_select.py`: blocks S′, W, C, H; the rule of 5.6; parity checks), runner brief | planner, then Opus design review **before any new draw** | 0 |
| 5c | timing smoke, then the run | 2 Sonnet runners | about 32 (cap 40) |
| 5d | select (dev), k_min re-read, D7 re-read, held-out readings, top-ups | row thread | under 1 |
| 5e | constants with provenance comments on the F18 branch; this plan's results file | implementer | 0 |
| 6 | sparse-arm-support declaration, revision F18, carrying F5's replacement: new cells, gates on the lower-end reading, forecasts from 5.7 | planner, then Opus design review | 0 |
| 7 | one registered run (F18 step 7's cells and controls) | runners | about 14, plus the SuperLearner row (about 83, `../plan.md` 6b.6) |
| 7 | one library-wide regeneration for R1s and F5's replacement together (F18 D10) | runners | about 2,400 (F5 `probes/r51_regen.py`; F18 D2) |
| 7 | re-read the regen outcomes of section 2 (I2-I4, I14, I15, I17); re-declare the strict xfails and package floors | row thread | 0 |

The selection and its development compute need Eric's go (as D6 did for D-F18-2). Nothing in
step 5 changes a shipped default until 5e.

## 8. Separate small fixes in the same 0.2.12 PR

Each fix has a nonzero witness or a mutation control (CLAUDE.md, "Scientific changes"). None is
selected by the study; each one's studies move only through step 7's regeneration.

1. **I11, the band critical value.** `multiplier.py:1693` reads `_band_std_error`; read
   `_critical_std_error`, as :937 and :1671 do. Witness: a two-draw band on an estimate with
   m = 1.5, whose half-width must equal the single-draw band's (√m once); a mutation reading
   `_band_std_error` fails.
2. **I10, MSM coefficients.** Apply the correction at the contrast rule (the count form of card V2
   over the arms the MSM's design reads) and the label below the floor, through
   `with_arm_leverage`, or refuse with `NO_ARM_COUNT_REASON` where no arm count exists. Witness: a
   sparse-arm MSM fit whose coefficient SE takes √m; a mutation that skips it fails.
3. **I12, `_plugin_variance`.** First check whether `apply_leverage` runs before the replicate
   route builds its record. If it does, divide the multiplier out (the docstring's "before any
   supplement"). Witness: a linearized replicate fit with m ≠ 1.
4. **I13.** Re-read the C-TMLE derivative support row and replace `_support_rows.py:2921`'s
   numbers. Drop the three empty keys at `red_cells.py:471, 476, 509`.
5. **I14.** Compare canonical-stratified-drtmle's `ate[V=2]` paired leg with the prior record and
   replace the few-cluster design's stale `MEASURED_LIMITS` from the regenerated records.
6. **I16, seed roots.** The regeneration reruns each study on its own seeds at a new RUN. Record a
   `RunPin` for each in `test_study_seed_roots.py`. Do not reseed: a reseed changes verdicts for no
   reason, and the same seeds make the before-and-after comparison paired.
7. **I3 and I4.** After the regeneration, re-derive each strict xfail's subject. Where it passes,
   remove the xfail and its pin test; where it still fails, re-declare the value with the new
   record's numbers and keep the owner.
8. **Docs.** `docs/technical-reference/inference.md` ("Arm leverage correction"): the final
   constants, the count forms, the clustered term, and that they were selected on the calibrated
   SE. Remove the "provisional" wording from `_inference_status.py` only after step 7 passes.

## 9. Decision cards for Eric

**V1. Should the selection fail a candidate for over-width?**
1. *Yes, at SE/SD 1.10, read with its SE.* A reading fails only if SE/SD − 1.28·SE > 1.10; the
   registered run reports over-width and does not gate it.
2. *No, report only.* The narrowest-valid rule alone picks the candidate; an over-wide cell can
   ship if every candidate is wider.
3. *Yes, and gate it in the registered run too.* Adds a new registered gate (99% upper end of the
   SE ratio at most 1.20); more ways for the run to fail.

Recommend 1: Eric's 0.2.12 goal for the owned reds is to remove the over-width, and a bar read with
its SE fails a candidate only on clear evidence.

**V2. Replace the two conservative counts by the derived ones?**
1. *Derived counts.* Weighted fits read the weighted leverage count, and contrasts the
   share-weighted count; both are F5's own derivations, and unweighted one-arm fits are unchanged.
2. *Keep the bounds.* Today's counts stay; case-control, stacked-mar and the C-TMLE ATE stay
   over-wide unless b or κ moves.
3. *Select between them.* Each becomes a selection factor, which adds candidates to a rule that
   should only tune what theory leaves open.

Recommend 1: the bounds were chosen as conservative stand-ins for counts F5 had already derived,
and they are the cause of reds I6, I8 and I9.

**V3. How should the clustered term read F1's cluster t?**
1. *Reference-aware (K1), with K2 measured.* The term adds only the t penalty F1's reference does
   not carry; it equals D6's term where F1 sets none; size from {0, 1.21, 2.42}.
2. *Keep D6's constant term, re-select its size.* Few-cluster fits keep the double count at any
   size above 0.
3. *Label and df only at few clusters.* Drops the correction where F1's t applies, with no theory
   that the label is needed there.

Recommend 1: at few clusters F1's t(K_eff − 2) already prices the small-count t term that κ adds
again, which is the cause of I1-I5.

**V4. Which reading do the revision-F18 gates use (M5)?**
1. *The registered reading: 99% lower ends.* Coverage and SE ratio pass at a lower end of 0.92,
   the stratum at 0.935, as the code already runs; F18 step 7's point text is withdrawn.
2. *Points for the new cells.* Coverage ≥ 0.935 and SE/SD ≥ 0.93 for the F18 cells only; the study
   then reads two kinds of bar.
3. *Lower ends, SE ratio reported for the new cells.* Fewer ways to fail, but no gate on the
   shortfall F18 exists to fix.

Recommend 1: one study, one reading, the one the code runs; the forecasts are filed on it.

**V5. What joint forecast must the registered run reach before it runs?**
1. *Every gated reading at least 0.80, after top-ups; the joint is reported.* Weak readings get
   more held-out draws; the run goes ahead when each reading clears 0.80.
2. *A joint of at least 0.5.* About 40 readings forecast from 600 draws each rarely reach it even
   in a calibrated study, so this means many more held-out draws.
3. *No bar.* Run once the declaration is reviewed; a red cell then needs an amendment.

Recommend 1: a per-reading bar targets the cells that are actually at risk (scale_rigidQ today),
and the joint of many forecasts is dominated by forecast noise.

## 10. What is not verified

- **I7's weight.** Whether learner-assessment L1's heavy weight is a design weight or an extreme
  fitted 1/ĝ. The 20-draw timing smoke of block H records it. If it is 1/ĝ, R1s already moves it.
- **Block C's cost.** 0.3 s a draw is an estimate; few-cluster fits with refit jackknives can be
  slower. The smoke times it before the run, and the cap stops it.
- **K2's premise.** That F1's V3 carries the cluster-level fluctuation leverage at few clusters is
  read from the pre-F5 SE ratios (0.93-0.99), not derived.
- **Whether the 2,400 core-hours include the few-cluster property reruns.** The 12-13 card
  estimated about 1,100 core-hours for P0-P11 and six clustered rows; F5's `r51_regen.py` list
  predates them.
- **I11's direction.** Read from the code, not run. The witness test settles it.
- **C3 by emulation.** s from the arms' SEs is an approximation until the parity subset (S′)
  checks it against the implemented rule.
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
- `passprob.py`: M5 pass probabilities from the held-out forecast (`out/passprob.txt`).
- `passdev.py`: the same forecast per candidate from the dev re-read (`out/passdev.txt`).
