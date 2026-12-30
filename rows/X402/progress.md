# X402 progress

## Current state

- State: plan rev 1 pushed, waiting for its independent review. Hold on library code.
- Branches: plans only, `claude/project-thread-8mh1vb`.
- Open PRs: none.
- Running jobs: none.
- Open decisions: whether the row goes on after the missed limit (plan, section 2a, point 4). The reviewer judges it first.
- Next step: check each finding of the review with the scripts in `probes/`, then write rev 2 or close the row with a documented limit.
- Raw draws were not kept. `probes/sweep.sh` with `cells-final.txt`, seeds from 500,000 and 1,000 fits gives them again in about 25 minutes on 4 cores.

## Log

One dated entry per step, newest last.

- 2026-12-30: row opened.
- 2026-12-30: fault reproduced on `ef521ad4`, limits pushed (`fafb9c18`), final test run, plan rev 1.
