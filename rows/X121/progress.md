# X121 progress

One dated entry per step, newest last.

- 2026-11-25: row opened.
- 2026-11-26: claimed (cloud thread "Review sequential offers notebook", row admin, part (a) `interventions`); parts (b) to (f) are independent, one thread each.
- 2026-11-26: part (b) `treatment-rules` taken by thread "Review treatment rules notebook"; plan `plan-b.md` (branch `claude/project-thread-q8fmz3` in both repos). X123 (d) is on main, so TR-14 and TR-5 are in scope.
- 2026-11-26: part (b) implemented on cleverly-tmle `claude/project-thread-q8fmz3`; implementation review `reviews/impl-b-review.md` (merge after fixes), fixes applied; `treatment_rules_effect` renamed `treatment_rule_effect`.
- 2026-11-26: part (d) (dose-response notebook) started by thread "Review dose-response notebook". Seed sweep and cause probes on cleverly-tmle branch `claude/project-thread-9kjbo4` (reviews/notebook-review/probes/dose-response/): the page's 5% intervals cover 0.82 / 0.76 and its band 0.835, from thin true overlap the fitted density hides. Plan `plan-d.md` redraws the engine jitter (0.8 to 1.0).
- 2026-11-26: part (d) plan rev 2 after Opus review (flexible discount-model arm: 0.881 / 0.800; true nuisances: 0.934 / 0.932, so the old engine is pre-asymptotic at 5%). Implemented on cleverly-tmle `claude/project-thread-9kjbo4`: engine jitter 0.8 to 1.0, Check the fit with validate(), refusal section removed, Go deeper overlap lesson, callback; Opus implementation review and persona reader review (`reader-review-d.md`) fixes applied. Note for the row owner: `scope.md` part (d) still says three of six npcausal rows red (main reads 5/6).
- 2026-11-26: part (d) merged: cleverly-tmle #845.
- 2026-11-26: part (a) `interventions` merged (cleverly-tmle #844; plan `plan-a.md`). The rerun dose probe found the raise's intervals cover 109/110/103 of 120 since Fix-9; investigation: not a code defect (the SE is the correct influence-curve SE; a density learned in sample adds noise it omits; the old 117/120 came from an inflated ratio). Follow-ups in this thread, on the coordinator's go: (a2) the support label of a point shift with a learned density; (b2) an n = 3000 study cell, in sample against 3-fold; and whether a principled `q_bounds` rule lets the page cross-fit.
- 2026-11-26: part (f) `trial-with-external-data` (with X113 TR-P1) started by cloud thread "Review trial with external data notebook"; plan `plan-f.md` rev 1 written, Opus review running.
- 2026-11-26: plan reviewed twice (Opus): rev 2 changes the records offset to a constant (the page`s narrowing was a lucky draw under the old law; sweeps in `probes/f/`), rev 3 answers the minors. Implemented on cleverly-tmle branch `claude/project-thread-v8m49a`; implementation review next.
- 2026-11-26: implementation reviewed (Opus, `impl-review-f.md`) and fixed; cleverly-tmle #843 opened for part (f), CI running.
- 2026-11-26: cleverly-tmle #843 merged by Eric (15:34Z) before its CI finished; this thread checks main CI on the merge commit. Part (f) and X113 TR-P1 delivered.
