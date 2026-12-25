# X330 progress

## Current state

- State: part A is built and reviewed twice, with no blocker or major left. It waits for its merge slot after cleverly-tmle PRs
  1318 and 1321, and after X54 S-l3 if that is open first. Part B's plan is rev 5 (section 5, after two [repeat reviews](part-b-plan-review.md)). Its tests are written and
  [reviewed](part-b-implementation-review.md) twice, with no blocker or major left. They pass on part A's branch too.
- Branches: cleverly-tmle `claude/project-thread-62oys1` @ e74eda6c61e9b0c09428f5cb469322c2f4d82198, with main `467d1647` merged.
  Part B: cleverly-tmle `claude/project-thread-81yrvy`, cut from `36e56a91`, tests only. It merges after part A.
- Open PRs: cleverly-tmle #1322 (part A), CI running at the head below.
- Running jobs: none.
- Open decisions: none.
- Next step: once those PRs are merged, merge main, run `build.sh <tree> <checkout of main>` again on main's `_support_rows.py`,
  check that the dumps are equal, and open the PR. Then tell the open branches to follow [carry-over.md](carry-over.md).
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
