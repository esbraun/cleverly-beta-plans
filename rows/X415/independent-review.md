# X415: independent review of the build

**Verdict: clear.** 0 blockers, 0 majors, 1 minor, fixed. Read: `codex/x415` at `448c5bcc` on cleverly-tmle `f53face3`. Opened as cleverly-tmle PR 1405.

- **Reproduced.** 134 passed and 5 strict expected failures, 26 s on 4 workers. The static tier passes (12,509).
- **Against the plan.** All 29 routes and every cell of rev 2 are there, and the three notes of the second reading are followed. Each omitted cell has a reason in the module, and the coverage test fails on a cell with neither.
- **Faults of my own**, each in a copy of the library:

| fault | result |
| --- | --- |
| an estimate reads the position of its rows | 25 shuffle checks fail. `atmle` and `curve_ep` do not pass through the edited function, and continuous longitudinal keeps the order of persons |
| weights are not normalized | 20 of 24 weight checks fail. The other four, `gformula`, `ipw`, `snmm` and `blip_projection`, still agreed |
| an estimate reads the row count | 21 of 24 weight-0 checks fail. `curve_ep` has no estimate to move, and the known failures of `drtmle` and `dose_response` hide it |

- **A limit to know.** A strict expected failure can hide a second, small fault in the same cell until its row lands. X421 and X423 end that for the two cells above.
- **Minor, fixed.** No development page named the battery. `contributing.md` and `testing-strategy.md` now do.
- **The Google checks in `runner-brief-checks.md` are not needed.** Shards 0 to 6 rerun tests of library code that this change does not touch. Shard 7, the interpreters, is what `full-ci` runs on the PR.
