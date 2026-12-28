# Review of every cleverly-tmle test

Eric asked for it on 2026-12-27: keep tests of a seam a user meets, of a result a user sees or of a
fundamental algorithm, and remove or redesign the rest. cleverly-tmle PR 1336 took the checks that
broke CI. This folder holds the read of all other tests, one file per batch of modules, against
commit 9045b978 of that PR. No statistical check, threshold, seed or registered study result may
change.

## How a batch is read

A reviewer reads each test function's name, purpose and assertions from a digest, and opens the code
wherever a test looks weak, duplicated or tied to internals. The categories:

- **remove**: trivial, or covered by another test that is named;
- **redesign**: a real concern tested through an internal detail that a refactor breaks, or by a
  fragile measure (wall time, exact message text, call counts, source text);
- **merge**: several tests that repeat one setup or one claim;
- **gap**: a user-facing seam or an algorithm with no good test.

Findings are proposals until verified. The fixes land in cleverly-tmle pull requests, listed here.

| batch | modules | state |
| --- | --- | --- |
| 01 | access_summaries to available_memory | [read](batch-01.md) |
| 02 | backends_and_api to categorical_incremental_design | [read](batch-02.md) |
| 03 | categorical_incremental_exact to continuous_msm_weighted_fluctuation | [read](batch-03.md) |
| 04 | continuous_survival to cumulative_bound_rate_design | [read](batch-04.md) |
| 05 | curve_assessment to drtmle_missing | [read](batch-05.md) |
| 06 | drtmle_missing_multi_arm to few_cluster_point_laws | [read](batch-06.md) |
| 07 | few_cluster_reference to incremental_tilt_range_support | [read](batch-07.md) |
| 08 | inference to learned_regimen_three_node_adaptive_design | [read](batch-08.md) |
| 09 | learned_regimen_three_node_design to learned_rule_strata_design | [read](batch-09.md) |
| 10 | learned_rule_strata_harness to longitudinal_masks | [read](batch-10.md) |
| 11 | longitudinal_memory_guard to mediation_registry | [read](batch-11.md) |
| 12 | mediation_result to omitted_variable_fold_limits | [read](batch-12.md) |
| 13 | omitted_variable_part_g to plotting_confounding | [read](batch-13.md) |
| 14 | plotting_core to projection_deciding_units | [read](batch-14.md) |
| 15 | projection_evidence_design to repeated_outcome_ipsi_mutations | [read](batch-15.md) |
| 16 | repeated_outcome_refusals to score_silent_cells | [read](batch-16.md) |
| 17 | sdr_below_tail_size_reading to skew_interval_sites | [read](batch-17.md) |
| 18 | small_sample_reference to study_source_columns | [read](batch-18.md) |
| 19 | summary_and_message_accuracy to variable_importance_design | [read](batch-19.md) |
| 20 | variants to zepid_runner_failures | [read](batch-20.md) |

## Pull requests

- cleverly-tmle PR 1336, merged 2026-12-28: list and wording checks removed, the `static` tier and the
  `preflight` job.
- cleverly-tmle PR 1337, merged 2026-12-28: the findings of all 20 batches. Four independent reviews: no
  blocker, one major (fixed), nine minor (fixed or stated in the PR). A mutation check of the removed
  tests (about 110 faults, 388 tests read) found 11 gaps, each now tested.
- cleverly-tmle PR 1338, merged 2026-12-28: five small library faults that the review showed, with an
  independent review. The free function `simulated_confounding` now refuses a regimen `riesz_tmle` fit.

## Left open, no owner yet

- Choices for Eric: the `PRE_CHANGE` pins in `test_learned_rule_arms.py` and
  `test_longitudinal_design_rows.py`; the report-text tests of `test_long_horizon_pilots.py`;
  `tests/canonical/atmle_equivalence.py` with its test module. Kept as they are.
- Small clean-ups listed under "Left for others" in the four `applied-*.md` files: the pending state
  of the option fixtures, `file::function` sources in `support_cases.py`, `POINT_QUALIFIERS`, a
  shared `fits_differ_reading`, and `stamp` in the `ipsi_repeated` pilot.
