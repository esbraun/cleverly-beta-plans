# X393 progress

## Current state

- State: planning with a fourth rule: every refit solves its targeting with the default controls, whatever the fit declared.
- Branches: plans only. The trial patch is [settle.patch](probes/settle.patch).
- Open PRs: none.
- Running jobs: the draws of [declared-settle.md](probes/declared-settle.md).
- Open decisions: none.
- Next step: read the draws, then the plan.

## Log

One dated entry per step, newest last.

- 2026-12-30: row opened.
- 2026-12-30: reproduced all three routes, measured defaults and compared with solved refits and exact roots. Stopped on collateral interval loss. No study classification yet.
- 2026-12-30: tested the score split. All 16 sample_size children pass with SE 4.34% short. Stop triggered. X369 paired records project 16 saved fixed-arm intervals.
- 2026-12-30: rule 4 derived. On the exact witness it gives the exact SE under all three stopping rules. Laws and limits [declared](probes/declared-settle.md) before any other draw. Smoke only with seeds 1, 2 and 40999.
