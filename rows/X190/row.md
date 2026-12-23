---
order: 173
priority: S2
title: [Expose and bound first-assessment redraw costs](scope.md)
status: S2 EFA-006 fix, cleverly-tmle PR #1293 merged
owner: Codex X190
next: Verify main CI after [#1293](https://github.com/esbraun/cleverly-tmle/pull/1293), `codex/x190-redraw` @ aa7636196f9. See [measurements](results.md) and [review](evidence-review.md). See [progress](progress.md).
fix: S2.4 | X190 | EFA-006 · Expose and bound first-assessment redraw costs | [acceptance checks](scope.md#acceptance-criteria) and merge | none
---

## Log

- 2026-12-23: Codex X190 claimed EFA-006 after checking pending claims X288 and X189.
- 2026-12-23: Plan review found two possible readings with a finite cache. Revision 2 passed independent repeat review.
- 2026-12-23: Claim #2203 and plan #2209 merged. Preview, deferral and benchmark code pushed.
- 2026-12-23: Implementation review remediated. Repeat design review cleared the paired benchmark.
- 2026-12-23: #2222 merged. One GCP slot allocated for the paired run.
- 2026-12-23: All 29 records verified, including the planted fault and both cache paths. Evidence review cleared.
- 2026-12-23: #2245 merged. GCP checks passed, VM and disk deleted. Opened cleverly-tmle #1293.
- 2026-12-23: The shared vector-reader check now pins the two legitimate declaration differences. [Review](vector-review.md) clear, both cases passed, #1293 CI restarted.
- 2026-12-23: CI passed the vector cases and exposed an unseeded inner fold in a plotting fixture. [Independent review](plot-review.md) cleared the seed fix and mutation control.
- 2026-12-23: [cleverly-tmle #1293](https://github.com/esbraun/cleverly-tmle/pull/1293) merged as 3bbcf89e829 after all three workflows passed. [Benchmark and controls](https://github.com/esbraun/cleverly-beta-plans/blob/2ceef89aba478716e57539cdfba729a88f59d1c8/rows/X190/results.md) verified, no remaining GCP compute or disk.
