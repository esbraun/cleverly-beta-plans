# X327 progress

## Current state

- State: the library, its tests, the study code and the first draft of the docs are on the branch. Implementation review 1 is answered ([review and remediation](implementation-review-1.md)). A repeat review of the fixes and the independent review are running.
- Branches: `claude/project-thread-b4vxmq` in cleverly-tmle, at 7996c4de01a5, merge base 36006ebb4c60.
- Open PRs: none.
- Running jobs: the pilot of `snmm-few-rows` (10,000 fits a cell, in the implementation session), and a one-replicate probe of every registered study for moved row counts.
- Open decisions: none.
- Next step: read the pilot, set the study's sizes and the joint pass test, the design review, the runner brief. Then the probes of plan 5.2, the registration after the run, and `_support_rows.py` once X330's split is in main.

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
