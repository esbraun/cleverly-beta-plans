# X240 fresh statistical claims review

**Pass with one precision nit.** Reviewed ac229ecbc..9e2640f24 and supersession of 51cec43b2. No blocker or major finding. The small-record exemption at 9e2640f24 still refers to the larger study as gated. The subsequent cfcd0f429 resolves it correctly. Retain that correction.

- All 39 keyed measurements in the larger report and five in the smaller report match performance-tests.csv and properties.csv at printed precision. The 2,000-case study has 12/12 primary passes, coverage 0.9367–0.9675 and SE ratios 0.9803–1.0875. At 500 cases all 12 pass, including matched log RR, coverage 0.9500–0.9808 and SE ratios 1.0083–1.0878. Its largest SE-ratio upper endpoint is 1.1534. No property cells, new support or grid entry at 500. Both publication policies are reporting.
- Of 52 gated cells, 40 controls and nine positive calibrations pass. Eight diagnostic rows carry no verdict. The only misses are design I untreated J1/J3 and log RR J1, SE-ratio upper endpoints 1.0975, 1.0837 and 1.0760 against 1.07. The coverage intervals fit the band. All four matched positives pass. Bias ranges, noise and shrinkage extrema, independent-row diagnostic ratios and direction of control checks agree with the CSV. The grid, two canonical READMEs, point-treatment reference, index, evidence and delivered roadmap agree with the current owner X315-calibrated-variance.
- Binary in-sample fits with exact prevalence, the arm means, ATE and RR, and matched count and imbalance limits agree with the rows. OR remains experimental. The declarations use logistic treatment and outcome models. The active learner guidance assigns choice and validation to users without asserting learner certification.
- Both earlier blockers resolved. The two passing txshift comparisons each use 1,200 paired shift draws, declared and parametric. Neither concerns case-control. The pending ledger retains two-phase TMLE only among these records. No case-control comparator is claimed.
- Precision nit in the larger Result paragraph. tests/diagnostics/x315_calibrated_variance/run.py lines 55–65 takes a mean of paired ratios. The three reported percentage increases round correctly. To avoid implying a ratio of means or uniform increases, say the mean calibrated-to-uncalibrated SE ratios across 40 fresh draws were 1.0633, 1.0345 and 1.0379 respectively. For the treated mean these were 0.9941 and 0.9989 at one and three controls per case.

Review used small summaries and declarations. Draw-level identity is inherited from the rerun report and was not independently tested. No raw data, tests or study runs.

## Remediation and repeat

| Finding | Resolution |
| --- | --- |
| Calibration diagnostic | e5ec5b1dd reports the mean of per-draw ratios for each design cell. |
| Reporting policy | cfcd0f429 corrects the smaller study's exemption rationale. Neither membership nor the target set changes. |
| Current calibration limitation | 939eb49be pins the design I caution, with both old and new warnings absent on design II. |

Fresh review verified the ratios, policy wording, tests and merge against
ac229ecbc. It flagged a stale inference reference to the prior study, which
needs a correction instead of a waiver.

At f5c4719c8 the inference page distinguishes the earlier X151-F5 reading
from the current case-control records. The ledger introduction counts all
nine X315 rows. Fresh re-review checked the current summaries, all nine
entries, control scope, generated blocks and paragraph lengths. No findings.
The inference waiver was removed. Docs impact passed on the sync branch.
