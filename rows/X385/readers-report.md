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

## Part II. Final reader report after review

**All 33 original failures pass. All 727 tests in the 13 study files pass.** The six complete records reproduce 94 primary, 26 paired and 440 property verdict rows. All 13 generated page sections are byte-identical. Only the requested prose on two pages changed. The remaining static and band failures also fail on BASE.

BASE is `7dfd8a84acce6f1e646b515d46098532d93bf424`. This part supersedes the open questions and proposals in Part I. The [review](evidence-review/readers/README.md) and [band ruling](evidence-review/build-questions/README.md) govern the readings below. Study source locations are under `tests/studies/`, tests under `tests/unit/` and pages under `docs/technical-reference/method-evidence/`.

### Shared readers and callers

`evidence/schema.py:55–84` keeps the point and diagnostic SE for `constant_node_plugin` and `constant_arm_cell_plugin`. Both limits and the p-value are NaN. The draw stays in the denominator, covers nothing and rejects nothing. `evidence/properties.py:528–574` applies that rule to property rows. Strict readers retain their finite-input checks and refuse other unavailable inference. Other studies keep the existing plug-in reading of unrelated statuses.

The local interval and value-row implementations are gone from `_learned_rule_law.py:603`. The count helper remains. `canonical_ltmle.py:288–335` uses the shared reader without the local interval function or the old option. The primary callers are `canonical_sdr_repeated.py:614` and `canonical_thin_node_supplement.py:146`. SDR property rows and pilot rows use `sdr_repeated_properties.py:568–589,1975`.

| Learned-rule study | Fit check | Primary or bound reading | Property reading |
| --- | --- | --- | --- |
| In sample | `_learned_rule_in_sample_law.py:347` | `learned_rule_in_sample.py:254` | `learned_rule_in_sample_properties.py:201,258` |
| Optimal value | `_learned_rule_optimal_law.py:466` | `learned_rule_optimal_value.py:353` | `learned_rule_optimal_value_properties.py:210,218` |
| Strata | `_learned_rule_strata_law.py:545` | `learned_rule_strata.py:273` | `learned_rule_strata_properties.py:242,344,376,383` |
| OVB limits | `_learned_rule_ovb_limits_law.py:1382` | The same file at 1041 and 1419 retains each end’s own spread and constant flag | `learned_rule_ovb_limits_properties.py:790` keeps the count |

[Appendix A lists every caller by file, line and enclosing function](evidence/readers/calls.txt). The [inventory](evidence/readers/inventory.py) found 115 calls to `reported_inference`, 10 to `reported_pvalue`, 199 to `replicate_row`, 28 to the shared `regimen_rows` and 50 to `joint_coverage_rows`. These are call sites, including tests and pilots. Of the 50 band calls, 42 are under `tests/studies/`, one is in `tests/long_horizon_pilots.py:878` and seven are unit-test calls.

### Explicit diagnostic readings

| Study | Declaration and scope |
| --- | --- |
| `adaptive-iptw` | `adaptive_iptw_properties.py:28–31,189` says “On a non-inferential status `std_error` and `covered` hold the plug-in diagnostic” and “no verdict outside `spread` reads them.” Its estimate writer explicitly requests the diagnostic. |
| `adaptive-iptw-repeats` | `adaptive_iptw_repeats_properties.py:3–6,16–17,131` says “The row writers and the convergence columns are the gate study’s” and calls the spread “the plug-in SE over the empirical SD of the parametric fit of law VL1 (reported, no verdict)”. It uses the same writer. |
| `fold-evaluated-strata` | Only `sparse_event_diagnostic` opts in at `fold_evaluated_strata_properties.py:352`. Lines 44–53 say “no margin is read and no verdict forms” and “The summary publishes, for both fits, the coverage and the SE ratio with their intervals”. `_fold_evaluated_strata_law.py:502–505` names “the plug-in diagnostic when a constant stratum arm withholds it”. |

The argument reads only what the plug-in accessors retain. A real constant arm cell can already have empty plug-in limits and p-value. [Diagnostic witnesses](evidence/readers/diagnostics.py) supplied finite values to make the distinction observable. Removing the argument changed all 14 synthetic rows from hits and rejections to neither. The real sparse-stratum witness also passed.

### Thin nodes and the pilot

`thin_node_supplement.py:400–459` first builds each comparison arm with its own added variance. A constant level keeps that arm’s logit SE and no limits. `_arm` at 513 keeps the draw. The width calculation at 586 divides the arm’s mean SE by the empirical SD of its errors. The registered gate uses the rule arm. No comparison threshold changed.

`thin_node_supplement_pilot.py:51–101,159–165,174–196` separates constant draws from shown draws and lost fits. Both measured groups supply spreads and only shown intervals can cover. I changed the sizing arithmetic as well as the docstring because subtracting only shown draws from attempts still charged constant levels to the failure bound. The previous pilot table has no constant count and keeps its recorded reading. `canonical_thin_node_supplement.py:5–8` and `thin-node-supplement.md:46–48,78–80,246` distinguish present accounting from the historical run.

### Partial bands and controls

`evidence/simultaneous.py:307,386,486–597` applies one rule to every caller. Missing names must equal the constant-node names. The available band must agree with its own statistic. Missing a different member, adding a member or losing the band with two or more available members still raises outside the existing refusal paths. Fewer than two available members can leave no band. The constant-arm skip keeps its previous rule.

The incomplete band alone misses. Its statistic is the whole-family critical value from the retained curves plus `REFUSED_MARGIN`. The pointwise control reads all retained intervals. The observer at 593 records incompleteness, subset coverage and the full-family result for replay.

