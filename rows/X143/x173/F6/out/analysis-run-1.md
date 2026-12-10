Primary cells (Wilson at z = 2.865, A0 at 1.960); branch reads the Wilson bounds against 0.10

| cell | runs | err | not L2 | fails | rate | Wilson | branch | se_ratio low/high | bias low/high | coverage low/high | mean log ratio (CI) | z var / A0 | max diff |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0_sim_gauss | 3200 | 0 | 0 | 202 | 0.063 | 0.055 to 0.072 | holds | 13/71 | 58/59 | 2/6 | -0.0010 (-0.0022, +0.0003) | 1.00 | 2.2e-16 |
| G1_dummy_binary | 3200 | 0 | 0 | 222 | 0.069 | 0.058 to 0.083 | holds | 8/81 | 77/62 | 1/2 | -0.0009 (-0.0027, +0.0009) | 1.00 | 2.2e-16 |
| G2_dummy_binary_n4000 | 3200 | 0 | 0 | 229 | 0.072 | 0.060 to 0.086 | holds | 13/95 | 65/61 | 1/6 | +0.0010 (-0.0008, +0.0028) | 1.05 | 2.2e-16 |

Anchor: A0 Wilson meets (0.055, 0.08): True (1/15 inside: True); spare meets band: not run

Against A0 (cause (c), injection (b)):

| cell | mean log ratio minus A0 (CI) | injection (b) half-width |
| --- | --- | --- |
| G1_dummy_binary | +0.0001 (-0.0024, +0.0026) | 0.0025 pass |
| G2_dummy_binary_n4000 | +0.0020 (-0.0006, +0.0045) | 0.0026 pass |

Nested sub-studies (40 designs x 20 refute seeds; CIs Bonferroni over the tested cells)

| cell | designs | err | not L2 | rate | calibration (CI) | sd between | between (CI) | inject between | inject narrow | calibration - A0 (CI) | between - A0 (CI) | max diff |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0_sim_gauss | 40 | 0 | 0 | 0.069 | 0.99 (0.88, 1.10) | +0.0046 | 2.08e-05 (-1.24e-05, 5.84e-05) | pass | pass | reference | reference | 0.0e+00 |
| G1_dummy_binary | 40 | 0 | 0 | 0.079 | 1.00 (0.86, 1.17) | +0.0024 | 5.83e-06 (-3.45e-05, 5.00e-05) | pass | pass | 0.01 (-0.21, 0.21) | -1.50e-05 (-8.36e-05, 4.79e-05) | 0.0e+00 |
