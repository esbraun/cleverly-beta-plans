# X340 progress

## Current state

- State: [plan.md](plan.md) rev 8 answers [plan review 6](plan-review-6.md) ([answers](plan-remediation-6.md)) and waits for a short repeat review of its one major finding. The library change is written on the branch with its tests (sections 3 and 4), the reference pages are drafted, and the study's laws, cells, gates, design test and pilot script are written (section 5). No PR.
- Branches: `claude/project-thread-qairtg` in cleverly-tmle, from main `467d1647`.
- Open PRs: none in cleverly-tmle.
- Running jobs: the second pass of the census (`run4.sh`, 18 then 27 studies, 20 draws a cell). `evidence/census/results.py` applies the rule of rev 7 to its files and writes `results.md`, which holds the studies finished so far.
- Open decisions: none.
- Next step: the repeat review of rev 8, the rest of the census, then the pilot and the design review of the study.

## Log

One dated entry per step, newest last.

- 2026-12-25: row claimed, gap reproduced, rule chosen from 71 configurations, plan rev 1 written.
- 2026-12-25: first plan review and rev 2.
- 2026-12-25: second plan review and rev 3.
- 2026-12-25: third plan review and rev 4. The decision for X338 is in its [progress.md](../X338/progress.md).
- 2026-12-25: implementation phase claimed.
- 2026-12-25: census first pass done, second pass running. It reopens the plan in two places (Current state).
- 2026-12-25: rev 5 (a raw 0 read as the pooled share) and its [review](plan-review-4.md): 1 blocker, 3 majors, 3 minors. The pooled share can hide a thin cell.
- 2026-12-25: rev 6 reads a raw 0 as the smaller of the pooled share and the prediction of the same learner on every row. Measured on three registered cells and 16 laws with thin cells (section 5a).
- 2026-12-25: [review 5](plan-review-5.md) of rev 6: 1 blocker, 1 major, 5 minors. Rev 7 withholds at every raw 0, and the code lost the stand-in and its extra fit.
- 2026-12-25: [review 6](plan-review-6.md) of rev 7: no blocker, 1 major, 6 minors. Rev 8 answers them, and the missing tests are written.
