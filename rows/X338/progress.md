# X338 progress

## Current state

- State: [plan.md](plan.md) rev 8 is final. The [last review](plan-review-7.md) found no blocker or major. No library code exists.
- Branches: none in cleverly-tmle. The plan cites code at `36e56a91` (main, after PR 1316).
- Open PRs: none in cleverly-tmle.
- Running jobs: none.
- Open decisions: none.
- X340's code is in main (PR 1329). It has a second condition, the omission reach, which plan rev 8 predates, so the plan needs a revision first. Read `_omission.py` and `with_omission_errors`. Main also has X355, whose status comes before the truncation status.
- Waits for: X54's S-l3 pull request in cleverly-tmle main. The S-l3 pull request is not PR 1318, which is S-l2 and comes first.
- Next step: in a fresh thread, take [plan.md](plan.md), section 8, step 2: check X340's interfaces, correct the anchors, repeat the first table of [results.md](evidence/results.md) on main, then the census. Then code and tests 1 to 16, the implementation review, and one independent review of the finished change before the pilot.

What a new reader could miss:

- $n$ belongs in the mean term of the ratio when it is written with standard deviations: $R=s(D)/\sqrt{s(D+O)^2+n\bar O^2}$.
- The ratio reads the first-order curve. A coefficient's `influence_curve` is the leverage-corrected one of X319.
- A blip's ratio must read the retention before its visit. From the visit's cells alone it is 1.00 where the interval covers .75.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened, gap reproduced, plan written and reviewed four times. Row X340 came out of the second revision.
- 2026-12-25: X340 replaced the 5% line by a ratio of standard errors. This row follows it, so rev 4 needs a revision.
- 2026-12-25: rev 5: the ratio measured on coefficients and blips, with the retention in a blip's omitted curve.
- 2026-12-25: fifth review and rev 6.
- 2026-12-25: sixth review and rev 7.
- 2026-12-25: seventh review and rev 8. The plan phase is done.
