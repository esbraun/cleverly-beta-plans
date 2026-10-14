# X38 progress

Branch: cleverly-tmle `claude/project-thread-osmtic` (cloud session osmtic).

| date | step | result |
| --- | --- | --- |
| 2026-10-14 | claim | plans #114 merged |
| 2026-10-14 | plan rev 1 | X38-plan.md |
| 2026-10-14 | plan review (Opus, medium per usage control: no theory, no study) | amend then implement; 2 blockers, 4 majors, 9 minors, 1 nit (X38-plan-review.md) |
| 2026-10-14 | plan rev 2 | every finding adopted; `latest` replaced by `each_node`; whole-result cloudpickle dump |
| 2026-10-14 | implementation | commit 1 pushed: panel.py, from_long_panel/to_long_panel, LongPanel design, summary line, serialize via cloudpickle, wide-path event-on-censored-row refusal; tests/unit/test_long_panel.py (38 tests) |

## Study neutrality of the wide-path refusal (review B2)

The new `_read_followup` refusal (an event value on a row whose censoring is 0) could move a
registered study only if a generator writes one. Probes on 2026-10-14 (draws at n = 1,000 or
2,000, seeds 0-2):

| generator / study | censored rows with an event value |
| --- | --- |
| point_survival_common: SURVIVAL, COMPETING, THREE_ARM, CONTINUOUS, END_OF_STUDY, DOSE | all containers build |
| canonical_ltmle_survival, canonical_ltmle_survival_crossfit, canonical_longitudinal_sdr (survival: make_longitudinal_survival) | 0 |
| canonical_ltmle_competing (finite law frame) | 0 |
| canonical_longitudinal_incremental_dropout (dropout and survival) | 0 |
| canonical_ltmle, canonical_ltmle_crossfit, full-refit bootstrap, MTP (end-of-study outcomes; the check needs event columns) | 0 / not applicable |

One unit test built such a frame on purpose: `test_influence_gateaux_competing.py::
test_censoring_at_the_competing_event_would_be_wrong` recodes death as censoring and left `R1`,
`D1` on the recoded rows. The old path ignored them; the test now sets them missing, which is
the same arithmetic. No study regenerates.

## Lockfile

`uv lock` (uv 0.11.32) added cloudpickle 3.1.2 and bumped the lock revision 2 -> 3 with
marker simplifications from the newer resolver.

## Status

- Implementation review: blocker (node order from sorted string labels) and major (one-row
  outcome copies) fixed; re-review R1-R5 fixed in 4e65bf0. See X38-impl-review.md.
- Next: fast suite, cleverly-tmle PR, CI (docs job with -W cannot run here: the sandbox
  blocks intersphinx inventories), merge.
