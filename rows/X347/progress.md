# X347 progress

## Current state

- State: plan rev 6 is final. No study run is needed. The count of section 5 is the first build step.
- Branches: none in cleverly-tmle. The prototype is [prototype.patch](probes/prototype.patch) on `e59fdeb8`, a sketch and not a start for the code.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Next step: implementation in a fresh session, from plan section 8, once X337 is on main. The refusal of a policy level without a weighted row gets a short repeat review beside the code, and the merge waits for it. Read [fix.patch](evidence-review/fix.patch) and [guard.py](evidence-review/guard.py) as sketches.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-27: defect reproduced on more routes than the finding named, four repairs compared by simulation, plan rev 1 written.
- 2026-12-27: first plan review in. Prototype changed for findings 2 to 5, and plan rev 2 written. One remediation differs: the limit 1 cells stay at the full nodes, because the hazard at a partial node did vary and an existing test states it.
- 2026-12-27: second plan review in. Its blocker: a rule can assign a treatment nobody took, and the skip for held cells hid it. Rev 3 has no skip, and applies the rule with covariates after baseline too.
- 2026-12-27: third plan review in, no blocker. Rev 4 answers it.
- 2026-12-27: plan rev 5. Two choices go past the check. The support check is repaired once for both survival models, so its extra finding E2 needs no row. And a node after a full one is refused as well when only rows of weight 0 are left, because today's rule refuses the same sample without those rows. Extra finding E1 is row X350, and E3 a sentence in the docs.
- 2026-12-28: plan rev 6 takes over the eight changes of the repeat's check. Plan phase done.
