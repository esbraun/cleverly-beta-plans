# X395 progress

## Current state

- State: built and reviewed. The study is cleared and waits for its runner's result.
- Branches: cleverly-tmle `codex/x395` (build, 71983abf) and `claude/project-thread-szgcdo` (build plus added tests).
- Open PRs: none. The PR opens after X352 is on main and taken in.
- Running jobs: the study run, [brief](runner-brief.md).
- Next step: read `<time>-X395-study.md`, register the study as `policy-ratio-interval` was (rows, run record, verdicts, evidence page, grid), then the merge.

## Log

- 2026-12-30: row opened.
- 2026-12-30: reproduced on fcae02df, 915 hits in 1,000 attempts.
- 2026-12-30: [severity search](probes/search.txt) confirmed S1 on fixed allocation.
- 2026-12-30: tried full widening, checked the selective rule against truth and attacked its cutoff. [Results](probes/attack.md).
- 2026-12-30: [study audit](probes/classify.txt) and [sizing](probes/size.txt) complete for available data. Thirty candidate studies lack rows.
- 2026-12-30: [plan rev 1](plan.md) ready for independent challenge.
