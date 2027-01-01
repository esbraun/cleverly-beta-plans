# X395 progress

## Current state

- State: built, reviewed, study passed and registered. Waits for X352.
- Branch: cleverly-tmle `claude/project-thread-szgcdo` at 49c7f44d. It holds everything of `codex/x395`.
- Open PRs: none. Running jobs: none.
- Next step: once X352 is on main, merge main, run `tests.docs_impact`, the docs build, the static tier and the four nearest test modules, then open the PR. The [draft waivers](evidence/build/notes.md) go in its body.

## Log

- 2026-12-30: row opened.
- 2026-12-30: reproduced on fcae02df, 915 hits in 1,000 attempts.
- 2026-12-30: [severity search](probes/search.txt) confirmed S1 on fixed allocation.
- 2026-12-30: tried full widening, checked the selective rule against truth and attacked its cutoff. [Results](probes/attack.md).
- 2026-12-30: [study audit](probes/classify.txt) and [sizing](probes/size.txt) complete for available data. Thirty candidate studies lack rows.
- 2026-12-30: [plan rev 1](plan.md) ready for independent challenge.