In the two SDR P2 test draws at n = 1,000, one band was complete and covered. The other covered all 13 available members of 15. Its full-family critical value was 2.805532 and its statistic 3.805532, a miss. The pointwise statistic was 1.719306 against 1.959964, a hit. Both control rows matched their independent whole-family readings exactly.

[The replay check](evidence/readers/bands.py) counts incomplete bands as misses and omits them in a second reading. A pass in only one stops the replay. With one incomplete draw among 2,400 synthetic draws, 2,262 hits passed both ways. At 2,241 hits only omission passed. At 2,332 only counting the miss passed. Both disagreements stopped. These are boundary tests. The committed SDR band had 35,984 hits in 38,000 draws and no historical membership flags. Its complete-only coverage and subset coverage cannot be recovered from those rows.

### Interpolating control

`learned_rule_in_sample_properties.py:275,454–470` retains the tree and its original SE-ratio gate. The shown-only calculation and `report_interpolation` are gone. The committed 7,200 draws give an upper endpoint of 0.3992 against 0.93. `learned-rule-in-sample.md:122–123` explains that the package showed no interval in the control fits examined and that the control tests the gate. `evidence/document.py` is unchanged.

### Tests and mutations

All 23 [in-memory mutation cases](evidence/readers/second_mutations.py) failed as intended. The unmodified witnesses passed.

| Witness | Defects caught |
| --- | --- |
| `test_learned_rule_in_sample_harness.py:439,452,479,506` | Drop withheld tree draws, restore hidden limits or tests, ignore the diagnostic argument for either status, bypass finiteness or admit unrelated inference. With all tree draws marked withheld, quadrupling the retained SEs reverses the gate. |
| `test_thin_node_supplement_design.py:88,113` and the primary draw-0 check | Reuse the rule spread, drop constant draws, erase the pilot count, charge failures or put the point back in the limits. On the three `unequal` draws the wrong spread made the binomial and oracle width ratios both 1.637236. |
| `test_simultaneous_cells.py:113,250,277,337` | Refuse the existing arm skip, admit non-finite members, reject a singleton, accept a subset hit or critical value, charge the control a miss, misreport subset coverage or allow another missing member. |
| `test_sdr_repeated_method_study.py:335,1281` | Require a complete returned band on the real P2 partial draw. The check of positive diagnostic spread remains. |

### Commands and comparison

[Shell selections](evidence/readers/second.ps1) used each tree’s own `src` and root first and checked `cleverly.__file__`. Pytest ran serially with a fresh temporary directory, bytecode and pytest caching disabled. [Exact last lines, failing test names and witnesses](evidence/readers/second-checks.txt) accompany the results.

| Command or selection | BASE | Edited |
| --- | --- | --- |
| `pytest -q` on the first 33 failures | 1 failed, 32 passed | 33 passed |
| `pytest -q` on the 13 study files | 1 failed, 723 passed | 727 passed |
| `pytest -q tests/unit/test_study_provenance.py` | 258 passed | 258 passed |
| `pytest -q` on `test_simultaneous_cells.py` and `test_band_scale.py` | 1 failed, 60 passed | 1 failed, 63 passed |
| `CLEVERLY_TEST_TIER=static pytest -q` on the static files | 15 failed, 12,249 passed, 1 skipped | Same 15, 12,249 passed, 1 skipped |
| `ruff check .` | All checks passed! | All checks passed! |
| `ruff format --check .` | 4,089 files already formatted | Same |
| `mypy` | Success, no issues in 414 source files | Same |
| Focused and adjacent selections | — | 9 passed and 3 passed |
| `second_mutations.py` | — | 23 failed as intended |
| `tests.prose --path` on both edited pages | — | Both exited 0. Last advice was “Split one only where it carries more than one idea.” |
| `git diff --check` on edited paths | — | No whitespace errors |

[Verdict reader](evidence/readers/verdicts.py), [BASE digests](evidence/readers/second-base-verdicts.txt), [edited digests](evidence/readers/second-tmle-verdicts.txt) and [comparison](evidence/readers/compare.py) cover all six complete records. The comparison ended “All verdict digests and generated sections match. Same static and band failures.”

| Study | Primary | Paired | Property |
| --- | ---: | ---: | ---: |
| `learned-rule-in-sample` | 2 | 0 | 13 |
| `learned-rule-strata` | 16 | 0 | 76 |
| `learned-rule-optimal-value` | 1 | 0 | 6 |
| `learned-rule-ovb-limits` | 22 | 0 | 136 |
| `longitudinal-repeated-sdr` | 52 | 26 | 123 |
| `thin-node-supplement` | 1 | 0 | 86 |

### Provenance and limits

`tests/canonical/provenance-revisions.md:193–323` records the study-module judgements. The inventory verified 122 entries and listed [496 shared framework hash pairs](evidence/readers/framework.txt) in recorded/current order. No recorded hash, manifest, study row, law, seed, sample size or threshold changed. New fits can change coverage and width. No registered study was rerun.

[Appendix B lists all 245 incomplete studies, their directories, omitted counts and missing inputs](evidence/readers/absent.txt). The index marked 15,300 files absent. Those omissions prevent recomputing the affected verdicts and validating those pages from complete records. The all-study band identity check stopped at `tests/canonical/adaptive_iptw/property-replicates.parquet`. Two static ledger tests needed `tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz`. Bash could not start for 13 CI-scope tests. The lean checkout skipped its full-size check.

The historical records cannot establish both readings for newly incomplete bands. That remains a replay check. I did not run the full suite, `test_method_evidence.py`, the unrelated hazard golden test or the network-dependent documentation build. The comparison worktree stayed clean. Nothing was merged, rebased, committed or pushed.
