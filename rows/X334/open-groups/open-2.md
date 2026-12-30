# X334: the 88 groups over the limit of 3 core-hours

Read on 2026-12-30 at 15:00 UTC from the working files of the running study build (`readings.csv` and the `cost-*.csv` tables), without touching the run.

## In short

- **74 of the 88 groups, in 35 sets and 6 studies, are not at the cloud machines.** They need about 831 core-hours by the projection below. The other 14 are the 7 sets of [README.md](README.md), about 88 core-hours.
- **The 74 are not new.** Their cost tables were written on the evening of 2026-12-29. README.md says that its table lists every group above the limit. That is wrong: it left out these six studies.
- **The projections come from timed fits, not from a fixed guess.** For each set the build timed one fit, with a seed of its own, in process seconds, and multiplied by the number of keys. One fit is little, and it holds first-use costs. On the cloud machines two sets have run at about two thirds of it: `sdr-mtp-up` 14.4 seconds per key in place of 20.7 (794 keys) and `mtp-crossfit` 4.1 in place of 6.3 (4,053 keys), if four processes ran without a pause. At that rate the 831 would be about 560.
- **By its text, the plan needs all 88 before the merge.** Every one has a gate on the SE. Section 5 says "Length and SE gates: all replicates are refitted", says that a prefix is not exact, and stops the merge when a `supported` row turns red. The limit of 3 core-hours is in the brief of the build, not in the plan. `ledger.py` also writes no "Recorded before" row for a study while one of its groups is open. Leaving a set out is therefore a change of the plan.

## If the plan is to be changed

`registered-margins.csv` gives for each group the mean factor (new SE over old) that turns its verdict, and the factor of 20 draws under rev 15, which adds the hidden part to every fit. The flag adds it only above 1.3, so on the same draw the factor with the flag is never larger. Twenty draws settle nothing, but they rank the groups:

| class | meaning | sets | groups | core-hours |
|---|---|---|---|---|
| **close** | the upper limit of the mean factor on the 20 draws reaches the turning point | 4 | 6 of 16 | 115.2 |
| open | it stays below, mostly with nothing added in any of the 20 draws | 26 | 53 | 630.3 |
| no turn | no mean factor up to 1.5 turns the gate | 3 | 3 | 28.0 |
| red already | the committed verdict is red, so it cannot turn red | 2 | 2 | 57.7 |

The four close sets hold the contrasts `mix vs mixlast` and, for the sequential estimator, `respond vs low`, at five visits. Plan section 5 names the same ones: "close, so the refit decides". They come first in any order. The last two classes, 85.7 core-hours, can stop no merge; they only complete the record.

`mtp-boundaries` takes 351 of the 831 core-hours, 310 of them in six calibration cells of 26,400 keys each.

## The sets

A set is paid for once, whatever the number of its groups. `open_groups.py` in this folder now knows the 35 names, and their cost tables are in `studies-build/`. One key was fitted here for one set of each study (`cat-k3`, `bin-k3`, `sdr-binary-k4`, `dropout-folds1`, `bounds-p1-calibration`, `vector-mixed`): estimate and standard error equal the committed row within 1e-15. The other 29 sets were not tried. Peak memory was not measured.

The commands are those of README.md. The folders to add to the checkout are `long_horizon_categorical_ltmle`, `long_horizon_ltmle`, `long_horizon_sdr`, `longitudinal_incremental_dropout`, `mtp_boundaries` and `vector_mtp`, 77 MB together.

