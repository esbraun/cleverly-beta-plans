# X347 progress

## Current state

- State: plan rev 4, waiting for independent review. The [third review](plan-review-3.md) found no blocker; its 2 majors and 3 smaller findings are answered in the text and by tests T5, T11 and T16. They change no estimate or status, so no further repeat is due.
- Branches: none in cleverly-tmle. The prototype is [prototype.patch](probes/prototype.patch) on `e59fdeb8`, a sketch and not a start for the code.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Next step: the independent challenge of rev 4, then a check of its findings.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-27: defect reproduced on more routes than the finding named, four repairs compared by simulation, plan rev 1 written.
- 2026-12-27: first plan review in. Prototype changed for findings 2 to 5, and plan rev 2 written. One remediation differs: the limit 1 cells stay at the full nodes, because the hazard at a partial node did vary and an existing test states it.
- 2026-12-27: second plan review in. Its blocker: a rule can assign a treatment nobody took, and the skip for held cells hid it. Rev 3 has no skip, and applies the rule with covariates after baseline too.
- 2026-12-27: third plan review in, no blocker. Rev 4 answers it.
