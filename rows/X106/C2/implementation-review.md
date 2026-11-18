# X106 part C2: implementation review

- Reviewed: cleverly-tmle `claude/project-thread-jlc6ss` at `d7c43b3` against main `5d34744`.
- Reviewer: Opus, medium effort, a fresh subagent given the plan, the handoff and the diff (not
  the implementer's conclusions). 2026-11-18.
- Remediation: `0a312ae`. Verdict after remediation: merge, with the plan revisions below.

## What the reviewer ran

An independent comparison with main's own engine (not the branch's transcription): 13 fits under
both engines, every record field and estimate compared by pickle bytes. Fixtures covered one to
three causes, cross-fitted and not, the factual tilt, `StratifiedNelsonAalen`, tied times, the
variance norm, walks of up to 65 steps and frozen shares up to 1.0, and steps of 500 to 10,000
that force about 8,000 overflowing pairs at dropped times. Each ran with canonical blocks and
blocks of 37, 23 and 7 rows, residency 0, 0.3 and 0.5, and ladders of 2, 3 and 4. Every risk fit
was bitwise equal to main; restricted means had equal discrete fields and floats within 2e-15.

## Findings and dispositions

| # | finding | disposition |
| --- | --- | --- |
| 1 | The determinism probe repeated only the cause hazards; a censoring learner whose predictions change was not refused, and residency then changed results (confirmed). | Fixed: the probe repeats the censoring hazards too. Witness: `test_a_learner_that_changes_between_calls_is_refused_before_the_walk[censoring]`. |
| 2 | The exact overflow check allocated full-grid arrays for a whole block beside the trial, uncounted; walk peak 19% over its prediction in a heavy-censoring, huge-step fixture (confirmed). | Fixed: the check runs over runs of units sized to a quarter of a block's walk-grid cells (`overflow_rows`), and `_trial` counts its arrays. Witness: `test_the_exact_overflow_check_stays_within_the_walk_s_prediction`. |
| 3 | `StratifiedNelsonAalen` built cell tables for every fold even when it then discarded them, and the kept tables were not counted (DR16) (confirmed, small regime). | Fixed: tables are built only for a fold whose cells fit a block; `peak_bytes(folds=)` counts them. Witness: `test_a_stratified_learner_s_cell_tables_are_counted`. |
| 4 | Nothing tested the event-time term of the grid (confirmed: removing it passed the suite). | Fixed: `test_an_event_time_with_no_jump_stays_on_the_grid`, with a learner that has no jump at an event time and a mutation control that drops event times. |
| 5a | The golden anchor is rtol 1e-10, not bitwise hashes (DR17). | Kept, recorded as plan revision R-2.2a below: the transcription is compared bit for bit with the engine; the golden numbers anchor the transcription to the engine before blocks across library versions. The reviewer's direct comparison with main covers the gap. |
| 5b | The overflow witness on the frozen fixture does not check that the overflow and the held pairs fall in the same trial. | Accepted as a known gap; the reviewer's runs with frozen shares up to 1.0 and thousands of overflowing pairs were bitwise. |
| 5c | The probe checks that the first block repeats, not that each row is predicted from itself alone. | Documented in the technical reference: the condition is stated and the probe's limit named. |
| 6 | Docs: no line on the quadratic replay cost; "up to four trial steps" holds only when a block is not kept. | Fixed in the technical reference. The 0.3 GB and 400 GB figures were checked against `peak_bytes`. |

Areas with no defect found: `ladder_decision` against the dense loop, replay with held pairs and
the factual tilt, the overflow emulation and the validity of `reach` as an upper bound in both
modes, cached Cox scales, `np.take` ordering, the off-grid sums in row order, the grid at
cross-fitted, censoring-only and target times, and residency never reaching a result with the
shipped learners.
