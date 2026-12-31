# X395 progress

## Current state

- State: plan rev 2 final. The build waits for X334 and X352.
- Branches: none created.
- Open PRs: none.
- Running jobs: the rest of the replay, two runners ([brief](audit-run/runner-brief.md)), branches `claude/x395-audit-a` and `claude/x395-audit-b` once started.
- Open decisions: [recommendations](plan.md#9-open-questions-and-recommendations).
- Next step: read the replay, then build.

## Log

- 2026-12-30: row opened.
- 2026-12-30: reproduced on fcae02df, 915 hits in 1,000 attempts.
- 2026-12-30: [severity search](probes/search.txt) confirmed S1 on fixed allocation.
- 2026-12-30: tried full widening, checked the selective rule against truth and attacked its cutoff. [Results](probes/attack.md).
- 2026-12-30: [study audit](probes/classify.txt) and [sizing](probes/size.txt) complete for available data. Thirty candidate studies lack rows.
- 2026-12-30: [plan rev 1](plan.md) ready for independent challenge.
