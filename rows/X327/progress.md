# X327 progress

## Current state

- State: snmm-few-rows registered with 87 passing gates. The [run](runner-brief.md) used `de96b5af6be1`. See [paired probes](moved-studies.md). The independent review fixes landed at `d099df35`. The power test uses the checked beta quantile. All 49 targeted tests passed.
- Branches: `claude/project-thread-b4vxmq` in cleverly-tmle. CI repair at `6091bb30`.
- Open PRs: none. [cleverly-tmle #1328](https://github.com/esbraun/cleverly-tmle/pull/1328) passed CI and merged at `21689855`.
- Running jobs: none on the PR. No study was started by the CI repair.
- Open decisions: none for the CI repair.
- Next step: Confirm close-out with the row owner and archive when complete.

Decisions made in the implementation:

- A kept fit of the study is the first attempt that returns *and* shows every estimate the cell reads, so the silent cells hold 10,000 shown fits. The plan counted returned fits.
- `BLOCK_BYTES` went from 64 to 16 MiB, because the new per-row matrices set the peak of the draw. The memory guard is refitted on 98 new records.
- A contrast takes its label from its own rows after the splits are combined, never from its inputs.

## Log

One dated entry per step, newest last.

- 2026-12-24: row opened.
- 2026-12-25: defect reproduced, rule measured ([evidence](evidence/results.md)), plan rev 1 written.
- 2026-12-25: plan review 1 (2 blockers, 5 majors) answered in rev 2.
- 2026-12-25: plan review 2 (1 blocker, 2 majors) answered in rev 3.
- 2026-12-25: plan review 3 (no blocker, 2 majors) answered in rev 4. Plan phase finished.
- 2026-12-25: implementation phase claimed.
- 2026-12-25: library, tests, study code and docs draft pushed; implementation review 1 (1 blocker, 4 majors) answered.
- 2026-12-25: repeat review (1 blocker) and independent review (2 majors, both closed before) answered; [pilot](pilot.md) read, sizes stay. Next: design review, runner brief.
- 2026-12-25: [design review](design-review.md) answered, main merged, [runner brief](runner-brief.md) written. The run of `snmm-few-rows` waits for a runner.
- 2026-12-25: runner brief handed over; older studies probed, all stand; registration code pushed.
