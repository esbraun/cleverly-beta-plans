# X430 progress

## Current state

- State: closing refuted by the [independent review](review.md); plan open.
- Branches: none.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Next step: after the S1 and S2 rows, plan the counted union of the review.

## Log

One dated entry per step, newest last.

- 2027-01-01: row opened.
- 2027-01-01 22:46:21 UTC 1. Reproduced at ce2f794c4. Eight rows give 5.79029121 in both orders. The 240-row difference is -0.045455 [-0.462343, 0.317980]. Next measure width.
- 2027-01-01 22:47:28 UTC 2. Keep S3. At risk .30, 0/160 priced changes. At n=240 and risk .10, 3/40 per visit count, mean savings across starts 2.69% and 3.02%. Next test a union with estimated exposure.
- 2027-01-01 22:47:45 UTC 3. The prefix estimate pays 3.900 with true chances and 3.575 with a wrong first chance. It falls below the union in 64 and 224 of 384 cases. Next check the exact union against the BASE cap.
- 2027-01-01 22:48:30 UTC 4. Stopped. Exact union capped at BASE fails 0/384 with matched loads, 92/384 and 264/384 with wrong chances. Next owner decision. No plan.