| set | study | open groups | keys | seconds of the timed fit | core-hours | class | file stem |
|---|---|---|---|---|---|---|---|
| `cat-k3` | long-horizon-categorical-ltmle | 4 | 2,000 | 18.4 | 10.2 | open | `long-horizon-categorical-ltmle-b39f75c05d` |
| `cat-k4` | long-horizon-categorical-ltmle | 4 | 2,000 | 59.9 | 33.3 | open | `long-horizon-categorical-ltmle-22472d2485` |
| `cat-k5` | long-horizon-categorical-ltmle | 4 | 2,000 | 113.0 | 62.8 | open, **close** | `long-horizon-categorical-ltmle-30cd1f607b` |
| `cat-k5-mix` | long-horizon-categorical-ltmle | 1 | 2,000 | 54.6 | 30.3 | open | `long-horizon-categorical-ltmle-002a0ee9fb` |
| `cat-k5-crossfit` | long-horizon-categorical-ltmle | 4 | 2,000 | 30.9 | 17.2 | open, **close** | `long-horizon-categorical-ltmle-ac87d0e16b` |
| `bin-k3` | long-horizon-ltmle | 1 | 3,000 | 7.7 | 6.4 | open | `long-horizon-ltmle-752739dde1` |
| `bin-k4` | long-horizon-ltmle | 1 | 3,000 | 11.9 | 9.9 | open | `long-horizon-ltmle-1fbd4f7e5f` |
| `bin-k5` | long-horizon-ltmle | 4 | 3,000 | 52.1 | 43.4 | open | `long-horizon-ltmle-93de8bfbe8` |
| `sdr-binary-k4` | long-horizon-sdr | 2 | 1,200 | 10.2 | 3.4 | open | `long-horizon-sdr-1672949032` |
| `sdr-binary-k5` | long-horizon-sdr | 2 | 1,200 | 25.6 | 8.5 | open | `long-horizon-sdr-e8157eae23` |
| `sdr-categorical-k5` | long-horizon-sdr | 4 | 1,200 | 80.8 | 26.9 | open, **close** | `long-horizon-sdr-759ab1c17a` |
| `sdr-categorical-k5-crossfit` | long-horizon-sdr | 4 | 1,200 | 24.8 | 8.2 | open, **close** | `long-horizon-sdr-2d7dc1aded` |
| `sdr-categorical-k5-mix` | long-horizon-sdr | 1 | 1,200 | 41.3 | 13.8 | open | `long-horizon-sdr-3807b9abee` |
| `sdr-policy-k5` | long-horizon-sdr | 2 | 1,200 | 33.1 | 11.0 | open | `long-horizon-sdr-fd4f216921` |
| `sdr-policy-k5-mix` | long-horizon-sdr | 2 | 1,200 | 57.5 | 19.2 | open | `long-horizon-sdr-18e8bb90f6` |
| `dropout-folds1` | longitudinal-incremental-dropout | 4 | 1,000 | 18.3 | 5.1 | open | `longitudinal-incremental-dropout-f362b40854` |
| `dropout-folds5` | longitudinal-incremental-dropout | 4 | 1,000 | 43.5 | 12.1 | open | `longitudinal-incremental-dropout-09d93906e9` |
| `dropout-competing` | longitudinal-incremental-dropout | 1 | 3,000 | 55.5 | 46.2 | red already | `longitudinal-incremental-dropout-be0dda93bd` |
| `dropout-survival` | longitudinal-incremental-dropout | 2 | 3,000 | 36.4 | 30.3 | open | `longitudinal-incremental-dropout-d12d36217f` |
| `bounds-boundaries-ltmle` | mtp-boundaries | 4 | 1,000 | 38.8 | 10.8 | open | `mtp-boundaries-6b32e00800` |
| `bounds-boundaries-sdr` | mtp-boundaries | 4 | 1,000 | 21.7 | 6.0 | open | `mtp-boundaries-06cb3bbac3` |
| `bounds-atom-ltmle` | mtp-boundaries | 1 | 1,000 | 26.5 | 7.3 | open | `mtp-boundaries-0f9af6d30b` |
| `bounds-atom-sdr` | mtp-boundaries | 1 | 1,000 | 20.1 | 5.6 | open | `mtp-boundaries-5aa4b55764` |
| `bounds-p1-calibration` | mtp-boundaries | 1 | 26,400 | 5.1 | 37.4 | open | `mtp-boundaries-d4148c9503` |
| `bounds-p2-calibration` | mtp-boundaries | 1 | 26,400 | 5.0 | 36.7 | open | `mtp-boundaries-fe74c48982` |
| `bounds-p3-calibration` | mtp-boundaries | 1 | 26,400 | 4.9 | 36.0 | open | `mtp-boundaries-38f718fdd4` |
| `bounds-p4-calibration` | mtp-boundaries | 1 | 26,400 | 16.9 | 124.1 | open | `mtp-boundaries-71ab8d0f70` |
| `bounds-p5-calibration` | mtp-boundaries | 1 | 26,400 | 5.0 | 36.7 | open | `mtp-boundaries-9daad34e42` |
| `bounds-p4-sdr-calibration` | mtp-boundaries | 1 | 3,000 | 13.8 | 11.5 | red already | `mtp-boundaries-6082a5ccfd` |
| `bounds-p5-sdr-calibration` | mtp-boundaries | 1 | 26,400 | 5.4 | 39.4 | open | `mtp-boundaries-06167dfadc` |
| `vector-mixed` | vector-mtp | 2 | 1,000 | 20.9 | 5.8 | open | `vector-mtp-dbd5a8cbe5` |
| `vector-calibration` | vector-mtp | 1 | 9,600 | 17.9 | 47.7 | open | `vector-mtp-8e02b37547` |
| `vector-both-correct` | vector-mtp | 1 | 2,000 | 18.4 | 10.2 | no turn | `vector-mtp-0fa2b61cc2` |
| `vector-outcome-correct` | vector-mtp | 1 | 2,000 | 16.5 | 9.2 | no turn | `vector-mtp-4cdb8b19e7` |
| `vector-outcome-wrong` | vector-mtp | 1 | 2,000 | 15.5 | 8.6 | no turn | `vector-mtp-5bc37b702f` |

