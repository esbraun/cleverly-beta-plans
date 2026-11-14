# mtp-density-tails: runner-ready cells

Per-fit seconds are the median of the two-draw smoke (one process per fit, OMP 1, 3 processes on a 4-vCPU box). CPU-h = R x s / 3600. Not committed.

## Property fit sets (declared run)

Checkpoints: under the declared run's scratch `checkpoints/` (or `DIR` of a cloud part), one `.pkl.gz` per key; a part's `DIR` contents are copied into the declared run's scratch `checkpoints/` before it starts.

| family | stream | n | R | s/fit | CPU-h | command |
| --- | --- | --- | --- | --- | --- | --- |
| interval_calibration | density_G | 2000 | 3200 | 0.12 | 0.1 | declared run |
| interval_calibration | density_T | 2000 | 3200 | 0.08 | 0.1 | declared run |
| interval_calibration | density_C | 2000 | 3200 | 0.11 | 0.1 | declared run |
| interval_calibration | density_S | 2000 | 3200 | 0.17 | 0.2 | declared run |
| interval_calibration | density_B | 2000 | 3200 | 0.13 | 0.1 | declared run |
| interval_calibration | density_U | 2000 | 3200 | 0.18 | 0.2 | declared run |
| interval_calibration | dr_G | 8000 | 3200 | 0.77 | 0.7 | declared run |
| interval_calibration | dr_T | 8000 | 3200 | 0.59 | 0.5 | declared run |
| interval_calibration | dr_G_both_wrong | 8000 | 1000 | 0.97 | 0.3 | declared run |
| interval_calibration | dr_T_both_wrong | 8000 | 1000 | 0.45 | 0.1 | declared run |
| interval_calibration | dr_G_pre_fix | 8000 | 1000 | 0.02 | 0.0 | declared run |
| interval_calibration | classifier_G | 2000 | 3200 | 53.09 | 47.2 | declared run |
| interval_calibration | classifier_T | 2000 | 3200 | 60.91 | 54.1 | declared run |
| interval_calibration | classifier_S | 2000 | 3200 | 49.98 | 44.4 | declared run |
| interval_calibration | classifier_dr_G | 2000 | 400 | 54.15 | 6.0 | declared run |
| interval_calibration | classifier_dr_T | 2000 | 400 | 61.09 | 6.8 | declared run |
| interval_calibration | classifier_dr_G_both_wrong | 2000 | 400 | 79.90 | 8.9 | declared run |
| interval_calibration | longitudinal_LTMLE | 2000 | 3200 | 121.33 | 107.8 | `python -m tests.studies.mtp_density_tails_properties --jobs 4 --parts DIR --streams longitudinal_LTMLE --replicates 0:1067`; `python -m tests.studies.mtp_density_tails_properties --jobs 4 --parts DIR --streams longitudinal_LTMLE --replicates 1067:2133`; `python -m tests.studies.mtp_density_tails_properties --jobs 4 --parts DIR --streams longitudinal_LTMLE --replicates 2133:3200` |
| interval_calibration | longitudinal_SDR | 2000 | 3200 | 244.49 | 217.3 | `python -m tests.studies.mtp_density_tails_properties --jobs 4 --parts DIR --streams longitudinal_SDR --replicates 0:640`; `python -m tests.studies.mtp_density_tails_properties --jobs 4 --parts DIR --streams longitudinal_SDR --replicates 640:1280`; `python -m tests.studies.mtp_density_tails_properties --jobs 4 --parts DIR --streams longitudinal_SDR --replicates 1280:1920`; `python -m tests.studies.mtp_density_tails_properties --jobs 4 --parts DIR --streams longitudinal_SDR --replicates 1920:2560`; `python -m tests.studies.mtp_density_tails_properties --jobs 4 --parts DIR --streams longitudinal_SDR --replicates 2560:3200` |
| ic_gap | G_n_2000 | 2000 | 80 | 0.13 | 0.0 | declared run |
| ic_gap | G_n_20000 | 20000 | 30 | 2.25 | 0.0 | declared run |
| ic_gap | T_n_2000 | 2000 | 80 | 0.07 | 0.0 | declared run |
| ic_gap | T_n_20000 | 20000 | 30 | 1.31 | 0.0 | declared run |
| ic_gap | C_n_2000 | 2000 | 80 | 0.10 | 0.0 | declared run |
| ic_gap | C_n_20000 | 20000 | 30 | 1.27 | 0.0 | declared run |
| ic_gap | B_n_2000 | 2000 | 80 | 0.14 | 0.0 | declared run |
| ic_gap | B_n_20000 | 20000 | 30 | 2.27 | 0.0 | declared run |
| ic_gap | U_n_2000 | 2000 | 80 | 0.14 | 0.0 | declared run |
| ic_gap | U_n_20000 | 20000 | 30 | 2.58 | 0.0 | declared run |
| ic_gap | S_n_2000 | 2000 | 80 | 0.17 | 0.0 | declared run |
| ic_gap | S_n_20000 | 20000 | 30 | 4.63 | 0.0 | declared run |
| ic_gap | Gscale_n_2000 | 2000 | 80 | 0.23 | 0.0 | declared run |
| ic_gap | Gscale_n_20000 | 20000 | 30 | 2.99 | 0.0 | declared run |
| ic_gap | G_pre_fix_n_2000 | 2000 | 80 | 0.10 | 0.0 | declared run |
| ic_gap | G_pre_fix_n_20000 | 20000 | 30 | 2.02 | 0.0 | declared run |
| ic_gap | T_pre_fix_n_2000 | 2000 | 80 | 0.06 | 0.0 | declared run |
| ic_gap | T_pre_fix_n_20000 | 20000 | 30 | 0.96 | 0.0 | declared run |
| ic_gap | C_pre_fix_n_2000 | 2000 | 80 | 0.18 | 0.0 | declared run |
| ic_gap | C_pre_fix_n_20000 | 20000 | 30 | 7.87 | 0.1 | declared run |
| ic_gap | B_pre_fix_n_2000 | 2000 | 80 | 0.13 | 0.0 | declared run |
| ic_gap | B_pre_fix_n_20000 | 20000 | 30 | 2.40 | 0.0 | declared run |
| ic_gap | U_pre_fix_n_2000 | 2000 | 80 | 0.12 | 0.0 | declared run |
| ic_gap | U_pre_fix_n_20000 | 20000 | 30 | 2.87 | 0.0 | declared run |
| ic_gap | B_support_ignored_n_2000 | 2000 | 80 | 0.15 | 0.0 | declared run |
| ic_gap | B_support_ignored_n_20000 | 20000 | 30 | 2.67 | 0.0 | declared run |
| ic_gap | U_support_ignored_n_2000 | 2000 | 80 | 0.19 | 0.0 | declared run |
| ic_gap | U_support_ignored_n_20000 | 20000 | 30 | 3.08 | 0.0 | declared run |
| ic_gap | B_no_row_break_n_2000 | 2000 | 80 | 0.13 | 0.0 | declared run |
| ic_gap | U_no_row_break_n_2000 | 2000 | 80 | 0.16 | 0.0 | declared run |
| cluster_warning | C_n_20000 | 20000 | 30 | 1.27 | 0.0 | declared run |
| cluster_warning | GT_pooled | 2000 | 220 | 0.00 | 0.0 | declared run |

