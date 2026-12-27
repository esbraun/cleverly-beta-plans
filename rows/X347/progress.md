# X347 progress

## Current state

- State: plan rev 2 answers the [first review](plan-review.md) (1 blocker, 3 majors, 6 minors, all accepted). The repeat review reads the changes.
- Branches: none in cleverly-tmle. The prototype is [prototype.patch](probes/prototype.patch) on `e59fdeb8`, a sketch and not a start for the code.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Next step: repeat review of rev 2, then the independent challenge.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-27: defect reproduced on more routes than the finding named, four repairs compared by simulation, plan rev 1 written.
- 2026-12-27: first plan review in. Prototype changed for findings 2 to 5, and plan rev 2 written. One remediation differs: the limit 1 cells stay at the full nodes, because the hazard at a partial node did vary and an existing test states it.
