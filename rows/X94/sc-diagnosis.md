# X94 S-c: diagnosis of arm J's conservative interval (2026-12-01, first pass)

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

## Reading

The pattern matches the known conservativeness of the plug-in influence-curve variance when the initial outcome regression is inconsistent or noisy and the treatment and censoring mechanisms are estimated well. The influence curve ignores the projection that estimating g removes, so its variance overstates the estimator's. Here J's Q is the weak nuisance (q_error grows with horizon), and its g heads are comparatively good.

This reading is not yet tested. A test would run J with K's Q, or with oracle Q, against its own g. That needs new fits and cloud compute, and Eric has not approved either.

No defect is indicated:
- Bias is small.
- The shift gates pass.
- K0 (the same fit path without the network) is calibrated.

## Open

Eric's decision card (posted 04:0x UTC 12-01) offers three options:
1. Diagnose from the 1,600 draws (recommended; this note is that first pass).
2. Run the primary (about 210 CPU-h).
3. Stop and keep J's interval experimental, with the measured result recorded.

The declaration stays `diagnose` until he chooses.
