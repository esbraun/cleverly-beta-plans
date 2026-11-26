# X119 progress

One dated entry per step, newest last.

- 2026-11-25: row opened.
- 2026-11-26: claimed (cloud thread "Review over-time example notebooks"); planning.
- 2026-11-26: part (c) `sequential-pricing`: plan `plan-c.md` written (cloud thread "Review sequential pricing notebook", branch `claude/project-thread-eldx5a`); Opus plan review next.
- 2026-11-26: part (c): plan review (`plan-c-review.md`) implement after changes; all findings accepted; implementing.
- 2026-11-26: part (a) planned, reviewed (a-plan-review.md), implemented, implementation-reviewed (a-impl-review.md); PR cleverly-tmle #816 (branch claude/project-thread-pdl4cq). Parts (b) to (e) have their own threads.
- 2026-11-26: part (b) dropped the end-of-study SDR fit (EC-47) from `sequential-offers` because it repeats LTMLE on that law, and (c) adds none; EC-47 now lives in X120 (b) `discharge-to-readmission` (delivered in cleverly-tmle #839).
- 2026-11-26: part (c): implementation review applied (8 findings); cleverly-tmle PR #822 opened, CI running. Note for X124: g-computation's default diagnostic price model fails (singular GLM) on the banded pricing prices and its PositivityWarning speaks of outcome GLMs and an interval on a fit that reports none.
- 2026-11-26: part (e) planned (plan-e.md), reviewed (plan-e-review.md), implemented, implementation-reviewed (impl-e-review.md); PR cleverly-tmle #821 (branch claude/project-thread-kyxq9c). Side findings sent to the coordinator: a known rule on G29.g2_g5 reads supported with no rule cell on that law; the one-row bootstrap summary says its bands cover 3 rows.
- 2026-11-26: part (a) DONE: cleverly-tmle #816 merged (ffb02ba2).
- 2026-11-26: part (b) DONE: `sequential-offers` (plan `plan-b.md`, plan and implementation reviews; weighting-only lesson, stale readings fixed, probe rerun); cleverly-tmle #819 merged (3408d2d8).
- 2026-11-26: part (c) done: cleverly-tmle #822 merged (e671bb7c). Skipped findings and reasons in `plan-c.md` and `plan-c-review.md`.
- 2026-11-26: part (d) `schedules-and-intensity`: plan `plan-d.md` reviewed and remediated (plasmode dropped); implemented and reviewed; cleverly-tmle #818 merged (3f6dea23). Follow-up #820 (branch `claude/x119-d-curve`): `plotting.curve` orders a categorical odds family that moves one level, and the page uses it. Plasmode bias (0.12 SD on one 400-draw run) found to be chance: eight seeds pool to +0.028 (-0.006, +0.063); documented in the refutation docs and the page, probe `reviews/notebook-review/probes/schedules-and-intensity/plasmode.py`, no threshold change. #820 merged (25d58581). Part (d) DONE.
- 2026-11-26: part (e) DONE: cleverly-tmle #821 merged (b81383ba); follow-ups #848 (3eb27058) and #869 (6d3cdde9, rule cells for G2 and G5 in the g-formula study; G29.g2_g5 now covers a rule).
