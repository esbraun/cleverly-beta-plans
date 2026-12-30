
## Answers, 2026-12-30

All three are adopted at `bd66c1b0`, which changes tests only. Each assertion was run with its check taken out of the library code.

| finding | test | taken out | result |
| --- | --- | --- | --- |
| major, mixed visit | `test_the_gformula_is_not_offered_for_a_visit_with_a_flag_and_a_dose` | the mixed-visit branch of `_design_methods` | fails |
| major, compared fields of a copy | `test_a_replay_labels_the_levels_that_the_study_report_drops`, three altered copies | the name, the label, the evidence, one at a time | fails each time |
| minor, the IPSI advice | `test_restricted_means_leave_ipsi_out` leaves out the settings that the advice names, fits and calls `rmst()` | `horizons=` in the advice | fails |

With the library code intact, all pass.
