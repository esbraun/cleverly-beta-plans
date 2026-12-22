# X231 progress

## Current state

- **State:** plan phase done. [plan.md](plan.md) rev 4 is final after three reviews. Implementation
  has not started; no cleverly-tmle code is changed.
- **Branches:** none with commits. Use a new cleverly-tmle branch from current main; the plan cites
  `4940e26b`.
- **Open PRs:** none. Do not open a cleverly-tmle PR until the coordinator says the 0.2.12 release PR
  is in.
- **Running jobs:** none. Scratch: none to keep; the scripts are in `pilot/`.
- **Open decisions:** none waiting on Eric.
- **Next step:** plan section 8, item 1: `_leverage_root`, the corrected curves in `_solve`, their
  algebra tests and mutations.

## Log

- 2026-12-22: Finding reproduced (3,999 fits, coverage 0.930). Cause: the variance ignores each
  unit's leverage. The correction gives 0.944 to 0.951 in both rare directions and on the original
  law, and leaves the dense control unchanged ([pilot/results.md](pilot/results.md)).
- 2026-12-22: Reviews 1, 2 and 3: 2, 0, 0 blockers and 5, 3, 1 majors, all adopted.

## Traps

- Correct the residuals and use the same `solve` as today: noise of 1e-15 on exact zeros changes the
  degrees of freedom.
- The clustered variance already divides by a leverage. Read plan section 2, "Clusters", first.
- `uv sync` took over 15 minutes in this container on 2026-12-22; start it first.
