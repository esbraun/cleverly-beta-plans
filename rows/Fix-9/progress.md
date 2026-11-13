# Fix-9 progress

One dated entry per step, newest last.

- 2026-11-13: row opened (Eric approved 14:54Z). Defect evidence: `rows/X70/design-review-c.md` finding 1 and its re-review (plans branch `claude/project-thread-tkiwcw`).
- 2026-11-13: plan rev 1 written (`plan.md`; probes in `probes/`, about 6 CPU-hours). Correction: tail-refined grid plus minmod-limited log-linear reading; new study `mtp-density-tails` (16.5 CPU-h) and about 442 CPU-h of regenerations. Awaiting plan review.
- 2026-11-13: plan rev 2 written; every finding of `plan-review.md` adopted, plus coordinator updates C1 (Fix-5 runs now) and C2 (`sources.md`). The reading changed to a corrected, segmented log polygon on the gap-aware tail-refined grid, chosen against the log frequency polygon, the classifier route and the shipped route on laws G, T, C, S. New study 58.9 CPU-h (73.6 with margin); regenerations 473.9 CPU-h at pre-fix rates, re-timed under PR 1. OQ1 (default `ratio`) is a decision for Eric; the recommendation is to keep `"density"` and diagnose the classifier's capped-shift stall. Probes in `probes/rev2/` (about 20 CPU-hours). Awaiting plan re-review.
- 2026-11-13 21:58: Eric chose OQ1 option "keep density, fixed": the default `ratio` stays `"density"` (corrected route); docs say when the classifier is better; Fix-9 also diagnoses the classifier route's stall on capped shifts within the row. Rev 3 records it in section 8.
