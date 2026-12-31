# X361 progress

## Current state

- State: [Rev 2](plan.md) amended after [review check](independent-plan-review-check.md), S1.
- Branches: none.
- Open PRs: none.
- Running jobs: none.
- Open decisions: owner decision on assumption A.
- Next step: build from rev 2 after direction is confirmed.

## Log

One dated entry per step, newest last.

- 2026-12-28: row opened.
- 2026-12-28: label and severity recorded by X359's session: S2.
- 2026-12-30: reproduced on 32bbb935. The binary spline reaches supported fits. Both transfers fail the arm boundary check in probes/limits.py. No library change or plan.
- 2026-12-30: 3,000 fresh draws completed. 1,429 of 2,597 supported ATE intervals cover with the residual spline. All 2,597 pass the score check.

- 2026-12-30: Reproduced on f692d5fe, recounted first probes, checked oracle gain, attacked the rule, measured 117 grid cells and scanned 250 studies. [Second attempt](probes/second.md). No library changes.
- 2026-12-30: Checked the six findings at 0f6148eb, measured 4,800 foldwise fits, verified default and registered controls, and recounted study rows. [Rev 2](plan.md) keeps assumption A pending. No library changes.
