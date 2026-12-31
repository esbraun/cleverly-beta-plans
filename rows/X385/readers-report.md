# X385 reader report

## Open questions

**Does the interpolating control still test underestimation for intervals people see?** All three distinct tree fits withheld. The property smoke had **2 withheld, 0 shown, 0 failed**. Too few intervals were shown to assess the control on its own. The registered gate requires the SE ratio’s upper confidence limit to fall below 0.93. Counting every interval as a miss cannot satisfy that gate. The committed 7,200 draws predate the flags. Their upper limit of 0.3992 gives no shown-only answer.

**How should a partial simultaneous band be scored?** This is the one remaining failure. **32 of the 33 original failures passed.** The ruling keeps a band mismatch as a stop.

## Shared work left for review

No code changed under `tests/studies/evidence/`.

- In `simultaneous.py`, `sdr_repeated_properties._fit_drawn` calls `joint_coverage_rows` for 15 estimates. P2 returned a band for 13, omitting the horizon-three rule mean and contrast. Subject to a band ruling, check that the missing members exactly equal the two permitted statuses with finite points and spreads. Validate the returned band against all shown members. Record full-family misses for the simultaneous and pointwise rows using the existing refused-band statistic and critical value convention. Keep every other mismatch fatal. Both joint-coverage verdicts could move. Check other callers before extending this beyond repeated SDR.
- In `document.py`, `fill` calls `accuracy_table` and `property_table`. Add withheld counts beside each cell using paired empty subject limits for primary rows and the new summary counts for properties. Print the tree’s shown count, upper limit and conclusion, or its insufficient-data reading. Preserve old output when flags are unavailable. This changes presentation only. The shared pages do not yet print these fields. [The smoke page](evidence/readers/smoke.md) shows the counts and control reading now.

## Readers and counts

The initial audit covered the failing cases. The full counts below cover the 13 study test files after repair. A fit counts once per sample, fitting function and arguments, even when several estimates withhold. The OVB fit is counted once under OVB. These are test inputs, not estimates of registered-run rates.

| Study | Fits with withholding | Reader, change and gates |
| --- | ---: | --- |
| longitudinal-repeated-sdr | 29/128 on 19 affected samples | `cleverly_rows`, `primary_pilot_task` and `_row` keep diagnostic SEs and score misses. The failing cases had 2/2 absorbing fits, 0/2 history-free fits, 1/4 P1 draws with four affected estimates and 1/2 P2 draws with two. Primary accuracy and pairing, pilot sizing, calibration, robustness and necessity read these rows. The joint gate remains blocked. |
| learned-rule-strata | 2/33 | `measured`, `primary_rows`, `_positive`, `_control` and `weak_margin_rows` distinguish the declared and paired fits. S=1 withheld once each in binary moderate and weak, both diagnostic. Calibration and targeting gates read other settings. |
| learned-rule-in-sample | 3/16 | `measured`, `_primary`, `_row` and `_replication` retain the tree and paired rows. Only the tree withheld. `report_interpolation` repeats the SE-ratio comparison on shown draws. Calibration and targeting gates stay unchanged. |
| learned-rule-optimal-value | 1/17 | `measured`, `_primary` and `_row` keep the wrong-limit fit and regret. The target-gap control reads coverage. The realized-rule coverage diagnostic also counts the miss. |
| learned-rule-ovb-limits | 1/30 | `measured` and `end_reading` retain the bound end and its own curve SE. S4 draw 1010 withheld s2, affecting 10 of 36 rows. `_mark` keeps them in calibration, bias and necessity readings. The separate limit-refusal gate and its existing exclusions are unchanged. |
| thin-node-supplement | 16/28 | `cleverly_rows` keeps primary draw 0 as a miss. Draw 1 shows its interval. `key_records` and `_arm` retain constant-level spreads on the logit scale. Primary truth tests and the status, coverage, width, gain and control gates keep their thresholds. |

Only `constant_node_plugin` and `constant_arm_cell_plugin` take the new route. Primary rows have empty limits. Property rows retain the miss and diagnostic spread. Existing unrelated refusal paths remain separate. No seeds, laws, sizes, margins, 1% failure bounds, committed rows or manifest hashes changed. The provenance ledger records 23 entries for 19 sources, neutral for reading the committed evidence.

