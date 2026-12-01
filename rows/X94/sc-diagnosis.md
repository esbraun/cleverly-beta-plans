# X94 S-c: diagnosis of arm J's conservative interval (2026-12-01)

Data: the 1,600 committed draws on cleverly-tmle `claude/x94-c` at c29fc36ca (`tests/canonical/deep_ltmle_crossfit/pilot/n2000/`). The declaration is at project files `x94/sc-extension-result/sizing-report.json`, with status `diagnose`.

## What the draws show

- **J (joint learner):** SE ratio (mean SE over the empirical SD) is 1.08 to 1.16 on all six targets, each confirmed. Coverage is 0.954 to 0.964 and bias is 0.004 to 0.014. The interval is conservative, not anti-conservative.
- **K (shipped LTMLE):** SE ratio is 0.97 to 1.01 and coverage 0.944 to 0.954. Only `risk_never_t5` is flagged (0.968, not confirmed).
- **Paired J against K, by target:**
  - J's estimates are 11 to 18% more spread out than K's, so J is less efficient.
  - J's mean SE is 23 to 33% larger than K's.
  - J and K estimates correlate at 0.80 to 0.91.
- **J's nuisance errors:** g_error 0.083 (sd 0.007), c_error 0.012, q_error 0.08 to 0.15 (sd under 0.011).
- **No per-draw driver:** q_error does not predict J's SE inflation across draws (correlation -0.06 to 0.12). Splitting draws at the median q_error leaves the ratio above 1 in both halves.
- **Warnings:** J warns on 96% of draws, against 43% for K.

## Second pass (Eric chose "diagnose from the 1,600 draws", 05:47 UTC 12-01)

| target | mean SE / SD | median SE / SD | SD(SE)/mean SE, J against K | corr(SE, g_error) | mean SE / SD without the top 10% of SEs |
| --- | --- | --- | --- | --- | --- |
| ate_t3 | 1.119 | 1.062 | 0.19 against 0.04 | 0.36 | 1.064 |
| ate_t5 | 1.156 | 1.096 | 0.18 against 0.04 | 0.47 | 1.102 |
| risk_always_t3 | 1.084 | 1.055 | 0.15 against 0.05 | 0.27 | 1.047 |
| risk_always_t5 | 1.116 | 1.064 | 0.20 against 0.05 | 0.35 | 1.061 |
| risk_never_t3 | 1.105 | 1.033 | 0.25 against 0.06 | 0.30 | 1.032 |
| risk_never_t5 | 1.097 | 1.022 | 0.23 against 0.05 | 0.37 | 1.030 |

- **Where the excess sits:** J's reported SE varies four times as much across draws as K's, and its distribution is right-skewed. The 10% of draws with the largest SEs hold 56 to 61% of the excess over the median. The median SE is within 2 to 10% of the empirical SD.
- **What drives the large SEs:** they track the error of the network's treatment heads. corr(SE, g_error) is 0.27 to 0.47 and corr(SE, c_error) is 0.10 to 0.25. q_error does not predict them (first pass). No positivity or bound warnings fired in any arm.
- **No outliers in the estimates:** they are not heavy-tailed (excess kurtosis 0.03 to 0.31; the MAD-based ratio is similar), and the ratio is stable across the four 400-draw blocks.

## Reading

The conservative mean SE comes mainly from a right tail of draws in which the network's treatment and censoring heads fit worse. Noisier g heads give more variable inverse weights, so the plug-in influence-curve variance grows more in those draws than the estimator's own spread does. The first-pass Q explanation is not supported: q_error does not predict the SE.

No defect is indicated:
- Bias is small.
- Coverage is at or above nominal in every row.
- The shift gates pass.
- K0 is calibrated.

The joint learner's interval is therefore conservative by design of its own g heads, not anti-conservative. The supportable claim is "conservative (coverage 0.954 to 0.964 at n = 2000, T = 5)", not "calibrated".

## Confirming run (Eric approved 120 draws, 12-01; done 08:12 UTC)

The run used 120 draws of the pilot's own seeds (`tests/studies/deep_ltmle_crossfit_confirm.py`, parts on `claude/x94-c` at 0e2c6f01, report in project files `x94/sc-confirm-result/confirm-report.json`). J reproduces the committed pilot rows exactly (max gap 0.0), and no fit failed.

| target | J SE ratio (median) | JG SE ratio (median) | J coverage | JG coverage |
| --- | --- | --- | --- | --- |
| risk_always_t3 | 1.187 (1.161) | 1.213 (1.198) | 0.983 | 0.983 |
| risk_never_t3 | 1.065 (1.024) | 1.001 (0.976) | 0.942 | 0.933 |
| ate_t3 | 1.036 (0.994) | 1.043 (1.016) | 0.958 | 0.942 |
| risk_always_t5 | 1.205 (1.128) | 1.100 (0.983) | 0.975 | 0.992 |
| risk_never_t5 | 1.057 (1.014) | 1.096 (1.015) | 0.933 | 0.983 |
| ate_t5 | 1.079 (1.036) | 1.105 (1.009) | 0.950 | 0.958 |

Averaged over the six targets, J's SE ratio is 1.105 and JG's is 1.093. Each row's SE ratio carries about ±0.065 of noise at 120 draws.

**Reading:** the network-heads hypothesis is **not confirmed**. Replacing the heads with a smooth, near-correctly specified fitted g leaves the interval about as conservative. The heads explain which draws carry large SEs, but not the excess on average.

The remaining explanation is the standard one. When the initial sequential means are inconsistent (the network's q_error is 0.08 to 0.15) and g is estimated, the plug-in influence-curve variance omits the projection that estimating g removes, so it overstates the variance. K, which declares the true g, is calibrated, as this explanation predicts.

**Conclusion for S-c:** no defect. J's Wald interval is conservative, with coverage 0.954 to 0.964 over 1,600 draws at n = 2000, T = 5. The declared claim is "conservative", not "calibrated". K is calibrated.

## Open

Eric chose option 1 (05:47 UTC 12-01). The card offered:
1. Diagnose from the 1,600 draws (recommended; this note is that first pass).
2. Run the primary (about 210 CPU-h).
3. Stop and keep J's interval experimental, with the measured result recorded.

Done: the diagnosis closes with the conclusion above. Declaring and registering S-c is a cleverly-tmle PR, which waits on Eric's pause.
