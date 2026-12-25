# X330 progress

## Current state

- State: part A is on main (cleverly-tmle PR #1322, merge commit `1cc77dbac7d8075b1ac4386e1c419ca537dc165c`). The registry dump was
  identical before and after on main `467d1647`. Part B's plan is rev 5 (section 5, after two [repeat reviews](part-b-plan-review.md)).
  Its tests are written and [reviewed](part-b-implementation-review.md) twice, with no blocker or major left.
- Branches: part B: cleverly-tmle `claude/project-thread-81yrvy`, cut from `36e56a91`, tests only.
- Open PRs: none for part A.
- Running jobs: none.
- Open decisions: none.
- Next step: merge main into part B's branch, open its PR and merge it. Open branches follow [carry-over.md](carry-over.md).
- For a later rerun of `projection-evidence` or `projection-methods`: add `_support_families/_projection.py` and `_build.py` to
  the study's module list.

## Log

One dated entry per step, newest last.

- 2026-12-24: row opened.
- 2026-12-25: plan rev 1.
- 2026-12-25: plan review (1 blocker, 7 major), plan rev 2, part A built by script.
- 2026-12-25: independent plan challenge and implementation review of part A; plan rev 3.
- 2026-12-25: repeat review of section 5 (4 major, 0 blocker), plan rev 4.
- 2026-12-25: second repeat review of section 5 (3 major, 0 blocker), plan rev 5. Part B's tests written and reviewed
  (2 major, 0 blocker). X342 opened for the scopes wider than their studies.
- 2026-12-25: part A merged. Its first CI run broke the time budget on one shard: the units of shard 1/7 ran at a median 1.65 times their
  usual time and the other shards near normal, so that shard was run once more and passed, with the budget unchanged.
