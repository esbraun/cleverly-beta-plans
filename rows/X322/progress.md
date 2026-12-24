# X322 progress

## Current state

- State: implementation reviewed twice (no blocker; every finding fixed). PR 1299 waits for CI, then merges as a merge commit.
- Branches: cleverly-tmle `claude/project-thread-dp3vk8`.
- Open PRs: cleverly-tmle 1299.
- Running jobs: none.
- Open decisions: none.
- Next step: merge PR 1299 on green CI, tell the X321 thread, close the row.

## Log

One dated entry per step, newest last.

- 2026-12-23: row opened.
- 2026-12-23: finding rechecked at `ceddc6a3`: confirmed for weights, and a policy, regime or working model borrows a verdict through its name. Plan rev 1.
- 2026-12-23: plan review 1, all findings adopted in rev 2.
- 2026-12-23: plan review 2, all findings adopted in rev 3.
- 2026-12-23: plan review 3 (1 blocker, 1 major, 5 minors), all findings adopted in rev 4. `settings.md` drafts T11's table.
- 2026-12-23: plan review 4 (1 blocker, 1 major, 3 minors), all findings adopted in rev 5.
- 2026-12-23: plan review 5: ready to implement; its minor and its nit are fixed in rev 5.1. Handoff written.
- 2026-12-23: implemented plan items 1 to 12 and tests T1 to T11. The exact-event-times tutorial has two target times and a restricted horizon, so its placebo and subset checks lose their verdict: prose, callback and stored outputs follow.
- 2026-12-23: a replicate-weight design needs no axis: its PSU groups are clusters, and no measured row covers a clustered fit (T11 holds the witness).
- 2026-12-23: implementation reviews 1 (3 majors) and 2 (1 major, wording only), all fixed. X321 closes the level gap that `test_the_level_gap_is_open` pins, and then edits that test.
- 2026-12-24: CI on PR 1299 found grid counts, a tutorial's stored text and the name of an unguarded fit (fixed), and an old bug: the torch row-independence probe read uninitialised memory. Fixed in the same PR after a fresh review.
