# X335 progress

## Current state

- State: code reviewed and clean ([implementation-review.md](implementation-review.md)).
- Branches: cleverly-tmle `claude/project-thread-o6u2nc` at `4b969a50` holds `codex/x335` (`a764d66b`), the tutorial repair and the review's fixes. `codex/x335` takes it with the next push that is ready for CI.
- Open PRs: cleverly-tmle 1362 (label full-ci). On its next head, read the 3.11 shard 5/6 of the tests: it timed out in checkout at `a764d66b`.
- Running jobs: the sizing pilot, four runners, branches `x335-pilot-A` to `x335-pilot-D` of this repo, folder `evidence/pilot/`; the refits of 40 committed draws a cell for the three older studies; the repair run for the study's registered form.
- Open decisions: none.
- Next step: read the pilot, set the sizes, look at the repair, declare, run, read, merge.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-28: pilots (`evidence/`, table `summary.csv`; the draws are not kept, the scripts make them again) and plan rev 1.
- 2026-12-28: plan review, its remediation, new pilots (rare arm, strong confounding, three nodes with the mechanism refitted) and `chances.py`. Plan rev 2.
- 2026-12-28: repeat of the plan review, clean after 4 text fixes. Plan rev 3.
- 2026-12-28: independent challenge and its check. New draws of the rare arm and no effect are described in the check; scripts in `evidence-review/`.
- 2026-12-28: independent challenge, its check, and plan rev 4.
- 2026-12-28: the challenge's repeat, 4 minors, plan rev 5 final.
- 2026-12-28: built, pushed, and merged with main. The conflicts were text only: both sides' entries stay, and the support cases of G47 and T57 are gone.
- 2026-12-29: review of the finished change; fixes pushed; pilot briefed (about 76 CPU-hours).