## The groups

"Label" is the label of the timed fit. "Turns at", "mean", "upper" and "largest" are the columns `needed`, `mean`, `upper` and `largest` of `registered-margins.csv`, on 20 draws under rev 15.

| set | number | group | label | turns at | mean | upper | largest | class |
|---|---|---|---|---|---|---|---|---|
| `cat-k3` | 0 | `categorical_k3/ate_regimen[mix vs low]` | supported | 1.156 | 1.000 | 1.000 | 1.000 | open |
| `cat-k3` | 1 | `categorical_k3/ate_regimen[mix vs mixlast]` | experimental | 1.143 | 1.000 | 1.000 | 1.000 | open |
| `cat-k3` | 2 | `categorical_k3/ate_regimen[mixlast vs low]` | supported | 1.166 | 1.000 | 1.000 | 1.000 | open |
| `cat-k3` | 3 | `categorical_k3/ate_regimen[respond vs low]` | supported | 1.158 | 1.000 | 1.000 | 1.000 | open |
| `cat-k4` | 0 | `categorical_k4/ate_regimen[mix vs low]` | supported | 1.164 | 1.000 | 1.000 | 1.000 | open |
| `cat-k4` | 1 | `categorical_k4/ate_regimen[mix vs mixlast]` | experimental | 1.165 | 1.006 | 1.018 | 1.054 | open |
| `cat-k4` | 2 | `categorical_k4/ate_regimen[mixlast vs low]` | supported | 1.177 | 1.000 | 1.000 | 1.000 | open |
| `cat-k4` | 3 | `categorical_k4/ate_regimen[respond vs low]` | supported | 1.159 | 1.000 | 1.000 | 1.000 | open |
| `cat-k5` | 0 | `categorical_k5/ate_regimen[mix vs low]` | supported | 1.199 | 1.001 | 1.002 | 1.009 | open |
| `cat-k5` | 1 | `categorical_k5/ate_regimen[mix vs mixlast]` | experimental | 1.172 | 1.149 | 1.264 | 1.400 | **close** |
| `cat-k5` | 2 | `categorical_k5/ate_regimen[mixlast vs low]` | supported | 1.191 | 1.000 | 1.000 | 1.000 | open |
| `cat-k5` | 3 | `categorical_k5/ate_regimen[respond vs low]` | supported | 1.165 | 1.026 | 1.058 | 1.130 | open |
| `cat-k5-mix` | 0 | `categorical_k5_mix/ate_regimen[mix vs low]` | supported | 1.147 | 1.000 | 1.000 | 1.000 | open |
| `cat-k5-crossfit` | 0 | `categorical_k5_crossfit/ate_regimen[mix vs low]` | supported | 1.194 | 1.001 | 1.002 | 1.008 | open |
| `cat-k5-crossfit` | 1 | `categorical_k5_crossfit/ate_regimen[mix vs mixlast]` | experimental | 1.173 | 1.148 | 1.263 | 1.394 | **close** |
| `cat-k5-crossfit` | 2 | `categorical_k5_crossfit/ate_regimen[mixlast vs low]` | supported | 1.187 | 1.000 | 1.000 | 1.000 | open |
| `cat-k5-crossfit` | 3 | `categorical_k5_crossfit/ate_regimen[respond vs low]` | supported | 1.160 | 1.028 | 1.061 | 1.125 | open |
| `bin-k3` | 0 | `binary_k3/ate_regimen[respond vs never]` | supported | 1.161 | 1.000 | 1.000 | 1.000 | open |
| `bin-k4` | 0 | `binary_k4/ate_regimen[respond vs never]` | supported | 1.160 | 1.000 | 1.000 | 1.000 | open |
| `bin-k5` | 0 | `binary_k5/ate_regimen[coin vs coinlast]` | experimental | 1.164 | 1.000 | 1.000 | 1.000 | open |
| `bin-k5` | 1 | `binary_k5/ate_regimen[coin vs never]` | supported | 1.118 | 1.000 | 1.000 | 1.000 | open |
| `bin-k5` | 2 | `binary_k5/ate_regimen[coinlast vs never]` | experimental | 1.112 | 1.000 | 1.000 | 1.000 | open |
| `bin-k5` | 3 | `binary_k5/ate_regimen[respond vs never]` | supported | 1.135 | 1.000 | 1.000 | 1.000 | open |
| `sdr-binary-k4` | 0 | `sdr_binary_k4/ate_regimen[coin vs never]` | supported | 1.154 | 1.000 | 1.000 | 1.000 | open |
| `sdr-binary-k4` | 1 | `sdr_binary_k4/ate_regimen[respond vs never]` | supported | 1.167 | 1.000 | 1.000 | 1.000 | open |
| `sdr-binary-k5` | 0 | `sdr_binary_k5/ate_regimen[coin vs never]` | supported | 1.134 | 1.000 | 1.000 | 1.000 | open |
| `sdr-binary-k5` | 1 | `sdr_binary_k5/ate_regimen[respond vs never]` | supported | 1.130 | 1.000 | 1.000 | 1.000 | open |
| `sdr-categorical-k5` | 0 | `sdr_categorical_k5/ate_regimen[mix vs low]` | supported | 1.126 | 1.006 | 1.016 | 1.035 | open |
| `sdr-categorical-k5` | 1 | `sdr_categorical_k5/ate_regimen[mix vs mixlast]` | experimental | 1.105 | 1.151 | 1.263 | 1.417 | **close** |
| `sdr-categorical-k5` | 2 | `sdr_categorical_k5/ate_regimen[mixlast vs low]` | supported | 1.139 | 1.002 | 1.012 | 1.048 | open |
| `sdr-categorical-k5` | 3 | `sdr_categorical_k5/ate_regimen[respond vs low]` | supported | 1.127 | 1.092 | 1.193 | 1.464 | **close** |
| `sdr-categorical-k5-crossfit` | 0 | `sdr_categorical_k5_crossfit/ate_regimen[mix vs low]` | supported | 1.123 | 1.006 | 1.016 | 1.035 | open |
| `sdr-categorical-k5-crossfit` | 1 | `sdr_categorical_k5_crossfit/ate_regimen[mix vs mixlast]` | experimental | 1.104 | 1.151 | 1.263 | 1.417 | **close** |
| `sdr-categorical-k5-crossfit` | 2 | `sdr_categorical_k5_crossfit/ate_regimen[mixlast vs low]` | supported | 1.138 | 1.002 | 1.011 | 1.047 | open |
| `sdr-categorical-k5-crossfit` | 3 | `sdr_categorical_k5_crossfit/ate_regimen[respond vs low]` | supported | 1.128 | 1.094 | 1.194 | 1.469 | **close** |
| `sdr-categorical-k5-mix` | 0 | `sdr_categorical_k5_mix/ate_regimen[mix vs low]` | supported | 1.134 | 1.001 | 1.006 | 1.019 | open |
| `sdr-policy-k5` | 0 | `sdr_policy_k5/ate_regimen[mix vs low]` | supported | 1.158 | 1.002 | 1.009 | 1.035 | open |
| `sdr-policy-k5` | 1 | `sdr_policy_k5/ate_regimen[taper vs mix]` | experimental | 1.180 | 1.007 | 1.032 | 1.131 | open |
| `sdr-policy-k5-mix` | 0 | `sdr_policy_k5_mix/ate_regimen[mix vs low]` | supported | 1.150 | 1.000 | 1.002 | 1.006 | open |
| `sdr-policy-k5-mix` | 1 | `sdr_policy_k5_mix/ate_regimen[taper vs mix]` | experimental | 1.155 | 1.000 | 1.002 | 1.008 | open |
| `dropout-folds1` | 1 | `survival_folds_1/ate_regimen[odds x0.5 vs natural course @ t=2]` | supported | 1.167 | 1.000 | 1.000 | 1.000 | open |
| `dropout-folds1` | 2 | `survival_folds_1/ate_regimen[odds x0.5 vs natural course @ t=3]` | supported | 1.153 | 1.000 | 1.000 | 1.000 | open |
| `dropout-folds1` | 4 | `survival_folds_1/ate_regimen[odds x2 vs natural course @ t=2]` | supported | 1.170 | 1.000 | 1.000 | 1.000 | open |
| `dropout-folds1` | 5 | `survival_folds_1/ate_regimen[odds x2 vs natural course @ t=3]` | supported | 1.167 | 1.000 | 1.000 | 1.000 | open |
| `dropout-folds5` | 1 | `survival_folds_5/ate_regimen[odds x0.5 vs natural course @ t=2]` | supported | 1.171 | 1.000 | 1.000 | 1.000 | open |
| `dropout-folds5` | 2 | `survival_folds_5/ate_regimen[odds x0.5 vs natural course @ t=3]` | supported | 1.162 | 1.000 | 1.000 | 1.000 | open |
| `dropout-folds5` | 4 | `survival_folds_5/ate_regimen[odds x2 vs natural course @ t=2]` | supported | 1.148 | 1.000 | 1.000 | 1.000 | open |
| `dropout-folds5` | 5 | `survival_folds_5/ate_regimen[odds x2 vs natural course @ t=3]` | supported | 1.144 | 1.000 | 1.000 | 1.000 | open |
| `dropout-competing` | 0 | `interval_calibration/competing_contrast_x2_h3__correctly_specified` | supported | none up to 1.5 | 1.000 | 1.000 | 1.000 | red already |
| `dropout-survival` | 0 | `interval_calibration/survival_contrast_x2_h3__correctly_specified` | supported | 1.020 | 1.000 | 1.000 | 1.000 | open |
| `dropout-survival` | 1 | `interval_calibration/survival_contrast_x2_h3_in_sample__correctly_specified` | supported | 1.020 | 1.000 | 1.000 | 1.000 | open |
| `bounds-boundaries-ltmle` | 0 | `boundaries_ltmle/ate_regimen[p1 vs natural]` | supported | 1.124 | 1.000 | 1.000 | 1.000 | open |
| `bounds-boundaries-ltmle` | 1 | `boundaries_ltmle/ate_regimen[p2 vs natural]` | supported | 1.095 | 1.000 | 1.000 | 1.000 | open |
| `bounds-boundaries-ltmle` | 2 | `boundaries_ltmle/ate_regimen[p3 vs natural]` | supported | 1.126 | 1.000 | 1.000 | 1.000 | open |
| `bounds-boundaries-ltmle` | 3 | `boundaries_ltmle/ate_regimen[p4 vs natural]` | supported | 1.228 | 1.028 | 1.097 | 1.284 | open |
| `bounds-boundaries-sdr` | 0 | `boundaries_sdr/ate_regimen[p1 vs natural]` | supported | 1.123 | 1.000 | 1.000 | 1.000 | open |
| `bounds-boundaries-sdr` | 1 | `boundaries_sdr/ate_regimen[p2 vs natural]` | supported | 1.094 | 1.000 | 1.000 | 1.000 | open |
| `bounds-boundaries-sdr` | 2 | `boundaries_sdr/ate_regimen[p3 vs natural]` | supported | 1.123 | 1.000 | 1.000 | 1.000 | open |
| `bounds-boundaries-sdr` | 3 | `boundaries_sdr/ate_regimen[p4 vs natural]` | supported | 1.226 | 1.021 | 1.073 | 1.209 | open |
| `bounds-atom-ltmle` | 0 | `atom_ltmle/ate_regimen[p5 vs natural]` | supported | 1.104 | 1.000 | 1.000 | 1.000 | open |
| `bounds-atom-sdr` | 0 | `atom_sdr/ate_regimen[p5 vs natural]` | supported | 1.105 | 1.000 | 1.000 | 1.000 | open |
| `bounds-p1-calibration` | 0 | `interval_calibration/p1__correctly_specified` | supported | 1.075 | 1.000 | 1.000 | 1.000 | open |
| `bounds-p2-calibration` | 0 | `interval_calibration/p2__correctly_specified` | supported | 1.075 | 1.000 | 1.000 | 1.000 | open |
| `bounds-p3-calibration` | 0 | `interval_calibration/p3__correctly_specified` | supported | 1.075 | 1.000 | 1.000 | 1.000 | open |
| `bounds-p4-calibration` | 0 | `interval_calibration/p4__correctly_specified` | supported | 1.150 | 1.021 | 1.083 | 1.304 | open |
| `bounds-p5-calibration` | 0 | `interval_calibration/p5__correctly_specified` | supported | 1.100 | 1.005 | 1.019 | 1.066 | open |
| `bounds-p4-sdr-calibration` | 0 | `interval_calibration/p4_sdr__correctly_specified` | supported | 1.030 | 1.004 | 1.017 | 1.067 | red already |
| `bounds-p5-sdr-calibration` | 0 | `interval_calibration/p5_sdr__correctly_specified` | supported | 1.075 | 1.016 | 1.065 | 1.251 | open |
| `vector-mixed` | 0 | `longitudinal_vector_mixed/ate_regimen[dose up vs natural course]` | supported | 1.110 | 1.002 | 1.008 | 1.032 | open |
| `vector-mixed` | 1 | `longitudinal_vector_mixed/ate_regimen[flag scaled vs natural course]` | supported | 1.137 | 1.000 | 1.000 | 1.000 | open |
| `vector-calibration` | 0 | `interval_calibration/longitudinal_vector_density__correctly_specified` | supported | 1.075 | 1.000 | 1.000 | 1.000 | open |
| `vector-both-correct` | 0 | `double_robustness/longitudinal_vector_density__both_correct` | supported | none up to 1.5 | 1.000 | 1.000 | 1.000 | no turn |
| `vector-outcome-correct` | 0 | `double_robustness/longitudinal_vector_density__outcome_correct` | supported | none up to 1.5 | 1.027 | 1.073 | 1.214 | no turn |
| `vector-outcome-wrong` | 0 | `double_robustness/longitudinal_vector_density__outcome_wrong` | supported | none up to 1.5 | 1.000 | 1.000 | 1.000 | no turn |
