# Handoff: X106-C2 (exact bounded-memory continuous-time survival TMLE)

- Written: 2026-11-15 00:50 UTC by the C2 design session
- Thread: Design bounded-memory continuous survival (cmsg_01SGEzGjUnRawkmyRzYxJfL9UBJw7gA1WRiA2ekVvbj3wr)
- Reason for the restart: finished phase. The design ran at Opus high. Implementation and later
  work go to an Opus medium continuation, per Eric's model rule.

## State

The design is accepted for implementation. `rows/X106/C2/comparison-plan.md` rev 2.1 holds both
the design note and the comparison plan. Its reviews are in `design-review.md`: review 1 REVISE,
with every finding adopted in rev 2. The re-review of rev 2 gave C2a READY, C2b READY and C2c
REVISE, and every re-review finding is adopted in rev 2.1. C2c's ordered commit (R2) is written
into 2.10, and the implementation review checks it before C2c's PR. No code has been written yet.

## Branches and commits

| repo | branch | head commit | pushed | notes |
| --- | --- | --- | --- | --- |
| cleverly-tmle | none yet | main `b2cc2573` is the baseline | n/a | branch from main when you start; re-read the locators there |
| cleverly-beta-plans | claude/project-thread-6dfcms | see plans PR #671 | yes | plan, reviews and evidence |

## Pull requests

| repo | PR | state | CI on head | open review threads | mergeable |
| --- | --- | --- | --- | --- | --- |
| cleverly-beta-plans | #671 | merged by the design session once plans-check is green | | 0 | |

## Runs in progress or pending

None. Benchmark cells from 16k up go to run-only runner threads (Sonnet medium), using briefs you
write (plan section 6).

## Waiting on the user

none

## Expected relays

The X6 thread (cmsg_01SGEzGjUnRawkmyRzYxJfL9HkphEkRHZ51pe3pjKrUhJu) knows the porting rule.
Whichever of C2 and X6 PR A merges second ports the other (plan section 7). Tell X6 when C2's PR
opens.

## Timers and subscriptions to restore

none

## Decisions taken since the plan

- C2 does not wait for X6 PR A (coordinator brief, 2026-11-15), against X106 plan 3.3's order.
- One algorithm. Budget, residency, ladder length and `n_jobs` never change results (seeded-fit
  invariant).
- Results are bitwise with main for risk targets with CoxHazard and StratifiedNelsonAalen. Cox
  `exp(lp)` must be cached from the full-fold call, because gemv on row subsets is not bitwise.
- C2c (threads) ships as a second PR, with its threshold set from a pilot.

## Next steps

1. Branch cleverly-tmle from main. If X6 PR A has merged, follow plan section 7 for porting.
2. Implement C2a and C2b as plan section 2.11 lays out, with every witness in section 5. Record
   R1's off-grid vector witness in the plan as you start.
3. Run an implementation review (Opus medium) and remediate.
4. Run the 1k, 4k and 8k benchmark pairs in-thread. Write runner briefs for 16k, 32k, 100k, 300k,
   1m and the C2b pair.
5. Run the 2.4 study replays (plan section 7). Write the acceptance packet
   `rows/X106/C2/acceptance.md`.
6. Open the cleverly-tmle PR, admin-merge it on green, tell the coordinator and the X6 thread, and
   do the post-merge 100k check.

## Do not redo

The pilot (`rows/X106/C2/evidence/2026-11-15/`) and the review checks (`evidence/2026-11-15/review/`).

## Lost or uncommitted state

none
