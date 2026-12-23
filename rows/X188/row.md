---
order: 171
priority: S2
title: [Correct the E-value decision rule](scope.md)
status: done, merged in cleverly-tmle PR 1290
owner: thread "Reword E-value explanations [X188]"
next: none; cleverly-tmle PR 1290 merged as `c7f4de51`.
fix: S2.2 | X188 | EFA-004 · Correct the E-value decision rule | [acceptance checks](scope.md#acceptance-criteria) and merge | none
---

## Log

- 2026-12-23: claimed for the plan phase.
- 2026-12-23: confirmed at `ac229ecb`. The battery also prints only the first sentence of the reading, so it hides the trade-off and the approximation. Plan rev 1 written.
- 2026-12-23: first plan review found 3 majors and 5 minors, all adopted in rev 2.
- 2026-12-23: second plan review found 2 majors, 4 minors and 2 nits, all adopted in rev 3.
- 2026-12-23: third plan review found one nit, fixed in rev 4. Plan phase closed.
- 2026-12-23: implementation phase claimed.
- 2026-12-23: implemented on `claude/project-thread-zgv9ym`. The review found 1 major, 3 minors and 3 nits, all fixed; the repeat found nothing. Plan rev 5 corrects the direction of one worked factor.
- 2026-12-23: main and the batch merged into the branch, and six notebooks re-executed. No number moved.
- 2026-12-23: cleverly-tmle PR 1290 opened.
- 2026-12-23: PR 1290 merged as `c7f4de51`, CI green. Its one CI fix: a Markdown link inside a test string failed the link checker.