Property total from the smoke: 495.3 CPU-h.

Declared run (after the pilots, the design-test rebudget and the declaration commit): `python tests/canonical/mtp_density_tails/regenerate.py --output DIR --jobs 4` (DIR an empty scratch directory outside the repository).

## Pilot labels

Checkpoint: `tests/canonical/mtp_density_tails/pilot-checkpoints/<label>.jsonl` (one line per draw and reading); fold with `python -m tests.studies.mtp_density_tails_pilot --collect`. Commit after each label.

| label | n | draws | s/draw (smoke) | smoke draws | CPU-h | command |
| --- | --- | --- | --- | --- | --- | --- |
| calibration_density_G | 2000 | 400 | 0.1 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels calibration_density_G` |
| calibration_density_T | 2000 | 400 | 0.1 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels calibration_density_T` |
| calibration_density_C | 2000 | 400 | 0.1 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels calibration_density_C` |
| calibration_dr_G | 8000 | 400 | 1.0 | 2 | 0.1 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels calibration_dr_G` |
| calibration_dr_T | 8000 | 400 | 0.5 | 2 | 0.1 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels calibration_dr_T` |
| calibration_classifier_G | 2000 | 400 | 53.4 | 1 | 5.9 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels calibration_classifier_G` |
| calibration_classifier_T | 2000 | 400 | 58.2 | 1 | 6.5 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels calibration_classifier_T` |
| calibration_classifier_S | 2000 | 400 | 47.0 | 1 | 5.2 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels calibration_classifier_S` |
| calibration_LTMLE | 2000 | 400 | 120.8 | 1 | 13.4 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels calibration_LTMLE` |
| calibration_SDR | 2000 | 400 | 252.0 | 1 | 28.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels calibration_SDR` |
| ic_gap_G_n2000 | 2000 | 80 | 0.1 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels ic_gap_G_n2000` |
| ic_gap_G_n20000 | 20000 | 30 | 3.1 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels ic_gap_G_n20000` |
| ic_gap_T_n2000 | 2000 | 80 | 0.1 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels ic_gap_T_n2000` |
| ic_gap_T_n20000 | 20000 | 30 | 1.3 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels ic_gap_T_n20000` |
| ic_gap_C_n2000 | 2000 | 80 | 0.1 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels ic_gap_C_n2000` |
| ic_gap_C_n20000 | 20000 | 30 | 2.5 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels ic_gap_C_n20000` |
| ic_gap_S_n2000 | 2000 | 80 | 0.1 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels ic_gap_S_n2000` |
| ic_gap_S_n20000 | 20000 | 30 | 5.3 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels ic_gap_S_n20000` |
| ic_gap_B_n2000 | 2000 | 80 | 0.2 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels ic_gap_B_n2000` |
| ic_gap_B_n20000 | 20000 | 30 | 2.3 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels ic_gap_B_n20000` |
| ic_gap_U_n2000 | 2000 | 80 | 0.1 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels ic_gap_U_n2000` |
| ic_gap_U_n20000 | 20000 | 30 | 2.6 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels ic_gap_U_n20000` |
| boosting_G_n2000 | 2000 | 20 | 14.2 | 2 | 0.1 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels boosting_G_n2000` |
| boosting_T_n2000 | 2000 | 20 | 13.9 | 2 | 0.1 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels boosting_T_n2000` |
| boosting_C_n2000 | 2000 | 20 | 14.7 | 2 | 0.1 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels boosting_C_n2000` |
| boosting_S_n2000 | 2000 | 20 | 14.7 | 2 | 0.1 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels boosting_S_n2000` |
| boosting_B_n2000 | 2000 | 20 | 15.1 | 2 | 0.1 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels boosting_B_n2000` |
| boosting_U_n2000 | 2000 | 20 | 14.9 | 2 | 0.1 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels boosting_U_n2000` |
| boosting_G_n20000 | 20000 | 10 | 565.8 | 1 | 1.6 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels boosting_G_n20000` |
| boosting_T_n20000 | 20000 | 10 | 451.0 | 1 | 1.3 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels boosting_T_n20000` |
| boosting_C_n20000 | 20000 | 10 | 573.9 | 1 | 1.6 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels boosting_C_n20000` |
| boosting_S_n20000 | 20000 | 10 | 642.9 | 1 | 1.8 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels boosting_S_n20000` |
| stacked_G | 2000 | 5 | 1321.8 | 1 | 1.8 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels stacked_G` |
| stacked_T | 2000 | 5 | 1256.7 | 1 | 1.7 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels stacked_T` |
| stacked_C |  | 5 | nan | 0 | nan | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels stacked_C` |
| stacked_S |  | 5 | nan | 0 | nan | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels stacked_S` |
| logistic_G_n2000 | 2000 | 20 | 1.3 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels logistic_G_n2000` |
| logistic_T_n2000 | 2000 | 20 | 1.1 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels logistic_T_n2000` |
| logistic_C_n2000 | 2000 | 20 | 1.5 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels logistic_C_n2000` |
| logistic_S_n2000 | 2000 | 20 | 1.4 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels logistic_S_n2000` |
| logistic_G_n20000 | 20000 | 10 | 21.4 | 2 | 0.1 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels logistic_G_n20000` |
| logistic_T_n20000 | 20000 | 10 | 14.9 | 2 | 0.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels logistic_T_n20000` |
| logistic_C_n20000 | 20000 | 10 | 30.4 | 2 | 0.1 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels logistic_C_n20000` |
| logistic_S_n20000 | 20000 | 10 | 27.2 | 2 | 0.1 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels logistic_S_n20000` |
| learned_B | 2000 | 20 | 30.1 | 2 | 0.2 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels learned_B` |
| learned_U | 2000 | 20 | 27.9 | 2 | 0.2 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels learned_U` |
| classifier_G_n2000 | 2000 | 20 | 184.8 | 1 | 1.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels classifier_G_n2000` |
| classifier_T_n2000 | 2000 | 20 | 190.0 | 1 | 1.1 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels classifier_T_n2000` |
| classifier_C_n2000 | 2000 | 20 | 174.3 | 1 | 1.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels classifier_C_n2000` |
| classifier_S_n2000 | 2000 | 20 | 169.3 | 1 | 0.9 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels classifier_S_n2000` |
| classifier_Gcap_n2000 | 2000 | 20 | 132.0 | 1 | 0.7 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels classifier_Gcap_n2000` |
| classifier_Bp2_n2000 | 2000 | 20 | 172.4 | 1 | 1.0 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels classifier_Bp2_n2000` |
| classifier_G_n20000 | 20000 | 10 | 1475.0 | 1 | 4.1 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels classifier_G_n20000` |
| classifier_T_n20000 | 20000 | 10 | 1603.6 | 1 | 4.5 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels classifier_T_n20000` |
| classifier_C_n20000 | 20000 | 10 | 579.1 | 1 | 1.6 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels classifier_C_n20000` |
| classifier_S_n20000 | 20000 | 10 | 586.6 | 1 | 1.6 | `python -m tests.studies.mtp_density_tails_pilot --jobs 4 --labels classifier_S_n20000` |

Pilot total from the smoke: 87.7 CPU-h (labels without a smoke draw excluded).

Notes:
- Smoke draws: two per label for the cheap labels, one for the calibration classifier/LTMLE/SDR, classifier, boosting 20,000 and stacked labels (cost). stacked_C and stacked_S were stopped after over an hour of one draw without finishing; budget them at stacked_G's figure or more.
- The calibration pilots repeat the property fits; their per-fit seconds equal the property smoke's.
- A pilot draw's seconds are summed over its distinct fits (shipped and pre-fix readings, steps on and off).
- `git status` must show no `pilot-checkpoints/` from a `--draws` smoke: a smoke writes to `--output` outside the committed directory.

## Declared-run cloud parts (rev 3.5, cleverly-tmle `e3c42ffa`)

These run **only after the design re-review and the pilot reading** (sets A and B folded, the
design test skipping nothing, the declaration commit made). Each is one runner, launched from
the declaration commit as
`python -m tests.studies.mtp_density_tails_properties --jobs 4 --parts DIR --part P<k>`
(`RUNNER_PARTS` in the properties module). CPU-h at the smoke's per-fit times:

| part | streams and replicates | CPU-h | hours on 4 cores |
| --- | --- | --- | --- |
| P1 | `classifier_G` 0:3200 | 47.2 | 11.8 |
| P2 | `classifier_T` 0:3200 | 54.1 | 13.5 |
| P3 | `classifier_S` 0:3200 (reported) | 44.4 | 11.1 |
| P4 | `classifier_dr_G`, `classifier_dr_T`, `classifier_dr_G_both_wrong` (400 each), `control_density_G`, `control_classifier_G` (1,000 each) | 36.5 | 9.1 |
| P5 | `longitudinal_LTMLE` 0:1600 | 53.9 | 13.5 |
| P6 | `longitudinal_LTMLE` 1600:3200 | 53.9 | 13.5 |
| P7 | `control_LTMLE` 0:1000 | 33.7 | 8.4 |
| P8 | `longitudinal_SDR` 0:800 | 54.3 | 13.6 |
| P9 | `longitudinal_SDR` 800:1600 | 54.3 | 13.6 |
| P10 | `longitudinal_SDR` 1600:2400 | 54.3 | 13.6 |
| P11 | `longitudinal_SDR` 2400:3200 | 54.3 | 13.6 |
| assembly | `regenerate.py --output DIR --jobs 16` with every part's `DIR` copied into its scratch `checkpoints/`: density, DR, `ic_gap`, `cluster_warning` | 2.8 | local queue |

Total 543.8 CPU-h. The three control streams are declared-run draws: they run only in P4 and P7,
after the declaration, never as a pilot (pilots read no declared sample). The design test
rebudgets every part from the pilot's seconds first; a part over 55 CPU-h splits further by
replicate range.
