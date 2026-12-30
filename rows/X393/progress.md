# X393 progress

## Current state

- State: [plan](plan.md) rev 1 waits for its independent challenge.
- Branches: plans only. The trial is [settle.patch](probes/settle.patch), against cleverly-tmle `2e70534f`.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Next step: the challenge, its check, then the build.

## Log

One dated entry per step, newest last.

- 2026-12-30: row opened.
- 2026-12-30: reproduced all three routes, measured defaults and compared with solved refits and exact roots. Stopped on collateral interval loss. No study classification yet.
- 2026-12-30: tested the score split. All 16 sample_size children pass with SE 4.34% short. Stop triggered. X369 paired records project 16 saved fixed-arm intervals.
- 2026-12-30: rule 4 derived. On the exact witness it gives the exact SE under all three stopping rules. Laws and limits [declared](probes/declared-settle.md) before any other draw. Smoke only with seeds 1, 2 and 40999.
- 2026-12-30: D1 to D5 run (CPU 1.9 hours), all limits met ([output](probes/output-settle.txt)). Added after: working models, the parts of the rule removed one at a time, and the default fits beside the pinned ones. Plan rev 1.
