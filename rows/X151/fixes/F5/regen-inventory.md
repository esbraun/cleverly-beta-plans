# X151-F5 regeneration inventory (at the F5 code)

The committed studies that the F5 code moves, at cleverly-tmle `322e318523` on
`claude/project-thread-rnoq4v` (base `a8e33bfe`). The starting point is `probes/out/r51_regen.txt`,
which classified studies at `a8e33bfe` by estimand names in `replicates.parquet` alone. This file
reclassifies each row against what the code does. No study was regenerated, and no committed record,
threshold or floor was edited.

## What the code moves

- **Corrected:** a `TMLE` point fit with a discrete treatment, and the subclasses that go
  through `TMLE._fit_single` (`DRTMLE`, `CTMLE`, `AdaptiveIPTW`, and the Riesz point route). This
  covers stratified, weighted, two-phase, missing-outcome, clustered and repeated fits. The
  estimands are `ey[a]`, `ate`, `rr`, `or`, `att`, `atc`, `par`, `paf`, their strata, and their
  contrasts. The standard error is multiplied by sqrt(m), and the interval reads a t at the
  leverage df. On a clustered fit that df is min(reference_df, leverage df).
- **t reference only:** OVB limits and robustness values of a corrected fit read the estimate's
  `effective_df`, which is now the leverage df (unclustered) or the cap (clustered). Their standard
  error is still the uncorrected curve. The E-value limits read the corrected interval.
- **Label only:** a Riesz direct fit, or a fit with an unfitted propensity, has no arm count. It
  takes `sparse_arm_plugin` with no interval change. A fit with an arm count under 15 (cross-fit)
  or 60 (in-sample) also takes `sparse_arm_plugin`. A recorded status column can move even where
  the interval barely moves.
- **Not moved:**
  - fits over regimes, policies or shifts, incremental fits, MSMs, effect modification, learned
    rules, intermediate (CDE) levels, and missing treatment;
  - every longitudinal estimator;
  - `AdaptiveTMLE` (`atmle.py`), which builds its estimates outside `TMLE._fit_single`;
  - marginal sensitivity bounds, which keep their own `reference_df`;
  - bootstrap intervals.

## Reclassification against r51 (75 directories, about 2,377 core-h)

**Removed: the code does not move these** (about 487 core-h)

| directory | r51 core-h | reason |
| --- | --- | --- |
| adaptive_tmle_selective | 370.3 | `AdaptiveTMLE` has no correction (r51 "conditional"; resolved: no) |
| adaptive_tmle_trial | 109.9 | same estimator |
| tmle_cde | 6.1 | the fits pass `intermediate=`; CDE levels are excluded |
| refuter_calibration_longitudinal | 0.6 | LTMLE, incremental and sequential fits only; longitudinal is not corrected |

**Added: the code moves these, but r51 did not count them** (r51 read only `replicates.parquet`)

| directory | core-h | basis | why |
| --- | --- | --- | --- |
| few_cluster_floor_tmle | 61.4 | recorded; F1 G8 | its property cells (`tmle_in_sample_*`, `tmle_fold_evaluated_*`, `tmle_stacked_*`, `drtmle_known`) are clustered point fits; r51 listed it under "F1 rows F5 does not move" |
| ltmle_few_cluster | 12.2 | recorded; F1 G2 | its property cells (`tmle_in_sample`, `tmle_crossfit`, `tmle_cv_evaluation`, `drtmle_crossfit`) are clustered point `ate` fits; r51 listed it as not moved |
| omitted_variable_bound | about 9.5 | estimated, 10,000 units | the OVB limits read the leverage df (t reference only) when the fit is a corrected TMLE fit; confirm by replaying one replicate |
| omitted_variable_bound_plugin | about 228 (upper) | estimated, 239,778 units at the median rate | same; the median rate likely overstates an analytic bound; confirm by replay |
| ovb_limit_coverage | 0.3 | recorded | point rows (`O1_*`) read the leverage df; the `O2_cde_*` rows do not move |

**Label rows that r51 listed apart** (not counted there; regenerate if their records carry the
status)

