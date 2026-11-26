# X120 progress

One dated entry per step, newest last.

- 2026-11-25: row opened.
<<<<<<< HEAD
- 2026-11-26: part (c) `separable-effects` started (thread "Review separable effects notebook"); plan `plan-c.md`, Opus plan review running. SE-S1 and SE-S2 already done on main by X124 (#755) and the X123 merge.
- 2026-11-26: (c) plan review done (Opus, revise, 14 findings folded into `plan-c.md`); implemented on cleverly-tmle `claude/project-thread-1zpgwf`, notebook re-executed, targeted fast and slow tests green; implementation review running. EC-32: false premise (`TimeToEvent(time_varying=)` takes only `None`, and a `Separable` regimen refuses covariates after baseline); covered by `longitudinal-survival`, which fits `time_varying=`; the page states the separable refusal in `where-next`. Not taken, with reasons in `plan-c.md`: SE-U3, U5, U6, U7. SE-S4 and SE-P4 (cross-page) done in the same PR.
- 2026-11-26: (c) implementation review done (Opus, fix first, 13 findings applied, notebook re-executed, targeted fast and slow tests, docs-impact, prose and `nox -s docs` green). PR cleverly-tmle #838 opened from `claude/project-thread-1zpgwf`.
=======
- 2026-11-26: (b) plan `b-plan.md`, Opus review `b-plan-review.md` (implement after fixes; RMST and calibration readings corrected), implementation, Opus implementation review `b-impl-review.md` (fixes applied). PR cleverly-tmle #839. (b) decisions: refutation and sensitivity open "Go deeper" (main path 1,978 of 2,000 words; the outline allows it when `interpret` reports them). EC-47 not added: end-of-study SDR reads the same as LTMLE on both laws of this page (team -0.1334 against -0.1319, 0.06 SE; first program identical to four decimals); its distinction (Lemma 4, mixed misspecification across nodes) needs a law where one learner class is wrong at node 1's mechanism and node 2's regression only, and `ModelSpec` learners see unnamed arrays, so no page without a new generator fits it. EC-34 not added as a cell: survival DR-TMLE matches TMLE on this draw even with an intercept-only outcome model, so its interval property cannot show on one draw; the estimate-reading dropdown links the user-guide section. Not in (b): D2R-U7 targeted rule, EC-42 learned rule, EC-33 survival C-TMLE (two covariates, nothing to select).
>>>>>>> origin/main
- 2026-11-26: (c) merged: cleverly-tmle #838 (merged by Eric at 15:33Z, before CI finished; the thread checks main CI). Part (c) done.
