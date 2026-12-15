# X151-F5 regeneration inventory (at the F5 code)

**Historical.** Superseded by `../regen/inventory.md` and `../regen/runner-brief.md`; do not run
from this file.

**Joint run:** `../regen/inventory.md` and `../regen/runner-brief.md` (2026-12-10) carry this
inventory forward to the F5 head with F1 Part 2 and assign runners.

The committed studies that the F5 code moves, at cleverly-tmle `4081fe7676` on
`claude/project-thread-rnoq4v` (base `a8e33bfe`). `4081fe7676` reapplies the leverage record on a
linearized replicate restamp, stops a MOVER contrast of corrected means from taking the multiplier
twice, and names the multiplier in the influence plot; it moves no row below beyond what is
already counted. An earlier revision of this file read `322e318523`; the commits since then add the marginal sensitivity bounds (`5e2248df60`) and the
targeted missingness tilt (`a2d585bb04`) to what moves, keep a sparse refit's value in the
jackknife and the replicate refit (`50ea159045`), and change tests and documentation only. The starting point is `probes/out/r51_regen.txt`,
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
- **Through the bounded estimate:** the marginal sensitivity bounds take the bounded estimate's
  multiplier on both limits and, on a clustered fit, its capped df (`5e2248df60`). The targeted
  missingness tilt applies each reported estimate's record to the combined tilted estimates, so
  the tilt at zero reproduces the reported interval (`a2d585bb04`). A truncation sweep and the
  risk-ratio sweep derived from it apply the correction at each bound's counts.
- **Refit routes:** a cluster jackknife or a replicate refit takes the df cap only, and a refit
  estimate under the arm floor keeps its interval under `sparse_arm_plugin` (`50ea159045`).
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
  - `AdaptiveTMLE` (`atmle.py`), which builds its estimates outside `TMLE._fit_single`. Confirmed
    at code time: `tests/unit/test_atmle_workflow.py::test_the_fit_is_outside_the_arm_leverage_scope`
    asserts every estimate has no leverage record (owner F44 (e), plan 6b.7 item 8);
  - learned-rule OVB limits (`learned_rule_ovb_limits`), whose estimands are learned rules;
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
| marginal_bound_limit_coverage | 7.1 | recorded (`run.log`) | its `ate_lower`/`ate_upper` limits of a cross-fitted two-arm `TMLE` fit now take the bounded estimate's multiplier (`5e2248df60`); r51 classified by estimand name and the bound names did not match; at n of at least 8,000 the change is small, but every recorded limit moves |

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
as whole declared runs. Their regimen and MSM rows reproduce, but the run is one record. The
`missingness_tilt_inference` tilt rows (`ate[gamma=...]` and the rest) now move too, through
`a2d585bb04`; its cost (1.4 core-h) was already counted.
Notes on some kept rows:

- `few_cluster_point_estimands` (the primary run and the 919 core-h property record),
  `few_cluster_arm_means` and `few_cluster_adaptive_learners` move through both the multiplier and
  the clustered df cap.
- `ctmle_oat_per_arm_*` and `drtmle_oat_per_arm*`: the three-arm law's arm 2 has an in-sample count
  of about 45 at n = 1,500. That is under the in-sample floor of 60, so those in-sample cells take
  `sparse_arm_plugin`.
  **Blocker for the three `ctmle_oat_per_arm_parametric*` runners.** Their `fit_cleverly` raises
  `DataError` on any status other than `influence_curve`, and each manifest declares that an
  admitted fit whose estimate has another status is a failed replicate. Under F5 every in-sample
  three-arm replicate would fail on arm 2. Admitting `sparse_arm_plugin` is a change to a declared
  rule, so it was not made here; it needs a decision before these studies regenerate. The
  recommendation is to admit it: `stack_failure_plugin` is withheld and takes precedence, so
  `sparse_arm_plugin` implies the stack succeeded. Until then three tests of
  `test_ctmle_oat_per_arm_parametric_extensions_study_design.py` fail
  (`test_the_primary_phase_fits_the_names_it_transcribes`,
  `test_a_replicate_reads_every_cell_of_its_group`,
  `test_the_generated_design_verdict_reads_both_contrasts_of_both_arms`).
  **Resolved at tmle `be3d6cce`:** the label is admitted, recorded per row (`sparse_arm`) and
  reported per cell, and the gates still read every shown interval; the three tests pass.
  `regen/runner-brief.md` (Before launch 2) gives the reasoning. The label is not deterministic
  per cell: a probe of the registered seeds labels 0 to 100% of a cell's replicates.
