# X347 progress

## Current state

- State: built, waits for independent review ([report](build-report.md)).
- Branches: `codex/x347` in cleverly-tmle, with main `7a2fd5a9` merged in.
- Open PRs: cleverly-tmle 1365, full CI.
- Running jobs: none.
- Open decisions: whether the iterated mean must also give exactly 1 while followers of weight 0 are in the sample (test T15; see section 4 on comparing the two models at a limit).
- Next step: the independent review, then the merge.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-27: defect reproduced on more routes than the finding named, four repairs compared by simulation, plan rev 1 written.
- 2026-12-27: first plan review in. Prototype changed for findings 2 to 5, and plan rev 2 written. One remediation differs: the limit 1 cells stay at the full nodes, because the hazard at a partial node did vary and an existing test states it.
- 2026-12-27: second plan review in. Its blocker: a rule can assign a treatment nobody took, and the skip for held cells hid it. Rev 3 has no skip, and applies the rule with covariates after baseline too.
- 2026-12-27: third plan review in, no blocker. Rev 4 answers it.
- 2026-12-27: plan rev 5. Two choices go past the check. The support check is repaired once for both survival models, so its extra finding E2 needs no row. And a node after a full one is refused as well when only rows of weight 0 are left, because today's rule refuses the same sample without those rows. Extra finding E1 is row X350, and E3 a sentence in the docs.
- 2026-12-28: plan rev 6 takes over the eight changes of the repeat's check. Plan phase done.
- 2026-12-29: built from plan rev 6. The full test suite did not run locally, so CI is its first run.
