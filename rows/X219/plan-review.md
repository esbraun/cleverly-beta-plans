amend then implement

X219 Rev 1 at plans `f1a9e5f7d321a0a0931d118cf1622fb4ae1c488d`. Library `d13835f3229f902d672d82ab1601b6d9ad5b7ed1`, with base locators checked against `e88577adc2a`.

Blocker 0 · Major 0 · Minor 1 · Nit 0

| Claim | Verdict |
| --- | --- |
| Measured effects and mode | Pass. The primary uses lda_in_sample and records ATE and both arm means (canonical_option_treatment_adjustment.py 73–77, 177–201). The property runs request those names but score only ATE (_option_adjustment_laws.py 69, 323–357 and option_treatment_adjustment_properties.py 87, 243–255, 281–289). The accuracy and calibration tables agree. Descriptive mean coverage is distinct from a calibration gate. Neither ratio was measured. |
| Theory and scope | Pass. Conditioning the arm residual on treatment and W and the treatment score on W establishes orthogonality. The arm remainder is a product for the fixed correct subset. No estimated index enters. The ratio derivatives are correct on the interior. The omitted-variable controls remain separate. No new estimator or inference is offered. |
| Whole request and outcome | Pass. SupportKey.is_covered_by requires family containment. P1 only on the binary T54 rows excludes P2 even with ATE, and leaves ATT and ATC outside. X217 passes the name through both stamps. The stacked Wald guard preserves the ATE in a P1 request and withholds study evidence from the means while keeping their row and limits. |
| Derived estimates | Pass. point_row loses derived when P2 leaves. results.py 898, 1661 and combine_support require it. For the valid means control expect no row or study evidence on the contrast, the missing-kind reason once and, stacked, the component restriction once. A directly unmatched request has no T54 row to supply a missing-kind reason. |
| Tests | Pass. The valid-law matrix, supported-input contrast, unaffected controls and existing mutation witnesses distinguish a restored P2, a lost stacked guard and a lost restriction. The observed study requests remain P1. |
| Nuisances | Pass. PerturbedLogistic in both study slots is the existing declared logistic GLM with deliberate perturbation or column controls. No new learner, tracking or certification. Retain user responsibility and validation guidance. |
| Studies, plots and assessment | Pass. Metadata changes leave fitted arrays and verdicts intact. No study, power calculation, new dispatch, sweep or plot entry is needed. |
| Documentation | Minor omission below. X217 moved the technical reference evidence paragraph to point-treatment-tmle.md 1452–1463. The cited base paragraph is correct. |
| Open decisions | None. |

1. **Minor.** Section 7 omits `tests/canonical/option_treatment_adjustment/README.md:19–23`. Its current-state paragraph explicitly says both T54 rows cover risk and odds ratios and does not distinguish the means by mode. Add this README to the documentation edits. Give the binary ATE scope in both modes, arm means in sample only and experimental ratio requests. Leave the recorded run and artifacts unchanged. The example in test_roadmap_layout.py 293 is a synthetic parser input and needs no change.

## Remediation

| Finding | Disposition | Section changed |
| --- | --- | --- |
| Minor 1 | Adopted | §7 adds the canonical README correction for binary ATE, arm means by mode and experimental ratio requests. |
