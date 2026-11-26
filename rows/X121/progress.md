# X121 progress

One dated entry per step, newest last.

- 2026-11-25: row opened.
- 2026-11-26: claimed (cloud thread "Review sequential offers notebook", row admin, part (a) `interventions`); parts (b) to (f) are independent, one thread each.
- 2026-11-26: part (b) `treatment-rules` taken by thread "Review treatment rules notebook"; plan `plan-b.md` (branch `claude/project-thread-q8fmz3` in both repos). X123 (d) is on main, so TR-14 and TR-5 are in scope.
- 2026-11-26: part (b) implemented on cleverly-tmle `claude/project-thread-q8fmz3`; implementation review `reviews/impl-b-review.md` (merge after fixes), fixes applied; `treatment_rules_effect` renamed `treatment_rule_effect`.
- 2026-11-26: part (a) `interventions` merged (cleverly-tmle #844; plan `plan-a.md`). The rerun dose probe found the raise's intervals cover 109/110/103 of 120 since Fix-9; investigation: not a code defect (the SE is the correct influence-curve SE; a density learned in sample adds noise it omits; the old 117/120 came from an inflated ratio). Follow-ups in this thread, on the coordinator's go: (a2) the support label of a point shift with a learned density; (b2) an n = 3000 study cell, in sample against 3-fold; and whether a principled `q_bounds` rule lets the page cross-fit.
