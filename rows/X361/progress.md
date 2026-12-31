# X361 progress

## Current state

- State: planning stopped on two failed rules, S1.
- Branches: none.
- Open PRs: none.
- Running jobs: none.
- Open decisions: how much efficiency to trade for a bounded estimate with known probabilities and whether to withdraw support with estimated probabilities.
- Next step: owner decision after [the probes](probes/findings.md).

## Log

One dated entry per step, newest last.

- 2026-12-28: row opened.
- 2026-12-28: label and severity recorded by X359's session: S2.
- 2026-12-30: reproduced on 32bbb935. The binary spline reaches supported fits. Both transfers fail the arm boundary check in probes/limits.py. No library change or plan.
- 2026-12-30: 3,000 fresh draws completed. 1,429 of 2,597 supported ATE intervals cover with the residual spline. All 2,597 pass the score check.
