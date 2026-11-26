# X121 progress

One dated entry per step, newest last.

- 2026-11-25: row opened.
- 2026-11-26: claimed (cloud thread "Review sequential offers notebook", row admin, part (a) `interventions`); parts (b) to (f) are independent, one thread each.
- 2026-11-26: part (b) `treatment-rules` taken by thread "Review treatment rules notebook"; plan `plan-b.md` (branch `claude/project-thread-q8fmz3` in both repos). X123 (d) is on main, so TR-14 and TR-5 are in scope.
- 2026-11-26: part (b) implemented on cleverly-tmle `claude/project-thread-q8fmz3`; implementation review `reviews/impl-b-review.md` (merge after fixes), fixes applied; `treatment_rules_effect` renamed `treatment_rule_effect`.
- 2026-11-26: part (f) `trial-with-external-data` (with X113 TR-P1) started by cloud thread "Review trial with external data notebook"; plan `plan-f.md` rev 1 written, Opus review running.
- 2026-11-26: plan reviewed twice (Opus): rev 2 changes the records offset to a constant (the page`s narrowing was a lucky draw under the old law; sweeps in `probes/f/`), rev 3 answers the minors. Implemented on cleverly-tmle branch `claude/project-thread-v8m49a`; implementation review next.
- 2026-11-26: implementation reviewed (Opus, `impl-review-f.md`) and fixed; cleverly-tmle #843 opened for part (f), CI running.
- 2026-11-26: cleverly-tmle #843 merged by Eric (15:34Z) before its CI finished; this thread checks main CI on the merge commit. Part (f) and X113 TR-P1 delivered.
