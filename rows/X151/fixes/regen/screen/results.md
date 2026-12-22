# Results of the consolidated rerun at 4940e26b

Read by the rerun thread, registered by X151. Each record is on the cleverly-tmle branch
`claude/x151-rerun-<directory>`. "Upper" is the 99% upper end of mean SE over SD.

| study | commit | verdict | reading |
| --- | --- | --- | --- |
| `multi_arm_tmle3` | `7888b059` | newly red | Four primary readings fail SE calibration: upper 1.2004 to 1.2031 against 1.2 (before: 1.176 to 1.180). SE/SD 1.119 to 1.126, coverage 0.966 to 0.971. tmle3 rows unchanged. Too wide, not too narrow. All properties and paired readings pass. |
| `omitted_variable_bound_plugin` | `96a5f0a2` | red, two new | `binary_unbalanced_atc_lower` and `_upper` (n 1000): SE/SD 1.049 and 1.051 (before 1.035 and 1.037), upper 1.069 and 1.071, coverage 0.958 and 0.959. Too wide. The two multinomial cross-fitted lower bounds stay red under their X26 owners, slightly nearer the bound. 48 of 48 primaries pass. The x26 diagnostic is in the same commit. |
| `ctmle_oat_per_arm_parametric` | `c9b3f432` | target cleared, one new red | `kappa_cubic` ATE passes (SE/SD 1.068 to 1.043, upper 1.056). `kappa_cubic` EY0 now fails (1.044 to 1.071, upper 1.086, coverage 0.961). Too wide. Everything else is unchanged to the third decimal. |

**Owners of the new reds** (X151, from refits): X315 for `multi_arm_tmle3` and
`omitted_variable_bound_plugin` (the calibrated propensity); X313 for `kappa_cubic` EY0 (the leverage
factor held at 3 on labelled fits). X151 assigns later ones at registration. A red that is too short, or
whose estimates moved, goes to the X151 thread at once. `../registration/paired_se.py` prints the paired
comparison of a study branch.
