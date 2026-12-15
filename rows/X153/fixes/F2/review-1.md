# X153-F2 plan review 1 (fresh Opus medium reviewer, 2026-12-15): approve with changes

Folded into plan rev 2:
1. Hook into `_cost_check.check()` (TMLE.fit's `@cost_checked`; nested fits skipped, `_plan_quietly`
   restores random state), before the empty-`COSTS` early return and independent of
   `may_use_default`, behind a class flag; read the plan record's existing search count.
2. Do not plan `ordered`/`lasso` copies (settings validation may refuse them); derive alternatives
   from the record; lasso fits no treatment learner in its search.
3. The rev 1 time justification of the line ("cannot be a surprise of hours") is false for slow
   learners: justify the line as a count.
4. One warning when the priced time check also fires.
Also: apply to any strategy over the line; "up to N" under `patience=`; name the unit
(top-level learner fits; default library per-member count 6x); SurvivalCTMLE stays out of scope.
