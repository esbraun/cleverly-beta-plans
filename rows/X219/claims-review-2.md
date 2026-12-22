Merge. Statistical claims only.

0 blockers, 0 majors, 0 minors, 0 nits.

Checked the disposition in `claims-review.md` at `63ba243cc661` and the changed claims in `1db9dfe4872..ba4338c0b8c`. No studies or suites run.

## Verified, no finding

- **Minor 1 resolved.** The LDB row in `docs/technical-reference/method-evidence/option-treatment-adjustment.md:25` assigns n = 1,000, 4,000 and 16,000 to both fits with the added logit error. The declared fit without that error ran only at n = 2,000. I matched the settings in `tests/studies/_option_adjustment_laws.py:301–313` and assignments in `tests/studies/option_treatment_adjustment_properties.py:98–100,175–198` to the recorded sizes in `tests/canonical/option_treatment_adjustment/properties.csv`.
- **T54 limits.** The primary in-sample `summary.csv` reports coverage for both arm means. The two calibration modes in `properties.csv` use ATE as their sole target (`option_treatment_adjustment_properties.py:87,255`). The limits in `src/cleverly/_support_rows.py` distinguish reported coverage from calibration. The changed witnesses in `tests/unit/test_option_adjustment_witness.py` reflect the P1 restriction and reserve stacked Wald support for ATE. No ratio or derived interval gains support.

## Findings

None.
