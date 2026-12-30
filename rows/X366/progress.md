# X366 progress

## Current state

- State: built and reviewed, see [independent-review.md](independent-review.md). The reviewer's commit `cf5ca9e6` waits for an independent reading.
- Branches: `codex/x366` in cleverly-tmle.
- Open PRs: cleverly-tmle PR 1370.
- Running jobs: CI on PR 1370.
- Open decisions: none.
- Next step: clear the hold once `cf5ca9e6` is read, merge when CI is green, close the row.

## Log

One dated entry per step, newest last.

- 2026-12-28: row opened.
- 2026-12-30: claimed for the plan phase.
- 2026-12-30: plan rev 1 with a trial patch and probes. The trial moved no finite number in 960 fits.
- 2026-12-30: the independent review landed with its check. Both blockers and all majors reproduce.
- 2026-12-30: plan rev 2 with an updated trial patch. Two null controls (1,392 fits) lost or moved no finite number.
- 2026-12-30: second review landed with its check; plan rev 3 and the trial patch without R7.
- 2026-12-30: Implemented rev 3 on codex/x366. The [weight list](evidence/build/weights.txt) has positive minima for all sampled designs. The [null controls](evidence/build/compare.txt) lost or moved no finite number. See the [build report](build-report.md) for the review comparisons, test results and open questions.
- 2026-12-30: build reviewed, three minors fixed in `cf5ca9e6`.
