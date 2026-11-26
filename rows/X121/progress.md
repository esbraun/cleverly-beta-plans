# X121 progress

One dated entry per step, newest last.

- 2026-11-25: row opened.
- 2026-11-26: claimed (cloud thread "Review sequential offers notebook", row admin, part (a) `interventions`); parts (b) to (f) are independent, one thread each.
- 2026-11-26: part (b) `treatment-rules` taken by thread "Review treatment rules notebook"; plan `plan-b.md` (branch `claude/project-thread-q8fmz3` in both repos). X123 (d) is on main, so TR-14 and TR-5 are in scope.
- 2026-11-26: part (b) implemented on cleverly-tmle `claude/project-thread-q8fmz3`; implementation review `reviews/impl-b-review.md` (merge after fixes), fixes applied; `treatment_rules_effect` renamed `treatment_rule_effect`.
- 2026-11-26: part (e) `msm-projections` (thread "Review MSM projections notebook", branch `claude/project-thread-t386m6` in both repos): plan `plan-e.md` rev 2 after two Opus reviews (`reviews/plan-e-review-1.md`, `-2.md`, verdict implement). Page probe sweep rerun on main `e671bb7c`: slope coverage 3,782/4,000 (was 3,762); new 400-refit generated-outcome probe, all three checks L2 pass in 24 s. Notebook reworked and re-executed; main path 1,976 words.
- 2026-11-26: part (e) merged: cleverly-tmle #840 (1a9a6b71); implementation review `reviews/impl-e-review-1.md` answered in the PR. Follow-up within the part, cleverly-tmle #851 (branch `claude/project-thread-t386m6-support`): the in-sample calibration note claims a slope of 1 only for an ordinary TMLE's unpenalized, unweighted two-class `LogisticRegression`; rows T36.* and the plug-in cells on T01/T02 removed (`omitted-variable-bound-plugin-se` checks the limits, not the effect's Wald interval) and the study exempt, so three-arm continuous and known-mechanism continuous fits print experimental; review `reviews/impl-e-followup-review-1.md` answered.
