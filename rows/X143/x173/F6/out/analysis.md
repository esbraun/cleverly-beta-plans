Primary cells (Wilson at z = 2.865, A0 at 1.960); branch reads the Wilson bounds against 0.10

| cell | runs | err | not L2 | fails | rate | Wilson | branch | se_ratio low/high | bias low/high | coverage low/high | mean log ratio (CI) | z var / A0 | max diff |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0_sim_gauss | 3200 | 0 | 0 | 202 | 0.063 | 0.055 to 0.072 | holds | 13/71 | 58/59 | 2/6 | -0.0010 (-0.0022, +0.0003) | 1.00 | 2.2e-16 |
| G1_dummy_binary | 3200 | 0 | 0 | 222 | 0.069 | 0.058 to 0.083 | holds | 8/81 | 77/62 | 1/2 | -0.0009 (-0.0027, +0.0009) | 1.00 | 2.2e-16 |
| G2_dummy_binary_n4000 | 3200 | 0 | 0 | 229 | 0.072 | 0.060 to 0.086 | holds | 13/95 | 65/61 | 1/6 | +0.0010 (-0.0008, +0.0028) | 1.05 | 2.2e-16 |
| K1_sim_binary_flat | 3200 | 0 | 0 | 209 | 0.065 | 0.054 to 0.079 | holds | 19/80 | 49/64 | 1/2 | -0.0008 (-0.0027, +0.0010) | 1.04 | 2.2e-16 |
| P1_plasmode_binary | 3200 | 0 | 0 | 229 | 0.072 | 0.060 to 0.086 | holds | 13/88 | 60/67 | 5/6 | -0.0009 (-0.0027, +0.0010) | 1.05 | 2.2e-16 |
| H1_sim_bounded_cf_flat | 3200 | 0 | 0 | 258 | 0.081 | 0.068 to 0.096 | holds | 9/122 | 63/70 | 4/6 | +0.0068 (+0.0049, +0.0086) | 1.03 | 2.2e-16 |
| H2_sim_bounded_cf_flat_n4000 | 3200 | 0 | 0 | 247 | 0.077 | 0.065 to 0.092 | holds | 11/102 | 64/74 | 1/4 | +0.0031 (+0.0013, +0.0049) | 1.02 | 2.2e-16 |
| J1_dummy_bounded_cf | 3200 | 0 | 0 | 274 | 0.086 | 0.072 to 0.101 | inconclusive | 6/125 | 78/67 | 0/10 | +0.0064 (+0.0046, +0.0082) | 1.03 | 2.2e-16 |
| G3_dummy_binary_rare | 3200 | 0 | 0 | 206 | 0.064 | 0.053 to 0.078 | holds | 21/65 | 61/62 | 3/5 | -0.0040 (-0.0058, -0.0022) | 1.05 | 2.2e-16 |
| G4_dummy_binary_cf | 3200 | 0 | 0 | 271 | 0.085 | 0.072 to 0.100 | holds | 7/148 | 64/64 | 0/5 | +0.0078 (+0.0060, +0.0097) | 1.06 | 2.2e-16 |
| B1_plasmode_bounded_cf | 3200 | 0 | 0 | 282 | 0.088 | 0.075 to 0.104 | inconclusive | 7/140 | 65/73 | 4/7 | +0.0069 (+0.0051, +0.0087) | 1.02 | 2.2e-16 |
| R1_dummy_binary_rr | 3200 | 0 | 0 | 239 | 0.075 | 0.062 to 0.089 | holds | 12/90 | 86/55 | 0/6 | -0.0004 (-0.0022, +0.0014) | 1.03 | 4.4e-16 |
| T1_dummy_binary_att | 3200 | 0 | 0 | 214 | 0.067 | 0.055 to 0.081 | holds | 13/80 | 67/55 | 2/3 | -0.0017 (-0.0035, +0.0001) | 1.04 | 2.2e-16 |

Anchor: A0 Wilson meets (0.055, 0.08): True (1/15 inside: True); spare meets band: not run

Against A0 (cause (c), injection (b)):

