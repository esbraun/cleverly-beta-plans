# X120 progress

One dated entry per step, newest last.

- 2026-11-25: row opened.
- 2026-11-26: part (c) `separable-effects` started (thread "Review separable effects notebook"); plan `plan-c.md`, Opus plan review running. SE-S1 and SE-S2 already done on main by X124 (#755) and the X123 merge.
- 2026-11-26: (c) plan review done (Opus, revise, 14 findings folded into `plan-c.md`); implemented on cleverly-tmle `claude/project-thread-1zpgwf`, notebook re-executed, targeted fast and slow tests green; implementation review running. EC-32: false premise (`TimeToEvent(time_varying=)` takes only `None`, and a `Separable` regimen refuses covariates after baseline); covered by `longitudinal-survival`, which fits `time_varying=`; the page states the separable refusal in `where-next`. Not taken, with reasons in `plan-c.md`: SE-U3, U5, U6, U7. SE-S4 and SE-P4 (cross-page) done in the same PR.
- 2026-11-26: (c) implementation review done (Opus, fix first, 13 findings applied, notebook re-executed, targeted fast and slow tests, docs-impact, prose and `nox -s docs` green). PR cleverly-tmle #838 opened from `claude/project-thread-1zpgwf`.
