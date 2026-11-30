# X54 progress

One dated entry per step, newest last.

- 2026-11-29: row opened for part (l), after parts (j) and (k) closed (archive `afa6e13`). Plan rev 1 next.
- 2026-11-29 23:3x: plan rev 1 written (pilots `diag/l-pilot/`); plan review 1 next.
- 2026-11-29 23:5x: plan review 1 (`plan-review.md`): amend then implement, 2 blockers (B1 the share law fails the in-sample ATE at 10 clusters too; B2 the refactor loosens unmeasured LTMLE labels), 8 majors, 10 minors, 4 nits. Remediation next, after the #921 main fixes in cleverly-tmle #924.
- 2026-11-30 01:0x: plan rev 2 (all 24 review-1 findings adopted, remediation table in `plan-review.md`): B1 confirmation first; M1 scope adds every other estimate, with `unmeasured_estimand_plugin` below 40 for the unmeasurable ones; budgets S-l1 750, S-l2 1,360, S-l3 3,860 CPU-h. Plan review 2 next.
- 2026-11-30 01:1x: plan rev 2.1 for X129 (no learner tracking): section 2 states that no floor, status or qualifier keys on a learner; the study GLMs are the estimator-isolating arm; the few-cluster adaptive gate is unchanged and its re-keying stays with X129. No study, floor or budget changed.
- 2026-11-30 01:2x: plan review 2 (`plan-review-2.md`) of rev 2.1: amend then implement, 2 blockers (B1 the derived-estimate rule covers only `contrast()`; B2 the per-key sizing rule cannot terminate), 7 majors, 10 minors, 3 nits; no X129 finding. Rev 3 next, after the #924 main fix.
- 2026-11-30 04:1x: plan rev 3 (review 2 remediated: table in `plan-review-2.md`, none declined; derived-estimate rule at `smooth_contrast` and `ratio_contrast`; sizing by the restricted predictive with 0.5 expected chance raises over 737 keys and R_cap 8,000; Holm readings for the confirmation; learned-rule value measured, optimal-rule value unmeasured for a learner reason; magnitude ranges as keys; censoring on realized events; strata laws with fixed counts; budgets S-l1 620, S-l2 1,280, S-l3 3,520 CPU-h); plan review 3 next
- 2026-11-30 05:0x: plan review 3 (`plan-review-3.md`) of rev 3: amend then implement, 1 blocker (B1 the learned-rule cells read a constant rule), 2 majors (M1 the derived bootstrap skips the rule; M2 rule and stochastic LTMLE entries are not bounded by the static ones), 7 minors, 3 nits; no X129 finding. Rev 4 next.