## Tests and mutations

All files below are under `tests/unit/`. The 16 selected cases passed normally and failed under their individual mutations.

| File | Changed tests and reason | Mutation detected |
| --- | --- | --- |
| `test_sdr_repeated_method_study.py` | `test_the_control_fits_report_the_declared_estimand_names` now checks positive diagnostic spread at both horizons. `test_withheld_sdr_control_cannot_cover_even_its_own_point` checks a guaranteed diagnostic hit. | Zero spread or restore coverage |
| `test_thin_node_supplement_design.py` | `test_the_primary_row_is_the_shipped_interval_of_the_primary_cell` expected limits on draw 0. It checks empty limits there and the exact shipped interval on draw 1, retaining the accuracy and initial-value checks. | Replace the lower limit with the point |
| `test_learned_rule_ovb_limits_design.py` | `test_a_draw_whose_rule_treats_few_rows_passes_the_support_check` checks the count against the actual floor. S4’s constant status masks the sparse-arm message. S5 still checks the message. `test_withheld_ends_remain_in_the_coverage_denominator` checks both ends. The synthetic refusal fixture declares no constant level. | Count by arm or exclude the ten rows |
| `test_learned_rule_strata_harness.py` | `test_withheld_stratum_is_a_miss_in_its_own_cell` checks retention and cell counts. | Zero all counts |
| `test_learned_rule_optimal_value_harness.py` | `test_withheld_target_control_keeps_the_wrong_limit_fit` checks point, spread, miss and failure stamp. | Force a hit |
| `test_learned_rule_in_sample_harness.py` | `test_withheld_tree_draws_are_misses_without_failed_fits`, `test_shown_tree_ratio_uses_only_shown_draws` and `test_withheld_value_keeps_its_point_and_diagnostic_only` check accounting, both shown-only outcomes and both statuses. | Stamp failures, include withheld draws or restore diagnostic limits |
| Same file | `test_withheld_guard_refuses_other_status_and_nonfinite_inputs` and `test_committed_in_sample_verdicts_survive_the_withheld_reader` check refusal boundaries and historical verdicts. | Admit out-of-range status, skip finiteness checks or flip a verdict |

## Checks

BASE was `91437cd3b1709f1e787ce67deb36fd36f4e778b3`. Each checkout used its own source first and verified the import. Tests ran serially. [Commands](evidence/readers/checks.ps1), [last lines and failures](evidence/readers/checks.txt), [fit counts](evidence/readers/all-fits.txt) and [mutations](evidence/readers/mutations.py) are retained.

| Command or selection | Last result |
| --- | --- |
| `pytest -q` on the 13 study files | BASE 33 failed, 680 passed. Edited 1 failed, 723 passed |
| Original failures plus S5 support case | 1 failed, 33 passed |
| Selected witnesses and `mutations.py` | 16 passed. 16 failed as intended. Separate non-finite mutation failed as intended |
| `pytest -q tests/unit/test_study_provenance.py` | 258 passed |
| `CLEVERLY_TEST_TIER=static pytest -q` on all 40 static files | 15 failed, 12,249 passed, 1 skipped. Same 15 failed on BASE |
| `ruff check .`, `ruff format --check .`, `mypy` on both | All checks passed. 4,089 files already formatted. No issues in 414 source files |
| `ledger.py`, `smoke.py`, `git diff --check` | 23 entries verified. Smoke tables verified. No whitespace errors |
| `verdicts.py` on both | 94 primary, 26 paired and 440 property rows matched. All six generated pages were byte-identical |

[BASE results](evidence/readers/base-verdicts.txt) and [edited results](evidence/readers/reader-verdicts.txt) have identical verdict and page digests.

## Limits

`test_the_in_sample_pilot_arm_carries_the_joint_band` remains red. No band member was dropped to make it pass. Bash could not run 13 CI-scope cases. Missing `tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz` blocked two red-cell ledger checks. The lean checkout skipped its full-size check. No file was missing for the six studies. I did not rerun the registered studies, the whole suite, `test_method_evidence.py` or the network-dependent documentation build. Nothing was committed or pushed.
