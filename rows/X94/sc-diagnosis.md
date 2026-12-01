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

## Confirming test (needs compute, not run)

Add one arm, J with K's separately fitted treatment and censoring learners (`LTMLE(joint_learner=..., treatment_learner=..., censoring_learner=...)`, which the joint path already supports). If its SE ratio returns to about 1, the cause is the g heads. At 1,600 draws this costs about 20 CPU-h; 400 draws (about 5 CPU-h) would show a shift of this size.

## Open

Eric chose option 1 (05:47 UTC 12-01). The card offered:
1. Diagnose from the 1,600 draws (recommended; this note is that first pass).
2. Run the primary (about 210 CPU-h).
3. Stop and keep J's interval experimental, with the measured result recorded.

The declaration stays `diagnose`. Next: Eric decides whether to run the confirming arm, or to declare J's interval conservative on this evidence.