| directory | core-h | note |
| --- | --- | --- |
| riesz_direct | 18.7 | the direct fits have no count, so they take `sparse_arm_plugin` |
| riesz_point | 14.7 | `D-*` direct cells: label; any analytic-Riesz cells through `TMLE`: interval moves |
| riesz_weak_overlap | 7.9 | `direct_*` cells: label; `analytic_*` cells: check by replay |

**Kept from r51 (69 directories).** Every other row of `r51_regen.txt` holds corrected point fits
and stays moved. The costs are as listed there. The mixed rows (`adaptive_iptw_pairing`,
`two_phase_tmle`, `two_phase_tmle_small`, `drtmle_composite`, `missingness_tilt_inference`) rerun
as whole declared runs. Their regimen, MSM and tilt rows reproduce, but the run is one record.
Notes on some kept rows:

- `few_cluster_point_estimands` (the primary run and the 919 core-h property record),
  `few_cluster_arm_means` and `few_cluster_adaptive_learners` move through both the multiplier and
  the clustered df cap.
- `ctmle_oat_per_arm_*` and `drtmle_oat_per_arm*`: the three-arm law's arm 2 has an in-sample count
  of about 45 at n = 1,500. That is under the in-sample floor of 60, so those in-sample cells take
  `sparse_arm_plugin`.
- `band_t_reference`, `band_t_reference_held_out`, `default_bands`, `refuter_calibration_band`: the
  band critical value now uses SE/sqrt(m), and the half-widths take m once.

## Totals (core-h)

| item | core-h |
| --- | --- |
| r51 total | 2,377 |
| removed | -487 |
| added, recorded (few_cluster_floor_tmle, ltmle_few_cluster, ovb_limit_coverage) | +74 |
| added, estimated (the two OVB studies; confirm by replay first) | +9 to +238 |
| label rows (Riesz) | +41 |
| **F5 total** | **about 2,005 to 2,243** |

## Cross-check with F1 Part 2 (`fixes/F1/runner-brief.md`, "Part 2 runner assignments")

| F1 runner | rows | moved by F5 |
| --- | --- | --- |
| G1 | clustered-unequal-cvtmle, few-cluster-confirm, few-cluster-floor-stacked, few-cluster-point-estimands (primary), few-cluster-arm-means-cross-fitted-ltmle, few-cluster-cross-fitted-ltmle, case-control-known-prevalence | yes, except the two LTMLE rows |
| G2 | clustered-few-cluster-tmle (`ltmle_few_cluster`), learned-rule-stacked | `ltmle_few_cluster` yes (new against r51); learned-rule-stacked no |
| G3 to G5 | continuous-time-longitudinal | no |
| G6, G7 | replicate-weight-tmle | yes |
| G8 | few-cluster-floor-tmle | **yes (new against r51)** |
| G9 | few-cluster-arm-means | yes |
| G10 | few-cluster-floor-cross-fitted-ltmle | no |
| G11 | few-cluster-adaptive-learners | yes |
| R0 to R11 (`property-brief.md`) | few-cluster-point-estimands property rerun | yes |

- The F1 overlap rises from r51's 1,419 core-h to about 1,493, because G8 and G2's
  `ltmle_few_cluster` are added.
- `property-brief.md` pins the library at `RUN=a8e33bfe`, which is pre-F5. A property rerun at that
  commit would have to run again after F5 lands. Moving `RUN` (and the G-runners' commit) to the
  F5 head before they start saves the second run, which is the sequencing in plan section 8,
  step 7.
- G11 was stopped (plans handoff `06603f0f`), so its 376 core-h can restart at the F5 head with no
  loss.

## Before launching

1. Replay one replicate of each "confirm by replay" row at the F5 head with
   `tests/canonical/replay_committed.py`, and drop any row whose columns reproduce.
2. Replay one replicate of a few "kept" estimated rows (for example `tmle3`, `drtmle`,
   `multi_arm_tmle3`). This confirms the se/ci change and shows whether a recorded status column
   moves.
3. The constants are provisional (`ARM_LEVERAGE_ALLOWANCE = 1`, `ARM_SUPPORT_FLOOR = 15`,
   `ARM_SUPPORT_FLOOR_IN_SAMPLE = 60`, each with a TODO). A change to any of them before the
   regeneration moves every row again, so settle them first.