| cell | mean log ratio minus A0 (CI) | injection (b) half-width |
| --- | --- | --- |
| G1_dummy_binary | +0.0001 (-0.0024, +0.0026) | 0.0025 pass |
| G2_dummy_binary_n4000 | +0.0020 (-0.0006, +0.0045) | 0.0026 pass |
| K1_sim_binary_flat | +0.0001 (-0.0024, +0.0027) | 0.0025 pass |
| P1_plasmode_binary | +0.0001 (-0.0025, +0.0027) | 0.0026 pass |
| H1_sim_bounded_cf_flat | +0.0077 (+0.0052, +0.0103) | 0.0025 pass |
| H2_sim_bounded_cf_flat_n4000 | +0.0041 (+0.0015, +0.0066) | 0.0025 pass |
| J1_dummy_bounded_cf | +0.0074 (+0.0048, +0.0099) | 0.0025 pass |
| G3_dummy_binary_rare | -0.0031 (-0.0056, -0.0005) | 0.0026 pass |
| G4_dummy_binary_cf | +0.0088 (+0.0062, +0.0114) | 0.0026 pass |
| B1_plasmode_bounded_cf | +0.0079 (+0.0053, +0.0104) | 0.0025 pass |
| R1_dummy_binary_rr | +0.0006 (-0.0020, +0.0031) | 0.0025 pass |
| T1_dummy_binary_att | -0.0007 (-0.0033, +0.0018) | 0.0025 pass |

Nested sub-studies (40 designs x 20 refute seeds; CIs Bonferroni over the tested cells)

| cell | designs | err | not L2 | rate | calibration (CI) | sd between | between (CI) | inject between | inject narrow | calibration - A0 (CI) | between - A0 (CI) | max diff |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0_sim_gauss | 40 | 0 | 0 | 0.069 | 0.99 (0.88, 1.10) | +0.0046 | 2.08e-05 (-1.24e-05, 5.84e-05) | pass | pass | reference | reference | 0.0e+00 |
| G1_dummy_binary | 40 | 0 | 0 | 0.079 | 1.00 (0.86, 1.17) | +0.0024 | 5.83e-06 (-3.45e-05, 5.00e-05) | pass | pass | 0.01 (-0.21, 0.21) | -1.50e-05 (-8.36e-05, 4.79e-05) | 0.0e+00 |
| K1_sim_binary_flat | 40 | 0 | 0 | 0.064 | 0.96 (0.82, 1.09) | +0.0040 | 1.56e-05 (-3.38e-05, 8.10e-05) | pass | pass | -0.03 (-0.26, 0.17) | -5.18e-06 (-8.18e-05, 7.70e-05) | 0.0e+00 |
| P1_plasmode_binary | 40 | 0 | 0 | 0.077 | 0.98 (0.82, 1.15) | -0.0029 | -8.18e-06 (-4.30e-05, 3.27e-05) | pass | pass | -0.02 (-0.23, 0.22) | -2.90e-05 (-1.02e-04, 3.09e-05) | 0.0e+00 |
| H1_sim_bounded_cf_flat | 40 | 0 | 0 | 0.092 | 0.91 (0.80, 1.04) | +0.0003 | 1.22e-07 (-3.01e-05, 3.49e-05) | pass | pass | -0.08 (-0.28, 0.11) | -2.07e-05 (-8.64e-05, 3.38e-05) | 0.0e+00 |
| J1_dummy_bounded_cf | 40 | 0 | 0 | 0.086 | 1.01 (0.87, 1.14) | -0.0023 | -5.22e-06 (-3.48e-05, 3.06e-05) | pass | pass | 0.02 (-0.19, 0.23) | -2.60e-05 (-9.39e-05, 3.36e-05) | 0.0e+00 |
| B1_plasmode_bounded_cf | 40 | 0 | 0 | 0.076 | 0.98 (0.83, 1.12) | -0.0006 | -3.48e-07 (-4.10e-05, 4.66e-05) | pass | pass | -0.02 (-0.23, 0.17) | -2.12e-05 (-9.06e-05, 4.63e-05) | 0.0e+00 |
