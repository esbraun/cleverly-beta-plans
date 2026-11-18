# Handoff: X106-J1 (cut SurvivalCTMLE candidate retention)

Superseded 2026-11-18: the thread resumed. Current state is `comparison-plan.md` rev 3, `runner-brief.md` and `rows/X106/progress.md`; candidate `1da5f7dc`.

- Written: 2026-11-15 00:55 UTC by session session_015s36Cn32oxAdDmQrvbs2Z4
- Thread: Cut survival C-TMLE candidate retention (cmsg_01SGEzGjUnRawkmyRzYxJfL9GF25WBhFmF9qPKfdkCwEQm)
- Reason for the restart: other (Eric paused threads for usage, 2026-11-15 00:47Z)

## State

Comparison plan rev 1 (`rows/X106/J1/comparison-plan.md`) had its Opus-medium design review
(`rows/X106/J1/design-review.md`): REVISE, majors 1-3. All code-side findings are done on the
cleverly-tmle branch: the mechanism caches now hold fits only (no row predictions, no pair cache);
`path()` hands each accepted position to a `visit` callback and keeps only the latest accepted,
the pass best and what `visit` keeps, so a fit holds at most 4 + (finished keys) positions,
independent of p (answers major 3 by removing the growth rather than adding a guard); folds run
first and the full path keeps only the chosen position; counts are strict (`_PathCounts`, KeyError
on a missing path); `target_solves`, `candidate_pairs` on `SurvivalSelection`, summary row
"Solves". Bitwise to main on probe 10k (and 100k at the earlier prototype 461c20af: 737 MiB
against 2,215 MiB, fit 86.6 s against 81.6 s single runs). 81 targeted tests pass
(`test_survival_ctmle.py` + new `test_survival_ctmle_retention.py`, 13 witnesses incl.
reference-path byte equality, tie/rule mutants, live-position bound, reference mechanisms with an
all-censored crafted mask, double-count warning on a separation law).

## Branches and commits

| repo | branch | head commit | pushed | notes |
| --- | --- | --- | --- | --- |
| cleverly-tmle | claude/project-thread-csqt70 | 4bc726f4 | yes | from main b2cc2573 |
| cleverly-beta-plans | claude/project-thread-csqt70 | see git log | yes | no plans PR opened yet |

## Pull requests

none

## Runs in progress or pending

S1 (p = 6, T = 4, 10k) at candidate 461c20af: baseline 138.7 s / 4,561 MiB, candidate 142.4 s / 439 MiB, bitwise (`evidence/2026-11-15/s1-prototype.log`).

none running. Harness ready in `rows/X106/J1/evidence/2026-11-15/` (child.py with strict digest
incl. statuses, summaries and ru_maxrss; drive.py; stats.py; witnesses.py w1-w9, w3c; replay.py
for 7 survival-ctmle study keys). Prototype W1-W9 and replays bitwise (logs there), at older
candidate commits: rerun at the final head.

## Next steps

1. Rerun W1-W9 (w7 now on the separation law), replay.py and probe 100k at 4bc726f4 (worktrees
   /home/user/wt-base, /home/user/wt-cand are scratch; recreate). Re-measure 100k time: the
   per-position prediction rebuild cost about 6% in one run; the 1.15 limit applies.
2. Write comparison plan rev 2 adopting design-review findings 1-17: W3 = natural ties on W1/W2
   (done in unit tests); W7 on separation law; remaining memory now O(1) positions in p
   (state the bound, add a wide cell n = 50k, p = 6, T = 4, one pair, descriptive); W4 drop the
   all-censored claim (covered by the unit reference-mechanism test); digest additions; declare
   the "Solves" row; ru_maxrss; ~2 h campaign goes to a runner thread (Sonnet medium) with a
   brief; spot replay with glower/binarized/s2 keys; stress-dimension statements; argmin tie note.
3. Re-review rev 2 (Opus medium), then plans PR (comparison plan, reviews, evidence, progress line).
4. Implementation review (Opus medium subagent), then runner brief for pilot + paired cells.
5. Doc sentence in docs/technical-reference/collaborative-tmle.md (after the `clipped` sentence)
   naming `target_solves`/`candidate_pairs`; prose check + ledger.
6. Acceptance packet `rows/X106/J1/acceptance.md`, PR, admin-merge on green, post-merge 100k check.

## Waiting on the user

none

## Expected relays

none

## Timers and subscriptions to restore

none
