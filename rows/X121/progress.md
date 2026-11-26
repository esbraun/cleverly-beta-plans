# X121 progress

One dated entry per step, newest last.

- 2026-11-25: row opened.
- 2026-11-26: claimed (cloud thread "Review sequential offers notebook", row admin, part (a) `interventions`); parts (b) to (f) are independent, one thread each.
- 2026-11-26: part (d) (dose-response notebook) started by thread "Review dose-response notebook". Seed sweep and cause probes on cleverly-tmle branch `claude/project-thread-9kjbo4` (reviews/notebook-review/probes/dose-response/): the page's 5% intervals cover 0.82 / 0.76 and its band 0.835, from thin true overlap the fitted density hides. Plan `plan-d.md` redraws the engine jitter (0.8 to 1.0).
- 2026-11-26: part (d) plan rev 2 after Opus review (flexible discount-model arm: 0.881 / 0.800; true nuisances: 0.934 / 0.932, so the old engine is pre-asymptotic at 5%). Implemented on cleverly-tmle `claude/project-thread-9kjbo4`: engine jitter 0.8 to 1.0, Check the fit with validate(), refusal section removed, Go deeper overlap lesson, callback; Opus implementation review and persona reader review (`reader-review-d.md`) fixes applied. Note for the row owner: `scope.md` part (d) still says three of six npcausal rows red (main reads 5/6).