- `band_t_reference`, `band_t_reference_held_out`, `default_bands`, `refuter_calibration_band`: the
  band critical value now uses SE/sqrt(m), and the half-widths take m once.

## Totals (core-h)

| item | core-h |
| --- | --- |
| r51 total | 2,377 |
| removed | -487 |
| added, recorded (few_cluster_floor_tmle, ltmle_few_cluster, ovb_limit_coverage) | +74 |
| added, recorded (marginal_bound_limit_coverage) | +7 |
| added, estimated (the two OVB studies; confirm by replay first; the low end counts them as reproducing) | 0 to +238 |
| label rows (Riesz) | +41 |
| **F5 total** | **about 2,012 to 2,250** |

Checked and not added: `learned_rule_ovb_limits` (learned rules), `evalue_limit_coverage` (already
kept from r51), and no committed study calls `truncation_curve()` or the derived risk-ratio sweep.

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
  `ltmle_few_cluster` are added. The commits since `322e318523` add no F1 row: the marginal
  bounds and the tilt are in no F1 runner's list.
- `property-brief.md` pins the library at `RUN=a8e33bfe`, which is pre-F5. A property rerun at that
  commit would have to run again after F5 lands. Moving `RUN` (and the G-runners' commit) to the
  F5 head before they start saves the second run, which is the sequencing in plan section 8,
  step 7.
- G11 was stopped (plans handoff `06603f0f`), so its 376 core-h can restart at the F5 head with no
  loss.

## Joint total with F1 Part 2

F1 Part 2 is about 1,539 core-h (`fixes/F1/runner-brief.md` and `property-brief.md`). Of it, about
1,493 core-h is a row F5 also moves (the table above, including `few-cluster-confirm`, which has
no directory and so is not in the F5 total). The F1 rows F5 does not move are
`continuous_time_longitudinal` (16), `learned_rule_stacked` (8.7), `few_cluster_arm_means_ltmle`
(4.8), `few_cluster_crossfit_ltmle` (0.9) and `few_cluster_floor_ltmle` (19), about 49 core-h.

| sequencing | core-h |
| --- | --- |
| **one regeneration at the F5 head** (F5 total + the 49 F1-only + 1.5 `few-cluster-confirm`) | **about 2,063 to 2,301** |
| F1 at `a8e33bfe` first, then F5 (F1 1,539 + F5 total) | about 3,551 to 3,789 |
| saved by sequencing F5's code before F1's runs | about 1,490 |

The upper ends carry the unreplayed OVB estimate (up to +238); replaying it first is step 1 below.

## Before launching

1. Replay one replicate of each "confirm by replay" row at the F5 head with
   `tests/canonical/replay_committed.py`, and drop any row whose columns reproduce.
2. Replay one replicate of a few "kept" estimated rows (for example `tmle3`, `drtmle`,
   `multi_arm_tmle3`). This confirms the se/ci change and shows whether a recorded status column
   moves.
3. The constants are provisional (`ARM_LEVERAGE_ALLOWANCE = 1`, `ARM_SUPPORT_FLOOR = 15`,
   `ARM_SUPPORT_FLOOR_IN_SAMPLE = 60`, each with a TODO). A change to any of them before the
   regeneration moves every row again, so settle them first.
